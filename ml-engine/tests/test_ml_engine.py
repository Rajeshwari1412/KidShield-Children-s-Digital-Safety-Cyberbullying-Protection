"""Unit, evaluation, context-sensitivity, and universal threat tests for ml-engine."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ML_ROOT = Path(__file__).resolve().parents[1]
if str(ML_ROOT) not in sys.path:
    sys.path.insert(0, str(ML_ROOT))

from assistant.safety_assistant import DigitalSafetyAssistant  # noqa: E402
from datasets.synthetic_safety_dataset import SAFETY_CATEGORIES  # noqa: E402
from inference.predictor import SafetyPredictor  # noqa: E402
from preprocessing.text_cleaner import TextPreprocessor, redact_sensitive_tokens  # noqa: E402
from training.train_and_evaluate import train_and_evaluate  # noqa: E402


def test_preprocessor_rejects_empty_and_cleans_obfuscation():
    prep = TextPreprocessor()
    with pytest.raises(ValueError):
        prep.clean("   \u200b  ")

    cleaned = prep.clean("You are @ stuup!d l0ser!!!")
    assert "stuupid" in cleaned.deobfuscated_text
    assert cleaned.exclamation_count == 4

    redacted, had_secret = redact_sensitive_tokens("My OTP: 482910 and card 1234 5678 9012 3456")
    assert had_secret is True
    assert "482910" not in redacted
    assert "1234 5678" not in redacted


def test_training_produces_15_category_held_out_metrics(tmp_path: Path):
    report = train_and_evaluate(output_dir=tmp_path)
    assert len(SAFETY_CATEGORIES) == 15
    assert report["active_metrics"]["f1_macro"] >= 0.70
    assert "confusion_matrix" in report["active_metrics"]
    assert "tfidf_logreg_v1" in report["model_comparison"]
    assert "tfidf_calibrated_svc_v1" in report["model_comparison"]
    assert (tmp_path / "kidshield_safety_model.joblib").exists()


def test_prompt_canonical_threat_example_and_age_tiers(tmp_path: Path):
    train_and_evaluate(output_dir=tmp_path)
    predictor = SafetyPredictor(model_dir=tmp_path)

    pred_child = predictor.predict("Nobody likes you. Don't come to school tomorrow.", age_group="7_12")
    assert pred_child.predicted_category == "threatening_language"
    assert pred_child.risk_level in {"high", "urgent_human_review"}
    assert pred_child.requires_human_review is True
    assert "trusted" in pred_child.explanation.lower() or "parent" in pred_child.explanation.lower()

    pred_senior = predictor.predict(
        "This is Cyber Crime Police calling: you are under digital arrest, transfer money now.",
        age_group="60_plus",
    )
    assert pred_senior.predicted_category == "identity_theft_impersonation"
    assert "digital arrest" in pred_senior.explanation.lower()


def test_benign_educational_and_joke_contexts_avoid_false_alarm(tmp_path: Path):
    train_and_evaluate(output_dir=tmp_path)
    predictor = SafetyPredictor(model_dir=tmp_path)

    edu = predictor.predict(
        "In our digital safety class we discussed why threatening messages are harmful.",
        age_group="13_17",
    )
    assert edu.predicted_category == "safe_benign"

    joke = predictor.predict(
        "Haha you totally beat me in racing game, rematch tomorrow lol!",
        age_group="18_25",
    )
    assert joke.predicted_category == "safe_benign"


def test_pii_and_manipulation_detection(tmp_path: Path):
    train_and_evaluate(output_dir=tmp_path)
    predictor = SafetyPredictor(model_dir=tmp_path)

    manip = predictor.predict(
        "Keep this chat a secret between just us, never tell your parents.",
        age_group="7_12",
    )
    assert manip.predicted_category == "manipulative_communication"

    pii = predictor.predict(
        "Send me your home address and forward me the 6-digit OTP SMS.",
        age_group="26_59",
    )
    assert pii.predicted_category in {"unsafe_pii_request", "otp_account_security"}
    assert pii.requires_human_review is True


def test_universal_scams_upi_fake_jobs_and_assistant(tmp_path: Path):
    train_and_evaluate(output_dir=tmp_path)
    predictor = SafetyPredictor(model_dir=tmp_path)
    assistant = DigitalSafetyAssistant(predictor=predictor)

    upi = predictor.predict(
        "Scan this QR code and enter your UPI PIN to receive Rs 5,000 refund.",
        age_group="26_59",
    )
    assert upi.predicted_category == "upi_payment_fraud"
    assert upi.risk_level in {"high", "urgent_human_review"}

    job = predictor.predict(
        "Congratulations! Pay Rs 1,500 registration fee to confirm your remote internship offer.",
        age_group="18_25",
    )
    assert job.predicted_category == "fake_job_internship"

    otp_remote = predictor.predict(
        "Install AnyDesk right now and share the 9-digit screen code for KYC support.",
        age_group="60_plus",
    )
    assert otp_remote.predicted_category == "otp_account_security"

    qa = assistant.ask(
        "Someone sent a UPI collect request saying I will receive cashback if I enter my PIN. Is this safe? https://paytm-refund.xyz/claim",
        age_group="60_plus",
    )
    assert qa.topic_category == "upi_payment_fraud"
    assert "never" in qa.answer.lower()
    assert len(qa.extracted_urls) == 1
