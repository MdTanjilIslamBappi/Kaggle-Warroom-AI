"""
Tests for runtime secret scanning (warroom.secrets_scan) - closes the
red-team finding that API-key isolation was procedural, not enforced.
"""
import pytest

from warroom.secrets_scan import scan_directory, scan_file


@pytest.fixture
def tree(tmp_path):
    (tmp_path / "src").mkdir()
    return tmp_path


class TestValueDetection:
    @pytest.mark.parametrize("kind,line", [
        ("nvidia_api_key", 'API_KEY = "nvapi-AbCdEf1234567890abcdefghij"'),
        ("openai_style", "key: sk-proj9abcdefghij0123456789"),
        ("google_api_key", "GOOGLE_KEY=AIzaSyA1234567890abcdefghijklmnopqrstu"),
        ("github_token", "token = ghp_abcdefghijklmnopqrstuvwx0123456789"),
        ("aws_access_key", "AWS_KEY = AKIAIOSFODNN7EXAMPLE2"),
    ])
    def test_real_shaped_keys_are_caught(self, tree, kind, line):
        f = tree / "src" / "config.py"
        f.write_text(line + "\n")
        result = scan_directory(tree)
        kinds = {h.kind for h in result.hits}
        assert kind in kinds, f"expected {kind}, got hits: {[(h.kind, h.preview) for h in result.hits]}"
        assert not result.clean

    def test_private_key_block_caught(self, tree):
        f = tree / "server.pem.txt"  # innocent extension, dangerous content
        f.write_text("-----BEGIN RSA PRIVATE KEY-----\nMIIEow...\n")
        result = scan_directory(tree)
        assert any(h.kind == "private_key_block" for h in result.hits)

    def test_placeholders_do_not_trigger(self, tree):
        f = tree / "config.py"
        f.write_text('API_KEY = "your_nvidia_api_key_here"\n# see .env.example\n')
        result = scan_directory(tree)
        assert result.clean, [(h.kind, h.preview) for h in result.hits]

    def test_previews_are_redacted(self, tree):
        f = tree / "config.py"
        f.write_text('KEY = "nvapi-AbCdEf1234567890abcdefghij"\n')
        result = scan_directory(tree)
        assert result.hits
        for hit in result.hits:
            assert "nvapi-AbCdEf1234567890abcdefghij" not in hit.preview
            assert "<REDACTED>" in hit.preview


class TestFilenameDetection:
    def test_env_file_flagged_by_name(self, tree):
        (tree / ".env").write_text("ANYTHING=1\n")
        result = scan_directory(tree)
        assert any(h.kind == "secret_filename" for h in result.hits)

    def test_kaggle_credentials_flagged(self, tree):
        (tree / "kaggle.json").write_text('{"username": "u", "key": "k"}\n')
        result = scan_directory(tree)
        assert any("kaggle.json" in h.path for h in result.hits)

    def test_env_example_allowed(self, tree):
        (tree / ".env.example").write_text("NVIDIA_API_KEY=your_nvidia_api_key_here\n")
        result = scan_directory(tree)
        assert result.clean


class TestScanBehaviour:
    def test_clean_tree_reports_clean(self, tree):
        (tree / "src" / "main.py").write_text("print('hello')\n")
        result = scan_directory(tree)
        assert result.clean
        assert result.scanned_files >= 1

    def test_scan_directory_of_real_repo_excludes_ignores(self):
        """The warroom package itself must always scan clean."""
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent / "warroom"
        result = scan_directory(root)
        assert result.clean, result.summary()

    def test_scan_file_missing_is_safe(self, tmp_path):
        assert scan_file(tmp_path / "does_not_exist.py") == []
