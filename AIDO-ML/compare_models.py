"""Compare fixed Isolation Forest configurations using validation data only."""

import json
from pathlib import Path

import pandas as pd

from src.evaluation.metrics import evaluate_binary_predictions, select_threshold_by_f1
from src.evaluation.splitting import make_feature_groups, partition_summary, split_grouped_train_validation_test
from src.models.isolation_forest import create_isolation_forest, predict_with_threshold, train_isolation_forest, get_anomaly_scores


def main() -> None:
    frame = pd.read_csv("data/creditcard.csv")
    features = frame.drop(columns=["Class", "Time"])
    target = frame["Class"].astype(int)
    partitions = split_grouped_train_validation_test(
        features,
        target,
        make_feature_groups(features),
        random_state=42,
    )
    train_idx = partitions["train"]
    validation_idx = partitions["validation"]
    X_train = features.iloc[train_idx]
    y_train = target.iloc[train_idx]
    X_validation = features.iloc[validation_idx]
    y_validation = target.iloc[validation_idx]
    X_train_normal = X_train[y_train == 0]

    results = []
    for n_estimators in (100, 200):
        model = create_isolation_forest(
            n_estimators=n_estimators,
            contamination="auto",
            random_state=42,
        )
        train_isolation_forest(model, X_train_normal)
        scores = get_anomaly_scores(model, X_validation)
        threshold, _ = select_threshold_by_f1(y_validation.to_numpy(), scores)
        predictions = predict_with_threshold(scores, threshold)
        metrics = evaluate_binary_predictions(y_validation, predictions, -scores)
        results.append({
            "model": "IsolationForest",
            "n_estimators": n_estimators,
            "contamination": "auto",
            "random_state": 42,
            "validation_threshold": threshold,
            "validation_metrics": metrics,
        })
        print(f"{n_estimators} trees: AP={metrics['average_precision']:.6f}, F1={metrics['f1']:.6f}")

    results.sort(
        key=lambda result: (
            result["validation_metrics"]["average_precision"],
            result["validation_metrics"]["f1"],
        ),
        reverse=True,
    )
    report = {
        "selection_metric": "validation average precision; tie-break by validation F1",
        "test_partition_used": False,
        "partitions": partition_summary(target, partitions),
        "experiments": results,
        "selected_validation_candidate": results[0]["n_estimators"],
        "caveat": "Validation comparison only; a separate final test evaluation is required before performance claims.",
    }
    output = Path("reports/model_comparison_validation.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Saved validation-only comparison to {output}")


if __name__ == "__main__":
    main()
