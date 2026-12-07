---
name: Experiment Management
description: Track experiments in the SQLite warroom tracker with seeds, hashes, resource costs and decisions; maintain best-solution lineage and comparison reports; use for every model run
---

# Skill: Experiment Management

## Purpose
Comprehensive experiment tracking, comparison, and reproducibility management.

## When to Use
- Every experiment (Experiment Manager)
- Model training, hyperparameter search, feature engineering, ensembling
- Pre-submission model selection

## Methodology

### 1. Experiment Schema (SQLite)
```sql
CREATE TABLE experiments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id TEXT UNIQUE NOT NULL,  -- UUID
    timestamp TEXT NOT NULL,             -- ISO 8601
    hypothesis TEXT NOT NULL,
    model TEXT NOT NULL,                 -- Algorithm/architecture name
    algorithm TEXT,
    parameters TEXT NOT NULL,            -- JSON
    seed INTEGER NOT NULL,
    validation_method TEXT NOT NULL,     -- e.g., "StratifiedKFold(n_splits=5, seed=42)"
    metric_name TEXT NOT NULL,           -- Competition metric
    metric_value REAL NOT NULL,          -- Primary metric
    metric_std REAL,                     -- CV std
    secondary_metrics TEXT,              -- JSON: {auc: 0.89, logloss: 0.34}
    runtime_seconds REAL,
    memory_mb REAL,
    gpu_hours REAL,
    api_tokens INTEGER,
    api_cost_usd REAL,
    code_hash TEXT NOT NULL,             -- Git commit hash
    data_hash TEXT NOT NULL,             -- Dataset version hash
    environment_hash TEXT,               -- Conda/pip freeze hash
    findings TEXT,
    decision TEXT NOT NULL,              -- promote / reject / iterate / baseline
    parent_experiment_id TEXT,           -- For lineage
    tags TEXT                            -- JSON array
);
CREATE TABLE artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id TEXT NOT NULL,
    artifact_type TEXT NOT NULL,         -- model / predictions / oof / logs / config
    path TEXT NOT NULL,
    hash TEXT NOT NULL,
    size_bytes INTEGER,
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id)
);
CREATE TABLE best_solution (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id TEXT UNIQUE NOT NULL,
    promoted_at TEXT NOT NULL,
    promotion_reason TEXT,
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id)
);
```

### 2. Experiment Logging Protocol
Every experiment MUST log:
- **Before:** Hypothesis, expected outcome, resource estimate
- **During:** Resource monitoring (memory, GPU, tokens)
- **After:** All metrics, findings, decision, artifact paths

### 3. Comparison Utilities
```python
# Compare experiments
compare(experiment_ids, metric="metric_value")
# Pareto frontier
pareto(experiment_ids, x="runtime_seconds", y="metric_value")
# Lineage
lineage(experiment_id)  # Shows parent chain
# Best solution
get_best_solution()
```

### 4. Decision Framework
| Decision | Criteria |
|----------|----------|
| promote | Beats current best on primary metric, passes validation |
| iterate | Promising but needs tuning, logs specific next steps |
| reject | Worse than baseline, leakage detected, failed validation |
| baseline | New baseline established |

### 5. Reproducibility Package
For promoted experiments:
- `reproduce.sh`: Environment setup + run command
- `environment.yml` / `requirements.txt` (pinned)
- Dockerfile for final submissions
- Data version reference (DVC or hash)

### 6. Output
- EXPERIMENT_LOG.md: Narrative summary of key experiments
- Experiment DB: Full queryable history
- Comparison reports: HTML/Markdown for Commander review
- Best solution: Checkpointed with full lineage

## Integration
- Experiment Manager owns the DB
- All specialists log experiments via warroom.experiment_tracker
- Commander reviews comparison reports
- Validation Auditor verifies promoted experiments
- Red Team stress-tests best solution