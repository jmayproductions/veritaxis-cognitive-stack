"""
Game Theory Adapter
===================

Adapter for game-theoretic reasoning functionality from llm_logic.

This adapter implements the IGameTheoreticReasoner protocol and provides lazy loading
of the llm_logic.game_theory module. If llm_logic is not installed,
operations will fail gracefully with helpful error messages.

Usage:
    from S_TIER_LLM_CORE.adapters import GameTheoryAdapter
    
    adapter = GameTheoryAdapter()
    if adapter.is_available():
        equilibrium = adapter.find_nash_equilibrium(game_state, payoff_matrix)
"""

from typing import Dict, List, Any, Optional, Tuple
import logging

from .base import BaseAdapter, DependencyNotFoundError, InitializationError
from ..interfaces.reasoning import IGameTheoreticReasoner, GameState

logger = logging.getLogger(__name__)


class GameTheoryAdapter(BaseAdapter):
    """
    Adapter for llm_logic game-theoretic reasoning.
    
    Implements IGameTheoreticReasoner protocol with lazy loading of llm_logic.
    """
    
    def _get_module_name(self) -> str:
        """Return module name for error messages"""
        return "llm_logic.game_theory"
    
    def _load_implementation(self):
        """
        Load game theory implementation from llm_logic.
        
        Returns:
            GameTheoreticReasoner instance
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
            InitializationError: If instantiation fails
        """
        try:
            from llm_logic.game_theory import GameTheoreticReasoner
        except ImportError as e:
            raise DependencyNotFoundError(
                message=str(e),
                module_name=self._get_module_name(),
                install_cmd="pip install llm_logic",
            )
        
        try:
            return GameTheoreticReasoner(**self.get_config())
        except Exception as e:
            raise InitializationError(
                message=f"Failed to initialize GameTheoreticReasoner",
                original_error=e,
            )
    
    # ═══════════════════════════════════════════════════════════════════════
    # IGameTheoreticReasoner Protocol Implementation
    # ═══════════════════════════════════════════════════════════════════════
    
    def find_nash_equilibrium(
        self,
        game_state: GameState,
        payoff_matrix: Dict[Tuple[str, ...], Dict[str, float]],
    ) -> Dict[str, str]:
        """
        Find Nash equilibrium strategy profile.
        
        Args:
            game_state: Current game state
            payoff_matrix: Payoffs for each strategy combination
        
        Returns:
            Strategy for each player at equilibrium
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert GameState to dict for llm_logic
        game_state_dict = {
            "players": game_state.players,
            "actions": game_state.actions,
            "utilities": game_state.utilities,
            "current_player": game_state.current_player,
            "metadata": game_state.metadata,
        }
        
        return impl.find_nash_equilibrium(
            game_state=game_state_dict,
            payoff_matrix=payoff_matrix,
        )
    
    def compute_best_response(
        self,
        player: str,
        opponent_strategies: Dict[str, str],
        payoff_matrix: Dict[Tuple[str, ...], Dict[str, float]],
    ) -> str:
        """
        Compute best response to opponent strategies.
        
        Args:
            player: Player to compute best response for
            opponent_strategies: Strategies of other players
            payoff_matrix: Payoff structure
        
        Returns:
            Best response action
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        return impl.compute_best_response(
            player=player,
            opponent_strategies=opponent_strategies,
            payoff_matrix=payoff_matrix,
        )
    
    def analyze_dominant_strategies(
        self,
        game_state: GameState,
        payoff_matrix: Dict[Tuple[str, ...], Dict[str, float]],
    ) -> Dict[str, Optional[str]]:
        """
        Identify dominant strategies if they exist.
        
        Args:
            game_state: Game state
            payoff_matrix: Payoffs
        
        Returns:
            Dominant strategy for each player (None if no dominant strategy)
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert GameState to dict for llm_logic
        game_state_dict = {
            "players": game_state.players,
            "actions": game_state.actions,
            "utilities": game_state.utilities,
            "current_player": game_state.current_player,
            "metadata": game_state.metadata,
        }
        
        return impl.analyze_dominant_strategies(
            game_state=game_state_dict,
            payoff_matrix=payoff_matrix,
        )
    
    def evaluate_cooperative_outcome(
        self,
        game_state: GameState,
        coalition: List[str],
        payoff_matrix: Dict[Tuple[str, ...], Dict[str, float]],
    ) -> Dict[str, float]:
        """
        Evaluate cooperative coalition outcome.
        
        Args:
            game_state: Game state
            coalition: Players in coalition
            payoff_matrix: Payoffs
        
        Returns:
            Payoff distribution for coalition members
        
        Raises:
            DependencyNotFoundError: If llm_logic not installed
        """
        impl = self._get_implementation()
        
        # Convert GameState to dict for llm_logic
        game_state_dict = {
            "players": game_state.players,
            "actions": game_state.actions,
            "utilities": game_state.utilities,
            "current_player": game_state.current_player,
            "metadata": game_state.metadata,
        }
        
        return impl.evaluate_cooperative_outcome(
            game_state=game_state_dict,
            coalition=coalition,
            payoff_matrix=payoff_matrix,
        )
