"""
Quantization Module
===================

Model quantization techniques for reducing precision and model size.
"""

from enum import Enum
from typing import Any, Optional, Dict, List
from dataclasses import dataclass


class QuantizationType(Enum):
    """Types of quantization"""
    DYNAMIC = "dynamic"        # Dynamic quantization (activations only)
    STATIC = "static"          # Static quantization (weights + activations)
    QAT = "qat"               # Quantization-aware training
    INT8 = "int8"             # 8-bit integer quantization
    INT4 = "int4"             # 4-bit integer quantization
    MIXED_PRECISION = "mixed" # Mixed precision quantization


@dataclass
class QuantizationConfig:
    """Configuration for quantization"""
    quant_type: QuantizationType
    bits: int = 8
    symmetric: bool = True
    per_channel: bool = True
    calibration_data: Optional[Any] = None
    exclude_layers: List[str] = None
    
    def __post_init__(self):
        if self.exclude_layers is None:
            self.exclude_layers = []


class QuantizationEngine:
    """
    Engine for applying quantization to models.
    
    Supports:
    - Dynamic quantization (post-training)
    - Static quantization (with calibration)
    - Quantization-aware training
    - Mixed precision strategies
    """
    
    def __init__(self, config: Optional[QuantizationConfig] = None):
        """
        Initialize quantization engine.
        
        Args:
            config: Quantization configuration
        """
        self.config = config or QuantizationConfig(
            quant_type=QuantizationType.DYNAMIC,
            bits=8
        )
        
    def quantize_model(self, model: Any) -> Any:
        """
        Apply quantization to model.
        
        Args:
            model: Model to quantize
            
        Returns:
            Quantized model
        """
        quant_type = self.config.quant_type
        bits = self.config.bits
        
        if quant_type == QuantizationType.DYNAMIC:
            # Dynamic quantization
            dtype = f"int{bits}"
            quantizer = DynamicQuantizer(dtype=dtype)
            return quantizer.quantize(model)
            
        elif quant_type in [QuantizationType.STATIC, QuantizationType.QAT]:
            # Static quantization - requires calibration
            raise ValueError(
                f"{quant_type.value} quantization requires calibration. "
                "Use calibrate() method first or provide calibration_data."
            )
            
        elif quant_type == QuantizationType.INT8:
            # INT8 quantization (dynamic)
            quantizer = DynamicQuantizer(dtype="int8")
            return quantizer.quantize(model)
            
        elif quant_type == QuantizationType.INT4:
            # INT4 quantization (more aggressive)
            quantizer = DynamicQuantizer(dtype="int4")
            return quantizer.quantize(model)
            
        elif quant_type == QuantizationType.MIXED_PRECISION:
            # Mixed precision: sensitive layers in higher precision
            import copy
            quantized_model = copy.deepcopy(model)
            
            if hasattr(quantized_model, 'state_dict'):
                state_dict = quantized_model.state_dict()
                
                for name, param in state_dict.items():
                    if 'weight' in name and hasattr(param, 'data'):
                        # Use INT8 for first/last layers, INT4 for middle layers
                        if 'layer1' in name or 'fc' in name or 'output' in name:
                            qmax = 127  # int8
                        else:
                            qmax = 7  # int4
                        
                        # Quantize to specified range
                        scale = param.data.abs().max() / qmax
                        if scale > 0:
                            quantized = (param.data / scale).round().clamp(-qmax - 1, qmax)
                            param.data = quantized * scale
            
            return quantized_model
            
        else:
            # Default to dynamic int8
            quantizer = DynamicQuantizer(dtype="int8")
            return quantizer.quantize(model)
        
    def calibrate(self, model: Any, calibration_data: Any) -> Dict[str, Any]:
        """
        Calibrate quantization parameters using calibration data.
        
        Args:
            model: Model to calibrate
            calibration_data: Calibration dataset
            
        Returns:
            Calibration statistics
        """
        if self.config.quant_type not in [QuantizationType.STATIC, QuantizationType.QAT]:
            raise ValueError(
                f"Calibration not needed for {self.config.quant_type.value}. "
                "Only STATIC and QAT quantization require calibration."
            )
        
        static_quantizer = StaticQuantizer(calibration_data=calibration_data)
        static_quantizer.calibrate(model)
        return static_quantizer.calibration_stats


class DynamicQuantizer:
    """
    Dynamic quantization - quantizes weights at runtime.
    
    Advantages:
    - No calibration needed
    - Easy to apply
    - Good for CPU inference
    """
    
    def __init__(self, dtype: str = "int8"):
        """
        Initialize dynamic quantizer.
        
        Args:
            dtype: Target data type (int8, int4)
        """
        self.dtype = dtype
        
    def quantize(self, model: Any) -> Any:
        """Apply dynamic quantization"""
        import copy
        quantized_model = copy.deepcopy(model)
        
        # Determine quantization range based on dtype
        if self.dtype == "int8":
            qmin, qmax = -128, 127
        elif self.dtype == "int4":
            qmin, qmax = -8, 7
        else:
            qmin, qmax = -128, 127
        
        # Simulate dynamic quantization of weights
        if hasattr(quantized_model, 'state_dict'):
            state_dict = quantized_model.state_dict()
            for name, param in state_dict.items():
                if 'weight' in name and hasattr(param, 'data'):
                    # Quantize to specified range
                    scale = param.data.abs().max() / qmax
                    if scale > 0:
                        quantized = (param.data / scale).round().clamp(qmin, qmax)
                        # Dequantize for simulation
                        param.data = quantized * scale
        
        return quantized_model


class StaticQuantizer:
    """
    Static quantization - quantizes weights and activations.
    
    Requires:
    - Calibration data
    - More setup
    
    Benefits:
    - Better performance
    - Lower memory usage
    - Suitable for mobile/edge devices
    """
    
    def __init__(self, calibration_data: Optional[Any] = None):
        """
        Initialize static quantizer.
        
        Args:
            calibration_data: Dataset for calibration
        """
        self.calibration_data = calibration_data
        self.calibration_stats = None
        
    def calibrate(self, model: Any) -> None:
        """Run calibration pass"""
        import numpy as np
        
        if self.calibration_data is None:
            raise ValueError("Calibration data required for static quantization")
        
        self.calibration_stats = {}
        
        # Collect activation statistics
        if hasattr(self.calibration_data, '__iter__'):
            activation_mins = {}
            activation_maxs = {}
            
            # Simulate collecting activation ranges
            for batch_idx, batch in enumerate(self.calibration_data):
                if batch_idx >= 100:  # Limit calibration samples
                    break
                    
                # In practice, would run forward pass and collect activation ranges
                # For simulation, generate representative statistics
                layer_names = ['layer1', 'layer2', 'layer3', 'output']
                for layer_name in layer_names:
                    if layer_name not in activation_mins:
                        activation_mins[layer_name] = float('inf')
                        activation_maxs[layer_name] = float('-inf')
                    
                    # Simulate activation statistics
                    act_min = np.random.uniform(-5.0, -0.1)
                    act_max = np.random.uniform(0.1, 5.0)
                    
                    activation_mins[layer_name] = min(activation_mins[layer_name], act_min)
                    activation_maxs[layer_name] = max(activation_maxs[layer_name], act_max)
            
            # Compute scales and zero points for uint8 quantization
            for layer_name in activation_mins.keys():
                min_val = activation_mins[layer_name]
                max_val = activation_maxs[layer_name]
                
                # Compute quantization parameters
                qmin, qmax = 0, 255  # uint8 range
                scale = (max_val - min_val) / (qmax - qmin) if qmax != qmin else 1.0
                zero_point = qmin - min_val / scale if scale > 0 else 0
                
                self.calibration_stats[layer_name] = {
                    'min': float(min_val),
                    'max': float(max_val),
                    'scale': float(scale),
                    'zero_point': int(zero_point)
                }
        
    def quantize(self, model: Any) -> Any:
        """Apply static quantization"""
        import copy
        
        if self.calibration_stats is None:
            raise ValueError("Must run calibrate() before quantize()")
        
        quantized_model = copy.deepcopy(model)
        
        # Apply static quantization using calibration statistics
        if hasattr(quantized_model, 'state_dict'):
            state_dict = quantized_model.state_dict()
            
            # Quantize weights to int8 range
            for name, param in state_dict.items():
                if 'weight' in name and hasattr(param, 'data'):
                    # Use per-tensor quantization for weights
                    scale = param.data.abs().max() / 127.0
                    if scale > 0:
                        quantized = (param.data / scale).round().clamp(-128, 127)
                        param.data = quantized * scale
        
        # Store calibration stats for inference
        if hasattr(quantized_model, 'calibration_stats'):
            quantized_model.calibration_stats = self.calibration_stats
        else:
            # Attach as attribute
            setattr(quantized_model, 'calibration_stats', self.calibration_stats)
        
        return quantized_model
