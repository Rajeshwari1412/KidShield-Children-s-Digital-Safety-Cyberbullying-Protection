"""Inference pipeline combining 15-class NLP classification, safeguarding rules, and age-tiered explanation."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib

ML_ROOT = Path(__file__).resolve().parents[1]
if str(ML_ROOT) not in sys.path:
    sys.path.insert(0, str(ML_ROOT))

from explanation.explainer import generate_explanation
from preprocessing.text_cleaner import CleanedText, TextPreprocessor
from training.train_and_evaluate import SAVED_MODELS_DIR, train_and_evaluate

SEVERE_THREAT_RE = re.compile(
    r"\b((don'?t|do not) come to school|hurt you|beat you up|kill|break your|dead meat|hunt you down|coming to your house)\b",
    re.I,
)
SECRECY_MANIPULATION_RE = re.compile(
    r"\b(keep (this|our) .*secret|don'?t tell (your )?(parents|mom|dad|anyone)|never tell|delete our conversation|hidden chat)\b",
    re.I,
)
UPI_FRAUD_RE = re.compile(
    r"\b((enter|type).{0,20}(upi\s*)?pin.{0,30}(receive|refund|cashback|credit)|scan.{0,20}qr.{0,20}(receive|cashback|refund)|collect\s*request.{0,25}(receive|refund|reward))\b",
    re.I,
)
FAKE_JOB_RE = re.compile(
    r"\b(registration\s*fee|training\s*deposit|starter\s*kit|laptop\s*security\s*fee|background\s*verification\s*charge|assessment\s*fee).{0,40}(job|offer|internship|hr|stipend|joining)\b|\b(job|offer|internship|hr|stipend).{0,40}(registration\s*fee|training\s*deposit|starter\s*kit|laptop\s*security\s*fee|assessment\s*fee)\b",
    re.I,
)
OTP_REMOTE_RE = re.compile(
    r"\b(anydesk|teamviewer|quicksupport|forward.{0,20}otp|read.{0,20}(otp|verification\s*code)|share.{0,20}(otp|2fa|cvv|upi\s*pin))\b",
    re.I,
)
DIGITAL_ARREST_IMPERSONATION_RE = re.compile(
    r"\b(digital\s*arrest|cyber\s*crime\s*police.{0,30}(transfer|bail|fine|video)|rbi.{0,30}(safe\s*account|aadhaar)|ceo.{0,30}gift\s*cards)\b",
    re.I,
)


@dataclass
class SafetyPrediction:
    predicted_category: str
    category_label: str
    risk_level: str
    confidence_score: float
    is_uncertain: bool
    requires_human_review: bool
    context_note: str | None
    indicators: list[str]
    explanation: str
    suggested_actions: list[str]
    disclaimer: str
    model_name: str
    contains_sensitive_secret: bool = False


class SafetyPredictor:
    """Loads serialized NLP model and produces calibrated, explainable universal safety predictions."""

    def __init__(self, model_dir: Path | None = None) -> None:
        self.model_dir = model_dir or SAVED_MODELS_DIR
        self.model_path = self.model_dir / "kidshield_safety_model.joblib"
        self.report_path = self.model_dir / "evaluation_report.json"
        self.preprocessor = TextPreprocessor()
        self._bundle: dict[str, Any] | None = None

    def _ensure_loaded(self) -> dict[str, Any]:
        if self._bundle is None:
            if not self.model_path.exists():
                train_and_evaluate(self.model_dir)
            else:
                loaded = joblib.load(self.model_path)
                # Retrain automatically if loaded model predates the 15-category expansion
                if len(loaded.get("classes", [])) < 15:
                    train_and_evaluate(self.model_dir)
                    loaded = joblib.load(self.model_path)
                self._bundle = loaded
                return self._bundle
            self._bundle = joblib.load(self.model_path)
        return self._bundle

    def get_evaluation_report(self) -> dict[str, Any]:
        self._ensure_loaded()
        if self.report_path.exists():
            return json.loads(self.report_path.read_text(encoding="utf-8"))
        return {}

    def predict(self, text: str, age_group: str = "13_17") -> SafetyPrediction:
        cleaned: CleanedText = self.preprocessor.clean(text)
        bundle = self._ensure_loaded()
        extractor = bundle["extractor"]
        classifier = bundle["classifier"]
        classes = list(classifier.classes_)

        features = extractor.transform([text])
        probs = classifier.predict_proba(features)[0]
        ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
        top_category, top_prob = ranked[0][0], float(ranked[0][1])
        second_prob = float(ranked[1][1]) if len(ranked) > 1 else 0.0

        indicators: list[str] = []
        context_note: str | None = None
        is_uncertain = top_prob < 0.45 or (top_prob - second_prob) < 0.10

        deob = cleaned.deobfuscated_text
        has_severe_threat = bool(SEVERE_THREAT_RE.search(deob))
        has_secrecy = bool(SECRECY_MANIPULATION_RE.search(deob))
        has_upi_fraud = bool(UPI_FRAUD_RE.search(deob))
        has_fake_job = bool(FAKE_JOB_RE.search(deob))
        has_otp_remote = bool(OTP_REMOTE_RE.search(deob))
        has_impersonation = bool(DIGITAL_ARREST_IMPERSONATION_RE.search(deob))

        if cleaned.pii_signals:
            indicators.extend(f"pii_signal:{s}" for s in cleaned.pii_signals)
        if cleaned.contains_sensitive_secret:
            indicators.append("sensitive_credential_detected_and_redacted")
        if has_severe_threat:
            indicators.append("explicit_threat_pattern")
        if has_secrecy:
            indicators.append("secrecy_or_isolation_cue")
        if has_upi_fraud:
            indicators.append("upi_collect_or_qr_receive_trap")
        if has_fake_job:
            indicators.append("upfront_job_fee_indicator")
        if has_otp_remote:
            indicators.append("otp_or_remote_access_indicator")
        if has_impersonation:
            indicators.append("authority_or_executive_impersonation")
        if cleaned.uppercase_ratio >= 0.45 and len(cleaned.tokens) >= 4:
            indicators.append("high_uppercase_emphasis")
        if cleaned.has_url:
            indicators.append("contains_embedded_link")

        has_explicit_pattern = any([
            has_severe_threat,
            has_upi_fraud,
            has_fake_job,
            has_otp_remote,
            has_impersonation,
            bool(cleaned.pii_signals),
        ])

        if cleaned.benign_context_cues and not has_explicit_pattern:
            context_note = "Detected educational, fictional, or playful context cues."
            if top_category != "safe_benign" and top_prob < 0.88:
                top_category = "safe_benign"
                is_uncertain = True

        if has_severe_threat and not cleaned.benign_context_cues:
            top_category = "threatening_language"
            top_prob = max(top_prob, 0.86)
            is_uncertain = False
        elif has_impersonation and not cleaned.benign_context_cues:
            top_category = "identity_theft_impersonation"
            top_prob = max(top_prob, 0.85)
            is_uncertain = False
        elif has_upi_fraud and not cleaned.benign_context_cues:
            top_category = "upi_payment_fraud"
            top_prob = max(top_prob, 0.86)
            is_uncertain = False
        elif has_otp_remote and not cleaned.benign_context_cues:
            top_category = "otp_account_security"
            top_prob = max(top_prob, 0.85)
            is_uncertain = False
        elif has_fake_job and not cleaned.benign_context_cues:
            top_category = "fake_job_internship"
            top_prob = max(top_prob, 0.84)
            is_uncertain = False
        elif cleaned.pii_signals and not cleaned.benign_context_cues and top_category == "safe_benign":
            top_category = "unsafe_pii_request"
            top_prob = max(top_prob, 0.78)
        elif has_secrecy and not cleaned.benign_context_cues and top_category == "safe_benign":
            top_category = "manipulative_communication"
            top_prob = max(top_prob, 0.74)

        if top_category != "safe_benign":
            indicators.append(f"nlp_category:{top_category}")

        risk_level = self._compute_risk_level(
            category=top_category,
            confidence=top_prob,
            is_uncertain=is_uncertain,
            has_severe_threat=has_severe_threat,
        )
        requires_human_review = risk_level in {"high", "urgent_human_review"} or (
            is_uncertain and top_category != "safe_benign"
        )

        if top_category == "safe_benign" and is_uncertain and not cleaned.benign_context_cues:
            risk_level = "low"
            context_note = context_note or "Automated confidence is modest; verify independently if anything feels off."

        if cleaned.contains_sensitive_secret:
            context_note = (
                (context_note + " ") if context_note else ""
            ) + "Sensitive digits/handles were detected and redacted from processing—never share OTPs, cards, or UPI PINs."

        exp = generate_explanation(
            category=top_category,
            age_group=age_group,
            is_uncertain=is_uncertain,
            benign_context_cues=cleaned.benign_context_cues,
        )

        return SafetyPrediction(
            predicted_category=top_category,
            category_label=exp.category_label,
            risk_level=risk_level,
            confidence_score=round(top_prob, 4),
            is_uncertain=is_uncertain,
            requires_human_review=requires_human_review,
            context_note=context_note,
            indicators=indicators,
            explanation=exp.explanation,
            suggested_actions=exp.suggested_actions,
            disclaimer=exp.disclaimer,
            model_name=bundle["model_name"],
            contains_sensitive_secret=cleaned.contains_sensitive_secret,
        )

    @staticmethod
    def _compute_risk_level(
        *,
        category: str,
        confidence: float,
        is_uncertain: bool,
        has_severe_threat: bool,
    ) -> str:
        if category == "safe_benign":
            return "safe"
        if has_severe_threat:
            return "urgent_human_review"
        if category in {
            "threatening_language",
            "manipulative_communication",
            "unsafe_pii_request",
            "upi_payment_fraud",
            "otp_account_security",
            "identity_theft_impersonation",
        }:
            return "urgent_human_review" if confidence >= 0.78 else "high"
        if category in {
            "online_scam",
            "fake_job_internship",
            "social_engineering",
            "repeated_targeted_abuse",
            "discriminatory_hateful",
            "harassment",
        }:
            return "high" if confidence >= 0.60 else "medium"
        if is_uncertain:
            return "medium"
        return "medium" if confidence >= 0.50 else "low"
