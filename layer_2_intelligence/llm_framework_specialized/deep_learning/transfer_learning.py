"""
Transfer Learning Module for Veritaxis Chain Mesh
From Chapter 10: Deep Learning with TensorFlow & Keras (Advanced)

Provides transfer learning capabilities for bootstrapping new domains
with pretrained logic, quick model spin-up with small datasets,
and domain adaptation for LLM applications.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from ..base_module import BaseModule

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, Model
    from tensorflow.keras.layers import (
        Dense, Dropout, GlobalAveragePooling2D, Flatten,
        BatchNormalization
    )
    from tensorflow.keras.applications import (
        VGG16, VGG19, ResNet50, InceptionV3, MobileNet,
        EfficientNetB0, DenseNet121
    )
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    import numpy as np
except ImportError:
    tf = None
    Sequential = None


class TransferLearningModule(BaseModule):
    """
    Transfer learning module for domain adaptation in Veritaxis chain mesh.
    
    Capabilities:
    - Multiple pretrained backbone models (VGG, ResNet, EfficientNet, etc.)
    - Flexible fine-tuning strategies (freeze, partial, full)
    - Custom classification heads for domain-specific tasks
    - Feature extraction for LLM integration
    - Domain adaptation patterns for multimodal applications
    - Quick deployment with small datasets
    """
    
    def __init__(self):
        super().__init__()
        self.name = "TransferLearningModule"
        self.version = "1.0.0"
        self.description = "Transfer learning for domain adaptation and quick model deployment"
        self.base_model = None
        self.model = None
        self.model_history = None
        self.available_backbones = self._initialize_backbones()
        
    def _initialize_backbones(self) -> Dict[str, Dict]:
        """Initialize available pretrained backbone models."""
        return {
            'vgg16': {
                'model_class': VGG16,
                'input_shape': (224, 224, 3),
                'description': 'VGG16 - Good for general image classification',
                'parameters': 138356672,
                'speed': 'slow',
                'accuracy': 'high'
            },
            'vgg19': {
                'model_class': VGG19,
                'input_shape': (224, 224, 3),
                'description': 'VGG19 - Deeper VGG for complex features',
                'parameters': 143667240,
                'speed': 'slow',
                'accuracy': 'high'
            },
            'resnet50': {
                'model_class': ResNet50,
                'input_shape': (224, 224, 3),
                'description': 'ResNet50 - Residual connections for deep learning',
                'parameters': 25636712,
                'speed': 'moderate',
                'accuracy': 'very_high'
            },
            'inceptionv3': {
                'model_class': InceptionV3,
                'input_shape': (299, 299, 3),
                'description': 'InceptionV3 - Multi-scale feature extraction',
                'parameters': 23851784,
                'speed': 'moderate',
                'accuracy': 'very_high'
            },
            'mobilenet': {
                'model_class': MobileNet,
                'input_shape': (224, 224, 3),
                'description': 'MobileNet - Lightweight for mobile deployment',
                'parameters': 4253864,
                'speed': 'very_fast',
                'accuracy': 'moderate'
            },
            'efficientnetb0': {
                'model_class': EfficientNetB0,
                'input_shape': (224, 224, 3),
                'description': 'EfficientNetB0 - Balanced efficiency and accuracy',
                'parameters': 5330571,
                'speed': 'fast',
                'accuracy': 'very_high'
            },
            'densenet121': {
                'model_class': DenseNet121,
                'input_shape': (224, 224, 3),
                'description': 'DenseNet121 - Dense connections for feature reuse',
                'parameters': 8062504,
                'speed': 'moderate',
                'accuracy': 'high'
            }
        }
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute transfer learning model construction.
        
        Args:
            backbone (str): Pretrained backbone model name
            num_classes (int): Number of output classes
            freeze_backbone (bool): Whether to freeze backbone weights (default: True)
            fine_tune_layers (int): Number of layers to unfreeze for fine-tuning (default: 0)
            custom_head (List[Dict]): Custom classification head layers
            input_shape (tuple): Custom input shape (overrides backbone default)
            include_top (bool): Whether to include original top layers (default: False)
            pooling (str): Pooling type for feature extraction ('avg', 'max', None)
            compile_model (bool): Whether to compile the model (default: True)
            
        Returns:
            Dict containing transfer learning model results
        """
        try:
            backbone = kwargs.get('backbone', 'resnet50')
            num_classes = kwargs.get('num_classes', 10)
            freeze_backbone = kwargs.get('freeze_backbone', True)
            fine_tune_layers = kwargs.get('fine_tune_layers', 0)
            custom_head = kwargs.get('custom_head', [])
            input_shape = kwargs.get('input_shape', None)
            include_top = kwargs.get('include_top', False)
            pooling = kwargs.get('pooling', 'avg')
            compile_model = kwargs.get('compile_model', True)
            
            if tf is None or Sequential is None:
                return {
                    'success': False,
                    'error': 'TensorFlow not available for transfer learning',
                    'module': self.name
                }
            
            if backbone not in self.available_backbones:
                return {
                    'success': False,
                    'error': f'Unknown backbone: {backbone}. Available: {list(self.available_backbones.keys())}',
                    'module': self.name
                }
            
            backbone_info = self.available_backbones[backbone]
            model_class = backbone_info['model_class']
            
            # Use custom input shape or backbone default
            if input_shape is None:
                input_shape = backbone_info['input_shape']
            
            # Create base model
            base_model_result = self._create_base_model(
                model_class, input_shape, include_top, pooling
            )
            
            if not base_model_result['success']:
                return base_model_result
            
            self.base_model = base_model_result['base_model']
            
            # Apply freezing strategy
            freeze_result = self._apply_freezing_strategy(freeze_backbone, fine_tune_layers)
            
            # Build complete model with custom head
            model_result = self._build_complete_model(custom_head, num_classes, pooling)
            
            if not model_result['success']:
                return model_result
            
            self.model = model_result['model']
            
            # Compile model if requested
            if compile_model:
                compile_result = self._compile_transfer_model()
                if not compile_result['success']:
                    return compile_result
            
            # Calculate model metrics
            model_metrics = self._calculate_transfer_metrics()
            
            return {
                'success': True,
                'module': self.name,
                'backbone': backbone,
                'backbone_info': backbone_info,
                'transfer_config': {
                    'num_classes': num_classes,
                    'freeze_backbone': freeze_backbone,
                    'fine_tune_layers': fine_tune_layers,
                    'input_shape': input_shape,
                    'pooling': pooling
                },
                'model_metrics': model_metrics,
                'freezing_info': freeze_result,
                'llm_integration': self._get_transfer_llm_integration(backbone),
                'deployment_strategy': self._get_deployment_strategy(backbone_info)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Transfer learning failed: {str(e)}',
                'module': self.name
            }
    
    def _create_base_model(self, model_class, input_shape: Tuple, 
                          include_top: bool, pooling: str) -> Dict[str, Any]:
        """Create the pretrained base model."""
        try:
            # Handle different model classes that might not be available
            if model_class is None:
                return {
                    'success': False,
                    'error': 'Model class not available (TensorFlow applications not installed)'
                }
            
            base_model = model_class(
                weights='imagenet',
                include_top=include_top,
                input_shape=input_shape,
                pooling=pooling if not include_top else None
            )
            
            return {
                'success': True,
                'base_model': base_model,
                'base_info': {
                    'total_layers': len(base_model.layers),
                    'trainable_params': base_model.count_params(),
                    'input_shape': input_shape,
                    'output_shape': base_model.output_shape
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Base model creation failed: {str(e)}'
            }
    
    def _apply_freezing_strategy(self, freeze_backbone: bool, fine_tune_layers: int) -> Dict[str, Any]:
        """Apply freezing strategy to the base model."""
        try:
            if not self.base_model:
                return {
                    'success': False,
                    'error': 'No base model available for freezing'
                }
            
            total_layers = len(self.base_model.layers)
            frozen_layers = 0
            trainable_layers = 0
            
            if freeze_backbone:
                # Freeze all layers initially
                for layer in self.base_model.layers:
                    layer.trainable = False
                    frozen_layers += 1
                
                # Unfreeze specified number of top layers for fine-tuning
                if fine_tune_layers > 0:
                    layers_to_unfreeze = min(fine_tune_layers, total_layers)
                    for layer in self.base_model.layers[-layers_to_unfreeze:]:
                        layer.trainable = True
                        frozen_layers -= 1
                        trainable_layers += 1
            else:
                # Keep all layers trainable
                for layer in self.base_model.layers:
                    layer.trainable = True
                    trainable_layers += 1
            
            return {
                'success': True,
                'freezing_strategy': 'frozen' if freeze_backbone else 'trainable',
                'total_layers': total_layers,
                'frozen_layers': frozen_layers,
                'trainable_layers': trainable_layers,
                'fine_tune_layers': fine_tune_layers,
                'trainable_params': sum([tf.keras.backend.count_params(w) for w in self.base_model.trainable_weights])
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Freezing strategy failed: {str(e)}'
            }
    
    def _build_complete_model(self, custom_head: List[Dict], 
                             num_classes: int, pooling: str) -> Dict[str, Any]:
        """Build complete model with custom classification head."""
        try:
            if not self.base_model:
                return {
                    'success': False,
                    'error': 'No base model available'
                }
            
            # Start with base model
            x = self.base_model.output
            
            # Add global pooling if not included in base model
            if pooling and len(x.shape) > 2:
                if pooling == 'avg':
                    x = GlobalAveragePooling2D()(x)
                elif pooling == 'max':
                    x = tf.keras.layers.GlobalMaxPooling2D()(x)
                else:
                    x = Flatten()(x)
            
            # Add custom head layers or default head
            if custom_head:
                for layer_config in custom_head:
                    layer_type = layer_config['type']
                    
                    if layer_type == 'Dense':
                        x = Dense(
                            units=layer_config['units'],
                            activation=layer_config['activation']
                        )(x)
                    elif layer_type == 'Dropout':
                        x = Dropout(rate=layer_config['rate'])(x)
                    elif layer_type == 'BatchNormalization':
                        x = BatchNormalization()(x)
            else:
                # Default head
                x = Dense(256, activation='relu')(x)
                x = Dropout(0.5)(x)
                x = Dense(128, activation='relu')(x)
                x = Dropout(0.3)(x)
            
            # Final classification layer
            if num_classes == 2:
                predictions = Dense(1, activation='sigmoid')(x)
            else:
                predictions = Dense(num_classes, activation='softmax')(x)
            
            # Create the complete model
            model = Model(inputs=self.base_model.input, outputs=predictions)
            
            return {
                'success': True,
                'model': model,
                'head_info': {
                    'custom_head_layers': len(custom_head) if custom_head else 0,
                    'total_model_layers': len(model.layers),
                    'final_layer_units': num_classes,
                    'activation': 'sigmoid' if num_classes == 2 else 'softmax'
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Complete model building failed: {str(e)}'
            }
    
    def _compile_transfer_model(self) -> Dict[str, Any]:
        """Compile the transfer learning model with appropriate settings."""
        try:
            if not self.model:
                return {
                    'success': False,
                    'error': 'No model available for compilation'
                }
            
            # Determine loss function based on output shape
            output_shape = self.model.output_shape
            
            if output_shape[-1] == 1:
                # Binary classification
                loss = 'binary_crossentropy'
                metrics = ['accuracy']
            else:
                # Multi-class classification
                loss = 'categorical_crossentropy'
                metrics = ['accuracy']
            
            # Use lower learning rate for transfer learning
            optimizer = Adam(learning_rate=0.0001)
            
            self.model.compile(
                optimizer=optimizer,
                loss=loss,
                metrics=metrics
            )
            
            return {
                'success': True,
                'compilation_info': {
                    'optimizer': 'Adam (lr=0.0001)',
                    'loss': loss,
                    'metrics': metrics,
                    'transfer_learning_optimized': True
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model compilation failed: {str(e)}'
            }
    
    def _calculate_transfer_metrics(self) -> Dict[str, Any]:
        """Calculate transfer learning specific metrics."""
        try:
            if not self.model or not self.base_model:
                return {'error': 'Models not available for metrics calculation'}
            
            total_params = self.model.count_params()
            base_params = self.base_model.count_params()
            trainable_params = sum([tf.keras.backend.count_params(w) for w in self.model.trainable_weights])
            
            return {
                'parameter_analysis': {
                    'total_parameters': total_params,
                    'base_model_parameters': base_params,
                    'added_parameters': total_params - base_params,
                    'trainable_parameters': trainable_params,
                    'frozen_parameters': total_params - trainable_params
                },
                'transfer_efficiency': {
                    'parameter_reuse_ratio': base_params / total_params,
                    'new_parameter_ratio': (total_params - base_params) / total_params,
                    'training_efficiency': trainable_params / total_params,
                    'memory_savings': 1 - (trainable_params / total_params)
                },
                'model_complexity': {
                    'total_layers': len(self.model.layers),
                    'base_layers': len(self.base_model.layers),
                    'added_layers': len(self.model.layers) - len(self.base_model.layers),
                    'complexity_category': self._categorize_transfer_complexity(total_params)
                }
            }
            
        except Exception as e:
            return {'error': f'Transfer metrics calculation failed: {str(e)}'}
    
    def _categorize_transfer_complexity(self, total_params: int) -> str:
        """Categorize transfer learning model complexity."""
        if total_params < 1000000:
            return 'lightweight'
        elif total_params < 10000000:
            return 'moderate'
        elif total_params < 50000000:
            return 'heavy'
        else:
            return 'very_heavy'
    
    def _get_transfer_llm_integration(self, backbone: str) -> Dict[str, Any]:
        """Get LLM integration strategies for transfer learning."""
        integration_strategies = {
            'efficientnetb0': {
                'best_for': 'Balanced multimodal LLM applications',
                'feature_extraction': 'Excellent for visual-text fusion',
                'deployment': 'Production-ready efficiency',
                'llm_use_cases': ['Visual question answering', 'Image captioning', 'Multimodal search']
            },
            'mobilenet': {
                'best_for': 'Mobile and edge LLM applications',
                'feature_extraction': 'Fast visual preprocessing',
                'deployment': 'Real-time mobile applications',
                'llm_use_cases': ['Mobile assistants', 'Real-time visual analysis', 'Edge computing']
            },
            'resnet50': {
                'best_for': 'High-accuracy multimodal tasks',
                'feature_extraction': 'Rich visual representations',
                'deployment': 'Server-based LLM systems',
                'llm_use_cases': ['Complex visual reasoning', 'Medical image analysis', 'Scientific applications']
            },
            'vgg16': {
                'best_for': 'Simple visual classification tasks',
                'feature_extraction': 'Traditional CNN features',
                'deployment': 'Straightforward integration',
                'llm_use_cases': ['Basic image classification', 'Content filtering', 'Simple visual routing']
            }
        }
        
        return integration_strategies.get(backbone, {
            'best_for': 'General visual processing',
            'feature_extraction': 'Standard CNN features',
            'deployment': 'Standard server deployment',
            'llm_use_cases': ['General image processing']
        })
    
    def _get_deployment_strategy(self, backbone_info: Dict) -> Dict[str, Any]:
        """Get deployment strategy recommendations."""
        strategy = {
            'recommended_environments': [],
            'optimization_tips': [],
            'scaling_considerations': []
        }
        
        speed = backbone_info.get('speed', 'moderate')
        parameters = backbone_info.get('parameters', 1000000)
        
        if speed == 'very_fast':
            strategy['recommended_environments'] = ['Mobile', 'Edge devices', 'Real-time systems']
            strategy['optimization_tips'] = ['Consider quantization', 'Use TensorFlow Lite']
        elif speed == 'fast':
            strategy['recommended_environments'] = ['Cloud deployment', 'Web applications', 'Batch processing']
            strategy['optimization_tips'] = ['Mixed precision training', 'Model compression']
        else:
            strategy['recommended_environments'] = ['High-performance servers', 'GPU clusters']
            strategy['optimization_tips'] = ['Distributed inference', 'Model parallelism']
        
        if parameters > 20000000:
            strategy['scaling_considerations'] = [
                'Consider model distillation for deployment',
                'Use gradient checkpointing for training',
                'Implement efficient data loading'
            ]
        
        return strategy
    
    def progressive_unfreezing(self, unfreeze_layers: int) -> Dict[str, Any]:
        """
        Progressively unfreeze layers for fine-tuning.
        
        Args:
            unfreeze_layers: Number of additional layers to unfreeze
            
        Returns:
            Dict with unfreezing results
        """
        try:
            if not self.base_model:
                return {
                    'success': False,
                    'error': 'No base model available for progressive unfreezing',
                    'module': self.name
                }
            
            total_layers = len(self.base_model.layers)
            currently_trainable = sum(1 for layer in self.base_model.layers if layer.trainable)
            
            # Find frozen layers from the top
            frozen_layers = []
            for i, layer in enumerate(reversed(self.base_model.layers)):
                if not layer.trainable:
                    frozen_layers.append((total_layers - i - 1, layer))
            
            # Unfreeze requested number of layers
            unfrozen_count = 0
            for layer_idx, layer in frozen_layers[:unfreeze_layers]:
                layer.trainable = True
                unfrozen_count += 1
            
            new_trainable = sum(1 for layer in self.base_model.layers if layer.trainable)
            
            return {
                'success': True,
                'module': self.name,
                'unfreezing_info': {
                    'layers_unfrozen': unfrozen_count,
                    'previously_trainable': currently_trainable,
                    'now_trainable': new_trainable,
                    'total_layers': total_layers,
                    'remaining_frozen': total_layers - new_trainable
                },
                'recommendations': {
                    'learning_rate': 'Reduce learning rate by 10x',
                    'epochs': 'Train for fewer epochs to avoid overfitting',
                    'monitoring': 'Watch for overfitting on validation set'
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Progressive unfreezing failed: {str(e)}',
                'module': self.name
            }
    
    def extract_features(self, images, layer_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract features from transfer learning model for LLM integration.
        
        Args:
            images: Input images
            layer_name: Specific layer to extract from
            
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
                try:
                    feature_extractor = Model(
                        inputs=self.model.input,
                        outputs=self.model.get_layer(layer_name).output
                    )
                except ValueError:
                    return {
                        'success': False,
                        'error': f'Layer {layer_name} not found in model',
                        'module': self.name
                    }
            else:
                # Extract from base model output (before classification head)
                feature_extractor = Model(
                    inputs=self.model.input,
                    outputs=self.base_model.output
                )
            
            features = feature_extractor.predict(images)
            
            return {
                'success': True,
                'module': self.name,
                'features': features,
                'feature_shape': features.shape,
                'extraction_layer': layer_name or 'base_model_output',
                'transfer_learning_features': True,
                'llm_integration_ready': True,
                'usage_recommendations': [
                    'Rich pretrained features ready for LLM fusion',
                    'Suitable for attention mechanisms',
                    'Can be fine-tuned end-to-end with text models'
                ]
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Feature extraction failed: {str(e)}',
                'module': self.name
            }