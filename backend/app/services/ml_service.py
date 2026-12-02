"""Bridge between FastAPI backend and the standalone ml-engine package."""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

from app.core.config import ROOT_DIR, get_settings

ML_ENGINE_PATH = ROOT_DIR / "ml-engine"
if str(ML_ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(ML_ENGINE_PATH))

from assistant.safety_assistant import AssistantResponse, DigitalSafetyAssistant  # noqa: E402
from inference.predictor import SafetyPrediction, SafetyPredictor  # noqa: E402


@lru_cache
def get_predictor() -> SafetyPredictor:
    settings = get_settings()
    return SafetyPredictor(model_dir=Path(settings.ML_MODEL_DIR))


@lru_cache
def get_assistant() -> DigitalSafetyAssistant:
    return DigitalSafetyAssistant(predictor=get_predictor())


def analyze_text_with_ml(text: str, age_group: str = "13_17") -> SafetyPrediction:
    return get_predictor().predict(text=text, age_group=age_group)


def ask_safety_assistant(
    question: str,
    age_group: str = "26_59",
    context_type: str = "general",
) -> AssistantResponse:
    return get_assistant().ask(
        question=question,
        age_group=age_group,
        context_type=context_type,
    )


def get_ml_evaluation_report() -> dict:
    return get_predictor().get_evaluation_report()
