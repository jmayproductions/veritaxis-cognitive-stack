"""
Core Decision Theory
====================

Fundamental decision-theoretic concepts and structures.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class DecisionContext(Enum):
    """Types of decision contexts"""
    CERTAINTY = "certainty"
    RISK = "risk"
    UNCERTAINTY = "uncertainty"
    AMBIGUITY = "ambiguity"


@dataclass
class State:
    """
    State of the world
    
    Represents possible states of nature
    """
    
    state_id: str
    name: str
    description: str = ""
    
    # Probability (if known)
    probability: Optional[float] = None
    
    def __post_init__(self):
        if not self.state_id:
            self.state_id = f"state_{uuid.uuid4().hex[:8]}"
    
    def is_probabilistic(self) -> bool:
        """Check if probability is known"""
        return self.probability is not None
    
    def probability_range(self) -> Tuple[float, float]:
        """
        Probability bounds
        
        [0,1] if uncertain, [p,p] if known
        """
        if self.probability is not None:
            return (self.probability, self.probability)
        return (0.0, 1.0)


@dataclass
class Outcome:
    """
    Outcome
    
    Result of an action in a state
    """
    
    outcome_id: str
    description: str
    
    # Attributes of outcome
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    # Value or utility
    value: Optional[float] = None
    
    def __post_init__(self):
        if not self.outcome_id:
            self.outcome_id = f"outcome_{uuid.uuid4().hex[:8]}"
    
    def is_valued(self) -> bool:
        """Check if value assigned"""
        return self.value is not None


@dataclass
class Alternative:
    """
    Decision alternative (action, choice)
    
    Available courses of action
    """
    
    alternative_id: str
    name: str
    description: str = ""
    
    # Outcomes by state
    outcomes: Dict[State, Outcome] = field(default_factory=dict)
    
    # Cost or constraint
    cost: Optional[float] = None
    
    def __post_init__(self):
        if not self.alternative_id:
            self.alternative_id = f"alternative_{uuid.uuid4().hex[:8]}"
    
    def get_outcome(self, state: State) -> Optional[Outcome]:
        """Get outcome in state"""
        return self.outcomes.get(state)
    
    def expected_value(self) -> Optional[float]:
        """
        Expected value
        
        E[V(a)] = Σ P(s) V(a,s)
        """
        if not all(s.is_probabilistic() for s in self.outcomes.keys()):
            return None
        
        ev = 0.0
        for state, outcome in self.outcomes.items():
            if state.probability is not None and outcome.value is not None:
                ev += state.probability * outcome.value
        
        return ev


@dataclass
class Consequence:
    """
    Consequence
    
    Maps (alternative, state) → outcome
    """
    
    consequence_id: str
    alternative: Alternative
    state: State
    outcome: Outcome
    
    def __post_init__(self):
        if not self.consequence_id:
            self.consequence_id = f"consequence_{uuid.uuid4().hex[:8]}"


@dataclass
class DecisionMaker:
    """
    Decision maker (agent)
    
    Entity making decisions
    """
    
    dm_id: str
    name: str
    
    # Preference structure
    preferences: Optional[Callable] = None
    
    # Beliefs about states
    beliefs: Dict[State, float] = field(default_factory=dict)
    
    # Risk attitude
    risk_attitude: str = "neutral"  # neutral, averse, seeking
    
    def __post_init__(self):
        if not self.dm_id:
            self.dm_id = f"dm_{uuid.uuid4().hex[:8]}"
    
    def update_belief(self, state: State, probability: float):
        """Update belief about state"""
        if 0.0 <= probability <= 1.0:
            self.beliefs[state] = probability
    
    def prefers(self, a1: Alternative, a2: Alternative) -> bool:
        """
        Preference relation
        
        a1 ≿ a2 (a1 weakly preferred to a2)
        """
        if self.preferences:
            return self.preferences(a1, a2)
        return False


@dataclass
class Decision:
    """
    Decision problem
    
    D = (A, S, C, P)
    A: alternatives
    S: states
    C: consequences
    P: probabilities
    """
    
    decision_id: str
    name: str
    description: str = ""
    
    # Decision elements
    alternatives: Set[Alternative] = field(default_factory=set)
    states: Set[State] = field(default_factory=set)
    consequences: List[Consequence] = field(default_factory=list)
    
    # Decision maker
    decision_maker: Optional[DecisionMaker] = None
    
    # Context
    context: DecisionContext = DecisionContext.UNCERTAINTY
    
    def __post_init__(self):
        if not self.decision_id:
            self.decision_id = f"decision_{uuid.uuid4().hex[:8]}"
    
    def add_alternative(self, alternative: Alternative):
        """Add decision alternative"""
        self.alternatives.add(alternative)
    
    def add_state(self, state: State):
        """Add state of world"""
        self.states.add(state)
    
    def add_consequence(self, alternative: Alternative, state: State, outcome: Outcome):
        """Add consequence mapping"""
        consequence = Consequence(
            consequence_id=f"c_{len(self.consequences)}",
            alternative=alternative,
            state=state,
            outcome=outcome
        )
        self.consequences.append(consequence)
    
    def is_well_defined(self) -> bool:
        """
        Check if decision well-defined
        
        Need at least 2 alternatives and 1 state
        """
        return len(self.alternatives) >= 2 and len(self.states) >= 1
    
    def decision_matrix(self) -> Dict[Tuple[Alternative, State], Outcome]:
        """
        Decision matrix
        
        Maps (a,s) → outcome
        """
        matrix = {}
        for consequence in self.consequences:
            matrix[(consequence.alternative, consequence.state)] = consequence.outcome
        return matrix


@dataclass
class DecisionTheoryModule:
    """
    Decision Theory Module
    
    Manages decision problems and analyses
    """
    
    module_id: str = "decision_theory"
    
    # Decisions
    decisions: Dict[str, Decision] = field(default_factory=dict)
    
    # Decision makers
    decision_makers: Dict[str, DecisionMaker] = field(default_factory=dict)
    
    # Alternatives catalog
    alternatives: Dict[str, Alternative] = field(default_factory=dict)
    
    def create_decision(
        self,
        name: str,
        context: DecisionContext = DecisionContext.UNCERTAINTY,
        description: str = ""
    ) -> Decision:
        """Create new decision problem"""
        decision = Decision(
            decision_id=f"decision_{len(self.decisions)}",
            name=name,
            description=description,
            context=context
        )
        self.decisions[decision.decision_id] = decision
        return decision
    
    def create_decision_maker(self, name: str, risk_attitude: str = "neutral") -> DecisionMaker:
        """Create new decision maker"""
        dm = DecisionMaker(
            dm_id=f"dm_{len(self.decision_makers)}",
            name=name,
            risk_attitude=risk_attitude
        )
        self.decision_makers[dm.dm_id] = dm
        return dm
    
    def create_alternative(self, name: str, description: str = "") -> Alternative:
        """Create decision alternative"""
        alt = Alternative(
            alternative_id=f"alt_{len(self.alternatives)}",
            name=name,
            description=description
        )
        self.alternatives[alt.alternative_id] = alt
        return alt
    
    def statistics(self) -> Dict[str, Any]:
        """Module statistics"""
        return {
            "total_decisions": len(self.decisions),
            "total_decision_makers": len(self.decision_makers),
            "total_alternatives": len(self.alternatives),
            "decisions_by_context": {
                ctx.value: sum(1 for d in self.decisions.values() if d.context == ctx)
                for ctx in DecisionContext
            }
        }


__all__ = [
    'DecisionTheoryModule',
    'Decision',
    'DecisionMaker',
    'Outcome',
    'Alternative',
    'State',
    'Consequence',
    'DecisionContext',
]
