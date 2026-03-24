"""
RNN Builder Module for Veritaxis Chain Mesh
From Chapter 10: Deep Learning with TensorFlow & Keras (Advanced)

Provides Recurrent Neural Network construction capabilities for sequence
memory, response pattern modeling, and long context window processing
in LLM operations.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from ..base_module import BaseModule

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import (
        SimpleRNN, LSTM, GRU, Dense, Dropout, 
        Bidirectional, TimeDistributed, Embedding
    )
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    import numpy as np
except ImportError:
    tf = None
    Sequential = None


class RNNBuilderModule(BaseModule):
    """
    RNN architecture builder module for sequence processing in Veritaxis chain mesh.
    
    Capabilities:
    - Multiple RNN types (SimpleRNN, LSTM, GRU)
    - Bidirectional RNN configurations
    - Sequence-to-sequence architectures
    - Long context window memory systems
    - Response pattern modeling
    - Temporal dependency learning for LLM enhancement
    """
    
    def __init__(self):
        super().__init__()
        self.name = "RNNBuilderModule"
        self.version = "1.0.0"
        self.description = "RNN architecture builder for sequence memory and pattern modeling"
        self.model = None
        self.model_history = None
        self.architecture_templates = self._initialize_templates()
        
    def _initialize_templates(self) -> Dict[str, Dict]:
        """Initialize predefined RNN architecture templates."""
        return {
            'simple_rnn': {
                'description': 'Basic RNN for simple sequence modeling',
                'layers': [
                    {'type': 'SimpleRNN', 'units': 50, 'activation': 'relu', 'return_sequences': False},
                    {'type': 'Dense', 'units': 1, 'activation': 'linear'}
                ]
            },
            'lstm_basic': {
                'description': 'Basic LSTM for sequence classification/regression',
                'layers': [
                    {'type': 'LSTM', 'units': 64, 'return_sequences': False},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'Dense', 'units': 32, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 1, 'activation': 'sigmoid'}
                ]
            },
            'lstm_stacked': {
                'description': 'Stacked LSTM for complex sequence learning',
                'layers': [
                    {'type': 'LSTM', 'units': 128, 'return_sequences': True},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'LSTM', 'units': 64, 'return_sequences': False},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 1, 'activation': 'sigmoid'}
                ]
            },
            'bidirectional_lstm': {
                'description': 'Bidirectional LSTM for context-aware processing',
                'layers': [
                    {'type': 'Bidirectional', 'layer': 'LSTM', 'units': 64, 'return_sequences': True},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'Bidirectional', 'layer': 'LSTM', 'units': 32, 'return_sequences': False},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 1, 'activation': 'sigmoid'}
                ]
            },
            'gru_efficient': {
                'description': 'GRU for efficient sequence processing',
                'layers': [
                    {'type': 'GRU', 'units': 96, 'return_sequences': True},
                    {'type': 'Dropout', 'rate': 0.25},
                    {'type': 'GRU', 'units': 48, 'return_sequences': False},
                    {'type': 'Dense', 'units': 32, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 1, 'activation': 'sigmoid'}
                ]
            },
            'seq2seq_basic': {
                'description': 'Sequence-to-sequence for text generation/translation',
                'layers': [
                    {'type': 'LSTM', 'units': 256, 'return_sequences': True},
                    {'type': 'LSTM', 'units': 256, 'return_sequences': True},
                    {'type': 'TimeDistributed', 'layer': 'Dense', 'units': 1000, 'activation': 'softmax'}
                ]
            },
            'llm_context_memory': {
                'description': 'Long context window memory for LLM enhancement',
                'layers': [
                    {'type': 'LSTM', 'units': 512, 'return_sequences': True},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'LSTM', 'units': 256, 'return_sequences': True},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'LSTM', 'units': 128, 'return_sequences': False},
                    {'type': 'Dense', 'units': 256, 'activation': 'tanh'},
                    {'type': 'Dense', 'units': 128, 'activation': 'relu'}
                ]
            },
            'response_pattern_analyzer': {
                'description': 'RNN for analyzing response patterns and consistency',
                'layers': [
                    {'type': 'Bidirectional', 'layer': 'GRU', 'units': 128, 'return_sequences': True},
                    {'type': 'Dropout', 'rate': 0.3},
                    {'type': 'LSTM', 'units': 64, 'return_sequences': False},
                    {'type': 'Dense', 'units': 64, 'activation': 'relu'},
                    {'type': 'Dropout', 'rate': 0.2},
                    {'type': 'Dense', 'units': 32, 'activation': 'relu'},
                    {'type': 'Dense', 'units': 3, 'activation': 'softmax'}  # Pattern categories
                ]
            }
        }
        
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute RNN architecture construction.
        
        Args:
            template (str): Architecture template name or 'custom'
            input_shape (tuple): Input sequence shape (timesteps, features)
            output_units (int): Number of output units (default: 1)
            custom_layers (List[Dict]): Custom layer specifications
            compile_model (bool): Whether to compile the model (default: True)
            optimizer (str): Optimizer name (default: 'adam')
            loss (str): Loss function (default: 'mse')
            metrics (List[str]): Metrics to track (default: ['accuracy'])
            
        Returns:
            Dict containing model construction results and architecture info
        """
        try:
            template = kwargs.get('template', 'lstm_basic')
            input_shape = kwargs.get('input_shape', (10, 1))
            output_units = kwargs.get('output_units', 1)
            custom_layers = kwargs.get('custom_layers', [])
            compile_model = kwargs.get('compile_model', True)
            optimizer = kwargs.get('optimizer', 'adam')
            loss = kwargs.get('loss', 'mse')
            metrics = kwargs.get('metrics', ['mae'])
            
            if tf is None or Sequential is None:
                return {
                    'success': False,
                    'error': 'TensorFlow not available for RNN construction',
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
                description = 'Custom RNN architecture'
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
            model_result = self._build_rnn_model(layers_config, input_shape, output_units)
            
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
                'output_units': output_units,
                'model_compiled': compile_model,
                'architecture_info': model_result['architecture_info'],
                'model_metrics': model_metrics,
                'llm_integration': self._get_llm_integration_info(template),
                'sequence_capabilities': self._get_sequence_capabilities(template)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'RNN construction failed: {str(e)}',
                'module': self.name
            }
    
    def _build_rnn_model(self, layers_config: List[Dict], input_shape: Tuple, output_units: int) -> Dict[str, Any]:
        """Build RNN model from layer configuration."""
        try:
            model = Sequential()
            layer_count = 0
            rnn_layers = 0
            dense_layers = 0
            memory_units = 0
            
            for i, layer_config in enumerate(layers_config):
                layer_type = layer_config['type']
                layer_count += 1
                
                if layer_type == 'SimpleRNN':
                    if i == 0:  # First layer needs input_shape
                        model.add(SimpleRNN(
                            units=layer_config['units'],
                            activation=layer_config.get('activation', 'tanh'),
                            return_sequences=layer_config.get('return_sequences', False),
                            input_shape=input_shape
                        ))
                    else:
                        model.add(SimpleRNN(
                            units=layer_config['units'],
                            activation=layer_config.get('activation', 'tanh'),
                            return_sequences=layer_config.get('return_sequences', False)
                        ))
                    rnn_layers += 1
                    memory_units += layer_config['units']
                    
                elif layer_type == 'LSTM':
                    if i == 0:
                        model.add(LSTM(
                            units=layer_config['units'],
                            return_sequences=layer_config.get('return_sequences', False),
                            input_shape=input_shape
                        ))
                    else:
                        model.add(LSTM(
                            units=layer_config['units'],
                            return_sequences=layer_config.get('return_sequences', False)
                        ))
                    rnn_layers += 1
                    memory_units += layer_config['units']
                    
                elif layer_type == 'GRU':
                    if i == 0:
                        model.add(GRU(
                            units=layer_config['units'],
                            return_sequences=layer_config.get('return_sequences', False),
                            input_shape=input_shape
                        ))
                    else:
                        model.add(GRU(
                            units=layer_config['units'],
                            return_sequences=layer_config.get('return_sequences', False)
                        ))
                    rnn_layers += 1
                    memory_units += layer_config['units']
                    
                elif layer_type == 'Bidirectional':
                    rnn_layer_type = layer_config['layer']
                    units = layer_config['units']
                    
                    if rnn_layer_type == 'LSTM':
                        rnn_layer = LSTM(units, return_sequences=layer_config.get('return_sequences', False))
                    elif rnn_layer_type == 'GRU':
                        rnn_layer = GRU(units, return_sequences=layer_config.get('return_sequences', False))
                    else:
                        rnn_layer = SimpleRNN(units, return_sequences=layer_config.get('return_sequences', False))
                    
                    if i == 0:
                        model.add(Bidirectional(rnn_layer, input_shape=input_shape))
                    else:
                        model.add(Bidirectional(rnn_layer))
                    
                    rnn_layers += 1
                    memory_units += units * 2  # Bidirectional doubles the units
                    
                elif layer_type == 'Dense':
                    units = layer_config['units']
                    # Adjust final layer for output units
                    if i == len(layers_config) - 1:  # Last layer
                        units = output_units
                    model.add(Dense(units=units, activation=layer_config['activation']))
                    dense_layers += 1
                    
                elif layer_type == 'Dropout':
                    model.add(Dropout(rate=layer_config['rate']))
                    
                elif layer_type == 'TimeDistributed':
                    # For sequence-to-sequence models
                    inner_layer_type = layer_config['layer']
                    if inner_layer_type == 'Dense':
                        model.add(TimeDistributed(Dense(
                            units=layer_config['units'],
                            activation=layer_config['activation']
                        )))
                    dense_layers += 1
            
            # Calculate total parameters
            total_params = model.count_params()
            trainable_params = sum([tf.keras.backend.count_params(w) for w in model.trainable_weights])
            
            return {
                'success': True,
                'model': model,
                'architecture_info': {
                    'total_layers': layer_count,
                    'rnn_layers': rnn_layers,
                    'dense_layers': dense_layers,
                    'total_memory_units': memory_units,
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
        """Compile the RNN model."""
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
            
            # Estimate model complexity for sequence processing
            complexity_score = self._estimate_sequence_complexity(total_params)
            memory_estimate = total_params * 4 / (1024 * 1024)  # Rough MB estimate
            
            return {
                'parameter_count': {
                    'total': total_params,
                    'trainable': trainable_params,
                    'non_trainable': total_params - trainable_params
                },
                'sequence_metrics': {
                    'complexity_score': complexity_score,
                    'memory_estimate_mb': memory_estimate,
                    'inference_speed_category': self._categorize_sequence_speed(total_params),
                    'context_capacity': self._estimate_context_capacity()
                },
                'architecture_efficiency': {
                    'params_per_layer': total_params / len(self.model.layers) if self.model.layers else 0,
                    'model_depth': len(self.model.layers),
                    'memory_efficiency': self._calculate_memory_efficiency()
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
    
    def _estimate_sequence_complexity(self, total_params: int) -> str:
        """Estimate sequence processing complexity."""
        if total_params < 50000:
            return 'low'
        elif total_params < 500000:
            return 'medium'
        elif total_params < 2000000:
            return 'high'
        else:
            return 'very_high'
    
    def _categorize_sequence_speed(self, total_params: int) -> str:
        """Categorize expected sequence processing speed."""
        if total_params < 100000:
            return 'fast'
        elif total_params < 1000000:
            return 'moderate'
        elif total_params < 5000000:
            return 'slow'
        else:
            return 'very_slow'
    
    def _estimate_context_capacity(self) -> str:
        """Estimate context window capacity."""
        if not self.model:
            return 'unknown'
        
        # Count RNN layers and their units
        rnn_units = 0
        for layer in self.model.layers:
            if hasattr(layer, 'units'):
                if any(rnn_type in str(type(layer)) for rnn_type in ['LSTM', 'GRU', 'SimpleRNN']):
                    rnn_units += layer.units
                elif hasattr(layer, 'layer') and hasattr(layer.layer, 'units'):  # Bidirectional
                    rnn_units += layer.layer.units * 2
        
        if rnn_units < 100:
            return 'short'
        elif rnn_units < 500:
            return 'medium'
        elif rnn_units < 1000:
            return 'long'
        else:
            return 'very_long'
    
    def _calculate_memory_efficiency(self) -> float:
        """Calculate memory efficiency ratio."""
        try:
            if not self.model:
                return 0.0
            
            total_params = self.model.count_params()
            layer_count = len(self.model.layers)
            
            # Simple efficiency metric: parameters per layer
            return min(1.0, 100000 / (total_params / layer_count)) if layer_count > 0 else 0.0
            
        except Exception:
            return 0.0
    
    def _get_llm_integration_info(self, template: str) -> Dict[str, Any]:
        """Get LLM integration information for the RNN architecture."""
        integration_map = {
            'llm_context_memory': {
                'primary_use': 'Long context window memory enhancement for LLMs',
                'output_features': 'Context-aware memory representations',
                'integration_points': ['Context encoding', 'Memory attention', 'Long-range dependencies'],
                'llm_compatibility': 'very_high',
                'context_capacity': 'very_long'
            },
            'response_pattern_analyzer': {
                'primary_use': 'Analyze and classify LLM response patterns',
                'output_features': 'Pattern classification and consistency scores',
                'integration_points': ['Response monitoring', 'Quality assessment', 'Pattern detection'],
                'llm_compatibility': 'high',
                'context_capacity': 'medium'
            },
            'bidirectional_lstm': {
                'primary_use': 'Context-aware sequence processing',
                'output_features': 'Bidirectional context representations',
                'integration_points': ['Input preprocessing', 'Context understanding'],
                'llm_compatibility': 'high',
                'context_capacity': 'long'
            },
            'seq2seq_basic': {
                'primary_use': 'Sequence-to-sequence generation tasks',
                'output_features': 'Generated sequences',
                'integration_points': ['Text generation', 'Translation', 'Summarization'],
                'llm_compatibility': 'medium',
                'context_capacity': 'medium'
            }
        }
        
        return integration_map.get(template, {
            'primary_use': 'General sequence processing',
            'output_features': 'Sequence representations',
            'integration_points': ['Sequence modeling'],
            'llm_compatibility': 'medium',
            'context_capacity': 'short'
        })
    
    def _get_sequence_capabilities(self, template: str) -> Dict[str, Any]:
        """Get sequence processing capabilities."""
        capabilities_map = {
            'llm_context_memory': {
                'max_sequence_length': 'very_long',
                'memory_type': 'long_term',
                'processing_direction': 'forward',
                'temporal_modeling': 'excellent',
                'use_cases': ['Long document processing', 'Multi-turn conversations', 'Context preservation']
            },
            'bidirectional_lstm': {
                'max_sequence_length': 'long',
                'memory_type': 'bidirectional',
                'processing_direction': 'both',
                'temporal_modeling': 'excellent',
                'use_cases': ['Context understanding', 'Sentiment analysis', 'Named entity recognition']
            },
            'lstm_stacked': {
                'max_sequence_length': 'medium',
                'memory_type': 'hierarchical',
                'processing_direction': 'forward',
                'temporal_modeling': 'very_good',
                'use_cases': ['Complex pattern recognition', 'Time series forecasting', 'Language modeling']
            },
            'gru_efficient': {
                'max_sequence_length': 'medium',
                'memory_type': 'efficient',
                'processing_direction': 'forward',
                'temporal_modeling': 'good',
                'use_cases': ['Fast sequence processing', 'Real-time applications', 'Resource-constrained environments']
            }
        }
        
        return capabilities_map.get(template, {
            'max_sequence_length': 'short',
            'memory_type': 'basic',
            'processing_direction': 'forward',
            'temporal_modeling': 'basic',
            'use_cases': ['Simple sequence tasks']
        })
    
    def train_model(self, X_train, y_train, X_val=None, y_val=None, **kwargs) -> Dict[str, Any]:
        """
        Train the RNN model.
        
        Args:
            X_train: Training sequences
            y_train: Training targets
            X_val: Validation sequences
            y_val: Validation targets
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
            
            epochs = kwargs.get('epochs', 50)
            batch_size = kwargs.get('batch_size', 32)
            callbacks = kwargs.get('callbacks', [])
            
            # Add default callbacks if none provided
            if not callbacks:
                callbacks = [
                    EarlyStopping(patience=10, restore_best_weights=True),
                    ReduceLROnPlateau(factor=0.2, patience=5)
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
                    'final_metric': history.history.get(list(history.history.keys())[1], [0])[-1] if len(history.history.keys()) > 1 else 0,
                    'best_val_loss': min(history.history.get('val_loss', [float('inf')])),
                    'convergence_epoch': self._find_convergence_epoch(history.history['loss'])
                },
                'training_history': dict(history.history),
                'sequence_learning_analysis': self._analyze_sequence_learning(history.history)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Model training failed: {str(e)}',
                'module': self.name
            }
    
    def _find_convergence_epoch(self, loss_history: List[float]) -> int:
        """Find the epoch where the model converged."""
        if len(loss_history) < 5:
            return len(loss_history)
        
        # Look for plateau in loss (small changes over last 5 epochs)
        for i in range(4, len(loss_history)):
            recent_losses = loss_history[i-4:i+1]
            if max(recent_losses) - min(recent_losses) < 0.01 * loss_history[0]:
                return i + 1
        
        return len(loss_history)
    
    def _analyze_sequence_learning(self, history: Dict) -> Dict[str, Any]:
        """Analyze sequence learning patterns from training history."""
        try:
            analysis = {
                'learning_stability': 'unknown',
                'convergence_quality': 'unknown',
                'overfitting_risk': 'unknown'
            }
            
            if 'loss' in history and len(history['loss']) > 10:
                losses = history['loss']
                
                # Analyze learning stability
                loss_variance = np.var(losses[-10:])
                if loss_variance < 0.001:
                    analysis['learning_stability'] = 'stable'
                elif loss_variance < 0.01:
                    analysis['learning_stability'] = 'moderate'
                else:
                    analysis['learning_stability'] = 'unstable'
                
                # Analyze convergence
                improvement = (losses[0] - losses[-1]) / losses[0]
                if improvement > 0.8:
                    analysis['convergence_quality'] = 'excellent'
                elif improvement > 0.5:
                    analysis['convergence_quality'] = 'good'
                elif improvement > 0.2:
                    analysis['convergence_quality'] = 'fair'
                else:
                    analysis['convergence_quality'] = 'poor'
                
                # Check overfitting
                if 'val_loss' in history and len(history['val_loss']) > 5:
                    train_loss_final = losses[-5:]
                    val_loss_final = history['val_loss'][-5:]
                    
                    avg_train = np.mean(train_loss_final)
                    avg_val = np.mean(val_loss_final)
                    
                    if avg_val > avg_train * 1.5:
                        analysis['overfitting_risk'] = 'high'
                    elif avg_val > avg_train * 1.2:
                        analysis['overfitting_risk'] = 'moderate'
                    else:
                        analysis['overfitting_risk'] = 'low'
            
            return analysis
            
        except Exception:
            return {
                'learning_stability': 'unknown',
                'convergence_quality': 'unknown',
                'overfitting_risk': 'unknown'
            }