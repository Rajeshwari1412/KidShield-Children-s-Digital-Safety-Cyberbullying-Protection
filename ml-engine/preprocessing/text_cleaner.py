"""Text cleaning, obfuscation normalization, and feature hints for KidShield."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\ufeff]")
URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
WHITESPACE_RE = re.compile(r"\s+")
REPEATED_CHAR_RE = re.compile(r"(.)\1{2,}")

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
    "address_request": re.compile(r"\b(home\s*address|where\s*do\s*you\s*live|what\s*school\s*do\s*you\s*go|street\s*address|pin\s*code|zip\s*code)\b", re.I),
    "password_request": re.compile(r"\b(password|passcode|otp|verification\s*code|login\s*details|bank\s*pin)\b", re.I),
    "photo_request": re.compile(r"\b(send\s*(me\s*)?(a\s*)?(pic|photo|selfie|picture)|turn\s*on\s*(your\s*)?cam)\b", re.I),
}

CONTEXT_BENIGN_CUES = re.compile(
    r"\b(in\s+history\s+class|for\s+our\s+school\s+project|essay\s+about|book\s+quote|"
    r"in\s+the\s+novel|character\s+said|movie\s+line|just\s+kidding|haha|lol|"
    r"anti[- ]bullying\s+lesson|digital\s+safety\s+class|studying\s+cyberbullying)\b",
    re.I,
)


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


class TextPreprocessor:
    """Normalizes input text while preserving safety-relevant lexical signals."""

    def clean(self, raw_text: str) -> CleanedText:
        if not isinstance(raw_text, str):
            raise ValueError("Input text must be a string.")
        stripped = ZERO_WIDTH_RE.sub("", raw_text).strip()
        if not stripped:
            raise ValueError("Input text cannot be empty.")

        unicode_norm = unicodedata.normalize("NFKC", stripped)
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

        # Mild de-obfuscation for leetspeak and elongated words (e.g., "stuuupid" -> "stuupid")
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
        )
