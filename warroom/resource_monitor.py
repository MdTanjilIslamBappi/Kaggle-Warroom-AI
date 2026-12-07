"""
Resource Monitor - Enforces resource policies and tracks consumption
Per AGENTS.md Section 10 and resource-optimisation skill
"""
import json
import os
import subprocess
import time
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ResourceBudget:
    """Resource budget for a competition phase"""
    nvidia_api_tokens: int = 100000  # Free tier estimate
    kaggle_gpu_hours_per_week: float = 30.0
    local_gpu_hours: float = float('inf')
    storage_gb: float = 50.0
    api_calls_per_day: int = 1000


@dataclass
class ResourceUsage:
    """Current resource usage"""
    nvidia_api_tokens_used: int = 0
    kaggle_gpu_hours_used: float = 0.0
    local_gpu_hours_used: float = 0.0
    storage_gb_used: float = 0.0
    api_calls_today: int = 0
    last_updated: str = ""


class ResourceMonitor:
    """
    Monitors and enforces resource policies.
    
    Usage:
        monitor = ResourceMonitor("./competitions/my-comp")
        monitor.check_api_limits()  # Raises if free tier exhausted
        cost = monitor.estimate_experiment_cost(model="nemotron-3-ultra", tokens=100000)
        monitor.log_usage("ml-architect", "training", {"gpu_hours": 2.5})
    """
    
    def __init__(self, competition_path: str, budget: Optional[ResourceBudget] = None):
        self.competition_path = Path(competition_path)
        self.budget = budget or ResourceBudget()
        self.usage_file = self.competition_path / "RESOURCE_USAGE.json"
        self.usage = self._load_usage()
    
    def _load_usage(self) -> ResourceUsage:
        if self.usage_file.exists():
            try:
                with open(self.usage_file) as f:
                    data = json.load(f)
                return ResourceUsage(**data)
            except Exception:
                pass
        return ResourceUsage(last_updated=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"))
    
    def _save_usage(self):
        self.usage.last_updated = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        with open(self.usage_file, "w") as f:
            json.dump(asdict(self.usage), f, indent=2)
    
    def check_api_limits(self) -> Dict[str, Any]:
        """
        Check if free API limits are exhausted.
        Raises RuntimeError if NVIDIA free tier exhausted.
        """
        status = {
            "nvidia_api": {
                "used": self.usage.nvidia_api_tokens_used,
                "budget": self.budget.nvidia_api_tokens,
                "remaining": self.budget.nvidia_api_tokens - self.usage.nvidia_api_tokens_used,
                "pct_used": self.usage.nvidia_api_tokens_used / self.budget.nvidia_api_tokens * 100,
                "exhausted": self.usage.nvidia_api_tokens_used >= self.budget.nvidia_api_tokens,
            },
            "kaggle_gpu": {
                "used_this_week": self.usage.kaggle_gpu_hours_used,
                "budget_per_week": self.budget.kaggle_gpu_hours_per_week,
                "remaining": self.budget.kaggle_gpu_hours_per_week - self.usage.kaggle_gpu_hours_used,
            },
            "storage": {
                "used_gb": self.usage.storage_gb_used,
                "budget_gb": self.budget.storage_gb,
                "remaining_gb": self.budget.storage_gb - self.usage.storage_gb_used,
            },
        }
        
        # Check critical limits
        if status["nvidia_api"]["exhausted"]:
            msg = "NVIDIA API free tier exhausted! Stopping API-dependent execution."
            logger.error(msg)
            self._log_exhaustion("nvidia_api")
            raise RuntimeError(msg)
        
        # Warnings at 80%
        if status["nvidia_api"]["pct_used"] >= 80:
            logger.warning(f"NVIDIA API at {status['nvidia_api']['pct_used']:.1f}% - prepare fallback")
        
        if status["kaggle_gpu"]["remaining"] < 5:
            logger.warning(f"Kaggle GPU hours remaining: {status['kaggle_gpu']['remaining']:.1f}")
        
        return status
    
    def _log_exhaustion(self, resource: str):
        """Log resource exhaustion to RESOURCE_REPORT.md"""
        report_path = self.competition_path / "RESOURCE_REPORT.md"
        if report_path.exists():
            content = report_path.read_text()
            exhaustion_log = f"\n## Resource Exhaustion: {resource}\n- **Date:** {datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}Z\n- **Action:** Switched to local models / Kaggle compute\n"
            if "## Resource Exhaustion" not in content:
                content += "\n# Resource Exhaustion Log\n"
            content += exhaustion_log
            report_path.write_text(content)
    
    def estimate_experiment_cost(
        self,
        model: str,
        tokens: int = 0,
        gpu_hours: float = 0.0,
        data_size_gb: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Estimate resource cost for an experiment.
        Returns cost estimate with go/no-go recommendation.
        """
        # Model-specific token estimates (rough)
        model_tokens_per_call = {
            "nemotron-3-ultra": 4000,
            "nemotron-3-ultra-550b": 4000,
            "gemini-2.5-flash": 1000,
            "local": 0,
        }
        
        tokens_per_call = model_tokens_per_call.get(model, 2000)
        estimated_calls = max(1, tokens // tokens_per_call)
        estimated_api_tokens = estimated_calls * tokens_per_call
        
        # GPU hours estimate (if not provided)
        if gpu_hours == 0.0:
            gpu_hours = 0.5  # Default pilot estimate
        
        cost_units = gpu_hours * 10 + estimated_api_tokens / 1000
        
        # Check against budget
        api_ok = (self.usage.nvidia_api_tokens_used + estimated_api_tokens) < self.budget.nvidia_api_tokens
        gpu_ok = (self.usage.kaggle_gpu_hours_used + gpu_hours) < self.budget.kaggle_gpu_hours_per_week
        storage_ok = (self.usage.storage_gb_used + data_size_gb) < self.budget.storage_gb
        
        recommendation = "proceed"
        warnings = []
        
        if not api_ok:
            recommendation = "reduce_scope_or_use_local"
            warnings.append("Would exceed NVIDIA API budget")
        if not gpu_ok:
            recommendation = "reduce_scope_or_use_local"
            warnings.append("Would exceed Kaggle GPU budget")
        if not storage_ok:
            recommendation = "cleanup_required"
            warnings.append("Would exceed storage budget")
        
        if cost_units > 100:
            recommendation = "requires_commander_approval"
            warnings.append("High cost experiment - Commander approval required")
        
        return {
            "estimated_api_tokens": estimated_api_tokens,
            "estimated_gpu_hours": gpu_hours,
            "estimated_storage_gb": data_size_gb,
            "cost_units": cost_units,
            "recommendation": recommendation,
            "warnings": warnings,
            "budget_status": self.check_api_limits(),
        }
    
    def log_usage(
        self,
        agent: str,
        operation: str,
        resources: Dict[str, Any],
    ):
        """Log resource usage from an agent operation"""
        # Update usage
        if "nvidia_api_tokens" in resources:
            self.usage.nvidia_api_tokens_used += resources["nvidia_api_tokens"]
        if "kaggle_gpu_hours" in resources:
            self.usage.kaggle_gpu_hours_used += resources["kaggle_gpu_hours"]
        if "local_gpu_hours" in resources:
            self.usage.local_gpu_hours_used += resources["local_gpu_hours"]
        if "storage_gb" in resources:
            self.usage.storage_gb_used += resources["storage_gb"]
        if "api_calls" in resources:
            self.usage.api_calls_today += resources["api_calls"]
        
        self._save_usage()
        
        # Log to RESOURCE_REPORT.md
        self._append_to_report(agent, operation, resources)
        
        logger.info(f"Resource usage logged: {agent} - {operation} - {resources}")
    
    def _append_to_report(self, agent: str, operation: str, resources: Dict[str, Any]):
        """Append usage to RESOURCE_REPORT.md"""
        report_path = self.competition_path / "RESOURCE_REPORT.md"
        
        entry = f"""
### {datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}Z - {agent} - {operation}
- **Resources:** {json.dumps(resources)}
- **Cumulative API Tokens:** {self.usage.nvidia_api_tokens_used}
- **Cumulative GPU Hours:** {self.usage.kaggle_gpu_hours_used:.2f}
- **Cumulative Storage:** {self.usage.storage_gb_used:.2f} GB
"""
        
        if report_path.exists():
            content = report_path.read_text()
            # Find "## Experiment Costs" section and append after it
            if "## Experiment Costs" in content:
                parts = content.split("## Experiment Costs")
                content = parts[0] + "## Experiment Costs" + entry + parts[1]
            else:
                content += entry
        else:
            content = f"# Resource Report\n\n## Experiment Costs{entry}"
        
        report_path.write_text(content)
    
    def get_usage_summary(self) -> Dict[str, Any]:
        """Get current usage summary"""
        return {
            "usage": asdict(self.usage),
            "budget": asdict(self.budget),
            "status": self.check_api_limits(),
        }
    
    def reset_daily_counters(self):
        """Reset daily counters (call at start of day)"""
        self.usage.api_calls_today = 0
        self._save_usage()


def get_gpu_memory_usage() -> Dict[str, float]:
    """Get current GPU memory usage in MB"""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            lines = result.stdout.strip().split("\n")
            gpus = []
            for line in lines:
                used, total = map(int, line.split(","))
                gpus.append({"used_mb": used, "total_mb": total, "pct": used/total*100})
            return {"gpus": gpus, "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}
    except Exception:
        pass
    return {"gpus": [], "error": "nvidia-smi not available"}


def get_disk_usage(path: str) -> Dict[str, float]:
    """Get disk usage for path in GB"""
    try:
        result = subprocess.run(["df", "-BG", path], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            lines = result.stdout.strip().split("\n")
            if len(lines) > 1:
                parts = lines[1].split()
                total = float(parts[1].rstrip("G"))
                used = float(parts[2].rstrip("G"))
                avail = float(parts[3].rstrip("G"))
                return {"total_gb": total, "used_gb": used, "avail_gb": avail, "pct": used/total*100}
    except Exception:
        pass
    return {"error": "df not available"}