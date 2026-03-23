"""
ZNIE Configuration Management v22.1
Centralised, environment-aware configuration for all ZNIE subsystems.
"""

from dataclasses import dataclass, field
from typing import Optional
import os


@dataclass
class ZNIEConfig:
    """Configuration container for the ZNIE module suite."""

    # Score thresholds
    nprs_high_threshold: float = 0.65
    std_critical_threshold: float = 0.75
    cold_flag_threshold: float = 0.70

    # Data paths (configurable, not hardcoded)
    nations_json_path: Optional[str] = None
    logs_dir: str = "logs/znie"
    resilience_dir: str = "resilience/znie"

    # Runtime
    max_parallel_workers: int = 8
    analysis_timeout_seconds: int = 30
    enable_async: bool = True

    # Feature flags
    enable_ml_features: bool = False   # True when scipy/sklearn available
    enable_live_feeds: bool = False     # True when API keys configured

    @classmethod
    def from_env(cls) -> "ZNIEConfig":
        """Create a ZNIEConfig populated from environment variables."""
        return cls(
            nations_json_path=os.getenv("ZNIE_NATIONS_JSON"),
            logs_dir=os.getenv("ZNIE_LOGS_DIR", "logs/znie"),
            resilience_dir=os.getenv("ZNIE_RESILIENCE_DIR", "resilience/znie"),
            max_parallel_workers=int(os.getenv("ZNIE_MAX_WORKERS", "8")),
            analysis_timeout_seconds=int(os.getenv("ZNIE_TIMEOUT", "30")),
            enable_ml_features=os.getenv("ZNIE_ML", "false").lower() == "true",
            enable_live_feeds=os.getenv("ZNIE_LIVE_FEEDS", "false").lower() == "true",
        )


_default_config: ZNIEConfig = ZNIEConfig()


def get_config() -> ZNIEConfig:
    """Return the current global ZNIE configuration."""
    return _default_config


def set_config(cfg: ZNIEConfig) -> None:
    """Replace the global ZNIE configuration."""
    global _default_config
    _default_config = cfg
