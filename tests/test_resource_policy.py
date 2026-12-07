"""
Tests for resource policy enforcement (AGENTS.md Section 10) and competition
integrity checks (Section 8): free-tier exhaustion protocol, pre-execution
cost estimation with go/no-go, usage accounting, and rule-compliance auditing.

Closes the red-team-identified test blind spots.
"""
import json

import pytest

from warroom.resource_monitor import ResourceBudget, ResourceMonitor
from warroom.validation import CompetitionValidator


@pytest.fixture
def workspace(tmp_path):
    (tmp_path / "RESOURCE_REPORT.md").write_text(
        "# Resource Report\n\n## Experiment Costs\n"
    )
    return tmp_path


class TestFreeTierExhaustion:
    def test_exhausted_nvidia_api_raises_and_stops(self, workspace):
        """Free tier exhausted -> hard stop (RuntimeError), never continue."""
        monitor = ResourceMonitor(
            str(workspace), budget=ResourceBudget(nvidia_api_tokens=100)
        )
        monitor.log_usage("ml-architect", "training", {"nvidia_api_tokens": 100})
        with pytest.raises(RuntimeError, match="exhausted"):
            monitor.check_api_limits()

    def test_exhaustion_is_reported_to_resource_report(self, workspace):
        monitor = ResourceMonitor(
            str(workspace), budget=ResourceBudget(nvidia_api_tokens=100)
        )
        monitor.log_usage("ml-architect", "training", {"nvidia_api_tokens": 150})
        with pytest.raises(RuntimeError):
            monitor.check_api_limits()
        report = (workspace / "RESOURCE_REPORT.md").read_text()
        assert "Resource Exhaustion" in report
        assert "nvidia_api" in report

    def test_warning_at_80_percent(self, workspace):
        monitor = ResourceMonitor(
            str(workspace), budget=ResourceBudget(nvidia_api_tokens=100)
        )
        monitor.log_usage("ml-architect", "research", {"nvidia_api_tokens": 85})
        status = monitor.check_api_limits()  # must not raise
        assert status["nvidia_api"]["pct_used"] >= 80
        assert not status["nvidia_api"]["exhausted"]

    def test_under_budget_does_not_raise(self, workspace):
        monitor = ResourceMonitor(
            str(workspace), budget=ResourceBudget(nvidia_api_tokens=100)
        )
        monitor.log_usage("ml-architect", "research", {"nvidia_api_tokens": 10})
        status = monitor.check_api_limits()
        assert status["nvidia_api"]["remaining"] == 90


class TestPreExecutionCostEstimation:
    def test_within_budget_recommends_proceed(self, workspace):
        monitor = ResourceMonitor(str(workspace))
        estimate = monitor.estimate_experiment_cost(
            model="nemotron-3-ultra", tokens=5000, gpu_hours=0.5
        )
        assert estimate["recommendation"] == "proceed"
        assert estimate["estimated_api_tokens"] > 0

    def test_budget_exceeding_estimate_blocks(self, workspace):
        monitor = ResourceMonitor(
            str(workspace), budget=ResourceBudget(nvidia_api_tokens=100)
        )
        estimate = monitor.estimate_experiment_cost(
            model="nemotron-3-ultra", tokens=1_000_000
        )
        assert estimate["recommendation"] != "proceed"
        assert any("NVIDIA API" in w for w in estimate["warnings"])

    def test_high_cost_requires_commander_approval(self, workspace):
        monitor = ResourceMonitor(str(workspace))
        estimate = monitor.estimate_experiment_cost(
            model="nemotron-3-ultra", tokens=500_000, gpu_hours=20.0
        )
        assert estimate["recommendation"] == "requires_commander_approval"

    def test_usage_accounting_persists(self, workspace):
        monitor = ResourceMonitor(str(workspace))
        monitor.log_usage("experiment-manager", "run", {
            "nvidia_api_tokens": 1200,
            "kaggle_gpu_hours": 1.5,
            "storage_gb": 0.25,
        })
        saved = json.loads((workspace / "RESOURCE_USAGE.json").read_text())
        assert saved["nvidia_api_tokens_used"] == 1200
        assert saved["kaggle_gpu_hours_used"] == 1.5
        assert saved["storage_gb_used"] == 0.25
        # Cumulative accounting is visible in the human-readable report
        report = (workspace / "RESOURCE_REPORT.md").read_text()
        assert "1200" in report


class TestRuleComplianceAudit:
    def _audit(self, tmp_path, body):
        (tmp_path / "RULE_AUDIT.md").write_text(body)
        return CompetitionValidator(str(tmp_path)).validate_rule_compliance("RULE_AUDIT.md")

    def test_complete_audit_passes(self, tmp_path):
        body = (
            "# Rule Audit\n"
            "- External data: not permitted\n"
            "- Test label access: prohibited\n"
            "- Submission limit: 5/day\n"
            "- Team composition: static, max 5\n"
            "- Code requirement: notebook reproducibility\n"
            "- Pre-trained models: allowed with disclosure\n"
        )
        result = self._audit(tmp_path, body)
        assert result["passed"], result["errors"]

    def test_missing_audit_fails(self, tmp_path):
        result = CompetitionValidator(str(tmp_path)).validate_rule_compliance("RULE_AUDIT.md")
        assert not result["passed"]
        assert any("not found" in e for e in result["errors"])

    def test_violation_marker_fails_audit(self, tmp_path):
        body = (
            "# Rule Audit\n"
            "- External data: VIOLATION - we used an unauthorised dataset\n"
        )
        result = self._audit(tmp_path, body)
        assert not result["passed"]
        assert any("violation" in e.lower() for e in result["errors"])

    def test_incomplete_audit_warns_on_missing_checks(self, tmp_path):
        body = "# Rule Audit\n- Submission limit: 5/day\n"
        result = self._audit(tmp_path, body)
        assert len(result["warnings"]) >= 5  # five required checks unaddressed
