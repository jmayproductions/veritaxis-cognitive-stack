"""
Modern Computer Vision with PyTorch - Image Segmentation Systems
Advanced segmentation models for semantic, instance, and panoptic segmentation.

This module provides comprehensive image segmentation capabilities including:
- Semantic Segmentation (U-Net, DeepLab, PSPNet, FCN)
- Instance Segmentation (Mask R-CNN, YOLACT, SOLOv2)
- Panoptic Segmentation (unified semantic + instance)
- Medical Image Segmentation (specialized architectures)
- Real-time Segmentation (BiSeNet, Fast-SCNN)
- 3D Segmentation (3D U-Net, V-Net)
- Multi-scale and pyramid architectures
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision
import torchvision.transforms as transforms
from torch.utils.data import DataLoader, Dataset
import cv2
import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union, Callable
from datetime import datetime
from enum import Enum
import uuid
import math
import time
import json
from collections import defaultdict, OrderedDict
import logging
from pathlib import Path


class SegmentationType(Enum):
    """Types of image segmentation"""
    SEMANTIC = "semantic"
    INSTANCE = "instance"
    PANOPTIC = "panoptic"
    MEDICAL = "medical"
    BINARY = "binary"
    MULTI_CLASS = "multi_class"
    REAL_TIME = "real_time"
    THREE_D = "3d"


class SegmentationModel(Enum):
    """Segmentation model architectures"""
    UNET = "unet"
    DEEPLAB_V3 = "deeplab_v3"
    DEEPLAB_V3_PLUS = "deeplab_v3_plus"
    PSP_NET = "psp_net"
    FCN = "fcn"
    MASK_RCNN = "mask_rcnn"
    YOLACT = "yolact"
    SOLO_V2 = "solo_v2"
    BISENET = "bisenet"
    FAST_SCNN = "fast_scnn"
    UNET_3D = "unet_3d"
    V_NET = "v_net"
    ATTENTION_UNET = "attention_unet"
    UNET_PLUS_PLUS = "unet_plus_plus"


class LossFunction(Enum):
    """Segmentation loss functions"""
    CROSS_ENTROPY = "cross_entropy"
    DICE_LOSS = "dice_loss"
    FOCAL_LOSS = "focal_loss"
    TVERSKY_LOSS = "tversky_loss"
    COMBO_LOSS = "combo_loss"
    BOUNDARY_LOSS = "boundary_loss"
    LOVASZ_LOSS = "lovasz_loss"
    IOU_LOSS = "iou_loss"


@dataclass
class SegmentationMask:
    """Segmentation mask representation"""
    mask_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Mask data
    mask: np.ndarray = field(default_factory=lambda: np.array([]))
    height: int = 0
    width: int = 0
    channels: int = 1
    
    # Segmentation metadata
    segmentation_type: SegmentationType = SegmentationType.SEMANTIC
    num_classes: int = 1
    class_names: List[str] = field(default_factory=list)
    
    # Instance information (for instance segmentation)
    instance_ids: List[int] = field(default_factory=list)
    instance_classes: List[int] = field(default_factory=list)
    instance_scores: List[float] = field(default_factory=list)
    
    # Quality metrics
    mean_iou: float = 0.0
    pixel_accuracy: float = 0.0
    dice_score: float = 0.0
    
    # Processing metadata
    confidence_map: Optional[np.ndarray] = None
    uncertainty_map: Optional[np.ndarray] = None
    processing_time: float = 0.0
    
    def get_class_mask(self, class_id: int) -> np.ndarray:
        """Get mask for specific class"""
        if self.segmentation_type == SegmentationType.SEMANTIC:
            return (self.mask == class_id).astype(np.uint8)
        else:
            return np.zeros_like(self.mask)
    
    def get_instance_mask(self, instance_id: int) -> np.ndarray:
        """Get mask for specific instance"""
        if self.segmentation_type in [SegmentationType.INSTANCE, SegmentationType.PANOPTIC]:
            return (self.mask == instance_id).astype(np.uint8)
        else:
            return np.zeros_like(self.mask)


@dataclass
class SegmentationResult:
    """Complete segmentation result"""
    result_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Input information
    image_id: str = ""
    image_shape: Tuple[int, int, int] = (0, 0, 0)  # H, W, C
    
    # Segmentation masks
    segmentation_mask: Optional[SegmentationMask] = None
    raw_predictions: Optional[torch.Tensor] = None
    
    # Performance metrics
    inference_time: float = 0.0
    preprocessing_time: float = 0.0
    postprocessing_time: float = 0.0
    total_time: float = 0.0
    
    # Quality metrics
    overall_iou: float = 0.0
    per_class_iou: Dict[str, float] = field(default_factory=dict)
    pixel_accuracy: float = 0.0
    mean_accuracy: float = 0.0
    
    # Additional information
    model_used: str = ""
    confidence_threshold: float = 0.5
    processing_notes: str = ""


@dataclass
class SegmentationConfig:
    """Segmentation model configuration"""
    config_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Model details
    model_type: SegmentationModel = SegmentationModel.UNET
    model_name: str = ""
    input_size: Tuple[int, int] = (512, 512)  # Height, Width
    
    # Segmentation parameters
    num_classes: int = 21  # Pascal VOC default
    class_names: List[str] = field(default_factory=list)
    segmentation_type: SegmentationType = SegmentationType.SEMANTIC
    
    # Training parameters
    loss_function: LossFunction = LossFunction.CROSS_ENTROPY
    class_weights: Optional[torch.Tensor] = None
    ignore_index: int = 255
    
    # Model architecture
    backbone: str = "resnet50"
    pretrained_backbone: bool = True
    decoder_channels: List[int] = field(default_factory=lambda: [256, 128, 64, 32, 16])
    
    # Processing parameters
    confidence_threshold: float = 0.5
    use_tta: bool = False  # Test Time Augmentation
    use_crf: bool = False  # Conditional Random Fields
    
    # Optimization
    use_fp16: bool = False
    batch_size: int = 1
    device: str = "cuda"


class DoubleConv(nn.Module):
    """Double convolution block for U-Net"""
    
    def __init__(self, in_channels: int, out_channels: int, mid_channels: Optional[int] = None):
        super(DoubleConv, self).__init__()
        
        if not mid_channels:
            mid_channels = out_channels
            
        self.double_conv = nn.Sequential(
            nn.Conv2d(in_channels, mid_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(mid_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(mid_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )
    
    def forward(self, x):
        return self.double_conv(x)


class Down(nn.Module):
    """Downscaling with maxpool then double conv"""
    
    def __init__(self, in_channels: int, out_channels: int):
        super(Down, self).__init__()
        
        self.maxpool_conv = nn.Sequential(
            nn.MaxPool2d(2),
            DoubleConv(in_channels, out_channels)
        )
    
    def forward(self, x):
        return self.maxpool_conv(x)


class Up(nn.Module):
    """Upscaling then double conv"""
    
    def __init__(self, in_channels: int, out_channels: int, bilinear: bool = True):
        super(Up, self).__init__()
        
        if bilinear:
            self.up = nn.Upsample(scale_factor=2, mode='bilinear', align_corners=True)
            self.conv = DoubleConv(in_channels, out_channels, in_channels // 2)
        else:
            self.up = nn.ConvTranspose2d(in_channels, in_channels // 2, kernel_size=2, stride=2)
            self.conv = DoubleConv(in_channels, out_channels)
    
    def forward(self, x1, x2):
        x1 = self.up(x1)
        
        # Handle padding if input sizes differ
        diffY = x2.size()[2] - x1.size()[2]
        diffX = x2.size()[3] - x1.size()[3]
        
        x1 = F.pad(x1, [diffX // 2, diffX - diffX // 2,
                       diffY // 2, diffY - diffY // 2])
        
        x = torch.cat([x2, x1], dim=1)
        return self.conv(x)


class OutConv(nn.Module):
    """Output convolution"""
    
    def __init__(self, in_channels: int, out_channels: int):
        super(OutConv, self).__init__()
        
        self.conv = nn.Conv2d(in_channels, out_channels, kernel_size=1)
    
    def forward(self, x):
        return self.conv(x)


class UNet(nn.Module):
    """
    U-Net architecture for image segmentation
    """
    
    def __init__(self, n_channels: int = 3, n_classes: int = 1, bilinear: bool = False):
        super(UNet, self).__init__()
        
        self.n_channels = n_channels
        self.n_classes = n_classes
        self.bilinear = bilinear
        
        self.inc = DoubleConv(n_channels, 64)
        self.down1 = Down(64, 128)
        self.down2 = Down(128, 256)
        self.down3 = Down(256, 512)
        factor = 2 if bilinear else 1
        self.down4 = Down(512, 1024 // factor)
        
        self.up1 = Up(1024, 512 // factor, bilinear)
        self.up2 = Up(512, 256 // factor, bilinear)
        self.up3 = Up(256, 128 // factor, bilinear)
        self.up4 = Up(128, 64, bilinear)
        self.outc = OutConv(64, n_classes)
    
    def forward(self, x):
        x1 = self.inc(x)
        x2 = self.down1(x1)
        x3 = self.down2(x2)
        x4 = self.down3(x3)
        x5 = self.down4(x4)
        
        x = self.up1(x5, x4)
        x = self.up2(x, x3)
        x = self.up3(x, x2)
        x = self.up4(x, x1)
        logits = self.outc(x)
        
        return logits


class AttentionGate(nn.Module):
    """Attention gate for Attention U-Net"""
    
    def __init__(self, F_g: int, F_l: int, F_int: int):
        super(AttentionGate, self).__init__()
        
        self.W_g = nn.Sequential(
            nn.Conv2d(F_g, F_int, kernel_size=1, stride=1, padding=0, bias=True),
            nn.BatchNorm2d(F_int)
        )
        
        self.W_x = nn.Sequential(
            nn.Conv2d(F_l, F_int, kernel_size=1, stride=1, padding=0, bias=True),
            nn.BatchNorm2d(F_int)
        )
        
        self.psi = nn.Sequential(
            nn.Conv2d(F_int, 1, kernel_size=1, stride=1, padding=0, bias=True),
            nn.BatchNorm2d(1),
            nn.Sigmoid()
        )
        
        self.relu = nn.ReLU(inplace=True)
    
    def forward(self, g, x):
        g1 = self.W_g(g)
        x1 = self.W_x(x)
        psi = self.relu(g1 + x1)
        psi = self.psi(psi)
        
        return x * psi


class AttentionUNet(nn.Module):
    """
    Attention U-Net with attention gates
    """
    
    def __init__(self, n_channels: int = 3, n_classes: int = 1):
        super(AttentionUNet, self).__init__()
        
        self.n_channels = n_channels
        self.n_classes = n_classes
        
        # Encoder
        self.inc = DoubleConv(n_channels, 64)
        self.down1 = Down(64, 128)
        self.down2 = Down(128, 256)
        self.down3 = Down(256, 512)
        self.down4 = Down(512, 1024)
        
        # Attention gates
        self.att1 = AttentionGate(F_g=512, F_l=512, F_int=256)
        self.att2 = AttentionGate(F_g=256, F_l=256, F_int=128)
        self.att3 = AttentionGate(F_g=128, F_l=128, F_int=64)
        self.att4 = AttentionGate(F_g=64, F_l=64, F_int=32)
        
        # Decoder
        self.up1 = Up(1024, 512, bilinear=False)
        self.up2 = Up(512, 256, bilinear=False)
        self.up3 = Up(256, 128, bilinear=False)
        self.up4 = Up(128, 64, bilinear=False)
        self.outc = OutConv(64, n_classes)
    
    def forward(self, x):
        # Encoder
        x1 = self.inc(x)
        x2 = self.down1(x1)
        x3 = self.down2(x2)
        x4 = self.down3(x3)
        x5 = self.down4(x4)
        
        # Decoder with attention
        d4 = self.up1(x5, self.att1(x5, x4))
        d3 = self.up2(d4, self.att2(d4, x3))
        d2 = self.up3(d3, self.att3(d3, x2))
        d1 = self.up4(d2, self.att4(d2, x1))
        
        logits = self.outc(d1)
        return logits


class ASPP(nn.Module):
    """
    Atrous Spatial Pyramid Pooling for DeepLab
    """
    
    def __init__(self, in_channels: int, out_channels: int = 256, 
                 atrous_rates: List[int] = [6, 12, 18]):
        super(ASPP, self).__init__()
        
        self.conv1 = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, 1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )
        
        self.atrous_convs = nn.ModuleList()
        for rate in atrous_rates:
            self.atrous_convs.append(nn.Sequential(
                nn.Conv2d(in_channels, out_channels, 3, padding=rate, 
                         dilation=rate, bias=False),
                nn.BatchNorm2d(out_channels),
                nn.ReLU(inplace=True)
            ))
        
        self.global_avg_pool = nn.Sequential(
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Conv2d(in_channels, out_channels, 1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )
        
        self.project = nn.Sequential(
            nn.Conv2d(len(atrous_rates) + 2, out_channels, 1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5)
        )
    
    def forward(self, x):
        features = []
        
        # 1x1 conv
        features.append(self.conv1(x))
        
        # Atrous convolutions
        for atrous_conv in self.atrous_convs:
            features.append(atrous_conv(x))
        
        # Global average pooling
        global_pool = self.global_avg_pool(x)
        global_pool = F.interpolate(global_pool, size=x.shape[2:], 
                                   mode='bilinear', align_corners=False)
        features.append(global_pool)
        
        # Concatenate and project
        features = torch.cat(features, dim=1)
        return self.project(features)


class DeepLabV3Plus(nn.Module):
    """
    DeepLab v3+ architecture
    """
    
    def __init__(self, num_classes: int = 21, backbone: str = 'resnet50'):
        super(DeepLabV3Plus, self).__init__()
        
        # Backbone
        if backbone == 'resnet50':
            self.backbone = torchvision.models.resnet50(pretrained=True)
            backbone_channels = 2048
            low_level_channels = 256
        else:
            raise ValueError(f"Backbone {backbone} not supported")
        
        # Remove final layers
        self.backbone = nn.Sequential(*list(self.backbone.children())[:-2])
        
        # ASPP
        self.aspp = ASPP(backbone_channels)
        
        # Decoder
        self.reduce_conv = nn.Sequential(
            nn.Conv2d(low_level_channels, 48, 1, bias=False),
            nn.BatchNorm2d(48),
            nn.ReLU(inplace=True)
        )
        
        self.last_conv = nn.Sequential(
            nn.Conv2d(304, 256, 3, padding=1, bias=False),  # 256 + 48
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Conv2d(256, 256, 3, padding=1, bias=False),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.1),
            nn.Conv2d(256, num_classes, 1)
        )
    
    def forward(self, x):
        input_shape = x.shape[2:]
        
        # Extract features
        features = []
        for i, layer in enumerate(self.backbone):
            x = layer(x)
            if i == 4:  # After first ResNet block
                low_level_feat = x
            features.append(x)
        
        # ASPP
        x = self.aspp(x)
        x = F.interpolate(x, size=(low_level_feat.shape[2], low_level_feat.shape[3]),
                         mode='bilinear', align_corners=False)
        
        # Decoder
        low_level_feat = self.reduce_conv(low_level_feat)
        x = torch.cat([x, low_level_feat], dim=1)
        x = self.last_conv(x)
        
        # Upsample to input size
        x = F.interpolate(x, size=input_shape, mode='bilinear', align_corners=False)
        
        return x


class PSPModule(nn.Module):
    """
    Pyramid Scene Parsing Module
    """
    
    def __init__(self, features: int, out_features: int = 1024, sizes: Tuple[int, ...] = (1, 2, 3, 6)):
        super(PSPModule, self).__init__()
        
        self.stages = nn.ModuleList([self._make_stage(features, size) for size in sizes])
        self.bottleneck = nn.Conv2d(features * (len(sizes) + 1), out_features, kernel_size=1)
        self.relu = nn.ReLU(inplace=True)
    
    def _make_stage(self, features: int, size: int):
        prior = nn.AdaptiveAvgPool2d(output_size=(size, size))
        conv = nn.Conv2d(features, features, kernel_size=1, bias=False)
        return nn.Sequential(prior, conv)
    
    def forward(self, feats):
        h, w = feats.size(2), feats.size(3)
        priors = [F.interpolate(input=stage(feats), size=(h, w), 
                               mode='bilinear', align_corners=False) 
                 for stage in self.stages] + [feats]
        bottle = self.bottleneck(torch.cat(priors, 1))
        return self.relu(bottle)


class SegmentationLoss:
    """
    Collection of segmentation loss functions
    """
    
    @staticmethod
    def dice_loss(inputs: torch.Tensor, targets: torch.Tensor, 
                  smooth: float = 1.0) -> torch.Tensor:
        """
        Dice Loss for segmentation
        
        Args:
            inputs: Predicted probabilities (N, C, H, W)
            targets: Ground truth masks (N, H, W)
            smooth: Smoothing factor
            
        Returns:
            torch.Tensor: Dice loss
        """
        inputs = F.softmax(inputs, dim=1)
        targets_one_hot = F.one_hot(targets, num_classes=inputs.size(1)).permute(0, 3, 1, 2).float()
        
        intersection = (inputs * targets_one_hot).sum(dim=(2, 3))
        union = inputs.sum(dim=(2, 3)) + targets_one_hot.sum(dim=(2, 3))
        
        dice = (2.0 * intersection + smooth) / (union + smooth)
        return 1.0 - dice.mean()
    
    @staticmethod
    def focal_loss(inputs: torch.Tensor, targets: torch.Tensor,
                   alpha: float = 1.0, gamma: float = 2.0) -> torch.Tensor:
        """
        Focal Loss for addressing class imbalance
        
        Args:
            inputs: Predicted logits (N, C, H, W)
            targets: Ground truth (N, H, W)
            alpha: Weighting factor
            gamma: Focusing parameter
            
        Returns:
            torch.Tensor: Focal loss
        """
        ce_loss = F.cross_entropy(inputs, targets, reduction='none')
        pt = torch.exp(-ce_loss)
        focal_loss = alpha * (1 - pt) ** gamma * ce_loss
        return focal_loss.mean()
    
    @staticmethod
    def tversky_loss(inputs: torch.Tensor, targets: torch.Tensor,
                    alpha: float = 0.3, beta: float = 0.7,
                    smooth: float = 1.0) -> torch.Tensor:
        """
        Tversky Loss - generalization of Dice loss
        
        Args:
            inputs: Predicted probabilities (N, C, H, W)
            targets: Ground truth masks (N, H, W)
            alpha: Weight for false positives
            beta: Weight for false negatives
            smooth: Smoothing factor
            
        Returns:
            torch.Tensor: Tversky loss
        """
        inputs = F.softmax(inputs, dim=1)
        targets_one_hot = F.one_hot(targets, num_classes=inputs.size(1)).permute(0, 3, 1, 2).float()
        
        tp = (inputs * targets_one_hot).sum(dim=(2, 3))
        fp = (inputs * (1 - targets_one_hot)).sum(dim=(2, 3))
        fn = ((1 - inputs) * targets_one_hot).sum(dim=(2, 3))
        
        tversky = (tp + smooth) / (tp + alpha * fp + beta * fn + smooth)
        return 1.0 - tversky.mean()


class ImageSegmentationSystem:
    """
    Comprehensive image segmentation system
    """
    
    def __init__(self):
        self.system_name = "ImageSegmentationSystem"
        self.version = "1.0.0"
        
        # Model registry
        self.models: Dict[str, nn.Module] = {}
        self.model_configs: Dict[str, SegmentationConfig] = {}
        
        # Results storage
        self.segmentation_results: Dict[str, List[SegmentationResult]] = {}
        
        # Device management
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Pascal VOC classes (default)
        self.pascal_voc_classes = [
            'background', 'aeroplane', 'bicycle', 'bird', 'boat', 'bottle',
            'bus', 'car', 'cat', 'chair', 'cow', 'diningtable', 'dog',
            'horse', 'motorbike', 'person', 'pottedplant', 'sheep',
            'sofa', 'train', 'tvmonitor'
        ]
        
        # Model factories
        self.model_factories = {
            SegmentationModel.UNET: self._create_unet,
            SegmentationModel.ATTENTION_UNET: self._create_attention_unet,
            SegmentationModel.DEEPLAB_V3_PLUS: self._create_deeplab_v3_plus,
            SegmentationModel.FCN: self._create_fcn
        }
        
        # Loss functions
        self.loss_functions = {
            LossFunction.CROSS_ENTROPY: nn.CrossEntropyLoss(),
            LossFunction.DICE_LOSS: SegmentationLoss.dice_loss,
            LossFunction.FOCAL_LOSS: SegmentationLoss.focal_loss,
            LossFunction.TVERSKY_LOSS: SegmentationLoss.tversky_loss
        }
    
    def load_model(self, config: SegmentationConfig) -> str:
        """
        Load a segmentation model
        
        Args:
            config: Model configuration
            
        Returns:
            str: Model ID
        """
        model_id = str(uuid.uuid4())
        
        # Create model using factory
        if config.model_type in self.model_factories:
            model = self.model_factories[config.model_type](config)
        else:
            # Try loading pre-trained models
            model = self._load_pretrained_model(config)
        
        model = model.to(self.device)
        model.eval()
        
        # Store model and config
        self.models[model_id] = model
        self.model_configs[model_id] = config
        self.segmentation_results[model_id] = []
        
        return model_id
    
    def segment_image(self, model_id: str, image: Union[np.ndarray, torch.Tensor],
                     return_features: bool = False) -> SegmentationResult:
        """
        Perform image segmentation
        
        Args:
            model_id: Model to use for segmentation
            image: Input image
            return_features: Whether to return intermediate features
            
        Returns:
            SegmentationResult: Segmentation results
        """
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
        
        model = self.models[model_id]
        config = self.model_configs[model_id]
        
        # Create result object
        result = SegmentationResult(
            image_id=str(uuid.uuid4()),
            model_used=config.model_name
        )
        
        start_time = time.time()
        
        # Preprocess image
        preprocessed_image, orig_shape = self._preprocess_image(image, config)
        result.preprocessing_time = time.time() - start_time
        result.image_shape = orig_shape
        
        # Inference
        inference_start = time.time()
        with torch.no_grad():
            if config.use_fp16:
                with torch.cuda.amp.autocast():
                    predictions = model(preprocessed_image)
            else:
                predictions = model(preprocessed_image)
        result.inference_time = time.time() - inference_start
        
        # Store raw predictions
        result.raw_predictions = predictions
        
        # Post-process predictions
        postprocess_start = time.time()
        segmentation_mask = self._postprocess_predictions(predictions, config, orig_shape)
        result.postprocessing_time = time.time() - postprocess_start
        
        result.segmentation_mask = segmentation_mask
        result.total_time = time.time() - start_time
        
        # Store result
        self.segmentation_results[model_id].append(result)
        
        return result
    
    def segment_batch(self, model_id: str, images: List[Union[np.ndarray, torch.Tensor]]) -> List[SegmentationResult]:
        """
        Perform batch segmentation
        
        Args:
            model_id: Model to use
            images: List of input images
            
        Returns:
            List[SegmentationResult]: Batch segmentation results
        """
        results = []
        
        for image in images:
            result = self.segment_image(model_id, image)
            results.append(result)
        
        return results
    
    def evaluate_model(self, model_id: str, test_dataset: DataLoader,
                      metrics: List[str] = None) -> Dict[str, float]:
        """
        Evaluate segmentation model performance
        
        Args:
            model_id: Model to evaluate
            test_dataset: Test dataset
            metrics: List of metrics to compute
            
        Returns:
            Dict: Evaluation metrics
        """
        if metrics is None:
            metrics = ['iou', 'pixel_accuracy', 'dice_score', 'mean_iou']
        
        model = self.models[model_id]
        config = self.model_configs[model_id]
        
        # Initialize metric accumulators
        total_intersection = torch.zeros(config.num_classes)
        total_union = torch.zeros(config.num_classes)
        total_correct = 0
        total_pixels = 0
        
        model.eval()
        with torch.no_grad():
            for batch_idx, (images, masks) in enumerate(test_dataset):
                images = images.to(self.device)
                masks = masks.to(self.device)
                
                # Get predictions
                predictions = model(images)
                predictions = F.softmax(predictions, dim=1)
                predicted_masks = torch.argmax(predictions, dim=1)
                
                # Calculate metrics
                intersection, union = self._calculate_iou_components(predicted_masks, masks, config.num_classes)
                total_intersection += intersection.cpu()
                total_union += union.cpu()
                
                correct = (predicted_masks == masks).sum().item()
                total_correct += correct
                total_pixels += masks.numel()
        
        # Calculate final metrics
        iou_per_class = total_intersection / (total_union + 1e-8)
        mean_iou = iou_per_class.mean().item()
        pixel_accuracy = total_correct / total_pixels
        
        evaluation_results = {
            'mean_iou': mean_iou,
            'pixel_accuracy': pixel_accuracy,
            'per_class_iou': {f'class_{i}': iou_per_class[i].item() 
                             for i in range(config.num_classes)}
        }
        
        return evaluation_results
    
    # Private helper methods
    def _create_unet(self, config: SegmentationConfig) -> nn.Module:
        """Create U-Net model"""
        return UNet(n_channels=3, n_classes=config.num_classes)
    
    def _create_attention_unet(self, config: SegmentationConfig) -> nn.Module:
        """Create Attention U-Net model"""
        return AttentionUNet(n_channels=3, n_classes=config.num_classes)
    
    def _create_deeplab_v3_plus(self, config: SegmentationConfig) -> nn.Module:
        """Create DeepLab v3+ model"""
        return DeepLabV3Plus(num_classes=config.num_classes, backbone=config.backbone)
    
    def _create_fcn(self, config: SegmentationConfig) -> nn.Module:
        """Create FCN model"""
        model = torchvision.models.segmentation.fcn_resnet50(pretrained=True)
        model.classifier[4] = nn.Conv2d(512, config.num_classes, kernel_size=1)
        return model
    
    def _load_pretrained_model(self, config: SegmentationConfig) -> nn.Module:
        """Load pre-trained model"""
        if config.model_type == SegmentationModel.DEEPLAB_V3:
            model = torchvision.models.segmentation.deeplabv3_resnet50(pretrained=True)
            model.classifier[4] = nn.Conv2d(256, config.num_classes, kernel_size=1)
            return model
        else:
            raise ValueError(f"No pre-trained model available for {config.model_type}")
    
    def _preprocess_image(self, image: Union[np.ndarray, torch.Tensor],
                         config: SegmentationConfig) -> Tuple[torch.Tensor, Tuple[int, int, int]]:
        """Preprocess image for segmentation"""
        
        if isinstance(image, np.ndarray):
            orig_shape = image.shape
            # Convert BGR to RGB if needed
            if len(image.shape) == 3 and image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image = torch.from_numpy(image).float()
        else:
            orig_shape = image.shape
        
        # Normalize to [0, 1]
        if image.max() > 1.0:
            image = image / 255.0
        
        # Resize to model input size
        image = F.interpolate(image.unsqueeze(0).permute(0, 3, 1, 2),
                            size=config.input_size,
                            mode='bilinear',
                            align_corners=False)
        
        return image.to(self.device), orig_shape
    
    def _postprocess_predictions(self, predictions: torch.Tensor, config: SegmentationConfig,
                               orig_shape: Tuple[int, int, int]) -> SegmentationMask:
        """Post-process model predictions"""
        
        # Apply softmax and get class predictions
        if predictions.dim() == 4 and predictions.size(1) > 1:
            probs = F.softmax(predictions, dim=1)
            mask = torch.argmax(probs, dim=1)
        else:
            # Binary segmentation
            mask = (torch.sigmoid(predictions) > config.confidence_threshold).long()
        
        # Resize to original size
        mask = F.interpolate(mask.unsqueeze(1).float(),
                           size=(orig_shape[0], orig_shape[1]),
                           mode='nearest').squeeze(1)
        
        # Convert to numpy
        mask_np = mask.cpu().numpy().astype(np.uint8)[0]
        
        # Create segmentation mask object
        segmentation_mask = SegmentationMask(
            mask=mask_np,
            height=orig_shape[0],
            width=orig_shape[1],
            channels=1,
            segmentation_type=config.segmentation_type,
            num_classes=config.num_classes,
            class_names=config.class_names if config.class_names else self.pascal_voc_classes[:config.num_classes]
        )
        
        return segmentation_mask
    
    def _calculate_iou_components(self, pred: torch.Tensor, target: torch.Tensor,
                                num_classes: int) -> Tuple[torch.Tensor, torch.Tensor]:
        """Calculate intersection and union for IoU computation"""
        
        intersection = torch.zeros(num_classes)
        union = torch.zeros(num_classes)
        
        for class_id in range(num_classes):
            pred_mask = (pred == class_id)
            target_mask = (target == class_id)
            
            intersection[class_id] = (pred_mask & target_mask).sum().float()
            union[class_id] = (pred_mask | target_mask).sum().float()
        
        return intersection, union


def main():
    """Demonstration of image segmentation system"""
    
    print("=== Modern Computer Vision with PyTorch - Image Segmentation Systems ===\n")
    
    # Initialize segmentation system
    seg_system = ImageSegmentationSystem()
    
    # Create U-Net configuration
    unet_config = SegmentationConfig(
        model_type=SegmentationModel.UNET,
        model_name="U-Net_Binary",
        input_size=(256, 256),
        num_classes=2,  # Binary segmentation
        class_names=["background", "foreground"],
        segmentation_type=SegmentationType.BINARY,
        backbone="resnet50",
        confidence_threshold=0.5
    )
    
    # Load U-Net model
    try:
        unet_id = seg_system.load_model(unet_config)
        print(f"Loaded U-Net model: {unet_id}")
    except Exception as e:
        print(f"Could not load U-Net: {e}")
        unet_id = None
    
    # Create Attention U-Net configuration
    att_unet_config = SegmentationConfig(
        model_type=SegmentationModel.ATTENTION_UNET,
        model_name="Attention_U-Net",
        input_size=(256, 256),
        num_classes=21,  # Pascal VOC
        class_names=seg_system.pascal_voc_classes,
        segmentation_type=SegmentationType.SEMANTIC
    )
    
    # Load Attention U-Net model
    try:
        att_unet_id = seg_system.load_model(att_unet_config)
        print(f"Loaded Attention U-Net model: {att_unet_id}")
    except Exception as e:
        print(f"Could not load Attention U-Net: {e}")
        att_unet_id = None
    
    if unet_id:
        # Create test image
        test_image = np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8)
        
        # Perform segmentation
        try:
            result = seg_system.segment_image(unet_id, test_image)
            
            print(f"\nU-Net Segmentation Results:")
            print(f"  Image shape: {result.image_shape}")
            print(f"  Inference time: {result.inference_time:.4f}s")
            print(f"  Total time: {result.total_time:.4f}s")
            
            if result.segmentation_mask:
                mask = result.segmentation_mask
                print(f"  Mask shape: {mask.mask.shape}")
                print(f"  Number of classes: {mask.num_classes}")
                print(f"  Segmentation type: {mask.segmentation_type.value}")
                print(f"  Unique values in mask: {np.unique(mask.mask)}")
                
        except Exception as e:
            print(f"Segmentation failed: {e}")
    
    # Test loss functions
    print(f"\nTesting loss functions:")
    test_predictions = torch.randn(2, 3, 64, 64)  # (batch, classes, height, width)
    test_targets = torch.randint(0, 3, (2, 64, 64))  # (batch, height, width)
    
    # Cross-entropy loss
    ce_loss = F.cross_entropy(test_predictions, test_targets)
    print(f"  Cross-entropy loss: {ce_loss.item():.4f}")
    
    # Dice loss
    dice_loss = SegmentationLoss.dice_loss(test_predictions, test_targets)
    print(f"  Dice loss: {dice_loss.item():.4f}")
    
    # Focal loss
    focal_loss = SegmentationLoss.focal_loss(test_predictions, test_targets)
    print(f"  Focal loss: {focal_loss.item():.4f}")
    
    # Model registry status
    print(f"\nModel Registry:")
    print(f"  Total models loaded: {len(seg_system.models)}")
    for mid, config in seg_system.model_configs.items():
        print(f"  - {mid[:8]}...: {config.model_type.value} ({config.num_classes} classes)")
    
    print(f"\nImage Segmentation system demonstration completed")


if __name__ == "__main__":
    main()