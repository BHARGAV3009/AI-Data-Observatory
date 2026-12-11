"""Report duplicate feature groups and whether any have conflicting labels."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "creditcard.csv"


def main() -> None:
    if not DATASET.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET}")

    frame = pd.read_csv(DATASET)
    feature_columns = [f"V{i}" for i in range(1, 29)] + ["Amount"]
    missing = set(feature_columns + ["Class"]) - set(frame.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    grouped = frame.groupby(feature_columns, dropna=False, sort=False)["Class"]
    label_counts = grouped.nunique(dropna=False)
    conflicting = label_counts[label_counts > 1]
    group_sizes = grouped.size()
    repeated = group_sizes[group_sizes > 1]

    print(f"Total records: {len(frame):,}")
    print(f"Unique feature groups: {len(label_counts):,}")
    print(f"Groups with multiple records: {len(repeated):,}")
    print(f"Groups with conflicting Class labels: {len(conflicting):,}")
    print(f"Records in conflicting groups: {int(repeated.reindex(conflicting.index).sum()):,}")
    if not conflicting.empty:
        print("Example conflicting groups:")
        print(conflicting.head(10).to_string())


if __name__ == "__main__":
    main()
