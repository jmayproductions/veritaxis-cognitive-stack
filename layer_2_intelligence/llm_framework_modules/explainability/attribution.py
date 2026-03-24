"""
Feature Attribution
===================

Attribute model predictions to input features.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import math


class AttributionMethod(Enum):
    """Attribution methods"""
    SHAP = "shap"  # SHapley Additive exPlanations
    LIME = "lime"  # Local Interpretable Model-agnostic Explanations
    INTEGRATED_GRADIENTS = "integrated_gradients"
    ATTENTION = "attention"  # Attention weights
    GRADIENT = "gradient"  # Gradient-based
    PERMUTATION = "permutation"  # Permutation importance


@dataclass
class ImportanceScore:
    """Feature importance score"""
    feature_name: str
    importance: float  # Can be positive or negative
    
    # Confidence/uncertainty
    confidence: float = 1.0
    std_error: Optional[float] = None
    
    # Context
    baseline_value: Optional[float] = None
    actual_value: Optional[float] = None
    
    # Metadata
    method: str = "unknown"
    
    def get_magnitude(self) -> float:
        """Get absolute magnitude"""
        return abs(self.importance)
    
    def is_positive(self) -> bool:
        """Check if positive contribution"""
        return self.importance > 0


@dataclass
class FeatureAttribution:
    """Attribution of prediction to features"""
    prediction: Any
    
    # Feature importances
    attributions: Dict[str, ImportanceScore] = field(default_factory=dict)
    
    # Base prediction (without features)
    baseline: Optional[float] = None
    
    # Method used
    method: AttributionMethod = AttributionMethod.SHAP
    
    def add_attribution(self, score: ImportanceScore):
        """Add feature attribution"""
        self.attributions[score.feature_name] = score
    
    def get_top_features(self, n: int = 10) -> List[ImportanceScore]:
        """Get top n most important features"""
        scores = list(self.attributions.values())
        scores.sort(key=lambda s: s.get_magnitude(), reverse=True)
        return scores[:n]
    
    def get_positive_features(self) -> List[ImportanceScore]:
        """Get positively contributing features"""
        return [
            score for score in self.attributions.values()
            if score.is_positive()
        ]
    
    def get_negative_features(self) -> List[ImportanceScore]:
        """Get negatively contributing features"""
        return [
            score for score in self.attributions.values()
            if not score.is_positive()
        ]


class SHAP:
    """
    SHapley Additive exPlanations
    
    Game-theoretic approach to feature attribution
    """
    
    def __init__(self):
        self.baseline_cache: Dict[str, float] = {}
    
    def explain(
        self,
        model: Callable,
        instance: Dict[str, Any],
        background: Optional[List[Dict[str, Any]]] = None
    ) -> FeatureAttribution:
        """
        Generate SHAP explanation
        
        Args:
            model: Prediction function
            instance: Instance to explain
            background: Background dataset for baseline
        """
        # Calculate baseline (average prediction)
        if background:
            baseline = self._calculate_baseline(model, background)
        else:
            baseline = 0.0
        
        # Get prediction
        prediction = model(instance)
        
        # Create attribution
        attribution = FeatureAttribution(
            prediction=prediction,
            baseline=baseline,
            method=AttributionMethod.SHAP
        )
        
        # Calculate Shapley values for each feature
        features = list(instance.keys())
        
        for feature in features:
            shapley_value = self._calculate_shapley_value(
                model,
                instance,
                feature,
                features,
                background
            )
            
            score = ImportanceScore(
                feature_name=feature,
                importance=shapley_value,
                baseline_value=baseline,
                actual_value=instance.get(feature),
                method="shap"
            )
            
            attribution.add_attribution(score)
        
        return attribution
    
    def _calculate_baseline(
        self,
        model: Callable,
        background: List[Dict[str, Any]]
    ) -> float:
        """Calculate baseline prediction"""
        if not background:
            return 0.0
        
        predictions = [model(instance) for instance in background]
        
        # Average prediction
        try:
            return sum(predictions) / len(predictions)
        except (TypeError, ZeroDivisionError):
            return 0.0
    
    def _calculate_shapley_value(
        self,
        model: Callable,
        instance: Dict[str, Any],
        feature: str,
        all_features: List[str],
        background: Optional[List[Dict[str, Any]]]
    ) -> float:
        """
        Calculate Shapley value for feature
        
        Simplified approximation using sampling
        """
        # Sample-based approximation
        n_samples = min(10, len(all_features))
        other_features = [f for f in all_features if f != feature]
        
        contributions = []
        
        for _ in range(n_samples):
            # Sample subset of other features
            import random
            subset_size = random.randint(0, len(other_features))
            subset = random.sample(other_features, subset_size)
            
            # Prediction with subset
            with_feature = {**{f: instance[f] for f in subset}, feature: instance[feature]}
            without_feature = {f: instance[f] for f in subset}
            
            # Contribution
            try:
                pred_with = model(with_feature)
                pred_without = model(without_feature)
                contribution = pred_with - pred_without
                contributions.append(contribution)
            except Exception:
                continue
        
        if contributions:
            return sum(contributions) / len(contributions)
        
        return 0.0


class LIME:
    """
    Local Interpretable Model-agnostic Explanations
    
    Explains predictions with local linear approximations
    """
    
    def __init__(self, n_samples: int = 100):
        self.n_samples = n_samples
    
    def explain(
        self,
        model: Callable,
        instance: Dict[str, Any],
        feature_ranges: Optional[Dict[str, tuple]] = None
    ) -> FeatureAttribution:
        """
        Generate LIME explanation
        
        Args:
            model: Model to explain
            instance: Instance to explain
            feature_ranges: (min, max) for each feature
        """
        # Get original prediction
        prediction = model(instance)
        
        # Generate perturbed samples
        samples = self._generate_samples(instance, feature_ranges)
        
        # Get predictions for samples
        sample_predictions = [model(sample) for sample in samples]
        
        # Fit local linear model
        coefficients = self._fit_linear_model(
            samples,
            sample_predictions,
            instance
        )
        
        # Create attribution
        attribution = FeatureAttribution(
            prediction=prediction,
            method=AttributionMethod.LIME
        )
        
        # Add coefficients as importances
        for feature, coef in coefficients.items():
            score = ImportanceScore(
                feature_name=feature,
                importance=coef,
                actual_value=instance.get(feature),
                method="lime"
            )
            attribution.add_attribution(score)
        
        return attribution
    
    def _generate_samples(
        self,
        instance: Dict[str, Any],
        feature_ranges: Optional[Dict[str, tuple]]
    ) -> List[Dict[str, Any]]:
        """Generate perturbed samples"""
        import random
        
        samples = []
        
        for _ in range(self.n_samples):
            sample = {}
            
            for feature, value in instance.items():
                # Perturb feature
                if feature_ranges and feature in feature_ranges:
                    min_val, max_val = feature_ranges[feature]
                    sample[feature] = random.uniform(min_val, max_val)
                else:
                    # Add Gaussian noise
                    if isinstance(value, (int, float)):
                        noise = random.gauss(0, abs(value) * 0.1 + 0.01)
                        sample[feature] = value + noise
                    else:
                        sample[feature] = value
            
            samples.append(sample)
        
        return samples
    
    def _fit_linear_model(
        self,
        samples: List[Dict[str, Any]],
        predictions: List[Any],
        instance: Dict[str, Any]
    ) -> Dict[str, float]:
        """Fit local linear model"""
        # Simple weighted least squares
        # Weight by proximity to instance
        
        # Extract features
        features = list(instance.keys())
        
        # Initialize coefficients
        coefficients = {f: 0.0 for f in features}
        
        # Calculate weights (distance-based)
        weights = []
        for sample in samples:
            distance = self._calculate_distance(sample, instance)
            weight = math.exp(-distance)
            weights.append(weight)
        
        # Normalize weights
        total_weight = sum(weights)
        if total_weight > 0:
            weights = [w / total_weight for w in weights]
        
        # Estimate coefficients (simplified)
        for feature in features:
            weighted_sum = 0.0
            
            for sample, pred, weight in zip(samples, predictions, weights):
                feature_val = sample.get(feature, 0)
                instance_val = instance.get(feature, 0)
                
                if isinstance(feature_val, (int, float)) and isinstance(pred, (int, float)):
                    diff = feature_val - instance_val
                    weighted_sum += diff * pred * weight
            
            coefficients[feature] = weighted_sum
        
        return coefficients
    
    def _calculate_distance(
        self,
        sample: Dict[str, Any],
        instance: Dict[str, Any]
    ) -> float:
        """Calculate distance between sample and instance"""
        distance = 0.0
        
        for feature, value in instance.items():
            sample_val = sample.get(feature, 0)
            
            if isinstance(value, (int, float)) and isinstance(sample_val, (int, float)):
                distance += (value - sample_val) ** 2
        
        return math.sqrt(distance)


class IntegratedGradients:
    """
    Integrated Gradients attribution
    
    Gradient-based attribution along path from baseline
    """
    
    def __init__(self, n_steps: int = 50):
        self.n_steps = n_steps
    
    def explain(
        self,
        model: Callable,
        instance: Dict[str, Any],
        baseline: Optional[Dict[str, Any]] = None
    ) -> FeatureAttribution:
        """
        Generate Integrated Gradients explanation
        
        Args:
            model: Differentiable model
            instance: Instance to explain
            baseline: Baseline instance (default: zeros)
        """
        # Use zero baseline if not provided
        if baseline is None:
            baseline = {k: 0.0 for k in instance.keys()}
        
        # Get prediction
        prediction = model(instance)
        
        # Calculate integrated gradients
        attributions_dict = self._calculate_integrated_gradients(
            model,
            instance,
            baseline
        )
        
        # Create attribution
        attribution = FeatureAttribution(
            prediction=prediction,
            baseline=model(baseline),
            method=AttributionMethod.INTEGRATED_GRADIENTS
        )
        
        for feature, importance in attributions_dict.items():
            score = ImportanceScore(
                feature_name=feature,
                importance=importance,
                baseline_value=baseline.get(feature),
                actual_value=instance.get(feature),
                method="integrated_gradients"
            )
            attribution.add_attribution(score)
        
        return attribution
    
    def _calculate_integrated_gradients(
        self,
        model: Callable,
        instance: Dict[str, Any],
        baseline: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate integrated gradients"""
        features = list(instance.keys())
        attributions = {}
        
        for feature in features:
            # Interpolate between baseline and instance
            gradients = []
            
            for step in range(self.n_steps):
                alpha = step / self.n_steps
                
                # Interpolated instance
                interpolated = {}
                for f in features:
                    base_val = baseline.get(f, 0)
                    inst_val = instance.get(f, 0)
                    
                    if isinstance(base_val, (int, float)) and isinstance(inst_val, (int, float)):
                        interpolated[f] = base_val + alpha * (inst_val - base_val)
                    else:
                        interpolated[f] = inst_val
                
                # Approximate gradient
                gradient = self._approximate_gradient(
                    model,
                    interpolated,
                    feature
                )
                
                gradients.append(gradient)
            
            # Integrate gradients
            inst_val = instance.get(feature, 0)
            base_val = baseline.get(feature, 0)
            
            if isinstance(inst_val, (int, float)) and isinstance(base_val, (int, float)):
                integrated = sum(gradients) / len(gradients)
                attribution = (inst_val - base_val) * integrated
                attributions[feature] = attribution
            else:
                attributions[feature] = 0.0
        
        return attributions
    
    def _approximate_gradient(
        self,
        model: Callable,
        instance: Dict[str, Any],
        feature: str,
        epsilon: float = 0.01
    ) -> float:
        """Approximate gradient using finite differences"""
        # Create perturbed instances
        instance_plus = instance.copy()
        instance_minus = instance.copy()
        
        feature_val = instance.get(feature, 0)
        
        if isinstance(feature_val, (int, float)):
            instance_plus[feature] = feature_val + epsilon
            instance_minus[feature] = feature_val - epsilon
            
            try:
                pred_plus = model(instance_plus)
                pred_minus = model(instance_minus)
                
                if isinstance(pred_plus, (int, float)) and isinstance(pred_minus, (int, float)):
                    gradient = (pred_plus - pred_minus) / (2 * epsilon)
                    return gradient
            except Exception:
                pass
        
        return 0.0


class AttributionAnalyzer:
    """
    Analyze and compare feature attributions
    
    Supports multiple attribution methods
    """
    
    def __init__(self):
        self.methods = {
            AttributionMethod.SHAP: SHAP(),
            AttributionMethod.LIME: LIME(),
            AttributionMethod.INTEGRATED_GRADIENTS: IntegratedGradients()
        }
        
        # Results cache
        self.attributions: Dict[str, FeatureAttribution] = {}
    
    def analyze(
        self,
        model: Callable,
        instance: Dict[str, Any],
        method: AttributionMethod = AttributionMethod.SHAP,
        **kwargs
    ) -> FeatureAttribution:
        """Analyze feature attributions"""
        if method not in self.methods:
            raise ValueError(f"Unknown method: {method}")
        
        analyzer = self.methods[method]
        attribution = analyzer.explain(model, instance, **kwargs)
        
        # Cache result
        self.attributions[f"{method.value}_{id(instance)}"] = attribution
        
        return attribution
    
    def compare_methods(
        self,
        model: Callable,
        instance: Dict[str, Any],
        methods: Optional[List[AttributionMethod]] = None
    ) -> Dict[AttributionMethod, FeatureAttribution]:
        """Compare multiple attribution methods"""
        if methods is None:
            methods = list(self.methods.keys())
        
        results = {}
        
        for method in methods:
            try:
                attribution = self.analyze(model, instance, method)
                results[method] = attribution
            except Exception as e:
                print(f"Error with {method}: {e}")
        
        return results
    
    def get_consensus_features(
        self,
        attributions: Dict[AttributionMethod, FeatureAttribution],
        top_n: int = 5
    ) -> List[str]:
        """Get features that are important across methods"""
        # Count how many methods rank each feature in top N
        feature_counts: Dict[str, int] = {}
        
        for attribution in attributions.values():
            top_features = attribution.get_top_features(top_n)
            
            for score in top_features:
                feature_counts[score.feature_name] = (
                    feature_counts.get(score.feature_name, 0) + 1
                )
        
        # Sort by consensus
        consensus = sorted(
            feature_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [feature for feature, _ in consensus]
