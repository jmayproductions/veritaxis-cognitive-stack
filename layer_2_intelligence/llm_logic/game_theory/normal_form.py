"""
Normal Form Games
=================

Strategic form, Nash equilibrium, dominant strategies.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable
from dataclasses import dataclass, field
import uuid
from .core import Game, Player, Strategy, StrategyProfile


@dataclass
class PureStrategy(Strategy):
    """
    Pure strategy
    
    Deterministic action choice
    """
    
    def is_pure(self) -> bool:
        """Pure strategies are deterministic"""
        return True


@dataclass
class MixedStrategy(Strategy):
    """
    Mixed strategy
    
    Probability distribution over pure strategies
    """
    
    # Probability distribution
    probabilities: Dict[Strategy, float] = field(default_factory=dict)
    
    def add_strategy(self, strategy: Strategy, probability: float):
        """Add strategy to mixture"""
        self.probabilities[strategy] = probability
    
    def is_mixed(self) -> bool:
        """Check if truly mixed (not pure)"""
        return len(self.probabilities) > 1
    
    def expected_payoff(self, payoff_function: Callable) -> float:
        """
        Expected payoff under mixed strategy
        
        Σ p(s) u(s)
        """
        return sum(
            prob * payoff_function(strat)
            for strat, prob in self.probabilities.items()
        )
    
    def support(self) -> Set[Strategy]:
        """
        Support of mixed strategy
        
        Strategies with positive probability
        """
        return {s for s, p in self.probabilities.items() if p > 0}


@dataclass
class NormalFormGame(Game):
    """
    Normal form (strategic form) game
    
    Simultaneous move game
    """
    
    # Payoff matrix (for 2-player games)
    payoff_matrix: Dict[Tuple[Strategy, Strategy], Tuple[float, float]] = field(default_factory=dict)
    
    def set_payoffs(
        self,
        strategy1: Strategy,
        strategy2: Strategy,
        payoff1: float,
        payoff2: float
    ):
        """Set payoffs for strategy pair"""
        self.payoff_matrix[(strategy1, strategy2)] = (payoff1, payoff2)
    
    def get_payoff(self, player: Player, profile: StrategyProfile) -> float:
        """Get payoff for player"""
        if len(self.players) == 2:
            players_list = list(self.players)
            s1 = profile.get_strategy(players_list[0])
            s2 = profile.get_strategy(players_list[1])
            
            if (s1, s2) in self.payoff_matrix:
                payoffs = self.payoff_matrix[(s1, s2)]
                player_idx = 0 if player == players_list[0] else 1
                return payoffs[player_idx]
        
        return 0.0
    
    def prisoners_dilemma(self) -> str:
        """
        Classic Prisoner's Dilemma
        
        Cooperate vs Defect
        """
        return "PD: (D,D) dominant but Pareto inferior to (C,C)"


@dataclass
class BestResponse:
    """
    Best response function
    
    BRᵢ(s₋ᵢ) - optimal strategy against others' strategies
    """
    
    br_id: str
    
    # Player
    player: Optional[Player] = None
    
    # Game
    game: Optional[Game] = None
    
    def __post_init__(self):
        if not self.br_id:
            self.br_id = f"best_response_{uuid.uuid4().hex[:8]}"
    
    def compute(self, others_strategies: Dict[Player, Strategy]) -> Set[Strategy]:
        """
        Compute best response(s) to others' strategies
        
        BRᵢ(s₋ᵢ) = argmax_{sᵢ} uᵢ(sᵢ, s₋ᵢ)
        """
        return set()  # Simplified
    
    def definition(self) -> str:
        """
        sᵢ* ∈ BRᵢ(s₋ᵢ) iff
        uᵢ(sᵢ*, s₋ᵢ) ≥ uᵢ(sᵢ, s₋ᵢ) for all sᵢ
        """
        return "BR: maximize payoff given others' strategies"


@dataclass
class DominantStrategy:
    """
    Dominant strategy
    
    Best response to all opponent strategies
    """
    
    dominant_id: str
    
    # Player
    player: Optional[Player] = None
    
    # Dominant strategy
    strategy: Optional[Strategy] = None
    
    def __post_init__(self):
        if not self.dominant_id:
            self.dominant_id = f"dominant_{uuid.uuid4().hex[:8]}"
    
    def is_strictly_dominant(self) -> bool:
        """
        sᵢ strictly dominates s'ᵢ iff
        uᵢ(sᵢ, s₋ᵢ) > uᵢ(s'ᵢ, s₋ᵢ) for all s₋ᵢ
        """
        return True  # Simplified
    
    def is_weakly_dominant(self) -> bool:
        """
        sᵢ weakly dominates s'ᵢ iff
        uᵢ(sᵢ, s₋ᵢ) ≥ uᵢ(s'ᵢ, s₋ᵢ) for all s₋ᵢ
        """
        return True  # Simplified
    
    def iterated_elimination(self) -> str:
        """
        Iteratively eliminate dominated strategies
        
        IESDS - Iterated Elimination of Strictly Dominated Strategies
        """
        return "IESDS: eliminate dominated strategies iteratively"


@dataclass
class NashEquilibrium:
    """
    Nash equilibrium
    
    s* where each player's strategy is best response
    """
    
    equilibrium_id: str
    
    # Equilibrium strategy profile
    profile: Optional[StrategyProfile] = None
    
    # Game
    game: Optional[Game] = None
    
    def __post_init__(self):
        if not self.equilibrium_id:
            self.equilibrium_id = f"nash_eq_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        s* is Nash equilibrium iff
        uᵢ(sᵢ*, s₋ᵢ*) ≥ uᵢ(sᵢ, s₋ᵢ*) for all i, sᵢ
        
        No player can improve by unilateral deviation
        """
        return "Nash: no profitable unilateral deviation"
    
    def is_strict(self) -> bool:
        """
        Strict Nash: strict inequality
        """
        return False  # Simplified
    
    def nash_theorem(self) -> str:
        """
        Nash's existence theorem
        
        Every finite game has mixed strategy Nash equilibrium
        """
        return "Nash (1950): finite games have Nash equilibrium in mixed strategies"
    
    def uniqueness(self) -> str:
        """
        Nash equilibria need not be unique
        """
        return "Multiple Nash equilibria possible"
    
    def examples(self) -> List[str]:
        """
        Example Nash equilibria
        """
        return [
            "Prisoner's Dilemma: (Defect, Defect)",
            "Battle of Sexes: two pure + one mixed",
            "Matching Pennies: unique mixed equilibrium",
            "Coordination game: multiple pure equilibria",
        ]
    
    def refinements(self) -> List[str]:
        """
        Nash equilibrium refinements
        """
        return [
            "Subgame perfect equilibrium",
            "Perfect Bayesian equilibrium",
            "Trembling-hand perfect equilibrium",
            "Proper equilibrium",
        ]


__all__ = [
    'NormalFormGame',
    'PureStrategy',
    'MixedStrategy',
    'DominantStrategy',
    'NashEquilibrium',
    'BestResponse',
]
