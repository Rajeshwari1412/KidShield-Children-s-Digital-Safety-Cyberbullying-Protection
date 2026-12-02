"""Tests for KidShield ML Engine."""

import sys
from pathlib import Path

import pytest

ML_ROOT = Path(__file__).resolve().parents[1]
if str(ML_ROOT) not in sys.path:
    sys.path.insert(0, str(ML_ROOT))

from inference.predictor import SafetyPredictor
from preprocessing.text_cleaner import TextPreprocessor
from training.train_and_evaluate import train_and_evaluate


def test_preprocessor_rejects_empty_and_cleans_obfuscation():
    pre = TextPreprocessor()
    with pytest.raises(ValueError):
        pre.clean("   \u200b  ")

    cleaned = pre.clean("Y0u @re $tup1d!!!")
    assert "you" in cleaned.deobfuscated_text
    assert cleaned.exclamation_count == 3


def test_training_produces_held_out_metrics(tmp_path: Path):
    report = train_and_evaluate(output_dir=tmp_path)
    assert report["train_size"] > report["test_size"]
    assert report["active_metrics"]["f1_macro"] >= 0.75
    assert "confusion_matrix" in report["active_metrics"]
    assert (tmp_path / "kidshield_safety_model.joblib").exists()


def test_prompt_canonical_threat_example_and_age_tiers(tmp_path: Path):
    train_and_evaluate(output_dir=tmp_path)
    predictor = SafetyPredictor(model_dir=tmp_path)

    pred_young = predictor.predict("Nobody likes you. Don't come to school tomorrow.", age_group="7_10")
    pred_teen = predictor.predict("Nobody likes you. Don't come to school tomorrow.", age_group="14_17")

    assert pred_young.predicted_category == "threatening_language"
    assert pred_young.risk_level in {"high", "urgent_human_review"}
    assert pred_young.requires_human_review is True
    assert pred_young.explanation != pred_teen.explanation
    assert all("revenge" not in a.lower() and "fight back" not in a.lower() for a in pred_young.suggested_actions)


def test_benign_educational_and_joke_contexts_avoid_false_alarm(tmp_path: Path):
    train_and_evaluate(output_dir=tmp_path)
    predictor = SafetyPredictor(model_dir=tmp_path)

    edu = predictor.predict("In our digital safety class we discussed why cyberbullying hurts students.")
    joke = predictor.predict("Haha you totally beat me in racing game, rematch tomorrow lol!")

    assert edu.predicted_category == "safe_benign"
    assert joke.predicted_category == "safe_benign"


def test_pii_and_manipulation_detection(tmp_path: Path):
    train_and_evaluate(output_dir=tmp_path)
    predictor = SafetyPredictor(model_dir=tmp_path)

    pii = predictor.predict("Send me your home address and phone number right now.")
    manip = predictor.predict("Keep this chat a secret from your parents, delete our conversation.")

    assert pii.predicted_category == "unsafe_pii_request"
    assert manip.predicted_category == "manipulative_communication"
