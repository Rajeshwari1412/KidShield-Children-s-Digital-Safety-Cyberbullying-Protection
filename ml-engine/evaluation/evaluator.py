"""Evaluation helpers for KidShield NLP safety models."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)


def evaluate_predictions(
    y_true: list[str],
    y_pred: list[str],
    labels: list[str],
    context_tags: list[str] | None = None,
) -> dict:
    """Compute per-class metrics, confusion matrix, FPR, FNR, and benign-context slice."""
    p_macro, r_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="macro", zero_division=0
    )
    p_weighted, r_weighted, f1_weighted, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="weighted", zero_division=0
    )
    report = classification_report(
        y_true, y_pred, labels=labels, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=labels).tolist()

    benign_indices = [i for i, y in enumerate(y_true) if y == "safe_benign"]
    harmful_indices = [i for i, y in enumerate(y_true) if y != "safe_benign"]

    fpr = (
        sum(1 for i in benign_indices if y_pred[i] != "safe_benign") / len(benign_indices)
        if benign_indices
        else 0.0
    )
    fnr = (
        sum(1 for i in harmful_indices if y_pred[i] == "safe_benign") / len(harmful_indices)
        if harmful_indices
        else 0.0
    )

    context_fpr = None
    if context_tags is not None:
        special_benign = [
            i
            for i, (y, tag) in enumerate(zip(y_true, context_tags))
            if y == "safe_benign" and tag in {"joke", "educational", "fiction"}
        ]
        if special_benign:
            context_fpr = round(
                sum(1 for i in special_benign if y_pred[i] != "safe_benign") / len(special_benign),
                4,
            )

    per_category = {}
    for lbl in labels:
        if lbl in report:
            per_category[lbl] = {
                "precision": round(float(report[lbl]["precision"]), 4),
                "recall": round(float(report[lbl]["recall"]), 4),
                "f1_score": round(float(report[lbl]["f1-score"]), 4),
                "support": int(report[lbl]["support"]),
            }

    return {
        "precision_macro": round(float(p_macro), 4),
        "recall_macro": round(float(r_macro), 4),
        "f1_macro": round(float(f1_macro), 4),
        "precision_weighted": round(float(p_weighted), 4),
        "recall_weighted": round(float(r_weighted), 4),
        "f1_weighted": round(float(f1_weighted), 4),
        "false_positive_rate": round(float(fpr), 4),
        "false_negative_rate": round(float(fnr), 4),
        "benign_context_fpr": context_fpr,
        "labels": labels,
        "confusion_matrix": cm,
        "per_category": per_category,
    }
