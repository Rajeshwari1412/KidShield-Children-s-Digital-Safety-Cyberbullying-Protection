"""Bridge between FastAPI backend and the standalone ml-engine package."""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

from app.core.config import ROOT_DIR, get_settings

ML_ENGINE_PATH = ROOT_DIR / "ml-engine"
if str(ML_ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(ML_ENGINE_PATH))

from inference.predictor import SafetyPrediction, SafetyPredictor  # noqa: E402


@lru_cache
def get_predictor() -> SafetyPredictor:
    settings = get_settings()
    return SafetyPredictor(model_dir=Path(settings.ML_MODEL_DIR))


def analyze_text_with_ml(text: str, age_group: str = "11_13") -> SafetyPrediction:
    return get_predictor().predict(text=text, age_group=age_group)


def get_ml_evaluation_report() -> dict:
    return get_predictor().get_evaluation_report()
