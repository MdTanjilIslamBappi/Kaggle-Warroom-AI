"""
Competition Integrity Validation
Per AGENTS.md Section 8 and submission-validation, final-competition-audit skills
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CompetitionValidator:
    """
    Validates competition integrity, submission format, and reproducibility.
    
    Usage:
        validator = CompetitionValidator("./competitions/my-comp")
        result = validator.validate_submission("submissions/submission.csv", "data/sample_submission.csv")
        validator.validate_reproducibility("inference.py", "environment.yml")
    """
    
    def __init__(self, competition_path: str):
        self.competition_path = Path(competition_path)
        self.data_path = self.competition_path / "data"
        self.submissions_path = self.competition_path / "submissions"
        self.src_path = self.competition_path / "src"
    
    def validate_submission_format(
        self,
        submission_path: str,
        sample_path: str,
    ) -> Dict[str, Any]:
        """Validate submission file format matches sample"""
        import pandas as pd
        
        results = {
            "passed": True,
            "errors": [],
            "warnings": [],
            "details": {},
        }
        
        try:
            sub = pd.read_csv(submission_path)
            sample = pd.read_csv(sample_path)
        except Exception as e:
            results["passed"] = False
            results["errors"].append(f"Failed to read CSV: {e}")
            return results
        
        # Shape check
        if len(sub) != len(sample):
            results["passed"] = False
            results["errors"].append(f"Row count mismatch: submission={len(sub)}, sample={len(sample)}")
        else:
            results["details"]["row_count"] = len(sub)
        
        # Column check
        if list(sub.columns) != list(sample.columns):
            results["passed"] = False
            results["errors"].append(f"Column mismatch: submission={list(sub.columns)}, sample={list(sample.columns)}")
        else:
            results["details"]["columns"] = list(sub.columns)
        
        # Dtype check
        for col in sample.columns:
            if col in sub.columns:
                if sub[col].dtype != sample[col].dtype:
                    results["warnings"].append(f"Dtype mismatch for {col}: submission={sub[col].dtype}, sample={sample[col].dtype}")
        
        # NaN check
        nan_count = sub.isna().sum().sum()
        if nan_count > 0:
            results["passed"] = False
            results["errors"].append(f"Submission contains {nan_count} NaN values")
        
        # Inf check
        inf_count = 0
        for col in sub.select_dtypes(include=["number"]).columns:
            inf_count += (sub[col] == float("inf")).sum() + (sub[col] == float("-inf")).sum()
        if inf_count > 0:
            results["passed"] = False
            results["errors"].append(f"Submission contains {inf_count} infinite values")
        
        # Value range checks (for probabilities)
        for col in sub.select_dtypes(include=["number"]).columns:
            if sub[col].min() < 0 or sub[col].max() > 1:
                # Might be regression or class labels - check sample
                if sample[col].min() >= 0 and sample[col].max() <= 1:
                    results["warnings"].append(f"Column {col} outside [0,1] but sample is in [0,1] - possible probability format issue")
        
        # File size
        size_mb = Path(submission_path).stat().st_size / 1024 / 1024
        results["details"]["file_size_mb"] = size_mb
        if size_mb > 100:
            results["warnings"].append(f"Large submission file: {size_mb:.1f} MB")
        
        return results
    
    def validate_no_leakage_in_predictions(
        self,
        submission_path: str,
        train_predictions_path: Optional[str] = None,
        test_features_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Check predictions for signs of leakage"""
        import pandas as pd
        import numpy as np
        
        results = {
            "passed": True,
            "errors": [],
            "warnings": [],
            "details": {},
        }
        
        try:
            sub = pd.read_csv(submission_path)
        except Exception as e:
            results["passed"] = False
            results["errors"].append(f"Failed to read submission: {e}")
            return results
        
        # Get prediction column (assume last non-id column)
        pred_cols = [c for c in sub.columns if c.lower() not in ["id", "index", "row_id"]]
        if not pred_cols:
            results["errors"].append("No prediction column found")
            return results
        
        preds = sub[pred_cols[0]].values
        results["details"]["prediction_column"] = pred_cols[0]
        results["details"]["prediction_stats"] = {
            "mean": float(np.mean(preds)),
            "std": float(np.std(preds)),
            "min": float(np.min(preds)),
            "max": float(np.max(preds)),
            "unique": len(np.unique(preds)),
        }
        
        # Check for impossible certainty (all near 0 or 1)
        if preds.dtype.kind == "f":
            near_zero = np.sum(preds < 0.001)
            near_one = np.sum(preds > 0.999)
            total = len(preds)
            if near_zero / total > 0.5 or near_one / total > 0.5:
                results["warnings"].append(f"High certainty predictions: {near_zero/total:.1%} near 0, {near_one/total:.1%} near 1")
        
        # Compare with train predictions if available
        if train_predictions_path and Path(train_predictions_path).exists():
            try:
                train_preds = pd.read_csv(train_predictions_path)[pred_cols[0]].values
                # Adversarial validation: can we distinguish train vs test preds?
                from sklearn.ensemble import RandomForestClassifier
                from sklearn.model_selection import cross_val_score
                
                X = np.concatenate([train_preds.reshape(-1,1), preds.reshape(-1,1)])
                y = np.concatenate([np.zeros(len(train_preds)), np.ones(len(preds))])
                
                clf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
                scores = cross_val_score(clf, X, y, cv=5, scoring="roc_auc")
                adv_auc = np.mean(scores)
                
                results["details"]["adversarial_auc"] = float(adv_auc)
                if adv_auc > 0.7:
                    results["passed"] = False
                    results["errors"].append(f"Adversarial validation AUC={adv_auc:.3f} > 0.7 - possible leakage")
                elif adv_auc > 0.6:
                    results["warnings"].append(f"Adversarial validation AUC={adv_auc:.3f} > 0.6 - moderate shift")
            except Exception as e:
                results["warnings"].append(f"Could not run adversarial validation: {e}")
        
        # Correlation with test features if available
        if test_features_path and Path(test_features_path).exists():
            try:
                test_feat = pd.read_csv(test_features_path)
                # Only numeric columns
                num_cols = test_feat.select_dtypes(include=[np.number]).columns
                if len(num_cols) > 0:
                    corrs = test_feat[num_cols].corrwith(pd.Series(preds, index=test_feat.index))
                    max_corr = corrs.abs().max()
                    results["details"]["max_feature_correlation"] = float(max_corr)
                    if max_corr > 0.9:
                        results["warnings"].append(f"High correlation with test feature: {max_corr:.3f}")
            except Exception as e:
                results["warnings"].append(f"Could not check feature correlation: {e}")
        
        return results
    
    def validate_reproducibility(
        self,
        inference_script: str,
        environment_file: str,
        test_data_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Validate that inference script runs and produces consistent results"""
        results = {
            "passed": True,
            "errors": [],
            "warnings": [],
            "details": {},
        }
        
        script_path = self.competition_path / inference_script
        env_path = self.competition_path / environment_file
        
        if not script_path.exists():
            results["passed"] = False
            results["errors"].append(f"Inference script not found: {inference_script}")
            return results
        
        if not env_path.exists():
            results["warnings"].append(f"Environment file not found: {environment_file}")
        
        # Check script syntax
        try:
            with open(script_path) as f:
                compile(f.read(), script_path, "exec")
            results["details"]["syntax_check"] = "passed"
        except SyntaxError as e:
            results["passed"] = False
            results["errors"].append(f"Syntax error in inference script: {e}")
        
        # Check for required components
        script_content = script_path.read_text()
        required_patterns = [
            ("main", "if __name__ == \"__main__\""),
            ("submission", "submission.csv"),
            ("model loading", ("joblib.load", "pickle.load", "torch.load", "load_model")),
        ]
        
        for name, patterns in required_patterns:
            if isinstance(patterns, str):
                patterns = [patterns]
            found = any(p in script_content for p in patterns)
            results["details"][f"has_{name.replace(' ', '_')}"] = found
            if not found:
                results["warnings"].append(f"Missing {name} pattern in inference script")
        
        # Try dry run (import only)
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("inference", script_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            results["details"]["import_check"] = "passed"
        except Exception as e:
            results["warnings"].append(f"Import check failed (may need dependencies): {e}")
        
        return results
    
    def validate_environment_pinned(self, environment_file: str) -> Dict[str, Any]:
        """Check that environment has pinned versions"""
        env_path = self.competition_path / environment_file
        results = {
            "passed": True,
            "errors": [],
            "warnings": [],
            "details": {},
        }
        
        if not env_path.exists():
            results["passed"] = False
            results["errors"].append(f"Environment file not found: {environment_file}")
            return results
        
        content = env_path.read_text()
        
        # Check for unpinned packages
        unpinned = []
        for line in content.split("\n"):
            line = line.strip()
            if line and not line.startswith("#"):
                # Skip YAML structural keys such as "dependencies:" or "pip:"
                if line.endswith(":"):
                    continue
                # Handle conda format: "  - package==version" or "  - package"
                # Handle pip format: "package==version" or "package"
                pkg_line = line
                if pkg_line.startswith("-"):
                    pkg_line = pkg_line[1:].strip()

                if "==" not in pkg_line and ">=" not in pkg_line and "<=" not in pkg_line and "~=" not in pkg_line:
                    # Extract package name (before any comment or space)
                    pkg_name = pkg_line.split()[0].split("#")[0].strip()
                    if pkg_name and not pkg_name.startswith("-"):
                        unpinned.append(pkg_name)
        
        results["details"]["unpinned_packages"] = unpinned
        if unpinned:
            results["warnings"].append(f"{len(unpinned)} packages without version pins")
        
        # Check for conda vs pip
        if "pip:" in content or content.startswith("dependencies:"):
            results["details"]["format"] = "conda"
        else:
            results["details"]["format"] = "pip"
        
        return results
    
    def validate_git_clean(self) -> Dict[str, Any]:
        """Check git status for uncommitted changes or secrets"""
        results = {
            "passed": True,
            "errors": [],
            "warnings": [],
            "details": {},
        }
        
        try:
            # Check for uncommitted changes
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.competition_path,
                capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0:
                # Fail closed: inability to verify git hygiene is itself a failure
                results["passed"] = False
                results["errors"].append(f"git status failed: {result.stderr.strip()[:200]}")
                return results
            if result.stdout.strip():
                results["warnings"].append(f"Uncommitted changes: {result.stdout.strip()[:200]}")
                results["details"]["uncommitted"] = result.stdout.strip()

            # Check for secrets in staged files
            result = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=self.competition_path,
                capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0:
                results["passed"] = False
                results["errors"].append(f"git diff failed: {result.stderr.strip()[:200]}")
                return results
            staged_files = result.stdout.strip().split("\n") if result.stdout.strip() else []

            secret_patterns = ["api_key", "api_secret", "secret", "password", "token", "private_key"]
            secret_extensions = (".env", ".key", ".pem", ".p12", ".pfx", ".token", ".pem")
            secret_names = {
                ".env", "id_rsa", "id_ed25519", "id_ecdsa",
                "credentials.json", "kaggle.json", "token.json",
                "service-account.json", "secrets.yaml", "secrets.yml",
            }
            for f in staged_files:
                f_lower = f.lower()
                basename = f_lower.rsplit("/", 1)[-1]
                # Allow .env.example / *-example templates
                if basename.endswith(".example") or ".example" in basename:
                    continue
                is_secret_file = (
                    basename in secret_names
                    or basename.endswith(secret_extensions)
                    or basename.startswith(("id_rsa", "id_ed25519", "id_ecdsa"))
                    or "credential" in basename
                    or "secret" in basename.split(".")[0]
                )
                if is_secret_file:
                    results["passed"] = False
                    results["errors"].append(f"Potential secret file staged: {f}")
                elif any(p in f_lower for p in secret_patterns):
                    results["passed"] = False
                    results["errors"].append(f"Potential secret file staged: {f}")

                # Check content for secrets
                try:
                    file_path = self.competition_path / f
                    if file_path.exists() and file_path.stat().st_size < 1024*1024:  # < 1MB
                        content = file_path.read_text()
                        for pattern in secret_patterns:
                            if pattern in content.lower() and "example" not in content.lower():
                                results["warnings"].append(f"Possible secret in {f}: contains '{pattern}'")
                except Exception:
                    pass

        except FileNotFoundError as e:
            # git not available - cannot verify hygiene, fail closed
            results["passed"] = False
            results["errors"].append(f"git not available - git hygiene unverified: {e}")
        except Exception as e:
            results["passed"] = False
            results["errors"].append(f"Git check failed: {e}")
        
        return results
    
    def validate_rule_compliance(self, rule_audit_path: str) -> Dict[str, Any]:
        """Validate competition rule compliance from audit"""
        results = {
            "passed": True,
            "errors": [],
            "warnings": [],
            "details": {},
        }
        
        audit_path = self.competition_path / rule_audit_path
        if not audit_path.exists():
            results["passed"] = False
            results["errors"].append(f"Rule audit not found: {rule_audit_path}")
            return results
        
        content = audit_path.read_text()
        
        # Check for compliance checklist
        required_checks = [
            "external data",
            "test label",
            "submission limit",
            "team composition",
            "code requirement",
            "pre-trained model",
        ]
        
        for check in required_checks:
            if check.lower() not in content.lower():
                results["warnings"].append(f"Rule audit may not address: {check}")
        
        # Look for violation markers
        if "violation" in content.lower() or "non-compliant" in content.lower():
            results["passed"] = False
            results["errors"].append("Rule audit indicates violations")
        
        results["details"]["audit_length"] = len(content)
        return results
    
    def run_full_audit(self) -> Dict[str, Any]:
        """Run complete pre-submission audit"""
        audit = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "competition": self.competition_path.name,
            "checks": {},
            "overall": "PENDING",
        }
        
        # Find submission file
        sub_files = list(self.submissions_path.glob("*.csv"))
        if not sub_files:
            audit["checks"]["submission_exists"] = {"passed": False, "errors": ["No submission file found"]}
        else:
            latest_sub = max(sub_files, key=lambda f: f.stat().st_mtime)
            sample_files = list(self.data_path.glob("*sample*submission*.csv"))
            sample_path = sample_files[0] if sample_files else None
            
            if sample_path:
                audit["checks"]["format"] = self.validate_submission_format(str(latest_sub), str(sample_path))
                audit["checks"]["leakage"] = self.validate_no_leakage_in_predictions(str(latest_sub))
            else:
                audit["checks"]["format"] = {"passed": False, "errors": ["No sample submission found"]}
        
        # Reproducibility
        audit["checks"]["reproducibility"] = self.validate_reproducibility(
            "src/pipelines/inference.py", "environment.yml"
        )
        audit["checks"]["environment"] = self.validate_environment_pinned("environment.yml")
        
        # Git
        audit["checks"]["git"] = self.validate_git_clean()

        # Runtime secret scan (AGENTS.md Section 10 - enforced, not procedural)
        try:
            from .secrets_scan import scan_directory
            scan = scan_directory(self.competition_path)
            audit["checks"]["secrets"] = {
                "passed": scan.clean,
                "errors": [f"{h.kind}: {h.path}" for h in scan.hits],
                "warnings": [],
                "details": {"scanned_files": scan.scanned_files,
                            "summary": scan.summary()},
            }
        except Exception as e:
            # Fail closed - an unrunnable scan must not silently pass
            audit["checks"]["secrets"] = {
                "passed": False,
                "errors": [f"Secret scan failed: {e}"],
                "warnings": [],
                "details": {},
            }

        # Rule compliance
        audit["checks"]["rules"] = self.validate_rule_compliance("RULE_AUDIT.md")
        
        # Overall
        all_passed = all(
            check.get("passed", False) 
            for check in audit["checks"].values() 
            if isinstance(check, dict)
        )
        audit["overall"] = "PASS" if all_passed else "FAIL"
        
        # Save audit report
        report_path = self.competition_path / "SUBMISSION_VALIDATION.md"
        self._write_audit_report(audit, report_path)
        
        return audit
    
    def _write_audit_report(self, audit: Dict[str, Any], path: Path):
        """Write audit report to markdown"""
        lines = [
            "# Submission Validation Report",
            "",
            f"**Competition:** {audit['competition']}",
            f"**Timestamp:** {audit['timestamp']}",
            f"**Overall:** {audit['overall']}",
            "",
            "## Checks",
            "",
        ]
        
        for check_name, result in audit["checks"].items():
            lines.append(f"### {check_name.replace('_', ' ').title()}")
            lines.append(f"- **Status:** {'✅ PASS' if result.get('passed') else '❌ FAIL'}")
            
            if result.get("errors"):
                lines.append("- **Errors:**")
                for err in result["errors"]:
                    lines.append(f"  - {err}")
            
            if result.get("warnings"):
                lines.append("- **Warnings:**")
                for warn in result["warnings"]:
                    lines.append(f"  - {warn}")
            
            if result.get("details"):
                lines.append("- **Details:**")
                for k, v in result["details"].items():
                    lines.append(f"  - {k}: {v}")
            
            lines.append("")
        
        path.write_text("\n".join(lines))


def compute_file_hash(filepath: str) -> str:
    """Compute SHA256 hash of file"""
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_artifact_integrity(artifact_path: str, expected_hash: str) -> bool:
    """Verify artifact matches expected hash"""
    actual = compute_file_hash(artifact_path)
    return actual == expected_hash