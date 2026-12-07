---
name: Statistical Validation
description: Apply the full validation hierarchy (CV, hold-out, multi-seed, adversarial, stress test) with significance tests, bootstrap CIs and calibration checks; use before trusting any claimed improvement
---

# Skill: Statistical Validation

## Purpose
Rigorous statistical validation exceeding competition requirements.

## When to Use
- Every model evaluation (Validation Auditor)
- Before promoting any experiment (Experiment Manager)
- Pre-submission final validation (Commander)
- Red Team stress testing

## Methodology

### 1. Validation Hierarchy (Mandatory Order)
1. **Internal CV:** Stratified/Group/TimeSeries K-Fold (n=5-10)
2. **Hold-out Validation:** 10-20% held out from start, never used for tuning
3. **Multi-Seed CV:** Repeat CV with 5-10 different seeds
4. **Adversarial Validation:** Train/test distribution shift detection
5. **Red Team Stress Test:** Adversarial perturbations, edge cases

### 2. Internal CV Standards
- **Splits:** 5-10 folds, stratified by target (classification) or target bins (regression)
- **Groups:** GroupKFold if groups exist (user, session, time)
- **Time:** TimeSeriesSplit with gap if temporal
- **Reporting:** Mean ± std, per-fold scores, 95% CI (bootstrap)
- **Statistical Test:** Paired t-test / Wilcoxon vs. baseline (p < 0.05)

### 3. Hold-out Validation
- **Split:** Fixed from day 1, stratified/grouped/temporal
- **Usage:** ONLY for final model selection, never for hyperparameter tuning
- **Size:** Minimum 10%, maximum 20% of training data
- **Reporting:** Single score + confidence interval

### 4. Multi-Seed Robustness
- **Seeds:** 42, 123, 456, 789, 999 (minimum 5)
- **Metrics:** Mean, std, min, max across seeds
- **Threshold:** std < 0.5% of mean (relative) for stable models
- **Action:** If unstable → investigate variance sources, increase ensemble

### 5. Adversarial Validation
- **Method:** Binary classifier (train=0, test=1) on features
- **Metric:** AUC
- **Threshold:** AUC < 0.6 (no significant shift), 0.6-0.7 (moderate), >0.7 (severe)
- **Action:** If >0.6 → feature engineering to reduce shift, domain adaptation

### 6. Calibration Validation
- **Metrics:** ECE (Expected Calibration Error), MCE, Brier score
- **Visual:** Reliability diagrams (10 bins)
- **Threshold:** ECE < 0.01 for classification, well-calibrated quantiles for regression
- **Action:** Apply calibration (temperature scaling, isotonic) if needed

### 7. Uncertainty Quantification
- **Methods:** MC Dropout, Deep Ensembles, Quantile Regression, Conformal Prediction
- **Validation:** Prediction interval coverage probability (PICP)
- **Target:** 95% PI → 93-97% coverage

### 8. Statistical Significance Testing
- **Pairwise:** Paired t-test (CV folds), Wilcoxon signed-rank
- **Multiple:** Friedman test + Nemenyi post-hoc
- **Effect Size:** Cohen's d, Cliff's delta
- **Reporting:** p-values, effect sizes, confidence intervals

### 9. Output
- VALIDATION_REPORT.md per model:
  - All validation levels results
  - Statistical test results
  - Calibration metrics
  - Uncertainty quantification
  - Pass/Fail per gate
  - Auditor signature

## Integration
- Validation Auditor owns this skill
- Experiment Manager provides experiment data
- Red Team provides stress test results
- Commander requires passing all gates for submission