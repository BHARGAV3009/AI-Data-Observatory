"""Create an untracked held-out CSV fixture for local AIDO integration smoke tests."""

from pathlib import Path

import pandas as pd


def main() -> None:
    source = Path("data/creditcard.csv")
    if not source.is_file():
        raise FileNotFoundError(f"Place the private source dataset at {source} first.")
    frame = pd.read_csv(source)
    positives = frame[frame["Class"] == 1].sample(n=min(50, int((frame["Class"] == 1).sum())), random_state=42)
    negatives = frame[frame["Class"] == 0].sample(n=min(500, int((frame["Class"] == 0).sum())), random_state=42)
    fixture = pd.concat([positives, negatives]).sample(frac=1, random_state=42)
    output = Path("artifacts/aido_integration_fixture.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    fixture.to_csv(output, index=False)
    print(f"Wrote local-only integration smoke fixture: {output} ({len(fixture):,} rows; labels remain in the CSV but are ignored by inference).")


if __name__ == "__main__":
    main()
