"""AI-powered Digital Safety Assistant combining threat classification, Q&A playbooks, and age adaptation."""

from __future__ import annotations

import re
from dataclasses import dataclass

from explanation.explainer import AI_DISCLAIMER, CATEGORY_LABELS, SUGGESTED_ACTIONS, TIER_ALIAS_MAP
from inference.predictor import SafetyPrediction, SafetyPredictor
from preprocessing.text_cleaner import URL_RE, redact_sensitive_tokens

PLAYBOOK_PATTERNS: list[tuple[re.Pattern[str], str, str, list[str]]] = [
    (
        re.compile(r"\b(upi|gpay|phonepe|paytm|qr\s*code|collect\s*request|refund\s*pin)\b", re.I),
        "upi_payment_fraud",
        "You NEVER need to enter your UPI PIN, approve a collect request, or scan a QR code to receive money or a refund. Entering a UPI PIN always debits money out of your account.",
        SUGGESTED_ACTIONS["upi_payment_fraud"],
    ),
    (
        re.compile(r"\b(job|internship|offer\s*letter|recruiter|hr|stipend|work\s*from\s*home|task\s*scam)\b", re.I),
        "fake_job_internship",
        "Genuine employers and internships never charge registration, laptop, starter-kit, or background-check fees, and never hire solely over Telegram or WhatsApp tasks.",
        SUGGESTED_ACTIONS["fake_job_internship"],
    ),
    (
        re.compile(r"\b(otp|anydesk|teamviewer|quicksupport|screen\s*share|2fa|cvv|sim\s*swap)\b", re.I),
        "otp_account_security",
        "Never read out an OTP or 2FA code to anyone, and never install remote-access apps (AnyDesk/TeamViewer/QuickSupport) when asked by an unsolicited caller.",
        SUGGESTED_ACTIONS["otp_account_security"],
    ),
    (
        re.compile(r"\b(digital\s*arrest|police|cbi|rbi|customs|ceo|impersonat|gift\s*card)\b", re.I),
        "identity_theft_impersonation",
        "Police, CBI, RBI, and courts NEVER conduct 'digital arrests' on video calls or demand bail/fines over UPI or gift cards. Hang up and verify independently.",
        SUGGESTED_ACTIONS["identity_theft_impersonation"],
    ),
    (
        re.compile(r"\b(bully|harass|mean|threat|school|classmate|blackmail|extort)\b", re.I),
        "harassment",
        "Hurtful or threatening behavior is never your fault. Save screenshots safely, do not retaliate, block/mute the sender, and loop in a trusted family member, teacher, or counselor.",
        SUGGESTED_ACTIONS["default_harmful"],
    ),
    (
        re.compile(r"\b(phish|link|url|website|short\s*link|bit\.ly|domain)\b", re.I),
        "online_scam",
        "Avoid clicking unexpected links even if they show a padlock icon (HTTPS). Inspect unfamiliar links in KidShield's Link Checker and log into banks or services only by typing their official address.",
        SUGGESTED_ACTIONS["online_scam"],
    ),
]


@dataclass
class AssistantResponse:
    topic_category: str
    topic_label: str
    risk_level: str
    confidence_score: float
    is_uncertain: bool
    answer: str
    checklist: list[str]
    extracted_urls: list[str]
    sensitive_redacted: bool
    disclaimer: str


class DigitalSafetyAssistant:
    """Provides calm, age-adapted cyber-safety answers and analyzes embedded suspicious text/links."""

    def __init__(self, predictor: SafetyPredictor | None = None) -> None:
        self.predictor = predictor or SafetyPredictor()

    def ask(self, question: str, age_group: str = "26_59", context_type: str = "general") -> AssistantResponse:
        cleaned_input, sensitive_redacted = redact_sensitive_tokens(question.strip())
        if not cleaned_input:
            raise ValueError("Please enter a question or message to check.")

        extracted_urls = URL_RE.findall(question)[:5]
        pred: SafetyPrediction = self.predictor.predict(text=cleaned_input, age_group=age_group)

        tier = TIER_ALIAS_MAP.get(age_group, "26_59")
        is_question = "?" in cleaned_input or cleaned_input.lower().startswith(
            ("how", "what", "is ", "can ", "should ", "why ", "someone ")
        )

        topic_category = pred.predicted_category
        answer_parts: list[str] = []
        checklist = list(pred.suggested_actions)

        # If model classifies an informational question as benign, match topic playbook cleanly
        if topic_category == "safe_benign" and is_question:
            for pat, pb_cat, pb_guidance, pb_actions in PLAYBOOK_PATTERNS:
                if pat.search(cleaned_input):
                    topic_category = pb_cat
                    answer_parts.append(pb_guidance)
                    checklist = list(pb_actions)
                    break

        if not answer_parts:
            answer_parts.append(pred.explanation)

        if context_type != "general" and topic_category == "safe_benign":
            answer_parts.append(
                f"For {context_type.replace('_', ' ')} situations, always verify the sender through an official portal or saved phone number before acting."
            )

        if tier == "60_plus":
            answer_parts.append("Take your time—never let a caller rush you, and feel free to double-check with a family member.")
        elif tier == "7_12":
            answer_parts.append("If you still feel unsure, show this to a parent, guardian, or teacher.")

        if sensitive_redacted:
            answer_parts.append(
                "Note: KidShield detected and masked numbers or codes resembling an OTP, card/Aadhaar, or UPI ID so they are not echoed or stored."
            )

        risk_level = pred.risk_level
        if topic_category != "safe_benign" and risk_level == "safe":
            risk_level = "medium"

        return AssistantResponse(
            topic_category=topic_category,
            topic_label=CATEGORY_LABELS.get(topic_category, "Digital Safety Guidance"),
            risk_level=risk_level,
            confidence_score=pred.confidence_score,
            is_uncertain=pred.is_uncertain,
            answer=" ".join(answer_parts),
            checklist=checklist,
            extracted_urls=extracted_urls,
            sensitive_redacted=sensitive_redacted,
            disclaimer=AI_DISCLAIMER,
        )
