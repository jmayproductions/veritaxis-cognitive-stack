"""
Core Module for LLM Framework
=============================

Provides base classes and fundamental utilities for the framework.
"""

# Note: Importing directly from submodules to avoid circular dependencies
# The following imports are now optional - import them directly when needed
# from .base_module import BaseModule, ModuleConfig, ModuleState
# from .model_manager import ModelManager, ModelRegistry, ModelLoader
# from .trainer import Trainer, TrainingConfig, TrainingCallback

__all__ = [
    # Exceptions (always available)
    'exceptions',
    'input_validation',
    'synchronization',
    # Base utilities (import as needed to avoid circular deps)
    # 'BaseModule',
    # 'ModuleConfig', 
    # 'ModuleState',
    # 'ModelManager',
    # 'ModelRegistry',
    # 'ModelLoader',
    # 'Trainer',
    # 'TrainingConfig',
    # 'TrainingCallback',
]

__version__ = "1.0.0"
