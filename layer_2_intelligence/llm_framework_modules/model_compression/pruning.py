"""
Pruning Module
==============

Model pruning techniques for removing redundant parameters.
"""

from enum import Enum
from typing import Any, Optional, Dict, Callable
from dataclasses import dataclass


class PruningStrategy(Enum):
    """Pruning strategies"""
    MAGNITUDE = "magnitude"           # Prune by weight magnitude
    GRADIENT = "gradient"             # Prune by gradient information
    STRUCTURED = "structured"         # Remove entire structures (filters, channels)
    UNSTRUCTURED = "unstructured"     # Remove individual weights
    LOTTERY_TICKET = "lottery_ticket" # Iterative magnitude pruning
    MOVEMENT = "movement"             # Prune by weight movement during training


class SparsityLevel(Enum):
    """Target sparsity levels"""
    LOW = 0.25        # 25% sparsity
    MEDIUM = 0.50     # 50% sparsity
    HIGH = 0.75       # 75% sparsity
    VERY_HIGH = 0.90  # 90% sparsity
    CUSTOM = -1       # Custom sparsity


@dataclass
class PruningConfig:
    """Configuration for pruning"""
    strategy: PruningStrategy
    sparsity_target: float
    iterative: bool = True
    num_iterations: int = 5
    fine_tune_epochs: int = 3
    exclude_layers: list = None
    importance_metric: Optional[Callable] = None
    
    def __post_init__(self):
        if self.exclude_layers is None:
            self.exclude_layers = []


class PruningEngine:
    """
    Engine for applying pruning to models.
    
    Supports:
    - Magnitude-based pruning
    - Structured pruning (filters, channels)
    - Unstructured pruning (individual weights)
    - Iterative pruning with fine-tuning
    """
    
    def __init__(self, config: Optional[PruningConfig] = None):
        """
        Initialize pruning engine.
        
        Args:
            config: Pruning configuration
        """
        self.config = config or PruningConfig(
            strategy=PruningStrategy.MAGNITUDE,
            sparsity_target=0.5
        )
        self.pruning_masks = {}
        
    def prune_model(self, model: Any) -> Any:
        """
        Apply pruning to model.
        
        Args:
            model: Model to prune
            
        Returns:
            Pruned model
        """
        import copy
        pruned_model = copy.deepcopy(model)
        strategy = self.config.strategy
        sparsity = self.config.sparsity_target
        
        if strategy == PruningStrategy.MAGNITUDE:
            # Magnitude-based unstructured pruning
            unstructured = UnstructuredPruning(sparsity=sparsity)
            pruned_model = unstructured.magnitude_prune(pruned_model)
            
        elif strategy == PruningStrategy.GRADIENT:
            # Gradient-based unstructured pruning
            unstructured = UnstructuredPruning(sparsity=sparsity)
            # In practice would have gradients, here we use magnitude as proxy
            pruned_model = unstructured.gradient_prune(pruned_model, gradients={})
            
        elif strategy == PruningStrategy.STRUCTURED:
            # Structured pruning (entire filters)
            structured = StructuredPruning(sparsity=sparsity)
            num_filters = int(sparsity * 10)  # Heuristic for number of filters to remove
            pruned_model = structured.prune_filters(pruned_model, num_filters=num_filters)
            
        elif strategy == PruningStrategy.UNSTRUCTURED:
            # Unstructured pruning (individual weights)
            unstructured = UnstructuredPruning(sparsity=sparsity)
            pruned_model = unstructured.magnitude_prune(pruned_model)
            
        elif strategy == PruningStrategy.LOTTERY_TICKET:
            # Lottery ticket hypothesis - iterative magnitude pruning
            pruned_model = self.iterative_prune(model, train_function=None)
            
        elif strategy == PruningStrategy.MOVEMENT:
            # Movement pruning - track weight movement during training
            # Falls back to magnitude pruning without training history
            unstructured = UnstructuredPruning(sparsity=sparsity)
            pruned_model = unstructured.magnitude_prune(pruned_model)
            
        else:
            raise ValueError(f"Unsupported pruning strategy: {strategy}")
        
        return pruned_model
        
    def compute_importance_scores(self, model: Any) -> Dict[str, Any]:
        """
        Compute importance scores for parameters.
        
        Args:
            model: Model to analyze
            
        Returns:
            Importance scores per layer/parameter
        """
        import numpy as np
        importance_scores = {}
        
        if hasattr(model, 'state_dict'):
            state_dict = model.state_dict()
            
            for name, param in state_dict.items():
                if 'weight' in name and hasattr(param, 'data'):
                    # Compute importance metrics
                    weights = param.data.cpu().numpy() if hasattr(param.data, 'cpu') else np.array(param.data)
                    
                    # Multiple importance metrics
                    l1_norm = float(np.abs(weights).mean())
                    l2_norm = float(np.sqrt((weights ** 2).mean()))
                    max_magnitude = float(np.abs(weights).max())
                    std_dev = float(np.std(weights))
                    
                    importance_scores[name] = {
                        'l1_norm': l1_norm,
                        'l2_norm': l2_norm,
                        'max_magnitude': max_magnitude,
                        'std_dev': std_dev,
                        'combined': (l1_norm + l2_norm + max_magnitude) / 3.0
                    }
        
        return importance_scores
        
    def iterative_prune(
        self,
        model: Any,
        train_function: Optional[Callable] = None
    ) -> Any:
        """
        Apply iterative pruning with fine-tuning.
        
        Args:
            model: Model to prune
            train_function: Function to fine-tune between iterations
            
        Returns:
            Pruned and fine-tuned model
        """
        import copy
        current_model = copy.deepcopy(model)
        
        # Calculate sparsity increase per iteration (3 iterations by default)
        iterations = 3
        target_sparsity = self.config.sparsity_target
        sparsity_per_iter = target_sparsity / iterations
        
        for i in range(iterations):
            current_sparsity = sparsity_per_iter * (i + 1)
            
            # Prune to current sparsity level
            unstructured = UnstructuredPruning(sparsity=current_sparsity)
            current_model = unstructured.magnitude_prune(current_model)
            
            # Fine-tune if training function provided
            if train_function is not None:
                current_model = train_function(current_model)
            # Otherwise, skip fine-tuning (model will be less accurate)
        
        return current_model


class StructuredPruning:
    """
    Structured pruning - removes entire structures.
    
    Benefits:
    - Hardware friendly
    - Actual speedup without special kernels
    - Maintains regular structure
    
    Targets:
    - Filters in CNNs
    - Attention heads in transformers
    - Entire layers
    """
    
    def __init__(self, sparsity: float = 0.5):
        """
        Initialize structured pruner.
        
        Args:
            sparsity: Target sparsity (0.0 to 1.0)
        """
        self.sparsity = sparsity
        
    def prune_filters(self, model: Any, num_filters: int) -> Any:
        """Remove filters based on importance"""
        import copy
        import numpy as np
        pruned_model = copy.deepcopy(model)
        
        if hasattr(pruned_model, 'state_dict'):
            state_dict = pruned_model.state_dict()
            
            for name, param in state_dict.items():
                # Target convolutional layers
                if ('conv' in name.lower() or 'linear' in name.lower()) and 'weight' in name:
                    if hasattr(param, 'data'):
                        weights = param.data.cpu().numpy() if hasattr(param.data, 'cpu') else np.array(param.data)
                        
                        # For conv layers: shape [out_channels, in_channels, h, w]
                        # For linear layers: shape [out_features, in_features]
                        if len(weights.shape) >= 2:
                            num_filters_available = weights.shape[0]
                            num_to_prune = min(num_filters, num_filters_available)
                            
                            # Compute filter importance (L1 norm)
                            if len(weights.shape) == 4:  # Conv layer
                                filter_importance = np.abs(weights).sum(axis=(1, 2, 3))
                            else:  # Linear layer
                                filter_importance = np.abs(weights).sum(axis=1)
                            
                            # Get indices of least important filters
                            prune_indices = np.argsort(filter_importance)[:num_to_prune]
                            
                            # Zero out least important filters
                            weights[prune_indices] = 0
                            
                            # Update parameter
                            if hasattr(param.data, 'copy_'):
                                param.data.copy_(weights)
                            else:
                                param.data = weights
        
        return pruned_model
        
    def prune_attention_heads(self, model: Any, num_heads: int) -> Any:
        """Remove attention heads"""
        import copy
        import numpy as np
        pruned_model = copy.deepcopy(model)
        
        if hasattr(pruned_model, 'state_dict'):
            state_dict = pruned_model.state_dict()
            
            # Look for attention projection layers
            for name, param in state_dict.items():
                if ('attention' in name.lower() or 'attn' in name.lower()) and 'weight' in name:
                    if hasattr(param, 'data'):
                        weights = param.data.cpu().numpy() if hasattr(param.data, 'cpu') else np.array(param.data)
                        
                        # Assuming multi-head attention with shape [d_model, d_model]
                        if len(weights.shape) == 2:
                            d_model = weights.shape[0]
                            
                            # Assume 8 heads (common default)
                            total_heads = 8
                            head_dim = d_model // total_heads
                            
                            if d_model % total_heads == 0 and num_heads < total_heads:
                                # Compute head importance
                                head_importance = []
                                for h in range(total_heads):
                                    start = h * head_dim
                                    end = (h + 1) * head_dim
                                    head_weights = weights[start:end, :]
                                    importance = np.abs(head_weights).mean()
                                    head_importance.append(importance)
                                
                                # Get indices of least important heads
                                prune_indices = np.argsort(head_importance)[:num_heads]
                                
                                # Zero out least important heads
                                for idx in prune_indices:
                                    start = idx * head_dim
                                    end = (idx + 1) * head_dim
                                    weights[start:end, :] = 0
                                    weights[:, start:end] = 0
                                
                                # Update parameter
                                if hasattr(param.data, 'copy_'):
                                    param.data.copy_(weights)
                                else:
                                    param.data = weights
        
        return pruned_model


class UnstructuredPruning:
    """
    Unstructured pruning - removes individual weights.
    
    Benefits:
    - Higher sparsity possible
    - More flexible
    
    Challenges:
    - Requires sparse kernels for speedup
    - Irregular structure
    """
    
    def __init__(self, sparsity: float = 0.5):
        """
        Initialize unstructured pruner.
        
        Args:
            sparsity: Target sparsity (0.0 to 1.0)
        """
        self.sparsity = sparsity
        self.masks = {}
        
    def magnitude_prune(self, model: Any) -> Any:
        """Prune by weight magnitude"""
        import copy
        import numpy as np
        pruned_model = copy.deepcopy(model)
        
        if hasattr(pruned_model, 'state_dict'):
            state_dict = pruned_model.state_dict()
            
            # Collect all weights for global thresholding
            all_weights = []
            for name, param in state_dict.items():
                if 'weight' in name and hasattr(param, 'data'):
                    weights = param.data.cpu().numpy() if hasattr(param.data, 'cpu') else np.array(param.data)
                    all_weights.extend(np.abs(weights.flatten()))
            
            # Compute magnitude threshold
            if len(all_weights) > 0:
                threshold = np.percentile(all_weights, self.sparsity * 100)
                
                # Apply threshold to prune weights
                for name, param in state_dict.items():
                    if 'weight' in name and hasattr(param, 'data'):
                        weights = param.data.cpu().numpy() if hasattr(param.data, 'cpu') else np.array(param.data)
                        
                        # Create binary mask
                        mask = (np.abs(weights) > threshold).astype(float)
                        self.masks[name] = mask
                        pruned_weights = weights * mask
                        
                        # Update parameter
                        if hasattr(param.data, 'copy_'):
                            param.data.copy_(pruned_weights)
                        else:
                            param.data = pruned_weights
        
        return pruned_model
        
    def gradient_prune(self, model: Any, gradients: Dict) -> Any:
        """Prune by gradient information"""
        import copy
        import numpy as np
        pruned_model = copy.deepcopy(model)
        
        if hasattr(pruned_model, 'state_dict'):
            state_dict = pruned_model.state_dict()
            
            # Collect gradient-based importance scores
            all_scores = []
            gradient_scores = {}
            
            for name, param in state_dict.items():
                if 'weight' in name and hasattr(param, 'data'):
                    weights = param.data.cpu().numpy() if hasattr(param.data, 'cpu') else np.array(param.data)
                    
                    # Use gradient if available, otherwise use weight magnitude
                    if name in gradients and gradients[name] is not None:
                        grad = gradients[name]
                        # Importance = |weight * gradient|
                        scores = np.abs(weights * grad)
                    else:
                        # Fall back to magnitude
                        scores = np.abs(weights)
                    
                    gradient_scores[name] = scores
                    all_scores.extend(scores.flatten())
            
            # Compute threshold
            if len(all_scores) > 0:
                threshold = np.percentile(all_scores, self.sparsity * 100)
                
                # Apply threshold
                for name, param in state_dict.items():
                    if name in gradient_scores:
                        scores = gradient_scores[name]
                        weights = param.data.cpu().numpy() if hasattr(param.data, 'cpu') else np.array(param.data)
                        
                        # Create binary mask
                        mask = (scores > threshold).astype(float)
                        self.masks[name] = mask
                        pruned_weights = weights * mask
                        
                        # Update parameter
                        if hasattr(param.data, 'copy_'):
                            param.data.copy_(pruned_weights)
                        else:
                            param.data = pruned_weights
        
        return pruned_model
