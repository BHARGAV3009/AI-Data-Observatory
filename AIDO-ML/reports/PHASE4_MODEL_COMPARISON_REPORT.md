# Phase 4 Model Comparison Report

Date: 2026-11-28

## Comparison design

Two Isolation Forest configurations used the same fixed group-aware partitions, trained only on genuine training rows, and were compared on validation average precision (tie-break by validation F1). Thresholds were independently selected by validation F1. The test partition and labels were not read by `compare_models.py`.

| Trees | Validation AP | Validation F1 | Validation precision | Validation recall |
|---:|---:|---:|---:|---:|
| 100 | 0.1137 | 0.2441 | 0.2261 | 0.2653 |
| 200 | 0.1439 | 0.2842 | 0.2935 | 0.2755 |

The 200-tree candidate ranked higher on validation AP and was selected for the final run. Full validation results are in `reports/model_comparison_validation.json`.

## Selected candidate test result

`train_isolation_forest.py` uses 200 trees, selects the threshold `-0.1601215317834994` on validation, then evaluates that frozen threshold on the test partition:

| Metric | Test |
|---|---:|
| Precision | 0.2561 |
| Recall | 0.2121 |
| F1 | 0.2320 |
| ROC AUC | 0.9566 |
| Average precision | 0.1179 |
| False positives | 61 |
| False negatives | 78 |

The threshold and model candidate were not selected using test labels. Results remain limited to this historical benchmark; a recall near 21% is not a production-ready fraud detector. The test partition has now been inspected in a later supervised model phase, so use a fresh dataset/time window for a blind confirmation.

## Verification

- `python compare_models.py`: completed; wrote the validation-only comparison report.
- `python train_isolation_forest.py`: writes `reports/isolation_forest_final_experiment.json` for the selected 200-tree candidate.
- Group overlaps remain zero across train, validation and test.
- Existing Stage 1, Stage 2, preprocessing, summary, split, threshold, and syntax checks passed in the final verification run.

## Remaining work

The AIDO integration now uses a supervised HistGradientBoosting artifact; see `reports/PHASE5_MODEL_INTEGRATION_REPORT.md`. Evaluate on an additional time-based or independently sourced dataset, add controlled artifact promotion and monitoring, and define production operating targets before financial use.
