"""
Dense Networks Module for Veritaxis Chain Mesh
From Chapter 10: Deep Learning with TensorFlow & Keras (Advanced)

Provides fully connected neural network construction capabilities for
embedding compression, classification, and adaptive output reranking
in LLM operations.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from ..base_module import BaseModule

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import (
        Dense, Dropout, BatchNormalization, LayerNormalization,
        Activation
    )
    from tensorflow.keras.optimizers import Adam, SGD, RMSprop
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, LearningRateScheduler
    from tensorflow.keras.regularizers import l1, l2, l1_l2
    import numpy as np
except ImportError:
    tf = None
    Sequential = None


class DenseNetworkModule(BaseModule):
    """
    Dense neural network builder module for embedding and classification in Veritaxis chain mesh.
    
    Capabilities:
    - Flexible dense network architectures
    - Multiple activation functions and regularization
    - Embedding compression and expansion
    - Classification and regression configurations
    - Adaptive output reranking architectures
    - Custom layer configurations for LLM integration
    """
    
    def __init__(self):
        super().__init__()
        self.name = "DenseNetworkModule"
        self.version = "1.0.0"
        self.description = "Dense neural network builder for embedding compression and classification"
        self.model = None
        self.model_history = None
        self.architecture_templates = self._initialize_templates()
        
    def _initialize_templates(self) -> Dict[str, Dict]:
        """Initialize predefined dense network architecture templates."""
        return {
            'basic_classifier': {
                'description': 'Basic dense network for classification',
                'layers': [
                    {'type': 'Dense', 'units': 128, 'activation': 'relu'},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'Dense', 'units': 10, 'activation': 'softmax'}
                ]
            },
            'embedding_compressor': {
                'description': 'Network for compressing high-dimensional embeddings',
                'layers': [
                    {'type': 'Dense', 'units': 512, 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'Dense', 'units': 256, 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'Dense', 'units': 128, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 64, 'activation': 'linear'}  # Compressed embedding
                ]
            },
            'embedding_expander': {
                'description': 'Network for expanding low-dimensional embeddings',
                'layers': [
                    {'type': 'Dense', 'units': 128, 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dense', 'units': 256, 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dense', 'units': 512, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 1024, 'activation': 'linear'}  # Expanded embedding
                ]
            },
            'deep_classifier': {
                'description': 'Deep dense network with regularization',
                'layers': [
                    {'type': 'Dense', 'units': 256, 'activation': 'relu', 'l2_reg': 0.001},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dropout', 'rate': 0.4},
                    {'type': 'Dense', 'units': 128, 'activation': 'relu', 'l2_reg': 0.001},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu', 'l2_reg': 0.001},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'Dense', 'units': 32, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 10, 'activation': 'softmax'}
                ]
            },
            'llm_reranker': {
                'description': 'Adaptive output reranker for LLM responses',
                'layers': [
                    {'type': 'Dense', 'units': 512, 'activation': 'relu'},
                    {'type': 'LayerNormalization'},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'Dense', 'units': 256, 'activation': 'gelu'},
                    {'type': 'LayerNormalization'},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'Dense', 'units': 128, 'activation': 'gelu'},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 1, 'activation': 'sigmoid'}  # Ranking score
                ]
            },
            'autoencoder': {
                'description': 'Autoencoder for feature learning and compression',
                'layers': [
                    # Encoder
                    {'type': 'Dense', 'units': 256, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 128, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 32, 'activation': 'relu'},  # Bottleneck
                    # Decoder
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 128, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 256, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 512, 'activation': 'linear'}  # Reconstruction
                ]
            },
            'multi_task': {
                'description': 'Multi-task dense network with shared layers',
                'layers': [
                    # Shared layers
                    {'type': 'Dense', 'units': 512, 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'Dense', 'units': 256, 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'Dropout', 'rate': 0.2},
                    # Task-specific head will be added separately
                    {'type': 'Dense', 'units': 128, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 10, 'activation': 'softmax'}
                ]
            }
        }
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute dense network construction.
        
        Args:
            template (str): Architecture template name or 'custom'
            input_dim (int): Input dimension (required)
            output_dim (int): Output dimension (default: 10)
            custom_layers (List[Dict]): Custom layer specifications
            compile_model (bool): Whether to compile the model (default: True)
            optimizer (str): Optimizer name (default: 'adam')
            loss (str): Loss function (default: 'categorical_crossentropy')
            metrics (List[str]): Metrics to track (default: ['accuracy'])
            learning_rate (float): Learning rate (default: 0.001)
            
        Returns:
            Dict containing model construction results and architecture info
        """
        try:
            template = kwargs.get('template', 'basic_classifier')
            input_dim = kwargs.get('input_dim')
            output_dim = kwargs.get('output_dim', 10)
            custom_layers = kwargs.get('custom_layers', [])
            compile_model = kwargs.get('compile_model', True)
            optimizer = kwargs.get('optimizer', 'adam')
            loss = kwargs.get('loss', 'categorical_crossentropy')
            metrics = kwargs.get('metrics', ['accuracy'])
            learning_rate = kwargs.get('learning_rate', 0.001)
            
            if input_dim is None:
                return {
                    'success': False,
                    'error': 'input_dim is required for dense network construction',
                    'module': self.name
                }
            
            if tf is None or Sequential is None:
                return {
                    'success': False,
                    'error': 'TensorFlow not available for dense network construction',
                    'module': self.name
                }
            
            # Build model based on template or custom specification
            if template == 'custom':
                if not custom_layers:
                    return {
                        'success': False,
                        'error': 'Custom layers required for custom template',
                        'module': self.name
                    }
                layers_config = custom_layers
                description = 'Custom dense network architecture'
            elif template in self.architecture_templates:
                layers_config = self.architecture_templates[template]['layers']
                description = self.architecture_templates[template]['description']
            else:
                return {
                    'success': False,
                    'error': f'Unknown template: {template}. Available: {list(self.architecture_templates.keys())}',
                    'module': self.name
                }
            
            # Construct model
            model_result = self._build_dense_model(layers_config, input_dim, output_dim)
            
            if not model_result['success']:
                return model_result
            
            self.model = model_result['model']
            
            # Compile model if requested
            if compile_model:
                compile_result = self._compile_model(optimizer, loss, metrics, learning_rate)
                if not compile_result['success']:
                    return compile_result
            
            # Calculate model metrics
            model_metrics = self._calculate_model_metrics()
            
            return {
                'success': True,
                'module': self.name,
                'template': template,
                'description': description,
                'input_dim': input_dim,
                'output_dim': output_dim,
                'model_compiled': compile_model,
                'architecture_info': model_result['architecture_info'],
                'model_metrics': model_metrics,
                'llm_integration': self._get_llm_integration_info(template),
                'optimization_recommendations': self._get_optimization_recommendations(template, model_metrics)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Dense network construction failed: {str(e)}',
                'module': self.name
            }
    
    def _build_dense_model(self, layers_config: List[Dict], input_dim: int, output_dim: int) -> Dict[str, Any]:
        """Build dense model from layer configuration."""
        try:
            model = Sequential()
            layer_count = 0
            dense_layers = 0
            total_units = 0
            regularization_layers = 0
            
            for i, layer_config in enumerate(layers_config):
                layer_type = layer_config['type']
                layer_count += 1
                
                if layer_type == 'Dense':
                    units = layer_config['units']
                    activation = layer_config.get('activation', 'relu')
                    
                    # Adjust final layer for output dimension
                    if i == len(layers_config) - 1:  # Last layer
                        units = output_dim
                    
                    # Handle regularization
                    kernel_regularizer = None
                    if 'l1_reg' in layer_config:
                        kernel_regularizer = l1(layer_config['l1_reg'])
                        regularization_layers += 1
                    elif 'l2_reg' in layer_config:
                        kernel_regularizer = l2(layer_config['l2_reg'])
                        regularization_layers += 1
                    elif 'l1_l2_reg' in layer_config:
                        l1_val, l2_val = layer_config['l1_l2_reg']
                        kernel_regularizer = l1_l2(l1=l1_val, l2=l2_val)
                        regularization_layers += 1
                    
                    if i == 0:  # First layer needs input_shape
                        model.add(Dense(
                            units=units,
                            activation=activation,
                            input_shape=(input_dim,),
                            kernel_regularizer=kernel_regularizer
                        ))
                    else:
                        model.add(Dense(
                            units=units,
                            activation=activation,
                            kernel_regularizer=kernel_regularizer
                        ))
                    
                    dense_layers += 1
                    total_units += units
                    
                elif layer_type == 'Dropout':
                    model.add(Dropout(rate=layer_config['rate']))
                    regularization_layers += 1
                    
                elif layer_type == 'BatchNormalization':
                    model.add(BatchNormalization())
                    regularization_layers += 1
                    
                elif layer_type == 'LayerNormalization':
                    model.add(LayerNormalization())
                    regularization_layers += 1
                    
                elif layer_type == 'Activation':
                    model.add(Activation(layer_config['activation']))
            
            # Calculate total parameters
            total_params = model.count_params()
            trainable_params = sum([tf.keras.backend.count_params(w) for w in model.trainable_weights])
            
            return {
                'success': True,
                'model': model,
                'architecture_info': {
                    'total_layers': layer_count,
                    'dense_layers': dense_layers,
                    'regularization_layers': regularization_layers,
                    'total_units': total_units,
                    'total_parameters': total_params,
                    'trainable_parameters': trainable_params,
                    'model_summary': self._get_model_summary_dict(model),
                    'architecture_depth': dense_layers,
                    'average_layer_width': total_units / dense_layers if dense_layers > 0 else 0
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model construction failed: {str(e)}'
            }
    
    def _compile_model(self, optimizer: str, loss: str, metrics: List[str], learning_rate: float) -> Dict[str, Any]:
        """Compile the dense model."""
        try:
            # Configure optimizer with learning rate
            if optimizer == 'adam':
                opt = Adam(learning_rate=learning_rate)
            elif optimizer == 'sgd':
                opt = SGD(learning_rate=learning_rate)
            elif optimizer == 'rmsprop':
                opt = RMSprop(learning_rate=learning_rate)
            else:
                opt = optimizer
            
            self.model.compile(
                optimizer=opt,
                loss=loss,
                metrics=metrics
            )
            
            return {
                'success': True,
                'compilation_info': {
                    'optimizer': optimizer,
                    'learning_rate': learning_rate,
                    'loss': loss,
                    'metrics': metrics
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model compilation failed: {str(e)}'
            }
    
    def _calculate_model_metrics(self) -> Dict[str, Any]:
        """Calculate model performance and complexity metrics."""
        try:
            if not self.model:
                return {'error': 'No model available for metrics calculation'}
            
            total_params = self.model.count_params()
            trainable_params = sum([tf.keras.backend.count_params(w) for w in self.model.trainable_weights])
            
            # Calculate model complexity metrics
            complexity_score = self._estimate_complexity(total_params)
            memory_estimate = total_params * 4 / (1024 * 1024)  # Rough MB estimate
            
            # Analyze architecture properties
            layer_analysis = self._analyze_layer_properties()
            
            return {
                'parameter_count': {
                    'total': total_params,
                    'trainable': trainable_params,
                    'non_trainable': total_params - trainable_params
                },
                'complexity_metrics': {
                    'complexity_score': complexity_score,
                    'memory_estimate_mb': memory_estimate,
                    'inference_speed_category': self._categorize_inference_speed(total_params),
                    'training_speed_category': self._categorize_training_speed(total_params)
                },
                'architecture_analysis': layer_analysis,
                'efficiency_metrics': {
                    'params_per_layer': total_params / len(self.model.layers) if self.model.layers else 0,
                    'model_depth': len(self.model.layers),
                    'parameter_efficiency': self._calculate_parameter_efficiency()
                }
            }
            
        except Exception as e:
            return {'error': f'Metrics calculation failed: {str(e)}'}
    
    def _analyze_layer_properties(self) -> Dict[str, Any]:
        """Analyze properties of model layers."""
        try:
            if not self.model:
                return {'error': 'No model available'}
            
            layer_info = {
                'dense_layers': 0,
                'dropout_layers': 0,
                'normalization_layers': 0,
                'activation_layers': 0,
                'total_dense_units': 0,
                'layer_widths': [],
                'has_regularization': False
            }
            
            for layer in self.model.layers:
                layer_type = type(layer).__name__
                
                if 'Dense' in layer_type:
                    layer_info['dense_layers'] += 1
                    if hasattr(layer, 'units'):
                        layer_info['total_dense_units'] += layer.units
                        layer_info['layer_widths'].append(layer.units)
                    
                    # Check for regularization
                    if hasattr(layer, 'kernel_regularizer') and layer.kernel_regularizer is not None:
                        layer_info['has_regularization'] = True
                        
                elif 'Dropout' in layer_type:
                    layer_info['dropout_layers'] += 1
                    layer_info['has_regularization'] = True
                    
                elif 'Normalization' in layer_type:
                    layer_info['normalization_layers'] += 1
                    
                elif 'Activation' in layer_type:
                    layer_info['activation_layers'] += 1
            
            # Calculate width statistics
            if layer_info['layer_widths']:
                layer_info['max_width'] = max(layer_info['layer_widths'])
                layer_info['min_width'] = min(layer_info['layer_widths'])
                layer_info['avg_width'] = sum(layer_info['layer_widths']) / len(layer_info['layer_widths'])
                layer_info['width_variance'] = np.var(layer_info['layer_widths'])
            
            return layer_info
            
        except Exception as e:
            return {'error': f'Layer analysis failed: {str(e)}'}
    
    def _get_model_summary_dict(self, model) -> Dict[str, Any]:
        """Get model summary as dictionary."""
        try:
            summary_lines = []
            model.summary(print_fn=lambda x: summary_lines.append(x))
            return {
                'summary_text': '\\n'.join(summary_lines),
                'layer_count': len(model.layers),
                'input_shape': str(model.input_shape) if hasattr(model, 'input_shape') else 'Unknown',
                'output_shape': str(model.output_shape) if hasattr(model, 'output_shape') else 'Unknown'
            }
        except Exception:
            return {'error': 'Could not generate model summary'}
    
    def _estimate_complexity(self, total_params: int) -> str:
        """Estimate model complexity category."""
        if total_params < 10000:
            return 'very_low'
        elif total_params < 100000:
            return 'low'
        elif total_params < 1000000:
            return 'medium'
        elif total_params < 10000000:
            return 'high'
        else:
            return 'very_high'
    
    def _categorize_inference_speed(self, total_params: int) -> str:
        """Categorize expected inference speed."""
        if total_params < 50000:
            return 'very_fast'
        elif total_params < 500000:
            return 'fast'
        elif total_params < 5000000:
            return 'moderate'
        else:
            return 'slow'
    
    def _categorize_training_speed(self, total_params: int) -> str:
        """Categorize expected training speed."""
        if total_params < 100000:
            return 'very_fast'
        elif total_params < 1000000:
            return 'fast'
        elif total_params < 10000000:
            return 'moderate'
        else:
            return 'slow'
    
    def _calculate_parameter_efficiency(self) -> float:
        """Calculate parameter efficiency ratio."""
        try:
            if not self.model:
                return 0.0
            
            total_params = self.model.count_params()
            layer_count = len(self.model.layers)
            
            # Efficiency based on parameters per layer
            if layer_count > 0:
                params_per_layer = total_params / layer_count
                # Normalize to 0-1 scale (assuming 10k params per layer is efficient)
                return min(1.0, 10000 / params_per_layer)
            
            return 0.0
            
        except Exception:
            return 0.0
    
    def _get_llm_integration_info(self, template: str) -> Dict[str, Any]:
        """Get LLM integration information for the dense architecture."""
        integration_map = {
            'embedding_compressor': {
                'primary_use': 'Compress high-dimensional embeddings for efficient storage/processing',
                'output_features': 'Compressed embedding representations',
                'integration_points': ['Embedding layers', 'Memory optimization', 'Feature compression'],
                'llm_compatibility': 'very_high',
                'use_cases': ['Token embedding compression', 'Memory efficiency', 'Feature selection']
            },
            'embedding_expander': {
                'primary_use': 'Expand low-dimensional features for rich representations',
                'output_features': 'Expanded feature representations',
                'integration_points': ['Feature enhancement', 'Dimension expansion', 'Rich embeddings'],
                'llm_compatibility': 'high',
                'use_cases': ['Feature enhancement', 'Representation learning', 'Dimension upscaling']
            },
            'llm_reranker': {
                'primary_use': 'Adaptive reranking of LLM outputs and responses',
                'output_features': 'Ranking scores for response quality',
                'integration_points': ['Output post-processing', 'Response ranking', 'Quality assessment'],
                'llm_compatibility': 'very_high',
                'use_cases': ['Response reranking', 'Quality scoring', 'Output selection']
            },
            'autoencoder': {
                'primary_use': 'Feature learning and dimensionality reduction',
                'output_features': 'Learned feature representations',
                'integration_points': ['Feature learning', 'Anomaly detection', 'Compression'],
                'llm_compatibility': 'medium',
                'use_cases': ['Feature extraction', 'Noise reduction', 'Representation learning']
            }
        }
        
        return integration_map.get(template, {
            'primary_use': 'General dense network processing',
            'output_features': 'Dense layer outputs',
            'integration_points': ['Classification', 'Regression'],
            'llm_compatibility': 'medium',
            'use_cases': ['General processing']
        })
    
    def _get_optimization_recommendations(self, template: str, model_metrics: Dict) -> Dict[str, Any]:
        """Get optimization recommendations based on architecture and metrics."""
        recommendations = {
            'training_tips': [],
            'regularization_suggestions': [],
            'performance_optimizations': []
        }
        
        complexity = model_metrics.get('complexity_metrics', {}).get('complexity_score', 'medium')
        
        # General recommendations based on complexity
        if complexity in ['high', 'very_high']:
            recommendations['training_tips'].extend([
                'Use smaller learning rates (0.0001-0.001)',
                'Implement gradient clipping',
                'Use batch normalization for stability'
            ])
            recommendations['regularization_suggestions'].extend([
                'Add dropout layers (0.3-0.5)',
                'Use L2 regularization (0.001-0.01)',
                'Implement early stopping'
            ])
        
        # Template-specific recommendations
        if template == 'embedding_compressor':
            recommendations['performance_optimizations'].extend([
                'Use linear activation for final layer',
                'Consider dimensionality reduction techniques',
                'Monitor reconstruction quality'
            ])
        elif template == 'llm_reranker':
            recommendations['training_tips'].extend([
                'Use pairwise or listwise ranking losses',
                'Implement learning rate scheduling',
                'Use validation data for ranking quality'
            ])
        
        return recommendations
    
    def create_multi_task_model(self, shared_layers: List[Dict], task_heads: Dict[str, List[Dict]], 
                               input_dim: int) -> Dict[str, Any]:
        """
        Create a multi-task dense network with shared layers and task-specific heads.
        
        Args:
            shared_layers: Shared layer configurations
            task_heads: Dict mapping task names to their head layer configurations
            input_dim: Input dimension
            
        Returns:
            Dict with multi-task model results
        """
        try:
            if not shared_layers or not task_heads:
                return {
                    'success': False,
                    'error': 'Both shared_layers and task_heads are required',
                    'module': self.name
                }
            
            # Build shared layers
            shared_model = Sequential()
            
            for i, layer_config in enumerate(shared_layers):
                layer_type = layer_config['type']
                
                if layer_type == 'Dense':
                    if i == 0:
                        shared_model.add(Dense(
                            units=layer_config['units'],
                            activation=layer_config['activation'],
                            input_shape=(input_dim,)
                        ))
                    else:
                        shared_model.add(Dense(
                            units=layer_config['units'],
                            activation=layer_config['activation']
                        ))
                elif layer_type == 'Dropout':
                    shared_model.add(Dropout(rate=layer_config['rate']))
                elif layer_type == 'BatchNormalization':
                    shared_model.add(BatchNormalization())
            
            # Build task-specific heads
            task_models = {}
            for task_name, head_layers in task_heads.items():
                task_model = Sequential([shared_model])
                
                for layer_config in head_layers:
                    layer_type = layer_config['type']
                    
                    if layer_type == 'Dense':
                        task_model.add(Dense(
                            units=layer_config['units'],
                            activation=layer_config['activation']
                        ))
                    elif layer_type == 'Dropout':
                        task_model.add(Dropout(rate=layer_config['rate']))
                
                task_models[task_name] = task_model
            
            return {
                'success': True,
                'module': self.name,
                'shared_model': shared_model,
                'task_models': task_models,
                'multi_task_info': {
                    'shared_layers': len(shared_layers),
                    'num_tasks': len(task_heads),
                    'task_names': list(task_heads.keys()),
                    'total_parameters': sum(model.count_params() for model in task_models.values()),
                    'shared_parameters': shared_model.count_params()
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Multi-task model creation failed: {str(e)}',
                'module': self.name
            }