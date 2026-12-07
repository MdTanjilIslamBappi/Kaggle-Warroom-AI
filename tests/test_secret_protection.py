"""
Tests for secret protection: .gitignore coverage, git staging checks via
CompetitionValidator.validate_git_clean, and credential hygiene of the
warroom package itself.

Per AGENTS.md Section 10: protect all API credentials, never commit secrets.
"""
import os
import subprocess
from pathlib import Path

import pytest

from warroom.validation import CompetitionValidator

ROOT = Path(__file__).resolve().parent.parent


def git(*args, cwd):
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return result


@pytest.fixture
def git_comp(tmp_path):
    """Competition workspace with an initialised git repo."""
    (tmp_path / "data").mkdir()
    (tmp_path / "submissions").mkdir()
    git("init", cwd=tmp_path)
    git("config", "user.name", "test", cwd=tmp_path)
    git("config", "user.email", "test@test.local", cwd=tmp_path)
    return tmp_path


class TestRootGitignore:
    def test_root_gitignore_exists(self):
        assert (ROOT / ".gitignore").is_file()

    @pytest.mark.parametrize("pattern", [
        ".env", "*.key", "*.pem", "secrets/", "credentials.json",
        ".kaggle/", "id_rsa*", "access_token",
    ])
    def test_root_gitignore_covers_secret_patterns(self, pattern):
        content = (ROOT / ".gitignore").read_text(encoding="utf-8")
        assert pattern in content, f"root .gitignore missing pattern: {pattern}"

    def test_kaggle_credentials_are_ignored_in_repo(self):
        """The real .kaggle/ directory must never be trackable."""
        kaggle_dir = ROOT / ".kaggle"
        if not kaggle_dir.exists():
            pytest.skip("no .kaggle directory in this checkout")
        result = git("check-ignore", "-q", ".kaggle/credentials.json", cwd=ROOT)
        assert result.returncode == 0, ".kaggle/credentials.json is NOT git-ignored!"
        result = git("check-ignore", "-q", ".kaggle/access_token", cwd=ROOT)
        assert result.returncode == 0, ".kaggle/access_token is NOT git-ignored!"

    def test_no_secrets_tracked_in_repo(self):
        """git ls-files must never list credential-like files.

        Excludes test sources (which legitimately discuss secrets) and
        bytecode caches.
        """
        result = git("ls-files", cwd=ROOT)
        tracked = result.stdout.strip().splitlines()

        def is_test_artifact(f: str) -> bool:
            parts = f.lower().split("/")
            return (
                parts[0] == "tests"
                or f.endswith((".pyc", ".pyo"))
                or "__pycache__" in parts
            )

        bad = [f for f in tracked if not is_test_artifact(f) and not f.endswith(".example") and any(
            s in f.lower() for s in (".env", "credential", "access_token", "id_rsa")
        ) and "secret" not in f.lower()]
        assert bad == [], f"secret-like files are tracked: {bad}"

    def test_workspace_template_gitignore_covers_secrets(self):
        """competition_init generates a workspace .gitignore - verify its template."""
        from warroom.competition_init import CompetitionInitializer
        import inspect
        source = inspect.getsource(CompetitionInitializer)
        for pattern in (".env", "*.key", "secrets/", "credentials/"):
            assert pattern in source, f"workspace .gitignore template missing: {pattern}"


class TestGitStagedSecretDetection:
    def test_staged_env_file_fails_validation(self, git_comp):
        (git_comp / ".env").write_text("NVIDIA_API_KEY=nvapi-real-secret\n")
        git("add", ".env", cwd=git_comp)
        result = CompetitionValidator(str(git_comp)).validate_git_clean()
        assert not result["passed"]
        assert any(".env" in e for e in result["errors"])

    def test_staged_credentials_json_fails_validation(self, git_comp):
        (git_comp / "credentials.json").write_text('{"KAGGLE_KEY": "hunter2"}\n')
        git("add", "credentials.json", cwd=git_comp)
        result = CompetitionValidator(str(git_comp)).validate_git_clean()
        assert not result["passed"]

    def test_staged_pem_file_fails_validation(self, git_comp):
        (git_comp / "server.pem").write_text("-----BEGIN PRIVATE KEY-----\nabc\n")
        git("add", "server.pem", cwd=git_comp)
        result = CompetitionValidator(str(git_comp)).validate_git_clean()
        assert not result["passed"]

    def test_env_example_is_allowed(self, git_comp):
        (git_comp / ".env.example").write_text("NVIDIA_API_KEY=your_key_here\n")
        git("add", ".env.example", cwd=git_comp)
        result = CompetitionValidator(str(git_comp)).validate_git_clean()
        assert result["passed"], result["errors"]

    def test_clean_repo_passes(self, git_comp):
        (git_comp / "train.py").write_text("print('hello')\n")
        git("add", "train.py", cwd=git_comp)
        result = CompetitionValidator(str(git_comp)).validate_git_clean()
        assert result["passed"], result["errors"]


class TestSourceCredentialHygiene:
    REAL_KEY_PREFIXES = ("nvapi-", "sk-", "AIza", "ghp_", "xoxb-")

    def test_warroom_package_has_no_hardcoded_credentials(self):
        """Scan warroom/ for credential-shaped strings.

        warroom/secrets_scan.py is exempt from this naive prefix check: it
        legitimately contains detector regexes, and is itself verified by
        running the real scanner over the package (see
        tests/test_secrets_scan.py::test_scan_directory_of_real_repo_excludes_ignores).
        """
        offenders = []
        for py in (ROOT / "warroom").rglob("*.py"):
            if py.name == "secrets_scan.py":
                continue
            text = py.read_text(encoding="utf-8", errors="replace")
            for line_no, line in enumerate(text.splitlines(), 1):
                if "example" in line.lower() or "your_" in line.lower():
                    continue
                for prefix in self.REAL_KEY_PREFIXES:
                    if prefix in line and "=" in line or f'"{prefix}' in line:
                        offenders.append(f"{py.name}:{line_no}")
        assert offenders == [], f"possible hardcoded credentials: {offenders}"

    def test_no_secret_files_inside_warroom_package(self):
        bad = [p.name for p in (ROOT / "warroom").rglob("*")
               if p.is_file() and p.suffix in (".env", ".key", ".pem")]
        assert bad == []

    def test_agent_and_skill_files_contain_no_real_keys(self):
        for base in (".opencode", ".claude"):
            for f in (ROOT / base).rglob("*.md"):
                text = f.read_text(encoding="utf-8", errors="replace")
                for prefix in ("nvapi-", "sk-proj-", "AIzaSy", "ghp_"):
                    assert prefix not in text, f"{f} contains a real-looking key ({prefix}...)"
