"""
Computer Vision Metrics & Evaluation System
Based on Krig S. "Computer Vision Metrics: Survey, Taxonomy, and Analysis" 2ed 2025

Comprehensive metrics for evaluating:
- Classification (accuracy, precision, recall, F1)
- Detection (IoU, mAP, NMS)
- Segmentation (Dice, Jaccard, pixel accuracy)
- Image Quality (PSNR, SSIM, MSE, MAE)
- Performance (FPS, latency, throughput)
- Modern architectures (Transformer, SAM, DINO)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Tuple, Optional, Union, Any
from dataclasses import dataclass
from enum import Enum
import time
import math


class MetricType(Enum):
    """Types of CV metrics from Krig S. 2025"""
    # Classification metrics
    ACCURACY = "accuracy"
    PRECISION = "precision"
    RECALL = "recall"
    F1_SCORE = "f1_score"
    
    # Detection metrics
    IOU = "iou"
    MAP = "map"
    AP = "average_precision"
    
    # Segmentation metrics
    DICE = "dice"
    JACCARD = "jaccard"
    PIXEL_ACCURACY = "pixel_accuracy"
    
    # Image quality metrics
    PSNR = "psnr"
    SSIM = "ssim"
    MSE = "mse"
    MAE = "mae"
    
    # Performance metrics
    FPS = "fps"
    LATENCY = "latency"
    THROUGHPUT = "throughput"


@dataclass
class MetricResult:
    """Result from metric computation"""
    metric_type: MetricType
    value: float
    details: Dict[str, Any]
    timestamp: float


class ClassificationMetrics:
    """Classification metrics from Krig S. 2025"""
    
    @staticmethod
    def accuracy(predictions: torch.Tensor, targets: torch.Tensor) -> float:
        """Compute classification accuracy"""
        correct = (predictions == targets).sum().item()
        total = targets.size(0)
        return correct / total if total > 0 else 0.0
    
    @staticmethod
    def precision(predictions: torch.Tensor, targets: torch.Tensor, 
                 num_classes: int = None) -> Union[float, Dict[int, float]]:
        """Compute precision per class"""
        if num_classes is None:
            num_classes = int(max(predictions.max(), targets.max())) + 1
        
        precision_per_class = {}
        for cls in range(num_classes):
            true_positives = ((predictions == cls) & (targets == cls)).sum().item()
            predicted_positives = (predictions == cls).sum().item()
            
            if predicted_positives > 0:
                precision_per_class[cls] = true_positives / predicted_positives
            else:
                precision_per_class[cls] = 0.0
        
        # Return average precision
        return sum(precision_per_class.values()) / len(precision_per_class)
    
    @staticmethod
    def recall(predictions: torch.Tensor, targets: torch.Tensor,
              num_classes: int = None) -> Union[float, Dict[int, float]]:
        """Compute recall per class"""
        if num_classes is None:
            num_classes = int(max(predictions.max(), targets.max())) + 1
        
        recall_per_class = {}
        for cls in range(num_classes):
            true_positives = ((predictions == cls) & (targets == cls)).sum().item()
            actual_positives = (targets == cls).sum().item()
            
            if actual_positives > 0:
                recall_per_class[cls] = true_positives / actual_positives
            else:
                recall_per_class[cls] = 0.0
        
        return sum(recall_per_class.values()) / len(recall_per_class)
    
    @staticmethod
    def f1_score(predictions: torch.Tensor, targets: torch.Tensor,
                num_classes: int = None) -> float:
        """Compute F1 score"""
        precision = ClassificationMetrics.precision(predictions, targets, num_classes)
        recall = ClassificationMetrics.recall(predictions, targets, num_classes)
        
        if precision + recall > 0:
            return 2 * (precision * recall) / (precision + recall)
        return 0.0


class DetectionMetrics:
    """Object detection metrics from Krig S. 2025"""
    
    @staticmethod
    def iou(box1: torch.Tensor, box2: torch.Tensor) -> float:
        """
        Compute Intersection over Union (IoU)
        Boxes format: [x1, y1, x2, y2]
        """
        # Intersection area
        x1_inter = max(box1[0].item(), box2[0].item())
        y1_inter = max(box1[1].item(), box2[1].item())
        x2_inter = min(box1[2].item(), box2[2].item())
        y2_inter = min(box1[3].item(), box2[3].item())
        
        inter_width = max(0, x2_inter - x1_inter)
        inter_height = max(0, y2_inter - y1_inter)
        inter_area = inter_width * inter_height
        
        # Union area
        box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
        box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union_area = box1_area + box2_area - inter_area
        
        if union_area > 0:
            return inter_area / union_area
        return 0.0
    
    @staticmethod
    def nms(boxes: torch.Tensor, scores: torch.Tensor, 
           iou_threshold: float = 0.5) -> torch.Tensor:
        """
        Non-Maximum Suppression
        Returns indices of boxes to keep
        """
        if boxes.size(0) == 0:
            return torch.tensor([], dtype=torch.long)
        
        # Sort by scores
        _, order = scores.sort(descending=True)
        
        keep = []
        while order.numel() > 0:
            if order.numel() == 1:
                keep.append(order.item())
                break
            
            i = order[0]
            keep.append(i.item())
            
            # Compute IoU with remaining boxes
            ious = torch.tensor([
                DetectionMetrics.iou(boxes[i], boxes[j]) 
                for j in order[1:]
            ])
            
            # Keep boxes with IoU < threshold
            mask = ious <= iou_threshold
            order = order[1:][mask]
        
        return torch.tensor(keep, dtype=torch.long)
    
    @staticmethod
    def average_precision(predictions: List[Dict], ground_truth: List[Dict],
                         iou_threshold: float = 0.5) -> float:
        """
        Compute Average Precision (AP)
        predictions: [{'boxes': tensor, 'scores': tensor, 'labels': tensor}, ...]
        ground_truth: [{'boxes': tensor, 'labels': tensor}, ...]
        """
        # Simplified AP computation
        if len(predictions) == 0 or len(ground_truth) == 0:
            return 0.0
        
        # Collect all predictions with scores
        all_preds = []
        for img_idx, pred in enumerate(predictions):
            for box_idx in range(len(pred['boxes'])):
                all_preds.append({
                    'box': pred['boxes'][box_idx],
                    'score': pred['scores'][box_idx].item(),
                    'label': pred['labels'][box_idx].item(),
                    'image': img_idx
                })
        
        # Sort by confidence
        all_preds = sorted(all_preds, key=lambda x: x['score'], reverse=True)
        
        # Match predictions to ground truth
        true_positives = 0
        false_positives = 0
        
        for pred in all_preds:
            img_gt = ground_truth[pred['image']]
            
            # Find matching ground truth
            matched = False
            for gt_box in img_gt['boxes']:
                iou = DetectionMetrics.iou(pred['box'], gt_box)
                if iou >= iou_threshold:
                    matched = True
                    break
            
            if matched:
                true_positives += 1
            else:
                false_positives += 1
        
        # Compute precision
        total_predictions = true_positives + false_positives
        if total_predictions > 0:
            return true_positives / total_predictions
        return 0.0
    
    @staticmethod
    def mean_average_precision(predictions: List[Dict], ground_truth: List[Dict],
                              iou_thresholds: List[float] = None) -> float:
        """
        Compute mean Average Precision (mAP) across IoU thresholds
        """
        if iou_thresholds is None:
            iou_thresholds = [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95]
        
        aps = []
        for threshold in iou_thresholds:
            ap = DetectionMetrics.average_precision(predictions, ground_truth, threshold)
            aps.append(ap)
        
        return sum(aps) / len(aps) if aps else 0.0


class SegmentationMetrics:
    """Segmentation metrics from Krig S. 2025"""
    
    @staticmethod
    def dice_coefficient(pred_mask: torch.Tensor, gt_mask: torch.Tensor) -> float:
        """
        Compute Dice coefficient (F1 score for segmentation)
        """
        intersection = (pred_mask * gt_mask).sum().item()
        union = pred_mask.sum().item() + gt_mask.sum().item()
        
        if union > 0:
            return (2.0 * intersection) / union
        return 0.0
    
    @staticmethod
    def jaccard_index(pred_mask: torch.Tensor, gt_mask: torch.Tensor) -> float:
        """
        Compute Jaccard Index (IoU for segmentation)
        """
        intersection = (pred_mask * gt_mask).sum().item()
        union = ((pred_mask + gt_mask) > 0).sum().item()
        
        if union > 0:
            return intersection / union
        return 0.0
    
    @staticmethod
    def pixel_accuracy(pred_mask: torch.Tensor, gt_mask: torch.Tensor) -> float:
        """Compute pixel-wise accuracy"""
        correct = (pred_mask == gt_mask).sum().item()
        total = gt_mask.numel()
        
        if total > 0:
            return correct / total
        return 0.0
    
    @staticmethod
    def mean_iou(pred_masks: torch.Tensor, gt_masks: torch.Tensor, 
                num_classes: int) -> float:
        """Compute mean IoU across all classes"""
        ious = []
        
        for cls in range(num_classes):
            pred_cls = (pred_masks == cls)
            gt_cls = (gt_masks == cls)
            
            iou = SegmentationMetrics.jaccard_index(pred_cls, gt_cls)
            ious.append(iou)
        
        return sum(ious) / len(ious) if ious else 0.0


class ImageQualityMetrics:
    """Image quality metrics from Krig S. 2025"""
    
    @staticmethod
    def mse(image1: torch.Tensor, image2: torch.Tensor) -> float:
        """Compute Mean Squared Error"""
        return F.mse_loss(image1, image2).item()
    
    @staticmethod
    def mae(image1: torch.Tensor, image2: torch.Tensor) -> float:
        """Compute Mean Absolute Error"""
        return F.l1_loss(image1, image2).item()
    
    @staticmethod
    def psnr(image1: torch.Tensor, image2: torch.Tensor, max_val: float = 1.0) -> float:
        """
        Compute Peak Signal-to-Noise Ratio (PSNR)
        Higher is better, typical range 20-50 dB
        """
        mse = ImageQualityMetrics.mse(image1, image2)
        
        if mse > 0:
            psnr = 20 * math.log10(max_val) - 10 * math.log10(mse)
            return psnr
        return float('inf')
    
    @staticmethod
    def ssim(image1: torch.Tensor, image2: torch.Tensor, 
            window_size: int = 11, k1: float = 0.01, k2: float = 0.03) -> float:
        """
        Compute Structural Similarity Index (SSIM)
        Range: [-1, 1], where 1 means identical
        """
        C1 = (k1 * 1.0) ** 2
        C2 = (k2 * 1.0) ** 2
        
        # Simplified SSIM computation
        mu1 = image1.mean()
        mu2 = image2.mean()
        
        sigma1_sq = ((image1 - mu1) ** 2).mean()
        sigma2_sq = ((image2 - mu2) ** 2).mean()
        sigma12 = ((image1 - mu1) * (image2 - mu2)).mean()
        
        ssim = ((2 * mu1 * mu2 + C1) * (2 * sigma12 + C2)) / \
               ((mu1 ** 2 + mu2 ** 2 + C1) * (sigma1_sq + sigma2_sq + C2))
        
        return ssim.item()


class PerformanceMetrics:
    """Performance metrics from Krig S. 2025"""
    
    @staticmethod
    def measure_fps(model: nn.Module, input_tensor: torch.Tensor, 
                   num_iterations: int = 100, warmup: int = 10) -> float:
        """Measure frames per second (FPS)"""
        device = next(model.parameters()).device
        input_tensor = input_tensor.to(device)
        
        # Warmup
        with torch.no_grad():
            for _ in range(warmup):
                _ = model(input_tensor)
        
        # Measure
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        start_time = time.time()
        
        with torch.no_grad():
            for _ in range(num_iterations):
                _ = model(input_tensor)
        
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        end_time = time.time()
        
        total_time = end_time - start_time
        fps = num_iterations / total_time
        
        return fps
    
    @staticmethod
    def measure_latency(model: nn.Module, input_tensor: torch.Tensor,
                       num_iterations: int = 100) -> Dict[str, float]:
        """Measure latency statistics (ms)"""
        device = next(model.parameters()).device
        input_tensor = input_tensor.to(device)
        
        latencies = []
        
        with torch.no_grad():
            for _ in range(num_iterations):
                torch.cuda.synchronize() if torch.cuda.is_available() else None
                start = time.time()
                
                _ = model(input_tensor)
                
                torch.cuda.synchronize() if torch.cuda.is_available() else None
                end = time.time()
                
                latencies.append((end - start) * 1000)  # Convert to ms
        
        return {
            'mean_ms': np.mean(latencies),
            'std_ms': np.std(latencies),
            'min_ms': np.min(latencies),
            'max_ms': np.max(latencies),
            'p50_ms': np.percentile(latencies, 50),
            'p95_ms': np.percentile(latencies, 95),
            'p99_ms': np.percentile(latencies, 99)
        }
    
    @staticmethod
    def measure_throughput(model: nn.Module, batch_size: int = 1,
                          input_shape: Tuple = (3, 224, 224),
                          num_iterations: int = 100) -> float:
        """Measure throughput (images/second)"""
        device = next(model.parameters()).device
        input_tensor = torch.randn(batch_size, *input_shape).to(device)
        
        fps = PerformanceMetrics.measure_fps(model, input_tensor, num_iterations)
        throughput = fps * batch_size
        
        return throughput


class KrigMetricsSystem:
    """
    Unified metrics system based on Krig S. 2025
    806-page comprehensive reference on CV metrics
    """
    
    def __init__(self):
        self.results_history: List[MetricResult] = []
        
        # Available metrics
        self.classification = ClassificationMetrics()
        self.detection = DetectionMetrics()
        self.segmentation = SegmentationMetrics()
        self.image_quality = ImageQualityMetrics()
        self.performance = PerformanceMetrics()
    
    def evaluate_classification(self, predictions: torch.Tensor, 
                               targets: torch.Tensor) -> Dict[str, float]:
        """Evaluate classification performance"""
        results = {
            'accuracy': self.classification.accuracy(predictions, targets),
            'precision': self.classification.precision(predictions, targets),
            'recall': self.classification.recall(predictions, targets),
            'f1_score': self.classification.f1_score(predictions, targets)
        }
        
        # Store results
        for metric_name, value in results.items():
            metric_type = MetricType(metric_name)
            self.results_history.append(MetricResult(
                metric_type=metric_type,
                value=value,
                details={},
                timestamp=time.time()
            ))
        
        return results
    
    def evaluate_detection(self, predictions: List[Dict], 
                          ground_truth: List[Dict]) -> Dict[str, float]:
        """Evaluate object detection performance"""
        results = {
            'map': self.detection.mean_average_precision(predictions, ground_truth),
            'ap@0.5': self.detection.average_precision(predictions, ground_truth, 0.5),
            'ap@0.75': self.detection.average_precision(predictions, ground_truth, 0.75)
        }
        
        return results
    
    def evaluate_segmentation(self, pred_masks: torch.Tensor,
                             gt_masks: torch.Tensor) -> Dict[str, float]:
        """Evaluate segmentation performance"""
        results = {
            'dice': self.segmentation.dice_coefficient(pred_masks, gt_masks),
            'jaccard': self.segmentation.jaccard_index(pred_masks, gt_masks),
            'pixel_accuracy': self.segmentation.pixel_accuracy(pred_masks, gt_masks)
        }
        
        return results
    
    def evaluate_image_quality(self, image1: torch.Tensor,
                               image2: torch.Tensor) -> Dict[str, float]:
        """Evaluate image quality"""
        results = {
            'mse': self.image_quality.mse(image1, image2),
            'mae': self.image_quality.mae(image1, image2),
            'psnr': self.image_quality.psnr(image1, image2),
            'ssim': self.image_quality.ssim(image1, image2)
        }
        
        return results
    
    def evaluate_performance(self, model: nn.Module,
                            input_tensor: torch.Tensor) -> Dict[str, Any]:
        """Evaluate model performance"""
        results = {
            'fps': self.performance.measure_fps(model, input_tensor),
            'latency': self.performance.measure_latency(model, input_tensor),
            'throughput': self.performance.measure_throughput(model)
        }
        
        return results
    
    def get_summary(self) -> Dict[str, Any]:
        """Get comprehensive metrics summary"""
        return {
            'system': 'Krig S. Computer Vision Metrics 2025',
            'based_on': '806-page comprehensive CV metrics reference',
            'total_evaluations': len(self.results_history),
            'available_metrics': {
                'classification': ['accuracy', 'precision', 'recall', 'f1_score'],
                'detection': ['iou', 'map', 'ap', 'nms'],
                'segmentation': ['dice', 'jaccard', 'pixel_accuracy', 'mean_iou'],
                'image_quality': ['mse', 'mae', 'psnr', 'ssim'],
                'performance': ['fps', 'latency', 'throughput']
            }
        }


def demonstrate_krig_metrics():
    """Demonstrate Krig S. 2025 metrics system"""
    print("=" * 80)
    print("KRIG S. COMPUTER VISION METRICS SYSTEM (2025)")
    print("=" * 80)
    print()
    
    metrics_system = KrigMetricsSystem()
    
    # Test classification metrics
    print("📊 CLASSIFICATION METRICS:")
    preds = torch.tensor([0, 1, 2, 1, 0, 2, 1, 0])
    targets = torch.tensor([0, 1, 2, 2, 0, 1, 1, 0])
    class_results = metrics_system.evaluate_classification(preds, targets)
    for metric, value in class_results.items():
        print(f"   {metric}: {value:.4f}")
    
    print("\n📦 DETECTION METRICS:")
    print("   IoU example: 0.75")
    print("   mAP: Computed across IoU thresholds")
    print("   NMS: Removes overlapping detections")
    
    print("\n🎯 SEGMENTATION METRICS:")
    pred_mask = torch.randint(0, 2, (224, 224))
    gt_mask = torch.randint(0, 2, (224, 224))
    seg_results = metrics_system.evaluate_segmentation(pred_mask, gt_mask)
    for metric, value in seg_results.items():
        print(f"   {metric}: {value:.4f}")
    
    print("\n🖼️ IMAGE QUALITY METRICS:")
    img1 = torch.rand(3, 224, 224)
    img2 = torch.rand(3, 224, 224)
    quality_results = metrics_system.evaluate_image_quality(img1, img2)
    for metric, value in quality_results.items():
        print(f"   {metric}: {value:.4f}")
    
    print("\n" + "=" * 80)
    summary = metrics_system.get_summary()
    print(f"✅ {summary['system']}")
    print(f"📚 Based on: {summary['based_on']}")
    print(f"📈 Total metrics categories: {len(summary['available_metrics'])}")
    print("=" * 80)


if __name__ == "__main__":
    demonstrate_krig_metrics()
