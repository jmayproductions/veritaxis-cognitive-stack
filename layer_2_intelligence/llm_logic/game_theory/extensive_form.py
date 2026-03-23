"""
Extensive Form Games
====================

Sequential games, game trees, backward induction.
"""

from typing import Dict, List, Set, Optional, Tuple, Any
from dataclasses import dataclass, field
import uuid
from .core import Game, Player, Strategy, StrategyProfile


@dataclass
class GameNode:
    """
    Node in game tree
    """
    
    node_id: str
    
    # Player moving at node (None for terminal)
    player: Optional[Player] = None
    
    # Available actions
    actions: Set[str] = field(default_factory=set)
    
    # Children nodes
    children: Dict[str, 'GameNode'] = field(default_factory=dict)
    
    # Payoffs (if terminal node)
    payoffs: Dict[Player, float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.node_id:
            self.node_id = f"node_{uuid.uuid4().hex[:8]}"
    
    def is_terminal(self) -> bool:
        """Check if terminal node"""
        return len(self.children) == 0
    
    def add_child(self, action: str, child: 'GameNode'):
        """Add child node"""
        self.actions.add(action)
        self.children[action] = child


@dataclass
class GameTree:
    """
    Game tree
    
    Tree representation of extensive form game
    """
    
    tree_id: str
    
    # Root node
    root: Optional[GameNode] = None
    
    def __post_init__(self):
        if not self.tree_id:
            self.tree_id = f"tree_{uuid.uuid4().hex[:8]}"
    
    def get_terminal_nodes(self) -> List[GameNode]:
        """Get all terminal nodes"""
        terminals = []
        
        def traverse(node: GameNode):
            if node.is_terminal():
                terminals.append(node)
            else:
                for child in node.children.values():
                    traverse(child)
        
        if self.root:
            traverse(self.root)
        
        return terminals


@dataclass
class InformationSet:
    """
    Information set
    
    Nodes player cannot distinguish
    """
    
    infoset_id: str
    
    # Player
    player: Optional[Player] = None
    
    # Nodes in information set
    nodes: Set[GameNode] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.infoset_id:
            self.infoset_id = f"infoset_{uuid.uuid4().hex[:8]}"
    
    def add_node(self, node: GameNode):
        """Add node to information set"""
        self.nodes.add(node)
    
    def perfect_information(self) -> bool:
        """
        Perfect information: singleton information sets
        """
        return len(self.nodes) == 1


@dataclass
class ExtensiveFormGame(Game):
    """
    Extensive form game
    
    Sequential game with game tree
    """
    
    # Game tree
    tree: Optional[GameTree] = None
    
    # Information sets
    information_sets: List[InformationSet] = field(default_factory=list)
    
    def is_perfect_information(self) -> bool:
        """
        Check if perfect information game
        
        All information sets are singletons
        """
        return all(
            len(infoset.nodes) == 1
            for infoset in self.information_sets
        )
    
    def convert_to_normal_form(self):
        """
        Convert extensive form to normal form
        
        Strategy = complete contingent plan
        """
        return None  # Simplified


@dataclass
class BackwardInduction:
    """
    Backward induction
    
    Solution for perfect information games
    """
    
    bi_id: str
    
    # Game
    game: Optional[ExtensiveFormGame] = None
    
    def __post_init__(self):
        if not self.bi_id:
            self.bi_id = f"backward_induction_{uuid.uuid4().hex[:8]}"
    
    def solve(self) -> StrategyProfile:
        """
        Solve by backward induction
        
        1. Start at terminal nodes
        2. Work backward: choose optimal action at each node
        3. Yields subgame perfect equilibrium
        """
        return StrategyProfile(profile_id="")  # Simplified
    
    def definition(self) -> str:
        """
        Solve from leaves to root
        
        At each node, choose action maximizing continuation payoff
        """
        return "Backward induction: solve from leaves to root"
    
    def example_ultimatum_game(self) -> str:
        """
        Ultimatum game
        
        Proposer offers split, Responder accepts/rejects
        BI: Proposer offers minimum, Responder accepts
        """
        return "Ultimatum: BI predicts minimal offer accepted"


@dataclass
class SubgamePerfectEquilibrium:
    """
    Subgame perfect equilibrium (SPE)
    
    Nash equilibrium in every subgame
    """
    
    spe_id: str
    
    # Equilibrium profile
    profile: Optional[StrategyProfile] = None
    
    def __post_init__(self):
        if not self.spe_id:
            self.spe_id = f"spe_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Strategy profile is SPE iff
        it induces Nash equilibrium in every subgame
        
        Eliminates non-credible threats
        """
        return "SPE: Nash in every subgame"
    
    def refines_nash(self) -> str:
        """
        SPE ⊆ Nash
        
        Every SPE is Nash, but not vice versa
        """
        return "SPE refines Nash equilibrium"
    
    def backward_induction_characterization(self) -> str:
        """
        In perfect information games:
        SPE = backward induction outcome
        """
        return "Perfect info: SPE = backward induction"


@dataclass
class SequentialRationality:
    """
    Sequential rationality
    
    Optimal action at every information set
    """
    
    seq_rat_id: str
    
    def __post_init__(self):
        if not self.seq_rat_id:
            self.seq_rat_id = f"seq_rationality_{uuid.uuid4().hex[:8]}"
    
    def definition(self) -> str:
        """
        Player's strategy optimal given beliefs and continuation play
        
        At every information set
        """
        return "Sequential rationality: optimal given beliefs"
    
    def perfect_bayesian_equilibrium(self) -> str:
        """
        PBE: sequential rationality + consistent beliefs
        """
        return "PBE = sequential rationality + Bayesian updating"


__all__ = [
    'ExtensiveFormGame',
    'GameTree',
    'InformationSet',
    'SubgamePerfectEquilibrium',
    'BackwardInduction',
    'SequentialRationality',
]
