"""
Temporal Logic
==============

Linear Temporal Logic (LTL) and Computation Tree Logic (CTL).
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod


class ModalityType(Enum):
    """Types of temporal modalities"""
    ALWAYS = "always"  # G (globally)
    EVENTUALLY = "eventually"  # F (finally)
    NEXT = "next"  # X
    UNTIL = "until"  # U
    RELEASE = "release"  # R
    WEAK_UNTIL = "weak_until"  # W


class TemporalOperator(Enum):
    """Temporal operators"""
    # LTL operators
    GLOBALLY = "G"  # Always
    FINALLY = "F"  # Eventually
    NEXT = "X"  # Next state
    UNTIL = "U"  # Until
    RELEASE = "R"  # Release
    
    # CTL path quantifiers
    ALL_PATHS = "A"  # For all paths
    EXISTS_PATH = "E"  # There exists a path
    
    # Boolean operators
    AND = "∧"
    OR = "∨"
    NOT = "¬"
    IMPLIES = "→"


@dataclass
class TemporalFormula(ABC):
    """Abstract base for temporal formulas"""
    
    @abstractmethod
    def evaluate(self, state: Dict[str, Any], model: 'TemporalModel') -> bool:
        """Evaluate formula in state"""
        pass
    
    @abstractmethod
    def to_string(self) -> str:
        """Convert to string representation"""
        pass


@dataclass
class AtomicProposition(TemporalFormula):
    """Atomic proposition (base formula)"""
    name: str
    
    def evaluate(self, state: Dict[str, Any], model: 'TemporalModel') -> bool:
        """Check if proposition holds in state"""
        return state.get(self.name, False)
    
    def to_string(self) -> str:
        return self.name


@dataclass
class UnaryFormula(TemporalFormula):
    """Unary temporal formula"""
    operator: TemporalOperator
    operand: TemporalFormula
    
    def evaluate(self, state: Dict[str, Any], model: 'TemporalModel') -> bool:
        """Evaluate unary formula"""
        if self.operator == TemporalOperator.NOT:
            return not self.operand.evaluate(state, model)
        elif self.operator == TemporalOperator.NEXT:
            # X φ: φ holds in next state
            next_states = model.get_next_states(state)
            if not next_states:
                return False
            return all(
                self.operand.evaluate(s, model) for s in next_states
            )
        elif self.operator == TemporalOperator.FINALLY:
            # F φ: φ holds eventually
            return self._eventually(state, model, self.operand)
        elif self.operator == TemporalOperator.GLOBALLY:
            # G φ: φ holds always
            return self._always(state, model, self.operand)
        
        return False
    
    def _eventually(
        self,
        state: Dict[str, Any],
        model: 'TemporalModel',
        formula: TemporalFormula,
        visited: Optional[Set] = None
    ) -> bool:
        """Check if formula eventually holds"""
        if visited is None:
            visited = set()
        
        state_id = model.get_state_id(state)
        
        if state_id in visited:
            return False
        
        visited.add(state_id)
        
        # Check current state
        if formula.evaluate(state, model):
            return True
        
        # Check successor states
        for next_state in model.get_next_states(state):
            if self._eventually(next_state, model, formula, visited):
                return True
        
        return False
    
    def _always(
        self,
        state: Dict[str, Any],
        model: 'TemporalModel',
        formula: TemporalFormula,
        visited: Optional[Set] = None
    ) -> bool:
        """Check if formula always holds"""
        if visited is None:
            visited = set()
        
        state_id = model.get_state_id(state)
        
        if state_id in visited:
            return True  # Cycle, already checked
        
        visited.add(state_id)
        
        # Check current state
        if not formula.evaluate(state, model):
            return False
        
        # Check all successor states
        for next_state in model.get_next_states(state):
            if not self._always(next_state, model, formula, visited):
                return False
        
        return True
    
    def to_string(self) -> str:
        op_str = self.operator.value
        return f"{op_str}({self.operand.to_string()})"


@dataclass
class BinaryFormula(TemporalFormula):
    """Binary temporal formula"""
    operator: TemporalOperator
    left: TemporalFormula
    right: TemporalFormula
    
    def evaluate(self, state: Dict[str, Any], model: 'TemporalModel') -> bool:
        """Evaluate binary formula"""
        if self.operator == TemporalOperator.AND:
            return (
                self.left.evaluate(state, model) and
                self.right.evaluate(state, model)
            )
        elif self.operator == TemporalOperator.OR:
            return (
                self.left.evaluate(state, model) or
                self.right.evaluate(state, model)
            )
        elif self.operator == TemporalOperator.IMPLIES:
            return (
                not self.left.evaluate(state, model) or
                self.right.evaluate(state, model)
            )
        elif self.operator == TemporalOperator.UNTIL:
            # φ U ψ: φ holds until ψ holds
            return self._until(state, model, self.left, self.right)
        
        return False
    
    def _until(
        self,
        state: Dict[str, Any],
        model: 'TemporalModel',
        phi: TemporalFormula,
        psi: TemporalFormula,
        visited: Optional[Set] = None
    ) -> bool:
        """Check if phi holds until psi"""
        if visited is None:
            visited = set()
        
        state_id = model.get_state_id(state)
        
        if state_id in visited:
            return False
        
        visited.add(state_id)
        
        # Check if psi holds (until condition met)
        if psi.evaluate(state, model):
            return True
        
        # Check if phi holds (must hold before psi)
        if not phi.evaluate(state, model):
            return False
        
        # Check successor states
        for next_state in model.get_next_states(state):
            if self._until(next_state, model, phi, psi, visited):
                return True
        
        return False
    
    def to_string(self) -> str:
        op_str = self.operator.value
        return f"({self.left.to_string()} {op_str} {self.right.to_string()})"


@dataclass
class LTLFormula(TemporalFormula):
    """
    Linear Temporal Logic formula
    
    Temporal logic over linear time
    """
    formula: TemporalFormula
    
    def evaluate(self, state: Dict[str, Any], model: 'TemporalModel') -> bool:
        """Evaluate LTL formula"""
        return self.formula.evaluate(state, model)
    
    def to_string(self) -> str:
        return self.formula.to_string()


@dataclass
class CTLFormula(TemporalFormula):
    """
    Computation Tree Logic formula
    
    Temporal logic over branching time
    """
    path_quantifier: TemporalOperator  # A or E
    temporal_operator: TemporalOperator  # G, F, X, U
    operand: TemporalFormula
    
    def evaluate(self, state: Dict[str, Any], model: 'TemporalModel') -> bool:
        """Evaluate CTL formula"""
        if self.path_quantifier == TemporalOperator.ALL_PATHS:
            # For all paths
            if self.temporal_operator == TemporalOperator.GLOBALLY:
                # AG φ: φ holds on all paths always
                return self._ag(state, model, self.operand)
            elif self.temporal_operator == TemporalOperator.FINALLY:
                # AF φ: φ holds on all paths eventually
                return self._af(state, model, self.operand)
            elif self.temporal_operator == TemporalOperator.NEXT:
                # AX φ: φ holds in all next states
                next_states = model.get_next_states(state)
                return all(
                    self.operand.evaluate(s, model) for s in next_states
                )
        
        elif self.path_quantifier == TemporalOperator.EXISTS_PATH:
            # There exists a path
            if self.temporal_operator == TemporalOperator.GLOBALLY:
                # EG φ: φ holds on some path always
                return self._eg(state, model, self.operand)
            elif self.temporal_operator == TemporalOperator.FINALLY:
                # EF φ: φ holds on some path eventually
                return self._ef(state, model, self.operand)
            elif self.temporal_operator == TemporalOperator.NEXT:
                # EX φ: φ holds in some next state
                next_states = model.get_next_states(state)
                return any(
                    self.operand.evaluate(s, model) for s in next_states
                )
        
        return False
    
    def _ag(
        self,
        state: Dict[str, Any],
        model: 'TemporalModel',
        formula: TemporalFormula,
        visited: Optional[Set] = None
    ) -> bool:
        """AG φ: Always globally on all paths"""
        if visited is None:
            visited = set()
        
        state_id = model.get_state_id(state)
        
        if state_id in visited:
            return True
        
        visited.add(state_id)
        
        # Check current state
        if not formula.evaluate(state, model):
            return False
        
        # Check all paths
        for next_state in model.get_next_states(state):
            if not self._ag(next_state, model, formula, visited):
                return False
        
        return True
    
    def _af(
        self,
        state: Dict[str, Any],
        model: 'TemporalModel',
        formula: TemporalFormula,
        visited: Optional[Set] = None
    ) -> bool:
        """AF φ: Eventually on all paths"""
        if visited is None:
            visited = set()
        
        state_id = model.get_state_id(state)
        
        if state_id in visited:
            return False
        
        visited.add(state_id)
        
        # Check current state
        if formula.evaluate(state, model):
            return True
        
        # All paths must eventually satisfy
        next_states = model.get_next_states(state)
        if not next_states:
            return False
        
        return all(
            self._af(s, model, formula, visited) for s in next_states
        )
    
    def _eg(
        self,
        state: Dict[str, Any],
        model: 'TemporalModel',
        formula: TemporalFormula,
        visited: Optional[Set] = None
    ) -> bool:
        """EG φ: Always on some path"""
        if visited is None:
            visited = set()
        
        state_id = model.get_state_id(state)
        
        if state_id in visited:
            return True  # Found cycle
        
        visited.add(state_id)
        
        # Check current state
        if not formula.evaluate(state, model):
            return False
        
        # At least one path must continue
        for next_state in model.get_next_states(state):
            if self._eg(next_state, model, formula, visited):
                return True
        
        return False
    
    def _ef(
        self,
        state: Dict[str, Any],
        model: 'TemporalModel',
        formula: TemporalFormula,
        visited: Optional[Set] = None
    ) -> bool:
        """EF φ: Eventually on some path"""
        if visited is None:
            visited = set()
        
        state_id = model.get_state_id(state)
        
        if state_id in visited:
            return False
        
        visited.add(state_id)
        
        # Check current state
        if formula.evaluate(state, model):
            return True
        
        # At least one path must satisfy
        for next_state in model.get_next_states(state):
            if self._ef(next_state, model, formula, visited):
                return True
        
        return False
    
    def to_string(self) -> str:
        path = self.path_quantifier.value
        temp = self.temporal_operator.value
        return f"{path}{temp}({self.operand.to_string()})"


class TemporalModel:
    """
    Temporal model (Kripke structure)
    
    States and transitions for temporal logic evaluation
    """
    
    def __init__(self):
        # States: {state_id: {prop: bool}}
        self.states: Dict[str, Dict[str, Any]] = {}
        
        # Transitions: {state_id: [next_state_ids]}
        self.transitions: Dict[str, List[str]] = {}
        
        # Initial state
        self.initial_state: Optional[str] = None
    
    def add_state(
        self,
        state_id: str,
        propositions: Dict[str, Any]
    ):
        """Add state to model"""
        self.states[state_id] = propositions
        
        if state_id not in self.transitions:
            self.transitions[state_id] = []
        
        if self.initial_state is None:
            self.initial_state = state_id
    
    def add_transition(self, from_state: str, to_state: str):
        """Add transition between states"""
        if from_state not in self.transitions:
            self.transitions[from_state] = []
        
        self.transitions[from_state].append(to_state)
    
    def get_state_id(self, state: Dict[str, Any]) -> str:
        """Get ID for state"""
        # Find matching state
        for state_id, props in self.states.items():
            if props == state:
                return state_id
        
        # Create new state ID
        return f"state_{len(self.states)}"
    
    def get_next_states(self, state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get successor states"""
        state_id = self.get_state_id(state)
        
        next_ids = self.transitions.get(state_id, [])
        
        return [self.states[next_id] for next_id in next_ids]


class TemporalLogic:
    """
    Temporal logic reasoning system
    
    Supports LTL and CTL
    """
    
    def __init__(self):
        self.model = TemporalModel()
        
        # Formula library
        self.formulas: Dict[str, TemporalFormula] = {}
        
        # Statistics
        self.stats = {
            'total_states': 0,
            'total_formulas': 0,
            'evaluations': 0
        }
    
    def add_state(
        self,
        state_id: str,
        propositions: Dict[str, Any]
    ):
        """Add state to model"""
        self.model.add_state(state_id, propositions)
        self.stats['total_states'] = len(self.model.states)
    
    def add_transition(self, from_state: str, to_state: str):
        """Add transition"""
        self.model.add_transition(from_state, to_state)
    
    def add_formula(self, formula_id: str, formula: TemporalFormula):
        """Add formula to library"""
        self.formulas[formula_id] = formula
        self.stats['total_formulas'] = len(self.formulas)
    
    def evaluate_formula(
        self,
        formula: TemporalFormula,
        state_id: Optional[str] = None
    ) -> bool:
        """Evaluate formula in state"""
        # Default to initial state
        if state_id is None:
            state_id = self.model.initial_state
        
        if state_id not in self.model.states:
            return False
        
        state = self.model.states[state_id]
        
        result = formula.evaluate(state, self.model)
        
        self.stats['evaluations'] += 1
        
        return result
    
    def check_all_formulas(
        self,
        state_id: Optional[str] = None
    ) -> Dict[str, bool]:
        """Evaluate all formulas"""
        results = {}
        
        for formula_id, formula in self.formulas.items():
            results[formula_id] = self.evaluate_formula(formula, state_id)
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
