"""
Cooperative Game Theory
========================

Coalitions, Shapley value, core.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable
from dataclasses import dataclass, field
import uuid
from .core import Game, Player


@dataclass
class Coalition:
    """
    Coalition S ⊆ N
    
    Subset of players
    """
    
    coalition_id: str
    
    # Members
    members: Set[Player] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.coalition_id:
            self.coalition_id = f"coalition_{uuid.uuid4().hex[:8]}"
    
    def size(self) -> int:
        """Coalition size |S|"""
        return len(self.members)
    
    def add_member(self, player: Player):
        """Add player to coalition"""
        self.members.add(player)
    
    def contains(self, player: Player) -> bool:
        """Check if player in coalition"""
        return player in self.members


@dataclass
class CharacteristicFunction:
    """
    Characteristic function v: 2^N → ℝ
    
    Value of each coalition
    """
    
    cf_id: str
    
    # Coalition values
    values: Dict[frozenset, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.cf_id:
            self.cf_id = f"char_func_{uuid.uuid4().hex[:8]}"
    
    def set_value(self, coalition: Coalition, value: float):
        """Set value for coalition"""
        members_frozen = frozenset(coalition.members)
        self.values[members_frozen] = value
    
    def get_value(self, coalition: Coalition) -> float:
        """Get coalition value v(S)"""
        members_frozen = frozenset(coalition.members)
        return self.values.get(members_frozen, 0.0)
    
    def is_superadditive(self) -> bool:
        """
        v(S ∪ T) ≥ v(S) + v(T) for disjoint S, T
        
        Cooperation beneficial
        """
        return True  # Simplified


@dataclass
class CooperativeGame(Game):
    """
    Cooperative game (N, v)
    
    Players can form binding agreements
    """
    
    # Characteristic function
    characteristic_function: Optional[CharacteristicFunction] = None
    
    def grand_coalition_value(self) -> float:
        """
        Value of grand coalition v(N)
        """
        if self.characteristic_function:
            grand_coalition = Coalition(coalition_id="")
            grand_coalition.members = self.players
            return self.characteristic_function.get_value(grand_coalition)
        return 0.0


@dataclass
class ShapleyValue:
    """
    Shapley value
    
    Fair allocation based on marginal contributions
    """
    
    shapley_id: str
    
    # Game
    game: Optional[CooperativeGame] = None
    
    # Payoff allocation
    allocation: Dict[Player, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.shapley_id:
            self.shapley_id = f"shapley_{uuid.uuid4().hex[:8]}"
    
    def compute(self) -> Dict[Player, float]:
        """
        Compute Shapley value
        
        φᵢ(v) = Σ_{S⊆N\{i}} |S|!(n-|S|-1)!/n! [v(S∪{i}) - v(S)]
        
        Average marginal contribution over all orderings
        """
        return {}  # Simplified
    
    def axioms(self) -> List[str]:
        """
        Shapley axioms uniquely determine φ
        """
        return [
            "Efficiency: Σφᵢ = v(N)",
            "Symmetry: equal contribution → equal payoff",
            "Null player: v(S∪{i}) = v(S) → φᵢ = 0",
            "Additivity: φ(v+w) = φ(v) + φ(w)",
        ]
    
    def interpretation(self) -> str:
        """
        Expected marginal contribution
        
        Average over all joining orders
        """
        return "Shapley: average marginal contribution"


@dataclass
class Core:
    """
    Core
    
    Allocations no coalition can improve upon
    """
    
    core_id: str
    
    # Game
    game: Optional[CooperativeGame] = None
    
    def __post_init__(self):
        if not self.core_id:
            self.core_id = f"core_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        x ∈ Core iff:
        1. Efficiency: Σxᵢ = v(N)
        2. Stability: Σ_{i∈S} xᵢ ≥ v(S) for all S
        
        No coalition has incentive to deviate
        """
        return "Core: stable allocations"
    
    def is_empty(self) -> bool:
        """
        Core may be empty
        """
        return False  # Simplified
    
    def balancedness(self) -> str:
        """
        Bondareva-Shapley theorem
        
        Core non-empty ⟺ game is balanced
        """
        return "Balanced games have non-empty core"


@dataclass
class NucleolusSolution:
    """
    Nucleolus
    
    Lexicographically minimize dissatisfaction
    """
    
    nucleolus_id: str
    
    # Allocation
    allocation: Dict[Player, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.nucleolus_id:
            self.nucleolus_id = f"nucleolus_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Minimize largest excess
        
        Excess: e(S,x) = v(S) - Σ_{i∈S} xᵢ
        """
        return "Nucleolus: minimize lexicographic excess"
    
    def uniqueness(self) -> str:
        """
        Nucleolus is always unique
        """
        return "Nucleolus unique (when exists)"
    
    def in_core(self) -> str:
        """
        If core non-empty, nucleolus ∈ core
        """
        return "Nucleolus in core (if non-empty)"


__all__ = [
    'CooperativeGame',
    'Coalition',
    'CharacteristicFunction',
    'ShapleyValue',
    'Core',
    'NucleolusSolution',
]
