# AIDO-ML

Reusable Python data preparation utilities and a credit-card fraud-detection experiment for the AI Data Observatory portfolio project.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The Kaggle credit-card file belongs at `data/creditcard.csv`; it is intentionally excluded from version control. Never commit the source dataset.

## Foundation checks

Run these from the AIDO-ML directory:

```powershell
python -m tests.test_stage1
python -m tests.test_stage2
python -m tests.test_summarize
python -m tests.test_preprocess_data
python -m tests.test_evaluation
python -m unittest tests.test_inference
python -m compileall -q src service tests train_model.py train_isolation_forest.py prepare_dataset.py scripts
python scripts/investigate_conflicts.py
```

The Phase 1 investigation and verification are recorded in `reports/PHASE1_FOUNDATION_REPORT.md` and `reports/HANDOFF.md`.

## Fraud model training and export

Feature-identical records are grouped so they cannot leak across data partitions. The split is 60% training, 20% validation, and 20% test. `train_model.py` compares class-weighted Logistic Regression and HistGradientBoosting on validation average precision, with validation F1 as a tie-break. It selects the decision threshold on validation F1, then evaluates the frozen choice on the held-out test partition. That test partition was already inspected for the earlier Isolation Forest benchmark, so these metrics are not a fresh blind confirmation. The script writes `reports/supervised_model_comparison_validation.json`, `reports/latest_experiment.json`, and `artifacts/fraud_model.joblib`.

The original `compare_models.py` experiment remains as the unsupervised Isolation Forest comparison between 100 and 200 trees. Reproduce its final evaluation with `python train_isolation_forest.py`; it writes `reports/isolation_forest_final_experiment.json`. The web app's general-purpose anomaly scan remains a separate workflow from this labeled fraud classifier.

For a chronological holdout on the dataset's `Time` field, run `python evaluate_temporal.py`. It trains the existing HistGradientBoosting candidate on the earliest 60%, selects a threshold on the next 20%, and evaluates once on the latest 20%, keeping tied timestamps together. Feature-identical groups crossing a partition boundary are purged to prevent duplicate leakage. The report is written to `reports/temporal_model_evaluation.json`; this does not overwrite or promote the service artifact. The dataset is still the same historical source, and its `Time` order is not independent live-period evidence.

Current supervised run: balanced HistGradientBoosting won validation selection (average precision 0.7702, F1 0.8367). Its shared benchmark test results are F1 0.8223, recall 0.8182, and precision 0.8265. The test partition was already inspected in the earlier Isolation Forest phase; use fresh data/time periods before making real-world performance claims. Full metrics and caveats are in `reports/PHASE5_MODEL_INTEGRATION_REPORT.md`.

## Run the AIDO-ML scoring service

Install the runtime dependencies and train the artifact first:

```powershell
python -m pip install -r service-requirements.txt
python train_model.py
uvicorn service.app:app --host 127.0.0.1 --port 8001
```

The service reports model readiness at `GET /health`. Its internal `POST /predict` accepts an AIDO-generated CSV storage filename; the service reads from AIDO's shared upload directory. In local development from the integrated repository's `AIDO-ML` folder, set `AIDO_UPLOADS_DIR` to `../server/uploads`. The inference service expects the exact `featureColumns` exposed by `/health`, rejects blank or non-numeric values, and caps each request at 20,000 rows. After retraining while using Docker Compose, restart the `ml` service so it reloads the new artifact: `docker compose restart ml`. The API connection, persisted run schema, and score caveats are documented in `reports/INTEGRATION_CONTRACT.md`.

`tests.test_inference` checks artifact loading, feature validation, and the service's safe-file contract. Run it with `python -m unittest tests.test_inference`.

To create a local-only CSV for a full AIDO smoke test, run `python scripts/create_integration_fixture.py`; it writes `artifacts/aido_integration_fixture.csv` from the private source data and is excluded from Git. Upload it only to your local AIDO instance.

This is a portfolio experiment on one anonymized, historical dataset. Its results do not establish live fraud-detection performance or readiness for financial use.
