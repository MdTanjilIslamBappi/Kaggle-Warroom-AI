---
name: Model Optimisation
description: Optimise models in layered phases (hyperparameters, architecture, ensemble, calibration) with proper nested validation and resource accounting; use after baselines are established
---

# Skill: Model Optimisation

## Purpose
Systematic model optimisation covering architecture, hyperparameters, ensembling, and calibration.

## When to Use
- After algorithm selection (ML Architect)
- When baseline plateaus
- Pre-submission final optimisation
- For production model preparation

## Methodology

### 1. Optimisation Hierarchy
| Level | Scope | Budget | Method |
|-------|-------|--------|--------|
| L1 | Hyperparameters (single model) | 50-200 trials | Optuna TPE, Hyperband |
| L2 | Architecture (layers, width, attention) | 20-50 trials | Optuna + pruning |
| L3 | Ensemble composition | 10-20 configs | Greedy forward, stacking |
| L4 | Calibration & post-processing | 5-10 methods | Temperature scaling, isotonic |

### 2. Hyperparameter Optimisation (L1)
- **Search Space:** Learning rate (log), depth, regularisation, subsample, early stopping
- **Pruning:** MedianPruner, min_resource=5 epochs
- **Validation:** Same CV as baseline, multiple seeds (3-5)
- **Logging:** All trials to Experiment Tracker, best params to ARCHITECTURE.md

### 3. Architecture Search (L2)
- **For NN:** Layers [2-12], width [64-2048], activation, normalisation, dropout, attention heads
- **For GBT:** Max depth [3-15], min child weight, gamma, reg_alpha, reg_lambda
- **Constraints:** Inference time < competition limit, memory < GPU limit
- **Multi-objective:** Score vs. latency Pareto frontier

### 4. Ensembling (L3)
- **Diversity Sources:** Different algorithms, seeds, feature sets, CV folds, data splits
- **Methods:**
  - Average/weighted average (regression/probabilities)
  - Rank averaging (ranking)
  - Stacking (meta-learner on OOF predictions)
  - Blending (hold-out meta-set)
- **Optimisation:** Nelder-Mead / differential evolution on weights
- **Validation:** Nested CV or hold-out meta-set (never train meta on same data)

### 5. Calibration (L4)
- **Methods:** Temperature scaling, Platt scaling, Isotonic regression, Beta calibration
- **Validation:** ECE (Expected Calibration Error), reliability diagrams
- **Requirement:** All submission models calibrated
- **Post-processing:** Threshold optimisation for F1, quantile calibration for regression

### 6. Model Compression (If Needed)
- Quantisation (INT8, FP16)
- Distillation (teacher → student)
- Pruning (magnitude, structured)
- ONNX export for inference speed

### 7. Output
- OPTIMISATION_REPORT.md:
  - L1: Best params, CV scores, importance
  - L2: Architecture Pareto frontier, selected config
  - L3: Ensemble members, weights, OOF scores
  - L4: Calibration metrics, reliability plots
  - Final model artefacts paths

## Integration
- ML Architect leads, Algorithm Engineer implements custom optimisers
- Experiment Manager tracks all optimisation trials
- Validation Auditor verifies no CV leakage in optimisation
- Resource Monitor enforces compute budgets