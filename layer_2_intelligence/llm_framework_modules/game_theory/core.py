"""
Core Game Theory Concepts
==========================

Games, players, strategies, and payoffs.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
import uuid


@dataclass
class Player:
    """
    Player in game
    
    Decision-maker with preferences
    """
    
    player_id: str
    name: str
    
    # Player type
    player_type: str = "rational"
    
    # Preferences/utility function
    utility_function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.player_id:
            self.player_id = f"player_{uuid.uuid4().hex[:8]}"
    
    def __hash__(self):
        return hash(self.player_id)
    
    def __eq__(self, other):
        return isinstance(other, Player) and self.player_id == other.player_id


@dataclass
class Strategy:
    """
    Strategy for player
    
    Complete plan of action
    """
    
    strategy_id: str
    name: str
    
    # Player who uses strategy
    player: Optional[Player] = None
    
    # Action specification
    action: Any = None
    
    def __post_init__(self):
        if not self.strategy_id:
            self.strategy_id = f"strategy_{uuid.uuid4().hex[:8]}"
    
    def __hash__(self):
        return hash(self.strategy_id)
    
    def __eq__(self, other):
        return isinstance(other, Strategy) and self.strategy_id == other.strategy_id


@dataclass
class StrategyProfile:
    """
    Strategy profile (s₁, s₂, ..., sₙ)
    
    One strategy for each player
    """
    
    profile_id: str
    
    # Strategies indexed by player
    strategies: Dict[Player, Strategy] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.profile_id:
            self.profile_id = f"profile_{uuid.uuid4().hex[:8]}"
    
    def get_strategy(self, player: Player) -> Optional[Strategy]:
        """Get player's strategy in profile"""
        return self.strategies.get(player)
    
    def set_strategy(self, player: Player, strategy: Strategy):
        """Set player's strategy"""
        self.strategies[player] = strategy
    
    def replace_strategy(self, player: Player, new_strategy: Strategy) -> 'StrategyProfile':
        """
        Return new profile with player's strategy replaced
        
        (s₋ᵢ, sᵢ') notation
        """
        new_profile = StrategyProfile(profile_id="")
        new_profile.strategies = self.strategies.copy()
        new_profile.strategies[player] = new_strategy
        return new_profile


@dataclass
class Payoff:
    """
    Payoff for player
    
    Outcome value
    """
    
    payoff_id: str
    
    # Player receiving payoff
    player: Optional[Player] = None
    
    # Payoff value
    value: float = 0.0
    
    def __post_init__(self):
        if not self.payoff_id:
            self.payoff_id = f"payoff_{uuid.uuid4().hex[:8]}"


@dataclass
class Utility:
    """
    Utility function
    
    Maps outcomes to real numbers
    """
    
    utility_id: str
    
    # Player
    player: Optional[Player] = None
    
    # Utility function
    function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.utility_id:
            self.utility_id = f"utility_{uuid.uuid4().hex[:8]}"
    
    def evaluate(self, outcome: Any) -> float:
        """
        u(outcome) - utility of outcome
        """
        if self.function:
            return self.function(outcome)
        return 0.0
    
    def von_neumann_morgenstern(self) -> str:
        """
        vNM utility over lotteries
        
        u(L) = Σ p(x) u(x)
        """
        return "Expected utility: u(L) = E[u(x)]"


@dataclass
class Game:
    """
    Game
    
    Strategic interaction among players
    """
    
    game_id: str
    name: str
    
    # Players
    players: Set[Player] = field(default_factory=set)
    
    # Available strategies
    strategies: Dict[Player, Set[Strategy]] = field(default_factory=dict)
    
    # Payoff function: strategy profile → payoffs
    payoff_function: Optional[Callable] = None
    
    def __post_init__(self):
        if not self.game_id:
            self.game_id = f"game_{uuid.uuid4().hex[:8]}"
    
    def add_player(self, player: Player):
        """Add player to game"""
        self.players.add(player)
        if player not in self.strategies:
            self.strategies[player] = set()
    
    def add_strategy(self, player: Player, strategy: Strategy):
        """Add strategy for player"""
        if player not in self.strategies:
            self.strategies[player] = set()
        self.strategies[player].add(strategy)
    
    def get_payoff(self, player: Player, profile: StrategyProfile) -> float:
        """
        Get payoff for player given strategy profile
        
        uᵢ(s) - player i's payoff
        """
        if self.payoff_function:
            payoffs = self.payoff_function(profile)
            return payoffs.get(player, 0.0)
        return 0.0
    
    def num_players(self) -> int:
        """Number of players"""
        return len(self.players)
    
    def is_symmetric(self) -> bool:
        """
        Check if game is symmetric
        
        Players have same strategies and payoffs
        """
        return False  # Simplified
    
    def is_zero_sum(self) -> bool:
        """
        Check if zero-sum game
        
        Σᵢ uᵢ(s) = 0 for all s
        """
        return False  # Simplified


@dataclass
class GameTheoryModule:
    """
    Game Theory Module
    
    Study of strategic interactions
    """
    
    module_id: str
    
    # Games
    games: Dict[str, Game] = field(default_factory=dict)
    
    # Players
    players: Dict[str, Player] = field(default_factory=dict)
    
    # Strategies
    strategies: Dict[str, Strategy] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"game_theory_{uuid.uuid4().hex[:8]}"
    
    def create_player(self, name: str) -> Player:
        """Create player"""
        player = Player(
            player_id="",
            name=name
        )
        self.players[name] = player
        return player
    
    def create_strategy(self, name: str, player: Player) -> Strategy:
        """Create strategy"""
        strategy = Strategy(
            strategy_id="",
            name=name,
            player=player
        )
        self.strategies[name] = strategy
        return strategy
    
    def create_game(self, name: str, players: List[Player]) -> Game:
        """Create game"""
        game = Game(
            game_id="",
            name=name,
            players=set(players)
        )
        self.games[name] = game
        return game
    
    def rationality_assumption(self) -> str:
        """
        Players are rational utility maximizers
        """
        return "Rationality: maximize expected utility"
    
    def common_knowledge(self) -> str:
        """
        Game structure is common knowledge
        
        Everyone knows, everyone knows everyone knows, etc.
        """
        return "Common knowledge of rationality and game structure"
    
    def solution_concepts(self) -> List[str]:
        """
        Game theory solution concepts
        """
        return [
            "Nash equilibrium",
            "Subgame perfect equilibrium",
            "Dominant strategy equilibrium",
            "Correlated equilibrium",
            "Evolutionary stable strategy",
        ]
    
    def statistics(self) -> Dict[str, int]:
        """Module statistics"""
        return {
            'games': len(self.games),
            'players': len(self.players),
            'strategies': len(self.strategies),
        }


__all__ = [
    'GameTheoryModule',
    'Game',
    'Player',
    'Strategy',
    'StrategyProfile',
    'Payoff',
    'Utility',
]
