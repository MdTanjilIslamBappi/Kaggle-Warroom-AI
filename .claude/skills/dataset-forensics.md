---
name: Dataset Forensics
description: Perform deep dataset analysis: schema profiling, anomalies, duplicates, temporal ordering, group integrity, train/test shift and target analysis; use before any modelling on a new dataset
---

# Skill: Dataset Forensics

## Purpose
Deep forensic analysis of competition datasets to understand structure, quality, anomalies, and hidden patterns.

## When to Use
- Immediately after data download (Data Intelligence)
- Before any feature engineering
- When results seem suspicious
- Pre-submission data sanity check

## Methodology

### 1. Schema & Structure Audit
- Data types, missingness patterns, cardinality
- Temporal ordering verification (timestamp columns, sort keys)
- Group/cluster identification (user_id, session_id, etc.)
- Target distribution: class balance, regression target stats

### 2. Statistical Profiling
- Univariate: mean, std, skew, kurtosis, quantiles, missing %
- Bivariate: correlation matrix, target correlation, Cramér's V for categorical
- Multivariate: PCA/t-SNE for structure, outlier detection (Isolation Forest)

### 3. Anomaly Detection
- Duplicate rows (exact and fuzzy)
- Impossible values (negative age, future dates)
- Distributional shifts (train vs test if test features available)
- Adversarial validation: train vs test classifier AUC

### 4. Temporal Integrity
- Sort by time, verify no future leakage in features
- Rolling statistics stability
- Concept drift detection (target distribution over time)
- Gap analysis (missing time periods)

### 5. Group Integrity
- Group sizes distribution
- Group overlap between train/test (if identifiable)
- Group-level target statistics (leakage risk)
- Stratification verification

### 6. Feature-Target Relationship
- Mutual information (discrete/continuous)
- Permutation importance on simple baseline
- Partial dependence for top features
- Interaction detection (H-statistic)

### 7. Output: DATA_AUDIT.md
```
# Dataset Forensics Report
## Schema
## Statistical Profile
## Anomalies Found
## Temporal Analysis
## Group Analysis
## Feature-Target Relationships
## Leakage Risks Identified
## Recommended Preprocessing
## Data Quality Score (1-10)
```

## Integration
- Data Intelligence primary user
- Leakage Detection skill uses this output
- Data Engineer builds pipelines per recommendations
- Commander reviews before feature engineering starts