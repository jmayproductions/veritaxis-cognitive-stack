"""
Turing Machines
===============

Universal computation model.
"""

from typing import Dict, List, Set, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid
from .core import Word, Language


class Direction(Enum):
    """Tape head direction"""
    LEFT = "L"
    RIGHT = "R"
    STAY = "S"


@dataclass
class TuringMachine:
    """
    Turing machine
    
    M = (Q, Σ, Γ, δ, q₀, q_accept, q_reject)
    """
    
    tm_id: str
    name: str
    
    # States
    states: Set[str] = field(default_factory=set)
    
    # Input alphabet
    input_alphabet: Set[str] = field(default_factory=set)
    
    # Tape alphabet (Σ ⊆ Γ)
    tape_alphabet: Set[str] = field(default_factory=set)
    
    # Transition function: (state, symbol) → (state, symbol, direction)
    transitions: Dict[Tuple[str, str], Tuple[str, str, Direction]] = field(default_factory=dict)
    
    # Start state
    start_state: str = "q0"
    
    # Accept state
    accept_state: str = "q_accept"
    
    # Reject state
    reject_state: str = "q_reject"
    
    # Blank symbol
    blank: str = "␣"
    
    def __post_init__(self):
        if not self.tm_id:
            self.tm_id = f"tm_{uuid.uuid4().hex[:8]}"
        
        # Ensure blank in tape alphabet
        self.tape_alphabet.add(self.blank)
    
    def compute(self, word: Word) -> bool:
        """
        Run TM on input
        
        Returns True if accepts, False if rejects
        May not halt!
        """
        # Initialize tape with input
        tape = list(word.symbols) + [self.blank]
        head = 0
        state = self.start_state
        
        # Simulate (with step limit for safety)
        max_steps = 10000
        steps = 0
        
        while state not in {self.accept_state, self.reject_state} and steps < max_steps:
            # Current symbol
            symbol = tape[head] if head < len(tape) else self.blank
            
            # Transition
            key = (state, symbol)
            if key not in self.transitions:
                return False  # Reject
            
            next_state, write_symbol, direction = self.transitions[key]
            
            # Write symbol
            if head >= len(tape):
                tape.extend([self.blank] * (head - len(tape) + 1))
            tape[head] = write_symbol
            
            # Move head
            if direction == Direction.LEFT:
                head = max(0, head - 1)
            elif direction == Direction.RIGHT:
                head += 1
            
            state = next_state
            steps += 1
        
        return state == self.accept_state
    
    def recognizes(self) -> Language:
        """
        L(M) = {w : M accepts w}
        """
        return Language(
            language_id="",
            name=f"L({self.name})"
        )


@dataclass
class MultiTapeTuringMachine(TuringMachine):
    """
    Multi-tape Turing machine
    
    k independent tapes
    """
    
    num_tapes: int = 1
    
    def equivalence_to_single_tape(self) -> str:
        """
        k-tape TM equivalent to 1-tape TM
        
        Simulate with encoding
        """
        return "Multi-tape ⟺ single-tape (polynomial slowdown)"


@dataclass
class NondeterministicTuringMachine(TuringMachine):
    """
    Nondeterministic Turing machine
    
    Multiple possible transitions
    """
    
    # NTM transitions: (state, symbol) → set of (state, symbol, direction)
    ntm_transitions: Dict[Tuple[str, str], Set[Tuple[str, str, Direction]]] = field(default_factory=dict)
    
    def accepts(self, word: Word) -> bool:
        """
        NTM accepts if any computation path accepts
        """
        return False  # Simplified
    
    def equivalence_to_dtm(self) -> str:
        """
        NTM ⟺ DTM
        
        Simulate by breadth-first search
        """
        return "NTM equivalent to DTM (exponential slowdown)"


@dataclass
class UniversalTuringMachine:
    """
    Universal Turing machine
    
    Simulates any TM given its description
    """
    
    utm_id: str
    
    def __post_init__(self):
        if not self.utm_id:
            self.utm_id = f"utm_{uuid.uuid4().hex[:8]}"
    
    def simulate(self, tm_description: str, input_word: Word) -> bool:
        """
        U(⟨M⟩, w) simulates M on w
        """
        return False  # Simplified
    
    def significance(self) -> str:
        """
        Foundation of programmable computers
        
        One machine can simulate any computation
        """
        return "Universal TM = programmable computer"


@dataclass
class ChurchTuringThesis:
    """
    Church-Turing thesis
    
    Turing machines capture notion of algorithm
    """
    
    thesis_id: str
    
    def __post_init__(self):
        if not self.thesis_id:
            self.thesis_id = f"church_turing_{uuid.uuid4().hex[:8]}"
    
    def statement(self) -> str:
        """
        Every effectively computable function is Turing-computable
        """
        return "Algorithm ⟺ Turing machine"
    
    def evidence(self) -> List[str]:
        """
        Evidence for thesis
        """
        return [
            "All reasonable models equivalent to TM",
            "Lambda calculus ⟺ TM",
            "Recursive functions ⟺ TM",
            "No counterexample in 90+ years",
        ]
    
    def not_a_theorem(self) -> str:
        """
        Cannot be formally proven
        
        Connects informal (algorithm) to formal (TM)
        """
        return "Thesis, not theorem (informal concept)"


@dataclass
class HaltingProblem:
    """
    Halting problem
    
    Undecidable whether TM halts on input
    """
    
    halting_id: str
    
    def __post_init__(self):
        if not self.halting_id:
            self.halting_id = f"halting_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        HALT = {⟨M, w⟩ : M halts on w}
        """
        return "Does M halt on w?"
    
    def undecidability(self) -> str:
        """
        HALT is undecidable
        
        No TM decides HALT
        """
        return "Halting problem undecidable (Turing 1936)"
    
    def proof_by_diagonalization(self) -> str:
        """
        Assume H decides HALT, construct contradiction
        
        D(M) = opposite of H(M, ⟨M⟩)
        What does D(⟨D⟩) do?
        """
        return "Diagonalization: assume decider, derive contradiction"
    
    def significance(self) -> str:
        """
        Fundamental limitation of computation
        
        Some problems have no algorithmic solution
        """
        return "Inherent limits of computation"


__all__ = [
    'TuringMachine',
    'MultiTapeTuringMachine',
    'NondeterministicTuringMachine',
    'UniversalTuringMachine',
    'ChurchTuringThesis',
    'HaltingProblem',
]
