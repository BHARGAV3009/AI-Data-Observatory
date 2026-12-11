# Phase 5: supervised model and AIDO integration

Date: 2026-11-28

## Model comparison

The grouped train/validation/test split used in earlier phases was reused. The feature-identical records remain isolated between partitions. Two supervised baselines were trained on the training partition: class-weighted Logistic Regression and class-weighted HistGradientBoosting. The candidate was selected by validation average precision (tie-break by F1); each candidate's score cutoff was selected on validation F1. The selected model and cutoff were frozen before computing its test metrics.

| Candidate | Validation average precision | Validation F1 | Validation precision | Validation recall |
|---|---:|---:|---:|---:|
| Isolation Forest (200-tree baseline from Phase 4) | 0.1439 | 0.2842 | 0.2935 | 0.2755 |
| Balanced HistGradientBoosting (selected) | 0.7702 | 0.8367 | 0.8367 | 0.8367 |
| Balanced Logistic Regression | 0.7356 | 0.8211 | 0.8478 | 0.7959 |

The Isolation Forest row is the validation-only Phase 4 result on the same saved split; the new `train_model.py` run compares the supervised candidates and does not refit that baseline.

The final selected candidate was evaluated on 56,962 rows, including 99 fraud cases:

| Metric | Test result |
|---|---:|
| Precision | 0.8265 |
| Recall | 0.8182 (81 of 99 fraud cases) |
| F1 | 0.8223 |
| ROC AUC | 0.9455 |
| Average precision | 0.7486 |
| False positives / false negatives | 17 / 18 |

Threshold selection and supervised candidate selection did not use test labels. However, this same test partition had already been inspected in the earlier Isolation Forest phase. Treat these numbers as a benchmark result, not as a fresh blind confirmation. A time-based or independent dataset evaluation remains a release gate. The model score is not calibrated and is not a transaction probability.

## Artifact and inference contract

`train_model.py` saves `artifacts/fraud_model.joblib`, including the feature order, threshold, model name/version, training timestamp, library version, and evaluation metrics. The binary artifact and private CSV are excluded from Git; reports and code remain reproducible.

The FastAPI service exposes authenticated-through-AIDO health/readiness and internal scoring endpoints. It reads only UUID-named files from AIDO's shared upload volume, requires all 29 model features, ignores `Time` and `Class`, rejects missing/non-numeric values, and limits runs to 20,000 rows. The API enforces user ownership before making the internal request, persists scan summaries by owner, and returns only row numbers and model scores for the top candidates. The AIDO-ML port is not published by Compose.

## End-to-end verification

- A 550-row local smoke CSV with the required features was uploaded to AIDO and scored through the API and containerized AIDO-ML service; all rows were scored, 47 were flagged, and one saved scan was returned by history.
- The smoke fixture intentionally oversamples positive cases to exercise the end-to-end path; its 8.55% flagged rate is not representative and is not a model-quality metric.
- The signed-in Fraud Detection page displayed model readiness (`balanced_hist_gradient_boosting`, `fraud-v1`), required columns, the saved run, and its candidate rows.
- A second authenticated test account received a 404 when requesting a fraud scan for the first account's dataset; no scan data was returned.
- Inference unit tests verified artifact loading, the feature contract, optional `Class`/`Time` exclusion, invalid values, row numbering, and traversal-safe stored-file references.
- The private Kaggle CSV and derived smoke fixture remain local and are not included in the ML Docker build context or tracked artifacts.

## Remaining gates

1. Evaluate on a new time window or independent labeled dataset and set acceptable precision/recall targets before use.
2. Add probability calibration only if the UI is intended to show probabilities; otherwise keep model scores labeled as uncalibrated ranking signals.
3. Add controlled artifact promotion/versioning, drift/quality monitoring, and operational alerting before production use.
4. Keep the model's scope limited to the Kaggle feature contract until it is trained and validated for another dataset.
