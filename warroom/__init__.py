"""
Kaggle Warroom AI - Core Package
"""
from .experiment_tracker import ExperimentTracker
from .competition_init import CompetitionInitializer
from .resource_monitor import ResourceMonitor
from .validation import CompetitionValidator
from .utils import get_git_hash, get_data_hash, get_environment_hash

__version__ = "1.0.0"
__all__ = [
    "ExperimentTracker",
    "CompetitionInitializer",
    "ResourceMonitor",
    "CompetitionValidator",
    "get_git_hash",
    "get_data_hash",
    "get_environment_hash",
]