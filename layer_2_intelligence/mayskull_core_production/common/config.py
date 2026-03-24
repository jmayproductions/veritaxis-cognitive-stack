import os
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
import yaml
import logging

logger = logging.getLogger("mayskull.config")

# Define Defaults
class CoreConfig(BaseModel):
    environment: str = "production"
    log_level: str = "INFO"
    data_dir: str = "./data"
    system_name: str = "MaySkull System"

class MaySkullConfig(BaseModel):
    core: CoreConfig = Field(default_factory=CoreConfig)
    # Flexible sections for gradual migration
    providers: Dict[str, Any] = Field(default_factory=dict)
    plugins: Dict[str, Any] = Field(default_factory=dict)
    integration: Dict[str, Any] = Field(default_factory=dict)
    memory: Dict[str, Any] = Field(default_factory=dict)

class ConfigManager:
    _instance = None
    _config: MaySkullConfig = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        # 1. Start with empty dict
        config_data = {}
        
        # 2. Look for config files in standard locations
        # Priority: Env Var > CWD/mayskull.yaml > Home/.mayskull/config.yaml
        
        candidates = [
            Path("mayskull.yaml"),
            Path("config/mayskull.yaml"),
            Path.home() / ".mayskull" / "config.yaml"
        ]
        
        env_path = os.getenv("MAYSKULL_CONFIG")
        if env_path:
            candidates.insert(0, Path(env_path))

        loaded_path = None
        for path in candidates:
            if path.exists():
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = yaml.safe_load(f)
                        if data:
                            config_data.update(data)
                            loaded_path = path
                            break
                except Exception as e:
                    logger.warning(f"Failed to load config from {path}: {e}")

        # 3. Init model
        try:
            self._config = MaySkullConfig(**config_data)
            if loaded_path:
                logger.info(f"Loaded configuration from {loaded_path}")
        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            # Fallback to defaults
            self._config = MaySkullConfig()

    @property
    def config(self) -> MaySkullConfig:
        return self._config

# Global instance
manager = ConfigManager()
config = manager.config
