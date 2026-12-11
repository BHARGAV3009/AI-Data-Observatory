# AIDO-ML handoff

## Current phase

Phases 1–5 and the local AIDO integration are complete as of 2026-11-28. Phase 1 closed after foundation verification; Phase 2 added the group-aware 60/20/20 split and metrics; Phase 3 selects thresholds on validation data; Phase 4 compared Isolation Forest configurations; Phase 5 compared supervised candidates and exported the selected model; the integration phase connected the artifact to an internal scoring service and AIDO's authenticated Fraud Detection workflow.

## Verified

- `src/models/isolation_forest.py` defines the model helpers once and exposes scoring, threshold prediction, and explicit prediction encoding for summaries.
- `preprocess_data()` accepts arbitrary feature names and supports explicit numeric and excluded columns.
- Duplicate feature/label investigation is reproducible with `scripts/investigate_conflicts.py`.
- Stage 1, Stage 2, summary, preprocessing, evaluation, and Python compilation checks pass. See `reports/PHASE1_FOUNDATION_REPORT.md` and `reports/PHASE2_EVALUATION_REPORT.md`.
- The deterministic group-aware split has no group overlap and preserves fraud labels in all three partitions for the supplied dataset.
- `train_isolation_forest.py` preserves the 200-tree unsupervised baseline evaluation and writes `reports/isolation_forest_final_experiment.json`.
- `compare_models.py` compares the 100- and 200-tree candidates on validation only and records the selected candidate in `reports/model_comparison_validation.json`.
- `train_model.py` compares class-weighted Logistic Regression and HistGradientBoosting using validation average precision/F1, selects a threshold on validation F1, evaluates the frozen candidate on test, and exports `artifacts/fraud_model.joblib`.
- `service/` loads the versioned artifact and exposes the internal FastAPI inference contract. AIDO authenticates the user and checks dataset ownership before calling it.
- A 550-row compatible local upload was scored through the running AIDO API and ML service; the UI displayed the model version and saved scan.
- The supplied credit-card CSV stays outside Git.

## Next phase gate

The local model/integration phase is complete. Before any real-world performance claim or financial use, evaluate on a fresh time window or independent dataset because the current shared test partition was already reported for the Isolation Forest baseline. Set an operational target, review calibration, then add artifact promotion, monitoring, drift alerts, and production deployment. See `reports/PHASE5_MODEL_INTEGRATION_REPORT.md`.

## Boundaries

- Preserve the supplied source dataset.
- Candidate and threshold selection must remain validation-only; report clearly that the test partition was already inspected in an earlier phase.
- Do not claim better performance without a clean, reproducible final evaluation.
- The inference model expects V1–V28 and Amount from the supplied Kaggle benchmark; it is not a general-purpose fraud detector for arbitrary uploaded data.
- Scores are uncalibrated and flagged rows require human review.
