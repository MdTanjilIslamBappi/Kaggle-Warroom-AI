"""
Adversarial tests for warroom.leakage - prove the leakage tooling catches
violations under duress, not just passes clean data (red-team finding).

Each test constructs a dataset WITH a known planted violation and asserts the
detector fires; clean counterparts assert no false alarm.
"""
import numpy as np
import pandas as pd
import pytest

from warroom.leakage import (
    adversarial_train_test_auc,
    audit_feature_set,
    group_overlap,
    single_feature_auc,
    target_correlation,
)

SEED = 42


def make_clean_data(n=600, seed=SEED):
    rng = np.random.RandomState(seed)
    X = pd.DataFrame({
        "f_signal": rng.normal(0, 1, n),
        "f_noise": rng.normal(0, 1, n),
        "group": rng.randint(0, 50, n),
    })
    y = (X["f_signal"] + rng.normal(0, 1, n) > 0).astype(int)
    return X, y


class TestTargetLeakage:
    def test_planted_target_copy_is_caught(self):
        """Feature that IS the target must fail single_feature_auc."""
        X, y = make_clean_data()
        X_leaky = X.copy()
        X_leaky["leak"] = y  # direct target copy
        finding = single_feature_auc(X_leaky, y, "leak")
        assert not finding.passed
        assert finding.statistic > 0.99

    def test_noisy_copy_passes(self):
        """A genuinely noisy feature must not be flagged."""
        X, y = make_clean_data()
        finding = single_feature_auc(X, y, "f_noise")
        assert finding.passed
        assert finding.statistic < 0.99

    def test_correlation_screen_flags_target_copy(self):
        X, y = make_clean_data()
        X["leak"] = y
        findings = target_correlation(X, y)
        flagged = [f for f in findings if not f.passed]
        assert any("leak" in f.detail for f in flagged)

    def test_composite_audit_catches_planted_leak(self):
        X, y = make_clean_data()
        X["leak"] = y
        report = audit_feature_set(X, y)
        assert not report.passed
        assert "leak" in report.summary()


class TestDistributionShift:
    def test_shifted_test_set_is_caught(self):
        """Test set drawn from a shifted distribution must trip the
        adversarial check."""
        X, _ = make_clean_data(600, seed=1)
        X_test = X.copy()
        rng = np.random.RandomState(2)
        X_test["f_signal"] = X_test["f_signal"] + 5.0  # strong shift
        finding = adversarial_train_test_auc(X[["f_signal", "f_noise"]], X_test[["f_signal", "f_noise"]])
        assert not finding.passed
        assert finding.statistic > 0.7

    def test_same_distribution_passes(self):
        rng = np.random.RandomState(SEED)
        a = pd.DataFrame({"x": rng.normal(0, 1, 500)})
        b = pd.DataFrame({"x": rng.normal(0, 1, 500)})
        finding = adversarial_train_test_auc(a, b)
        assert finding.passed


class TestGroupLeakage:
    def test_overlapping_groups_are_caught(self):
        ids = list(range(100))
        X_train = pd.DataFrame({"group": ids[:80]})
        X_test = pd.DataFrame({"group": ids[60:]})  # 20 groups overlap
        finding = group_overlap(X_train, X_test, "group")
        assert not finding.passed
        assert finding.statistic == pytest.approx(0.5)  # 20 of 40 test groups overlap

    def test_disjoint_groups_pass(self):
        X_train = pd.DataFrame({"group": list(range(80))})
        X_test = pd.DataFrame({"group": list(range(80, 100))})
        finding = group_overlap(X_train, X_test, "group")
        assert finding.passed


class TestAuditComposite:
    def test_full_audit_with_all_violations(self):
        """Plant target leak + group overlap + shift; audit must fail with
        multiple findings."""
        X, y = make_clean_data(600, seed=3)
        X["leak"] = y
        X["group"] = np.arange(600)  # every group unique -> overlaps with test
        X_test = X.iloc[-100:].copy()
        report = audit_feature_set(X, y, X_test=X_test, group_col="group")
        failed_checks = {f.check for f in report.findings if not f.passed}
        assert "single_feature_auc" in failed_checks
        assert "group_overlap" in failed_checks
        assert not report.passed

    def test_clean_audit_passes(self):
        X, y = make_clean_data()
        report = audit_feature_set(X, y)
        assert report.passed, report.summary()
