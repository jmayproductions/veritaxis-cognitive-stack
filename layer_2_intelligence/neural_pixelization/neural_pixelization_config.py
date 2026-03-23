"""
Neural Pixelization System - Configuration Management
=====================================================

Comprehensive configuration management system with YAML/JSON support,
hyperparameter management, experiment tracking, and reproducible training setups.

Features:
1. YAML/JSON configuration files
2. Hierarchical configuration inheritance
3. Environment-specific configurations
4. Hyperparameter optimization integration
5. Experiment tracking and versioning
6. Configuration validation and defaults
7. Command-line argument parsing
8. Configuration templates and presets

Author: AI Assistant
Date: 2024
Based on: Wu et al. "Make Your Own Sprites: Aliasing-Aware and Cell-Controllable Pixelization"
"""

import yaml
import json
import os
import argparse
from pathlib import Path
from typing import Dict, Any, Optional, Union, List
from dataclasses import dataclass, asdict, field
from datetime import datetime
import hashlib
import copy
from collections import defaultdict
import warnings

# Import our configurations
from neural_pixelization_trainer import TrainingConfig
from neural_pixelization_data import DatasetConfig
from neural_pixelization_inference import InferenceConfig

@dataclass
class ExperimentConfig:
    """Configuration for experiment tracking and management."""
    name: str = "neural_pixelization_experiment"
    description: str = "Neural pixelization training experiment"
    version: str = "1.0.0"
    author: str = "AI Assistant"
    tags: List[str] = field(default_factory=list)
    
    # Experiment tracking
    track_metrics: bool = True
    save_models: bool = True
    save_logs: bool = True
    save_samples: bool = True
    
    # Output directories
    output_dir: str = "experiments"
    models_dir: str = "models"
    logs_dir: str = "logs"
    samples_dir: str = "samples"
    configs_dir: str = "configs"
    
    # Reproducibility
    random_seed: int = 42
    deterministic: bool = True
    benchmark: bool = False
    
    # Resource management
    max_gpu_memory: Optional[float] = None  # GB
    max_cpu_cores: Optional[int] = None
    priority: str = "normal"  # low, normal, high

@dataclass
class PixelizationConfig:
    """Master configuration for neural pixelization system."""
    # Sub-configurations
    experiment: ExperimentConfig = field(default_factory=ExperimentConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    inference: InferenceConfig = field(default_factory=InferenceConfig)
    
    # Global settings
    config_version: str = "1.0.0"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def update_timestamp(self):
        """Update the last modified timestamp."""
        self.updated_at = datetime.now().isoformat()
    
    def get_hash(self) -> str:
        """Generate hash of configuration for reproducibility."""
        config_str = str(sorted(asdict(self).items()))
        return hashlib.md5(config_str.encode()).hexdigest()

class ConfigManager:
    """Centralized configuration management system."""
    
    def __init__(self, config_dir: str = "configs"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.config_dir / "templates").mkdir(exist_ok=True)
        (self.config_dir / "experiments").mkdir(exist_ok=True)
        (self.config_dir / "presets").mkdir(exist_ok=True)
        
        # Initialize with default templates
        self._create_default_templates()
        
    def _create_default_templates(self):
        """Create default configuration templates."""
        templates = {
            "default": self._get_default_config(),
            "fast_training": self._get_fast_training_config(),
            "high_quality": self._get_high_quality_config(),
            "inference_only": self._get_inference_only_config(),
            "debug": self._get_debug_config()
        }
        
        for name, config in templates.items():
            template_path = self.config_dir / "templates" / f"{name}.yaml"
            if not template_path.exists():
                self.save_config(config, template_path)
    
    def _get_default_config(self) -> PixelizationConfig:
        """Get default configuration."""
        return PixelizationConfig()
    
    def _get_fast_training_config(self) -> PixelizationConfig:
        """Get configuration optimized for fast training."""
        config = PixelizationConfig()
        
        # Fast training settings
        config.training.num_epochs = 50
        config.training.aliasnet_pretrain_epochs = 10
        config.training.batch_size = 8
        config.training.log_every = 50
        config.training.visualize_every = 200
        config.training.save_every = 10
        
        # Smaller dataset
        config.dataset.image_size = 128
        config.dataset.batch_size = 8
        
        # Experiment settings
        config.experiment.name = "fast_training_experiment"
        config.experiment.description = "Fast training configuration for quick testing"
        config.experiment.tags = ["fast", "testing", "development"]
        
        return config
    
    def _get_high_quality_config(self) -> PixelizationConfig:
        """Get configuration optimized for high quality results."""
        config = PixelizationConfig()
        
        # High quality training settings
        config.training.num_epochs = 200
        config.training.aliasnet_pretrain_epochs = 40
        config.training.batch_size = 4
        config.training.learning_rate = 0.0001
        config.training.l1_weight = 12.0
        config.training.cycle_weight = 15.0
        
        # High resolution dataset
        config.dataset.image_size = 512
        config.dataset.batch_size = 4
        
        # Experiment settings
        config.experiment.name = "high_quality_experiment"
        config.experiment.description = "High quality configuration for best results"
        config.experiment.tags = ["high_quality", "production", "research"]
        
        return config
    
    def _get_inference_only_config(self) -> PixelizationConfig:
        """Get configuration for inference only."""
        config = PixelizationConfig()
        
        # Inference settings
        config.inference.batch_size = 16
        config.inference.use_amp = True
        config.inference.calculate_metrics = True
        
        # Experiment settings
        config.experiment.name = "inference_experiment"
        config.experiment.description = "Inference-only configuration"
        config.experiment.tags = ["inference", "evaluation", "deployment"]
        config.experiment.track_metrics = False
        config.experiment.save_models = False
        
        return config
    
    def _get_debug_config(self) -> PixelizationConfig:
        """Get configuration for debugging."""
        config = PixelizationConfig()
        
        # Debug settings
        config.training.num_epochs = 5
        config.training.aliasnet_pretrain_epochs = 2
        config.training.batch_size = 2
        config.training.log_every = 5
        config.training.visualize_every = 10
        config.training.save_every = 1
        config.training.num_workers = 0
        
        # Small dataset
        config.dataset.image_size = 64
        config.dataset.batch_size = 2
        config.dataset.num_workers = 0
        
        # Experiment settings
        config.experiment.name = "debug_experiment"
        config.experiment.description = "Debug configuration for development"
        config.experiment.tags = ["debug", "development", "testing"]
        
        return config
    
    def load_config(self, config_path: Union[str, Path]) -> PixelizationConfig:
        """Load configuration from file."""
        config_path = Path(config_path)
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        # Determine file format
        if config_path.suffix.lower() == '.yaml' or config_path.suffix.lower() == '.yml':
            with open(config_path, 'r') as f:
                config_dict = yaml.safe_load(f)
        elif config_path.suffix.lower() == '.json':
            with open(config_path, 'r') as f:
                config_dict = json.load(f)
        else:
            raise ValueError(f"Unsupported configuration format: {config_path.suffix}")
        
        # Convert to configuration object
        config = self._dict_to_config(config_dict)
        
        print(f"Configuration loaded from {config_path}")
        return config
    
    def save_config(self, config: PixelizationConfig, config_path: Union[str, Path]):
        """Save configuration to file."""
        config_path = Path(config_path)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Update timestamp
        config.update_timestamp()
        
        # Convert to dictionary
        config_dict = asdict(config)
        
        # Determine file format and save
        if config_path.suffix.lower() == '.yaml' or config_path.suffix.lower() == '.yml':
            with open(config_path, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False, indent=2)
        elif config_path.suffix.lower() == '.json':
            with open(config_path, 'w') as f:
                json.dump(config_dict, f, indent=2)
        else:
            raise ValueError(f"Unsupported configuration format: {config_path.suffix}")
        
        print(f"Configuration saved to {config_path}")
    
    def _dict_to_config(self, config_dict: Dict[str, Any]) -> PixelizationConfig:
        """Convert dictionary to configuration object."""
        # Create sub-configurations
        experiment_dict = config_dict.get('experiment', {})
        training_dict = config_dict.get('training', {})
        dataset_dict = config_dict.get('dataset', {})
        inference_dict = config_dict.get('inference', {})
        
        # Handle list fields that might be missing
        if 'tags' not in experiment_dict:
            experiment_dict['tags'] = []
        if 'lr_decay_epochs' not in training_dict:
            training_dict['lr_decay_epochs'] = None
        if 'cell_sizes' not in dataset_dict:
            dataset_dict['cell_sizes'] = None
        if 'cell_sizes' not in inference_dict:
            inference_dict['cell_sizes'] = None
        
        # Create configuration objects
        experiment = ExperimentConfig(**experiment_dict)
        training = TrainingConfig(**training_dict)
        dataset = DatasetConfig(**dataset_dict)
        inference = InferenceConfig(**inference_dict)
        
        # Create master configuration
        master_dict = {k: v for k, v in config_dict.items() 
                      if k not in ['experiment', 'training', 'dataset', 'inference']}
        
        config = PixelizationConfig(
            experiment=experiment,
            training=training,
            dataset=dataset,
            inference=inference,
            **master_dict
        )
        
        return config
    
    def create_experiment_config(self, base_template: str = "default",
                               experiment_name: Optional[str] = None,
                               **overrides) -> PixelizationConfig:
        """Create new experiment configuration from template."""
        # Load base template
        template_path = self.config_dir / "templates" / f"{base_template}.yaml"
        
        if template_path.exists():
            config = self.load_config(template_path)
        else:
            config = self._get_default_config()
            warnings.warn(f"Template '{base_template}' not found, using default")
        
        # Apply overrides
        config = self._apply_overrides(config, overrides)
        
        # Set experiment name
        if experiment_name:
            config.experiment.name = experiment_name
        
        # Generate unique experiment name if needed
        if not experiment_name or experiment_name == "neural_pixelization_experiment":
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            config.experiment.name = f"experiment_{timestamp}"
        
        return config
    
    def _apply_overrides(self, config: PixelizationConfig, overrides: Dict[str, Any]) -> PixelizationConfig:
        """Apply configuration overrides."""
        config_dict = asdict(config)
        
        # Apply nested overrides
        for key, value in overrides.items():
            if '.' in key:
                # Handle nested keys like 'training.learning_rate'
                parts = key.split('.')
                current = config_dict
                
                for part in parts[:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                
                current[parts[-1]] = value
            else:
                # Handle top-level keys
                config_dict[key] = value
        
        return self._dict_to_config(config_dict)
    
    def list_templates(self) -> List[str]:
        """List available configuration templates."""
        template_dir = self.config_dir / "templates"
        templates = []
        
        for template_file in template_dir.glob("*.yaml"):
            templates.append(template_file.stem)
        for template_file in template_dir.glob("*.yml"):
            templates.append(template_file.stem)
        
        return sorted(templates)
    
    def list_experiments(self) -> List[str]:
        """List saved experiment configurations."""
        experiment_dir = self.config_dir / "experiments"
        experiments = []
        
        for exp_file in experiment_dir.glob("*.yaml"):
            experiments.append(exp_file.stem)
        for exp_file in experiment_dir.glob("*.yml"):
            experiments.append(exp_file.stem)
        
        return sorted(experiments)
    
    def save_experiment(self, config: PixelizationConfig, name: Optional[str] = None):
        """Save experiment configuration."""
        if not name:
            name = config.experiment.name
        
        experiment_path = self.config_dir / "experiments" / f"{name}.yaml"
        self.save_config(config, experiment_path)
        
        return experiment_path
    
    def validate_config(self, config: PixelizationConfig) -> List[str]:
        """Validate configuration and return list of issues."""
        issues = []
        
        # Validate training configuration
        if config.training.num_epochs <= 0:
            issues.append("training.num_epochs must be positive")
        
        if config.training.batch_size <= 0:
            issues.append("training.batch_size must be positive")
        
        if config.training.learning_rate <= 0:
            issues.append("training.learning_rate must be positive")
        
        # Validate dataset configuration
        if config.dataset.image_size <= 0:
            issues.append("dataset.image_size must be positive")
        
        if config.dataset.batch_size <= 0:
            issues.append("dataset.batch_size must be positive")
        
        # Validate inference configuration
        if config.inference.batch_size <= 0:
            issues.append("inference.batch_size must be positive")
        
        # Validate paths
        if not Path(config.dataset.data_root).exists():
            issues.append(f"dataset.data_root does not exist: {config.dataset.data_root}")
        
        # Validate cell sizes
        if config.dataset.cell_sizes and any(cs <= 0 for cs in config.dataset.cell_sizes):
            issues.append("All cell sizes must be positive")
        
        return issues

class ConfigCLI:
    """Command-line interface for configuration management."""
    
    def __init__(self):
        self.config_manager = ConfigManager()
    
    def create_parser(self) -> argparse.ArgumentParser:
        """Create command-line argument parser."""
        parser = argparse.ArgumentParser(
            description="Neural Pixelization Configuration Manager",
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Create experiment command
        create_parser = subparsers.add_parser('create', help='Create new experiment configuration')
        create_parser.add_argument('--template', default='default', help='Base template to use')
        create_parser.add_argument('--name', help='Experiment name')
        create_parser.add_argument('--output', help='Output configuration file')
        create_parser.add_argument('--epochs', type=int, help='Number of training epochs')
        create_parser.add_argument('--batch-size', type=int, help='Batch size')
        create_parser.add_argument('--learning-rate', type=float, help='Learning rate')
        create_parser.add_argument('--image-size', type=int, help='Image size')
        
        # List command
        list_parser = subparsers.add_parser('list', help='List available templates or experiments')
        list_parser.add_argument('type', choices=['templates', 'experiments'], help='What to list')
        
        # Validate command
        validate_parser = subparsers.add_parser('validate', help='Validate configuration file')
        validate_parser.add_argument('config', help='Configuration file to validate')
        
        # Convert command
        convert_parser = subparsers.add_parser('convert', help='Convert between YAML and JSON')
        convert_parser.add_argument('input', help='Input configuration file')
        convert_parser.add_argument('output', help='Output configuration file')
        
        return parser
    
    def run(self, args: Optional[List[str]] = None):
        """Run CLI interface."""
        parser = self.create_parser()
        parsed_args = parser.parse_args(args)
        
        if not parsed_args.command:
            parser.print_help()
            return
        
        if parsed_args.command == 'create':
            self._create_experiment(parsed_args)
        elif parsed_args.command == 'list':
            self._list_items(parsed_args)
        elif parsed_args.command == 'validate':
            self._validate_config(parsed_args)
        elif parsed_args.command == 'convert':
            self._convert_config(parsed_args)
    
    def _create_experiment(self, args):
        """Create new experiment configuration."""
        # Collect overrides
        overrides = {}
        if args.epochs:
            overrides['training.num_epochs'] = args.epochs
        if args.batch_size:
            overrides['training.batch_size'] = args.batch_size
        if args.learning_rate:
            overrides['training.learning_rate'] = args.learning_rate
        if args.image_size:
            overrides['dataset.image_size'] = args.image_size
        
        # Create configuration
        config = self.config_manager.create_experiment_config(
            base_template=args.template,
            experiment_name=args.name,
            **overrides
        )
        
        # Save configuration
        if args.output:
            output_path = Path(args.output)
        else:
            output_path = f"{config.experiment.name}.yaml"
        
        self.config_manager.save_config(config, output_path)
        print(f"Experiment configuration created: {output_path}")
    
    def _list_items(self, args):
        """List templates or experiments."""
        if args.type == 'templates':
            items = self.config_manager.list_templates()
            print("Available templates:")
        else:
            items = self.config_manager.list_experiments()
            print("Saved experiments:")
        
        for item in items:
            print(f"  - {item}")
    
    def _validate_config(self, args):
        """Validate configuration file."""
        try:
            config = self.config_manager.load_config(args.config)
            issues = self.config_manager.validate_config(config)
            
            if issues:
                print(f"Configuration validation failed ({len(issues)} issues):")
                for issue in issues:
                    print(f"  - {issue}")
            else:
                print("Configuration is valid!")
        except Exception as e:
            print(f"Error loading configuration: {e}")
    
    def _convert_config(self, args):
        """Convert configuration between formats."""
        try:
            config = self.config_manager.load_config(args.input)
            self.config_manager.save_config(config, args.output)
            print(f"Configuration converted: {args.input} -> {args.output}")
        except Exception as e:
            print(f"Error converting configuration: {e}")

# Utility functions for easy configuration management
def load_config(config_path: str) -> PixelizationConfig:
    """Load configuration from file."""
    manager = ConfigManager()
    return manager.load_config(config_path)

def save_config(config: PixelizationConfig, config_path: str):
    """Save configuration to file."""
    manager = ConfigManager()
    manager.save_config(config, config_path)

def create_experiment(template: str = "default", name: Optional[str] = None, **overrides) -> PixelizationConfig:
    """Create new experiment configuration."""
    manager = ConfigManager()
    return manager.create_experiment_config(template, name, **overrides)

def get_default_config() -> PixelizationConfig:
    """Get default configuration."""
    return PixelizationConfig()

# Example usage and testing
if __name__ == "__main__":
    print("Neural Pixelization System - Configuration Management")
    print("=" * 60)
    
    # Initialize configuration manager
    config_manager = ConfigManager()
    
    print("Available templates:")
    templates = config_manager.list_templates()
    for template in templates:
        print(f"  - {template}")
    print()
    
    # Test creating configurations
    print("Creating test configurations...")
    
    # Default configuration
    default_config = config_manager.create_experiment_config("default", "test_default")
    config_manager.save_experiment(default_config)
    print(f"  Created: {default_config.experiment.name}")
    
    # Fast training configuration
    fast_config = config_manager.create_experiment_config("fast_training", "test_fast")
    config_manager.save_experiment(fast_config)
    print(f"  Created: {fast_config.experiment.name}")
    
    # Custom configuration with overrides
    custom_config = config_manager.create_experiment_config(
        "default",
        "test_custom",
        **{
            'training.learning_rate': 0.0001,
            'training.batch_size': 16,
            'dataset.image_size': 512
        }
    )
    config_manager.save_experiment(custom_config)
    print(f"  Created: {custom_config.experiment.name}")
    
    print()
    
    # Test validation
    print("Validating configurations...")
    for config in [default_config, fast_config, custom_config]:
        issues = config_manager.validate_config(config)
        if issues:
            print(f"  {config.experiment.name}: {len(issues)} issues")
            for issue in issues[:3]:  # Show first 3 issues
                print(f"    - {issue}")
        else:
            print(f"  {config.experiment.name}: Valid ✓")
    
    print()
    
    # Test CLI
    print("Testing CLI interface...")
    cli = ConfigCLI()
    
    # Test list command
    print("  Templates:")
    cli.run(['list', 'templates'])
    
    print("\n  Experiments:")
    cli.run(['list', 'experiments'])
    
    print("\nConfiguration management system ready!")
    print("Available commands:")
    print("  - load_config(path): Load configuration from file")
    print("  - save_config(config, path): Save configuration to file")
    print("  - create_experiment(template, name, **overrides): Create new experiment")
    print("  - ConfigCLI().run(): Run command-line interface")