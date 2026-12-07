---
name: Baseline Development
description: Build the L0-L3 baseline hierarchy (constant, linear/simple GBM, tuned GBM, ensemble) with honest CV scores as the reference floor for all improvements; use at the start of modelling
---

# Skill: Baseline Development

## Purpose
Establish strong, reproducible baselines before exploring complex approaches.

## When to Use
- Start of every competition (ML Architect)
- After data audit complete
- Before any novel architecture work
- As sanity check for complex models

## Methodology

### 1. Baseline Hierarchy (Minimum 3 Levels)
| Level | Model | Purpose |
|-------|-------|---------|
| L0 | Mean/median (regression), majority class (classification) | Absolute floor |
| L1 | Linear/Logistic Regression, LightGBM/XGBoost default | Strong simple baseline |
| L2 | Tuned LightGBM/XGBoost/CatBoost, simple NN | Competitive baseline |
| L3 | Ensemble of L2 variants | Target to beat |

### 2. Implementation Standards
- **Reproducibility:** Fixed seeds, logged parameters, versioned code
- **Validation:** StratifiedKFold (classification), GroupKFold (grouped), TimeSeriesSplit (temporal)
- **Metrics:** Competition metric + secondary metrics (logloss, AUC, RMSE)
- **Speed:** L1 < 5 min, L2 < 30 min, L3 < 2 hours on competition hardware

### 3. Baseline Checklist
- [ ] Handles missing values appropriately
- [ ] Encodes categoricals correctly (target encoding with CV)
- [ ] Scales numericals if needed (tree models: no)
- [ ] Respects temporal/group structure in CV
- [ ] Logs: CV mean, std, per-fold scores, training time, memory
- [ ] Saves: predictions, feature importance, model artifacts
- [ ] Comparison: L0 → L1 → L2 → L3 improvement trajectory

### 4. Feature Engineering for Baselines
- Start with raw features only
- Add: datetime features, basic aggregations, frequency encoding
- No complex feature engineering until L2 beats L1 significantly

### 5. Hyperparameter Optimisation
- L1: Default parameters only
- L2: Optuna/Hyperopt with 50-100 trials, proper CV
- L3: Ensemble weights optimisation

### 6. Output
- BASELINE_REPORT.md with:
  - All levels results table
  - Best parameters
  - Feature importance (top 20)
  - Error analysis (worst predictions)
  - Gap to leaderboard (if available)
  - Decision: proceed to complex models / iterate baselines / pivot

### 7. Decision Gate
- If L2 < L1 + 0.5% relative: investigate data/issues
- If L3 > L2 + 1%: baseline strong, proceed to architecture
- If L3 stagnant: Research Scientist literature review for new approaches

## Integration
- ML Architect primary user
- Experiment Manager logs all baselines
- Validation Auditor verifies CV methodology
- Commander approves proceeding beyond baselines