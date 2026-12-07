"""
Tests for Secret Protection
"""
import tempfile
import os
import pytest
from warroom.validation import CompetitionValidator


class TestSecretProtection:
    """Test secret protection in git"""
    
    @pytest.fixture
    def validator(self):
        """Create validator with temp git repo"""
        with tempfile.TemporaryDirectory() as tmpdir:
            comp_path = os.path.join(tmpdir, "test_comp")
            os.makedirs(comp_path)
            # Initialize git repo
            os.system(f"cd {comp_path} && git init -q && git config user.email 'test@test.com' && git config user.name 'Test'")
            yield CompetitionValidator(comp_path)
    
    def test_detect_env_file_staged(self, validator):
        """Test detection of .env file in staging"""
        # Create .env file
        env_file = validator.competition_path / ".env"
        env_file.write_text("NVIDIA_API_KEY=secret123\nKAGGLE_KEY=secret456")
        
        # Stage it
        os.system(f"cd {validator.competition_path} && git add .env")
        
        result = validator.validate_git_clean()
        
        assert result["passed"] is False
        assert any("secret file staged" in e.lower() for e in result["errors"])
    
    def test_detect_key_file_staged(self, validator):
        """Test detection of .key file in staging"""
        key_file = validator.competition_path / "api.key"
        key_file.write_text("secret-key-content")
        
        os.system(f"cd {validator.competition_path} && git add api.key")
        
        result = validator.validate_git_clean()
        
        assert result["passed"] is False
        assert any("secret file staged" in e.lower() for e in result["errors"])
    
    def test_detect_pem_file_staged(self, validator):
        """Test detection of .pem file in staging"""
        pem_file = validator.competition_path / "cert.pem"
        pem_file.write_text("-----BEGIN CERTIFICATE-----\n...")
        
        os.system(f"cd {validator.competition_path} && git add cert.pem")
        
        result = validator.validate_git_clean()
        
        assert result["passed"] is False
        assert any("secret file staged" in e.lower() for e in result["errors"])
    
    def test_detect_secret_content_in_staged_file(self, validator):
        """Test detection of secret content in staged file"""
        # Create a normal file with secret content
        config_file = validator.competition_path / "config.py"
        config_file.write_text("API_KEY = 'secret-api-key-123'\nDATABASE_URL = 'postgres://user:pass@host/db'")
        
        os.system(f"cd {validator.competition_path} && git add config.py")
        
        result = validator.validate_git_clean()
        
        assert result["passed"] is True  # Content warning, not error
        assert any("secret" in w.lower() for w in result["warnings"])
    
    def test_allow_example_files(self, validator):
        """Test that .env.example is allowed"""
        example_file = validator.competition_path / ".env.example"
        example_file.write_text("NVIDIA_API_KEY=your_key_here\nKAGGLE_KEY=your_key_here")
        
        os.system(f"cd {validator.competition_path} && git add .env.example")
        
        result = validator.validate_git_clean()
        
        # Should not flag .env.example as secret
        secret_errors = [e for e in result["errors"] if "secret file staged" in e.lower()]
        assert len(secret_errors) == 0
    
    def test_uncommitted_changes_warning(self, validator):
        """Test warning for uncommitted changes"""
        # Create a file but don't stage
        new_file = validator.competition_path / "new_feature.py"
        new_file.write_text("# New feature\nprint('hello')")
        
        result = validator.validate_git_clean()
        
        assert result["passed"] is True  # Warning only
        assert any("uncommitted" in w.lower() for w in result["warnings"])
    
    def test_clean_repo_passes(self, validator):
        """Test completely clean repo passes"""
        # Create and commit a file
        test_file = validator.competition_path / "committed.txt"
        test_file.write_text("committed content")
        os.system(f"cd {validator.competition_path} && git add . && git commit -m 'initial' -q")
        
        result = validator.validate_git_clean()
        
        assert result["passed"] is True
        assert len(result["errors"]) == 0
        assert len(result["warnings"]) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])