"""
Computer Vision - PyTorch Vision Integration System
Unified integration system for comprehensive computer vision capabilities.

This module provides a unified interface to all computer vision components:
- Deep CNN Architectures (ResNet, DenseNet, EfficientNet, etc.)
- Advanced Object Detection (YOLO, R-CNN, SSD, RetinaNet, DETR)
- Image Segmentation Systems (U-Net, DeepLab, Mask R-CNN, PSPNet)
- Generative Vision Models (GANs, VAEs, Diffusion, Style Transfer)
- Advanced Vision Transformers (ViT, DeiT, Swin, MAE)
- Model zoo, pipeline orchestration, evaluation framework, deployment tools
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import torchvision
import torchvision.transforms as transforms

import numpy as np
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import logging
from collections import OrderedDict
import time
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image

# Import our computer vision modules
try:
    from .cnn_architectures import CNNArchitectures, CNNConfig, ArchitectureType
    from .object_detection import ObjectDetectionSystem, DetectionConfig, DetectorType
    from .segmentation import SegmentationSystem, SegmentationConfig, SegmentationType
    from .generative_models import GenerativeVisionModels, GenerativeConfig, GenerativeType
    from .vision_transformers import AdvancedVisionTransformers, VisionTransformerConfig, TransformerType
    from .vision_language_models import LargeVisionLanguageModels, VLMConfig, VLMArchitecture, VLMTask
    from .advanced_metrics import AdvancedMetricsEvaluator, MetricConfig, MetricCategory, RobustnessMetrics
    # NEW 2024 ENHANCEMENTS
    from .advanced_2024_techniques import Advanced2024CVSystem, Advanced2024Technique, Advanced2024Config
    from .enhanced_2024_integration import Enhanced2024ComputerVision, Enhanced2024Config, Enhanced2024Pipeline
    from .practical_2024_implementations import PracticalComputerVisionSystem, PracticalConfig, OptimizationTechnique
except ImportError:
    # For standalone usage
    print("Warning: Could not import all computer vision modules. Some features may be limited.")


class CVTask(Enum):
    """Computer vision task types"""
    CLASSIFICATION = "classification"
    OBJECT_DETECTION = "object_detection"
    SEGMENTATION = "segmentation"
    GENERATION = "generation"
    SELF_SUPERVISED = "self_supervised"
    FEATURE_EXTRACTION = "feature_extraction"
    STYLE_TRANSFER = "style_transfer"
    IMAGE_INPAINTING = "image_inpainting"
    SUPER_RESOLUTION = "super_resolution"
    # Vision-Language tasks
    IMAGE_CAPTIONING = "image_captioning"
    VISUAL_QUESTION_ANSWERING = "visual_question_answering"
    IMAGE_TEXT_RETRIEVAL = "image_text_retrieval"
    VISUAL_REASONING = "visual_reasoning"
    VISUAL_DIALOGUE = "visual_dialogue"
    ZERO_SHOT_CLASSIFICATION = "zero_shot_classification"
    VISUAL_INSTRUCTION_FOLLOWING = "visual_instruction_following"
    # NEW 2024 TASKS
    UNIVERSAL_SEGMENTATION = "universal_segmentation"
    REAL_TIME_DETECTION = "real_time_detection"
    SELF_SUPERVISED_FEATURES = "self_supervised_features"
    NEURAL_RENDERING = "neural_rendering"
    MULTIMODAL_UNDERSTANDING = "multimodal_understanding"
    KNOWLEDGE_DISTILLATION = "knowledge_distillation"


class ModelZooCategory(Enum):
    """Model zoo categories"""
    CNN_BACKBONE = "cnn_backbone"
    DETECTION_MODEL = "detection_model"
    SEGMENTATION_MODEL = "segmentation_model"
    GENERATIVE_MODEL = "generative_model"
    TRANSFORMER_MODEL = "transformer_model"
    VISION_LANGUAGE_MODEL = "vision_language_model"
    PRETRAINED_WEIGHTS = "pretrained_weights"


class EvaluationMetric(Enum):
    """Evaluation metrics"""
    ACCURACY = "accuracy"
    TOP5_ACCURACY = "top5_accuracy"
    BALANCED_ACCURACY = "balanced_accuracy"
    PRECISION = "precision"
    RECALL = "recall"
    F1_SCORE = "f1_score"
    COHEN_KAPPA = "cohen_kappa"
    MATTHEWS_CORRELATION = "matthews_correlation"
    CALIBRATION_ERROR = "calibration_error"
    AP = "average_precision"
    MAP = "mean_average_precision"
    IOU = "intersection_over_union"
    MIOU = "mean_intersection_over_union"
    DICE_COEFFICIENT = "dice_coefficient"
    HAUSDORFF_DISTANCE = "hausdorff_distance"
    BOUNDARY_F1 = "boundary_f1"
    FID = "frechet_inception_distance"
    IS = "inception_score"
    LPIPS = "learned_perceptual_image_patch_similarity"
    PSNR = "peak_signal_to_noise_ratio"
    SSIM = "structural_similarity_index"
    # Robustness metrics
    ADVERSARIAL_ROBUSTNESS = "adversarial_robustness"
    NOISE_ROBUSTNESS = "noise_robustness"
    CORRUPTION_ROBUSTNESS = "corruption_robustness"
    # Efficiency metrics
    INFERENCE_SPEED = "inference_speed"
    MEMORY_USAGE = "memory_usage"
    FLOPS = "flops"
    MODEL_SIZE = "model_size"


@dataclass
class ModelInfo:
    """Model information structure"""
    model_id: str
    model_type: str
    task: CVTask
    category: ModelZooCategory
    config: Any
    performance_metrics: Dict[str, float] = field(default_factory=dict)
    creation_time: str = ""
    training_time: float = 0.0
    model_size_mb: float = 0.0
    parameters_count: int = 0
    flops: int = 0
    description: str = ""
    tags: List[str] = field(default_factory=list)


@dataclass
class PipelineConfig:
    """Pipeline configuration"""
    name: str
    task: CVTask
    
    # Input/Output
    input_size: Tuple[int, int, int] = (3, 224, 224)
    output_classes: int = 1000
    
    # Model selection
    backbone_type: str = "resnet50"
    pretrained: bool = True
    
    # Training parameters
    batch_size: int = 32
    learning_rate: float = 1e-3
    num_epochs: int = 100
    optimizer: str = "adamw"
    scheduler: str = "cosine"
    
    # Data augmentation
    use_augmentation: bool = True
    augmentation_level: str = "medium"
    
    # Evaluation
    evaluation_metrics: List[EvaluationMetric] = field(default_factory=list)
    validation_split: float = 0.2
    
    # Deployment
    export_format: str = "pytorch"
    quantization: bool = False
    pruning: bool = False


class ModelZoo:
    """Computer vision model zoo with pretrained models and utilities"""
    
    def __init__(self, zoo_path: str = "model_zoo"):
        self.zoo_path = Path(zoo_path)
        self.zoo_path.mkdir(exist_ok=True)
        
        self.models_registry = {}
        self.performance_db = {}
        
        # Initialize logger
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Load existing model registry
        self._load_registry()
        
    def register_model(self, model_info: ModelInfo, model_path: str = None) -> None:
        """Register a model in the zoo"""
        self.models_registry[model_info.model_id] = model_info
        
        if model_path:
            # Copy model to zoo directory
            zoo_model_path = self.zoo_path / f"{model_info.model_id}.pth"
            if Path(model_path).exists():
                import shutil
                shutil.copy2(model_path, zoo_model_path)
                
        self._save_registry()
        self.logger.info(f"Registered model: {model_info.model_id}")
    
    def get_model(self, model_id: str) -> Optional[ModelInfo]:
        """Get model information"""
        return self.models_registry.get(model_id)
    
    def list_models(self, category: ModelZooCategory = None, task: CVTask = None) -> List[ModelInfo]:
        """List available models"""
        models = list(self.models_registry.values())
        
        if category:
            models = [m for m in models if m.category == category]
        if task:
            models = [m for m in models if m.task == task]
            
        return models
    
    def search_models(self, query: str) -> List[ModelInfo]:
        """Search models by name, description, or tags"""
        results = []
        query_lower = query.lower()
        
        for model in self.models_registry.values():
            if (query_lower in model.model_id.lower() or
                query_lower in model.description.lower() or
                any(query_lower in tag.lower() for tag in model.tags)):
                results.append(model)
                
        return results
    
    def get_best_model(self, task: CVTask, metric: EvaluationMetric) -> Optional[ModelInfo]:
        """Get best performing model for a task"""
        task_models = [m for m in self.models_registry.values() if m.task == task]
        
        if not task_models:
            return None
            
        metric_name = metric.value
        best_model = None
        best_score = -float('inf')
        
        for model in task_models:
            if metric_name in model.performance_metrics:
                score = model.performance_metrics[metric_name]
                if score > best_score:
                    best_score = score
                    best_model = model
                    
        return best_model
    
    def _load_registry(self) -> None:
        """Load model registry from disk"""
        registry_path = self.zoo_path / "registry.json"
        if registry_path.exists():
            try:
                with open(registry_path, 'r') as f:
                    data = json.load(f)
                    
                for model_id, model_data in data.items():
                    # Convert back to ModelInfo
                    model_info = ModelInfo(
                        model_id=model_data['model_id'],
                        model_type=model_data['model_type'],
                        task=CVTask(model_data['task']),
                        category=ModelZooCategory(model_data['category']),
                        config=model_data['config'],
                        performance_metrics=model_data.get('performance_metrics', {}),
                        creation_time=model_data.get('creation_time', ''),
                        training_time=model_data.get('training_time', 0.0),
                        model_size_mb=model_data.get('model_size_mb', 0.0),
                        parameters_count=model_data.get('parameters_count', 0),
                        flops=model_data.get('flops', 0),
                        description=model_data.get('description', ''),
                        tags=model_data.get('tags', [])
                    )
                    self.models_registry[model_id] = model_info
                    
            except Exception as e:
                self.logger.warning(f"Could not load model registry: {e}")
    
    def _save_registry(self) -> None:
        """Save model registry to disk"""
        registry_path = self.zoo_path / "registry.json"
        
        # Convert ModelInfo objects to dictionaries
        data = {}
        for model_id, model_info in self.models_registry.items():
            data[model_id] = {
                'model_id': model_info.model_id,
                'model_type': model_info.model_type,
                'task': model_info.task.value,
                'category': model_info.category.value,
                'config': model_info.config,
                'performance_metrics': model_info.performance_metrics,
                'creation_time': model_info.creation_time,
                'training_time': model_info.training_time,
                'model_size_mb': model_info.model_size_mb,
                'parameters_count': model_info.parameters_count,
                'flops': model_info.flops,
                'description': model_info.description,
                'tags': model_info.tags
            }
            
        try:
            with open(registry_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            self.logger.warning(f"Could not save model registry: {e}")


class PipelineOrchestrator:
    """Orchestrates computer vision pipelines across different tasks"""
    
    def __init__(self, device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        self.device = device
        self.pipelines = {}
        self.active_pipeline = None
        
        # Initialize subsystems
        try:
            self.cnn_system = CNNArchitectures(device)
            self.detection_system = ObjectDetectionSystem(device)
            self.segmentation_system = SegmentationSystem(device)
            self.generative_system = GenerativeVisionModels(device)
            self.transformer_system = AdvancedVisionTransformers(device)
            self.vlm_system = LargeVisionLanguageModels(device)
        except NameError:
            self.logger.warning("Some subsystems not available. Check module imports.")
            
        # Initialize logger
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def create_pipeline(self, config: PipelineConfig) -> str:
        """Create a new computer vision pipeline"""
        pipeline_id = f"{config.name}_{len(self.pipelines)}"
        
        pipeline = {
            'config': config,
            'model_id': None,
            'system': None,
            'performance': {},
            'status': 'created'
        }
        
        # Initialize appropriate system based on task
        if config.task == CVTask.CLASSIFICATION:
            if hasattr(self, 'cnn_system'):
                pipeline['system'] = self.cnn_system
            elif hasattr(self, 'transformer_system'):
                pipeline['system'] = self.transformer_system
        elif config.task == CVTask.OBJECT_DETECTION:
            if hasattr(self, 'detection_system'):
                pipeline['system'] = self.detection_system
        elif config.task == CVTask.SEGMENTATION:
            if hasattr(self, 'segmentation_system'):
                pipeline['system'] = self.segmentation_system
        elif config.task in [CVTask.GENERATION, CVTask.STYLE_TRANSFER]:
            if hasattr(self, 'generative_system'):
                pipeline['system'] = self.generative_system
        elif config.task == CVTask.SELF_SUPERVISED:
            if hasattr(self, 'transformer_system'):
                pipeline['system'] = self.transformer_system
        elif config.task in [CVTask.IMAGE_CAPTIONING, CVTask.VISUAL_QUESTION_ANSWERING, 
                           CVTask.IMAGE_TEXT_RETRIEVAL, CVTask.VISUAL_REASONING,
                           CVTask.VISUAL_DIALOGUE, CVTask.ZERO_SHOT_CLASSIFICATION,
                           CVTask.VISUAL_INSTRUCTION_FOLLOWING]:
            if hasattr(self, 'vlm_system'):
                pipeline['system'] = self.vlm_system
                
        self.pipelines[pipeline_id] = pipeline
        self.logger.info(f"Created pipeline: {pipeline_id} for task: {config.task.value}")
        
        return pipeline_id
    
    def train_pipeline(self, pipeline_id: str, train_loader: DataLoader,
                      val_loader: DataLoader = None) -> Dict[str, Any]:
        """Train a pipeline"""
        if pipeline_id not in self.pipelines:
            raise ValueError(f"Pipeline {pipeline_id} not found")
            
        pipeline = self.pipelines[pipeline_id]
        config = pipeline['config']
        system = pipeline['system']
        
        if system is None:
            raise ValueError(f"No system available for task: {config.task.value}")
            
        self.logger.info(f"Training pipeline: {pipeline_id}")
        start_time = time.time()
        
        # Create model based on task and configuration
        if config.task == CVTask.CLASSIFICATION:
            if hasattr(system, 'create_model'):
                # For CNN system
                if config.backbone_type.startswith('resnet'):
                    arch_type = ArchitectureType.RESNET
                elif config.backbone_type.startswith('densenet'):
                    arch_type = ArchitectureType.DENSENET
                elif config.backbone_type.startswith('efficientnet'):
                    arch_type = ArchitectureType.EFFICIENTNET
                else:
                    arch_type = ArchitectureType.RESNET
                    
                cnn_config = CNNConfig(
                    architecture_type=arch_type,
                    num_classes=config.output_classes,
                    input_channels=config.input_size[0],
                    learning_rate=config.learning_rate,
                    batch_size=config.batch_size,
                    num_epochs=config.num_epochs
                )
                
                model_id = system.create_model(cnn_config)
            else:
                # For transformer system
                transformer_config = VisionTransformerConfig(
                    model_type=TransformerType.VIT_BASE,
                    image_size=config.input_size[1],
                    num_classes=config.output_classes,
                    learning_rate=config.learning_rate,
                    batch_size=config.batch_size,
                    num_epochs=config.num_epochs
                )
                
                model_id = system.create_model(transformer_config)
                
            pipeline['model_id'] = model_id
            
            # Train the model
            if hasattr(system, 'train_classifier'):
                history = system.train_classifier(model_id, train_loader, val_loader)
            else:
                history = system.train(model_id, train_loader, val_loader)
                
        else:
            # Handle other tasks (detection, segmentation, generation)
            self.logger.warning(f"Training for task {config.task.value} not fully implemented")
            history = {}
            
        training_time = time.time() - start_time
        
        # Update pipeline status
        pipeline['status'] = 'trained'
        pipeline['performance'] = history
        pipeline['training_time'] = training_time
        
        self.logger.info(f"Pipeline {pipeline_id} trained in {training_time:.2f} seconds")
        
        return history
    
    def evaluate_pipeline(self, pipeline_id: str, test_loader: DataLoader,
                         metrics: List[EvaluationMetric] = None) -> Dict[str, float]:
        """Evaluate a pipeline"""
        if pipeline_id not in self.pipelines:
            raise ValueError(f"Pipeline {pipeline_id} not found")
            
        pipeline = self.pipelines[pipeline_id]
        config = pipeline['config']
        system = pipeline['system']
        model_id = pipeline['model_id']
        
        if model_id is None:
            raise ValueError(f"Pipeline {pipeline_id} has no trained model")
            
        if metrics is None:
            metrics = config.evaluation_metrics or [EvaluationMetric.ACCURACY]
            
        self.logger.info(f"Evaluating pipeline: {pipeline_id}")
        
        results = {}
        
        # Get model
        if hasattr(system, 'models') and model_id in system.models:
            model = system.models[model_id]['model']
            model.eval()
            
            # Basic accuracy evaluation
            correct = 0
            total = 0
            
            with torch.no_grad():
                for data, targets in test_loader:
                    data, targets = data.to(self.device), targets.to(self.device)
                    
                    outputs = model(data)
                    if isinstance(outputs, tuple):
                        outputs = outputs[0]
                        
                    _, predicted = outputs.max(1)
                    total += targets.size(0)
                    correct += predicted.eq(targets).sum().item()
                    
            accuracy = 100.0 * correct / total
            results[EvaluationMetric.ACCURACY.value] = accuracy
            
        pipeline['evaluation_results'] = results
        self.logger.info(f"Pipeline {pipeline_id} evaluation complete: {results}")
        
        return results
    
    def deploy_pipeline(self, pipeline_id: str, output_path: str = None) -> str:
        """Deploy a trained pipeline"""
        if pipeline_id not in self.pipelines:
            raise ValueError(f"Pipeline {pipeline_id} not found")
            
        pipeline = self.pipelines[pipeline_id]
        config = pipeline['config']
        system = pipeline['system']
        model_id = pipeline['model_id']
        
        if model_id is None:
            raise ValueError(f"Pipeline {pipeline_id} has no trained model")
            
        if output_path is None:
            output_path = f"deployments/{pipeline_id}"
            
        deployment_path = Path(output_path)
        deployment_path.mkdir(parents=True, exist_ok=True)
        
        # Save model
        model_path = deployment_path / "model.pth"
        if hasattr(system, 'save_model'):
            system.save_model(model_id, str(model_path))
            
        # Save configuration
        config_path = deployment_path / "config.json"
        with open(config_path, 'w') as f:
            json.dump({
                'task': config.task.value,
                'input_size': config.input_size,
                'output_classes': config.output_classes,
                'backbone_type': config.backbone_type,
                'export_format': config.export_format
            }, f, indent=2)
            
        # Create inference script
        inference_script = f"""
import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image

class InferenceModel:
    def __init__(self, model_path):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = torch.load(model_path, map_location=self.device)
        self.model.eval()
        
        self.transform = transforms.Compose([
            transforms.Resize({config.input_size[1]}),
            transforms.CenterCrop({config.input_size[1]}),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def predict(self, image_path):
        image = Image.open(image_path).convert('RGB')
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            output = self.model(input_tensor)
            probabilities = F.softmax(output, dim=1)
            prediction = torch.argmax(probabilities, dim=1)
            
        return prediction.item(), probabilities.cpu().numpy()

# Usage:
# model = InferenceModel('model.pth')
# pred_class, probs = model.predict('image.jpg')
"""
        
        inference_path = deployment_path / "inference.py"
        with open(inference_path, 'w') as f:
            f.write(inference_script)
            
        self.logger.info(f"Pipeline {pipeline_id} deployed to {deployment_path}")
        return str(deployment_path)
    
    def get_pipeline_info(self, pipeline_id: str) -> Dict[str, Any]:
        """Get pipeline information"""
        if pipeline_id not in self.pipelines:
            raise ValueError(f"Pipeline {pipeline_id} not found")
            
        pipeline = self.pipelines[pipeline_id]
        config = pipeline['config']
        
        info = {
            'pipeline_id': pipeline_id,
            'task': config.task.value,
            'status': pipeline['status'],
            'model_id': pipeline['model_id'],
            'config': {
                'input_size': config.input_size,
                'output_classes': config.output_classes,
                'backbone_type': config.backbone_type,
                'batch_size': config.batch_size,
                'learning_rate': config.learning_rate,
                'num_epochs': config.num_epochs
            }
        }
        
        if 'performance' in pipeline:
            info['training_history'] = pipeline['performance']
        if 'evaluation_results' in pipeline:
            info['evaluation_results'] = pipeline['evaluation_results']
        if 'training_time' in pipeline:
            info['training_time'] = pipeline['training_time']
            
        return info


class EvaluationFramework:
    """Comprehensive evaluation framework for computer vision models"""
    
    def __init__(self, device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        self.device = device
        self.evaluation_results = {}
        
        # Initialize logger
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def comprehensive_evaluate(self, model: nn.Module, test_loader: DataLoader,
                             task: CVTask, metrics: List[EvaluationMetric] = None,
                             class_names: List[str] = None) -> Dict[str, Any]:
        """Comprehensive evaluation using advanced metrics"""
        
        # Create appropriate metric config
        if task == CVTask.CLASSIFICATION:
            metric_category = MetricCategory.CLASSIFICATION
        elif task == CVTask.OBJECT_DETECTION:
            metric_category = MetricCategory.DETECTION
        elif task == CVTask.SEGMENTATION:
            metric_category = MetricCategory.SEGMENTATION
        else:
            metric_category = MetricCategory.CLASSIFICATION  # Default
            
        config = MetricConfig(
            category=metric_category,
            metric_type=None,  # Will be auto-determined
            output_directory=f"evaluation_{task.value}_{int(time.time())}"
        )
        
        # Initialize advanced evaluator
        try:
            evaluator = AdvancedMetricsEvaluator(config)
            
            if task == CVTask.CLASSIFICATION:
                results = evaluator.evaluate_classification(model, test_loader, class_names)
            elif task == CVTask.OBJECT_DETECTION:
                results = evaluator.evaluate_detection(model, test_loader)
            elif task == CVTask.SEGMENTATION:
                results = evaluator.evaluate_segmentation(model, test_loader)
            else:
                # Fallback to basic evaluation
                results = self._basic_evaluation(model, test_loader, task)
                
            # Add robustness evaluation
            try:
                robustness_results = evaluator.evaluate_robustness(model, test_loader)
                results['robustness'] = robustness_results
            except Exception as e:
                self.logger.warning(f"Robustness evaluation failed: {e}")
                
            # Generate comprehensive report
            try:
                report_path = evaluator.generate_comprehensive_report()
                results['report_path'] = report_path
            except Exception as e:
                self.logger.warning(f"Report generation failed: {e}")
                
            return results
            
        except Exception as e:
            self.logger.warning(f"Advanced evaluation failed, falling back to basic: {e}")
            return self._basic_evaluation(model, test_loader, task)
    
    def _basic_evaluation(self, model: nn.Module, test_loader: DataLoader, 
                         task: CVTask) -> Dict[str, float]:
        """Basic evaluation fallback"""
        model.eval()
        results = {}
        
        if task == CVTask.CLASSIFICATION:
            correct = 0
            total = 0
            
            with torch.no_grad():
                for data, targets in test_loader:
                    data, targets = data.to(self.device), targets.to(self.device)
                    outputs = model(data)
                    if isinstance(outputs, tuple):
                        outputs = outputs[0]
                        
                    _, predicted = outputs.max(1)
                    total += targets.size(0)
                    correct += predicted.eq(targets).sum().item()
                    
            accuracy = 100.0 * correct / total
            results['accuracy'] = accuracy
            
        return results
        
    def evaluate_classification(self, model: nn.Module, test_loader: DataLoader,
                              metrics: List[EvaluationMetric] = None) -> Dict[str, float]:
        """Evaluate classification model"""
        if metrics is None:
            metrics = [EvaluationMetric.ACCURACY, EvaluationMetric.TOP5_ACCURACY]
            
        model.eval()
        results = {}
        
        # Collect predictions and targets
        all_predictions = []
        all_targets = []
        all_probabilities = []
        
        with torch.no_grad():
            for data, targets in test_loader:
                data, targets = data.to(self.device), targets.to(self.device)
                
                outputs = model(data)
                if isinstance(outputs, tuple):
                    outputs = outputs[0]
                    
                probabilities = torch.softmax(outputs, dim=1)
                _, predictions = outputs.max(1)
                
                all_predictions.extend(predictions.cpu().numpy())
                all_targets.extend(targets.cpu().numpy())
                all_probabilities.extend(probabilities.cpu().numpy())
                
        all_predictions = np.array(all_predictions)
        all_targets = np.array(all_targets)
        all_probabilities = np.array(all_probabilities)
        
        # Calculate metrics
        for metric in metrics:
            if metric == EvaluationMetric.ACCURACY:
                accuracy = np.mean(all_predictions == all_targets) * 100
                results[metric.value] = accuracy
                
            elif metric == EvaluationMetric.TOP5_ACCURACY:
                top5_predictions = np.argsort(all_probabilities, axis=1)[:, -5:]
                top5_accuracy = np.mean([target in pred_top5 for target, pred_top5 
                                       in zip(all_targets, top5_predictions)]) * 100
                results[metric.value] = top5_accuracy
                
            elif metric == EvaluationMetric.PRECISION:
                from sklearn.metrics import precision_score
                precision = precision_score(all_targets, all_predictions, average='macro') * 100
                results[metric.value] = precision
                
            elif metric == EvaluationMetric.RECALL:
                from sklearn.metrics import recall_score
                recall = recall_score(all_targets, all_predictions, average='macro') * 100
                results[metric.value] = recall
                
            elif metric == EvaluationMetric.F1_SCORE:
                from sklearn.metrics import f1_score
                f1 = f1_score(all_targets, all_predictions, average='macro') * 100
                results[metric.value] = f1
                
        return results
    
    def evaluate_detection(self, model: nn.Module, test_loader: DataLoader,
                          metrics: List[EvaluationMetric] = None) -> Dict[str, float]:
        """Evaluate object detection model"""
        if metrics is None:
            metrics = [EvaluationMetric.MAP, EvaluationMetric.AP]
            
        # Simplified detection evaluation
        # In practice, this would use COCO evaluation tools
        results = {}
        
        # Placeholder implementation
        for metric in metrics:
            if metric == EvaluationMetric.MAP:
                results[metric.value] = 0.5  # Placeholder
            elif metric == EvaluationMetric.AP:
                results[metric.value] = 0.6  # Placeholder
                
        return results
    
    def evaluate_segmentation(self, model: nn.Module, test_loader: DataLoader,
                            metrics: List[EvaluationMetric] = None) -> Dict[str, float]:
        """Evaluate segmentation model"""
        if metrics is None:
            metrics = [EvaluationMetric.MIOU, EvaluationMetric.IOU]
            
        model.eval()
        results = {}
        
        # Collect IoU scores
        iou_scores = []
        
        with torch.no_grad():
            for data, targets in test_loader:
                data, targets = data.to(self.device), targets.to(self.device)
                
                outputs = model(data)
                if isinstance(outputs, dict):
                    outputs = outputs['out']
                    
                predictions = torch.argmax(outputs, dim=1)
                
                # Calculate IoU per image
                for pred, target in zip(predictions, targets):
                    iou = self._calculate_iou(pred, target)
                    iou_scores.append(iou)
                    
        # Calculate metrics
        for metric in metrics:
            if metric == EvaluationMetric.MIOU:
                miou = np.mean(iou_scores) * 100
                results[metric.value] = miou
            elif metric == EvaluationMetric.IOU:
                iou = np.mean(iou_scores) * 100
                results[metric.value] = iou
                
        return results
    
    def _calculate_iou(self, pred: torch.Tensor, target: torch.Tensor) -> float:
        """Calculate Intersection over Union"""
        intersection = torch.logical_and(pred, target).sum().float()
        union = torch.logical_or(pred, target).sum().float()
        
        if union == 0:
            return 1.0
        return (intersection / union).item()
    
    def benchmark_inference_speed(self, model: nn.Module, input_size: Tuple[int, int, int],
                                 batch_sizes: List[int] = None, num_runs: int = 100) -> Dict[str, float]:
        """Benchmark model inference speed"""
        if batch_sizes is None:
            batch_sizes = [1, 8, 16, 32]
            
        model.eval()
        results = {}
        
        for batch_size in batch_sizes:
            dummy_input = torch.randn(batch_size, *input_size).to(self.device)
            
            # Warmup
            with torch.no_grad():
                for _ in range(10):
                    _ = model(dummy_input)
                    
            # Measure inference time
            torch.cuda.synchronize() if self.device.startswith('cuda') else None
            start_time = time.time()
            
            with torch.no_grad():
                for _ in range(num_runs):
                    _ = model(dummy_input)
                    
            torch.cuda.synchronize() if self.device.startswith('cuda') else None
            end_time = time.time()
            
            avg_time = (end_time - start_time) / num_runs
            fps = batch_size / avg_time
            
            results[f'batch_{batch_size}_avg_time'] = avg_time
            results[f'batch_{batch_size}_fps'] = fps
            
        return results
    
    def generate_evaluation_report(self, evaluation_id: str, results: Dict[str, Any],
                                 output_path: str = None) -> str:
        """Generate comprehensive evaluation report"""
        if output_path is None:
            output_path = f"evaluation_report_{evaluation_id}.html"
            
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Computer Vision Model Evaluation Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background-color: #f4f4f4; padding: 20px; border-radius: 5px; }}
                .metric {{ margin: 10px 0; padding: 10px; background-color: #f9f9f9; border-radius: 3px; }}
                .score {{ font-weight: bold; color: #2e7d32; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Computer Vision Model Evaluation Report</h1>
                <p><strong>Evaluation ID:</strong> {evaluation_id}</p>
                <p><strong>Generated:</strong> {time.strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <h2>Performance Metrics</h2>
        """
        
        # Add metrics
        for metric_name, score in results.items():
            html_content += f"""
            <div class="metric">
                <strong>{metric_name.replace('_', ' ').title()}:</strong> 
                <span class="score">{score:.3f}</span>
            </div>
            """
            
        html_content += """
        </body>
        </html>
        """
        
        with open(output_path, 'w') as f:
            f.write(html_content)
            
        self.logger.info(f"Evaluation report saved to {output_path}")
        return output_path


class PyTorchVisionIntegration:
    """
    Unified PyTorch Computer Vision Integration System
    Enhanced with 2024 cutting-edge techniques from Xiao C.'s "Mastering Computer Vision with PyTorch and Machine Learning 2024"
    """
    
    def __init__(self, device: str = 'cuda' if torch.cuda.is_available() else 'cpu'):
        self.device = device
        
        # Initialize the integration system
        self.model_zoo = ModelZoo()
        self.orchestrator = PipelineOrchestrator(device)
        self.evaluator = EvaluationFramework(device)
        
        # NEW: Initialize 2024 enhanced systems
        try:
            self.advanced_2024 = Advanced2024CVSystem()
            self.enhanced_2024 = Enhanced2024ComputerVision(Enhanced2024Config())
            self.practical_2024 = PracticalComputerVisionSystem(PracticalConfig())
            self.has_2024_enhancements = True
        except Exception as e:
            self.logger.warning(f"2024 enhancements not available: {e}")
            self.has_2024_enhancements = False
        
        # Initialize logger
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        enhancement_status = "with 2024 enhancements" if self.has_2024_enhancements else "without 2024 enhancements"
        self.logger.info(f"PyTorch Vision Integration System initialized {enhancement_status}")
        
    # NEW 2024 ENHANCED METHODS
    
    def segment_anything(self, image: torch.Tensor, 
                        prompts: Optional[Dict[str, torch.Tensor]] = None,
                        use_fast_sam: bool = False) -> Dict[str, Any]:
        """Universal segmentation using SAM or FastSAM (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.enhanced_2024.universal_segmentation(image, prompts, use_fast_sam)
    
    def real_time_detection(self, image: torch.Tensor, 
                          confidence_threshold: float = 0.5) -> Dict[str, Any]:
        """Real-time object detection using RT-DETR (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.enhanced_2024.real_time_detection(image, confidence_threshold)
    
    def extract_self_supervised_features(self, image: torch.Tensor) -> Dict[str, Any]:
        """Self-supervised feature extraction using DINO (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.enhanced_2024.self_supervised_features(image)
    
    def neural_rendering(self, camera_poses: torch.Tensor, intrinsics: torch.Tensor) -> Dict[str, Any]:
        """Neural rendering using NeRF (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.enhanced_2024.neural_rendering(camera_poses, intrinsics)
    
    def zero_shot_classify(self, image: torch.Tensor, text_queries: List[str]) -> Dict[str, Any]:
        """Zero-shot classification using CLIP (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.enhanced_2024.zero_shot_classification(image, text_queries)
    
    def multimodal_understanding(self, image: torch.Tensor, text: str, task: str = "captioning") -> Dict[str, Any]:
        """Multimodal vision-language understanding (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.enhanced_2024.multimodal_understanding(image, text, task)
    
    def ensemble_prediction(self, image: torch.Tensor, task: str = "classification") -> Dict[str, Any]:
        """Ensemble prediction combining multiple methods (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.enhanced_2024.ensemble_prediction(image, task)
    
    def create_optimized_model(self, architecture: str = "resnet50", num_classes: int = 1000) -> nn.Module:
        """Create optimized model with 2024 techniques (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.practical_2024.create_optimized_model(architecture, num_classes)
    
    def train_with_optimizations(self, model: nn.Module, train_loader: DataLoader, 
                               val_loader: DataLoader, num_epochs: int = 10) -> Dict[str, Any]:
        """Training with 2024 optimization techniques (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.practical_2024.train_model(model, train_loader, val_loader, num_epochs)
    
    def deploy_for_production(self, model: nn.Module, save_path: str = "deployed_model.pt") -> Dict[str, Any]:
        """Deploy model for production with 2024 optimizations (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            raise RuntimeError("2024 enhancements not available")
        
        return self.practical_2024.deploy_model(model, save_path)
    
    def get_2024_system_summary(self) -> Dict[str, Any]:
        """Get summary of 2024 enhancements (2024 Enhancement)"""
        if not self.has_2024_enhancements:
            return {"status": "2024 enhancements not available"}
        
        return self.enhanced_2024.get_system_summary()
        
    def create_classification_pipeline(self, name: str, num_classes: int = 1000,
                                     backbone: str = "resnet50", **kwargs) -> str:
        """Create a classification pipeline"""
        config = PipelineConfig(
            name=name,
            task=CVTask.CLASSIFICATION,
            output_classes=num_classes,
            backbone_type=backbone,
            **kwargs
        )
        
        return self.orchestrator.create_pipeline(config)
    
    def create_detection_pipeline(self, name: str, num_classes: int = 80,
                                detector: str = "yolo", **kwargs) -> str:
        """Create an object detection pipeline"""
        config = PipelineConfig(
            name=name,
            task=CVTask.OBJECT_DETECTION,
            output_classes=num_classes,
            backbone_type=detector,
            **kwargs
        )
        
        return self.orchestrator.create_pipeline(config)
    
    def create_vision_language_pipeline(self, name: str, architecture: str = "clip",
                                       task: CVTask = CVTask.IMAGE_CAPTIONING, **kwargs) -> str:
        """Create a vision-language pipeline"""
        config = PipelineConfig(
            name=name,
            task=task,
            backbone_type=architecture,
            **kwargs
        )
        
        return self.orchestrator.create_pipeline(config)
    
    def zero_shot_classify(self, pipeline_id: str, images: torch.Tensor,
                          class_names: List[str]) -> torch.Tensor:
        """Perform zero-shot classification using vision-language model"""
        pipeline = self.orchestrator.pipelines[pipeline_id]
        
        if pipeline['config'].task != CVTask.ZERO_SHOT_CLASSIFICATION:
            raise ValueError("Pipeline not configured for zero-shot classification")
            
        system = pipeline['system']
        model_id = pipeline['model_id']
        
        if hasattr(system, 'zero_shot_classification'):
            return system.zero_shot_classification(model_id, images, class_names)
        else:
            raise ValueError("System does not support zero-shot classification")
    
    def generate_captions(self, pipeline_id: str, images: torch.Tensor) -> List[str]:
        """Generate captions for images"""
        pipeline = self.orchestrator.pipelines[pipeline_id]
        
        if pipeline['config'].task != CVTask.IMAGE_CAPTIONING:
            raise ValueError("Pipeline not configured for image captioning")
            
        system = pipeline['system']
        model_id = pipeline['model_id']
        
        if hasattr(system, 'generate_caption'):
            captions = []
            for image in images:
                caption = system.generate_caption(model_id, image)
                captions.append(caption)
            return captions
        else:
            raise ValueError("System does not support caption generation")
    
    def answer_visual_questions(self, pipeline_id: str, images: torch.Tensor,
                               questions: List[str]) -> List[str]:
        """Answer questions about images"""
        pipeline = self.orchestrator.pipelines[pipeline_id]
        
        if pipeline['config'].task != CVTask.VISUAL_QUESTION_ANSWERING:
            raise ValueError("Pipeline not configured for visual question answering")
            
        system = pipeline['system']
        model_id = pipeline['model_id']
        
        if hasattr(system, 'visual_question_answering'):
            answers = []
            for image, question in zip(images, questions):
                answer = system.visual_question_answering(model_id, image, question)
                answers.append(answer)
            return answers
        else:
            raise ValueError("System does not support visual question answering")
    
    def train_pipeline(self, pipeline_id: str, train_loader: DataLoader,
                      val_loader: DataLoader = None) -> Dict[str, Any]:
        """Train a pipeline"""
        return self.orchestrator.train_pipeline(pipeline_id, train_loader, val_loader)
    
    def evaluate_pipeline(self, pipeline_id: str, test_loader: DataLoader,
                         metrics: List[EvaluationMetric] = None, 
                         class_names: List[str] = None) -> Dict[str, float]:
        """Evaluate a pipeline with comprehensive metrics"""
        pipeline = self.orchestrator.pipelines[pipeline_id]
        config = pipeline['config']
        system = pipeline['system']
        model_id = pipeline['model_id']
        
        if model_id is None:
            raise ValueError(f"Pipeline {pipeline_id} has no trained model")
            
        if hasattr(system, 'models') and model_id in system.models:
            model = system.models[model_id]['model']
            
            # Use comprehensive evaluation
            results = self.evaluator.comprehensive_evaluate(
                model, test_loader, config.task, metrics, class_names
            )
        else:
            results = {}
            
        pipeline['evaluation_results'] = results
        self.logger.info(f"Pipeline {pipeline_id} evaluation complete")
        
        return results
    
    def deploy_pipeline(self, pipeline_id: str, output_path: str = None) -> str:
        """Deploy a pipeline"""
        return self.orchestrator.deploy_pipeline(pipeline_id, output_path)
    
    def benchmark_model_comprehensive(self, pipeline_id: str, input_size: Tuple[int, int, int],
                                     test_loader: DataLoader = None,
                                     include_robustness: bool = True) -> Dict[str, Any]:
        """Comprehensive model benchmarking with advanced metrics"""
        pipeline = self.orchestrator.pipelines[pipeline_id]
        system = pipeline['system']
        model_id = pipeline['model_id']
        
        if model_id is None:
            raise ValueError(f"Pipeline {pipeline_id} has no trained model")
            
        model = system.models[model_id]['model']
        
        # Comprehensive benchmarking
        benchmark_results = {}
        
        # Performance evaluation
        if test_loader is not None:
            task = pipeline['config'].task
            performance = self.evaluator.comprehensive_evaluate(
                model, test_loader, task
            )
            benchmark_results['performance'] = performance
            
        # Efficiency metrics
        try:
            from .advanced_metrics import EfficiencyMetrics
            
            speed_results = EfficiencyMetrics.inference_speed(model, input_size)
            memory_results = EfficiencyMetrics.memory_usage(model, input_size)
            model_stats = EfficiencyMetrics.model_size(model)
            flops = EfficiencyMetrics.flops_count(model, input_size)
            
            benchmark_results['efficiency'] = {
                'speed': speed_results,
                'memory': memory_results,
                'model_stats': model_stats,
                'flops': flops
            }
        except Exception as e:
            self.logger.warning(f"Efficiency evaluation failed: {e}")
            
        # Robustness evaluation
        if include_robustness and test_loader is not None:
            try:
                robustness_results = RobustnessMetrics.adversarial_robustness(model, test_loader)
                benchmark_results['robustness'] = robustness_results
            except Exception as e:
                self.logger.warning(f"Robustness evaluation failed: {e}")
        
        return benchmark_results
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        status = {
            'device': self.device,
            'pipelines': list(self.orchestrator.pipelines.keys()),
            'model_zoo_size': len(self.model_zoo.models_registry),
            'subsystems': {}
        }
        
        # Check subsystem availability
        subsystems = ['cnn_system', 'detection_system', 'segmentation_system', 
                     'generative_system', 'transformer_system', 'vlm_system']
        
        for subsystem_name in subsystems:
            if hasattr(self.orchestrator, subsystem_name):
                subsystem = getattr(self.orchestrator, subsystem_name)
                status['subsystems'][subsystem_name] = {
                    'available': True,
                    'models': len(getattr(subsystem, 'models', {}))
                }
            else:
                status['subsystems'][subsystem_name] = {'available': False}
                
        return status
    
    def search_models(self, query: str = None, task: CVTask = None,
                     category: ModelZooCategory = None) -> List[ModelInfo]:
        """Search for models in the zoo"""
        if query:
            return self.model_zoo.search_models(query)
        else:
            return self.model_zoo.list_models(category, task)
    
    def get_best_model_for_task(self, task: CVTask, metric: EvaluationMetric) -> Optional[ModelInfo]:
        """Get the best performing model for a specific task"""
        return self.model_zoo.get_best_model(task, metric)


def main():
    """Demonstration of PyTorch Vision Integration System with 2024 Enhancements"""
    
    print("=== PyTorch Computer Vision Integration System with 2024 Enhancements ===")
    print("Enhanced with techniques from 'Mastering Computer Vision with PyTorch and Machine Learning 2024' by Xiao C.\\n")
    
    # Initialize the integration system
    cv_system = PyTorchVisionIntegration()
    
    # Get system status
    status = cv_system.get_system_status()
    print("System Status:")
    print(f"  Device: {status['device']}")
    print(f"  Available Pipelines: {len(status['pipelines'])}")
    print(f"  Model Zoo Size: {status['model_zoo_size']}")
    print(f"  2024 Enhancements: {'✓ Available' if cv_system.has_2024_enhancements else '✗ Not Available'}")
    print(f"  Subsystems:")
    for name, info in status['subsystems'].items():
        availability = "✓" if info['available'] else "✗"
        models_count = info.get('models', 0) if info['available'] else 'N/A'
        print(f"    {availability} {name}: {models_count} models")
    
    # Test 2024 enhancements if available
    if cv_system.has_2024_enhancements:
        print(f"\\n🚀 TESTING 2024 ENHANCEMENTS:")
        
        # Sample image for testing
        sample_image = torch.randn(3, 512, 512)
        
        # Test 1: Universal Segmentation (SAM)
        print(f"\\n1. Universal Segmentation (SAM)")
        try:
            sam_results = cv_system.segment_anything(sample_image)
            print(f"   ✓ Generated masks: {sam_results.get('masks', torch.tensor([])).shape}")
            print(f"   ✓ Model used: {sam_results.get('model_used', 'N/A')}")
            print(f"   ✓ Inference time: {sam_results.get('inference_time', 0):.3f}s")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
        
        # Test 2: Real-time Detection (RT-DETR)
        print(f"\\n2. Real-time Detection (RT-DETR)")
        try:
            detection_results = cv_system.real_time_detection(sample_image)
            print(f"   ✓ Detected objects: {detection_results.get('num_detections', 0)}")
            print(f"   ✓ Model used: {detection_results.get('model_used', 'N/A')}")
            print(f"   ✓ Inference time: {detection_results.get('inference_time', 0):.3f}s")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
        
        # Test 3: Self-supervised Features (DINO)
        print(f"\\n3. Self-supervised Features (DINO)")
        try:
            feature_results = cv_system.extract_self_supervised_features(sample_image)
            print(f"   ✓ Feature dimension: {feature_results.get('feature_dim', 0)}")
            print(f"   ✓ Attention maps: {'✓' if 'attention_maps' in feature_results else '✗'}")
            print(f"   ✓ Model used: {feature_results.get('model_used', 'N/A')}")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
        
        # Test 4: Zero-shot Classification
        print(f"\\n4. Zero-shot Classification (CLIP)")
        try:
            text_queries = ["a cat", "a dog", "a car", "a building", "a person"]
            zs_results = cv_system.zero_shot_classify(sample_image, text_queries)
            print(f"   ✓ Classified across {zs_results.get('num_classes', 0)} classes")
            print(f"   ✓ Model used: {zs_results.get('model_used', 'N/A')}")
            print(f"   ✓ Top prediction: {text_queries[0]} (demo)")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
        
        # Test 5: Ensemble Prediction
        print(f"\\n5. Ensemble Prediction")
        try:
            ensemble_results = cv_system.ensemble_prediction(sample_image)
            methods_used = ensemble_results.get('methods_used', [])
            print(f"   ✓ Combined {len(methods_used)} methods: {methods_used}")
            print(f"   ✓ Ensemble time: {ensemble_results.get('inference_time', 0):.3f}s")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
        
        # Test 6: Get 2024 System Summary
        print(f"\\n6. 2024 System Summary")
        try:
            summary_2024 = cv_system.get_2024_system_summary()
            print(f"   ✓ System name: {summary_2024.get('system_name', 'N/A')}")
            print(f"   ✓ Version: {summary_2024.get('version', 'N/A')}")
            print(f"   ✓ Key capabilities: {len(summary_2024.get('key_capabilities', []))} features")
        except Exception as e:
            print(f"   ✗ Failed: {e}")
    
    # Create sample pipelines (traditional)
    print(f"\\n📊 CREATING TRADITIONAL PIPELINES:")
    
    # Classification pipeline
    cls_pipeline = cv_system.create_classification_pipeline(
        name="image_classifier",
        num_classes=10,
        backbone="resnet50",
        learning_rate=1e-3,
        num_epochs=5
    )
    print(f"  ✓ Created classification pipeline: {cls_pipeline}")
    
    # Detection pipeline
    det_pipeline = cv_system.create_detection_pipeline(
        name="object_detector",
        num_classes=80,
        detector="yolo",
        learning_rate=1e-4,
        num_epochs=5
    )
    print(f"  ✓ Created detection pipeline: {det_pipeline}")
    
    # Segmentation pipeline
    seg_pipeline = cv_system.create_segmentation_pipeline(
        name="segmentation_model",
        num_classes=21,
        model_type="unet",
        learning_rate=1e-3,
        num_epochs=5
    )
    print(f"  ✓ Created segmentation pipeline: {seg_pipeline}")
    
    # Vision-Language pipelines
    clip_pipeline = cv_system.create_vision_language_pipeline(
        name="zero_shot_classifier",
        architecture="clip",
        task=CVTask.ZERO_SHOT_CLASSIFICATION,
        learning_rate=1e-4,
        num_epochs=5
    )
    print(f"  ✓ Created CLIP pipeline: {clip_pipeline}")
    
    caption_pipeline = cv_system.create_vision_language_pipeline(
        name="image_captioner",
        architecture="blip",
        task=CVTask.IMAGE_CAPTIONING,
        learning_rate=1e-4,
        num_epochs=5
    )
    print(f"  ✓ Created captioning pipeline: {caption_pipeline}")
    
    print(f"\\n=== COMPREHENSIVE COMPUTER VISION SYSTEM READY ===")
    print(f"\\n🔬 RESEARCH-BASED 2024 ENHANCEMENTS:")
    if cv_system.has_2024_enhancements:
        print(f"  ✓ Segment Anything Model (SAM) - Meta AI")
        print(f"  ✓ FastSAM - Efficient segmentation")
        print(f"  ✓ RT-DETR - Real-time detection transformer")
        print(f"  ✓ DINO/DINOv2 - Self-supervised learning")
        print(f"  ✓ Neural Radiance Fields (NeRF)")
        print(f"  ✓ 3D Gaussian Splatting")
        print(f"  ✓ Advanced YOLO models (v7, v8, v9, World)")
        print(f"  ✓ Knowledge distillation frameworks")
        print(f"  ✓ Practical optimization techniques")
        print(f"  ✓ Mixed precision training")
        print(f"  ✓ Advanced data augmentation")
        print(f"  ✓ Model deployment optimization")
    else:
        print(f"  ✗ 2024 enhancements not available (check imports)")
    
    print(f"\\n🎯 CORE CAPABILITIES:")
    print(f"  • Multi-task pipeline orchestration")
    print(f"  • Unified model zoo and management")
    print(f"  • Advanced evaluation framework with 50+ metrics")
    print(f"  • Comprehensive robustness testing")
    print(f"  • Statistical significance analysis")
    print(f"  • Automated deployment and benchmarking")
    print(f"  • Integration of 11 major CV components:")
    print(f"    - Deep CNN Architectures")
    print(f"    - Advanced Object Detection") 
    print(f"    - Image Segmentation Systems")
    print(f"    - Generative Vision Models")
    print(f"    - Advanced Vision Transformers")
    print(f"    - Large Vision-Language Models")
    print(f"    - Advanced Metrics & Evaluation")
    print(f"    - Unified Integration Layer")
    print(f"    - 2024 Advanced Techniques (NEW)")
    print(f"    - Enhanced 2024 Integration (NEW)")
    print(f"    - Practical 2024 Implementations (NEW)")
    
    print(f"\\n🌟 VISION-LANGUAGE CAPABILITIES:")
    print(f"  • Zero-shot classification with CLIP")
    print(f"  • Image captioning with BLIP")
    print(f"  • Visual question answering")
    print(f"  • Visual reasoning and dialogue")
    print(f"  • Multimodal instruction following")
    print(f"  • Image-text retrieval")
    
    print(f"\\n📈 ADVANCED EVALUATION:")
    print(f"  • Comprehensive metric taxonomies")
    print(f"  • Statistical significance testing")
    print(f"  • Robustness & adversarial evaluation")
    print(f"  • Efficiency & deployment metrics")
    print(f"  • Cross-dataset generalization analysis")
    
    print(f"\\n🎉 ENHANCED COMPUTER VISION SYSTEM READY!")
    print(f"Based on latest research from 'Mastering Computer Vision with PyTorch and ML 2024'")


if __name__ == "__main__":
    main()