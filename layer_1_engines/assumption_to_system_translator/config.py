"""
Configuration management for AST Framework

Handles environment variables, config files, and defaults.
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class ASTConfig:
    """AST configuration object"""
    api_key: str
    project_dir: Path
    log_dir: Path
    log_level: str = "INFO"
    mode: str = "batch"  # interactive, batch, strict
    verbose: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "api_key": self.api_key,
            "project_dir": str(self.project_dir),
            "log_dir": str(self.log_dir),
            "log_level": self.log_level,
            "mode": self.mode,
            "verbose": self.verbose,
        }


class ConfigManager:
    """Manage AST configuration from multiple sources"""
    
    def __init__(self, project_dir: Optional[Path] = None):
        self.project_dir = Path(project_dir) if project_dir else Path.cwd()
        self.config_file = self.project_dir / ".ast.config.json"
    
    def get_api_key(self) -> str:
        """Get API key from env or config"""
        # Try env var first
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if api_key:
            return api_key
        
        # Try config file
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    if "api_key" in config:
                        return config["api_key"]
            except Exception:
                pass
        
        raise ValueError(
            "API key not found. Set ANTHROPIC_API_KEY environment variable "
            "or add 'api_key' to .ast.config.json"
        )
    
    def load_config(self) -> ASTConfig:
        """Load configuration from all sources"""
        api_key = self.get_api_key()
        log_dir = self.project_dir / "logs"
        
        config = ASTConfig(
            api_key=api_key,
            project_dir=self.project_dir,
            log_dir=log_dir,
            log_level=os.environ.get("AST_LOG_LEVEL", "INFO"),
            mode=os.environ.get("AST_MODE", "batch"),
            verbose=os.environ.get("AST_VERBOSE", "").lower() in ("true", "1", "yes"),
        )
        
        # Override with config file if present
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    file_config = json.load(f)
                    if "log_level" in file_config:
                        config.log_level = file_config["log_level"]
                    if "mode" in file_config:
                        config.mode = file_config["mode"]
                    if "verbose" in file_config:
                        config.verbose = file_config["verbose"]
                    if "log_dir" in file_config:
                        config.log_dir = Path(file_config["log_dir"])
            except Exception as e:
                raise ValueError(f"Failed to parse .ast.config.json: {e}")
        
        return config
    
    def save_config(self, config: ASTConfig) -> None:
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(config.to_dict(), f, indent=2)
    
    def create_default_config(self) -> None:
        """Create default config file"""
        default_config = {
            "api_key": "${ANTHROPIC_API_KEY}",  # Use env var
            "log_level": "INFO",
            "mode": "batch",
            "verbose": False,
            "log_dir": "logs",
        }
        
        with open(self.config_file, 'w') as f:
            json.dump(default_config, f, indent=2)
