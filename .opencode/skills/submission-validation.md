---
name: Submission Validation
description: Validate submission format against sample (rows, columns, dtypes, NaN/inf, ranges) and check prediction sanity and reproducibility before every submission; use pre-submission every time
---

# Skill: Submission Validation

## Purpose
Comprehensive pre-submission validation to prevent format errors, leakage, and rule violations.

## When to Use
- Before EVERY submission (Commander + Validation Auditor)
- Automated in submission pipeline
- Final competition audit

## Methodology

### 1. Format Validation
- **Schema:** Matches sample_submission.csv exactly (columns, order, dtypes)
- **Shape:** Correct number of rows (test set size)
- **Values:** No NaN, no inf, valid ranges (probabilities [0,1], class labels in set)
- **Encoding:** UTF-8, no BOM, correct delimiter
- **Size:** Within competition file size limit

### 2. Content Validation
- **Leakage Check:** Submission Validation skill runs Leakage Detection on predictions
  - Adversarial validation: train preds vs test preds distinguishable?
  - Impossible certainty (all 0.999 or 0.001) → check
  - Correlation with test features (if available) → check
- **Distribution Check:** Prediction distribution matches validation expectations
  - Mean, std, quantiles vs. CV OOF predictions
  - Class balance (classification) matches expectation
- **Calibration Check:** ECE on validation hold-out < 0.01

### 3. Rule Compliance Validation
- **External Data:** No features from unauthorised sources (audit trail)
- **Pre-trained Models:** License compliance verified (Apache 2.0, MIT, Kaggle-approved)
- **Submission Limits:** Daily/weekly limits not exceeded
- **Team Rules:** Single account, declared team members
- **Code Requirements:** Notebook runtime, reproducibility met (if required)

### 4. Reproducibility Validation
- **Model Artifacts:** All model files present, loadable, produce identical predictions
- **Environment:** Dockerfile / environment.yml builds successfully
- **Inference Script:** Runs end-to-end on raw test data → submission
- **Random Seeds:** All seeds fixed and documented
- **Hardware:** CPU/GPU inference consistent (tested)

### 5. Stress Testing (Red Team)
- **Perturbation Test:** Add Gaussian noise to test features → prediction stability
- **Edge Cases:** Empty/extreme feature values → no crashes
- **Adversarial Examples:** FGSM/PGD on differentiable models → robustness
- **Distribution Shift:** Simulated covariate shift → graceful degradation

### 6. Submission Package
```
submission_<competition>_v{version}/
├── submission.csv              # Final submission file
├── SUBMISSION_VALIDATION.md    # This validation report
├── reproducibility/
│   ├── Dockerfile
│   ├── environment.yml
│   ├── inference.py
│   └── model_artifacts/        # All model files
├── validation/
│   ├── format_check.json
│   ├── content_check.json
│   ├── leakage_check.json
│   ├── rule_compliance.json
│   └── stress_test.json
└── lineage/
    ├── experiment_ids.json     # All parent experiments
    ├── feature_version.json
    └── data_hashes.json
```

### 7. Approval Gates
| Gate | Validator | Pass Criteria |
|------|-----------|---------------|
| Format | Automated | All checks pass |
| Content | Validation Auditor | No leakage, distribution OK |
| Rules | Commander + Auditor | Zero violations |
| Reproducibility | Experiment Manager | Full reproduction successful |
| Stress Test | Red Team | No critical vulnerabilities |

### 8. Output
- SUBMISSION_VALIDATION.md with all gate results
- Commander sign-off required
- Submission only after ALL gates pass

## Integration
- Automated in CI/CD pipeline
- Commander triggers, Validation Auditor reviews, Red Team stress-tests
- Failed gate = blocked submission, logged in DECISION_LOG.md
- Successful submission logged in RESOURCE_REPORT.md