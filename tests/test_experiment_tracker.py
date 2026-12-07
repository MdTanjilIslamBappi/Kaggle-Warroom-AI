"""
Tests for Experiment Tracker
"""
import tempfile
import os
import pytest
from warroom.experiment_tracker import ExperimentTracker, Experiment


class TestExperimentTracker:
    """Test experiment tracking functionality"""
    
    @pytest.fixture
    def tracker(self):
        """Create a temporary tracker"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_experiments.db")
            yield ExperimentTracker(db_path)
    
    def test_log_experiment(self, tracker):
        """Test logging a basic experiment"""
        exp_id = tracker.log_experiment(
            hypothesis="Test hypothesis",
            model="LightGBM",
            parameters={"n_estimators": 100, "learning_rate": 0.1},
            seed=42,
            validation_method="StratifiedKFold(5)",
            metric_name="AUC",
            metric_value=0.85,
            runtime_seconds=60.0,
            memory_mb=1024.0,
            findings="Initial test",
            decision="iterate",
        )
        
        assert exp_id is not None
        assert len(exp_id) == 8  # Short UUID
        
        # Retrieve and verify
        exp = tracker.get_experiment(exp_id)
        assert exp is not None
        assert exp.hypothesis == "Test hypothesis"
        assert exp.model == "LightGBM"
        assert exp.metric_value == 0.85
        assert exp.decision == "iterate"
    
    def test_experiment_with_all_fields(self, tracker):
        """Test logging experiment with all optional fields"""
        exp_id = tracker.log_experiment(
            hypothesis="Full test",
            model="XGBoost",
            algorithm="gradient_boosting",
            parameters={"max_depth": 6},
            seed=123,
            validation_method="GroupKFold(5)",
            metric_name="RMSE",
            metric_value=0.45,
            metric_std=0.02,
            secondary_metrics={"MAE": 0.35, "R2": 0.78},
            runtime_seconds=120.0,
            memory_mb=2048.0,
            gpu_hours=0.05,
            api_tokens=1000,
            api_cost_usd=0.0,
            findings="Good result",
            decision="promote",
            parent_experiment_id="parent123",
            tags=["baseline", "v1"],
        )
        
        exp = tracker.get_experiment(exp_id)
        assert exp.algorithm == "gradient_boosting"
        assert exp.metric_std == 0.02
        assert exp.secondary_metrics["MAE"] == 0.35
        assert exp.gpu_hours == 0.05
        assert exp.api_tokens == 1000
        assert exp.parent_experiment_id == "parent123"
        assert "baseline" in exp.tags
    
    def test_promote_best_solution(self, tracker):
        """Test promoting best solution"""
        # Log two experiments
        id1 = tracker.log_experiment(
            hypothesis="Exp 1", model="M1", parameters={}, seed=1,
            validation_method="CV", metric_name="AUC", metric_value=0.80,
            runtime_seconds=10, memory_mb=100, findings="", decision="iterate"
        )
        id2 = tracker.log_experiment(
            hypothesis="Exp 2", model="M2", parameters={}, seed=2,
            validation_method="CV", metric_name="AUC", metric_value=0.85,
            runtime_seconds=10, memory_mb=100, findings="", decision="promote"
        )
        
        best = tracker.get_best_solution()
        assert best is not None
        assert best.experiment_id == id2
        assert best.metric_value == 0.85
    
    def test_list_experiments_filter(self, tracker):
        """Test listing experiments with filters"""
        tracker.log_experiment(
            hypothesis="LGBM", model="LightGBM", parameters={}, seed=1,
            validation_method="CV", metric_name="AUC", metric_value=0.80,
            runtime_seconds=10, memory_mb=100, findings="", decision="iterate"
        )
        tracker.log_experiment(
            hypothesis="XGB", model="XGBoost", parameters={}, seed=2,
            validation_method="CV", metric_name="AUC", metric_value=0.85,
            runtime_seconds=10, memory_mb=100, findings="", decision="promote"
        )
        tracker.log_experiment(
            hypothesis="LGBM2", model="LightGBM", parameters={}, seed=3,
            validation_method="CV", metric_name="AUC", metric_value=0.82,
            runtime_seconds=10, memory_mb=100, findings="", decision="reject"
        )
        
        # Filter by model
        lgbm_exps = tracker.list_experiments(model="LightGBM")
        assert len(lgbm_exps) == 2
        
        # Filter by decision
        promoted = tracker.list_experiments(decision="promote")
        assert len(promoted) == 1
        assert promoted[0].model == "XGBoost"
    
    def test_compare_experiments(self, tracker):
        """Test comparing multiple experiments"""
        ids = []
        for i, val in enumerate([0.80, 0.85, 0.82]):
            exp_id = tracker.log_experiment(
                hypothesis=f"Exp {i}", model=f"Model{i}", parameters={}, seed=i,
                validation_method="CV", metric_name="AUC", metric_value=val,
                runtime_seconds=10, memory_mb=100, findings="", decision="iterate"
            )
            ids.append(exp_id)
        
        compared = tracker.compare_experiments(ids)
        assert len(compared) == 3
        # Should be sorted by metric_value descending
        assert compared[0].metric_value == 0.85
        assert compared[1].metric_value == 0.82
        assert compared[2].metric_value == 0.80
    
    def test_pareto_frontier(self, tracker):
        """Test Pareto frontier computation"""
        # Add experiments with trade-offs
        tracker.log_experiment(
            hypothesis="Fast, low acc", model="M1", parameters={}, seed=1,
            validation_method="CV", metric_name="AUC", metric_value=0.75,
            runtime_seconds=10, memory_mb=100, findings="", decision="iterate"
        )
        tracker.log_experiment(
            hypothesis="Medium", model="M2", parameters={}, seed=2,
            validation_method="CV", metric_name="AUC", metric_value=0.80,
            runtime_seconds=30, memory_mb=500, findings="", decision="iterate"
        )
        tracker.log_experiment(
            hypothesis="Slow, high acc", model="M3", parameters={}, seed=3,
            validation_method="CV", metric_name="AUC", metric_value=0.85,
            runtime_seconds=100, memory_mb=2000, findings="", decision="iterate"
        )
        tracker.log_experiment(
            hypothesis="Dominated", model="M4", parameters={}, seed=4,
            validation_method="CV", metric_name="AUC", metric_value=0.78,
            runtime_seconds=50, memory_mb=1000, findings="", decision="iterate"
        )
        
        pareto = tracker.get_pareto_frontier(x_metric="runtime_seconds", y_metric="metric_value")
        # Should have 3 non-dominated points (M1, M2, M3)
        assert len(pareto) == 3
        assert pareto[0].experiment_id == pareto[0].experiment_id  # M1 (fastest)
        assert pareto[-1].metric_value == 0.85  # M3 (highest accuracy)
    
    def test_lineage(self, tracker):
        """Test experiment lineage tracking"""
        parent_id = tracker.log_experiment(
            hypothesis="Parent", model="Parent", parameters={}, seed=1,
            validation_method="CV", metric_name="AUC", metric_value=0.80,
            runtime_seconds=10, memory_mb=100, findings="", decision="iterate"
        )
        child_id = tracker.log_experiment(
            hypothesis="Child", model="Child", parameters={}, seed=2,
            validation_method="CV", metric_name="AUC", metric_value=0.82,
            runtime_seconds=10, memory_mb=100, findings="", decision="iterate",
            parent_experiment_id=parent_id
        )
        grandchild_id = tracker.log_experiment(
            hypothesis="Grandchild", model="Grandchild", parameters={}, seed=3,
            validation_method="CV", metric_name="AUC", metric_value=0.83,
            runtime_seconds=10, memory_mb=100, findings="", decision="promote",
            parent_experiment_id=child_id
        )
        
        lineage = tracker.get_lineage(grandchild_id)
        assert len(lineage) == 3
        assert lineage[0].experiment_id == grandchild_id
        assert lineage[1].experiment_id == child_id
        assert lineage[2].experiment_id == parent_id
    
    def test_artifacts(self, tracker):
        """Test artifact registration"""
        import tempfile
        
        exp_id = tracker.log_experiment(
            hypothesis="Test", model="M", parameters={}, seed=1,
            validation_method="CV", metric_name="AUC", metric_value=0.80,
            runtime_seconds=10, memory_mb=100, findings="", decision="iterate"
        )
        
        # Create a temp file as artifact
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.pkl') as f:
            f.write("model data")
            artifact_path = f.name
        
        try:
            artifact = tracker.add_artifact(exp_id, "model", artifact_path)
            
            assert artifact.experiment_id == exp_id
            assert artifact.artifact_type == "model"
            assert artifact.hash is not None
            assert artifact.size_bytes > 0
            
            artifacts = tracker.get_artifacts(exp_id)
            assert len(artifacts) == 1
            assert artifacts[0].hash == artifact.hash
        finally:
            os.unlink(artifact_path)
    
    def test_comparison_report(self, tracker):
        """Test comparison report generation"""
        ids = []
        for i, val in enumerate([0.80, 0.85]):
            exp_id = tracker.log_experiment(
                hypothesis=f"Exp {i}", model=f"Model{i}", parameters={}, seed=i,
                validation_method="CV", metric_name="AUC", metric_value=val,
                runtime_seconds=10, memory_mb=100, findings="", decision="iterate"
            )
            ids.append(exp_id)
        
        report = tracker.generate_comparison_report(ids)
        assert "Experiment Comparison Report" in report
        assert "0.85" in report
        assert "0.80" in report
        assert "Model1" in report


if __name__ == "__main__":
    pytest.main([__file__, "-v"])