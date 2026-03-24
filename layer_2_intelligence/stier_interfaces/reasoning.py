"""
Reasoning Interfaces - Protocol Definitions
============================================

Defines protocols (interfaces) for reasoning engines and strategies.

These protocols enable:
- Type-safe contracts for reasoning implementations
- Dependency injection and testing
- Multiple implementations (adapters, mocks)
- Clean separation of concerns

Protocols defined:
1. IReasoningEngine - Base reasoning interface
2. ICausalReasoner - Causal inference and reasoning
3. IGameTheoreticReasoner - Strategic game-theoretic analysis
4. INeuroSymbolicReasoner - Hybrid neural-symbolic reasoning
5. IMetaLearner - Meta-learning and transfer learning

Usage:
    from S_TIER_LLM_CORE.interfaces import IReasoningEngine
    
    class MyReasoner:
        def reason(self, query: str, context: dict) -> dict:
            # Implementation
            pass
    
    # Type checking ensures protocol compliance
    reasoner: IReasoningEngine = MyReasoner()
"""

from typing import Protocol, Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum


# ═══════════════════════════════════════════════════════════════════════════
# Data Structures
# ═══════════════════════════════════════════════════════════════════════════

class ReasoningStrategy(Enum):
    """Reasoning strategy types"""
    CHAIN_OF_THOUGHT = "chain_of_thought"
    TREE_OF_THOUGHT = "tree_of_thought"
    GRAPH_OF_THOUGHT = "graph_of_thought"
    ANALOGICAL = "analogical"
    ABDUCTIVE = "abductive"
    DEDUCTIVE = "deductive"
    INDUCTIVE = "inductive"


@dataclass
class ReasoningStep:
    """Single step in reasoning chain"""
    step_id: int
    description: str
    reasoning: str
    confidence: float
    metadata: Dict[str, Any]


@dataclass
class ReasoningResult:
    """Result of reasoning operation"""
    answer: str
    reasoning_chain: List[ReasoningStep]
    confidence: float
    strategy_used: ReasoningStrategy
    metadata: Dict[str, Any]


@dataclass
class CausalGraph:
    """Causal graph representation"""
    nodes: List[str]
    edges: List[tuple[str, str]]  # (cause, effect) pairs
    edge_weights: Dict[tuple[str, str], float]
    metadata: Dict[str, Any]


@dataclass
class GameState:
    """Game-theoretic state representation"""
    players: List[str]
    actions: Dict[str, List[str]]  # player -> available actions
    utilities: Dict[str, float]     # player -> utility
    current_player: str
    metadata: Dict[str, Any]


@dataclass
class SymbolicRule:
    """Symbolic reasoning rule"""
    rule_id: str
    condition: str  # Logical condition
    action: str     # Action to take
    confidence: float
    metadata: Dict[str, Any]


@dataclass
class LearningTask:
    """Meta-learning task definition"""
    task_id: str
    task_type: str
    examples: List[Dict[str, Any]]
    metadata: Dict[str, Any]


# ═══════════════════════════════════════════════════════════════════════════
# Base Reasoning Interface
# ═══════════════════════════════════════════════════════════════════════════

class IReasoningEngine(Protocol):
    """
    Base protocol for reasoning engines.
    
    All reasoning implementations should conform to this interface.
    Provides standard methods for reasoning, explanation, and confidence.
    """
    
    def reason(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        strategy: Optional[ReasoningStrategy] = None,
    ) -> ReasoningResult:
        """
        Perform reasoning on a query.
        
        Args:
            query: Question or problem to reason about
            context: Additional context (documents, facts, constraints)
            strategy: Reasoning strategy to use (defaults to engine's preferred)
        
        Returns:
            ReasoningResult with answer, chain, and confidence
        """
        ...
    
    def explain(
        self,
        query: str,
        answer: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> List[ReasoningStep]:
        """
        Explain how an answer was derived.
        
        Args:
            query: Original query
            answer: Provided answer
            context: Original context
        
        Returns:
            List of reasoning steps explaining the answer
        """
        ...
    
    def estimate_confidence(
        self,
        query: str,
        answer: str,
        reasoning_chain: List[ReasoningStep],
    ) -> float:
        """
        Estimate confidence in a reasoning result.
        
        Args:
            query: Original query
            answer: Proposed answer
            reasoning_chain: Steps taken to reach answer
        
        Returns:
            Confidence score (0.0 to 1.0)
        """
        ...
    
    def supports_strategy(self, strategy: ReasoningStrategy) -> bool:
        """Check if engine supports a specific strategy"""
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Causal Reasoning Interface
# ═══════════════════════════════════════════════════════════════════════════

class ICausalReasoner(Protocol):
    """
    Protocol for causal reasoning and inference.
    
    Implements causal discovery, intervention analysis, and counterfactual reasoning.
    """
    
    def discover_causal_graph(
        self,
        observations: List[Dict[str, Any]],
        variables: List[str],
        constraints: Optional[Dict[str, Any]] = None,
    ) -> CausalGraph:
        """
        Discover causal relationships from observations.
        
        Args:
            observations: Historical data points
            variables: Variables to consider
            constraints: Known constraints or domain knowledge
        
        Returns:
            Inferred causal graph
        """
        ...
    
    def estimate_intervention_effect(
        self,
        graph: CausalGraph,
        intervention: Dict[str, Any],
        outcome_variable: str,
    ) -> Dict[str, float]:
        """
        Estimate effect of intervention.
        
        Args:
            graph: Causal graph
            intervention: Variables to intervene on and their values
            outcome_variable: Variable to measure effect on
        
        Returns:
            Distribution of outcome variable after intervention
        """
        ...
    
    def counterfactual_reasoning(
        self,
        graph: CausalGraph,
        observed_data: Dict[str, Any],
        counterfactual_condition: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Perform counterfactual reasoning.
        
        Args:
            graph: Causal graph
            observed_data: What actually happened
            counterfactual_condition: What if this had been different?
        
        Returns:
            Predicted outcome under counterfactual
        """
        ...
    
    def identify_confounders(
        self,
        graph: CausalGraph,
        treatment: str,
        outcome: str,
    ) -> List[str]:
        """
        Identify confounding variables.
        
        Args:
            graph: Causal graph
            treatment: Treatment variable
            outcome: Outcome variable
        
        Returns:
            List of confounding variables
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Game-Theoretic Reasoning Interface
# ═══════════════════════════════════════════════════════════════════════════

class IGameTheoreticReasoner(Protocol):
    """
    Protocol for game-theoretic reasoning and strategic analysis.
    
    Implements Nash equilibrium, minimax, and multi-agent strategy optimization.
    """
    
    def find_nash_equilibrium(
        self,
        game_state: GameState,
        payoff_matrix: Dict[tuple[str, ...], Dict[str, float]],
    ) -> Dict[str, str]:
        """
        Find Nash equilibrium strategy profile.
        
        Args:
            game_state: Current game state
            payoff_matrix: Payoffs for each strategy combination
        
        Returns:
            Strategy for each player at equilibrium
        """
        ...
    
    def compute_best_response(
        self,
        player: str,
        opponent_strategies: Dict[str, str],
        payoff_matrix: Dict[tuple[str, ...], Dict[str, float]],
    ) -> str:
        """
        Compute best response to opponent strategies.
        
        Args:
            player: Player to compute best response for
            opponent_strategies: Strategies of other players
            payoff_matrix: Payoff structure
        
        Returns:
            Best response action
        """
        ...
    
    def analyze_dominant_strategies(
        self,
        game_state: GameState,
        payoff_matrix: Dict[tuple[str, ...], Dict[str, float]],
    ) -> Dict[str, Optional[str]]:
        """
        Identify dominant strategies if they exist.
        
        Args:
            game_state: Game state
            payoff_matrix: Payoffs
        
        Returns:
            Dominant strategy for each player (None if no dominant strategy)
        """
        ...
    
    def evaluate_cooperative_outcome(
        self,
        game_state: GameState,
        coalition: List[str],
        payoff_matrix: Dict[tuple[str, ...], Dict[str, float]],
    ) -> Dict[str, float]:
        """
        Evaluate cooperative coalition outcome.
        
        Args:
            game_state: Game state
            coalition: Players in coalition
            payoff_matrix: Payoffs
        
        Returns:
            Payoff distribution for coalition members
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Neuro-Symbolic Reasoning Interface
# ═══════════════════════════════════════════════════════════════════════════

class INeuroSymbolicReasoner(Protocol):
    """
    Protocol for hybrid neuro-symbolic reasoning.
    
    Combines neural network pattern recognition with symbolic logical reasoning.
    """
    
    def extract_symbolic_rules(
        self,
        examples: List[Dict[str, Any]],
        target_variable: str,
    ) -> List[SymbolicRule]:
        """
        Extract symbolic rules from examples.
        
        Args:
            examples: Training examples
            target_variable: Variable to predict
        
        Returns:
            List of extracted symbolic rules
        """
        ...
    
    def apply_symbolic_reasoning(
        self,
        rules: List[SymbolicRule],
        query: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Apply symbolic rules to query.
        
        Args:
            rules: Symbolic rules to apply
            query: Input to reason about
        
        Returns:
            Reasoning result with explanations
        """
        ...
    
    def neural_pattern_matching(
        self,
        query: str,
        knowledge_base: List[str],
        top_k: int = 5,
    ) -> List[tuple[str, float]]:
        """
        Use neural network to find relevant patterns.
        
        Args:
            query: Query string
            knowledge_base: Available knowledge
            top_k: Number of matches to return
        
        Returns:
            List of (match, score) tuples
        """
        ...
    
    def verify_logical_consistency(
        self,
        propositions: List[str],
        rules: List[SymbolicRule],
    ) -> tuple[bool, Optional[str]]:
        """
        Verify logical consistency of propositions.
        
        Args:
            propositions: Logical propositions to check
            rules: Symbolic rules defining logic
        
        Returns:
            (is_consistent, contradiction_explanation)
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Meta-Learning Interface
# ═══════════════════════════════════════════════════════════════════════════

class IMetaLearner(Protocol):
    """
    Protocol for meta-learning and transfer learning.
    
    Learns to learn, adapts quickly to new tasks, and transfers knowledge.
    """
    
    def learn_from_tasks(
        self,
        tasks: List[LearningTask],
        adaptation_steps: int = 5,
    ) -> Dict[str, Any]:
        """
        Learn meta-knowledge from multiple tasks.
        
        Args:
            tasks: Collection of related tasks
            adaptation_steps: Steps for task-specific adaptation
        
        Returns:
            Learned meta-parameters or strategy
        """
        ...
    
    def adapt_to_new_task(
        self,
        task: LearningTask,
        meta_knowledge: Dict[str, Any],
        few_shot_examples: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Quickly adapt to new task using meta-knowledge.
        
        Args:
            task: New task to adapt to
            meta_knowledge: Previously learned meta-knowledge
            few_shot_examples: Small number of examples for new task
        
        Returns:
            Adapted model or strategy
        """
        ...
    
    def transfer_knowledge(
        self,
        source_task: LearningTask,
        target_task: LearningTask,
        source_model: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Transfer knowledge from source to target task.
        
        Args:
            source_task: Task with existing knowledge
            target_task: Task to transfer to
            source_model: Model trained on source task
        
        Returns:
            Model initialized for target task
        """
        ...
    
    def estimate_task_similarity(
        self,
        task1: LearningTask,
        task2: LearningTask,
    ) -> float:
        """
        Estimate similarity between tasks.
        
        Args:
            task1: First task
            task2: Second task
        
        Returns:
            Similarity score (0.0 to 1.0)
        """
        ...
    
    def select_best_initialization(
        self,
        target_task: LearningTask,
        available_models: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Select best pre-trained model for new task.
        
        Args:
            target_task: Task to initialize for
            available_models: Pool of pre-trained models
        
        Returns:
            Best model for initialization
        """
        ...


__all__ = [
    # Enums
    "ReasoningStrategy",
    # Data structures
    "ReasoningStep",
    "ReasoningResult",
    "CausalGraph",
    "GameState",
    "SymbolicRule",
    "LearningTask",
    # Protocols
    "IReasoningEngine",
    "ICausalReasoner",
    "IGameTheoreticReasoner",
    "INeuroSymbolicReasoner",
    "IMetaLearner",
]
