"""Training Module - Specialized Trainers"""

from .rlhf_stub import RLHFTrainer, RewardModel
from .lora_finetuning import LoRAConfig, LoRATrainer
from .evaluation import ModelEvaluator
from .data_loader import TrainingDataLoader

try:
    from .rlhf import RLHFConfig, create_comparison_dataset
except ImportError:
    # If torch is not available, skip RLHF full implementation
    RLHFConfig = None
    create_comparison_dataset = None

try:
    from .manipulation_detection import ManipulationDetectionTrainer, train_manipulation_detector
    from .sentiment_modeling import SentimentModelingTrainer, train_sentiment_model
    from .ethical_evaluation import EthicalEvaluationTrainer, train_ethical_evaluator
except ImportError:
    # If dependencies not available, set to None
    ManipulationDetectionTrainer = None
    train_manipulation_detector = None
    SentimentModelingTrainer = None
    train_sentiment_model = None
    EthicalEvaluationTrainer = None
    train_ethical_evaluator = None

__all__ = [
    'RLHFTrainer',
    'RewardModel',
    'RLHFConfig',
    'create_comparison_dataset',
    'ManipulationDetectionTrainer',
    'train_manipulation_detector',
    'SentimentModelingTrainer',
    'train_sentiment_model',
    'EthicalEvaluationTrainer',
    'train_ethical_evaluator',
    'LoRAConfig',
    'LoRATrainer',
    'ModelEvaluator',
    'TrainingDataLoader'
]
