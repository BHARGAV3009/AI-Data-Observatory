"""Tests for group-safe splits and reusable evaluation metrics."""

import numpy as np
import pandas as pd

from src.evaluation.metrics import evaluate_binary_predictions, select_threshold_by_f1
from src.evaluation.splitting import (
    make_feature_groups,
    partition_summary,
    split_grouped_train_validation_test,
    split_temporal_grouped_train_validation_test,
)


def sample_data():
    group_labels = np.array([0] * 70 + [1] * 30)
    group_ids = np.repeat(np.arange(len(group_labels)), 2)
    target = pd.Series(np.repeat(group_labels, 2))
    features = pd.DataFrame({
        "signal": np.repeat(np.arange(len(group_labels)), 2),
        "amount": np.repeat(group_labels * 100 + np.arange(len(group_labels)), 2),
    })
    return features, target, group_ids


def test_split_is_deterministic_disjoint_and_approximately_60_20_20():
    features, target, groups = sample_data()
    first = split_grouped_train_validation_test(features, target, groups)
    second = split_grouped_train_validation_test(features, target, groups)
    assert all(np.array_equal(first[key], second[key]) for key in first)
    assert [len(first[key]) for key in ("train", "validation", "test")] == [120, 40, 40]
    seen = [set(groups[first[key]]) for key in ("train", "validation", "test")]
    assert not (seen[0] & seen[1] or seen[0] & seen[2] or seen[1] & seen[2])
    summary = partition_summary(target, first)
    assert sum(item["records"] for item in summary.values()) == len(target)
    assert all(set(item["class_counts"]) == {"0", "1"} for item in summary.values())


def test_default_groups_are_built_from_identical_feature_rows():
    features, target, _ = sample_data()
    groups = make_feature_groups(features)
    partitions = split_grouped_train_validation_test(features, target, random_state=7)
    assert len(np.unique(groups)) == 100
    assert set(groups[partitions["train"]]).isdisjoint(groups[partitions["test"]])


def test_temporal_split_orders_partitions_and_purges_boundary_groups():
    times = pd.Series(range(20))
    features = pd.DataFrame({"x": range(20)})
    features.loc[12, "x"] = features.loc[11, "x"]
    groups = make_feature_groups(features)
    partitions, summary = split_temporal_grouped_train_validation_test(times, groups)
    seen = [set(groups[partitions[key]]) for key in ("train", "validation", "test")]
    assert not (seen[0] & seen[1] or seen[0] & seen[2] or seen[1] & seen[2])
    assert max(times.iloc[partitions["train"]]) < min(times.iloc[partitions["validation"]])
    assert max(times.iloc[partitions["validation"]]) < min(times.iloc[partitions["test"]])
    assert summary["purged_records"] > 0


def test_temporal_split_rejects_nonfinite_timestamp():
    try:
        split_temporal_grouped_train_validation_test(
            pd.Series([0, 1, 2, 3, 4, 5, 6, 7, 8, float("nan")]), np.arange(10)
        )
    except ValueError:
        return
    raise AssertionError("non-finite timestamps must be rejected")


def test_evaluation_returns_binary_metrics_and_rank_metrics():
    result = evaluate_binary_predictions(
        np.array([0, 0, 1, 1]),
        np.array([0, 1, 1, 1]),
        np.array([0.1, 0.8, 0.7, 0.9]),
    )
    assert result["confusion_matrix"] == [[1, 1], [0, 2]]
    assert result["precision"] == 2 / 3
    assert result["recall"] == 1.0
    assert "average_precision" in result


def test_threshold_is_selected_by_validation_f1():
    labels = np.array([1, 1, 0, 0])
    scores = np.array([0.1, 0.2, 0.8, 0.9])
    threshold, metrics = select_threshold_by_f1(labels, scores)
    assert threshold > 0.2
    assert threshold <= 0.8
    assert metrics["f1"] == 1.0

    for invalid_labels, invalid_scores in (([], []), ([0, 0], [0.1, 0.2]), ([0, 1], [0.1])):
        try:
            select_threshold_by_f1(np.asarray(invalid_labels), np.asarray(invalid_scores))
        except ValueError:
            continue
        raise AssertionError("invalid validation data must be rejected")


if __name__ == "__main__":
    test_split_is_deterministic_disjoint_and_approximately_60_20_20()
    test_default_groups_are_built_from_identical_feature_rows()
    test_temporal_split_orders_partitions_and_purges_boundary_groups()
    test_temporal_split_rejects_nonfinite_timestamp()
    test_evaluation_returns_binary_metrics_and_rank_metrics()
    test_threshold_is_selected_by_validation_f1()
    print("All evaluation tests passed.")
