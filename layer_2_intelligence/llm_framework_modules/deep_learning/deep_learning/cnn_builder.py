"""
CNN Builder Module for Veritaxis Chain Mesh
From Chapter 10: Deep Learning with TensorFlow & Keras (Advanced)

Provides Convolutional Neural Network construction capabilities for visual
token extraction, logo/image detection, and multimodal LLM applications.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from ..base_module import BaseModule

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import (
        Conv2D, MaxPooling2D, Flatten, Dense, Dropout, 
        BatchNormalization, GlobalAveragePooling2D
    )
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    import numpy as np
except ImportError:
    tf = None
    Sequential = None


class CNNBuilderModule(BaseModule):
    """
    CNN architecture builder module for visual processing in Veritaxis chain mesh.
    
    Capabilities:
    - Custom CNN architecture construction
    - Predefined CNN templates (basic, advanced, lightweight)
    - Visual token extraction configurations
    - Logo and image detection architectures
    - Transfer learning integration support
    - Hyperparameter optimization for different input sizes
    """
    
    def __init__(self):
        super().__init__()
        self.name = "CNNBuilderModule"
        self.version = "1.0.0"
        self.description = "CNN architecture builder for visual token extraction and image processing"
        self.model = None
        self.model_history = None
        self.architecture_templates = self._initialize_templates()
        
    def _initialize_templates(self) -> Dict[str, Dict]:
        """Initialize predefined CNN architecture templates."""
        return {
            'basic_cnn': {
                'description': 'Basic CNN for simple image classification',
                'layers': [
                    {'type': 'Conv2D', 'filters': 32, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'MaxPooling2D', 'pool_size': (2, 2)},
                    {'type': 'Flatten'},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 10, 'activation': 'softmax'}
                ]
            },
            'advanced_cnn': {
                'description': 'Advanced CNN with batch normalization and dropout',
                'layers': [
                    {'type': 'Conv2D', 'filters': 32, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'MaxPooling2D', 'pool_size': (2, 2)},
                    {'type': 'Conv2D', 'filters': 64, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'BatchNormalization'},
                    {'type': 'MaxPooling2D', 'pool_size': (2, 2)},
                    {'type': 'Conv2D', 'filters': 128, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'GlobalAveragePooling2D'},
                    {'type': 'Dropout', 'rate': 0.5},
                    {'type': 'Dense', 'units': 256, 'activation': 'relu'},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'Dense', 'units': 10, 'activation': 'softmax'}
                ]
            },
            'lightweight_cnn': {
                'description': 'Lightweight CNN for mobile/edge deployment',
                'layers': [
                    {'type': 'Conv2D', 'filters': 16, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'MaxPooling2D', 'pool_size': (2, 2)},
                    {'type': 'Conv2D', 'filters': 32, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'GlobalAveragePooling2D'},
                    {'type': 'Dense', 'units': 32, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 10, 'activation': 'softmax'}
                ]
            },
            'visual_token_extractor': {
                'description': 'CNN optimized for visual token extraction in LLM pipelines',
                'layers': [
                    {'type': 'Conv2D', 'filters': 64, 'kernel_size': (5, 5), 'activation': 'relu'},
                    {'type': 'MaxPooling2D', 'pool_size': (2, 2)},
                    {'type': 'Conv2D', 'filters': 128, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'MaxPooling2D', 'pool_size': (2, 2)},
                    {'type': 'Conv2D', 'filters': 256, 'kernel_size': (3, 3), 'activation': 'relu'},
                    {'type': 'GlobalAveragePooling2D'},
                    {'type': 'Dense', 'units': 512, 'activation': 'relu'},
                    {'type': 'Dropout', 'rate': 0.4},
                    {'type': 'Dense', 'units': 256, 'activation': 'relu'}  # Feature embedding layer
                ]
            }
        }
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute CNN architecture construction.
        
        Args:
            template (str): Architecture template name or 'custom'
            input_shape (tuple): Input image shape (height, width, channels)
            num_classes (int): Number of output classes (default: 10)
            custom_layers (List[Dict]): Custom layer specifications for 'custom' template
            compile_model (bool): Whether to compile the model (default: True)
            optimizer (str): Optimizer name (default: 'adam')
            loss (str): Loss function (default: 'categorical_crossentropy')
            metrics (List[str]): Metrics to track (default: ['accuracy'])
            
        Returns:
            Dict containing model construction results and architecture info
        """
        try:
            template = kwargs.get('template', 'basic_cnn')
            input_shape = kwargs.get('input_shape', (28, 28, 1))
            num_classes = kwargs.get('num_classes', 10)
            custom_layers = kwargs.get('custom_layers', [])
            compile_model = kwargs.get('compile_model', True)
            optimizer = kwargs.get('optimizer', 'adam')
            loss = kwargs.get('loss', 'categorical_crossentropy')
            metrics = kwargs.get('metrics', ['accuracy'])
            
            if tf is None or Sequential is None:
                return {
                    'success': False,
                    'error': 'TensorFlow not available for CNN construction',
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
                description = 'Custom CNN architecture'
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
            model_result = self._build_cnn_model(layers_config, input_shape, num_classes)
            
            if not model_result['success']:
                return model_result
            
            self.model = model_result['model']
            
            # Compile model if requested
            if compile_model:
                compile_result = self._compile_model(optimizer, loss, metrics)
                if not compile_result['success']:
                    return compile_result
            
            # Calculate model metrics
            model_metrics = self._calculate_model_metrics()
            
            return {
                'success': True,
                'module': self.name,
                'template': template,
                'description': description,
                'input_shape': input_shape,
                'num_classes': num_classes,
                'model_compiled': compile_model,
                'architecture_info': model_result['architecture_info'],
                'model_metrics': model_metrics,
                'llm_integration': self._get_llm_integration_info(template),
                'deployment_recommendations': self._get_deployment_recommendations(template, model_metrics)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'CNN construction failed: {str(e)}',
                'module': self.name
            }
    
    def _build_cnn_model(self, layers_config: List[Dict], input_shape: Tuple, num_classes: int) -> Dict[str, Any]:
        """Build CNN model from layer configuration."""
        try:
            model = Sequential()
            layer_count = 0
            conv_layers = 0
            dense_layers = 0
            
            for i, layer_config in enumerate(layers_config):
                layer_type = layer_config['type']
                layer_count += 1
                
                if layer_type == 'Conv2D':
                    if i == 0:  # First layer needs input_shape
                        model.add(Conv2D(
                            filters=layer_config['filters'],
                            kernel_size=layer_config['kernel_size'],
                            activation=layer_config['activation'],
                            input_shape=input_shape
                        ))
                    else:
                        model.add(Conv2D(
                            filters=layer_config['filters'],
                            kernel_size=layer_config['kernel_size'],
                            activation=layer_config['activation']
                        ))
                    conv_layers += 1
                    
                elif layer_type == 'MaxPooling2D':
                    model.add(MaxPooling2D(pool_size=layer_config.get('pool_size', (2, 2))))
                    
                elif layer_type == 'GlobalAveragePooling2D':
                    model.add(GlobalAveragePooling2D())
                    
                elif layer_type == 'Flatten':
                    model.add(Flatten())
                    
                elif layer_type == 'Dense':
                    units = layer_config['units']
                    # Adjust final layer for number of classes
                    if i == len(layers_config) - 1:  # Last layer
                        units = num_classes
                    model.add(Dense(units=units, activation=layer_config['activation']))
                    dense_layers += 1
                    
                elif layer_type == 'Dropout':
                    model.add(Dropout(rate=layer_config['rate']))
                    
                elif layer_type == 'BatchNormalization':
                    model.add(BatchNormalization())
            
            # Calculate total parameters
            total_params = model.count_params()
            trainable_params = sum([tf.keras.backend.count_params(w) for w in model.trainable_weights])
            
            return {
                'success': True,
                'model': model,
                'architecture_info': {
                    'total_layers': layer_count,
                    'conv_layers': conv_layers,
                    'dense_layers': dense_layers,
                    'total_parameters': total_params,
                    'trainable_parameters': trainable_params,
                    'model_summary': self._get_model_summary_dict(model)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model construction failed: {str(e)}'
            }
    
    def _compile_model(self, optimizer: str, loss: str, metrics: List[str]) -> Dict[str, Any]:
        """Compile the CNN model."""
        try:
            # Configure optimizer
            if optimizer == 'adam':
                opt = Adam(learning_rate=0.001)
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
            
            # Estimate model complexity
            complexity_score = self._estimate_complexity(total_params)
            memory_estimate = total_params * 4 / (1024 * 1024)  # Rough MB estimate
            
            return {
                'parameter_count': {
                    'total': total_params,
                    'trainable': trainable_params,
                    'non_trainable': total_params - trainable_params
                },
                'complexity_metrics': {
                    'complexity_score': complexity_score,
                    'memory_estimate_mb': memory_estimate,
                    'inference_speed_category': self._categorize_inference_speed(total_params)
                },
                'architecture_efficiency': {
                    'params_per_layer': total_params / len(self.model.layers) if self.model.layers else 0,
                    'model_depth': len(self.model.layers),
                    'efficiency_ratio': trainable_params / total_params if total_params > 0 else 0
                }
            }
            
        except Exception as e:
            return {'error': f'Metrics calculation failed: {str(e)}'}
    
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
        if total_params < 100000:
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
    
    def _get_llm_integration_info(self, template: str) -> Dict[str, Any]:
        """Get LLM integration information for the architecture."""
        integration_map = {
            'visual_token_extractor': {
                'primary_use': 'Visual token extraction for multimodal LLM',
                'output_features': 'Dense feature embeddings for text-image fusion',
                'integration_points': ['Image preprocessing', 'Feature fusion layer', 'Attention mechanisms'],
                'llm_compatibility': 'high'
            },
            'basic_cnn': {
                'primary_use': 'Simple image classification for prompt routing',
                'output_features': 'Class probabilities for decision making',
                'integration_points': ['Image classification', 'Prompt conditioning'],
                'llm_compatibility': 'medium'
            },
            'advanced_cnn': {
                'primary_use': 'Complex visual understanding for multimodal tasks',
                'output_features': 'Rich feature representations',
                'integration_points': ['Visual reasoning', 'Image captioning', 'Visual QA'],
                'llm_compatibility': 'high'
            },
            'lightweight_cnn': {
                'primary_use': 'Edge deployment for mobile LLM applications',
                'output_features': 'Efficient feature extraction',
                'integration_points': ['Mobile apps', 'Real-time processing'],
                'llm_compatibility': 'medium'
            }
        }
        
        return integration_map.get(template, {
            'primary_use': 'General image processing',
            'output_features': 'Standard CNN outputs',
            'integration_points': ['Image classification'],
            'llm_compatibility': 'medium'
        })
    
    def _get_deployment_recommendations(self, template: str, model_metrics: Dict) -> Dict[str, Any]:
        """Get deployment recommendations based on architecture and metrics."""
        recommendations = {
            'optimization_tips': [],
            'deployment_targets': [],
            'performance_considerations': []
        }
        
        complexity = model_metrics.get('complexity_metrics', {}).get('complexity_score', 'medium')
        
        if complexity == 'low':
            recommendations['deployment_targets'] = ['Mobile', 'Edge devices', 'Real-time applications']
            recommendations['optimization_tips'] = ['Consider quantization for further speedup']
        elif complexity == 'medium':
            recommendations['deployment_targets'] = ['Standard servers', 'Cloud deployment', 'Batch processing']
            recommendations['optimization_tips'] = ['Use mixed precision training', 'Consider pruning']
        else:
            recommendations['deployment_targets'] = ['High-performance servers', 'GPU clusters']
            recommendations['optimization_tips'] = ['Use distributed training', 'Implement gradient checkpointing']
        
        if template == 'visual_token_extractor':
            recommendations['performance_considerations'] = [
                'Optimize for feature extraction speed',
                'Consider caching extracted features',
                'Implement batch processing for multiple images'
            ]
        
        return recommendations
    
    def train_model(self, X_train, y_train, X_val=None, y_val=None, **kwargs) -> Dict[str, Any]:
        """
        Train the CNN model.
        
        Args:
            X_train: Training images
            y_train: Training labels
            X_val: Validation images
            y_val: Validation labels
            epochs: Number of training epochs
            batch_size: Training batch size
            callbacks: List of callbacks
            
        Returns:
            Dict with training results
        """
        try:
            if not self.model:
                return {
                    'success': False,
                    'error': 'No model available for training',
                    'module': self.name
                }
            
            epochs = kwargs.get('epochs', 10)
            batch_size = kwargs.get('batch_size', 32)
            callbacks = kwargs.get('callbacks', [])
            
            # Add default callbacks if none provided
            if not callbacks:
                callbacks = [
                    EarlyStopping(patience=5, restore_best_weights=True),
                    ReduceLROnPlateau(factor=0.2, patience=3)
                ]
            
            # Prepare validation data
            validation_data = None
            if X_val is not None and y_val is not None:
                validation_data = (X_val, y_val)
            
            # Train model
            history = self.model.fit(
                X_train, y_train,
                validation_data=validation_data,
                epochs=epochs,
                batch_size=batch_size,
                callbacks=callbacks,
                verbose=1
            )
            
            self.model_history = history
            
            return {
                'success': True,
                'module': self.name,
                'training_info': {
                    'epochs_completed': len(history.history['loss']),
                    'final_loss': history.history['loss'][-1],
                    'final_accuracy': history.history.get('accuracy', [0])[-1],
                    'best_val_loss': min(history.history.get('val_loss', [float('inf')])),
                    'best_val_accuracy': max(history.history.get('val_accuracy', [0]))
                },
                'training_history': {
                    'loss': history.history['loss'],
                    'accuracy': history.history.get('accuracy', []),
                    'val_loss': history.history.get('val_loss', []),
                    'val_accuracy': history.history.get('val_accuracy', [])
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model training failed: {str(e)}',
                'module': self.name
            }
    
    def extract_features(self, images, layer_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract features from a specific layer for LLM integration.
        
        Args:
            images: Input images
            layer_name: Name of layer to extract features from
            
        Returns:
            Dict with extracted features
        """
        try:
            if not self.model:
                return {
                    'success': False,
                    'error': 'No model available for feature extraction',
                    'module': self.name
                }
            
            if layer_name:
                # Extract from specific layer
                feature_extractor = tf.keras.Model(
                    inputs=self.model.input,
                    outputs=self.model.get_layer(layer_name).output
                )
            else:
                # Extract from second-to-last layer (before final classification)
                feature_extractor = tf.keras.Model(
                    inputs=self.model.input,
                    outputs=self.model.layers[-2].output
                )
            
            features = feature_extractor.predict(images)
            
            return {
                'success': True,
                'module': self.name,
                'features': features,
                'feature_shape': features.shape,
                'extraction_layer': layer_name or 'second_to_last',
                'llm_ready': True,
                'usage_suggestions': [
                    'Use as input to text-image fusion layers',
                    'Concatenate with text embeddings',
                    'Apply attention mechanisms for multimodal reasoning'
                ]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Feature extraction failed: {str(e)}',
                'module': self.name
            }