"""Reproduce the original validation-tuned Isolation Forest experiment."""

import json
from pathlib import Path

import pandas as pd

from src.evaluation.metrics import evaluate_binary_predictions, select_threshold_by_f1
from src.evaluation.splitting import (
    make_feature_groups,
    partition_summary,
    split_grouped_train_validation_test,
)
from src.models.isolation_forest import (
    create_isolation_forest,
    get_anomaly_scores,
    predict_with_threshold,
    train_isolation_forest,
)


def main() -> None:
    frame = pd.read_csv("data/creditcard.csv")
    missing = {"Class", "Time"} - set(frame.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    features = frame.drop(columns=["Class", "Time"])
    target = frame["Class"].astype(int)
    partitions = split_grouped_train_validation_test(
        features, target, make_feature_groups(features)
    )
    train_idx, validation_idx, test_idx = (
        partitions["train"], partitions["validation"], partitions["test"]
    )
    X_train, y_train = features.iloc[train_idx], target.iloc[train_idx]
    X_validation, y_validation = features.iloc[validation_idx], target.iloc[validation_idx]
    X_test, y_test = features.iloc[test_idx], target.iloc[test_idx]

    model = create_isolation_forest(n_estimators=200, random_state=42)
    genuine_training_rows = X_train[y_train == 0]
    if genuine_training_rows.empty:
        raise ValueError("The training partition contains no genuine records.")
    train_isolation_forest(model, genuine_training_rows)

    validation_scores = get_anomaly_scores(model, X_validation)
    threshold, _ = select_threshold_by_f1(y_validation.to_numpy(), validation_scores)
    test_scores = get_anomaly_scores(model, X_test)
    test_predictions = predict_with_threshold(test_scores, threshold=threshold)
    validation_predictions = predict_with_threshold(validation_scores, threshold)

    report = {
        "dataset": "Kaggle credit-card fraud dataset",
        "model": "IsolationForest",
        "model_parameters": {"n_estimators": 200, "contamination": "auto", "random_state": 42},
        "training_genuine_rows": int(len(genuine_training_rows)),
        "partitions": partition_summary(target, partitions),
        "threshold": {
            "value": threshold,
            "selection": "maximize validation F1; tie-break by precision then fewer alerts",
            "test_labels_used_for_selection": False,
        },
        "validation_metrics": evaluate_binary_predictions(y_validation, validation_predictions, -validation_scores),
        "test_metrics": evaluate_binary_predictions(y_test, test_predictions, -test_scores),
        "limitation": "Historical benchmark results do not establish live fraud-detection performance.",
    }
    report_path = Path("reports/isolation_forest_final_experiment.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Saved Isolation Forest evaluation to {report_path}")


if __name__ == "__main__":
    main()
