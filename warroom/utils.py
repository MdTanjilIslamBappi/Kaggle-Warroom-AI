"""
Utility functions for Kaggle Warroom AI
"""
import hashlib
import subprocess
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_git_hash(repo_path: Optional[str] = None) -> str:
    """Get current git commit hash"""
    try:
        cmd = ["git", "rev-parse", "HEAD"]
        if repo_path:
            cmd = ["git", "-C", repo_path, "rev-parse", "HEAD"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return result.stdout.strip()[:12]
    except Exception:
        pass
    return "no-git"


def get_git_diff_hash(repo_path: Optional[str] = None) -> str:
    """Get hash of current git diff (uncommitted changes)"""
    try:
        cmd = ["git", "diff", "HEAD"]
        if repo_path:
            cmd = ["git", "-C", repo_path, "diff", "HEAD"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return hashlib.sha256(result.stdout.encode()).hexdigest()[:16]
    except Exception:
        pass
    return "no-diff"


def get_environment_hash() -> str:
    """Get environment hash (conda/pip freeze)"""
    # Try conda first
    try:
        result = subprocess.run(
            ["conda", "list", "--explicit"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            return hashlib.sha256(result.stdout.encode()).hexdigest()[:16]
    except Exception:
        pass
    
    try:
        # Fallback to pip
        result = subprocess.run(
            ["pip", "freeze"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return hashlib.sha256(result.stdout.encode()).hexdigest()[:16]
    except Exception:
        pass
    
    return "unknown"


def get_data_hash(data_path: str) -> str:
    """Get hash of data directory/file"""
    path = Path(data_path)
    if not path.exists():
        return "missing"
    
    hasher = hashlib.sha256()
    if path.is_file():
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
    else:
        for file_path in sorted(path.rglob("*")):
            if file_path.is_file():
                hasher.update(str(file_path.relative_to(path)).encode())
                with open(file_path, "rb") as f:
                    for chunk in iter(lambda: f.read(8192), b""):
                        hasher.update(chunk)
    return hasher.hexdigest()[:16]


def setup_logging(log_file: Optional[str] = None, level: int = logging.INFO):
    """Setup structured logging"""
    handlers = [logging.StreamHandler()]
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=handlers,
    )


def load_json(filepath: str) -> Dict[str, Any]:
    """Load JSON file"""
    with open(filepath) as f:
        return json.load(f)


def save_json(data: Dict[str, Any], filepath: str, indent: int = 2):
    """Save JSON file"""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=indent)


def timestamp() -> str:
    """ISO 8601 UTC timestamp"""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def short_timestamp() -> str:
    """Short timestamp for IDs"""
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def generate_experiment_id() -> str:
    """Generate short experiment ID"""
    import uuid
    return str(uuid.uuid4())[:8]


def ensure_dir(path: str):
    """Ensure directory exists"""
    Path(path).mkdir(parents=True, exist_ok=True)


def run_command(
    cmd: List[str],
    cwd: Optional[str] = None,
    timeout: int = 300,
    env: Optional[Dict[str, str]] = None,
) -> Tuple[int, str, str]:
    """Run command and return (returncode, stdout, stderr)"""
    full_env = os.environ.copy()
    if env:
        full_env.update(env)
    
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=full_env,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", f"Command timed out after {timeout}s"
    except Exception as e:
        return -1, "", str(e)


def format_duration(seconds: float) -> str:
    """Format duration in human-readable form"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        return f"{seconds/60:.1f}m"
    else:
        return f"{seconds/3600:.2f}h"


def format_bytes(bytes_val: int) -> str:
    """Format bytes in human-readable form"""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f}{unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f}PB"


class ProgressTracker:
    """Simple progress tracking for long operations"""
    
    def __init__(self, total: int, description: str = "Progress"):
        self.total = total
        self.current = 0
        self.description = description
        self.start_time = datetime.now(timezone.utc)
    
    def update(self, n: int = 1):
        self.current += n
        self._print()
    
    def _print(self):
        pct = self.current / self.total * 100 if self.total > 0 else 0
        elapsed = (datetime.now(timezone.utc) - self.start_time).total_seconds()
        if self.current > 0:
            eta = elapsed / self.current * (self.total - self.current)
            eta_str = f" | ETA: {format_duration(eta)}"
        else:
            eta_str = ""
        print(f"\r{self.description}: {self.current}/{self.total} ({pct:.1f}%){eta_str}", end="", flush=True)
    
    def finish(self):
        elapsed = (datetime.now(timezone.utc) - self.start_time).total_seconds()
        print(f"\r{self.description}: {self.total}/{self.total} (100%) | Completed in {format_duration(elapsed)}")


def safe_divide(num: float, denom: float, default: float = 0.0) -> float:
    """Safe division with default"""
    return num / denom if denom != 0 else default


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value to range"""
    return max(min_val, min(max_val, value))


def moving_average(values: List[float], window: int) -> List[float]:
    """Compute moving average"""
    if len(values) < window:
        return values
    result = []
    for i in range(len(values)):
        start = max(0, i - window + 1)
        result.append(sum(values[start:i+1]) / (i - start + 1))
    return result