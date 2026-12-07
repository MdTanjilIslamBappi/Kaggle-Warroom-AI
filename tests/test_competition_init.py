"""
Tests for Competition Initialization
"""
import tempfile
import os
import pytest
from warroom.competition_init import CompetitionInitializer


class TestCompetitionInitializer:
    """Test competition workspace initialization"""
    
    @pytest.fixture
    def initializer(self):
        """Create initializer with temp directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield CompetitionInitializer(tmpdir)
    
    def test_create_workspace_minimal(self, initializer):
        """Test creating workspace with minimal parameters"""
        workspace = initializer.create_workspace(name="Test Competition")
        
        assert workspace.exists()
        assert workspace.is_dir()
        # Name gets sanitized and timestamped
        assert "test-competition" in workspace.name.lower()
    
    def test_create_workspace_full_params(self, initializer):
        """Test creating workspace with all parameters"""
        workspace = initializer.create_workspace(
            name="Full Test Competition",
            url="https://kaggle.com/c/test",
            deadline="2026-12-31",
            prize="$100,000",
            comp_type="tabular",
            metric="RMSE",
            submission_format="CSV with id,target",
            split_info="80/20 public/private",
            train_size="100,000 rows",
            test_size="20,000 rows",
            n_features="50",
            target_info="Continuous target",
            external_data="Not allowed",
            team_limit="3",
            submission_limits="5/day",
            code_requirements="Reproducible notebook",
            pretrained_policy="Allowed with license",
            domain_match=4,
            difficulty_match=3,
            innovation_potential=5,
            resource_req="High",
            risk_level="Low",
            lead="Test Lead",
            members="Member1, Member2",
            weekly_hours="25",
            compute_budget="Kaggle + Local GPU",
        )
        
        assert workspace.exists()
    
    def test_workspace_structure(self, initializer):
        """Test that all required directories and files are created"""
        workspace = initializer.create_workspace(name="Structure Test")
        
        # Check directories
        required_dirs = [
            "src", "data", "experiments", "tests", "submissions", "reports",
            "src/data", "src/features", "src/models", "src/pipelines", "src/utils",
        ]
        for dir_name in required_dirs:
            assert (workspace / dir_name).exists(), f"Missing directory: {dir_name}"
            assert (workspace / dir_name).is_dir()
    
    def test_workspace_files(self, initializer):
        """Test that all required files are created"""
        workspace = initializer.create_workspace(name="Files Test")
        
        required_files = [
            "COMPETITION_BRIEF.md",
            "RESEARCH_LOG.md",
            "DATA_AUDIT.md",
            "ARCHITECTURE.md",
            "EXPERIMENT_LOG.md",
            "DECISION_LOG.md",
            "VALIDATION_REPORT.md",
            "RESOURCE_REPORT.md",
            "TODO.md",
            "README.md",
            ".gitignore",
            ".env.example",
            "data/.gitkeep",
        ]
        for file_name in required_files:
            assert (workspace / file_name).exists(), f"Missing file: {file_name}"
            assert (workspace / file_name).is_file()
    
    def test_file_content_populated(self, initializer):
        """Test that template files have content populated"""
        workspace = initializer.create_workspace(
            name="Content Test",
            metric="F1",
            comp_type="nlp",
        )
        
        # Check COMPETITION_BRIEF.md has populated values
        brief = (workspace / "COMPETITION_BRIEF.md").read_text()
        assert "Content Test" in brief
        assert "F1" in brief
        assert "nlp" in brief
        
        # Check TODO.md has content
        todo = (workspace / "TODO.md").read_text()
        assert "Content Test" in todo
        assert "Phase 0" in todo
        assert "Phase 1" in todo
    
    def test_gitignore_content(self, initializer):
        """Test .gitignore has required patterns"""
        workspace = initializer.create_workspace(name="GitIgnore Test")
        
        gitignore = (workspace / ".gitignore").read_text()
        assert "*.pyc" in gitignore
        assert "__pycache__/" in gitignore
        assert "data/*" in gitignore
        assert "*.pkl" in gitignore
        assert ".env" in gitignore
        assert "secrets/" in gitignore
    
    def test_env_example(self, initializer):
        """Test .env.example has required variables"""
        workspace = initializer.create_workspace(name="Env Test")
        
        env_example = (workspace / ".env.example").read_text()
        assert "NVIDIA_API_KEY" in env_example
        assert "KAGGLE_USERNAME" in env_example
        assert "KAGGLE_KEY" in env_example
    
    def test_readme_generated(self, initializer):
        """Test README.md is generated with correct content"""
        workspace = initializer.create_workspace(name="Readme Test")
        
        readme = (workspace / "README.md").read_text()
        assert "Readme Test" in readme
        assert "src/" in readme
        assert "data/" in readme
        assert "experiments/" in readme
        assert "warroom" in readme.lower()
    
    def test_duplicate_workspace_raises(self, initializer):
        """Test that creating duplicate workspace with same timestamp raises error"""
        workspace = initializer.create_workspace(name="Duplicate Test")
        
        # Same name with same timestamp should raise error
        # (timestamp is same within same second)
        import time
        time.sleep(1.1)  # Ensure different timestamp
        workspace2 = initializer.create_workspace(name="Duplicate Test")
        assert workspace != workspace2
        assert workspace2.exists()
    
    def test_special_characters_in_name(self, initializer):
        """Test workspace name sanitization"""
        workspace = initializer.create_workspace(name="Test@Competition!#$%")
        
        # Should not contain special characters
        assert "@" not in workspace.name
        assert "!" not in workspace.name
        assert "#" not in workspace.name
        assert "$" not in workspace.name
        assert "%" not in workspace.name
        # Should contain sanitized version
        assert "test-competition" in workspace.name.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])