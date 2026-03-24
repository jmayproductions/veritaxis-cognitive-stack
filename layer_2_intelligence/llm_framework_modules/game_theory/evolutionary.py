"""
Evolutionary Game Theory
=========================

ESS, replicator dynamics, evolution of cooperation.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable
from dataclasses import dataclass, field
import uuid
from .core import Game, Player, Strategy, StrategyProfile


@dataclass
class EvolutionaryGame(Game):
    """
    Evolutionary game
    
    Population dynamics, no rationality assumption
    """
    
    # Population size
    population_size: int = 100
    
    # Strategy frequencies
    frequencies: Dict[Strategy, float] = field(default_factory=dict)
    
    def fitness(self, strategy: Strategy) -> float:
        """
        Fitness of strategy
        
        Expected payoff against population
        """
        return 0.0  # Simplified
    
    def average_fitness(self) -> float:
        """
        Average population fitness
        
        φ̄ = Σ xᵢ φᵢ
        """
        return sum(
            freq * self.fitness(strat)
            for strat, freq in self.frequencies.items()
        )


@dataclass
class EvolutionaryStableStrategy:
    """
    Evolutionary stable strategy (ESS)
    
    Strategy resistant to invasion
    """
    
    ess_id: str
    
    # ESS strategy
    strategy: Optional[Strategy] = None
    
    # Game
    game: Optional[EvolutionaryGame] = None
    
    def __post_init__(self):
        if not self.ess_id:
            self.ess_id = f"ess_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        s* is ESS iff for all s ≠ s*:
        1. u(s*, s*) ≥ u(s, s*), and
        2. if u(s*, s*) = u(s, s*), then u(s*, s) > u(s, s)
        
        Cannot be invaded by mutants
        """
        return "ESS: uninvadable strategy"
    
    def nash_relationship(self) -> str:
        """
        ESS ⟹ Nash (in symmetric game)
        
        But Nash ⇏ ESS
        """
        return "ESS implies symmetric Nash"
    
    def maynard_smith(self) -> str:
        """
        Maynard Smith & Price (1973)
        
        Introduced ESS concept
        """
        return "ESS: evolutionary stability (Maynard Smith 1973)"


@dataclass
class ReplicatorDynamics:
    """
    Replicator dynamics
    
    Evolution of strategy frequencies
    """
    
    dynamics_id: str
    
    # Game
    game: Optional[EvolutionaryGame] = None
    
    def __post_init__(self):
        if not self.dynamics_id:
            self.dynamics_id = f"replicator_{uuid.uuid4().hex[:8]}"
    
    def equation(self) -> str:
        """
        Replicator equation
        
        ẋᵢ = xᵢ(φᵢ - φ̄)
        
        Strategies with above-average fitness grow
        """
        return "ẋᵢ = xᵢ(fitness - avg_fitness)"
    
    def rest_points(self) -> str:
        """
        ESS are asymptotically stable rest points
        """
        return "ESS corresponds to stable equilibrium"
    
    def folk_theorem(self) -> str:
        """
        Nash equilibria are rest points
        
        But not all rest points are Nash
        """
        return "Nash ⟹ rest point (not converse)"


@dataclass
class HawkDoveGame:
    """
    Hawk-Dove game
    
    Classic model of animal conflicts
    """
    
    hd_id: str
    
    # Payoff parameters
    value: float = 10.0  # V - value of resource
    cost: float = 20.0   # C - cost of fight
    
    def __post_init__(self):
        if not self.hd_id:
            self.hd_id = f"hawk_dove_{uuid.uuid4().hex[:8]}"
    
    def payoff_matrix(self) -> Dict[Tuple[str, str], Tuple[float, float]]:
        """
        Payoff matrix
        
        H vs H: (V-C)/2
        H vs D: V, 0
        D vs H: 0, V
        D vs D: V/2
        """
        V, C = self.value, self.cost
        return {
            ('H', 'H'): ((V-C)/2, (V-C)/2),
            ('H', 'D'): (V, 0),
            ('D', 'H'): (0, V),
            ('D', 'D'): (V/2, V/2),
        }
    
    def ess_analysis(self) -> str:
        """
        If V > C: Hawk is ESS
        If V < C: Mixed ESS with p = V/C
        """
        if self.value > self.cost:
            return "Hawk is ESS (V > C)"
        else:
            return f"Mixed ESS: p(Hawk) = {self.value/self.cost} (V < C)"


@dataclass
class FitnessLandscape:
    """
    Fitness landscape
    
    Strategy space with fitness values
    """
    
    landscape_id: str
    
    # Fitness function
    fitness_function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.landscape_id:
            self.landscape_id = f"fitness_{uuid.uuid4().hex[:8]}"
    
    def local_maximum(self) -> str:
        """
        Local fitness maximum
        
        May get stuck at suboptimal peaks
        """
        return "Evolution finds local maxima"


@dataclass
class PopulationDynamics:
    """
    Population dynamics
    
    Change in strategy frequencies over time
    """
    
    dynamics_id: str
    
    def __post_init__(self):
        if not self.dynamics_id:
            self.dynamics_id = f"pop_dynamics_{uuid.uuid4().hex[:8]}"
    
    def selection(self) -> str:
        """
        Selection: fitter strategies increase
        """
        return "Selection favors higher fitness"
    
    def mutation(self) -> str:
        """
        Mutation: introduces variation
        """
        return "Mutation creates new strategies"
    
    def drift(self) -> str:
        """
        Genetic drift: random fluctuations
        """
        return "Drift: random frequency changes"


__all__ = [
    'EvolutionaryGame',
    'EvolutionaryStableStrategy',
    'ReplicatorDynamics',
    'HawkDoveGame',
    'FitnessLandscape',
    'PopulationDynamics',
]
