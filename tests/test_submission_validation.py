"""
Tests for Submission Validation
"""
import tempfile
import os
import pytest
import pandas as pd
import numpy as np
from warroom.validation import CompetitionValidator


class TestSubmissionValidation:
    """Test submission validation functionality"""
    
    @pytest.fixture
    def validator(self):
        """Create validator with temp directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            comp_path = os.path.join(tmpdir, "test_comp")
            os.makedirs(os.path.join(comp_path, "data"))
            os.makedirs(os.path.join(comp_path, "submissions"))
            os.makedirs(os.path.join(comp_path, "src/pipelines"))
            yield CompetitionValidator(comp_path)
    
    @pytest.fixture
    def sample_submission(self, validator):
        """Create sample submission file"""
        sample = pd.DataFrame({
            "id": range(100),
            "target": np.random.rand(100)
        })
        path = os.path.join(validator.data_path, "sample_submission.csv")
        sample.to_csv(path, index=False)
        return path
    
    def test_validate_submission_format_pass(self, validator, sample_submission):
        """Test valid submission passes format check"""
        # Create valid submission
        sub = pd.DataFrame({
            "id": range(100),
            "target": np.random.rand(100)
        })
        sub_path = os.path.join(validator.submissions_path, "submission.csv")
        sub.to_csv(sub_path, index=False)
        
        result = validator.validate_submission_format(sub_path, sample_submission)
        
        assert result["passed"] is True
        assert len(result["errors"]) == 0
        assert result["details"]["row_count"] == 100
        assert result["details"]["columns"] == ["id", "target"]
    
    def test_validate_submission_wrong_rows(self, validator, sample_submission):
        """Test submission with wrong row count fails"""
        sub = pd.DataFrame({
            "id": range(50),  # Wrong count
            "target": np.random.rand(50)
        })
        sub_path = os.path.join(validator.submissions_path, "submission.csv")
        sub.to_csv(sub_path, index=False)
        
        result = validator.validate_submission_format(sub_path, sample_submission)
        
        assert result["passed"] is False
        assert any("Row count mismatch" in e for e in result["errors"])
    
    def test_validate_submission_wrong_columns(self, validator, sample_submission):
        """Test submission with wrong columns fails"""
        sub = pd.DataFrame({
            "id": range(100),
            "prediction": np.random.rand(100)  # Wrong column name
        })
        sub_path = os.path.join(validator.submissions_path, "submission.csv")
        sub.to_csv(sub_path, index=False)
        
        result = validator.validate_submission_format(sub_path, sample_submission)
        
        assert result["passed"] is False
        assert any("Column mismatch" in e for e in result["errors"])
    
    def test_validate_submission_nan_values(self, validator, sample_submission):
        """Test submission with NaN values fails"""
        sub = pd.DataFrame({
            "id": range(100),
            "target": np.random.rand(100)
        })
        sub.loc[0, "target"] = np.nan
        sub_path = os.path.join(validator.submissions_path, "submission.csv")
        sub.to_csv(sub_path, index=False)
        
        result = validator.validate_submission_format(sub_path, sample_submission)
        
        assert result["passed"] is False
        assert any("NaN" in e for e in result["errors"])
    
    def test_validate_submission_inf_values(self, validator, sample_submission):
        """Test submission with infinite values fails"""
        sub = pd.DataFrame({
            "id": range(100),
            "target": np.random.rand(100)
        })
        sub.loc[0, "target"] = float("inf")
        sub_path = os.path.join(validator.submissions_path, "submission.csv")
        sub.to_csv(sub_path, index=False)
        
        result = validator.validate_submission_format(sub_path, sample_submission)
        
        assert result["passed"] is False
        assert any("infinite" in e.lower() for e in result["errors"])
    
    def test_validate_no_leakage_predictions(self, validator):
        """Test leakage detection in predictions"""
        # Create submission with predictions
        sub = pd.DataFrame({
            "id": range(100),
            "target": np.random.rand(100)
        })
        sub_path = os.path.join(validator.submissions_path, "submission.csv")
        sub.to_csv(sub_path, index=False)
        
        result = validator.validate_no_leakage_in_predictions(sub_path)
        
        assert result["passed"] is True
        assert "prediction_column" in result["details"]
        assert "prediction_stats" in result["details"]
    
    def test_validate_high_certainty_warning(self, validator):
        """Test warning for high certainty predictions"""
        # Create submission with all near 1.0
        sub = pd.DataFrame({
            "id": range(100),
            "target": [0.9999] * 100
        })
        sub_path = os.path.join(validator.submissions_path, "submission.csv")
        sub.to_csv(sub_path, index=False)
        
        result = validator.validate_no_leakage_in_predictions(sub_path)
        
        assert result["passed"] is True  # Warning, not error
        assert any("certainty" in w.lower() for w in result["warnings"])
    
    def test_validate_reproducibility(self, validator):
        """Test reproducibility validation"""
        # Create inference script
        script_content = '''
import pandas as pd
import joblib

def main():
    model = joblib.load("model.pkl")
    test = pd.read_csv("data/test.csv")
    preds = model.predict(test)
    submission = pd.DataFrame({"id": test.id, "target": preds})
    submission.to_csv("submission.csv", index=False)

if __name__ == "__main__":
    main()
'''
        script_path = validator.src_path / "pipelines" / "inference.py"
        script_path.write_text(script_content)
        
        # Create environment.yml
        env_content = """
dependencies:
  - python=3.10
  - pip:
    - pandas==2.0.0
    - scikit-learn==1.3.0
    - joblib==1.3.0
"""
        (validator.competition_path / "environment.yml").write_text(env_content)
        
        result = validator.validate_reproducibility(
            "src/pipelines/inference.py", "environment.yml"
        )
        
        assert result["passed"] is True
        assert result["details"]["syntax_check"] == "passed"
        assert result["details"]["has_main"] is True
        assert result["details"]["has_submission"] is True
        assert result["details"]["has_model_loading"] is True
    
    def test_validate_reproducibility_missing_script(self, validator):
        """Test reproducibility validation fails for missing script"""
        result = validator.validate_reproducibility(
            "src/pipelines/nonexistent.py", "environment.yml"
        )
        
        assert result["passed"] is False
        assert any("not found" in e for e in result["errors"])
    
    def test_validate_environment_pinned(self, validator):
        """Test environment pinning validation"""
        env_content = """
dependencies:
  - python=3.10
  - pip:
    - pandas==2.0.0
    - scikit-learn==1.3.0
    - numpy  # Unpinned!
"""
        (validator.competition_path / "environment.yml").write_text(env_content)
        
        result = validator.validate_environment_pinned("environment.yml")
        
        assert result["passed"] is True  # Warning only
        assert len(result["details"]["unpinned_packages"]) >= 1
        assert any("numpy" in p for p in result["details"]["unpinned_packages"])
    
    def test_validate_git_clean(self, validator):
        """Test git clean validation"""
        # Initialize git repo
        os.system(f"cd {validator.competition_path} && git init -q && git config user.email 'test@test.com' && git config user.name 'Test'")
        
        # Create and commit a file
        test_file = validator.competition_path / "test.txt"
        test_file.write_text("test")
        os.system(f"cd {validator.competition_path} && git add . && git commit -m 'init' -q")
        
        result = validator.validate_git_clean()
        
        assert result["passed"] is True  # Clean repo passes
        assert "uncommitted" not in str(result["details"]).lower() or result["details"].get("uncommitted", "") == ""
    
    def test_validate_rule_compliance(self, validator):
        """Test rule compliance validation"""
        audit_content = """
# Rule Audit

## External Data
Not allowed - compliant

## Test Labels
No access - compliant

## Submission Limits
5 per day - compliant

## Team Composition
3 members - compliant

## Code Requirements
Reproducible notebook - compliant

## Pre-trained Models
Allowed with license - compliant
"""
        (validator.competition_path / "RULE_AUDIT.md").write_text(audit_content)
        
        result = validator.validate_rule_compliance("RULE_AUDIT.md")
        
        assert result["passed"] is True
        assert len(result["warnings"]) == 0  # All checks present
    
    def test_validate_rule_compliance_missing_checks(self, validator):
        """Test rule compliance warnings for missing checks"""
        audit_content = """
# Rule Audit

## External Data
Not allowed
"""
        (validator.competition_path / "RULE_AUDIT.md").write_text(audit_content)
        
        result = validator.validate_rule_compliance("RULE_AUDIT.md")
        
        assert result["passed"] is True
        assert len(result["warnings"]) > 0  # Missing checks should warn


if __name__ == "__main__":
    pytest.main([__file__, "-v"])