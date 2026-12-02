"""Text cleaning, obfuscation normalization, credential redaction, and feature hints."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\ufeff]")
URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
WHITESPACE_RE = re.compile(r"\s+")
REPEATED_CHAR_RE = re.compile(r"(.)\1{2,}")

# Credential / PII redaction patterns (never echo raw secrets back to users or logs)
CARD_OR_AADHAAR_RE = re.compile(r"\b(?:\d[ -]*?){12,16}\b")
OTP_VALUE_RE = re.compile(r"\b(otp|code|pin)\s*[:=\-]?\s*(\d{4,8})\b", re.IGNORECASE)
UPI_ID_RE = re.compile(r"\b[a-zA-Z0-9._-]{3,}@(okicici|oksbi|okhdfcbank|okaxis|ybl|ibl|axl|paytm|upi)\b", re.I)

LEET_TRANS = str.maketrans({
    "@": "a",
    "0": "o",
    "1": "i",
    "3": "e",
    "4": "a",
    "5": "s",
    "7": "t",
    "$": "s",
    "!": "i",
})

PII_PATTERNS = {
    "phone_request": re.compile(r"\b(phone\s*number|cell\s*number|whatsapp\s*number|send\s*me\s*your\s*number)\b", re.I),
    "address_request": re.compile(r"\b(home\s*address|where\s*do\s*you\s*live|what\s*school\s*do\s*you\s*go|street\s*address|pin\s*code|zip\s*code|aadhaar|pan\s*card|passport)\b", re.I),
    "password_request": re.compile(r"\b(password|passcode|otp|verification\s*code|login\s*details|bank\s*pin|upi\s*pin|cvv|2fa)\b", re.I),
    "photo_request": re.compile(r"\b(send\s*(me\s*)?(a\s*)?(pic|photo|selfie|picture)|turn\s*on\s*(your\s*)?cam)\b", re.I),
}

CONTEXT_BENIGN_CUES = re.compile(
    r"\b(in\s+history\s+class|for\s+our\s+school\s+project|essay\s+about|book\s+quote|"
    r"in\s+the\s+novel|character\s+said|movie\s+line|just\s+kidding|haha|lol|"
    r"anti[- ]bullying\s+lesson|digital\s+safety\s+class|studying\s+cyberbullying|"
    r"cybersecurity\s+workshop|discussed\s+why|warning\s+signs\s+of|covered\s+how|"
    r"never\s+share\s+your\s+otp|never\s+ask\s+candidates\s+to\s+pay)\b",
    re.I,
)


def redact_sensitive_tokens(text: str) -> tuple[str, bool]:
    """Redact likely card/Aadhaar numbers, inline OTP values, or UPI handles."""
    redacted = text
    had_secret = False

    if CARD_OR_AADHAAR_RE.search(redacted):
        redacted = CARD_OR_AADHAAR_RE.sub("[REDACTED-NUMBER]", redacted)
        had_secret = True
    if OTP_VALUE_RE.search(redacted):
        redacted = OTP_VALUE_RE.sub(r"\1 [REDACTED-CODE]", redacted)
        had_secret = True
    if UPI_ID_RE.search(redacted):
        redacted = UPI_ID_RE.sub("[REDACTED-UPI-ID]", redacted)
        had_secret = True
    return redacted, had_secret


@dataclass(frozen=True)
class CleanedText:
    """Structured output of preprocessing without altering original semantics."""

    normalized_text: str
    deobfuscated_text: str
    tokens: list[str]
    has_url: bool
    uppercase_ratio: float
    exclamation_count: int
    pii_signals: list[str]
    benign_context_cues: bool
    contains_sensitive_secret: bool


class TextPreprocessor:
    """Normalizes input text while preserving safety-relevant lexical signals."""

    def clean(self, raw_text: str) -> CleanedText:
        if not isinstance(raw_text, str):
            raise ValueError("Input text must be a string.")
        stripped = ZERO_WIDTH_RE.sub("", raw_text).strip()
        if not stripped:
            raise ValueError("Input text cannot be empty.")

        unicode_norm = unicodedata.normalize("NFKC", stripped)
        _, contains_sensitive_secret = redact_sensitive_tokens(unicode_norm)
        has_url = bool(URL_RE.search(unicode_norm))

        alpha_chars = [ch for ch in unicode_norm if ch.isalpha()]
        uppercase_ratio = (
            sum(1 for ch in alpha_chars if ch.isupper()) / len(alpha_chars)
            if alpha_chars
            else 0.0
        )
        exclamation_count = unicode_norm.count("!")

        masked = URL_RE.sub(" __url__ ", unicode_norm)
        lowered = masked.lower()
        normalized = WHITESPACE_RE.sub(" ", lowered).strip()

        deobfuscated = REPEATED_CHAR_RE.sub(r"\1\1", normalized.translate(LEET_TRANS))
        deobfuscated = WHITESPACE_RE.sub(" ", deobfuscated).strip()

        tokens = re.findall(r"[a-z0-9_']+", deobfuscated)
        pii_signals = [name for name, pat in PII_PATTERNS.items() if pat.search(unicode_norm)]
        benign_context_cues = bool(CONTEXT_BENIGN_CUES.search(unicode_norm))

        return CleanedText(
            normalized_text=normalized,
            deobfuscated_text=deobfuscated,
            tokens=tokens,
            has_url=has_url,
            uppercase_ratio=round(uppercase_ratio, 4),
            exclamation_count=exclamation_count,
            pii_signals=pii_signals,
            benign_context_cues=benign_context_cues,
            contains_sensitive_secret=contains_sensitive_secret,
        )
