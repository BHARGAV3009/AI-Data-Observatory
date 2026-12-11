"""Compare supervised fraud baselines, evaluate once, and export the winner."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.evaluation.metrics import evaluate_binary_predictions, select_threshold_by_f1
from src.evaluation.splitting import (
    make_feature_groups,
    partition_summary,
    split_grouped_train_validation_test,
)

DATA_PATH = Path("data/creditcard.csv")
REPORT_DIR = Path("reports")
ARTIFACT_PATH = Path("artifacts/fraud_model.joblib")
# Bump this release label when model code, data, or selected parameters change.
MODEL_VERSION = "fraud-v1"


def build_candidates() -> dict[str, object]:
    """Return a small, reproducible set of supervised benchmark models."""
    return {
        "balanced_logistic_regression": make_pipeline(
            StandardScaler(),
            LogisticRegression(
                class_weight="balanced",
                max_iter=1000,
                random_state=42,
            ),
        ),
        "balanced_hist_gradient_boosting": HistGradientBoostingClassifier(
            class_weight="balanced",
            learning_rate=0.08,
            max_iter=150,
            max_leaf_nodes=31,
            l2_regularization=1.0,
            random_state=42,
        ),
    }


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Place the Kaggle source file at {DATA_PATH}. It is excluded from Git."
        )
    frame = pd.read_csv(DATA_PATH)
    missing = {"Class", "Time"} - set(frame.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    features = frame.drop(columns=["Class", "Time"])
    target = frame["Class"].astype(int)
    partitions = split_grouped_train_validation_test(
        features,
        target,
        make_feature_groups(features),
        random_state=42,
    )
    train_idx, validation_idx, test_idx = (
        partitions["train"], partitions["validation"], partitions["test"]
    )
    X_train, y_train = features.iloc[train_idx], target.iloc[train_idx]
    X_validation, y_validation = features.iloc[validation_idx], target.iloc[validation_idx]
    X_test, y_test = features.iloc[test_idx], target.iloc[test_idx]

    results = []
    fitted_candidates = {}
    for name, model in build_candidates().items():
        print(f"Training {name} on {len(X_train):,} rows...", flush=True)
        model.fit(X_train, y_train)
        validation_scores = model.predict_proba(X_validation)[:, 1]
        anomaly_threshold, _ = select_threshold_by_f1(
            y_validation.to_numpy(), -validation_scores
        )
        score_threshold = -anomaly_threshold
        validation_predictions = (validation_scores >= score_threshold).astype(int)
        metrics = evaluate_binary_predictions(
            y_validation.to_numpy(), validation_predictions, validation_scores
        )
        results.append({
            "model": name,
            "selection_metric": "validation average precision; tie-break by validation F1",
            "validation_threshold": float(score_threshold),
            "validation_metrics": metrics,
        })
        fitted_candidates[name] = model
        print(
            f"{name}: validation AP={metrics.get('average_precision', 0):.6f}, "
            f"F1={metrics['f1']:.6f}",
            flush=True,
        )

    results.sort(
        key=lambda result: (
            result["validation_metrics"].get("average_precision", 0),
            result["validation_metrics"]["f1"],
        ),
        reverse=True,
    )
    selected = results[0]
    model = fitted_candidates[selected["model"]]
    threshold = selected["validation_threshold"]

    # Test labels are used only after the validation-only model and threshold are frozen.
    test_scores = model.predict_proba(X_test)[:, 1]
    test_predictions = (test_scores >= threshold).astype(int)
    test_metrics = evaluate_binary_predictions(y_test.to_numpy(), test_predictions, test_scores)

    report = {
        "dataset": "Kaggle credit-card fraud dataset",
        "feature_columns": features.columns.tolist(),
        "excluded_columns": ["Time", "Class"],
        "model_version": MODEL_VERSION,
        "selected_model": selected["model"],
        "selection_metric": "validation average precision; tie-break by validation F1",
        "threshold": {
            "value": threshold,
            "score_type": "uncalibrated positive-class model score",
            "selection": "maximize validation F1; tie-break by precision then fewer alerts",
            "test_labels_used_for_selection": False,
        },
        "partitions": partition_summary(target, partitions),
        "validation_comparison": results,
        "test_metrics": test_metrics,
        "caveat": (
            "Historical benchmark results do not establish live fraud-detection performance. "
            "Scores are not calibrated probabilities and flags require human review."
        ),
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "supervised_model_comparison_validation.json").write_text(
        json.dumps({
            "selection_metric": report["selection_metric"],
            "test_partition_used": False,
            "partitions": report["partitions"],
            "experiments": results,
            "selected_model": selected["model"],
        }, indent=2) + "\n",
        encoding="utf-8",
    )
    (REPORT_DIR / "latest_experiment.json").write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )

    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        "model": model,
        "metadata": {
            "modelVersion": MODEL_VERSION,
            "modelName": selected["model"],
            "featureColumns": features.columns.tolist(),
            "threshold": threshold,
            "scoreType": "uncalibrated positive-class model score",
            "selectionMetric": report["selection_metric"],
            "validationMetrics": selected["validation_metrics"],
            "testMetrics": test_metrics,
            "sklearnVersion": sklearn.__version__,
            "trainedAt": datetime.now(timezone.utc).isoformat(),
            "caveat": report["caveat"],
        },
    }
    joblib.dump(bundle, ARTIFACT_PATH, compress=3)
    print(f"Selected model: {selected['model']}")
    print(f"Test metrics: {json.dumps(test_metrics)}")
    print(f"Evaluation report: {REPORT_DIR / 'latest_experiment.json'}")
    print(f"Model artifact: {ARTIFACT_PATH}")


if __name__ == "__main__":
    main()
