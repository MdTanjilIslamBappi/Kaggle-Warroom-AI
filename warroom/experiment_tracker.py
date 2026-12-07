"""
Experiment Tracking System - SQLite-based experiment management
Per AGENTS.md Section 9 and experiment-management skill
"""
import sqlite3
import json
import uuid
import hashlib
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, asdict
from contextlib import contextmanager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Experiment:
    """Experiment record"""
    experiment_id: str
    timestamp: str
    hypothesis: str
    model: str
    algorithm: Optional[str]
    parameters: Dict[str, Any]
    seed: int
    validation_method: str
    metric_name: str
    metric_value: float
    metric_std: Optional[float]
    secondary_metrics: Dict[str, float]
    runtime_seconds: float
    memory_mb: float
    gpu_hours: float
    api_tokens: int
    api_cost_usd: float
    code_hash: str
    data_hash: str
    environment_hash: str
    findings: str
    decision: str
    parent_experiment_id: Optional[str]
    tags: List[str]


@dataclass
class Artifact:
    """Experiment artifact"""
    id: int
    experiment_id: str
    artifact_type: str
    path: str
    hash: str
    size_bytes: int


class ExperimentTracker:
    """
    SQLite-based experiment tracker with full lineage and reproducibility.
    
    Usage:
        tracker = ExperimentTracker("./competitions/my-comp/experiments.db")
        exp_id = tracker.log_experiment(
            hypothesis="Test LightGBM with new features",
            model="LightGBM",
            parameters={"n_estimators": 100, "learning_rate": 0.1},
            seed=42,
            validation_method="StratifiedKFold(n_splits=5, seed=42)",
            metric_name="AUC",
            metric_value=0.89,
            runtime_seconds=120,
            memory_mb=2048,
            findings="Improvement over baseline",
            decision="promote"
        )
    """
    
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema"""
        with self._conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS experiments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    experiment_id TEXT UNIQUE NOT NULL,
                    timestamp TEXT NOT NULL,
                    hypothesis TEXT NOT NULL,
                    model TEXT NOT NULL,
                    algorithm TEXT,
                    parameters TEXT NOT NULL,
                    seed INTEGER NOT NULL,
                    validation_method TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    metric_value REAL NOT NULL,
                    metric_std REAL,
                    secondary_metrics TEXT,
                    runtime_seconds REAL,
                    memory_mb REAL,
                    gpu_hours REAL,
                    api_tokens INTEGER,
                    api_cost_usd REAL,
                    code_hash TEXT NOT NULL,
                    data_hash TEXT NOT NULL,
                    environment_hash TEXT,
                    findings TEXT,
                    decision TEXT NOT NULL,
                    parent_experiment_id TEXT,
                    tags TEXT
                );
                
                CREATE TABLE IF NOT EXISTS artifacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    experiment_id TEXT NOT NULL,
                    artifact_type TEXT NOT NULL,
                    path TEXT NOT NULL,
                    hash TEXT NOT NULL,
                    size_bytes INTEGER,
                    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id)
                );
                
                CREATE TABLE IF NOT EXISTS best_solution (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    experiment_id TEXT UNIQUE NOT NULL,
                    promoted_at TEXT NOT NULL,
                    promotion_reason TEXT,
                    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id)
                );
                
                CREATE INDEX IF NOT EXISTS idx_experiments_metric 
                ON experiments(metric_value DESC);
                CREATE INDEX IF NOT EXISTS idx_experiments_decision 
                ON experiments(decision);
                CREATE INDEX IF NOT EXISTS idx_experiments_model 
                ON experiments(model);
                CREATE INDEX IF NOT EXISTS idx_artifacts_experiment 
                ON artifacts(experiment_id);
            """)
    
    @contextmanager
    def _conn(self):
        """Database connection context manager"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def log_experiment(
        self,
        hypothesis: str,
        model: str,
        parameters: Dict[str, Any],
        seed: int,
        validation_method: str,
        metric_name: str,
        metric_value: float,
        runtime_seconds: float,
        memory_mb: float,
        findings: str,
        decision: str,
        algorithm: Optional[str] = None,
        metric_std: Optional[float] = None,
        secondary_metrics: Optional[Dict[str, float]] = None,
        gpu_hours: float = 0.0,
        api_tokens: int = 0,
        api_cost_usd: float = 0.0,
        parent_experiment_id: Optional[str] = None,
        tags: Optional[List[str]] = None,
        code_hash: Optional[str] = None,
        data_hash: Optional[str] = None,
        environment_hash: Optional[str] = None,
    ) -> str:
        """
        Log a new experiment.
        
        Returns:
            experiment_id (UUID)
        """
        experiment_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        
        # Auto-compute hashes if not provided
        if code_hash is None:
            code_hash = get_git_hash()
        if data_hash is None:
            data_hash = "unknown"  # Would be computed from data version
        if environment_hash is None:
            environment_hash = get_environment_hash()
        
        exp = Experiment(
            experiment_id=experiment_id,
            timestamp=timestamp,
            hypothesis=hypothesis,
            model=model,
            algorithm=algorithm,
            parameters=parameters,
            seed=seed,
            validation_method=validation_method,
            metric_name=metric_name,
            metric_value=metric_value,
            metric_std=metric_std,
            secondary_metrics=secondary_metrics or {},
            runtime_seconds=runtime_seconds,
            memory_mb=memory_mb,
            gpu_hours=gpu_hours,
            api_tokens=api_tokens,
            api_cost_usd=api_cost_usd,
            code_hash=code_hash,
            data_hash=data_hash,
            environment_hash=environment_hash,
            findings=findings,
            decision=decision,
            parent_experiment_id=parent_experiment_id,
            tags=tags or [],
        )
        
        with self._conn() as conn:
            conn.execute("""
                INSERT INTO experiments (
                    experiment_id, timestamp, hypothesis, model, algorithm, parameters,
                    seed, validation_method, metric_name, metric_value, metric_std,
                    secondary_metrics, runtime_seconds, memory_mb, gpu_hours,
                    api_tokens, api_cost_usd, code_hash, data_hash, environment_hash,
                    findings, decision, parent_experiment_id, tags
                ) VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
            """, (
                exp.experiment_id, exp.timestamp, exp.hypothesis, exp.model,
                exp.algorithm, json.dumps(exp.parameters), exp.seed,
                exp.validation_method, exp.metric_name, exp.metric_value,
                exp.metric_std, json.dumps(exp.secondary_metrics),
                exp.runtime_seconds, exp.memory_mb, exp.gpu_hours,
                exp.api_tokens, exp.api_cost_usd, exp.code_hash,
                exp.data_hash, exp.environment_hash, exp.findings,
                exp.decision, exp.parent_experiment_id, json.dumps(exp.tags)
            ))
        
        logger.info(f"Logged experiment {experiment_id}: {hypothesis} -> {decision} ({metric_name}={metric_value:.4f})")
        
        # Auto-promote if decision is "promote" and beats current best
        if decision == "promote":
            self._maybe_promote_best(experiment_id, metric_value)
        
        return experiment_id
    
    def _maybe_promote_best(self, experiment_id: str, metric_value: float):
        """Promote to best solution if beats current best"""
        with self._conn() as conn:
            current = conn.execute(
                "SELECT e.metric_value FROM best_solution b JOIN experiments e ON b.experiment_id = e.experiment_id"
            ).fetchone()
            
            if current is None or metric_value > current[0]:
                self.promote_best(experiment_id, f"New best {metric_value:.4f}")
    
    def promote_best(self, experiment_id: str, reason: str):
        """Promote experiment as best solution"""
        with self._conn() as conn:
            # Remove current best
            conn.execute("DELETE FROM best_solution")
            # Add new best
            conn.execute("""
                INSERT INTO best_solution (experiment_id, promoted_at, promotion_reason)
                VALUES (?, ?, ?)
            """, (experiment_id, datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), reason))
        logger.info(f"Promoted {experiment_id} as best solution: {reason}")
    
    def get_best_solution(self) -> Optional[Experiment]:
        """Get current best solution"""
        with self._conn() as conn:
            row = conn.execute("""
                SELECT e.* FROM best_solution b
                JOIN experiments e ON b.experiment_id = e.experiment_id
            """).fetchone()
            return self._row_to_experiment(row) if row else None
    
    def get_experiment(self, experiment_id: str) -> Optional[Experiment]:
        """Get experiment by ID"""
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM experiments WHERE experiment_id = ?", (experiment_id,)
            ).fetchone()
            return self._row_to_experiment(row) if row else None
    
    def list_experiments(
        self,
        model: Optional[str] = None,
        decision: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[Experiment]:
        """List experiments with optional filters"""
        query = "SELECT * FROM experiments WHERE 1=1"
        params = []
        
        if model:
            query += " AND model = ?"
            params.append(model)
        if decision:
            query += " AND decision = ?"
            params.append(decision)
        
        query += " ORDER BY metric_value DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        with self._conn() as conn:
            rows = conn.execute(query, params).fetchall()
            return [self._row_to_experiment(row) for row in rows]
    
    def compare_experiments(self, experiment_ids: List[str]) -> List[Experiment]:
        """Compare multiple experiments (sorted by metric_value descending)"""
        if not experiment_ids:
            return []
        placeholders = ",".join("?" * len(experiment_ids))
        with self._conn() as conn:
            rows = conn.execute(
                f"SELECT * FROM experiments WHERE experiment_id IN ({placeholders}) ORDER BY metric_value DESC",
                experiment_ids
            ).fetchall()
            return [self._row_to_experiment(row) for row in rows]
    
    def get_pareto_frontier(
        self,
        x_metric: str = "runtime_seconds",
        y_metric: str = "metric_value",
        model: Optional[str] = None,
    ) -> List[Experiment]:
        """Get Pareto frontier (non-dominated experiments)"""
        experiments = self.list_experiments(model=model, limit=1000)
        
        # Filter valid
        valid = [e for e in experiments if getattr(e, x_metric, None) is not None and getattr(e, y_metric, None) is not None]
        
        # Sort by x ascending
        valid.sort(key=lambda e: getattr(e, x_metric))
        
        # Find non-dominated (Pareto optimal)
        pareto = []
        best_y = -float('inf')
        for exp in valid:
            y_val = getattr(exp, y_metric)
            if y_val > best_y:
                pareto.append(exp)
                best_y = y_val
        
        return pareto
    
    def get_lineage(self, experiment_id: str) -> List[Experiment]:
        """Get full lineage (parents) of an experiment"""
        lineage = []
        current_id = experiment_id
        
        while current_id:
            exp = self.get_experiment(current_id)
            if not exp:
                break
            lineage.append(exp)
            current_id = exp.parent_experiment_id
        
        return lineage
    
    def add_artifact(
        self,
        experiment_id: str,
        artifact_type: str,
        path: str,
    ) -> Artifact:
        """Register an artifact for an experiment"""
        path_obj = Path(path)
        if not path_obj.exists():
            raise FileNotFoundError(f"Artifact not found: {path}")
        
        with open(path_obj, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()[:16]
        
        size = path_obj.stat().st_size
        
        with self._conn() as conn:
            cursor = conn.execute("""
                INSERT INTO artifacts (experiment_id, artifact_type, path, hash, size_bytes)
                VALUES (?, ?, ?, ?, ?)
            """, (experiment_id, artifact_type, str(path_obj.absolute()), file_hash, size))
            artifact_id = cursor.lastrowid
        
        return Artifact(
            id=artifact_id,
            experiment_id=experiment_id,
            artifact_type=artifact_type,
            path=str(path_obj.absolute()),
            hash=file_hash,
            size_bytes=size,
        )
    
    def get_artifacts(self, experiment_id: str) -> List[Artifact]:
        """Get all artifacts for an experiment"""
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM artifacts WHERE experiment_id = ?", (experiment_id,)
            ).fetchall()
            return [Artifact(**dict(row)) for row in rows]
    
    def generate_comparison_report(self, experiment_ids: List[str]) -> str:
        """Generate Markdown comparison report"""
        experiments = self.compare_experiments(experiment_ids)
        
        if not experiments:
            return "No experiments found."
        
        lines = ["# Experiment Comparison Report", "", f"Generated: {datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}Z", ""]
        
        # Table
        headers = ["ID", "Model", "Metric", "Value", "Std", "Runtime (s)", "Memory (MB)", "Decision", "Hypothesis"]
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
        
        for exp in experiments:
            lines.append("| " + " | ".join([
                exp.experiment_id,
                exp.model,
                exp.metric_name,
                f"{exp.metric_value:.4f}",
                f"{exp.metric_std:.4f}" if exp.metric_std else "N/A",
                f"{exp.runtime_seconds:.1f}",
                f"{exp.memory_mb:.0f}",
                exp.decision,
                exp.hypothesis[:50] + "..." if len(exp.hypothesis) > 50 else exp.hypothesis,
            ]) + " |")
        
        lines.append("")
        
        # Best
        best = max(experiments, key=lambda e: e.metric_value)
        lines.append(f"**Best:** {best.experiment_id} ({best.metric_name}={best.metric_value:.4f})")
        
        return "\n".join(lines)
    
    def _row_to_experiment(self, row: sqlite3.Row) -> Experiment:
        return Experiment(
            experiment_id=row["experiment_id"],
            timestamp=row["timestamp"],
            hypothesis=row["hypothesis"],
            model=row["model"],
            algorithm=row["algorithm"],
            parameters=json.loads(row["parameters"]),
            seed=row["seed"],
            validation_method=row["validation_method"],
            metric_name=row["metric_name"],
            metric_value=row["metric_value"],
            metric_std=row["metric_std"],
            secondary_metrics=json.loads(row["secondary_metrics"] or "{}"),
            runtime_seconds=row["runtime_seconds"],
            memory_mb=row["memory_mb"],
            gpu_hours=row["gpu_hours"],
            api_tokens=row["api_tokens"],
            api_cost_usd=row["api_cost_usd"],
            code_hash=row["code_hash"],
            data_hash=row["data_hash"],
            environment_hash=row["environment_hash"],
            findings=row["findings"],
            decision=row["decision"],
            parent_experiment_id=row["parent_experiment_id"],
            tags=json.loads(row["tags"] or "[]"),
        )


def get_git_hash() -> str:
    """Get current git commit hash"""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            return result.stdout.strip()[:12]
    except Exception:
        pass
    return "no-git"


def get_environment_hash() -> str:
    """Get environment hash (conda/pip freeze)"""
    try:
        # Try conda first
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