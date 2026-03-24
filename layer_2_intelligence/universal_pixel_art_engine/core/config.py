"""
UPAS Configuration Management

Handles loading and validation of configuration files for different gaming consoles
and training parameters.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ConsoleConfig:
    """Configuration for a specific gaming console"""
    name: str
    resolution: tuple[int, int]
    color_depth: int
    palette_size: int
    frame_rate: int
    sprite_formats: List[str]
    special_properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrainingConfig:
    """LoRA training configuration"""
    # Model parameters
    base_model: str = "runwayml/stable-diffusion-v1-5"
    resolution: int = 256
    
    # LoRA parameters
    lora_rank: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.1
    target_modules: List[str] = field(default_factory=lambda: ["to_k", "to_q", "to_v", "to_out.0"])
    
    # Training parameters
    learning_rate: float = 1e-4
    train_batch_size: int = 4
    num_train_epochs: int = 15
    gradient_accumulation_steps: int = 2
    mixed_precision: str = "fp16"
    
    # Data parameters
    max_train_samples: Optional[int] = None
    validation_split: float = 0.1
    
    # Optimization
    weight_decay: float = 0.01
    warmup_steps: int = 500
    save_steps: int = 1000
    logging_steps: int = 100


@dataclass 
class DatasetConfig:
    """Dataset processing configuration"""
    input_formats: List[str] = field(default_factory=lambda: [".png", ".jpg", ".jpeg", ".gif"])
    output_format: str = ".png"
    target_size: tuple[int, int] = (256, 256)
    quality_threshold: float = 0.8
    deduplication_threshold: float = 0.95
    enable_augmentation: bool = True
    augmentation_factor: int = 3


class UPASConfig:
    """Main UPAS configuration manager"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path("configs")
        self.console_configs: Dict[str, ConsoleConfig] = {}
        self.training_config = TrainingConfig()
        self.dataset_config = DatasetConfig()
        
        self._load_configs()
    
    def _load_configs(self):
        """Load all configuration files"""
        if not self.config_dir.exists():
            logger.warning(f"Config directory {self.config_dir} not found")
            return
            
        # Load console configurations
        for config_file in self.config_dir.glob("*_console.json"):
            try:
                self._load_console_config(config_file)
            except Exception as e:
                logger.error(f"Failed to load console config {config_file}: {e}")
        
        # Load training configuration
        training_config_file = self.config_dir / "training.json"
        if training_config_file.exists():
            try:
                self._load_training_config(training_config_file)
            except Exception as e:
                logger.error(f"Failed to load training config: {e}")
        
        # Load dataset configuration
        dataset_config_file = self.config_dir / "dataset.json"
        if dataset_config_file.exists():
            try:
                self._load_dataset_config(dataset_config_file)
            except Exception as e:
                logger.error(f"Failed to load dataset config: {e}")
    
    def _load_console_config(self, config_file: Path):
        """Load console-specific configuration"""
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        console_name = config_file.stem.replace("_console", "")
        config = ConsoleConfig(
            name=console_name,
            resolution=tuple(data["resolution"]),
            color_depth=data["color_depth"],
            palette_size=data["palette_size"],
            frame_rate=data["frame_rate"],
            sprite_formats=data["sprite_formats"],
            special_properties=data.get("special_properties", {})
        )
        
        self.console_configs[console_name] = config
        logger.info(f"Loaded console config for {console_name}")
    
    def _load_training_config(self, config_file: Path):
        """Load training configuration"""
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Update training config with loaded data
        for key, value in data.items():
            if hasattr(self.training_config, key):
                setattr(self.training_config, key, value)
        
        logger.info("Loaded training configuration")
    
    def _load_dataset_config(self, config_file: Path):
        """Load dataset configuration"""
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        # Update dataset config with loaded data
        for key, value in data.items():
            if hasattr(self.dataset_config, key):
                setattr(self.dataset_config, key, value)
        
        logger.info("Loaded dataset configuration")
    
    def get_console_config(self, console_name: str) -> Optional[ConsoleConfig]:
        """Get configuration for a specific console"""
        return self.console_configs.get(console_name.lower())
    
    def list_consoles(self) -> List[str]:
        """List all available console configurations"""
        return list(self.console_configs.keys())
    
    def save_config(self, config_type: str, config_data: Dict[str, Any], filename: Optional[str] = None):
        """Save configuration to file"""
        if filename is None:
            filename = f"{config_type}.json"
        
        config_file = self.config_dir / filename
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        
        logger.info(f"Saved {config_type} configuration to {config_file}")
    
    def validate_config(self, console_name: str) -> bool:
        """Validate configuration for a console"""
        config = self.get_console_config(console_name)
        if not config:
            logger.error(f"No configuration found for console: {console_name}")
            return False
        
        # Basic validation
        if config.resolution[0] <= 0 or config.resolution[1] <= 0:
            logger.error(f"Invalid resolution for {console_name}: {config.resolution}")
            return False
        
        if config.color_depth <= 0:
            logger.error(f"Invalid color depth for {console_name}: {config.color_depth}")
            return False
        
        logger.info(f"Configuration for {console_name} is valid")
        return True