"""
Executable leakage detection - quantified checks backing the
leakage-detection skill methodology (AGENTS.md Section 5).

Every check returns hard numbers, not opinions, so the validation auditor and
red-team reviewer can independently verify leakage verdicts.
"""
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score

SEED = 42


@dataclass
class LeakageFinding:
    """Result of one leakage check"""
    check: str
    passed: bool
    statistic: float
    threshold: float
    detail: str


@dataclass
class LeakageReport:
    """Aggregated leakage audit"""
    findings: list = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(f.passed for f in self.findings)

    def summary(self) -> str:
        lines = [
            f"{'PASS' if f.passed else 'FAIL'}  {f.check}: "
            f"{f.statistic:.4f} (threshold {f.threshold:.4f}) - {f.detail}"
            for f in self.findings
        ]
        return "\n".join(lines) if lines else "No checks executed."


def single_feature_auc(X: pd.DataFrame, y: pd.Series, feature: str,
                       threshold: float = 0.99) -> LeakageFinding:
    """
    Target leakage check: a lone feature that predicts the target near-perfectly
    with a trivial model is leaking target information.
    """
    col = X[feature]
    if not pd.api.types.is_numeric_dtype(col):
        col = pd.factorize(col)[0]
    col = pd.Series(col).fillna(col.median() if pd.api.types.is_numeric_dtype(col) else 0)
    model = LogisticRegression(max_iter=500, random_state=SEED)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    try:
        scores = cross_val_score(model, col.to_frame(), y, cv=cv, scoring="roc_auc")
        auc = float(np.mean(scores))
    except ValueError:
        auc = 0.5
    passed = auc < threshold
    detail = (
        f"feature '{feature}' alone reaches AUC={auc:.4f}"
        + ("" if passed else " - near-perfect single-feature prediction indicates target leakage")
    )
    return LeakageFinding("single_feature_auc", passed, auc, threshold, detail)


def target_correlation(X: pd.DataFrame, y: pd.Series, features: Optional[list] = None,
                       threshold: float = 0.95) -> list:
    """
    Fast screening: |Pearson correlation| with the target above threshold is
    suspicious (does not prove leakage, but flags features for audit).
    """
    if features is None:
        features = list(X.select_dtypes(include=[np.number]).columns)
    findings = []
    for feature in features:
        col = pd.to_numeric(X[feature], errors="coerce").fillna(0)
        if col.nunique() <= 1:
            continue
        corr = float(abs(np.corrcoef(col, pd.to_numeric(y, errors="coerce"))[0, 1]))
        if not np.isfinite(corr):
            continue
        findings.append(LeakageFinding(
            "target_correlation",
            corr < threshold,
            corr,
            threshold,
            f"feature '{feature}' |corr|={corr:.4f} with target",
        ))
    return findings


def adversarial_train_test_auc(X_train: pd.DataFrame, X_test: pd.DataFrame,
                               threshold: float = 0.7, sample: int = 20000) -> LeakageFinding:
    """
    Distribution-shift check: if a classifier can distinguish train from test
    rows, the split is shifting and CV scores will not track leaderboard.
    """
    rng = np.random.RandomState(SEED)
    tr = X_train.select_dtypes(include=[np.number]).fillna(0)
    te = X_test.select_dtypes(include=[np.number]).fillna(0)
    common = [c for c in tr.columns if c in te.columns]
    if not common:
        return LeakageFinding("adversarial_train_test_auc", True, 0.5, threshold,
                              "no shared numeric columns - check not applicable")
    tr, te = tr[common], te[common]
    if len(tr) > sample:
        tr = tr.iloc[rng.choice(len(tr), sample, replace=False)]
    if len(te) > sample:
        te = te.iloc[rng.choice(len(te), sample, replace=False)]
    X = pd.concat([tr, te], ignore_index=True)
    y = np.concatenate([np.zeros(len(tr)), np.ones(len(te))])
    clf = RandomForestClassifier(
        n_estimators=100, max_depth=6, random_state=SEED, n_jobs=-1
    )
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    scores = cross_val_score(clf, X, y, cv=cv, scoring="roc_auc")
    auc = float(np.mean(scores))
    passed = auc < threshold
    detail = (
        f"train/test distinguishable at AUC={auc:.4f}"
        + ("" if passed else " - severe distribution shift; revisit CV strategy")
    )
    return LeakageFinding("adversarial_train_test_auc", passed, auc, threshold, detail)


def group_overlap(X_train: pd.DataFrame, X_test: pd.DataFrame, group_col: str) -> LeakageFinding:
    """
    Group leakage check: the same group id appearing in both train and test
    inflates validation scores when group-dependent signals exist.
    """
    if group_col not in X_train.columns or group_col not in X_test.columns:
        return LeakageFinding("group_overlap", True, 0.0, 0.0,
                              f"group column '{group_col}' absent - check not applicable")
    train_groups = set(X_train[group_col].dropna().unique())
    test_groups = set(X_test[group_col].dropna().unique())
    overlap = train_groups & test_groups
    frac = len(overlap) / max(1, len(test_groups))
    passed = len(overlap) == 0
    detail = (
        f"{len(overlap)}/{len(test_groups)} test groups also appear in train "
        f"(overlap fraction {frac:.4f})"
        + ("" if passed else " - use GroupKFold and purge overlapping groups")
    )
    return LeakageFinding("group_overlap", passed, frac, 0.0, detail)


def audit_feature_set(X: pd.DataFrame, y: pd.Series,
                      X_test: Optional[pd.DataFrame] = None,
                      group_col: Optional[str] = None) -> LeakageReport:
    """
    Composite leakage audit used by data-intelligence and validation-auditor.
    Runs: single-feature AUC per column (top suspicious first), target
    correlation screening, optional adversarial shift, optional group overlap.
    """
    report = LeakageReport()

    # Correlation screening first (cheap) to prioritise single-feature AUC
    corr_findings = target_correlation(X, y)
    report.findings.extend(corr_findings)
    suspicious = [f.detail.split("'")[1] for f in corr_findings if not f.passed]

    # Single-feature AUC for every numeric column, suspicious ones first
    numeric = list(X.select_dtypes(include=[np.number]).columns)
    ordered = suspicious + [c for c in numeric if c not in suspicious]
    for feature in ordered:
        report.findings.append(single_feature_auc(X, y, feature))

    if X_test is not None:
        report.findings.append(adversarial_train_test_auc(X, X_test))
    if group_col is not None:
        report.findings.append(group_overlap(X, X_test if X_test is not None else X, group_col))

    return report
