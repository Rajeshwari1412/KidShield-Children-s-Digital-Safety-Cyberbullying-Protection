"""Train, compare, evaluate, and serialize KidShield safety classification models."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import joblib
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.svm import LinearSVC

ML_ROOT = Path(__file__).resolve().parents[1]
if str(ML_ROOT) not in sys.path:
    sys.path.insert(0, str(ML_ROOT))

from datasets.synthetic_safety_dataset import SAFETY_CATEGORIES, build_synthetic_dataset
from evaluation.evaluator import evaluate_predictions
from feature_extraction.features import SafetyFeatureExtractor

SAVED_MODELS_DIR = ML_ROOT / "saved_models"


def train_and_evaluate(output_dir: Path | None = None) -> dict:
    """Train candidate models on a stratified split and evaluate on a held-out test set."""
    target_dir = output_dir or SAVED_MODELS_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    samples = build_synthetic_dataset()
    texts = [s.text for s in samples]
    labels = [s.category for s in samples]
    tags = [s.context_tag for s in samples]

    X_train_raw, X_test_raw, y_train, y_test, _, tags_test = train_test_split(
        texts,
        labels,
        tags,
        test_size=0.22,
        random_state=42,
        stratify=labels,
    )

    extractor = SafetyFeatureExtractor()
    X_train = extractor.fit_transform(X_train_raw)
    X_test = extractor.transform(X_test_raw)

    # Candidate 1: TF-IDF + Calibrated Logistic Regression
    logreg = LogisticRegression(
        C=3.0,
        max_iter=1000,
        class_weight="balanced",
        random_state=42,
    )
    logreg.fit(X_train, y_train)
    y_pred_logreg = logreg.predict(X_test).tolist()
    logreg_metrics = evaluate_predictions(
        y_test, y_pred_logreg, list(SAFETY_CATEGORIES), tags_test
    )

    # Candidate 2: TF-IDF + Calibrated LinearSVC
    base_svc = LinearSVC(C=1.5, class_weight="balanced", random_state=42)
    calibrated_svc = CalibratedClassifierCV(base_svc, cv=3, method="sigmoid")
    calibrated_svc.fit(X_train, y_train)
    y_pred_svc = calibrated_svc.predict(X_test).tolist()
    svc_metrics = evaluate_predictions(
        y_test, y_pred_svc, list(SAFETY_CATEGORIES), tags_test
    )

    # Select best model by held-out macro F1 (tie-break: lower false negative rate)
    candidates = [
        ("tfidf_logreg_v1", "tfidf_logreg", logreg, logreg_metrics),
        ("tfidf_calibrated_svc_v1", "tfidf_svm", calibrated_svc, svc_metrics),
    ]
    best_name, best_type, best_clf, best_metrics = max(
        candidates,
        key=lambda item: (item[3]["f1_macro"], -item[3]["false_negative_rate"]),
    )

    # Optional Transformer benchmark status (never fabricated)
    has_transformers = (
        importlib.util.find_spec("transformers") is not None
        and importlib.util.find_spec("torch") is not None
    )
    transformer_status = (
        "available_for_offline_fine_tuning"
        if has_transformers
        else "optional_dependencies_not_installed_in_env"
    )

    bundle = {
        "model_name": best_name,
        "model_type": best_type,
        "extractor": extractor,
        "classifier": best_clf,
        "classes": list(best_clf.classes_),
        "dataset_note": (
            "Trained on curated synthetic development dataset; metrics reflect held-out "
            "synthetic test performance and not real-world production accuracy."
        ),
    }
    model_path = target_dir / "kidshield_safety_model.joblib"
    joblib.dump(bundle, model_path)

    report = {
        "active_model_name": best_name,
        "active_model_type": best_type,
        "train_size": len(X_train_raw),
        "test_size": len(X_test_raw),
        "active_metrics": best_metrics,
        "model_comparison": {
            "tfidf_logreg_v1": logreg_metrics,
            "tfidf_calibrated_svc_v1": svc_metrics,
            "huggingface_transformer": {"status": transformer_status},
        },
        "dataset_disclaimer": bundle["dataset_note"],
    }
    report_path = target_dir / "evaluation_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    summary = train_and_evaluate()
    print(json.dumps({
        "active_model_name": summary["active_model_name"],
        "f1_macro": summary["active_metrics"]["f1_macro"],
        "false_positive_rate": summary["active_metrics"]["false_positive_rate"],
        "false_negative_rate": summary["active_metrics"]["false_negative_rate"],
        "benign_context_fpr": summary["active_metrics"]["benign_context_fpr"],
    }, indent=2))
