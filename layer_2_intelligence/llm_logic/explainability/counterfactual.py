"""
Counterfactual Explanations
============================

Generate what-if scenarios and contrastive explanations.
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
import uuid


@dataclass
class MinimalChange:
    """Minimal change to flip decision"""
    feature: str
    original_value: Any
    new_value: Any
    
    # Change properties
    change_magnitude: float = 0.0
    is_feasible: bool = True
    
    # Impact
    predicted_outcome: Optional[Any] = None
    confidence: float = 0.0


@dataclass
class AlternativeScenario:
    """Alternative scenario with different outcome"""
    scenario_id: str
    
    # Changes
    changes: List[MinimalChange] = field(default_factory=list)
    
    # Outcome
    original_outcome: Any = None
    alternative_outcome: Any = None
    
    # Metrics
    total_changes: int = 0
    total_distance: float = 0.0  # How far from original
    plausibility: float = 1.0  # How realistic
    
    def add_change(self, change: MinimalChange):
        """Add change to scenario"""
        self.changes.append(change)
        self.total_changes = len(self.changes)
        self.total_distance += change.change_magnitude


@dataclass
class CounterfactualExplanation:
    """
    Counterfactual explanation
    
    "If X were different, Y would be different"
    """
    explanation_id: str
    
    # Original instance
    original: Dict[str, Any]
    original_prediction: Any
    
    # Counterfactual instance
    counterfactual: Dict[str, Any]
    counterfactual_prediction: Any
    
    # Changes needed
    changes: List[MinimalChange] = field(default_factory=list)
    
    # Quality metrics
    distance: float = 0.0  # How different
    sparsity: int = 0  # Number of features changed
    validity: float = 1.0  # Confidence in counterfactual
    
    def to_text(self) -> str:
        """Convert to human-readable text"""
        text = f"Counterfactual Explanation:\n\n"
        text += f"Original prediction: {self.original_prediction}\n"
        text += f"Counterfactual prediction: {self.counterfactual_prediction}\n\n"
        text += f"Changes needed ({len(self.changes)}):\n"
        
        for change in self.changes:
            text += f"- Change {change.feature} from {change.original_value} to {change.new_value}\n"
        
        return text


@dataclass
class ContrastiveExplanation:
    """
    Contrastive explanation
    
    "Why P rather than Q?"
    """
    explanation_id: str
    
    # Actual outcome
    actual_outcome: Any
    
    # Foil (alternative considered)
    foil_outcome: Any
    
    # Distinguishing features
    distinguishing_features: List[Dict[str, Any]] = field(default_factory=list)
    
    # Explanation
    explanation: str = ""
    
    def add_distinguishing_feature(
        self,
        feature: str,
        actual_value: Any,
        foil_value: Any,
        importance: float
    ):
        """Add distinguishing feature"""
        self.distinguishing_features.append({
            'feature': feature,
            'actual_value': actual_value,
            'foil_value': foil_value,
            'importance': importance
        })


class CounterfactualGenerator:
    """
    Generate counterfactual explanations
    
    Finds minimal changes to flip decision
    """
    
    def __init__(self, max_changes: int = 5):
        self.max_changes = max_changes
        
        # Generated counterfactuals
        self.counterfactuals: Dict[str, CounterfactualExplanation] = {}
        
        # Statistics
        self.stats = {
            'total_generated': 0,
            'avg_changes': 0.0
        }
    
    def generate(
        self,
        model: Callable,
        instance: Dict[str, Any],
        desired_outcome: Any,
        feature_ranges: Optional[Dict[str, tuple]] = None
    ) -> CounterfactualExplanation:
        """
        Generate counterfactual explanation
        
        Args:
            model: Prediction model
            instance: Original instance
            desired_outcome: Target prediction
            feature_ranges: Allowed ranges for features
        """
        # Get original prediction
        original_prediction = model(instance)
        
        # Find counterfactual
        counterfactual, changes = self._find_counterfactual(
            model,
            instance,
            desired_outcome,
            feature_ranges
        )
        
        # Calculate distance
        distance = self._calculate_distance(instance, counterfactual)
        
        # Create explanation
        explanation = CounterfactualExplanation(
            explanation_id=f"cf_{uuid.uuid4().hex[:8]}",
            original=instance,
            original_prediction=original_prediction,
            counterfactual=counterfactual,
            counterfactual_prediction=model(counterfactual),
            changes=changes,
            distance=distance,
            sparsity=len(changes)
        )
        
        self.counterfactuals[explanation.explanation_id] = explanation
        
        # Update statistics
        self.stats['total_generated'] += 1
        n = self.stats['total_generated']
        prev_avg = self.stats['avg_changes']
        self.stats['avg_changes'] = (
            (prev_avg * (n - 1) + len(changes)) / n
        )
        
        return explanation
    
    def _find_counterfactual(
        self,
        model: Callable,
        instance: Dict[str, Any],
        desired_outcome: Any,
        feature_ranges: Optional[Dict[str, tuple]]
    ) -> tuple:
        """Find counterfactual instance"""
        # Greedy search for minimal changes
        counterfactual = instance.copy()
        changes = []
        
        features = list(instance.keys())
        
        # Try changing each feature
        for feature in features:
            if len(changes) >= self.max_changes:
                break
            
            # Try modifications
            modified = self._modify_feature(
                counterfactual,
                feature,
                feature_ranges
            )
            
            for mod_instance in modified:
                # Check if desired outcome achieved
                prediction = model(mod_instance)
                
                if prediction == desired_outcome:
                    # Found it!
                    change = MinimalChange(
                        feature=feature,
                        original_value=instance[feature],
                        new_value=mod_instance[feature],
                        predicted_outcome=prediction
                    )
                    
                    changes.append(change)
                    counterfactual = mod_instance
                    return counterfactual, changes
        
        # If not found, return best attempt
        return counterfactual, changes
    
    def _modify_feature(
        self,
        instance: Dict[str, Any],
        feature: str,
        feature_ranges: Optional[Dict[str, tuple]]
    ) -> List[Dict[str, Any]]:
        """Generate feature modifications"""
        modifications = []
        value = instance[feature]
        
        if isinstance(value, bool):
            # Flip boolean
            modified = instance.copy()
            modified[feature] = not value
            modifications.append(modified)
        
        elif isinstance(value, (int, float)):
            # Try different values
            if feature_ranges and feature in feature_ranges:
                min_val, max_val = feature_ranges[feature]
                
                # Try quartiles
                for pct in [0.25, 0.5, 0.75]:
                    new_val = min_val + pct * (max_val - min_val)
                    
                    modified = instance.copy()
                    modified[feature] = new_val
                    modifications.append(modified)
            else:
                # Try ±10%, ±50%
                for factor in [0.9, 0.5, 1.1, 1.5]:
                    modified = instance.copy()
                    modified[feature] = value * factor
                    modifications.append(modified)
        
        return modifications
    
    def _calculate_distance(
        self,
        instance1: Dict[str, Any],
        instance2: Dict[str, Any]
    ) -> float:
        """Calculate distance between instances"""
        distance = 0.0
        
        for feature in instance1.keys():
            val1 = instance1.get(feature, 0)
            val2 = instance2.get(feature, 0)
            
            if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
                distance += (val1 - val2) ** 2
        
        return distance ** 0.5
    
    def generate_alternatives(
        self,
        model: Callable,
        instance: Dict[str, Any],
        n_alternatives: int = 5
    ) -> List[AlternativeScenario]:
        """Generate multiple alternative scenarios"""
        alternatives = []
        
        # Get original outcome
        original_outcome = model(instance)
        
        # Try different combinations
        import itertools
        features = list(instance.keys())
        
        for n_changes in range(1, min(self.max_changes + 1, len(features) + 1)):
            if len(alternatives) >= n_alternatives:
                break
            
            for feature_combo in itertools.combinations(features, n_changes):
                if len(alternatives) >= n_alternatives:
                    break
                
                # Create scenario
                scenario = AlternativeScenario(
                    scenario_id=f"alt_{uuid.uuid4().hex[:8]}",
                    original_outcome=original_outcome
                )
                
                modified = instance.copy()
                
                for feature in feature_combo:
                    # Modify feature
                    modifications = self._modify_feature(modified, feature, None)
                    
                    if modifications:
                        modified = modifications[0]
                        
                        change = MinimalChange(
                            feature=feature,
                            original_value=instance[feature],
                            new_value=modified[feature]
                        )
                        
                        scenario.add_change(change)
                
                # Get alternative outcome
                scenario.alternative_outcome = model(modified)
                
                # Check if different
                if scenario.alternative_outcome != original_outcome:
                    alternatives.append(scenario)
        
        return alternatives[:n_alternatives]
    
    def generate_contrastive(
        self,
        instance: Dict[str, Any],
        actual_outcome: Any,
        foil_outcome: Any,
        feature_importance: Dict[str, float]
    ) -> ContrastiveExplanation:
        """
        Generate contrastive explanation
        
        Explains why actual outcome rather than foil
        """
        explanation = ContrastiveExplanation(
            explanation_id=f"contrast_{uuid.uuid4().hex[:8]}",
            actual_outcome=actual_outcome,
            foil_outcome=foil_outcome
        )
        
        # Find distinguishing features
        # Sort features by importance
        sorted_features = sorted(
            feature_importance.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )
        
        # Top features distinguish actual from foil
        for feature, importance in sorted_features[:5]:
            explanation.add_distinguishing_feature(
                feature=feature,
                actual_value=instance.get(feature),
                foil_value="hypothetical",  # Would need foil instance
                importance=importance
            )
        
        # Generate text explanation
        if sorted_features:
            top_feature = sorted_features[0][0]
            explanation.explanation = (
                f"The outcome is {actual_outcome} rather than {foil_outcome} "
                f"primarily because of {top_feature}."
            )
        
        return explanation
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get generation statistics"""
        return self.stats.copy()
