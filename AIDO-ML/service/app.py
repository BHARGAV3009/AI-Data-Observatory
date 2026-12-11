"""Internal FastAPI inference service for the AIDO fraud review workflow."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from service.inference import load_model_bundle, score_uploaded_file

MODEL_PATH = os.environ.get("FRAUD_MODEL_PATH", "artifacts/fraud_model.joblib")
UPLOADS_DIR = os.environ.get("AIDO_UPLOADS_DIR", "/app/uploads")

app = FastAPI(title="AIDO-ML Fraud Scoring Service", version="1.0.0")
bundle = None


class PredictionRequest(BaseModel):
    fileName: str = Field(min_length=40, max_length=40)


@app.on_event("startup")
def load_artifact() -> None:
    global bundle
    try:
        bundle = load_model_bundle(MODEL_PATH)
    except (FileNotFoundError, ValueError) as error:
        raise RuntimeError(str(error)) from error


@app.get("/health")
def health() -> dict:
    if bundle is None:
        raise HTTPException(status_code=503, detail="Fraud model is not loaded.")
    metadata = bundle["metadata"]
    return {
        "status": "ok",
        "modelVersion": metadata["modelVersion"],
        "modelName": metadata["modelName"],
        "featureColumns": metadata["featureColumns"],
        "maxRows": 20_000,
        "caveat": metadata["caveat"],
    }


@app.post("/predict")
def predict(request: PredictionRequest) -> dict:
    if bundle is None:
        raise HTTPException(status_code=503, detail="Fraud model is not loaded.")
    try:
        return score_uploaded_file(request.fileName, Path(UPLOADS_DIR), bundle)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except (ValueError, pd.errors.ParserError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
