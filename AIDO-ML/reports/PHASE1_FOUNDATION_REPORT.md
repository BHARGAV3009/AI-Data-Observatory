# Phase 1 Foundation Report

Date: 2026-11-28

## Scope and result

Phase 1 foundation verification is complete. This phase did not create a validation partition, tune thresholds, compare models, or start API/dashboard work.

## Changes verified

- Corrected Python ignore rules while preserving source, tests, reports, and requirements.
- Added the model package initializer.
- Added a reusable Isolation Forest score function and explicit threshold-prediction summary encoding.
- Generalized `preprocess_data()` so it does not assume `age`, `salary`, or `id` columns.
- Added targeted summary and preprocessing regression checks.
- Added a reproducible conflicting-label investigation script; its results are recorded below.

## Conflicting-label investigation

Run `python scripts/investigate_conflicts.py` from this project directory. The script uses the 29 feature columns `V1`–`V28` and `Amount`, grouped against `Class`; it does not alter or remove records.

Observed output on the supplied dataset: 284,807 records; 275,663 unique feature groups; 5,149 groups with multiple records; zero conflicting label groups; zero records in conflicting groups. This is a reproducible property of this file, not a guarantee about future datasets.

## Verification commands and outcomes

Run from the AIDO-ML project root with its `.venv` active:

| Command | Result |
|---|---|
| `python -m tests.test_stage1` | Passed; all 18 pipeline checks completed |
| `python -m tests.test_stage2` | Passed; model prediction/summary example completed |
| `python -m tests.test_summarize` | Passed; 11 reported checks |
| `python -m tests.test_preprocess_data` | Passed; 5 cases |
| `python -m compileall -q src tests train_model.py prepare_dataset.py` | Passed |
| `python scripts/investigate_conflicts.py` | Passed; zero conflicting-label groups |

## Limitations

- The Stage 1/Stage 2 files are demonstration scripts, not yet pytest-style automated suites.
- No clean validation partition or final test-only evaluation exists yet.
- Threshold selection and comparison of model experiments remain out of scope until Phase 2 and Phase 3.
- This report does not claim improved model performance.

## Recommended next phase

Implement the train/validation/test split with group isolation and class-distribution reporting. Keep all threshold selection on validation data; evaluate once on the untouched test partition after choices are frozen.
