---
name: Leakage Detection
description: Systematically detect and prevent target, temporal, group, preprocessing and selection leakage with quantified tests; use after every feature engineering step and before pre-submission audits
---

# Skill: Leakage Detection

## Purpose
Systematically detect and prevent data leakage at every stage of the ML pipeline.

## When to Use
- After every feature engineering step (Data Intelligence, Data Engineer)
- Before model training (ML Architect)
- Pre-submission audit (Validation Auditor)
- Any time new data is introduced

## Methodology

### 1. Leakage Taxonomy
| Type | Description | Detection |
|------|-------------|-----------|
| Target Leakage | Feature contains target info | Correlation, mutual info, adversarial validation |
| Temporal Leakage | Future data used for past prediction | Time-based CV, rolling validation |
| Group Leakage | Same group in train/val/test | GroupKFold, group overlap check |
| Preprocessing Leakage | Fit on full data | Pipeline audit, refit verification |
| Submission Leakage | Test info in training | Submission format analysis |
| Feature Selection Leakage | Selection on full CV | Nested CV verification |

### 2. Detection Techniques

#### Target Leakage
- Feature-target correlation > 0.95 (suspicious)
- Single feature AUC > 0.99 on simple model
- Adversarial validation: train vs test distinguishable (AUC > 0.7)
- Mutual information near target entropy

#### Temporal Leakage
- Rolling window validation: performance drops sharply with gap
- Feature importance shifts dramatically with time splits
- Lag features accidentally include current target

#### Group Leakage
- GroupKFold vs random KFold score gap > 0.02
- Group overlap between splits > 0
- Group-level target encoding without proper CV

#### Preprocessing Leakage
- Scaler/encoder fit on test data
- Imputation using test statistics
- Feature selection before CV split

### 3. Automated Checks (Run in Pipeline)
```python
def leakage_audit(X_train, X_val, X_test, y_train, groups=None):
    checks = {}
    # Adversarial validation
    checks['adversarial_auc'] = adversarial_auc(X_train, X_test)
    # Group overlap
    if groups is not None:
        checks['group_overlap'] = check_group_overlap(groups_train, groups_val, groups_test)
    # Target encoding leakage
    checks['target_encoding_leakage'] = check_target_encoding(X_train, y_train, X_val)
    # Preprocessing leakage
    checks['preprocessing_leakage'] = check_preprocessing_pipeline(pipeline)
    return checks
```

### 4. Remediation
- Remove/redesign leaking features
- Refit preprocessors within CV only
- Use GroupKFold/TimeSeriesSplit
- Nested CV for feature selection
- Target encoding with leave-one-out or CV

### 5. Output
- LEAKAGE_REPORT.md per audit
- Pass/Fail per check
- Remediation actions taken
- Commander sign-off required for any "Fail" overridden

## Integration
- Mandatory in data pipeline (Data Engineer)
- Validation Auditor runs independent audit
- Red Team stress-tests with adversarial perturbations
- Zero tolerance: any confirmed leakage = rollback