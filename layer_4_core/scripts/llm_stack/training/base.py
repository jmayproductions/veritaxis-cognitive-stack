"""
Training Base Classes
======================

Common interfaces and configurations for all training methods.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum
from pathlib import Path
import json
import time


class TrainingMethod(Enum):
    """Supported training methods."""
    LORA = "lora"
    QLORA = "qlora"
    FULL = "full"
    ADAPTER = "adapter"
    PREFIX = "prefix"


class TrainingTarget(Enum):
    """What the model is being trained for."""
    STYLE = "style"  # Writing style adaptation
    DOMAIN = "domain"  # Domain-specific knowledge
    TOOLS = "tools"  # Function calling / tools
    CHAT = "chat"  # Conversational ability
    CODE = "code"  # Code generation
    REASONING = "reasoning"  # Chain-of-thought
    AUDIO = "audio"  # Audio processing (classification, etc.)
    VISION = "vision"  # Vision tasks


@dataclass
class TrainingConfig:
    """Configuration for a training run."""
    # Model
    base_model: str
    dataset: str
    method: TrainingMethod = TrainingMethod.LORA
    target: str = "style"
    
    # Output
    output_dir: str = "./training_output"
    run_name: Optional[str] = None
    
    # Training hyperparameters
    epochs: int = 3
    batch_size: int = 4
    gradient_accumulation_steps: int = 4
    learning_rate: float = 2e-4
    warmup_ratio: float = 0.03
    weight_decay: float = 0.01
    max_grad_norm: float = 0.3
    
    # LoRA specific
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.05
    lora_target_modules: List[str] = field(default_factory=lambda: [
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj"
    ])
    
    # Quantization (for QLoRA)
    use_4bit: bool = False
    bnb_4bit_compute_dtype: str = "float16"
    bnb_4bit_quant_type: str = "nf4"
    
    # Data
    max_seq_length: int = 2048
    dataset_text_field: str = "text"
    packing: bool = False
    
    # Logging
    logging_steps: int = 10
    save_steps: int = 100
    eval_steps: int = 100
    
    # Hardware
    device: str = "auto"  # auto, cuda, cpu, mps
    mixed_precision: str = "fp16"  # fp16, bf16, no
    
    # Extra
    extra: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "base_model": self.base_model,
            "dataset": self.dataset,
            "method": self.method.value,
            "target": self.target,
            "epochs": self.epochs,
            "batch_size": self.batch_size,
            "learning_rate": self.learning_rate,
            "lora_r": self.lora_r,
            "lora_alpha": self.lora_alpha,
            "max_seq_length": self.max_seq_length,
            "use_4bit": self.use_4bit,
        }
    
    def save(self, path: Path):
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)


@dataclass
class TrainingResult:
    """Result from a training run."""
    success: bool
    model_path: Optional[str] = None
    adapter_path: Optional[str] = None
    
    # Metrics
    final_loss: Optional[float] = None
    best_loss: Optional[float] = None
    training_time_seconds: float = 0
    
    # Evaluation
    eval_metrics: Dict[str, float] = field(default_factory=dict)
    
    # Logs
    logs: List[Dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "model_path": self.model_path,
            "adapter_path": self.adapter_path,
            "final_loss": self.final_loss,
            "training_time_seconds": self.training_time_seconds,
            "eval_metrics": self.eval_metrics,
            "error": self.error,
        }


class BaseTrainer(ABC):
    """Abstract base class for trainers."""
    
    def __init__(self, config: TrainingConfig):
        self.config = config
        self.start_time: Optional[float] = None
        self.logs: List[Dict[str, Any]] = []
    
    @abstractmethod
    def train(self) -> TrainingResult:
        """Execute training and return results."""
        pass
    
    @abstractmethod
    def evaluate(self, checkpoint_path: Optional[str] = None) -> Dict[str, float]:
        """Evaluate the model on held-out data."""
        pass
    
    def log(self, step: int, metrics: Dict[str, Any]):
        """Log training metrics."""
        entry = {"step": step, "time": time.time(), **metrics}
        self.logs.append(entry)
    
    def _setup_output_dir(self) -> Path:
        """Create output directory."""
        output_dir = Path(self.config.output_dir)
        if self.config.run_name:
            output_dir = output_dir / self.config.run_name
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir
