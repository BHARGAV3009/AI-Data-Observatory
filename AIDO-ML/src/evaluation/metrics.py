"""Reusable binary-classification evaluation helpers."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def evaluate_binary_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    anomaly_scores: np.ndarray | None = None,
) -> dict:
    """Summarize binary 0/1 predictions; higher anomaly scores mean more anomalous.

    Precision, recall, F1, and confusion matrix use the supplied predictions.
    ROC AUC and average precision are included only when scores and both
    classes are present. No threshold is selected by this function.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    if y_true.ndim != 1 or y_pred.ndim != 1 or len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must be one-dimensional arrays of equal length")
    if len(y_true) == 0:
        raise ValueError("cannot evaluate an empty partition")
    if not set(np.unique(y_true)).issubset({0, 1}) or not set(np.unique(y_pred)).issubset({0, 1}):
        raise ValueError("y_true and y_pred must contain only binary 0/1 labels")

    result = {
        "records": int(len(y_true)),
        "fraud_count": int(np.sum(y_true == 1)),
        "predicted_fraud_count": int(np.sum(y_pred == 1)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist(),
    }
    if anomaly_scores is not None and len(np.unique(y_true)) == 2:
        scores = np.asarray(anomaly_scores)
        if scores.ndim != 1 or len(scores) != len(y_true):
            raise ValueError("anomaly_scores must have the same length as y_true")
        result["roc_auc"] = float(roc_auc_score(y_true, scores))
        result["average_precision"] = float(average_precision_score(y_true, scores))
    return result


def select_threshold_by_f1(y_true: np.ndarray, anomaly_scores: np.ndarray) -> tuple[float, dict]:
    """Choose a score cutoff by maximizing F1 on a validation partition.

    Lower decision scores indicate more anomalous records. Ties are resolved
    by higher precision and then fewer alerts. This function must receive
    validation data only; it does not inspect or select a test threshold.
    """
    y_true = np.asarray(y_true)
    anomaly_scores = np.asarray(anomaly_scores)
    if y_true.ndim != 1 or anomaly_scores.ndim != 1 or len(y_true) != len(anomaly_scores):
        raise ValueError("y_true and anomaly_scores must be one-dimensional arrays of equal length")
    if len(y_true) == 0:
        raise ValueError("cannot select a threshold from an empty validation partition")
    if set(np.unique(y_true)) != {0, 1}:
        raise ValueError("validation labels must contain both binary classes 0 and 1")
    if not np.isfinite(anomaly_scores).all():
        raise ValueError("anomaly_scores must all be finite")

    order = np.argsort(anomaly_scores, kind="stable")
    sorted_scores = anomaly_scores[order]
    sorted_labels = y_true[order]
    ends = np.r_[np.flatnonzero(np.diff(sorted_scores)), len(sorted_scores) - 1]
    true_positives = np.cumsum(sorted_labels)[ends]
    predicted_positives = ends + 1
    precision = true_positives / predicted_positives
    recall = true_positives / np.sum(y_true == 1)
    f1 = np.divide(
        2 * precision * recall,
        precision + recall,
        out=np.zeros_like(precision, dtype=float),
        where=(precision + recall) > 0,
    )
    # np.lexsort uses its last key as the primary key.
    best_index = np.lexsort((-predicted_positives, precision, f1))[-1]
    threshold = float(np.nextafter(sorted_scores[ends[best_index]], np.inf))
    predictions = (anomaly_scores < threshold).astype(int)
    return threshold, evaluate_binary_predictions(y_true, predictions)
