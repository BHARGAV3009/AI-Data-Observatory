# Phase 2 and 3 Evaluation Report

Date: 2026-11-28

This report preserves the original 100-tree baseline evaluated during Phase 3. The later validation-only comparison and selected 200-tree evaluation are documented in `reports/PHASE4_MODEL_COMPARISON_REPORT.md` and `reports/isolation_forest_final_experiment.json`.

## Split and leakage controls

`src/evaluation/splitting.py` assigns identical feature vectors to the same group, then uses deterministic `StratifiedGroupKFold` passes for an approximately 60/20/20 split. For the supplied credit-card file, the split contains:

| Partition | Rows | Genuine | Fraud | Fraction |
|---|---:|---:|---:|---:|
| Train | 170,884 | 170,589 | 295 | 60.00% |
| Validation | 56,961 | 56,863 | 98 | 20.00% |
| Test | 56,962 | 56,863 | 99 | 20.00% |

The three pairwise group intersections were all zero. The model fits only on the genuine training rows.

## Threshold selection and final test

`train_isolation_forest.py` selects a decision-score threshold that maximizes F1 on validation; ties prefer higher precision and then fewer alerts. The test labels are not used to pick this threshold. The selected threshold was `-0.1562043725351033`.

| Metric | Validation at selected threshold | Test at frozen threshold |
|---|---:|---:|
| Precision | 0.2261 | 0.1923 |
| Recall | 0.2653 | 0.2020 |
| F1 | 0.2441 | 0.1970 |
| ROC AUC | 0.9523 | 0.9577 |
| Average precision | 0.1137 | 0.0968 |
| False positives | 89 | 84 |
| False negatives | 72 | 79 |

The high ROC AUC coexists with low average precision because fraud is rare. This benchmark baseline has limited recall at the validation-selected cutoff and must not be described as production-ready or as improved over another model. The full parameters, class counts and confusion matrices are in `reports/isolation_forest_final_experiment.json`.

## Verification

- `python -m tests.test_evaluation`: passed, including deterministic split, group-isolation, evaluation metrics and validation-threshold selection cases.
- `python prepare_dataset.py`: passed; reported 0 groups crossing any partition.
- `python train_isolation_forest.py`: reproduces and writes the Isolation Forest experiment JSON report.
- Stage 1, Stage 2, summary, and preprocessing test scripts passed in the final verification run.
- `python -m compileall -q src tests train_isolation_forest.py prepare_dataset.py scripts`: passed.

## Next work

The supervised model comparison and local inference integration are complete in `reports/PHASE5_MODEL_INTEGRATION_REPORT.md`. A fresh dataset/time-window benchmark and production monitoring remain.
