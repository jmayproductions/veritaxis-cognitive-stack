"""
Neural Builder Module
====================

Universal neural network builder from Veritaxis documentation.
Creates configurable dense neural networks for LLM applications.
"""

from typing import Any, Dict, List, Optional, Union, Tuple
import json
from ..base_module import BaseModule

class NeuralBuilderModule(BaseModule):
    """Universal neural network builder for LLM applications"""
    
    def __init__(self):
        super().__init__(
            name="neural_builder",
            version="1.0.0",
            category="neural"
        )
        self.description = "Universal neural stack builder for LLM embedding and logic applications"
        self.required_inputs = ["architecture_config"]
        self.dependencies = ["tensorflow", "keras"]
        self.tags = ["neural", "tensorflow", "keras", "dense", "architecture", "llm"]
        
        # Default architectures for common LLM tasks
        self.default_architectures = {
            "embedding_refiner": {
                "input_dim": 768,
                "layers": [512, 256, 128],
                "output_dim": 64,
                "activation": "relu",
                "output_activation": "linear",
                "loss": "mse",
                "optimizer": "adam"
            },
            "token_classifier": {
                "input_dim": 128,
                "layers": [64, 32],
                "output_dim": 1,
                "activation": "relu", 
                "output_activation": "sigmoid",
                "loss": "binary_crossentropy",
                "optimizer": "adam"
            },
            "sequence_scorer": {
                "input_dim": 256,
                "layers": [128, 64, 32],
                "output_dim": 1,
                "activation": "relu",
                "output_activation": "sigmoid",
                "loss": "binary_crossentropy",
                "optimizer": "adam"
            },
            "prompt_quality": {
                "input_dim": 512,
                "layers": [256, 128, 64],
                "output_dim": 5,
                "activation": "relu",
                "output_activation": "softmax",
                "loss": "categorical_crossentropy",
                "optimizer": "adam"
            }
        }
        
        # Training configurations
        self.training_configs = {
            "quick": {"epochs": 10, "batch_size": 32, "validation_split": 0.2},
            "standard": {"epochs": 50, "batch_size": 64, "validation_split": 0.2},
            "thorough": {"epochs": 100, "batch_size": 32, "validation_split": 0.3},
            "llm_fine_tune": {"epochs": 20, "batch_size": 16, "validation_split": 0.1}
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute neural network building"""
        try:
            architecture_config = inputs["architecture_config"]
            config = config or {}
            
            # Parse architecture configuration
            parsed_config = self._parse_architecture_config(architecture_config)
            
            # Build the neural network
            model_definition = self._build_neural_network(parsed_config)
            
            # Generate training configuration
            training_config = self._generate_training_config(parsed_config, config)
            
            # Create model summary
            model_summary = self._generate_model_summary(parsed_config, model_definition)
            
            # Generate training code
            training_code = self._generate_training_code(model_definition, training_config)
            
            # Generate usage examples
            usage_examples = self._generate_usage_examples(parsed_config, model_definition)
            
            output = {
                "model_definition": model_definition,
                "training_config": training_config,
                "model_summary": model_summary,
                "training_code": training_code,
                "usage_examples": usage_examples,
                "architecture_type": parsed_config["architecture_type"],
                "estimated_parameters": self._estimate_parameters(parsed_config),
                "recommended_use_cases": self._get_recommended_use_cases(parsed_config)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "neural_building"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _parse_architecture_config(self, config: Union[str, Dict]) -> Dict[str, Any]:
        """Parse architecture configuration"""
        if isinstance(config, str):
            # Use predefined architecture
            if config in self.default_architectures:
                arch_config = self.default_architectures[config].copy()
                arch_config["architecture_type"] = config
                return arch_config
            else:
                raise ValueError(f"Unknown predefined architecture: {config}")
        
        elif isinstance(config, dict):
            # Custom architecture
            arch_config = config.copy()
            arch_config["architecture_type"] = "custom"
            
            # Apply defaults for missing values
            arch_config.setdefault("activation", "relu")
            arch_config.setdefault("output_activation", "sigmoid")
            arch_config.setdefault("loss", "binary_crossentropy")
            arch_config.setdefault("optimizer", "adam")
            arch_config.setdefault("layers", [64, 32])
            
            return arch_config
        
        else:
            raise ValueError("Architecture config must be string (predefined) or dict (custom)")
    
    def _build_neural_network(self, config: Dict) -> Dict[str, Any]:
        """Build neural network definition"""
        layers = []
        
        # Input layer definition
        input_layer = {
            "type": "Dense",
            "units": config["layers"][0],
            "activation": config["activation"],
            "input_shape": f"({config['input_dim']},)",
            "name": "input_layer"
        }
        layers.append(input_layer)
        
        # Hidden layers
        for i, units in enumerate(config["layers"][1:], 1):
            hidden_layer = {
                "type": "Dense",
                "units": units,
                "activation": config["activation"],
                "name": f"hidden_layer_{i}"
            }
            layers.append(hidden_layer)
        
        # Output layer
        output_layer = {
            "type": "Dense",
            "units": config["output_dim"],
            "activation": config["output_activation"],
            "name": "output_layer"
        }
        layers.append(output_layer)
        
        # Compile configuration
        compile_config = {
            "optimizer": config["optimizer"],
            "loss": config["loss"],
            "metrics": self._get_appropriate_metrics(config["loss"])
        }
        
        # Generate TensorFlow/Keras code
        tf_code = self._generate_tensorflow_code(layers, compile_config)
        
        return {
            "layers": layers,
            "compile_config": compile_config,
            "tensorflow_code": tf_code,
            "layer_count": len(layers),
            "total_units": sum(layer["units"] for layer in layers)
        }
    
    def _generate_tensorflow_code(self, layers: List[Dict], compile_config: Dict) -> str:
        """Generate TensorFlow/Keras code for the model"""
        code_lines = [
            "from tensorflow.keras.models import Sequential",
            "from tensorflow.keras.layers import Dense",
            "",
            "# Create the model",
            "model = Sequential()",
            ""
        ]
        
        # Add layers
        for i, layer in enumerate(layers):
            if i == 0:  # First layer with input_shape
                code_lines.append(
                    f"model.add(Dense({layer['units']}, activation='{layer['activation']}', "
                    f"input_shape={layer['input_shape']}, name='{layer['name']}'))"
                )
            else:
                code_lines.append(
                    f"model.add(Dense({layer['units']}, activation='{layer['activation']}', "
                    f"name='{layer['name']}'))"
                )
        
        # Add compilation
        code_lines.extend([
            "",
            "# Compile the model",
            f"model.compile(",
            f"    optimizer='{compile_config['optimizer']}',",
            f"    loss='{compile_config['loss']}',",
            f"    metrics={compile_config['metrics']}",
            ")"
        ])
        
        return "\n".join(code_lines)
    
    def _generate_training_config(self, arch_config: Dict, config: Dict) -> Dict[str, Any]:
        """Generate training configuration"""
        training_type = config.get("training_type", "standard")
        
        if training_type in self.training_configs:
            base_config = self.training_configs[training_type].copy()
        else:
            base_config = self.training_configs["standard"].copy()
        
        # Override with custom config
        base_config.update(config.get("training_overrides", {}))
        
        # Add callbacks based on architecture type
        callbacks = []
        if arch_config["architecture_type"] in ["embedding_refiner", "llm_fine_tune"]:
            callbacks.extend([
                "EarlyStopping(patience=10, restore_best_weights=True)",
                "ReduceLROnPlateau(factor=0.5, patience=5)"
            ])
        
        base_config["callbacks"] = callbacks
        
        return base_config
    
    def _generate_training_code(self, model_def: Dict, training_config: Dict) -> str:
        """Generate training code"""
        code_lines = [
            "# Training configuration",
            f"epochs = {training_config['epochs']}",
            f"batch_size = {training_config['batch_size']}",
            f"validation_split = {training_config['validation_split']}",
            ""
        ]
        
        if training_config.get("callbacks"):
            code_lines.extend([
                "# Import callbacks",
                "from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau",
                "",
                "# Setup callbacks",
                "callbacks = ["
            ])
            for callback in training_config["callbacks"]:
                code_lines.append(f"    {callback},")
            code_lines.extend(["]", ""])
        
        # Training code
        training_call = [
            "# Train the model",
            "history = model.fit(",
            "    X_train, y_train,",
            "    epochs=epochs,",
            "    batch_size=batch_size,",
            "    validation_split=validation_split,"
        ]
        
        if training_config.get("callbacks"):
            training_call.append("    callbacks=callbacks,")
        
        training_call.extend([
            "    verbose=1",
            ")"
        ])
        
        code_lines.extend(training_call)
        
        return "\n".join(code_lines)
    
    def _generate_model_summary(self, config: Dict, model_def: Dict) -> Dict[str, Any]:
        """Generate model summary information"""
        return {
            "architecture_type": config["architecture_type"],
            "input_dimension": config["input_dim"],
            "output_dimension": config["output_dim"],
            "hidden_layers": len(config["layers"]) - 1,
            "total_layers": len(model_def["layers"]),
            "total_units": model_def["total_units"],
            "activation_function": config["activation"],
            "output_activation": config["output_activation"],
            "loss_function": config["loss"],
            "optimizer": config["optimizer"]
        }
    
    def _generate_usage_examples(self, config: Dict, model_def: Dict) -> List[Dict[str, str]]:
        """Generate usage examples for the model"""
        examples = []
        
        # Basic usage
        basic_example = {
            "title": "Basic Model Usage",
            "code": f"""
# Load your data
X_train = your_training_data  # Shape: (samples, {config['input_dim']})
y_train = your_target_data    # Shape: (samples, {config['output_dim']})

# Create and train model
{model_def['tensorflow_code']}

# Train the model
model.fit(X_train, y_train, epochs=50, batch_size=32)

# Make predictions
predictions = model.predict(X_test)
"""
        }
        examples.append(basic_example)
        
        # Architecture-specific examples
        if config["architecture_type"] == "embedding_refiner":
            embedding_example = {
                "title": "LLM Embedding Refinement",
                "code": """
# Use for refining LLM embeddings
original_embeddings = model.encode(text_inputs)  # Shape: (n, 768)
refined_embeddings = model.predict(original_embeddings)  # Shape: (n, 64)

# Use refined embeddings for similarity search
similarities = cosine_similarity(refined_embeddings)
"""
            }
            examples.append(embedding_example)
        
        elif config["architecture_type"] == "token_classifier":
            token_example = {
                "title": "Token Classification",
                "code": """
# Use for token-level classification
token_features = extract_token_features(text)  # Shape: (tokens, 128)
token_scores = model.predict(token_features)   # Shape: (tokens, 1)

# Filter tokens by score
important_tokens = tokens[token_scores > 0.5]
"""
            }
            examples.append(token_example)
        
        return examples
    
    def _get_appropriate_metrics(self, loss_function: str) -> List[str]:
        """Get appropriate metrics for loss function"""
        if loss_function in ["binary_crossentropy"]:
            return ["accuracy", "precision", "recall"]
        elif loss_function in ["categorical_crossentropy", "sparse_categorical_crossentropy"]:
            return ["accuracy", "top_k_categorical_accuracy"]
        elif loss_function in ["mse", "mae"]:
            return ["mae", "mse"]
        else:
            return ["accuracy"]
    
    def _estimate_parameters(self, config: Dict) -> int:
        """Estimate number of trainable parameters"""
        total_params = 0
        
        # First layer
        total_params += (config["input_dim"] + 1) * config["layers"][0]
        
        # Hidden layers
        for i in range(len(config["layers"]) - 1):
            total_params += (config["layers"][i] + 1) * config["layers"][i + 1]
        
        # Output layer
        total_params += (config["layers"][-1] + 1) * config["output_dim"]
        
        return total_params
    
    def _get_recommended_use_cases(self, config: Dict) -> List[str]:
        """Get recommended use cases for this architecture"""
        if config["architecture_type"] == "embedding_refiner":
            return [
                "LLM embedding dimensionality reduction",
                "Semantic similarity optimization",
                "Feature compression for downstream tasks"
            ]
        elif config["architecture_type"] == "token_classifier":
            return [
                "Token importance scoring",
                "Attention weight prediction",
                "Token filtering for prompt optimization"
            ]
        elif config["architecture_type"] == "sequence_scorer":
            return [
                "Sequence quality assessment",
                "Output ranking and selection",
                "Prompt quality evaluation"
            ]
        elif config["architecture_type"] == "prompt_quality":
            return [
                "Multi-class prompt classification",
                "Quality tier assignment",
                "Prompt routing and selection"
            ]
        else:
            return [
                "General classification tasks",
                "Feature learning and representation",
                "Custom neural processing"
            ]
    
    def build_model_function(self, config: Dict) -> str:
        """Generate reusable model building function"""
        function_code = f"""
def build_neural_model(input_dim={config['input_dim']}, layers={config['layers']}, output_dim={config['output_dim']}):
    '''
    Build neural network for {config['architecture_type']} tasks
    
    Args:
        input_dim: Input dimension
        layers: List of hidden layer sizes
        output_dim: Output dimension
    
    Returns:
        Compiled Keras model
    '''
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Dense
    
    model = Sequential()
    model.add(Dense(layers[0], activation='{config['activation']}', input_shape=(input_dim,)))
    
    for units in layers[1:]:
        model.add(Dense(units, activation='{config['activation']}'))
    
    model.add(Dense(output_dim, activation='{config['output_activation']}'))
    
    model.compile(
        optimizer='{config['optimizer']}',
        loss='{config['loss']}',
        metrics={self._get_appropriate_metrics(config['loss'])}
    )
    
    return model
"""
        return function_code
    
    def get_neural_report(self, neural_data: Dict) -> str:
        """Generate human-readable neural architecture report"""
        summary = neural_data["model_summary"]
        
        report = f"""
Neural Network Architecture Report
=================================
Architecture Type: {summary['architecture_type']}
Input Dimension: {summary['input_dimension']}
Output Dimension: {summary['output_dimension']}
Hidden Layers: {summary['hidden_layers']}
Total Parameters: ~{neural_data['estimated_parameters']:,}

Layer Configuration:
- Activation: {summary['activation_function']}
- Output Activation: {summary['output_activation']}
- Loss Function: {summary['loss_function']}
- Optimizer: {summary['optimizer']}

Recommended Use Cases:
{chr(10).join(f"• {use_case}" for use_case in neural_data['recommended_use_cases'])}

Training Configuration:
- Epochs: {neural_data['training_config']['epochs']}
- Batch Size: {neural_data['training_config']['batch_size']}
- Validation Split: {neural_data['training_config']['validation_split']}
"""
        return report