"""Exploratory Isolation Forest scan for a single uploaded numeric dataset."""

import json
import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def scan_dataset(frame: pd.DataFrame, columns: list[str]) -> dict:
    if len(frame) < 20:
        raise ValueError("An anomaly scan requires at least 20 rows.")
    if len(columns) < 2:
        raise ValueError("Select at least two numeric columns.")
    if len(set(columns)) != len(columns) or any(column not in frame.columns for column in columns):
        raise ValueError("Selected columns must be unique columns in the uploaded dataset.")

    numeric = frame[columns].apply(pd.to_numeric, errors="coerce")
    invalid = [column for column in columns if numeric[column].notna().sum() == 0]
    if invalid:
        raise ValueError(f"Selected columns contain no numeric values: {invalid}")
    medians = numeric.median()
    numeric = numeric.fillna(medians)
    if numeric.isna().any().any() or not np.isfinite(numeric.to_numpy()).all():
        raise ValueError("Selected data contains values that cannot be imputed or scored.")

    model = IsolationForest(n_estimators=100, contamination="auto", random_state=42, n_jobs=-1)
    predictions = model.fit_predict(numeric)
    scores = model.decision_function(numeric)
    anomaly_indices = np.flatnonzero(predictions == -1)
    ranked = sorted(anomaly_indices, key=lambda index: scores[index])[:10]
    return {
        "model": "IsolationForest",
        "rowsScanned": int(len(frame)),
        "columns": columns,
        "anomalyCount": int(len(anomaly_indices)),
        "anomalyRate": round(float(len(anomaly_indices) / len(frame) * 100), 2),
        "decisionThreshold": float(model.offset_),
        "sampleAnomalies": [
            {"rowNumber": int(index + 2), "score": float(scores[index])}
            for index in ranked
        ],
        "caveat": "Exploratory outlier flags are not fraud labels or proof of errors. Scores are lower for more unusual rows.",
    }


def main() -> None:
    try:
        request = json.load(sys.stdin)
        from io import StringIO

        frame = pd.read_csv(StringIO(request["csv"]))
        result = scan_dataset(frame, request["columns"])
        json.dump(result, sys.stdout)
        sys.stdout.write("\n")
    except Exception as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2) from error


if __name__ == "__main__":
    main()
