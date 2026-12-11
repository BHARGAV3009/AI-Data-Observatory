"""Reproducible grouped train/validation/test splitting."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold


def make_feature_groups(features: pd.DataFrame) -> np.ndarray:
    """Assign the same integer group to identical feature rows."""
    return pd.factorize(pd.MultiIndex.from_frame(features), sort=False)[0]


def split_grouped_train_validation_test(
    features: pd.DataFrame,
    target: pd.Series,
    groups: np.ndarray | None = None,
    random_state: int = 42,
) -> dict[str, np.ndarray]:
    """Return deterministic, approximately 60/20/20 row indices.

    StratifiedGroupKFold first holds out one fifth for test, then holds out
    one quarter of the remaining rows for validation. No group can cross a
    partition. The returned indices are positional indices for ``iloc``.
    """
    if len(features) != len(target):
        raise ValueError("features and target must have the same number of rows")
    if len(features) < 10:
        raise ValueError("at least 10 rows are required for a 60/20/20 split")
    if groups is None:
        groups = make_feature_groups(features)
    groups = np.asarray(groups)
    if len(groups) != len(features):
        raise ValueError("groups must have the same number of entries as features")
    if pd.Series(groups).nunique() < 5:
        raise ValueError("at least five distinct groups are required")

    outer = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=random_state)
    train_validation, test = next(outer.split(features, target, groups))

    inner = StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=random_state + 1)
    relative_train, relative_validation = next(
        inner.split(
            features.iloc[train_validation],
            target.iloc[train_validation],
            groups[train_validation],
        )
    )
    train = train_validation[relative_train]
    validation = train_validation[relative_validation]

    partitions = {"train": train, "validation": validation, "test": test}
    group_sets = {name: set(groups[index]) for name, index in partitions.items()}
    if (group_sets["train"] & group_sets["validation"] or
            group_sets["train"] & group_sets["test"] or
            group_sets["validation"] & group_sets["test"]):
        raise RuntimeError("group leakage detected between partitions")
    return partitions


def split_temporal_grouped_train_validation_test(
    timestamps: pd.Series,
    groups: np.ndarray,
) -> tuple[dict[str, np.ndarray], dict]:
    """Make chronological 60/20/20 row partitions, purging groups crossing cuts.

    Identical feature groups that occur on both sides of a chronological cut
    are excluded entirely. This preserves temporal ordering and prevents
    duplicate-feature leakage. Returned indices are positional.
    """
    times = pd.to_numeric(pd.Series(timestamps), errors="coerce").to_numpy()
    groups = np.asarray(groups)
    if len(times) != len(groups):
        raise ValueError("timestamps and groups must have the same number of rows")
    if len(times) < 10 or not np.isfinite(times).all():
        raise ValueError("at least 10 rows with finite timestamps are required")
    if len(np.unique(times)) < 3:
        raise ValueError("at least three distinct timestamp values are required")

    chronological = np.argsort(times, kind="stable")
    first_cut = int(len(times) * 0.6)
    second_cut = int(len(times) * 0.8)
    if first_cut < 1 or second_cut <= first_cut or second_cut >= len(times):
        raise ValueError("could not form three non-empty temporal partitions")
    # Keep tied timestamps together; a row-position cut could otherwise put
    # transactions from the same instant in adjacent partitions.
    first_time = times[chronological[first_cut]]
    second_time = times[chronological[second_cut]]
    if first_time >= second_time:
        raise ValueError("timestamp ties prevent three ordered temporal partitions")
    raw = {
        "train": np.flatnonzero(times < first_time),
        "validation": np.flatnonzero((times >= first_time) & (times < second_time)),
        "test": np.flatnonzero(times >= second_time),
    }
    if any(len(indices) == 0 for indices in raw.values()):
        raise ValueError("timestamp ties prevent three non-empty temporal partitions")
    group_partition_count: dict[object, set[str]] = {}
    for name, indices in raw.items():
        for group in np.unique(groups[indices]):
            group_partition_count.setdefault(group, set()).add(name)
    crossing_groups = {
        group for group, names in group_partition_count.items() if len(names) > 1
    }
    partitions = {
        name: indices[~np.isin(groups[indices], list(crossing_groups))]
        for name, indices in raw.items()
    }
    if any(len(indices) == 0 for indices in partitions.values()):
        raise ValueError("duplicate-group purging emptied a temporal partition")

    group_sets = {name: set(groups[indices]) for name, indices in partitions.items()}
    if (group_sets["train"] & group_sets["validation"] or
            group_sets["train"] & group_sets["test"] or
            group_sets["validation"] & group_sets["test"]):
        raise RuntimeError("group leakage detected between temporal partitions")
    summary = {
        "method": "chronological timestamp-cut 60/20/20 with ties grouped and cross-boundary duplicate-group purge",
        "raw_records": {name: int(len(indices)) for name, indices in raw.items()},
        "retained_records": {name: int(len(indices)) for name, indices in partitions.items()},
        "purged_records": int(sum(map(len, raw.values())) - sum(map(len, partitions.values()))),
        "purged_groups": int(len(crossing_groups)),
        "time_ranges": {
            name: [float(np.min(times[indices])), float(np.max(times[indices]))]
            for name, indices in partitions.items()
        },
    }
    return partitions, summary


def partition_summary(target: pd.Series, partitions: dict[str, np.ndarray]) -> dict:
    """Report partition sizes and target distributions without fitting a model."""
    total = len(target)
    summary = {}
    for name, indices in partitions.items():
        labels = target.iloc[indices].value_counts(dropna=False).to_dict()
        summary[name] = {
            "records": int(len(indices)),
            "fraction": float(len(indices) / total) if total else 0.0,
            "class_counts": {str(label): int(count) for label, count in labels.items()},
        }
    return summary
