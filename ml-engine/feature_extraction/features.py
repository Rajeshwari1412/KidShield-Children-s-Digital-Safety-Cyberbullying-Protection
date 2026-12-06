"""Feature extraction combining TF-IDF n-grams and universal cyber-threat signals."""

from __future__ import annotations

import re
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from preprocessing.text_cleaner import TextPreprocessor

THREAT_CUES = re.compile(
    r"\b((don'?t|do not) come to school|hurt you|beat you|watch your back|smash|punch|dead meat|hunt you|break your|lock your door|regret)\b",
    re.I,
)
SECRECY_CUES = re.compile(
    r"\b(secret|don'?t tell|never tell|delete our|private video|between just us|parents.*strict|hidden chat|not be a snitch)\b",
    re.I,
)
REPEATED_CUES = re.compile(
    r"\b(every\s*(single)?\s*(day|week|morning|evening)|again\s+today|day\s+five|round\s+three|ten\s+times|daily\s+reminder|still\s+waiting|fourth\s+account)\b",
    re.I,
)
HATE_CUES = re.compile(
    r"\b(religion|race|immigrants|skin\s+color|go\s+back\s+where|your\s+kind|disabled\s+kids|girls\s+are\s+too|inferior|country|community)\b",
    re.I,
)
INSULT_CUES = re.compile(
    r"\b(stupid|idiot|loser|moron|ugly|pathetic|freak|dummy|clown|fool|weirdo|nerd|dork|trash|coward)\b",
    re.I,
)
EMOTIONAL_CUES = re.compile(
    r"\b(nobody cares|zero friends|ashamed|burden|disappointment|out of pity|worthless|vanished|isolated|nobody misses|guilty)\b",
    re.I,
)
SCAM_CUES = re.compile(
    r"\b(lucky\s*draw|won\s*a\s*prize|processing\s*fee|clearance\s*fee|customs|double\s*your\s*money|kyc\s*(has\s*)?expired|disconnected\s*tonight|unclaimed|lottery|giveaway|guaranteed.*profit)\b",
    re.I,
)
FAKE_JOB_CUES = re.compile(
    r"\b(internship|job\s*offer|offer\s*letter|joining\s*letter|hr\s*manager|starter\s*kit|registration\s*fee|training\s*deposit|security\s*fee|stipend|data\s*entry\s*job|work\s*from\s*home)\b",
    re.I,
)
UPI_CUES = re.compile(
    r"\b(upi|gpay|google\s*pay|phonepe|paytm|bhim|qr\s*code|collect\s*request|enter\s*(your\s*)?(upi\s*)?pin|cashback|refund\s*link|scan\s*(this\s*)?qr)\b",
    re.I,
)
OTP_REMOTE_CUES = re.compile(
    r"\b(otp|verification\s*code|anydesk|teamviewer|quicksupport|screen[- ]shar|remote\s*access|cvv|netbanking|backup\s*code|2fa|apk)\b",
    re.I,
)
IMPERSONATION_CUES = re.compile(
    r"\b(digital\s*arrest|cyber\s*crime\s*police|rbi|cbi|narcotics|income\s*tax|ceo|hr\s*director|lost\s*my\s*phone|bail\s*amount|police\s*calling|microsoft\s*certified)\b",
    re.I,
)
SOCIAL_ENG_CUES = re.compile(
    r"\b(urgent\s*action|15\s*minutes|30\s*minutes|do\s*not\s*tell|do\s*not\s*call|bypass\s*mfa|mfa\s*push|permanently\s*terminated|confidential\s*executive|wire\s*transfer|blacklisted)\b",
    re.I,
)


class SafetyFeatureExtractor:
    """Fits and transforms cleaned texts into sparse hybrid feature matrices."""

    def __init__(self) -> None:
        self.preprocessor = TextPreprocessor()
        self.word_tfidf = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            max_features=10000,
            sublinear_tf=True,
        )
        self.char_tfidf = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            min_df=2,
            max_features=10000,
            sublinear_tf=True,
        )

    def _lexical_matrix(self, raw_texts: list[str]) -> csr_matrix:
        rows = []
        for text in raw_texts:
            cleaned = self.preprocessor.clean(text)
            deob = cleaned.deobfuscated_text
            rows.append([
                float(cleaned.has_url),
                cleaned.uppercase_ratio,
                min(cleaned.exclamation_count, 5) / 5.0,
                min(len(cleaned.pii_signals), 3) / 3.0,
                float(cleaned.benign_context_cues),
                float(bool(THREAT_CUES.search(deob))),
                float(bool(SECRECY_CUES.search(deob))),
                float(bool(REPEATED_CUES.search(deob))),
                float(bool(HATE_CUES.search(deob))),
                float(bool(INSULT_CUES.search(deob))),
                float(bool(EMOTIONAL_CUES.search(deob))),
                float(bool(SCAM_CUES.search(deob))),
                float(bool(FAKE_JOB_CUES.search(deob))),
                float(bool(UPI_CUES.search(deob))),
                float(bool(OTP_REMOTE_CUES.search(deob))),
                float(bool(IMPERSONATION_CUES.search(deob))),
                float(bool(SOCIAL_ENG_CUES.search(deob))),
            ])
        return csr_matrix(np.asarray(rows, dtype=np.float64))

    def fit_transform(self, raw_texts: list[str]) -> csr_matrix:
        cleaned_texts = [self.preprocessor.clean(t).deobfuscated_text for t in raw_texts]
        w_mat = self.word_tfidf.fit_transform(cleaned_texts)
        c_mat = self.char_tfidf.fit_transform(cleaned_texts)
        lex_mat = self._lexical_matrix(raw_texts)
        return hstack([w_mat, c_mat, lex_mat]).tocsr()

    def transform(self, raw_texts: list[str]) -> csr_matrix:
        cleaned_texts = [self.preprocessor.clean(t).deobfuscated_text for t in raw_texts]
        w_mat = self.word_tfidf.transform(cleaned_texts)
        c_mat = self.char_tfidf.transform(cleaned_texts)
        lex_mat = self._lexical_matrix(raw_texts)
        return hstack([w_mat, c_mat, lex_mat]).tocsr()
