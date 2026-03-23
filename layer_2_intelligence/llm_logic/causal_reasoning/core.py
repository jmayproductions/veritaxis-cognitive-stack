"""
Core Causal Reasoning
======================

Central causal model management.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class VariableType(Enum):
    """Types of causal variables"""
    CONTINUOUS = "continuous"  # Numeric continuous
    DISCRETE = "discrete"  # Discrete numeric
    CATEGORICAL = "categorical"  # Categories
    BINARY = "binary"  # Boolean
    ORDINAL = "ordinal"  # Ordered categories
    TEMPORAL = "temporal"  # Time-based


class RelationshipType(Enum):
    """Types of causal relationships"""
    DIRECT = "direct"  # X → Y
    INDIRECT = "indirect"  # X → Z → Y
    BIDIRECTIONAL = "bidirectional"  # X ↔ Y
    CONFOUNDED = "confounded"  # X ← Z → Y
    MEDIATED = "mediated"  # X → M → Y
    MODERATED = "moderated"  # X → Y (moderated by Z)
    COLLIDER = "collider"  # X → Z ← Y


@dataclass
class CausalVariable:
    """Causal variable representation"""
    variable_id: str
    name: str
    variable_type: VariableType
    
    # Value properties
    domain: Optional[List[Any]] = None  # Possible values
    observed_values: List[Any] = field(default_factory=list)
    
    # Statistical properties
    mean: Optional[float] = None
    variance: Optional[float] = None
    distribution: Optional[str] = None
    
    # Causal properties
    is_treatment: bool = False  # Treatment variable
    is_outcome: bool = False  # Outcome variable
    is_instrument: bool = False  # Instrumental variable
    is_confounder: bool = False  # Confounding variable
    
    # Metadata
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class CausalRelationship:
    """Causal relationship between variables"""
    source: str  # Source variable ID
    target: str  # Target variable ID
    relationship_type: RelationshipType
    
    # Strength
    strength: float = 0.5  # 0.0 to 1.0
    confidence: float = 0.5  # Confidence in relationship
    
    # Evidence
    evidence: List[str] = field(default_factory=list)
    statistical_support: Optional[float] = None
    
    # Mechanism
    mechanism: str = ""  # Causal mechanism description
    
    # Temporal
    time_lag: Optional[float] = None  # Time between cause and effect
    
    # Metadata
    discovered_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InterventionResult:
    """Result of causal intervention"""
    intervention_id: str
    variable: str  # Intervened variable
    value: Any  # Intervention value
    
    # Predicted effects
    effects: Dict[str, Any] = field(default_factory=dict)
    
    # Confidence
    confidence: float = 0.5
    
    # Counterfactuals
    counterfactual_outcomes: Dict[str, Any] = field(default_factory=dict)
    
    # Explanation
    causal_path: List[str] = field(default_factory=list)
    explanation: str = ""
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)


class CausalModel:
    """
    Causal model representation
    
    Represents causal structure and mechanisms
    """
    
    def __init__(self, model_id: str, name: str = ""):
        self.model_id = model_id
        self.name = name or model_id
        
        # Variables
        self.variables: Dict[str, CausalVariable] = {}
        
        # Relationships
        self.relationships: List[CausalRelationship] = []
        
        # Structure
        self.parents: Dict[str, Set[str]] = {}  # Variable -> parents
        self.children: Dict[str, Set[str]] = {}  # Variable -> children
        
        # Metadata
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def add_variable(self, variable: CausalVariable):
        """Add variable to model"""
        self.variables[variable.variable_id] = variable
        
        if variable.variable_id not in self.parents:
            self.parents[variable.variable_id] = set()
        if variable.variable_id not in self.children:
            self.children[variable.variable_id] = set()
        
        self.updated_at = datetime.now()
    
    def add_relationship(self, relationship: CausalRelationship):
        """Add causal relationship"""
        self.relationships.append(relationship)
        
        # Update structure
        source = relationship.source
        target = relationship.target
        
        if source not in self.parents:
            self.parents[source] = set()
        if target not in self.children:
            self.children[target] = set()
        
        # Add edge
        if relationship.relationship_type == RelationshipType.DIRECT:
            self.children[source].add(target)
            self.parents[target].add(source)
        
        elif relationship.relationship_type == RelationshipType.BIDIRECTIONAL:
            self.children[source].add(target)
            self.parents[target].add(source)
            self.children[target].add(source)
            self.parents[source].add(target)
        
        self.updated_at = datetime.now()
    
    def get_variable(self, variable_id: str) -> Optional[CausalVariable]:
        """Get variable by ID"""
        return self.variables.get(variable_id)
    
    def get_parents(self, variable_id: str) -> Set[str]:
        """Get parent variables (direct causes)"""
        return self.parents.get(variable_id, set()).copy()
    
    def get_children(self, variable_id: str) -> Set[str]:
        """Get child variables (direct effects)"""
        return self.children.get(variable_id, set()).copy()
    
    def get_ancestors(self, variable_id: str) -> Set[str]:
        """Get all ancestor variables (transitive closure)"""
        ancestors = set()
        queue = list(self.get_parents(variable_id))
        visited = set()
        
        while queue:
            current = queue.pop(0)
            
            if current in visited:
                continue
            
            visited.add(current)
            ancestors.add(current)
            
            # Add parents
            queue.extend(self.get_parents(current))
        
        return ancestors
    
    def get_descendants(self, variable_id: str) -> Set[str]:
        """Get all descendant variables"""
        descendants = set()
        queue = list(self.get_children(variable_id))
        visited = set()
        
        while queue:
            current = queue.pop(0)
            
            if current in visited:
                continue
            
            visited.add(current)
            descendants.add(current)
            
            # Add children
            queue.extend(self.get_children(current))
        
        return descendants
    
    def is_ancestor(self, ancestor: str, descendant: str) -> bool:
        """Check if ancestor is an ancestor of descendant"""
        return ancestor in self.get_ancestors(descendant)
    
    def has_path(self, source: str, target: str) -> bool:
        """Check if directed path exists from source to target"""
        return target in self.get_descendants(source)


class CausalReasoningModule:
    """
    Causal Reasoning Module
    
    Capabilities:
    - Causal model management
    - Causal graph construction
    - Intervention simulation
    - Causal discovery
    - Effect estimation
    - Confounding analysis
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Models
        self.models: Dict[str, CausalModel] = {}
        
        # Interventions
        self.interventions: Dict[str, InterventionResult] = {}
        
        # Statistics
        self.stats = {
            'total_models': 0,
            'total_variables': 0,
            'total_relationships': 0,
            'total_interventions': 0,
            'avg_confidence': 0.0
        }
    
    def create_model(
        self,
        name: str = "",
        model_id: Optional[str] = None
    ) -> CausalModel:
        """Create new causal model"""
        if model_id is None:
            model_id = f"MODEL-{uuid.uuid4().hex[:8]}"
        
        model = CausalModel(model_id=model_id, name=name)
        self.models[model_id] = model
        
        self._update_stats()
        
        return model
    
    def get_model(self, model_id: str) -> Optional[CausalModel]:
        """Get model by ID"""
        return self.models.get(model_id)
    
    def add_variable(
        self,
        model_id: str,
        variable: CausalVariable
    ) -> bool:
        """Add variable to model"""
        model = self.get_model(model_id)
        
        if not model:
            return False
        
        model.add_variable(variable)
        self._update_stats()
        
        return True
    
    def add_relationship(
        self,
        model_id: str,
        relationship: CausalRelationship
    ) -> bool:
        """Add causal relationship to model"""
        model = self.get_model(model_id)
        
        if not model:
            return False
        
        model.add_relationship(relationship)
        self._update_stats()
        
        return True
    
    def simulate_intervention(
        self,
        model_id: str,
        variable_id: str,
        intervention_value: Any
    ) -> Optional[InterventionResult]:
        """
        Simulate intervention (do-operator)
        
        Predict what would happen if we set variable to value
        """
        model = self.get_model(model_id)
        
        if not model or variable_id not in model.variables:
            return None
        
        intervention_id = f"INT-{uuid.uuid4().hex[:8]}"
        
        # Simple simulation: propagate value to descendants
        effects = {}
        descendants = model.get_descendants(variable_id)
        
        for desc_id in descendants:
            # Simplified: assume linear propagation
            # In real implementation, use structural equations
            effects[desc_id] = f"Affected by intervention on {variable_id}"
        
        result = InterventionResult(
            intervention_id=intervention_id,
            variable=variable_id,
            value=intervention_value,
            effects=effects,
            confidence=0.7,
            causal_path=[variable_id] + list(descendants)[:5],
            explanation=f"Intervention on {variable_id} affects {len(descendants)} variables"
        )
        
        self.interventions[intervention_id] = result
        self._update_stats()
        
        return result
    
    def estimate_effect(
        self,
        model_id: str,
        treatment: str,
        outcome: str
    ) -> Optional[Dict[str, Any]]:
        """
        Estimate causal effect of treatment on outcome
        
        Returns effect size and confidence
        """
        model = self.get_model(model_id)
        
        if not model:
            return None
        
        # Check if path exists
        has_effect = model.has_path(treatment, outcome)
        
        # Find all paths
        paths = self._find_all_paths(model, treatment, outcome)
        
        # Estimate effect
        # Simplified: in reality, use structural equations or do-calculus
        effect_size = 0.5 if has_effect else 0.0
        
        return {
            'treatment': treatment,
            'outcome': outcome,
            'has_causal_effect': has_effect,
            'effect_size': effect_size,
            'confidence': 0.7 if has_effect else 0.3,
            'num_paths': len(paths),
            'direct_effect': outcome in model.get_children(treatment),
            'paths': paths[:5]  # First 5 paths
        }
    
    def _find_all_paths(
        self,
        model: CausalModel,
        source: str,
        target: str,
        max_length: int = 5
    ) -> List[List[str]]:
        """Find all directed paths from source to target"""
        if source == target:
            return [[source]]
        
        paths = []
        queue = [([source], set([source]))]
        
        while queue:
            path, visited = queue.pop(0)
            
            if len(path) > max_length:
                continue
            
            current = path[-1]
            
            for child in model.get_children(current):
                if child in visited:
                    continue
                
                new_path = path + [child]
                
                if child == target:
                    paths.append(new_path)
                else:
                    queue.append((new_path, visited | {child}))
        
        return paths
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        return self.stats.copy()
    
    def _update_stats(self):
        """Update internal statistics"""
        self.stats['total_models'] = len(self.models)
        
        total_vars = sum(len(m.variables) for m in self.models.values())
        self.stats['total_variables'] = total_vars
        
        total_rels = sum(len(m.relationships) for m in self.models.values())
        self.stats['total_relationships'] = total_rels
        
        self.stats['total_interventions'] = len(self.interventions)
        
        if self.interventions:
            self.stats['avg_confidence'] = sum(
                i.confidence for i in self.interventions.values()
            ) / len(self.interventions)
    
    def generate_report(
        self,
        model_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive model report"""
        model = self.get_model(model_id)
        
        if not model:
            return {'error': 'Model not found'}
        
        # Identify special variables
        treatments = [v for v in model.variables.values() if v.is_treatment]
        outcomes = [v for v in model.variables.values() if v.is_outcome]
        confounders = [v for v in model.variables.values() if v.is_confounder]
        
        return {
            'model_id': model_id,
            'name': model.name,
            'num_variables': len(model.variables),
            'num_relationships': len(model.relationships),
            'num_treatments': len(treatments),
            'num_outcomes': len(outcomes),
            'num_confounders': len(confounders),
            'created_at': model.created_at.isoformat(),
            'updated_at': model.updated_at.isoformat()
        }
