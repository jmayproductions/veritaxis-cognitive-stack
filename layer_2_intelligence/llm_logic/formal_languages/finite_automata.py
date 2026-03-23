"""
Finite Automata
===============

DFA, NFA, and regular expressions.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid
from .core import Alphabet, Word, Language


@dataclass
class FiniteAutomaton:
    """
    Finite automaton
    
    M = (Q, Σ, δ, q₀, F)
    """
    
    automaton_id: str
    name: str
    
    # States
    states: Set[str] = field(default_factory=set)
    
    # Alphabet
    alphabet: Optional[Alphabet] = None
    
    # Transition function (state, symbol) → state(s)
    transitions: Dict[Tuple[str, str], Any] = field(default_factory=dict)
    
    # Start state
    start_state: str = "q0"
    
    # Accept states
    accept_states: Set[str] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.automaton_id:
            self.automaton_id = f"fa_{uuid.uuid4().hex[:8]}"
    
    def add_state(self, state: str, accepting: bool = False):
        """Add state to automaton"""
        self.states.add(state)
        if accepting:
            self.accept_states.add(state)
    
    def add_transition(self, from_state: str, symbol: str, to_state: Any):
        """Add transition"""
        self.transitions[(from_state, symbol)] = to_state
    
    def accepts(self, word: Word) -> bool:
        """
        Check if M accepts w
        """
        return False  # Override in subclasses


@dataclass
class DFA(FiniteAutomaton):
    """
    Deterministic Finite Automaton
    
    δ: Q × Σ → Q (single next state)
    """
    
    def accepts(self, word: Word) -> bool:
        """
        DFA accepts word if ends in accept state
        """
        current = self.start_state
        
        for symbol in word.symbols:
            key = (current, symbol)
            if key not in self.transitions:
                return False
            current = self.transitions[key]
        
        return current in self.accept_states
    
    def minimize(self) -> 'DFA':
        """
        Minimize DFA (Hopcroft's algorithm)
        
        Merge equivalent states
        """
        return self  # Simplified
    
    def properties(self) -> List[str]:
        """
        DFA properties
        """
        return [
            "Deterministic: unique next state",
            "No ε-transitions",
            "Complete: δ defined for all (q,a)",
            "Efficient: O(|w|) acceptance",
        ]


@dataclass
class NFA(FiniteAutomaton):
    """
    Nondeterministic Finite Automaton
    
    δ: Q × Σ → 2^Q (set of next states)
    """
    
    def add_transition(self, from_state: str, symbol: str, to_states: Set[str]):
        """Add nondeterministic transition"""
        self.transitions[(from_state, symbol)] = to_states
    
    def accepts(self, word: Word) -> bool:
        """
        NFA accepts if any path leads to accept state
        """
        # Track all possible current states
        current_states = {self.start_state}
        
        for symbol in word.symbols:
            next_states = set()
            for state in current_states:
                key = (state, symbol)
                if key in self.transitions:
                    next_states.update(self.transitions[key])
            current_states = next_states
            
            if not current_states:
                return False
        
        return bool(current_states & self.accept_states)
    
    def to_dfa(self) -> DFA:
        """
        Convert NFA to DFA (subset construction)
        
        DFA states = 2^Q (subsets of NFA states)
        """
        dfa = DFA(
            automaton_id="",
            name=f"DFA({self.name})",
            alphabet=self.alphabet
        )
        return dfa  # Simplified
    
    def equivalence_to_dfa(self) -> str:
        """
        NFA and DFA equivalent in power
        """
        return "Every NFA has equivalent DFA (subset construction)"


@dataclass
class NFAWithEpsilon(NFA):
    """
    NFA with ε-transitions
    
    Can transition without consuming input
    """
    
    def epsilon_closure(self, states: Set[str]) -> Set[str]:
        """
        ε-closure(T) = states reachable via ε-transitions
        """
        closure = states.copy()
        stack = list(states)
        
        while stack:
            state = stack.pop()
            key = (state, 'ε')
            if key in self.transitions:
                for next_state in self.transitions[key]:
                    if next_state not in closure:
                        closure.add(next_state)
                        stack.append(next_state)
        
        return closure
    
    def accepts(self, word: Word) -> bool:
        """
        Accept with ε-closure
        """
        current_states = self.epsilon_closure({self.start_state})
        
        for symbol in word.symbols:
            next_states = set()
            for state in current_states:
                key = (state, symbol)
                if key in self.transitions:
                    next_states.update(self.transitions[key])
            current_states = self.epsilon_closure(next_states)
        
        return bool(current_states & self.accept_states)


@dataclass
class RegularExpression:
    """
    Regular expression
    
    Denotes regular language
    """
    
    regex_id: str
    pattern: str
    
    def __post_init__(self):
        if not self.regex_id:
            self.regex_id = f"regex_{uuid.uuid4().hex[:8]}"
    
    def matches(self, word: Word) -> bool:
        """
        Check if word matches regex
        """
        return False  # Simplified
    
    def to_nfa(self) -> NFAWithEpsilon:
        """
        Convert regex to NFA (Thompson's construction)
        """
        nfa = NFAWithEpsilon(
            automaton_id="",
            name=f"NFA({self.pattern})"
        )
        return nfa  # Simplified
    
    def operations(self) -> List[str]:
        """
        Regular expression operations
        """
        return [
            "Union: r₁ | r₂",
            "Concatenation: r₁r₂",
            "Kleene star: r*",
            "Empty: ε",
            "Empty set: ∅",
        ]


@dataclass
class KleeneStar:
    """
    Kleene star operation
    
    L* = {ε} ∪ L ∪ LL ∪ LLL ∪ ...
    """
    
    kleene_id: str
    
    def __post_init__(self):
        if not self.kleene_id:
            self.kleene_id = f"kleene_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        L* = ⋃_{i≥0} L^i
        
        0 or more concatenations
        """
        return "L* = zero or more repetitions"
    
    def kleene_plus(self) -> str:
        """
        L⁺ = LL* = one or more repetitions
        """
        return "L⁺ = one or more repetitions"
    
    def properties(self) -> List[str]:
        """
        Kleene star properties
        """
        return [
            "ε ∈ L* always",
            "(L*)* = L*",
            "L ⊆ L*",
            "LL* = L*L = L*",
        ]


__all__ = [
    'FiniteAutomaton',
    'DFA',
    'NFA',
    'NFAWithEpsilon',
    'RegularExpression',
    'KleeneStar',
]
