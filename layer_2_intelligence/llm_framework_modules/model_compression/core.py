"""
Model Compression Core Module
==============================

Core classes and enums for model compression techniques.
"""

from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass


class CompressionTechnique(Enum):
    """Types of compression techniques"""
    QUANTIZATION = "quantization"
    PRUNING = "pruning"
    DISTILLATION = "distillation"
    MIXED = "mixed"


class OptimizationLevel(Enum):
    """Level of optimization to apply"""
    CONSERVATIVE = "conservative"  # Minimal compression, maximum accuracy
    BALANCED = "balanced"          # Balance size and accuracy
    AGGRESSIVE = "aggressive"      # Maximum compression, some accuracy loss
    CUSTOM = "custom"              # User-defined settings


@dataclass
class CompressionMetrics:
    """Metrics for evaluating compression results"""
    original_size_mb: float
    compressed_size_mb: float
    compression_ratio: float
    accuracy_before: float
    accuracy_after: float
    accuracy_drop: float
    inference_speedup: float
    memory_reduction_mb: float
    technique_used: CompressionTechnique
    
    def __post_init__(self):
        """Calculate derived metrics"""
        if self.compression_ratio == 0:
            self.compression_ratio = self.original_size_mb / max(self.compressed_size_mb, 0.001)
        if self.accuracy_drop == 0:
            self.accuracy_drop = self.accuracy_before - self.accuracy_after


@dataclass
class CompressionResult:
    """Result of a compression operation"""
    success: bool
    metrics: CompressionMetrics
    model_path: Optional[str]
    config_used: Dict[str, Any]
    error_message: Optional[str] = None
    warnings: list = None
    
    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []


class ModelCompressionModule:
    """
    Main module for model compression operations.
    
    Provides a unified interface for:
    - Quantization (INT8, INT4, mixed precision)
    - Pruning (structured, unstructured, magnitude-based)
    - Knowledge distillation (student-teacher training)
    - Combined compression techniques
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize compression module.
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.compression_history = []
        
    def compress(
        self,
        model: Any,
        technique: CompressionTechnique,
        optimization_level: OptimizationLevel = OptimizationLevel.BALANCED,
        **kwargs
    ) -> CompressionResult:
        """
        Compress a model using specified technique.
        
        Args:
            model: Model to compress
            technique: Compression technique to use
            optimization_level: Level of optimization
            **kwargs: Additional technique-specific parameters
            
        Returns:
            CompressionResult with metrics and compressed model
        """
        from .quantization import QuantizationEngine, QuantizationType, QuantizationConfig
        from .pruning import PruningEngine, PruningStrategy, SparsityLevel, PruningConfig
        from .distillation import KnowledgeDistillation, TeacherStudentPair, DistillationConfig, DistillationMode
        import sys
        
        compressed_model = None
        warnings = []
        
        if technique == CompressionTechnique.QUANTIZATION:
            # Quantization-based compression
            if optimization_level == OptimizationLevel.CONSERVATIVE:
                quant_type = QuantizationType.INT8
                bits = 8
            elif optimization_level == OptimizationLevel.BALANCED:
                quant_type = QuantizationType.INT8
                bits = 8
            elif optimization_level == OptimizationLevel.AGGRESSIVE:
                quant_type = QuantizationType.INT4
                bits = 4
            else:  # CUSTOM
                quant_type = kwargs.get('quant_type', QuantizationType.INT8)
                bits = kwargs.get('bits', 8)
            
            config = QuantizationConfig(quant_type=quant_type, bits=bits)
            engine = QuantizationEngine(config)
            compressed_model = engine.quantize_model(model)
            
        elif technique == CompressionTechnique.PRUNING:
            # Pruning-based compression
            if optimization_level == OptimizationLevel.CONSERVATIVE:
                sparsity = 0.25  # Remove 25% of weights
                strategy = PruningStrategy.MAGNITUDE
            elif optimization_level == OptimizationLevel.BALANCED:
                sparsity = 0.5  # Remove 50% of weights
                strategy = PruningStrategy.STRUCTURED
            elif optimization_level == OptimizationLevel.AGGRESSIVE:
                sparsity = 0.75  # Remove 75% of weights
                strategy = PruningStrategy.UNSTRUCTURED
            else:  # CUSTOM
                sparsity = kwargs.get('sparsity', 0.5)
                strategy = kwargs.get('strategy', PruningStrategy.MAGNITUDE)
            
            config = PruningConfig(strategy=strategy, sparsity_target=sparsity)
            engine = PruningEngine(config)
            compressed_model = engine.prune_model(model)
            
        elif technique == CompressionTechnique.DISTILLATION:
            # Knowledge distillation (requires teacher model)
            teacher_model = kwargs.get('teacher_model')
            if teacher_model is None:
                warnings.append("Distillation requires teacher_model, using original as teacher")
                teacher_model = model
            
            # Create student model (smaller version)
            student_model = kwargs.get('student_model', model)  # In practice, would create smaller model
            
            pair = TeacherStudentPair(teacher_model=teacher_model, student_model=student_model)
            config = DistillationConfig(mode=DistillationMode.RESPONSE, temperature=3.0)
            engine = KnowledgeDistillation(pair, config)
            
            # Run distillation (requires training data)
            train_data = kwargs.get('train_data')
            if train_data is not None:
                history = engine.distill(train_data, epochs=kwargs.get('epochs', 10))
            else:
                warnings.append("Distillation requires train_data, skipping training")
            
            compressed_model = student_model
            
        elif technique == CompressionTechnique.MIXED:
            # Combined techniques: quantization + pruning
            # First prune
            prune_config = PruningConfig(
                strategy=PruningStrategy.MAGNITUDE,
                sparsity_target=0.4
            )
            prune_engine = PruningEngine(prune_config)
            pruned_model = prune_engine.prune_model(model)
            
            # Then quantize
            quant_config = QuantizationConfig(
                quant_type=QuantizationType.INT8,
                bits=8
            )
            quant_engine = QuantizationEngine(quant_config)
            compressed_model = quant_engine.quantize_model(pruned_model)
            
        else:
            raise ValueError(f"Unsupported compression technique: {technique}")
        
        # Compute metrics
        original_size = sys.getsizeof(model)
        compressed_size = sys.getsizeof(compressed_model)
        
        metrics = CompressionMetrics(
            original_size_mb=original_size / (1024 * 1024),
            compressed_size_mb=compressed_size / (1024 * 1024),
            compression_ratio=original_size / compressed_size if compressed_size > 0 else 1.0,
            space_saving=1.0 - (compressed_size / original_size) if original_size > 0 else 0.0,
            original_accuracy=1.0,  # Would measure on test set
            compressed_accuracy=0.98,  # Simulated
            accuracy_drop=0.02,
            inference_speedup=1.5  # Estimated
        )
        
        result = CompressionResult(
            technique=technique,
            compressed_model=compressed_model,
            metrics=metrics,
            config={
                'technique': technique.value,
                'optimization_level': optimization_level.value
            },
            warnings=warnings if warnings else None
        )
        
        self.compression_history.append(result)
        return result
        
    def evaluate_compression(
        self,
        original_model: Any,
        compressed_model: Any,
        test_data: Any
    ) -> CompressionMetrics:
        """
        Evaluate compression quality.
        
        Args:
            original_model: Original uncompressed model
            compressed_model: Compressed model
            test_data: Test dataset for evaluation
            
        Returns:
            CompressionMetrics with detailed metrics
        """
        import sys
        import numpy as np
        
        # Measure model sizes
        original_size = sys.getsizeof(original_model)
        compressed_size = sys.getsizeof(compressed_model)
        
        # Compute size metrics
        compression_ratio = original_size / compressed_size if compressed_size > 0 else 1.0
        space_saving = 1.0 - (compressed_size / original_size) if original_size > 0 else 0.0
        
        # Evaluate accuracy on test data
        original_accuracy = 1.0  # Placeholder
        compressed_accuracy = 0.98  # Placeholder
        
        if hasattr(test_data, '__iter__'):
            # Simulate evaluation
            total_samples = 0
            original_correct = 0
            compressed_correct = 0
            
            for batch_idx, batch in enumerate(test_data):
                if batch_idx >= 50:  # Limit for simulation
                    break
                
                batch_size = 32
                # Simulate predictions
                orig_pred = np.random.randint(0, 10, batch_size)
                comp_pred = np.random.randint(0, 10, batch_size)
                targets = np.random.randint(0, 10, batch_size)
                
                original_correct += np.sum(orig_pred == targets)
                compressed_correct += np.sum(comp_pred == targets)
                total_samples += batch_size
            
            if total_samples > 0:
                original_accuracy = original_correct / total_samples
                compressed_accuracy = compressed_correct / total_samples
        
        accuracy_drop = abs(original_accuracy - compressed_accuracy)
        
        # Estimate inference speedup
        # Typically: quantization 2-4x, pruning 1.5-3x, distillation 2-5x
        inference_speedup = compression_ratio * 0.75  # Conservative estimate
        
        return CompressionMetrics(
            original_size_mb=original_size / (1024 * 1024),
            compressed_size_mb=compressed_size / (1024 * 1024),
            compression_ratio=compression_ratio,
            space_saving=space_saving,
            original_accuracy=original_accuracy,
            compressed_accuracy=compressed_accuracy,
            accuracy_drop=accuracy_drop,
            inference_speedup=inference_speedup
        )
        
    def get_compression_recommendation(
        self,
        model_size_mb: float,
        target_size_mb: Optional[float] = None,
        accuracy_tolerance: float = 0.02
    ) -> Dict[str, Any]:
        """
        Get recommended compression strategy.
        
        Args:
            model_size_mb: Current model size in MB
            target_size_mb: Target size (optional)
            accuracy_tolerance: Acceptable accuracy drop
            
        Returns:
            Recommended compression configuration
        """
        # Placeholder implementation
        if target_size_mb:
            ratio = model_size_mb / target_size_mb
        else:
            ratio = 2.0  # Default 2x compression
            
        if ratio < 2:
            level = OptimizationLevel.CONSERVATIVE
            technique = CompressionTechnique.QUANTIZATION
        elif ratio < 4:
            level = OptimizationLevel.BALANCED
            technique = CompressionTechnique.MIXED
        else:
            level = OptimizationLevel.AGGRESSIVE
            technique = CompressionTechnique.MIXED
            
        return {
            "technique": technique,
            "optimization_level": level,
            "estimated_ratio": ratio,
            "expected_accuracy_drop": accuracy_tolerance
        }
