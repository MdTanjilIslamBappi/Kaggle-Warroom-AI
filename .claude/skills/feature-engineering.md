---
name: Feature Engineering
description: Design, test and log feature groups with leakage-safe methodology, aggregate/statistical/text/embedding techniques and CV-delta evaluation; use during feature development phases
---

# Skill: Feature Engineering

## Purpose
Systematic, leakage-proof feature engineering with rigorous validation.

## When to Use
- After Dataset Forensics complete (Data Engineer, Data Intelligence)
- Iteratively during model development (ML Architect)
- Before final submission (Commander review)

## Methodology

### 1. Feature Engineering Principles
- **Leakage-Free:** All transformations fit within CV folds only
- **Interpretable:** Document what each feature represents
- **Incremental:** Add feature groups, validate each group
- **Reproducible:** Versioned feature store, deterministic pipelines

### 2. Feature Categories
| Category | Techniques | Leakage Risk |
|----------|------------|--------------|
| Raw | Original columns | None |
| Datetime | Hour, day, week, month, quarter, cyclical encoding, time since/until events | Low (if temporal CV) |
| Statistical | Rolling stats, expanding stats, ewm (within groups) | Medium (temporal) |
| Aggregation | Groupby stats (mean, std, min, max, count, nunique) | High (group leakage) |
| Interaction | Polynomial, ratio, difference, product (top features only) | Low |
| Encoding | Target encoding (CV), frequency, leave-one-out, CatBoost | High (target leak) |
| Embedding | Pre-trained (BERT, CLIP, etc.), learned (NN) | Medium (pre-train data) |
| Dimensionality | PCA, UMAP, t-SNE (fit on train only) | Medium |
| Domain-Specific | Physics formulas, financial ratios, text stats | Low |

### 3. Validation Protocol Per Feature Group
1. Add feature group to baseline
2. Run CV (same splits as baseline)
3. Compare: ΔCV score, Δper-fold variance, Δtraining time
4. Accept if: ΔCV > threshold (0.1% relative) AND Δvariance not increased
5. Log in FEATURE_LOG.md: group, Δscore, decision, rationale

### 4. Automated Feature Selection
- **Filter:** Variance threshold, correlation removal (>0.98), mutual info
- **Wrapper:** Recursive feature elimination (CV) - expensive, use sparingly
- **Embedded:** Feature importance from GBT, L1 regularisation
- **Stability:** Selection stability across CV folds (Jaccard index)

### 5. Feature Store
- Versioned: `features/v{version}/train.parquet`, `test.parquet`
- Metadata: `features/v{version}/metadata.json` (generation code hash, params, timestamp)
- Lineage: Parent features, transformations applied
- Validation: Schema check, leakage audit, distribution drift check

### 6. Output
- FEATURE_LOG.md: All feature groups tested, results, decisions
- Feature store version used for each experiment
- Commander approves final feature set for submission

## Integration
- Data Engineer builds pipeline, Data Intelligence validates
- Leakage Detection skill mandatory after each feature group
- Experiment Manager logs feature version with experiment
- Validation Auditor independent feature audit pre-submission