"""
Modern Computer Vision with PyTorch - Deep CNN Architectures
Advanced convolutional neural network architectures and deep learning models.

This module provides comprehensive CNN architecture implementations including:
- Classic architectures (LeNet, AlexNet, VGG, ResNet)
- Modern architectures (DenseNet, EfficientNet, Vision Transformers)
- Transfer learning and fine-tuning capabilities
- Custom architecture design and optimization
- Multi-task learning and domain adaptation
- Advanced training techniques and optimization strategies
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision
import torchvision.transforms as transforms
from torch.utils.data import DataLoader, Dataset
from torchvision.models import resnet50, vgg16, densenet121, efficientnet_b0
import timm
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union, Callable
from datetime import datetime
from enum import Enum
import uuid
import math
import numpy as np
from collections import defaultdict, OrderedDict
import logging
from pathlib import Path
import json


class ArchitectureType(Enum):
    """Types of CNN architectures"""
    LENET = "lenet"
    ALEXNET = "alexnet"
    VGG = "vgg"
    RESNET = "resnet"
    DENSENET = "densenet"
    EFFICIENTNET = "efficientnet"
    MOBILENET = "mobilenet"
    VISION_TRANSFORMER = "vision_transformer"
    CONVNEXT = "convnext"
    SWIN_TRANSFORMER = "swin_transformer"
    CUSTOM = "custom"


class TaskType(Enum):
    """Computer vision task types"""
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    MULTI_LABEL = "multi_label"
    FEATURE_EXTRACTION = "feature_extraction"
    TRANSFER_LEARNING = "transfer_learning"
    FINE_TUNING = "fine_tuning"
    DOMAIN_ADAPTATION = "domain_adaptation"


class OptimizationType(Enum):
    """Optimization strategies"""
    STANDARD = "standard"
    MIXED_PRECISION = "mixed_precision"
    GRADIENT_ACCUMULATION = "gradient_accumulation"
    KNOWLEDGE_DISTILLATION = "knowledge_distillation"
    QUANTIZATION = "quantization"
    PRUNING = "pruning"


@dataclass
class ModelConfiguration:
    """Configuration for CNN model architecture"""
    config_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Architecture details
    architecture_type: ArchitectureType = ArchitectureType.RESNET
    model_name: str = ""
    input_shape: Tuple[int, int, int] = (3, 224, 224)  # C, H, W
    num_classes: int = 1000
    
    # Network parameters
    depth: int = 50
    width_multiplier: float = 1.0
    dropout_rate: float = 0.1
    batch_norm: bool = True
    activation: str = "relu"
    
    # Transfer learning
    pretrained: bool = True
    pretrained_path: Optional[str] = None
    freeze_backbone: bool = False
    fine_tune_layers: List[str] = field(default_factory=list)
    
    # Training configuration
    batch_size: int = 32
    learning_rate: float = 0.001
    weight_decay: float = 1e-4
    momentum: float = 0.9
    
    # Advanced features
    use_se_blocks: bool = False  # Squeeze-and-Excitation
    use_cbam: bool = False       # Convolutional Block Attention Module
    use_mixup: bool = False      # MixUp data augmentation
    use_cutmix: bool = False     # CutMix data augmentation
    
    # Optimization
    optimization_type: OptimizationType = OptimizationType.STANDARD
    mixed_precision: bool = False
    gradient_clipping: float = 0.0


@dataclass
class TrainingMetrics:
    """Training metrics and performance data"""
    metrics_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Loss tracking
    train_losses: List[float] = field(default_factory=list)
    val_losses: List[float] = field(default_factory=list)
    
    # Accuracy tracking
    train_accuracies: List[float] = field(default_factory=list)
    val_accuracies: List[float] = field(default_factory=list)
    
    # Advanced metrics
    top5_accuracies: List[float] = field(default_factory=list)
    f1_scores: List[float] = field(default_factory=list)
    precision_scores: List[float] = field(default_factory=list)
    recall_scores: List[float] = field(default_factory=list)
    
    # Training statistics
    epochs_completed: int = 0
    best_accuracy: float = 0.0
    best_loss: float = float('inf')
    convergence_epoch: int = -1
    
    # Performance metrics
    training_time: float = 0.0
    inference_time: float = 0.0
    model_size_mb: float = 0.0
    flops: int = 0
    
    # Learning curves
    learning_rates: List[float] = field(default_factory=list)
    gradient_norms: List[float] = field(default_factory=list)


@dataclass
class ModelAnalysis:
    """Comprehensive model analysis results"""
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Model information
    model_name: str = ""
    architecture_type: ArchitectureType = ArchitectureType.RESNET
    total_parameters: int = 0
    trainable_parameters: int = 0
    
    # Layer analysis
    layer_info: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    feature_map_sizes: Dict[str, Tuple[int, int, int]] = field(default_factory=dict)
    receptive_fields: Dict[str, int] = field(default_factory=dict)
    
    # Performance analysis
    accuracy_analysis: Dict[str, float] = field(default_factory=dict)
    efficiency_analysis: Dict[str, float] = field(default_factory=dict)
    robustness_analysis: Dict[str, float] = field(default_factory=dict)
    
    # Visualization data
    activation_maps: Dict[str, np.ndarray] = field(default_factory=dict)
    attention_maps: Dict[str, np.ndarray] = field(default_factory=dict)
    grad_cam_results: Dict[str, np.ndarray] = field(default_factory=dict)
    
    # Interpretation
    feature_importance: Dict[str, float] = field(default_factory=dict)
    decision_explanations: List[str] = field(default_factory=list)
    confidence_scores: List[float] = field(default_factory=list)


class LeNetArchitecture(nn.Module):
    """
    LeNet-5 architecture implementation
    """
    
    def __init__(self, num_classes: int = 10, input_channels: int = 1):
        super(LeNetArchitecture, self).__init__()
        
        self.features = nn.Sequential(
            # First convolutional layer
            nn.Conv2d(input_channels, 6, kernel_size=5, stride=1, padding=0),
            nn.Tanh(),
            nn.AvgPool2d(kernel_size=2, stride=2),
            
            # Second convolutional layer
            nn.Conv2d(6, 16, kernel_size=5, stride=1, padding=0),
            nn.Tanh(),
            nn.AvgPool2d(kernel_size=2, stride=2),
        )
        
        self.classifier = nn.Sequential(
            nn.Linear(16 * 5 * 5, 120),
            nn.Tanh(),
            nn.Linear(120, 84),
            nn.Tanh(),
            nn.Linear(84, num_classes)
        )
        
    def forward(self, x):
        x = self.features(x)
        x = torch.flatten(x, 1)
        x = self.classifier(x)
        return x


class SEBlock(nn.Module):
    """
    Squeeze-and-Excitation block
    """
    
    def __init__(self, channels: int, reduction: int = 16):
        super(SEBlock, self).__init__()
        
        self.global_avg_pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Sequential(
            nn.Linear(channels, channels // reduction, bias=False),
            nn.ReLU(inplace=True),
            nn.Linear(channels // reduction, channels, bias=False),
            nn.Sigmoid()
        )
        
    def forward(self, x):
        batch_size, channels, _, _ = x.size()
        
        # Squeeze
        y = self.global_avg_pool(x).view(batch_size, channels)
        
        # Excitation
        y = self.fc(y).view(batch_size, channels, 1, 1)
        
        # Scale
        return x * y.expand_as(x)


class CBAM(nn.Module):
    """
    Convolutional Block Attention Module
    """
    
    def __init__(self, channels: int, reduction: int = 16):
        super(CBAM, self).__init__()
        
        # Channel attention
        self.channel_attention = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Conv2d(channels, channels // reduction, 1, bias=False),
            nn.ReLU(inplace=True),
            nn.Conv2d(channels // reduction, channels, 1, bias=False),
            nn.Sigmoid()
        )
        
        # Spatial attention
        self.spatial_attention = nn.Sequential(
            nn.Conv2d(2, 1, kernel_size=7, padding=3, bias=False),
            nn.Sigmoid()
        )
        
    def forward(self, x):
        # Channel attention
        ca = self.channel_attention(x)
        x = x * ca
        
        # Spatial attention
        avg_out = torch.mean(x, dim=1, keepdim=True)
        max_out, _ = torch.max(x, dim=1, keepdim=True)
        sa_input = torch.cat([avg_out, max_out], dim=1)
        sa = self.spatial_attention(sa_input)
        x = x * sa
        
        return x


class ResidualBlock(nn.Module):
    """
    Enhanced Residual Block with optional SE and CBAM
    """
    
    def __init__(self, in_channels: int, out_channels: int, stride: int = 1,
                 use_se: bool = False, use_cbam: bool = False):
        super(ResidualBlock, self).__init__()
        
        self.conv1 = nn.Conv2d(in_channels, out_channels, 3, stride, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(out_channels)
        self.conv2 = nn.Conv2d(out_channels, out_channels, 3, 1, 1, bias=False)
        self.bn2 = nn.BatchNorm2d(out_channels)
        
        # Attention mechanisms
        self.use_se = use_se
        self.use_cbam = use_cbam
        
        if use_se:
            self.se_block = SEBlock(out_channels)
        if use_cbam:
            self.cbam = CBAM(out_channels)
            
        # Shortcut connection
        self.shortcut = nn.Sequential()
        if stride != 1 or in_channels != out_channels:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_channels, out_channels, 1, stride, bias=False),
                nn.BatchNorm2d(out_channels)
            )
            
    def forward(self, x):
        identity = x
        
        out = F.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        
        # Apply attention mechanisms
        if self.use_se:
            out = self.se_block(out)
        if self.use_cbam:
            out = self.cbam(out)
            
        out += self.shortcut(identity)
        out = F.relu(out)
        
        return out


class EnhancedResNet(nn.Module):
    """
    Enhanced ResNet with attention mechanisms and modern techniques
    """
    
    def __init__(self, config: ModelConfiguration):
        super(EnhancedResNet, self).__init__()
        
        self.config = config
        self.num_classes = config.num_classes
        
        # Initial convolution
        self.conv1 = nn.Conv2d(config.input_shape[0], 64, 7, 2, 3, bias=False)
        self.bn1 = nn.BatchNorm2d(64)
        self.maxpool = nn.MaxPool2d(3, 2, 1)
        
        # Residual layers
        self.layer1 = self._make_layer(64, 64, 2, 1)
        self.layer2 = self._make_layer(64, 128, 2, 2)
        self.layer3 = self._make_layer(128, 256, 2, 2)
        self.layer4 = self._make_layer(256, 512, 2, 2)
        
        # Global average pooling and classifier
        self.global_avg_pool = nn.AdaptiveAvgPool2d(1)
        self.dropout = nn.Dropout(config.dropout_rate)
        self.fc = nn.Linear(512, config.num_classes)
        
        # Initialize weights
        self._initialize_weights()
        
    def _make_layer(self, in_channels: int, out_channels: int, 
                   num_blocks: int, stride: int):
        layers = []
        
        # First block with potential stride
        layers.append(ResidualBlock(
            in_channels, out_channels, stride,
            self.config.use_se_blocks, self.config.use_cbam
        ))
        
        # Remaining blocks
        for _ in range(1, num_blocks):
            layers.append(ResidualBlock(
                out_channels, out_channels, 1,
                self.config.use_se_blocks, self.config.use_cbam
            ))
            
        return nn.Sequential(*layers)
    
    def _initialize_weights(self):
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.constant_(m.weight, 1)
                nn.init.constant_(m.bias, 0)
                
    def forward(self, x):
        x = F.relu(self.bn1(self.conv1(x)))
        x = self.maxpool(x)
        
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        
        x = self.global_avg_pool(x)
        x = torch.flatten(x, 1)
        x = self.dropout(x)
        x = self.fc(x)
        
        return x
    
    def get_feature_maps(self, x):
        """Extract feature maps from different layers"""
        features = {}
        
        x = F.relu(self.bn1(self.conv1(x)))
        features['conv1'] = x
        x = self.maxpool(x)
        
        x = self.layer1(x)
        features['layer1'] = x
        x = self.layer2(x)
        features['layer2'] = x
        x = self.layer3(x)
        features['layer3'] = x
        x = self.layer4(x)
        features['layer4'] = x
        
        return features


class VisionTransformerBlock(nn.Module):
    """
    Vision Transformer Block
    """
    
    def __init__(self, dim: int, num_heads: int, mlp_ratio: float = 4.0,
                 dropout: float = 0.1):
        super(VisionTransformerBlock, self).__init__()
        
        self.norm1 = nn.LayerNorm(dim)
        self.attn = nn.MultiheadAttention(dim, num_heads, dropout=dropout)
        self.norm2 = nn.LayerNorm(dim)
        
        mlp_hidden_dim = int(dim * mlp_ratio)
        self.mlp = nn.Sequential(
            nn.Linear(dim, mlp_hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(mlp_hidden_dim, dim),
            nn.Dropout(dropout)
        )
        
    def forward(self, x):
        # Self-attention
        norm_x = self.norm1(x)
        attn_out, _ = self.attn(norm_x, norm_x, norm_x)
        x = x + attn_out
        
        # MLP
        x = x + self.mlp(self.norm2(x))
        
        return x


class SimpleViT(nn.Module):
    """
    Simplified Vision Transformer implementation
    """
    
    def __init__(self, config: ModelConfiguration):
        super(SimpleViT, self).__init__()
        
        self.config = config
        img_size = config.input_shape[1]  # Assume square images
        patch_size = 16
        in_channels = config.input_shape[0]
        embed_dim = 768
        num_heads = 12
        num_layers = 12
        
        # Patch embedding
        self.patch_size = patch_size
        self.num_patches = (img_size // patch_size) ** 2
        self.patch_embed = nn.Conv2d(in_channels, embed_dim, patch_size, patch_size)
        
        # Positional embedding
        self.pos_embed = nn.Parameter(torch.randn(1, self.num_patches + 1, embed_dim))
        self.cls_token = nn.Parameter(torch.randn(1, 1, embed_dim))
        
        # Transformer blocks
        self.blocks = nn.ModuleList([
            VisionTransformerBlock(embed_dim, num_heads, dropout=config.dropout_rate)
            for _ in range(num_layers)
        ])
        
        # Classification head
        self.norm = nn.LayerNorm(embed_dim)
        self.head = nn.Linear(embed_dim, config.num_classes)
        
    def forward(self, x):
        batch_size = x.shape[0]
        
        # Patch embedding
        x = self.patch_embed(x)  # (B, embed_dim, H/patch_size, W/patch_size)
        x = x.flatten(2).transpose(1, 2)  # (B, num_patches, embed_dim)
        
        # Add class token
        cls_tokens = self.cls_token.expand(batch_size, -1, -1)
        x = torch.cat((cls_tokens, x), dim=1)
        
        # Add positional embedding
        x = x + self.pos_embed
        
        # Transformer blocks
        for block in self.blocks:
            x = block(x)
            
        # Classification
        x = self.norm(x)
        cls_token_final = x[:, 0]  # Use class token
        
        return self.head(cls_token_final)


class DeepCNNArchitectures:
    """
    Advanced CNN architecture manager and factory
    """
    
    def __init__(self):
        self.manager_name = "DeepCNNArchitectures"
        self.version = "1.0.0"
        
        # Model registry
        self.model_registry: Dict[str, nn.Module] = {}
        self.model_configs: Dict[str, ModelConfiguration] = {}
        self.training_metrics: Dict[str, TrainingMetrics] = {}
        
        # Architecture factories
        self.architecture_factories = {
            ArchitectureType.LENET: self._create_lenet,
            ArchitectureType.RESNET: self._create_enhanced_resnet,
            ArchitectureType.VISION_TRANSFORMER: self._create_vit,
            ArchitectureType.EFFICIENTNET: self._create_efficientnet,
            ArchitectureType.DENSENET: self._create_densenet
        }
        
        # Pre-trained model loaders
        self.pretrained_loaders = {
            'resnet50': lambda: torchvision.models.resnet50(pretrained=True),
            'vgg16': lambda: torchvision.models.vgg16(pretrained=True),
            'densenet121': lambda: torchvision.models.densenet121(pretrained=True),
            'efficientnet_b0': lambda: torchvision.models.efficientnet_b0(pretrained=True)
        }
        
        # Training components
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.scaler = torch.cuda.amp.GradScaler() if torch.cuda.is_available() else None
        
    def create_model(self, config: ModelConfiguration) -> str:
        """
        Create a new model based on configuration
        
        Args:
            config: Model configuration
            
        Returns:
            str: Model ID
        """
        model_id = str(uuid.uuid4())
        
        # Create model using factory
        if config.architecture_type in self.architecture_factories:
            model = self.architecture_factories[config.architecture_type](config)
        else:
            raise ValueError(f"Unsupported architecture: {config.architecture_type}")
            
        # Move to device
        model = model.to(self.device)
        
        # Store model and config
        self.model_registry[model_id] = model
        self.model_configs[model_id] = config
        self.training_metrics[model_id] = TrainingMetrics()
        
        return model_id
    
    def load_pretrained_model(self, model_name: str, config: ModelConfiguration) -> str:
        """
        Load a pre-trained model
        
        Args:
            model_name: Name of pre-trained model
            config: Configuration for adaptation
            
        Returns:
            str: Model ID
        """
        model_id = str(uuid.uuid4())
        
        if model_name in self.pretrained_loaders:
            model = self.pretrained_loaders[model_name]()
            
            # Adapt for new task if needed
            if config.num_classes != 1000:  # ImageNet has 1000 classes
                model = self._adapt_pretrained_model(model, config)
                
            # Freeze layers if specified
            if config.freeze_backbone:
                self._freeze_backbone(model)
                
        else:
            # Try loading with timm for more models
            try:
                model = timm.create_model(model_name, pretrained=True, 
                                        num_classes=config.num_classes)
            except Exception as e:
                raise ValueError(f"Failed to load model {model_name}: {e}")
                
        model = model.to(self.device)
        
        # Store model and config
        self.model_registry[model_id] = model
        self.model_configs[model_id] = config
        self.training_metrics[model_id] = TrainingMetrics()
        
        return model_id
    
    def train_model(self, model_id: str, train_loader: DataLoader,
                   val_loader: DataLoader, num_epochs: int = 10) -> TrainingMetrics:
        """
        Train a model with advanced techniques
        
        Args:
            model_id: ID of model to train
            train_loader: Training data loader
            val_loader: Validation data loader
            num_epochs: Number of training epochs
            
        Returns:
            TrainingMetrics: Training results
        """
        if model_id not in self.model_registry:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.model_registry[model_id]
        config = self.model_configs[model_id]
        metrics = self.training_metrics[model_id]
        
        # Setup training components
        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=config.learning_rate,
                                   weight_decay=config.weight_decay)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, num_epochs)
        
        model.train()
        start_time = time.time()
        
        for epoch in range(num_epochs):
            # Training phase
            train_loss, train_acc = self._train_epoch(
                model, train_loader, criterion, optimizer, config
            )
            
            # Validation phase
            val_loss, val_acc = self._validate_epoch(
                model, val_loader, criterion
            )
            
            # Update metrics
            metrics.train_losses.append(train_loss)
            metrics.val_losses.append(val_loss)
            metrics.train_accuracies.append(train_acc)
            metrics.val_accuracies.append(val_acc)
            metrics.learning_rates.append(scheduler.get_last_lr()[0])
            
            # Update best metrics
            if val_acc > metrics.best_accuracy:
                metrics.best_accuracy = val_acc
            if val_loss < metrics.best_loss:
                metrics.best_loss = val_loss
                
            scheduler.step()
            metrics.epochs_completed += 1
            
            print(f"Epoch {epoch+1}/{num_epochs}: "
                  f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}, "
                  f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}")
                  
        metrics.training_time = time.time() - start_time
        return metrics
    
    def analyze_model(self, model_id: str, sample_input: torch.Tensor) -> ModelAnalysis:
        """
        Comprehensive model analysis
        
        Args:
            model_id: ID of model to analyze
            sample_input: Sample input for analysis
            
        Returns:
            ModelAnalysis: Analysis results
        """
        if model_id not in self.model_registry:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.model_registry[model_id]
        config = self.model_configs[model_id]
        
        analysis = ModelAnalysis(
            model_name=config.model_name,
            architecture_type=config.architecture_type
        )
        
        # Parameter analysis
        analysis.total_parameters = sum(p.numel() for p in model.parameters())
        analysis.trainable_parameters = sum(p.numel() for p in model.parameters() 
                                          if p.requires_grad)
        
        # Layer analysis
        analysis.layer_info = self._analyze_layers(model)
        
        # Feature map analysis
        if hasattr(model, 'get_feature_maps'):
            analysis.feature_map_sizes = self._analyze_feature_maps(model, sample_input)
            
        # Performance analysis
        analysis.efficiency_analysis = self._analyze_efficiency(model, sample_input)
        
        return analysis
    
    def compare_architectures(self, model_ids: List[str],
                            test_loader: DataLoader) -> Dict[str, Any]:
        """
        Compare multiple architecture performances
        
        Args:
            model_ids: List of model IDs to compare
            test_loader: Test data loader
            
        Returns:
            Dict: Comparison results
        """
        comparison_results = {
            'models': {},
            'rankings': {},
            'summary': {}
        }
        
        for model_id in model_ids:
            if model_id not in self.model_registry:
                continue
                
            model = self.model_registry[model_id]
            config = self.model_configs[model_id]
            
            # Evaluate model
            test_results = self._evaluate_model(model, test_loader)
            
            comparison_results['models'][model_id] = {
                'architecture': config.architecture_type.value,
                'parameters': sum(p.numel() for p in model.parameters()),
                'test_accuracy': test_results['accuracy'],
                'inference_time': test_results['inference_time'],
                'memory_usage': test_results['memory_usage']
            }
            
        # Generate rankings
        comparison_results['rankings'] = self._generate_rankings(comparison_results['models'])
        
        return comparison_results
    
    # Private helper methods
    def _create_lenet(self, config: ModelConfiguration) -> nn.Module:
        """Create LeNet architecture"""
        return LeNetArchitecture(config.num_classes, config.input_shape[0])
    
    def _create_enhanced_resnet(self, config: ModelConfiguration) -> nn.Module:
        """Create enhanced ResNet architecture"""
        return EnhancedResNet(config)
    
    def _create_vit(self, config: ModelConfiguration) -> nn.Module:
        """Create Vision Transformer"""
        return SimpleViT(config)
    
    def _create_efficientnet(self, config: ModelConfiguration) -> nn.Module:
        """Create EfficientNet architecture"""
        return timm.create_model('efficientnet_b0', pretrained=config.pretrained,
                               num_classes=config.num_classes)
    
    def _create_densenet(self, config: ModelConfiguration) -> nn.Module:
        """Create DenseNet architecture"""
        return torchvision.models.densenet121(pretrained=config.pretrained,
                                            num_classes=config.num_classes)
    
    def _adapt_pretrained_model(self, model: nn.Module, 
                               config: ModelConfiguration) -> nn.Module:
        """Adapt pre-trained model for new task"""
        
        # Replace final layer for new number of classes
        if hasattr(model, 'fc'):
            in_features = model.fc.in_features
            model.fc = nn.Linear(in_features, config.num_classes)
        elif hasattr(model, 'classifier'):
            if isinstance(model.classifier, nn.Linear):
                in_features = model.classifier.in_features
                model.classifier = nn.Linear(in_features, config.num_classes)
            else:
                # Handle sequential classifier
                in_features = model.classifier[-1].in_features
                model.classifier[-1] = nn.Linear(in_features, config.num_classes)
                
        return model
    
    def _freeze_backbone(self, model: nn.Module):
        """Freeze backbone layers for transfer learning"""
        
        # Freeze all parameters first
        for param in model.parameters():
            param.requires_grad = False
            
        # Unfreeze final classifier
        if hasattr(model, 'fc'):
            for param in model.fc.parameters():
                param.requires_grad = True
        elif hasattr(model, 'classifier'):
            for param in model.classifier.parameters():
                param.requires_grad = True


def main():
    """Demonstration of deep CNN architectures system"""
    
    print("=== Modern Computer Vision with PyTorch - Deep CNN Architectures ===\n")
    
    # Initialize architecture manager
    cnn_manager = DeepCNNArchitectures()
    
    # Create enhanced ResNet configuration
    resnet_config = ModelConfiguration(
        architecture_type=ArchitectureType.RESNET,
        model_name="Enhanced_ResNet50",
        input_shape=(3, 224, 224),
        num_classes=10,
        use_se_blocks=True,
        use_cbam=True,
        dropout_rate=0.1,
        learning_rate=0.001
    )
    
    # Create model
    resnet_id = cnn_manager.create_model(resnet_config)
    print(f"Created Enhanced ResNet: {resnet_id}")
    
    # Create Vision Transformer configuration
    vit_config = ModelConfiguration(
        architecture_type=ArchitectureType.VISION_TRANSFORMER,
        model_name="Simple_ViT",
        input_shape=(3, 224, 224),
        num_classes=10,
        dropout_rate=0.1,
        learning_rate=0.0001
    )
    
    # Create ViT model
    vit_id = cnn_manager.create_model(vit_config)
    print(f"Created Vision Transformer: {vit_id}")
    
    # Load pre-trained EfficientNet
    efficientnet_config = ModelConfiguration(
        architecture_type=ArchitectureType.EFFICIENTNET,
        model_name="EfficientNet_B0",
        num_classes=10,
        pretrained=True,
        freeze_backbone=False
    )
    
    try:
        efficientnet_id = cnn_manager.load_pretrained_model("efficientnet_b0", efficientnet_config)
        print(f"Loaded pre-trained EfficientNet: {efficientnet_id}")
    except Exception as e:
        print(f"Could not load EfficientNet: {e}")
        efficientnet_id = None
    
    # Analyze models
    sample_input = torch.randn(1, 3, 224, 224)
    
    resnet_analysis = cnn_manager.analyze_model(resnet_id, sample_input)
    print(f"\nEnhanced ResNet Analysis:")
    print(f"  Total parameters: {resnet_analysis.total_parameters:,}")
    print(f"  Trainable parameters: {resnet_analysis.trainable_parameters:,}")
    
    vit_analysis = cnn_manager.analyze_model(vit_id, sample_input)
    print(f"\nVision Transformer Analysis:")
    print(f"  Total parameters: {vit_analysis.total_parameters:,}")
    print(f"  Trainable parameters: {vit_analysis.trainable_parameters:,}")
    
    # Model registry status
    print(f"\nModel Registry:")
    print(f"  Total models: {len(cnn_manager.model_registry)}")
    for mid, config in cnn_manager.model_configs.items():
        print(f"  - {mid[:8]}...: {config.architecture_type.value}")
    
    print(f"\nDeep CNN Architectures system demonstration completed")


if __name__ == "__main__":
    import time
    main()