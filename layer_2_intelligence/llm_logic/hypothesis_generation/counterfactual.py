"""
Counterfactual Reasoning
=========================

"What if" analysis and alternative scenario exploration.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class CounterfactualScenario:
    """
    A counterfactual scenario: "What if X had been different?"
    """
    scenario_id: str
    description: str
    
    # Original vs counterfactual
    original_conditions: Dict[str, Any]
    counterfactual_conditions: Dict[str, Any]
    
    # Changes made
    interventions: List[Dict[str, Any]] = field(default_factory=list)
    
    # Outcomes
    original_outcome: Optional[Any] = None
    predicted_outcome: Optional[Any] = None
    
    # Analysis
    causal_pathway: List[str] = field(default_factory=list)
    confidence: float = 0.5
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CausalModel:
    """
    Causal model representing relationships between variables
    """
    model_id: str
    variables: List[str]
    relationships: List[Dict[str, Any]] = field(default_factory=list)  # cause -> effect
    
    def add_relationship(
        self,
        cause: str,
        effect: str,
        strength: float = 1.0,
        mechanism: str = ""
    ):
        """Add causal relationship"""
        self.relationships.append({
            'cause': cause,
            'effect': effect,
            'strength': strength,
            'mechanism': mechanism
        })
    
    def get_effects_of(self, variable: str) -> List[str]:
        """Get all variables affected by given variable"""
        return [
            rel['effect']
            for rel in self.relationships
            if rel['cause'] == variable
        ]
    
    def get_causes_of(self, variable: str) -> List[str]:
        """Get all variables that cause given variable"""
        return [
            rel['cause']
            for rel in self.relationships
            if rel['effect'] == variable
        ]


@dataclass
class InterventionEffect:
    """Effect of an intervention in a causal system"""
    intervention_id: str
    variable_changed: str
    original_value: Any
    new_value: Any
    
    # Downstream effects
    direct_effects: List[Dict[str, Any]] = field(default_factory=list)
    indirect_effects: List[Dict[str, Any]] = field(default_factory=list)
    
    # Magnitude
    effect_size: float = 0.0
    confidence: float = 0.5


@dataclass
class AlternativeOutcome:
    """Alternative outcome in counterfactual scenario"""
    outcome_id: str
    description: str
    probability: float  # 0.0 to 1.0
    utility: float = 0.0  # Value/desirability
    
    # Conditions leading to this outcome
    required_conditions: List[str] = field(default_factory=list)
    
    # Comparison to actual
    difference_from_actual: Optional[str] = None


class WhatIfAnalyzer:
    """
    "What if" scenario analyzer
    """
    
    def __init__(self):
        self.scenarios: List[CounterfactualScenario] = []
    
    def analyze_what_if(
        self,
        scenario_description: str,
        original_conditions: Dict[str, Any],
        changed_variable: str,
        new_value: Any,
        causal_model: Optional[CausalModel] = None
    ) -> CounterfactualScenario:
        """
        Analyze "what if" scenario
        
        Returns counterfactual scenario with predictions
        """
        scenario_id = f"CF-{len(self.scenarios) + 1:04d}"
        
        # Build counterfactual conditions
        counterfactual_conditions = original_conditions.copy()
        counterfactual_conditions[changed_variable] = new_value
        
        scenario = CounterfactualScenario(
            scenario_id=scenario_id,
            description=scenario_description,
            original_conditions=original_conditions,
            counterfactual_conditions=counterfactual_conditions,
            interventions=[{
                'variable': changed_variable,
                'original_value': original_conditions.get(changed_variable),
                'new_value': new_value
            }]
        )
        
        # Trace causal pathway if model provided
        if causal_model:
            affected_variables = causal_model.get_effects_of(changed_variable)
            scenario.causal_pathway = [changed_variable] + affected_variables
        
        self.scenarios.append(scenario)
        return scenario
    
    def compare_outcomes(
        self,
        actual_outcome: Any,
        counterfactual_outcome: Any
    ) -> Dict[str, Any]:
        """Compare actual vs counterfactual outcomes"""
        return {
            'actual': actual_outcome,
            'counterfactual': counterfactual_outcome,
            'difference': str(counterfactual_outcome) != str(actual_outcome),
            'comparison': f"Counterfactual differs from actual"
        }


class CounterfactualReasoner:
    """
    Counterfactual Reasoning Engine
    
    Generates and analyzes "what if" scenarios
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        self.causal_models: Dict[str, CausalModel] = {}
        self.scenarios: Dict[str, CounterfactualScenario] = {}
        self.what_if_analyzer = WhatIfAnalyzer()
    
    def create_causal_model(
        self,
        model_id: str,
        variables: List[str]
    ) -> CausalModel:
        """Create causal model"""
        model = CausalModel(
            model_id=model_id,
            variables=variables
        )
        
        self.causal_models[model_id] = model
        return model
    
    def add_causal_relationship(
        self,
        model_id: str,
        cause: str,
        effect: str,
        strength: float = 1.0,
        mechanism: str = ""
    ):
        """Add relationship to causal model"""
        if model_id not in self.causal_models:
            raise ValueError(f"Model {model_id} not found")
        
        model = self.causal_models[model_id]
        model.add_relationship(cause, effect, strength, mechanism)
    
    def generate_counterfactual(
        self,
        scenario_description: str,
        original_conditions: Dict[str, Any],
        intervention: Dict[str, Any],
        model_id: Optional[str] = None
    ) -> CounterfactualScenario:
        """
        Generate counterfactual scenario
        
        Args:
            scenario_description: Description of scenario
            original_conditions: Actual conditions
            intervention: What to change {'variable': str, 'new_value': Any}
            model_id: Optional causal model to use
        """
        causal_model = None
        if model_id and model_id in self.causal_models:
            causal_model = self.causal_models[model_id]
        
        scenario = self.what_if_analyzer.analyze_what_if(
            scenario_description,
            original_conditions,
            intervention['variable'],
            intervention['new_value'],
            causal_model
        )
        
        self.scenarios[scenario.scenario_id] = scenario
        return scenario
    
    def predict_intervention_effect(
        self,
        model_id: str,
        variable: str,
        new_value: Any,
        current_state: Dict[str, Any]
    ) -> InterventionEffect:
        """
        Predict effect of intervening on a variable
        """
        if model_id not in self.causal_models:
            raise ValueError(f"Model {model_id} not found")
        
        model = self.causal_models[model_id]
        
        intervention = InterventionEffect(
            intervention_id=f"INT-{len(self.scenarios) + 1:04d}",
            variable_changed=variable,
            original_value=current_state.get(variable),
            new_value=new_value
        )
        
        # Find direct effects
        direct_effects = model.get_effects_of(variable)
        for effect_var in direct_effects:
            intervention.direct_effects.append({
                'variable': effect_var,
                'predicted_change': 'affected'  # Simplified
            })
        
        # Find indirect effects (effects of effects)
        for effect_var in direct_effects:
            indirect = model.get_effects_of(effect_var)
            for indirect_var in indirect:
                if indirect_var not in direct_effects:
                    intervention.indirect_effects.append({
                        'variable': indirect_var,
                        'predicted_change': 'indirectly_affected'
                    })
        
        return intervention
    
    def generate_alternative_outcomes(
        self,
        scenario_id: str,
        num_alternatives: int = 3
    ) -> List[AlternativeOutcome]:
        """
        Generate alternative possible outcomes
        """
        if scenario_id not in self.scenarios:
            raise ValueError(f"Scenario {scenario_id} not found")
        
        scenario = self.scenarios[scenario_id]
        alternatives = []
        
        # Generate optimistic outcome
        alternatives.append(AlternativeOutcome(
            outcome_id=f"{scenario_id}-ALT-OPTIMISTIC",
            description="Best case outcome",
            probability=0.2,
            utility=1.0,
            required_conditions=["favorable_conditions", "no_interference"]
        ))
        
        # Generate expected outcome
        alternatives.append(AlternativeOutcome(
            outcome_id=f"{scenario_id}-ALT-EXPECTED",
            description="Most likely outcome",
            probability=0.6,
            utility=0.5,
            required_conditions=["normal_conditions"]
        ))
        
        # Generate pessimistic outcome
        alternatives.append(AlternativeOutcome(
            outcome_id=f"{scenario_id}-ALT-PESSIMISTIC",
            description="Worst case outcome",
            probability=0.2,
            utility=0.0,
            required_conditions=["unfavorable_conditions", "complications"]
        ))
        
        return alternatives[:num_alternatives]
    
    def trace_causal_chain(
        self,
        model_id: str,
        start_variable: str,
        max_depth: int = 5
    ) -> List[List[str]]:
        """
        Trace all causal chains from a variable
        
        Returns list of causal paths
        """
        if model_id not in self.causal_models:
            raise ValueError(f"Model {model_id} not found")
        
        model = self.causal_models[model_id]
        
        # BFS to find all paths
        chains = []
        queue = [([start_variable], 0)]  # (path, depth)
        
        while queue:
            path, depth = queue.pop(0)
            current_var = path[-1]
            
            if depth >= max_depth:
                chains.append(path)
                continue
            
            # Get effects
            effects = model.get_effects_of(current_var)
            
            if not effects:
                # End of chain
                chains.append(path)
            else:
                for effect in effects:
                    if effect not in path:  # Avoid cycles
                        new_path = path + [effect]
                        queue.append((new_path, depth + 1))
        
        return chains
    
    def evaluate_counterfactual_probability(
        self,
        scenario_id: str,
        evidence: Optional[List[Dict[str, Any]]] = None
    ) -> float:
        """
        Evaluate probability of counterfactual outcome
        
        Returns probability estimate (0.0 to 1.0)
        """
        if scenario_id not in self.scenarios:
            return 0.0
        
        scenario = self.scenarios[scenario_id]
        
        # Simple heuristic: base probability
        probability = 0.5
        
        # Adjust based on evidence
        if evidence:
            supporting = sum(1 for e in evidence if e.get('supports', False))
            total = len(evidence)
            if total > 0:
                probability = supporting / total
        
        scenario.confidence = probability
        return probability
