# AIDO-ML service contract

The fraud model is exported by `train_model.py` to `artifacts/fraud_model.joblib`. The artifact is intentionally excluded from Git because it is a generated binary tied to the installed scikit-learn version; the evaluation report and training code are the reproducible source of truth.

The inference service exposes an internal `GET /health` and `POST /predict`. AIDO authenticates the user, verifies dataset ownership, and sends only the generated storage filename to the ML service. The ML service reads the CSV from the shared read-only upload volume. The service requires the trained feature columns `V1`–`V28` and `Amount`, ignores `Time` and `Class`, rejects missing/non-numeric features, and caps scoring at 20,000 rows per request. Only summary data and up to 50 flagged row numbers/scores return to AIDO; raw row values are not persisted in scan history.

The threshold is selected on validation F1 after candidate selection by validation average precision. `modelScore` is an uncalibrated model output, not a probability of fraud. Flags are candidates for human review, not a decision or proof of fraud.

## Run locally

1. Put the source file at `data/creditcard.csv` (the file is private and excluded from Git).
2. Install the Python environment using the README instructions.
3. Run `python train_model.py` to compare the supervised baselines, write reports, and export the artifact.
4. Install `service-requirements.txt`, then run `uvicorn service.app:app --host 127.0.0.1 --port 8001`.
5. Set `FRAUD_SERVICE_URL=http://127.0.0.1:8001` in `server/.env.local` and run AIDO.

The AIDO Compose stack builds this service from the repository's `AIDO-ML` folder, mounts the generated model artifact read-only, and shares uploaded CSV storage read-only. The ML service port is not published on the host.

## Model limitations

This model is trained on one historical Kaggle benchmark with PCA-derived features. It is not a general-purpose fraud model for arbitrary financial data. AIDO requires matching feature columns before enabling the scoring action. A second independent dataset, calibration, operational target metrics, and a production monitoring plan are still needed before real-world use.
