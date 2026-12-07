"""
Tests for submission format validation and competition integrity checks
(warroom.validation.CompetitionValidator).
"""
import pandas as pd
import pytest

from warroom.validation import CompetitionValidator


@pytest.fixture
def comp(tmp_path):
    """Minimal competition workspace with data/ and submissions/ directories."""
    (tmp_path / "data").mkdir()
    (tmp_path / "submissions").mkdir()
    sample = pd.DataFrame({"id": range(5), "target": [0.1, 0.4, 0.5, 0.8, 0.9]})
    sample.to_csv(tmp_path / "data" / "sample_submission.csv", index=False)
    return tmp_path


def write_submission(comp, values, columns=("id", "target")):
    df = pd.DataFrame({c: v for c, v in zip(columns, values)})
    path = comp / "submissions" / "submission.csv"
    df.to_csv(path, index=False)
    return str(path)


def sample_path(comp):
    return str(comp / "data" / "sample_submission.csv")


class TestSubmissionFormat:
    def test_valid_submission_passes(self, comp):
        validator = CompetitionValidator(str(comp))
        sub = write_submission(comp, [list(range(5)), [0.1, 0.4, 0.5, 0.8, 0.9]])
        result = validator.validate_submission_format(sub, sample_path(comp))
        assert result["passed"], result["errors"]
        assert result["details"]["row_count"] == 5

    def test_row_count_mismatch_fails(self, comp):
        validator = CompetitionValidator(str(comp))
        sub = write_submission(comp, [list(range(4)), [0.1, 0.4, 0.5, 0.8]])
        result = validator.validate_submission_format(sub, sample_path(comp))
        assert not result["passed"]
        assert any("Row count mismatch" in e for e in result["errors"])

    def test_column_mismatch_fails(self, comp):
        validator = CompetitionValidator(str(comp))
        sub = write_submission(comp, [list(range(5)), [0.1, 0.4, 0.5, 0.8, 0.9]],
                               columns=("id", "prediction"))
        result = validator.validate_submission_format(sub, sample_path(comp))
        assert not result["passed"]
        assert any("Column mismatch" in e for e in result["errors"])

    def test_nan_values_fail(self, comp):
        validator = CompetitionValidator(str(comp))
        sub = write_submission(comp, [list(range(5)), [0.1, 0.4, None, 0.8, 0.9]])
        result = validator.validate_submission_format(sub, sample_path(comp))
        assert not result["passed"]
        assert any("NaN" in e for e in result["errors"])

    def test_infinite_values_fail(self, comp):
        validator = CompetitionValidator(str(comp))
        sub = write_submission(comp, [list(range(5)), [0.1, 0.4, float("inf"), 0.8, 0.9]])
        result = validator.validate_submission_format(sub, sample_path(comp))
        assert not result["passed"]
        assert any("infinite" in e for e in result["errors"])

    def test_unreadable_file_fails(self, comp):
        validator = CompetitionValidator(str(comp))
        bad = comp / "submissions" / "broken.csv"
        bad.write_bytes(b"\x00\x01not,a,csv\x02")
        result = validator.validate_submission_format(str(bad), sample_path(comp))
        assert not result["passed"]


class TestPredictionSanity:
    def test_constant_predictions_flagged(self, comp):
        import numpy as np
        validator = CompetitionValidator(str(comp))
        sub = write_submission(comp, [list(range(5)), [0.0] * 5])
        result = validator.validate_no_leakage_in_predictions(sub)
        # all near-zero predictions exceed the 50% certainty threshold
        assert result["warnings"], "near-constant predictions should warn"

    def test_prediction_stats_reported(self, comp):
        validator = CompetitionValidator(str(comp))
        sub = write_submission(comp, [list(range(5)), [0.1, 0.2, 0.3, 0.4, 0.5]])
        result = validator.validate_no_leakage_in_predictions(sub)
        stats = result["details"]["prediction_stats"]
        assert stats["min"] == 0.1 and stats["max"] == 0.5
        assert stats["unique"] == 5


class TestEnvironmentPinning:
    def test_pinned_environment_passes(self, comp):
        validator = CompetitionValidator(str(comp))
        env = comp / "environment.yml"
        env.write_text("dependencies:\n  - python==3.11.0\n  - numpy==2.4.6\n  - pip:\n      - pandas==2.3.3\n")
        result = validator.validate_environment_pinned(str(env))
        assert result["passed"], result["errors"]

    def test_unpinned_environment_warns(self, comp):
        validator = CompetitionValidator(str(comp))
        env = comp / "environment.yml"
        env.write_text("dependencies:\n  - python==3.11.0\n  - numpy\n  - pandas\n")
        result = validator.validate_environment_pinned(str(env))
        assert set(result["details"]["unpinned_packages"]) == {"numpy", "pandas"}
        assert result["warnings"]

    def test_missing_environment_fails(self, comp):
        validator = CompetitionValidator(str(comp))
        result = validator.validate_environment_pinned("environment.yml")
        assert not result["passed"]


class TestReproducibility:
    def test_valid_inference_script_passes(self, comp):
        validator = CompetitionValidator(str(comp))
        script = comp / "src" / "pipelines"
        script.mkdir(parents=True)
        (script / "inference.py").write_text(
            "import joblib\n"
            "def main():\n"
            "    model = joblib.load('model.pkl')\n"
            "    model.predict([])\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        )
        result = validator.validate_reproducibility("src/pipelines/inference.py", "environment.yml")
        assert result["passed"], result["errors"]
        assert result["details"]["syntax_check"] == "passed"

    def test_syntax_error_detected(self, comp):
        validator = CompetitionValidator(str(comp))
        script = comp / "src" / "pipelines"
        script.mkdir(parents=True)
        (script / "inference.py").write_text("def broken(:\n    pass\n")
        result = validator.validate_reproducibility("src/pipelines/inference.py", "environment.yml")
        assert not result["passed"]
        assert any("Syntax error" in e for e in result["errors"])

    def test_missing_script_fails(self, comp):
        validator = CompetitionValidator(str(comp))
        result = validator.validate_reproducibility("src/pipelines/inference.py", "environment.yml")
        assert not result["passed"]


class TestArtifactIntegrity:
    def test_file_hash_roundtrip(self, comp, tmp_path):
        from warroom.validation import compute_file_hash, verify_artifact_integrity
        f = tmp_path / "artifact.bin"
        f.write_bytes(b"competition-artifact")
        h = compute_file_hash(str(f))
        assert verify_artifact_integrity(str(f), h)
        assert not verify_artifact_integrity(str(f), "0" * 64)
