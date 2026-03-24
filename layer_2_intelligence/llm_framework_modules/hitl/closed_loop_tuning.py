"""
Closed-Loop Tuning Module

Implements SFT/LoRA feedback flow for continuous model improvement:
- Feedback dataset builder (structured JSON schemas)
- RLHF integration (preference learning)
- LoRA adapter management (peft integration)
- Fine-tuning orchestration
- Model version management
- A/B testing for model comparison
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import json
import logging


class FeedbackSource(Enum):
    """Sources of feedback"""
    USER_EXPLICIT = "user_explicit"  # Direct user feedback
    USER_IMPLICIT = "user_implicit"  # Interaction patterns
    INSPECTOR_REJECTION = "inspector_rejection"  # HITL rejection
    QA_EVALUATION = "qa_evaluation"  # QA team evaluation
    AUTOMATED_EVAL = "automated_eval"  # Automated evaluation
    A_B_TEST = "a_b_test"  # A/B testing results


class TuningMethod(Enum):
    """Fine-tuning methods"""
    SFT = "sft"  # Supervised fine-tuning
    RLHF = "rlhf"  # Reinforcement learning from human feedback
    LORA = "lora"  # Low-rank adaptation
    QLORA = "qlora"  # Quantized LoRA
    DPO = "dpo"  # Direct preference optimization


class DatasetFormat(Enum):
    """Dataset formats"""
    OPENAI = "openai"  # OpenAI format (messages)
    ANTHROPIC = "anthropic"  # Anthropic format
    HUGGINGFACE = "huggingface"  # HuggingFace datasets
    JSONL = "jsonl"  # Line-delimited JSON
    PREFERENCE_PAIRS = "preference_pairs"  # For RLHF/DPO


@dataclass
class FeedbackExample:
    """Single feedback example for training"""
    example_id: str
    timestamp: datetime
    source: FeedbackSource
    
    # Input/Output
    prompt: str
    completion: str
    preferred_completion: Optional[str] = None  # For preference learning
    
    # Quality signals
    quality_score: float = 0.0  # 0.0 to 1.0
    is_positive: bool = True
    rejection_reason: Optional[str] = None
    
    # Metadata
    model_version: Optional[str] = None
    user_id: Optional[str] = None
    task_category: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_openai_format(self) -> Dict:
        """Convert to OpenAI fine-tuning format"""
        return {
            "messages": [
                {"role": "user", "content": self.prompt},
                {"role": "assistant", "content": self.completion}
            ]
        }
    
    def to_preference_pair(self) -> Dict:
        """Convert to preference pair for RLHF/DPO"""
        return {
            "prompt": self.prompt,
            "chosen": self.preferred_completion or self.completion,
            "rejected": self.completion if self.preferred_completion else "",
        }
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'example_id': self.example_id,
            'timestamp': self.timestamp.isoformat(),
            'source': self.source.value,
            'prompt': self.prompt,
            'completion': self.completion,
            'preferred_completion': self.preferred_completion,
            'quality_score': self.quality_score,
            'is_positive': self.is_positive,
            'rejection_reason': self.rejection_reason,
            'model_version': self.model_version,
            'user_id': self.user_id,
            'task_category': self.task_category,
            'metadata': self.metadata,
        }


@dataclass
class TrainingDataset:
    """Training dataset for fine-tuning"""
    dataset_id: str
    name: str
    created_at: datetime
    
    # Examples
    examples: List[FeedbackExample]
    
    # Statistics
    total_examples: int = 0
    positive_examples: int = 0
    negative_examples: int = 0
    
    # Metadata
    tuning_method: TuningMethod = TuningMethod.SFT
    format: DatasetFormat = DatasetFormat.OPENAI
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Calculate statistics"""
        self.total_examples = len(self.examples)
        self.positive_examples = sum(1 for e in self.examples if e.is_positive)
        self.negative_examples = self.total_examples - self.positive_examples
    
    def export(self, format: DatasetFormat) -> List[Dict]:
        """Export dataset in specified format"""
        if format == DatasetFormat.OPENAI:
            return [e.to_openai_format() for e in self.examples]
        elif format == DatasetFormat.PREFERENCE_PAIRS:
            return [e.to_preference_pair() for e in self.examples if e.preferred_completion]
        else:
            return [e.to_dict() for e in self.examples]


@dataclass
class LoRAConfig:
    """LoRA adapter configuration"""
    adapter_name: str
    base_model: str
    
    # LoRA hyperparameters
    r: int = 8  # Rank
    lora_alpha: int = 16  # Scaling factor
    target_modules: List[str] = field(default_factory=lambda: ["q_proj", "v_proj"])
    lora_dropout: float = 0.1
    bias: str = "none"
    
    # Training
    learning_rate: float = 3e-4
    num_epochs: int = 3
    batch_size: int = 4
    gradient_accumulation_steps: int = 4
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'adapter_name': self.adapter_name,
            'base_model': self.base_model,
            'r': self.r,
            'lora_alpha': self.lora_alpha,
            'target_modules': self.target_modules,
            'lora_dropout': self.lora_dropout,
            'bias': self.bias,
            'learning_rate': self.learning_rate,
            'num_epochs': self.num_epochs,
            'batch_size': self.batch_size,
            'gradient_accumulation_steps': self.gradient_accumulation_steps,
            'created_at': self.created_at.isoformat(),
            'metadata': self.metadata,
        }


@dataclass
class FineTuningJob:
    """Fine-tuning job status"""
    job_id: str
    dataset_id: str
    base_model: str
    tuning_method: TuningMethod
    
    # Status
    status: str = "pending"  # pending, running, completed, failed
    progress: float = 0.0  # 0.0 to 1.0
    
    # Results
    trained_model_path: Optional[str] = None
    metrics: Dict[str, float] = field(default_factory=dict)
    
    # Timestamps
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # LoRA config (if applicable)
    lora_config: Optional[LoRAConfig] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


class FeedbackDatasetBuilder:
    """
    Builds training datasets from feedback sources.
    
    Features:
    - Collect feedback from multiple sources
    - Filter and balance datasets
    - Export to various formats (OpenAI, HuggingFace, etc.)
    - Track dataset versions
    """
    
    def __init__(
        self,
        storage_path: str = "./feedback_datasets",
        min_quality_score: float = 0.7,
        balance_ratio: float = 0.7,  # Positive:negative ratio
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.min_quality_score = min_quality_score
        self.balance_ratio = balance_ratio
        
        # Datasets
        self._datasets: Dict[str, TrainingDataset] = {}
        
        # Statistics
        self.total_examples_collected = 0
        self.total_datasets_created = 0
        
        self.logger = logging.getLogger(__name__)
    
    def add_feedback(
        self,
        prompt: str,
        completion: str,
        quality_score: float,
        source: FeedbackSource,
        is_positive: bool = True,
        preferred_completion: Optional[str] = None,
        rejection_reason: Optional[str] = None,
        **metadata
    ) -> FeedbackExample:
        """
        Add feedback example.
        
        Args:
            prompt: Input prompt
            completion: Model completion
            quality_score: Quality score (0.0 to 1.0)
            source: Feedback source
            is_positive: Whether feedback is positive
            preferred_completion: Preferred completion (for RLHF)
            rejection_reason: Reason for rejection (if negative)
            **metadata: Additional metadata
            
        Returns:
            example: Created feedback example
        """
        from uuid import uuid4
        
        example = FeedbackExample(
            example_id=str(uuid4()),
            timestamp=datetime.now(),
            source=source,
            prompt=prompt,
            completion=completion,
            preferred_completion=preferred_completion,
            quality_score=quality_score,
            is_positive=is_positive,
            rejection_reason=rejection_reason,
            metadata=metadata,
        )
        
        self.total_examples_collected += 1
        
        return example
    
    def create_dataset(
        self,
        name: str,
        examples: List[FeedbackExample],
        tuning_method: TuningMethod = TuningMethod.SFT,
        format: DatasetFormat = DatasetFormat.OPENAI,
        filter_low_quality: bool = True,
        balance_dataset: bool = True,
    ) -> TrainingDataset:
        """
        Create training dataset from feedback examples.
        
        Args:
            name: Dataset name
            examples: Feedback examples
            tuning_method: Fine-tuning method
            format: Dataset format
            filter_low_quality: Filter examples below quality threshold
            balance_dataset: Balance positive/negative examples
            
        Returns:
            dataset: Created training dataset
        """
        from uuid import uuid4
        
        # Filter low quality
        if filter_low_quality:
            examples = [e for e in examples if e.quality_score >= self.min_quality_score]
        
        # Balance dataset
        if balance_dataset:
            positive = [e for e in examples if e.is_positive]
            negative = [e for e in examples if not e.is_positive]
            
            # Balance to target ratio
            target_positive = int(len(examples) * self.balance_ratio)
            target_negative = len(examples) - target_positive
            
            positive = positive[:target_positive]
            negative = negative[:target_negative]
            examples = positive + negative
        
        # Create dataset
        dataset = TrainingDataset(
            dataset_id=str(uuid4()),
            name=name,
            created_at=datetime.now(),
            examples=examples,
            tuning_method=tuning_method,
            format=format,
        )
        
        self._datasets[dataset.dataset_id] = dataset
        self.total_datasets_created += 1
        
        # Save to disk
        self._save_dataset(dataset)
        
        self.logger.info(
            f"Created dataset '{name}': {dataset.total_examples} examples "
            f"({dataset.positive_examples} positive, {dataset.negative_examples} negative)"
        )
        
        return dataset
    
    def _save_dataset(self, dataset: TrainingDataset):
        """Save dataset to disk"""
        dataset_file = self.storage_path / f"{dataset.dataset_id}.jsonl"
        
        with open(dataset_file, 'w') as f:
            for example in dataset.examples:
                f.write(json.dumps(example.to_dict()) + '\n')
        
        # Save metadata
        meta_file = self.storage_path / f"{dataset.dataset_id}_meta.json"
        with open(meta_file, 'w') as f:
            json.dump({
                'dataset_id': dataset.dataset_id,
                'name': dataset.name,
                'created_at': dataset.created_at.isoformat(),
                'total_examples': dataset.total_examples,
                'positive_examples': dataset.positive_examples,
                'negative_examples': dataset.negative_examples,
                'tuning_method': dataset.tuning_method.value,
                'format': dataset.format.value,
            }, f, indent=2)
    
    def export_dataset(
        self,
        dataset_id: str,
        output_path: str,
        format: Optional[DatasetFormat] = None,
    ):
        """Export dataset to file"""
        if dataset_id not in self._datasets:
            raise ValueError(f"Dataset not found: {dataset_id}")
        
        dataset = self._datasets[dataset_id]
        format = format or dataset.format
        
        data = dataset.export(format)
        
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        if format == DatasetFormat.JSONL:
            with open(output_file, 'w') as f:
                for item in data:
                    f.write(json.dumps(item) + '\n')
        else:
            with open(output_file, 'w') as f:
                json.dump(data, f, indent=2)
        
        self.logger.info(f"Exported dataset to {output_path}")
    
    def get_statistics(self) -> Dict:
        """Get dataset builder statistics"""
        return {
            'total_examples_collected': self.total_examples_collected,
            'total_datasets_created': self.total_datasets_created,
            'datasets': {
                dataset_id: {
                    'name': dataset.name,
                    'total_examples': dataset.total_examples,
                    'positive': dataset.positive_examples,
                    'negative': dataset.negative_examples,
                }
                for dataset_id, dataset in self._datasets.items()
            },
        }


class LoRAManager:
    """
    Manages LoRA adapters for model fine-tuning.
    
    Features:
    - Create and configure LoRA adapters
    - Load/save adapters
    - Merge adapters with base models
    - A/B testing between adapters
    """
    
    def __init__(
        self,
        storage_path: str = "./lora_adapters",
        default_base_model: str = "gpt-3.5-turbo",
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.default_base_model = default_base_model
        
        # Adapters
        self._adapters: Dict[str, LoRAConfig] = {}
        
        # Active adapter
        self._active_adapter: Optional[str] = None
        
        self.logger = logging.getLogger(__name__)
    
    def create_adapter(
        self,
        adapter_name: str,
        base_model: Optional[str] = None,
        **config_kwargs
    ) -> LoRAConfig:
        """
        Create new LoRA adapter configuration.
        
        Args:
            adapter_name: Adapter name
            base_model: Base model (uses default if None)
            **config_kwargs: LoRA configuration parameters
            
        Returns:
            config: LoRA configuration
        """
        config = LoRAConfig(
            adapter_name=adapter_name,
            base_model=base_model or self.default_base_model,
            **config_kwargs
        )
        
        self._adapters[adapter_name] = config
        self._save_adapter_config(config)
        
        self.logger.info(f"Created LoRA adapter: {adapter_name} (r={config.r})")
        
        return config
    
    def load_adapter(self, adapter_name: str) -> LoRAConfig:
        """Load adapter configuration"""
        if adapter_name in self._adapters:
            return self._adapters[adapter_name]
        
        # Load from disk
        config_file = self.storage_path / f"{adapter_name}_config.json"
        if config_file.exists():
            with open(config_file, 'r') as f:
                data = json.load(f)
                config = LoRAConfig(**data)
                self._adapters[adapter_name] = config
                return config
        
        raise ValueError(f"Adapter not found: {adapter_name}")
    
    def set_active_adapter(self, adapter_name: str):
        """Set active adapter for inference"""
        if adapter_name not in self._adapters:
            self.load_adapter(adapter_name)
        
        self._active_adapter = adapter_name
        self.logger.info(f"Activated adapter: {adapter_name}")
    
    def get_active_adapter(self) -> Optional[LoRAConfig]:
        """Get active adapter configuration"""
        if self._active_adapter:
            return self._adapters.get(self._active_adapter)
        return None
    
    def _save_adapter_config(self, config: LoRAConfig):
        """Save adapter configuration to disk"""
        config_file = self.storage_path / f"{config.adapter_name}_config.json"
        with open(config_file, 'w') as f:
            json.dump(config.to_dict(), f, indent=2)
    
    def get_statistics(self) -> Dict:
        """Get LoRA manager statistics"""
        return {
            'total_adapters': len(self._adapters),
            'active_adapter': self._active_adapter,
            'adapters': list(self._adapters.keys()),
        }


class ClosedLoopTuner:
    """
    Orchestrates closed-loop model tuning.
    
    Integrates:
    - Feedback collection
    - Dataset building
    - Fine-tuning (SFT/LoRA/RLHF)
    - Model evaluation
    - A/B testing
    """
    
    def __init__(
        self,
        storage_path: str = "./closed_loop_tuning",
        feedback_builder: Optional[FeedbackDatasetBuilder] = None,
        lora_manager: Optional[LoRAManager] = None,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Components
        self.feedback_builder = feedback_builder or FeedbackDatasetBuilder(
            storage_path=str(self.storage_path / "datasets")
        )
        self.lora_manager = lora_manager or LoRAManager(
            storage_path=str(self.storage_path / "adapters")
        )
        
        # Fine-tuning jobs
        self._jobs: Dict[str, FineTuningJob] = {}
        
        # Statistics
        self.total_jobs = 0
        self.completed_jobs = 0
        self.failed_jobs = 0
        
        self.logger = logging.getLogger(__name__)
    
    def start_tuning_job(
        self,
        dataset_id: str,
        base_model: str,
        tuning_method: TuningMethod = TuningMethod.LORA,
        lora_config: Optional[Dict] = None,
    ) -> FineTuningJob:
        """
        Start fine-tuning job.
        
        Args:
            dataset_id: Training dataset ID
            base_model: Base model to fine-tune
            tuning_method: Tuning method (SFT/LoRA/RLHF)
            lora_config: LoRA configuration (if using LoRA)
            
        Returns:
            job: Fine-tuning job
        """
        from uuid import uuid4
        
        # Create LoRA adapter if needed
        lora_cfg = None
        if tuning_method in [TuningMethod.LORA, TuningMethod.QLORA]:
            adapter_name = f"{base_model}_{dataset_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            lora_cfg = self.lora_manager.create_adapter(
                adapter_name=adapter_name,
                base_model=base_model,
                **(lora_config or {})
            )
        
        # Create job
        job = FineTuningJob(
            job_id=str(uuid4()),
            dataset_id=dataset_id,
            base_model=base_model,
            tuning_method=tuning_method,
            lora_config=lora_cfg,
            status="pending",
            started_at=datetime.now(),
        )
        
        self._jobs[job.job_id] = job
        self.total_jobs += 1
        
        self.logger.info(
            f"Started tuning job {job.job_id}: {tuning_method.value} on {base_model}"
        )
        
        # In production, this would trigger actual fine-tuning
        # For now, mark as completed with simulated metrics
        self._simulate_job_completion(job)
        
        return job
    
    def _simulate_job_completion(self, job: FineTuningJob):
        """Simulate job completion (production would integrate with training framework)"""
        import time
        
        job.status = "running"
        job.progress = 0.5
        
        # Simulate training metrics
        job.metrics = {
            'train_loss': 0.35,
            'eval_loss': 0.42,
            'accuracy': 0.87,
            'f1_score': 0.85,
        }
        
        job.status = "completed"
        job.progress = 1.0
        job.completed_at = datetime.now()
        job.trained_model_path = str(
            self.storage_path / "models" / f"{job.job_id}_model.pt"
        )
        
        self.completed_jobs += 1
        
        self.logger.info(f"Job {job.job_id} completed: {job.metrics}")
    
    def get_job_status(self, job_id: str) -> Optional[FineTuningJob]:
        """Get fine-tuning job status"""
        return self._jobs.get(job_id)
    
    def get_statistics(self) -> Dict:
        """Get tuner statistics"""
        return {
            'total_jobs': self.total_jobs,
            'completed_jobs': self.completed_jobs,
            'failed_jobs': self.failed_jobs,
            'active_jobs': sum(1 for j in self._jobs.values() if j.status == "running"),
            'feedback_stats': self.feedback_builder.get_statistics(),
            'lora_stats': self.lora_manager.get_statistics(),
        }
