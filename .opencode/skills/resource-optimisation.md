---
name: Resource Optimisation
description: Estimate and track API tokens, GPU hours and storage against free-tier budgets, with cost estimation before expensive runs and exhaustion protocols; use before executing any costly experiment
---

# Skill: Resource Optimisation

## Purpose
Maximise competition performance within strict resource constraints.

## When to Use
- Competition planning (Commander)
- Before expensive experiments (Experiment Manager)
- Ongoing monitoring (all agents)
- Free API exhaustion protocol

## Methodology

### 1. Resource Budgeting
| Resource | Free Tier | Budget Allocation | Monitoring |
|----------|-----------|-------------------|------------|
| NVIDIA API (Nemotron) | Free while available | 80% research, 20% experiments | Token counter per session |
| Kaggle GPU | 30 hrs/week | 50% training, 30% CV, 20% inference | Kaggle API usage |
| Local GPU | Unlimited | Primary for heavy training | nvidia-smi logging |
| Colab Free | 12 hrs/session | Backup, lightweight | Session tracking |
| Storage | Kaggle 20GB + local | Datasets, artifacts, models | Disk usage alerts |
| API Calls (Kaggle, other) | Rate limited | Batched, cached | Request logging |

### 2. Experiment Cost Estimation
Before ANY expensive experiment:
```python
def estimate_cost(model_type, data_size, n_trials, n_folds, n_seeds):
    # Training time estimate (from pilot)
    time_per_fit = pilot_timing(model_type, data_size)
    total_fits = n_trials * n_folds * n_seeds
    gpu_hours = time_per_fit * total_fits / 3600
    
    # API tokens (if using LLM for code gen, etc.)
    api_tokens = estimate_api_tokens(model_type, n_trials)
    
    # Cost in "resource units" (normalized)
    cost = gpu_hours * 10 + api_tokens / 1000
    
    return {
        "gpu_hours": gpu_hours,
        "api_tokens": api_tokens,
        "cost_units": cost,
        "recommendation": "proceed" if cost < budget else "reduce_scope"
    }
```

### 3. Optimisation Strategies

#### Compute
- **Pilot Runs:** 10% data, 1 epoch → extrapolate
- **Early Stopping:** Aggressive (patience=10-20)
- **Gradient Accumulation:** Simulate larger batch sizes
- **Mixed Precision:** FP16/BF16 always
- **Gradient Checkpointing:** Trade compute for memory
- **Model Parallelism:** Only when single GPU insufficient
- **Distillation:** Large teacher → small student for inference

#### API Usage (NVIDIA Free Tier)
- **Batch Requests:** Combine prompts
- **Cache Responses:** Hash prompt → cache result
- **Local Models:** Use for simple tasks (code gen, formatting)
- **Token Budget:** Track per session, alert at 80%
- **Fallback:** Switch to local/Gemini flash when exhausted

#### Data
- **Streaming:** Iterate datasets, don't load all
- **Compression:** Parquet + compression (zstd)
- **Feature Store:** Reuse computed features
- **Caching:** Preprocessing results cached by hash

#### Memory
- **Data Types:** int8, float16, category where possible
- **Chunking:** Process in chunks, not full matrices
- **Generators:** Yield batches, not lists
- **Garbage Collection:** Explicit del, gc.collect()

### 4. Monitoring & Alerts
```python
class ResourceMonitor:
    def check_limits(self):
        # GPU memory > 90% → alert
        # API tokens > 80% budget → alert
        # Disk > 85% → alert
        # Session time > 4 hrs → checkpoint
    
    def estimate_experiment(self, experiment_spec):
        # Returns cost estimate, warnings
    
    def log_usage(self, agent, operation, resources):
        # Persistent logging to RESOURCE_REPORT.md
```

### 5. Free API Exhaustion Protocol
1. **Detect:** API returns 429/quota exceeded OR monitor hits limit
2. **Stop:** Immediately halt API-dependent operations
3. **Report:** Log in RESOURCE_REPORT.md, notify Commander
4. **Switch:** Local models (Ollama, vLLM) or Kaggle compute
5. **Document:** Lessons learned, alternative strategies

### 6. Output
- RESOURCE_REPORT.md (updated continuously)
- Per-experiment cost estimates in DECISION_LOG.md
- Budget utilisation dashboard (CLI)
- Alerts via Commander notification

## Integration
- Experiment Manager enforces estimation before execution
- Commander allocates budgets per phase
- All agents use ResourceMonitor for API calls
- Validation Auditor checks resource compliance