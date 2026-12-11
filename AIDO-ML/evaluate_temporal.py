"""Evaluate the deployed fraud model family with a chronological holdout."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.evaluation.metrics import evaluate_binary_predictions, select_threshold_by_f1
from src.evaluation.splitting import (
    make_feature_groups,
    partition_summary,
    split_temporal_grouped_train_validation_test,
)
from train_model import build_candidates

DATA_PATH = Path("data/creditcard.csv")
REPORT_PATH = Path("reports/temporal_model_evaluation.json")
MODEL_NAME = "balanced_hist_gradient_boosting"


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Place the Kaggle source file at {DATA_PATH}. It is excluded from Git."
        )
    frame = pd.read_csv(DATA_PATH)
    if not {"Class", "Time"}.issubset(frame.columns):
        raise ValueError("Dataset must contain Class and Time columns")
    features = frame.drop(columns=["Class", "Time"])
    target = frame["Class"].astype(int)
    groups = make_feature_groups(features)
    partitions, temporal_summary = split_temporal_grouped_train_validation_test(
        frame["Time"], groups
    )
    train_idx = partitions["train"]
    validation_idx = partitions["validation"]
    test_idx = partitions["test"]
    model = build_candidates()[MODEL_NAME]
    print(f"Training {MODEL_NAME} on {len(train_idx):,} chronological rows...", flush=True)
    model.fit(features.iloc[train_idx], target.iloc[train_idx])

    validation_scores = model.predict_proba(features.iloc[validation_idx])[:, 1]
    anomaly_threshold, validation_metrics = select_threshold_by_f1(
        target.iloc[validation_idx].to_numpy(), -validation_scores
    )
    threshold = -anomaly_threshold
    test_scores = model.predict_proba(features.iloc[test_idx])[:, 1]
    test_predictions = (test_scores >= threshold).astype(int)
    test_metrics = evaluate_binary_predictions(
        target.iloc[test_idx].to_numpy(), test_predictions, test_scores
    )

    report = {
        "dataset": "Kaggle credit-card fraud dataset",
        "evaluation": "chronological timestamp-cut holdout; latest 20% is held out until final scoring",
        "model": MODEL_NAME,
        "feature_columns": features.columns.tolist(),
        "threshold": {
            "value": float(threshold),
            "selection": "maximize validation F1; tie-break by precision then fewer alerts",
            "test_labels_used_for_selection": False,
        },
        "partitions": partition_summary(target, partitions),
        "temporal_purge": temporal_summary,
        "validation_metrics": validation_metrics,
        "test_metrics": test_metrics,
        "limitations": [
            "This is a time-ordered holdout from the same historical dataset, not an independently sourced dataset.",
            "Dataset Time ordering is not equivalent to validation on a live deployment period.",
            "Scores are uncalibrated; metrics do not establish live fraud-detection performance.",
        ],
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Temporal test metrics: {json.dumps(test_metrics)}")
    print(f"Evaluation report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
