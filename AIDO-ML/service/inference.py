"""Shared fraud model loading and scoring functions."""

from __future__ import annotations

import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

MAX_SCORING_ROWS = 20_000
FILE_NAME_PATTERN = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.csv$")


def load_model_bundle(artifact_path: str | Path) -> dict:
    path = Path(artifact_path)
    if not path.is_file():
        raise FileNotFoundError(f"Fraud model artifact not found: {path}")
    bundle = joblib.load(path)
    metadata = bundle.get("metadata", {})
    if not bundle.get("model") or not metadata.get("featureColumns") or "threshold" not in metadata:
        raise ValueError("Fraud model artifact is missing its model contract metadata.")
    return bundle


def score_frame(frame: pd.DataFrame, bundle: dict) -> dict:
    metadata = bundle["metadata"]
    feature_columns = metadata["featureColumns"]
    missing = [column for column in feature_columns if column not in frame.columns]
    if missing:
        raise ValueError(f"Dataset is missing required fraud model features: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("Dataset contains no rows to score.")
    if len(frame) > MAX_SCORING_ROWS:
        raise ValueError(f"Fraud scoring is limited to {MAX_SCORING_ROWS:,} rows per run.")

    features = frame.loc[:, feature_columns].apply(pd.to_numeric, errors="coerce")
    values = features.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Fraud model features must contain finite numeric values without blanks.")

    scores = bundle["model"].predict_proba(features)[:, 1]
    threshold = float(metadata["threshold"])
    flagged_indices = np.flatnonzero(scores >= threshold)
    ranked = sorted(flagged_indices, key=lambda index: scores[index], reverse=True)[:50]
    return {
        "modelName": metadata["modelName"],
        "modelVersion": metadata["modelVersion"],
        "featureColumns": feature_columns,
        "rowsScored": int(len(frame)),
        "flaggedCount": int(len(flagged_indices)),
        "flaggedRate": round(float(len(flagged_indices) / len(frame) * 100), 2),
        "threshold": threshold,
        "topCandidates": [
            {"rowNumber": int(index + 2), "modelScore": float(scores[index])}
            for index in ranked
        ],
        "caveat": metadata["caveat"],
    }


def score_uploaded_file(file_name: str, uploads_dir: str | Path, bundle: dict) -> dict:
    if not FILE_NAME_PATTERN.fullmatch(file_name):
        raise ValueError("Invalid stored dataset reference.")
    root = Path(uploads_dir).resolve()
    file_path = (root / file_name).resolve()
    if file_path.parent != root or not file_path.is_file():
        raise FileNotFoundError("Uploaded dataset was not found in the shared storage volume.")
    frame = pd.read_csv(file_path)
    return score_frame(frame, bundle)
