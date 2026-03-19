"""
Training & Fine-Tuning Interface
==================================

Unified interface for:
- LoRA/QLoRA fine-tuning
- Full fine-tuning
- Reward model training
- Dataset management
- Evaluation
"""

from .base import TrainingConfig, TrainingMethod, TrainingResult
from .lora_trainer import LoRATrainer
from .dataset_manager import DatasetManager
from .reward_trainer import RewardTrainer
from .evaluator import ModelEvaluator

__all__ = [
    "TrainingConfig",
    "TrainingMethod",
    "TrainingResult",
    "LoRATrainer",
    "DatasetManager",
    "RewardTrainer",
    "ModelEvaluator",
]


def fine_tune(
    base_model: str,
    dataset: str,
    method: str = "lora",
    target: str = "style",
    **kwargs
) -> TrainingResult:
    """
    High-level fine-tuning interface.
    
    Args:
        base_model: HuggingFace model ID or path
        dataset: Path to dataset or HuggingFace dataset name
        method: "lora", "qlora", "full"
        target: "style", "domain", "tools", "chat"
        **kwargs: Additional training parameters
        
    Returns:
        TrainingResult with model path and metrics
    """
    config = TrainingConfig(
        base_model=base_model,
        dataset=dataset,
        method=TrainingMethod(method),
        target=target,
        **kwargs
    )
    
    if method in ("lora", "qlora"):
        trainer = LoRATrainer(config)
    else:
        raise ValueError(f"Method {method} not yet implemented")
    
    return trainer.train()
