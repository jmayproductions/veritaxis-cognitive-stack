"""
Modern Computer Vision with PyTorch - Advanced Object Detection
State-of-the-art object detection models and real-time processing systems.

This module provides comprehensive object detection capabilities including:
- YOLO (You Only Look Once) family models (YOLOv3, YOLOv4, YOLOv5, YOLOv8)
- R-CNN family models (R-CNN, Fast R-CNN, Faster R-CNN, Mask R-CNN)
- Single Shot Detectors (SSD, RetinaNet, FCOS)
- Transformer-based detection (DETR, Deformable DETR)
- Real-time detection pipelines and optimization
- Multi-scale detection and feature pyramid networks
- Non-Maximum Suppression and post-processing techniques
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


class DetectionModel(Enum):
    """Types of object detection models"""
    YOLO_V3 = "yolo_v3"
    YOLO_V4 = "yolo_v4"
    YOLO_V5 = "yolo_v5"
    YOLO_V8 = "yolo_v8"
    FASTER_RCNN = "faster_rcnn"
    MASK_RCNN = "mask_rcnn"
    SSD = "ssd"
    RETINANET = "retinanet"
    FCOS = "fcos"
    DETR = "detr"
    DEFORMABLE_DETR = "deformable_detr"
    CENTERNET = "centernet"


class DetectionTask(Enum):
    """Object detection task types"""
    OBJECT_DETECTION = "object_detection"
    INSTANCE_SEGMENTATION = "instance_segmentation"
    KEYPOINT_DETECTION = "keypoint_detection"
    MULTI_OBJECT_TRACKING = "multi_object_tracking"
    REAL_TIME_DETECTION = "real_time_detection"
    SMALL_OBJECT_DETECTION = "small_object_detection"


class AnchorStrategy(Enum):
    """Anchor generation strategies"""
    SINGLE_SCALE = "single_scale"
    MULTI_SCALE = "multi_scale"
    ANCHOR_FREE = "anchor_free"
    ADAPTIVE_ANCHORS = "adaptive_anchors"


@dataclass
class BoundingBox:
    """Bounding box representation"""
    box_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Box coordinates (various formats)
    x1: float = 0.0  # Top-left x
    y1: float = 0.0  # Top-left y
    x2: float = 0.0  # Bottom-right x
    y2: float = 0.0  # Bottom-right y
    
    # Alternative format (center + dimensions)
    center_x: float = 0.0
    center_y: float = 0.0
    width: float = 0.0
    height: float = 0.0
    
    # Detection metadata
    class_id: int = 0
    class_name: str = ""
    confidence: float = 0.0
    
    # Additional attributes
    area: float = 0.0
    aspect_ratio: float = 0.0
    is_normalized: bool = False
    
    def to_xyxy(self) -> Tuple[float, float, float, float]:
        """Convert to (x1, y1, x2, y2) format"""
        return (self.x1, self.y1, self.x2, self.y2)
    
    def to_xywh(self) -> Tuple[float, float, float, float]:
        """Convert to (center_x, center_y, width, height) format"""
        return (self.center_x, self.center_y, self.width, self.height)
    
    def to_cxcywh(self) -> Tuple[float, float, float, float]:
        """Convert to center format"""
        cx = (self.x1 + self.x2) / 2.0
        cy = (self.y1 + self.y2) / 2.0
        w = self.x2 - self.x1
        h = self.y2 - self.y1
        return (cx, cy, w, h)


@dataclass
class DetectionResult:
    """Single detection result"""
    result_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Image information
    image_id: str = ""
    image_shape: Tuple[int, int, int] = (0, 0, 0)  # H, W, C
    
    # Detections
    bounding_boxes: List[BoundingBox] = field(default_factory=list)
    num_detections: int = 0
    
    # Performance metrics
    inference_time: float = 0.0
    preprocessing_time: float = 0.0
    postprocessing_time: float = 0.0
    total_time: float = 0.0
    
    # Detection statistics
    confidence_distribution: Dict[str, List[float]] = field(default_factory=dict)
    class_distribution: Dict[str, int] = field(default_factory=dict)
    size_distribution: Dict[str, List[float]] = field(default_factory=dict)
    
    # Additional metadata
    model_used: str = ""
    detection_threshold: float = 0.5
    nms_threshold: float = 0.5
    processing_notes: str = ""


@dataclass
class ModelConfiguration:
    """Object detection model configuration"""
    config_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Model details
    model_type: DetectionModel = DetectionModel.YOLO_V5
    model_name: str = ""
    input_size: Tuple[int, int] = (640, 640)  # Width, Height
    
    # Training parameters
    num_classes: int = 80  # COCO default
    class_names: List[str] = field(default_factory=list)
    pretrained: bool = True
    pretrained_path: Optional[str] = None
    
    # Detection parameters
    confidence_threshold: float = 0.5
    nms_threshold: float = 0.5
    max_detections: int = 100
    
    # Anchor configuration
    anchor_strategy: AnchorStrategy = AnchorStrategy.MULTI_SCALE
    anchor_sizes: List[Tuple[int, int]] = field(default_factory=list)
    aspect_ratios: List[float] = field(default_factory=list)
    
    # Optimization settings
    use_fp16: bool = False
    batch_size: int = 1
    device: str = "cuda"
    
    # Post-processing
    use_nms: bool = True
    use_soft_nms: bool = False
    use_class_agnostic_nms: bool = False


class YOLOHead(nn.Module):
    """
    YOLO detection head for multi-scale detection
    """
    
    def __init__(self, num_classes: int, anchors_per_scale: int = 3):
        super(YOLOHead, self).__init__()
        
        self.num_classes = num_classes
        self.anchors_per_scale = anchors_per_scale
        
        # Output: (batch, anchors_per_scale * (5 + num_classes), height, width)
        # 5 = (x, y, w, h, objectness)
        self.output_size = anchors_per_scale * (5 + num_classes)
        
    def forward(self, x, anchors):
        batch_size = x.size(0)
        grid_h, grid_w = x.size(2), x.size(3)
        
        # Reshape predictions
        prediction = x.view(batch_size, self.anchors_per_scale, 
                          self.output_size // self.anchors_per_scale, 
                          grid_h, grid_w)
        prediction = prediction.permute(0, 1, 3, 4, 2).contiguous()
        
        # Extract components
        xy = torch.sigmoid(prediction[..., 0:2])
        wh = prediction[..., 2:4]
        objectness = torch.sigmoid(prediction[..., 4:5])
        class_probs = torch.sigmoid(prediction[..., 5:])
        
        # Create grid
        grid_x = torch.arange(grid_w).repeat(grid_h, 1).view([1, 1, grid_h, grid_w]).float()
        grid_y = torch.arange(grid_h).repeat(grid_w, 1).t().view([1, 1, grid_h, grid_w]).float()
        
        if x.is_cuda:
            grid_x = grid_x.cuda()
            grid_y = grid_y.cuda()
            
        # Calculate predictions
        pred_boxes = torch.zeros_like(prediction[..., :4])
        pred_boxes[..., 0] = (xy[..., 0] + grid_x) / grid_w  # Center x
        pred_boxes[..., 1] = (xy[..., 1] + grid_y) / grid_h  # Center y
        pred_boxes[..., 2] = torch.exp(wh[..., 0]) * anchors[:, 0:1].view([1, -1, 1, 1]) / 416  # Width
        pred_boxes[..., 3] = torch.exp(wh[..., 1]) * anchors[:, 1:2].view([1, -1, 1, 1]) / 416  # Height
        
        return pred_boxes, objectness, class_probs


class YOLOv5Backbone(nn.Module):
    """
    YOLOv5 backbone network
    """
    
    def __init__(self, width_multiple: float = 1.0, depth_multiple: float = 1.0):
        super(YOLOv5Backbone, self).__init__()
        
        # Focus layer
        self.focus = self._make_focus_layer(3, int(64 * width_multiple))
        
        # CSP layers
        self.csp1 = self._make_csp_layer(int(64 * width_multiple), int(128 * width_multiple), 
                                        int(3 * depth_multiple))
        self.csp2 = self._make_csp_layer(int(128 * width_multiple), int(256 * width_multiple), 
                                        int(9 * depth_multiple))
        self.csp3 = self._make_csp_layer(int(256 * width_multiple), int(512 * width_multiple), 
                                        int(9 * depth_multiple))
        self.csp4 = self._make_csp_layer(int(512 * width_multiple), int(1024 * width_multiple), 
                                        int(3 * depth_multiple))
        
        # SPP (Spatial Pyramid Pooling)
        self.spp = self._make_spp_layer(int(1024 * width_multiple))
        
    def _make_focus_layer(self, in_channels: int, out_channels: int):
        return nn.Sequential(
            nn.Conv2d(in_channels * 4, out_channels, 1, 1, 0, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.SiLU(inplace=True)
        )
    
    def _make_csp_layer(self, in_channels: int, out_channels: int, num_blocks: int):
        layers = []
        layers.append(nn.Conv2d(in_channels, out_channels, 3, 2, 1, bias=False))
        layers.append(nn.BatchNorm2d(out_channels))
        layers.append(nn.SiLU(inplace=True))
        
        # CSP block would go here (simplified)
        for _ in range(num_blocks):
            layers.append(self._make_bottleneck(out_channels, out_channels))
            
        return nn.Sequential(*layers)
    
    def _make_bottleneck(self, in_channels: int, out_channels: int):
        return nn.Sequential(
            nn.Conv2d(in_channels, out_channels // 2, 1, 1, 0, bias=False),
            nn.BatchNorm2d(out_channels // 2),
            nn.SiLU(inplace=True),
            nn.Conv2d(out_channels // 2, out_channels, 3, 1, 1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.SiLU(inplace=True)
        )
    
    def _make_spp_layer(self, channels: int):
        return nn.Sequential(
            nn.MaxPool2d(kernel_size=5, stride=1, padding=2),
            nn.MaxPool2d(kernel_size=9, stride=1, padding=4),
            nn.MaxPool2d(kernel_size=13, stride=1, padding=6)
        )
    
    def forward(self, x):
        # Focus layer (slice and concatenate)
        x = torch.cat([x[..., ::2, ::2], x[..., 1::2, ::2], 
                      x[..., ::2, 1::2], x[..., 1::2, 1::2]], 1)
        x = self.focus(x)
        
        # Backbone layers
        x1 = self.csp1(x)      # 1/4 scale
        x2 = self.csp2(x1)     # 1/8 scale
        x3 = self.csp3(x2)     # 1/16 scale
        x4 = self.csp4(x3)     # 1/32 scale
        
        # SPP
        x4 = self.spp(x4)
        
        return x2, x3, x4  # Multi-scale features


class FPN(nn.Module):
    """
    Feature Pyramid Network for multi-scale detection
    """
    
    def __init__(self, in_channels_list: List[int], out_channels: int = 256):
        super(FPN, self).__init__()
        
        self.in_channels_list = in_channels_list
        self.out_channels = out_channels
        
        # Lateral connections
        self.lateral_convs = nn.ModuleList()
        for in_channels in in_channels_list:
            self.lateral_convs.append(
                nn.Conv2d(in_channels, out_channels, 1, 1, 0)
            )
        
        # Output convolutions
        self.fpn_convs = nn.ModuleList()
        for _ in in_channels_list:
            self.fpn_convs.append(
                nn.Conv2d(out_channels, out_channels, 3, 1, 1)
            )
    
    def forward(self, inputs):
        # Build laterals
        laterals = []
        for i, lateral_conv in enumerate(self.lateral_convs):
            laterals.append(lateral_conv(inputs[i]))
        
        # Build top-down path
        for i in range(len(laterals) - 2, -1, -1):
            laterals[i] += F.interpolate(
                laterals[i + 1], 
                size=laterals[i].shape[-2:], 
                mode='nearest'
            )
        
        # Generate outputs
        outs = []
        for i, fpn_conv in enumerate(self.fpn_convs):
            outs.append(fpn_conv(laterals[i]))
        
        return outs


class DETRTransformer(nn.Module):
    """
    Simplified DETR (Detection Transformer) implementation
    """
    
    def __init__(self, d_model: int = 256, nhead: int = 8, 
                 num_encoder_layers: int = 6, num_decoder_layers: int = 6):
        super(DETRTransformer, self).__init__()
        
        self.d_model = d_model
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(d_model, nhead, 
                                                  dim_feedforward=2048,
                                                  dropout=0.1)
        self.encoder = nn.TransformerEncoder(encoder_layer, num_encoder_layers)
        
        # Transformer decoder
        decoder_layer = nn.TransformerDecoderLayer(d_model, nhead,
                                                  dim_feedforward=2048,
                                                  dropout=0.1)
        self.decoder = nn.TransformerDecoder(decoder_layer, num_decoder_layers)
        
        # Object queries
        self.num_queries = 100
        self.query_embed = nn.Embedding(self.num_queries, d_model)
        
    def forward(self, src, pos_embed):
        # Encoder
        memory = self.encoder(src + pos_embed)
        
        # Decoder
        query_embed = self.query_embed.weight.unsqueeze(1).repeat(1, src.shape[1], 1)
        tgt = torch.zeros_like(query_embed)
        hs = self.decoder(tgt, memory, 
                         query_pos=query_embed,
                         pos=pos_embed)
        
        return hs


class NonMaxSuppression:
    """
    Non-Maximum Suppression implementation with various algorithms
    """
    
    @staticmethod
    def standard_nms(boxes: torch.Tensor, scores: torch.Tensor, 
                    iou_threshold: float = 0.5) -> torch.Tensor:
        """
        Standard Non-Maximum Suppression
        
        Args:
            boxes: (N, 4) tensor in (x1, y1, x2, y2) format
            scores: (N,) tensor of confidence scores
            iou_threshold: IoU threshold for suppression
            
        Returns:
            torch.Tensor: Indices of kept boxes
        """
        return torchvision.ops.nms(boxes, scores, iou_threshold)
    
    @staticmethod
    def soft_nms(boxes: torch.Tensor, scores: torch.Tensor,
                iou_threshold: float = 0.5, sigma: float = 0.5,
                score_threshold: float = 0.001) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Soft Non-Maximum Suppression
        
        Args:
            boxes: (N, 4) tensor in (x1, y1, x2, y2) format
            scores: (N,) tensor of confidence scores
            iou_threshold: IoU threshold
            sigma: Gaussian sigma for score decay
            score_threshold: Minimum score threshold
            
        Returns:
            Tuple of (kept_indices, updated_scores)
        """
        # Convert to numpy for easier manipulation
        boxes_np = boxes.cpu().numpy()
        scores_np = scores.cpu().numpy()
        
        # Calculate areas
        areas = (boxes_np[:, 2] - boxes_np[:, 0]) * (boxes_np[:, 3] - boxes_np[:, 1])
        
        # Sort by scores
        order = scores_np.argsort()[::-1]
        
        keep = []
        while order.size > 0:
            i = order[0]
            keep.append(i)
            
            if order.size == 1:
                break
                
            # Calculate IoU
            xx1 = np.maximum(boxes_np[i, 0], boxes_np[order[1:], 0])
            yy1 = np.maximum(boxes_np[i, 1], boxes_np[order[1:], 1])
            xx2 = np.minimum(boxes_np[i, 2], boxes_np[order[1:], 2])
            yy2 = np.minimum(boxes_np[i, 3], boxes_np[order[1:], 3])
            
            w = np.maximum(0.0, xx2 - xx1)
            h = np.maximum(0.0, yy2 - yy1)
            intersection = w * h
            
            iou = intersection / (areas[i] + areas[order[1:]] - intersection)
            
            # Soft suppression
            weight = np.exp(-(iou * iou) / sigma)
            scores_np[order[1:]] *= weight
            
            # Remove boxes below threshold
            order = order[1:][scores_np[order[1:]] >= score_threshold]
        
        return torch.tensor(keep, dtype=torch.long), torch.tensor(scores_np)
    
    @staticmethod
    def class_agnostic_nms(boxes: torch.Tensor, scores: torch.Tensor,
                          classes: torch.Tensor, iou_threshold: float = 0.5) -> torch.Tensor:
        """
        Class-agnostic Non-Maximum Suppression
        """
        # Apply NMS across all classes
        return NonMaxSuppression.standard_nms(boxes, scores, iou_threshold)
    
    @staticmethod
    def per_class_nms(boxes: torch.Tensor, scores: torch.Tensor,
                     classes: torch.Tensor, iou_threshold: float = 0.5) -> torch.Tensor:
        """
        Per-class Non-Maximum Suppression
        """
        keep_indices = []
        unique_classes = torch.unique(classes)
        
        for cls in unique_classes:
            cls_mask = classes == cls
            cls_boxes = boxes[cls_mask]
            cls_scores = scores[cls_mask]
            
            if len(cls_boxes) > 0:
                cls_keep = NonMaxSuppression.standard_nms(cls_boxes, cls_scores, iou_threshold)
                # Convert back to original indices
                original_indices = torch.nonzero(cls_mask).squeeze(1)
                keep_indices.extend(original_indices[cls_keep].tolist())
        
        return torch.tensor(keep_indices, dtype=torch.long)


class AdvancedObjectDetector:
    """
    Advanced object detection system with multiple model support
    """
    
    def __init__(self):
        self.detector_name = "AdvancedObjectDetector"
        self.version = "1.0.0"
        
        # Model registry
        self.models: Dict[str, nn.Module] = {}
        self.model_configs: Dict[str, ModelConfiguration] = {}
        
        # Detection results storage
        self.detection_results: Dict[str, List[DetectionResult]] = {}
        
        # Performance tracking
        self.performance_metrics: Dict[str, Dict[str, float]] = {}
        
        # Device management
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Class names (COCO dataset default)
        self.coco_classes = [
            'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck',
            'boat', 'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench',
            'bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra',
            'giraffe', 'backpack', 'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee',
            'skis', 'snowboard', 'sports ball', 'kite', 'baseball bat', 'baseball glove',
            'skateboard', 'surfboard', 'tennis racket', 'bottle', 'wine glass', 'cup',
            'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple', 'sandwich', 'orange',
            'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake', 'chair', 'couch',
            'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop', 'mouse',
            'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
            'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier',
            'toothbrush'
        ]
        
        # Initialize model factories
        self.model_factories = {
            DetectionModel.YOLO_V5: self._create_yolo_v5,
            DetectionModel.FASTER_RCNN: self._create_faster_rcnn,
            DetectionModel.SSD: self._create_ssd,
            DetectionModel.DETR: self._create_detr
        }
    
    def load_model(self, config: ModelConfiguration) -> str:
        """
        Load a detection model
        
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
        self.detection_results[model_id] = []
        
        return model_id
    
    def detect_objects(self, model_id: str, image: Union[np.ndarray, torch.Tensor],
                      return_features: bool = False) -> DetectionResult:
        """
        Perform object detection on an image
        
        Args:
            model_id: Model to use for detection
            image: Input image
            return_features: Whether to return intermediate features
            
        Returns:
            DetectionResult: Detection results
        """
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
            
        model = self.models[model_id]
        config = self.model_configs[model_id]
        
        # Create result object
        result = DetectionResult(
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
        
        # Post-process predictions
        postprocess_start = time.time()
        detections = self._postprocess_predictions(predictions, config, orig_shape)
        result.postprocessing_time = time.time() - postprocess_start
        
        # Convert to BoundingBox objects
        result.bounding_boxes = self._convert_to_bounding_boxes(detections, config)
        result.num_detections = len(result.bounding_boxes)
        
        # Calculate statistics
        result = self._calculate_detection_statistics(result)
        
        result.total_time = time.time() - start_time
        
        # Store result
        self.detection_results[model_id].append(result)
        
        return result
    
    def detect_batch(self, model_id: str, images: List[Union[np.ndarray, torch.Tensor]]) -> List[DetectionResult]:
        """
        Perform batch object detection
        
        Args:
            model_id: Model to use
            images: List of input images
            
        Returns:
            List[DetectionResult]: Batch detection results
        """
        results = []
        
        for image in images:
            result = self.detect_objects(model_id, image)
            results.append(result)
            
        return results
    
    def evaluate_model(self, model_id: str, test_dataset: DataLoader,
                      metrics: List[str] = None) -> Dict[str, float]:
        """
        Evaluate model performance on test dataset
        
        Args:
            model_id: Model to evaluate
            test_dataset: Test dataset
            metrics: List of metrics to compute
            
        Returns:
            Dict: Evaluation metrics
        """
        if metrics is None:
            metrics = ['mAP', 'mAP_50', 'precision', 'recall', 'f1_score']
            
        model = self.models[model_id]
        config = self.model_configs[model_id]
        
        # Initialize metric accumulators
        all_predictions = []
        all_targets = []
        
        model.eval()
        with torch.no_grad():
            for batch_idx, (images, targets) in enumerate(test_dataset):
                images = images.to(self.device)
                
                # Get predictions
                predictions = model(images)
                
                # Process predictions and targets
                batch_predictions = self._process_batch_predictions(predictions, config)
                batch_targets = self._process_batch_targets(targets)
                
                all_predictions.extend(batch_predictions)
                all_targets.extend(batch_targets)
        
        # Calculate metrics
        evaluation_results = self._calculate_evaluation_metrics(
            all_predictions, all_targets, metrics
        )
        
        # Store performance metrics
        self.performance_metrics[model_id] = evaluation_results
        
        return evaluation_results
    
    def benchmark_models(self, model_ids: List[str], test_images: List[np.ndarray]) -> Dict[str, Any]:
        """
        Benchmark multiple models for performance comparison
        
        Args:
            model_ids: List of model IDs to benchmark
            test_images: Test images for benchmarking
            
        Returns:
            Dict: Benchmark results
        """
        benchmark_results = {
            'models': {},
            'summary': {},
            'detailed_metrics': {}
        }
        
        for model_id in model_ids:
            if model_id not in self.models:
                continue
                
            config = self.model_configs[model_id]
            
            # Performance measurements
            total_time = 0.0
            total_detections = 0
            inference_times = []
            
            for image in test_images:
                result = self.detect_objects(model_id, image)
                total_time += result.total_time
                total_detections += result.num_detections
                inference_times.append(result.inference_time)
            
            # Calculate statistics
            avg_inference_time = np.mean(inference_times)
            fps = len(test_images) / total_time
            avg_detections_per_image = total_detections / len(test_images)
            
            benchmark_results['models'][model_id] = {
                'model_type': config.model_type.value,
                'average_inference_time': avg_inference_time,
                'fps': fps,
                'total_detections': total_detections,
                'avg_detections_per_image': avg_detections_per_image,
                'total_time': total_time
            }
        
        # Generate summary and rankings
        benchmark_results['summary'] = self._generate_benchmark_summary(benchmark_results['models'])
        
        return benchmark_results
    
    # Private helper methods
    def _create_yolo_v5(self, config: ModelConfiguration) -> nn.Module:
        """Create YOLOv5 model"""
        # Simplified YOLOv5 implementation
        backbone = YOLOv5Backbone()
        # Note: This would be a complete YOLOv5 implementation in practice
        return backbone
    
    def _create_faster_rcnn(self, config: ModelConfiguration) -> nn.Module:
        """Create Faster R-CNN model"""
        model = torchvision.models.detection.fasterrcnn_resnet50_fpn(
            pretrained=config.pretrained,
            num_classes=config.num_classes
        )
        return model
    
    def _create_ssd(self, config: ModelConfiguration) -> nn.Module:
        """Create SSD model"""
        # Use torchvision SSD implementation
        model = torchvision.models.detection.ssd300_vgg16(
            pretrained=config.pretrained,
            num_classes=config.num_classes
        )
        return model
    
    def _create_detr(self, config: ModelConfiguration) -> nn.Module:
        """Create DETR model"""
        # Simplified DETR implementation
        transformer = DETRTransformer()
        # Note: This would be a complete DETR implementation in practice
        return transformer
    
    def _load_pretrained_model(self, config: ModelConfiguration) -> nn.Module:
        """Load pre-trained model"""
        if config.model_type == DetectionModel.FASTER_RCNN:
            return torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
        elif config.model_type == DetectionModel.MASK_RCNN:
            return torchvision.models.detection.maskrcnn_resnet50_fpn(pretrained=True)
        elif config.model_type == DetectionModel.RETINANET:
            return torchvision.models.detection.retinanet_resnet50_fpn(pretrained=True)
        else:
            raise ValueError(f"No pre-trained model available for {config.model_type}")
    
    def _preprocess_image(self, image: Union[np.ndarray, torch.Tensor],
                         config: ModelConfiguration) -> Tuple[torch.Tensor, Tuple[int, int, int]]:
        """Preprocess image for detection"""
        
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
    
    def _postprocess_predictions(self, predictions: Any, config: ModelConfiguration,
                               orig_shape: Tuple[int, int, int]) -> List[Dict[str, Any]]:
        """Post-process model predictions"""
        
        # This would be model-specific post-processing
        # For now, return a simplified format
        detections = []
        
        if isinstance(predictions, dict):
            # Handle torchvision model outputs
            boxes = predictions.get('boxes', torch.empty(0, 4))
            scores = predictions.get('scores', torch.empty(0))
            labels = predictions.get('labels', torch.empty(0))
            
            # Filter by confidence threshold
            keep = scores >= config.confidence_threshold
            boxes = boxes[keep]
            scores = scores[keep]
            labels = labels[keep]
            
            # Apply NMS
            if config.use_nms and len(boxes) > 0:
                keep_indices = NonMaxSuppression.standard_nms(
                    boxes, scores, config.nms_threshold
                )
                boxes = boxes[keep_indices]
                scores = scores[keep_indices]
                labels = labels[keep_indices]
            
            # Convert to detection format
            for box, score, label in zip(boxes, scores, labels):
                detections.append({
                    'bbox': box.cpu().numpy(),
                    'score': score.item(),
                    'class_id': label.item(),
                    'class_name': self.coco_classes[label.item()] if label.item() < len(self.coco_classes) else f"class_{label.item()}"
                })
        
        return detections
    
    def _convert_to_bounding_boxes(self, detections: List[Dict[str, Any]],
                                  config: ModelConfiguration) -> List[BoundingBox]:
        """Convert detections to BoundingBox objects"""
        
        bounding_boxes = []
        
        for detection in detections:
            bbox = detection['bbox']
            
            # Create BoundingBox object
            box = BoundingBox(
                x1=float(bbox[0]),
                y1=float(bbox[1]),
                x2=float(bbox[2]),
                y2=float(bbox[3]),
                class_id=detection['class_id'],
                class_name=detection['class_name'],
                confidence=detection['score']
            )
            
            # Calculate additional properties
            box.width = box.x2 - box.x1
            box.height = box.y2 - box.y1
            box.center_x = (box.x1 + box.x2) / 2.0
            box.center_y = (box.y1 + box.y2) / 2.0
            box.area = box.width * box.height
            box.aspect_ratio = box.width / box.height if box.height > 0 else 0.0
            
            bounding_boxes.append(box)
        
        return bounding_boxes
    
    def _calculate_detection_statistics(self, result: DetectionResult) -> DetectionResult:
        """Calculate detection statistics"""
        
        if not result.bounding_boxes:
            return result
        
        # Class distribution
        for box in result.bounding_boxes:
            if box.class_name not in result.class_distribution:
                result.class_distribution[box.class_name] = 0
            result.class_distribution[box.class_name] += 1
            
            # Confidence distribution
            if box.class_name not in result.confidence_distribution:
                result.confidence_distribution[box.class_name] = []
            result.confidence_distribution[box.class_name].append(box.confidence)
            
            # Size distribution
            if box.class_name not in result.size_distribution:
                result.size_distribution[box.class_name] = []
            result.size_distribution[box.class_name].append(box.area)
        
        return result


def main():
    """Demonstration of advanced object detection system"""
    
    print("=== Modern Computer Vision with PyTorch - Advanced Object Detection ===\n")
    
    # Initialize detector
    detector = AdvancedObjectDetector()
    
    # Create Faster R-CNN configuration
    faster_rcnn_config = ModelConfiguration(
        model_type=DetectionModel.FASTER_RCNN,
        model_name="Faster_R-CNN_ResNet50",
        input_size=(800, 800),
        num_classes=91,  # COCO format
        confidence_threshold=0.7,
        nms_threshold=0.5,
        pretrained=True
    )
    
    # Load model
    try:
        model_id = detector.load_model(faster_rcnn_config)
        print(f"Loaded Faster R-CNN model: {model_id}")
    except Exception as e:
        print(f"Could not load Faster R-CNN: {e}")
        model_id = None
    
    if model_id:
        # Create test image
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Perform detection
        try:
            result = detector.detect_objects(model_id, test_image)
            
            print(f"\nDetection Results:")
            print(f"  Image shape: {result.image_shape}")
            print(f"  Number of detections: {result.num_detections}")
            print(f"  Inference time: {result.inference_time:.4f}s")
            print(f"  Total time: {result.total_time:.4f}s")
            
            if result.bounding_boxes:
                print(f"  Detected classes: {list(result.class_distribution.keys())}")
                
                for i, box in enumerate(result.bounding_boxes[:5]):  # Show first 5
                    print(f"    Detection {i+1}: {box.class_name} "
                          f"(confidence: {box.confidence:.3f}, "
                          f"bbox: [{box.x1:.1f}, {box.y1:.1f}, {box.x2:.1f}, {box.y2:.1f}])")
            
        except Exception as e:
            print(f"Detection failed: {e}")
    
    # Test NMS algorithms
    print(f"\nTesting NMS algorithms:")
    test_boxes = torch.tensor([[10, 10, 50, 50], [15, 15, 55, 55], [100, 100, 150, 150]])
    test_scores = torch.tensor([0.9, 0.8, 0.7])
    
    # Standard NMS
    keep_indices = NonMaxSuppression.standard_nms(test_boxes, test_scores, 0.5)
    print(f"  Standard NMS kept {len(keep_indices)} boxes: {keep_indices.tolist()}")
    
    # Soft NMS
    keep_indices, updated_scores = NonMaxSuppression.soft_nms(test_boxes, test_scores, 0.5)
    print(f"  Soft NMS kept {len(keep_indices)} boxes with updated scores")
    
    # Model registry status
    print(f"\nModel Registry:")
    print(f"  Total models loaded: {len(detector.models)}")
    for mid, config in detector.model_configs.items():
        print(f"  - {mid[:8]}...: {config.model_type.value}")
    
    print(f"\nAdvanced Object Detection system demonstration completed")


if __name__ == "__main__":
    main()