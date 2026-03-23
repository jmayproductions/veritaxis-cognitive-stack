"""
Semantic Networks
=================

Network-based semantic representation with spreading activation.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
import uuid


class LinkType(Enum):
    """Types of semantic links"""
    IS_A = "is_a"  # Category
    HAS_A = "has_a"  # Property
    PART_OF = "part_of"  # Composition
    SIMILAR_TO = "similar_to"  # Similarity
    OPPOSITE_OF = "opposite_of"  # Antonym
    CAUSES = "causes"  # Causation
    ENABLES = "enables"  # Enablement
    ASSOCIATED_WITH = "associated_with"  # Association


@dataclass
class SemanticNode:
    """Node in semantic network"""
    node_id: str
    label: str
    
    # Semantic content
    meaning: str = ""
    
    # Activation
    activation: float = 0.0  # Current activation level
    threshold: float = 0.5  # Activation threshold
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Connections
    outgoing_links: List[str] = field(default_factory=list)  # Link IDs
    incoming_links: List[str] = field(default_factory=list)  # Link IDs
    
    def activate(self, amount: float):
        """Increase activation"""
        self.activation = min(1.0, self.activation + amount)
    
    def decay(self, rate: float = 0.1):
        """Decay activation over time"""
        self.activation = max(0.0, self.activation - rate)
    
    def is_active(self) -> bool:
        """Check if node is active"""
        return self.activation >= self.threshold


@dataclass
class SemanticLink:
    """Link in semantic network"""
    link_id: str
    
    # Link components
    source_id: str  # Source node
    target_id: str  # Target node
    link_type: LinkType
    
    # Strength
    strength: float = 1.0  # 0-1
    
    # Bidirectional
    bidirectional: bool = False
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)


class SemanticNetwork:
    """
    Semantic network
    
    Network of concepts with semantic relationships
    """
    
    def __init__(self, name: str = "semantic_net"):
        self.name = name
        
        # Nodes and links
        self.nodes: Dict[str, SemanticNode] = {}
        self.links: Dict[str, SemanticLink] = {}
        
        # Indexes
        self.node_by_label: Dict[str, str] = {}  # label -> node_id
        self.links_by_type: Dict[LinkType, Set[str]] = {}
        
        # Statistics
        self.stats = {
            'total_nodes': 0,
            'total_links': 0,
            'active_nodes': 0
        }
    
    def add_node(self, node: SemanticNode) -> str:
        """Add node to network"""
        self.nodes[node.node_id] = node
        self.node_by_label[node.label.lower()] = node.node_id
        
        self.stats['total_nodes'] = len(self.nodes)
        
        return node.node_id
    
    def add_link(self, link: SemanticLink) -> str:
        """Add link to network"""
        self.links[link.link_id] = link
        
        # Update node connections
        if link.source_id in self.nodes:
            self.nodes[link.source_id].outgoing_links.append(link.link_id)
        
        if link.target_id in self.nodes:
            self.nodes[link.target_id].incoming_links.append(link.link_id)
        
        # Update type index
        if link.link_type not in self.links_by_type:
            self.links_by_type[link.link_type] = set()
        self.links_by_type[link.link_type].add(link.link_id)
        
        self.stats['total_links'] = len(self.links)
        
        return link.link_id
    
    def get_node(self, node_id: str) -> Optional[SemanticNode]:
        """Get node by ID"""
        return self.nodes.get(node_id)
    
    def find_node(self, label: str) -> Optional[SemanticNode]:
        """Find node by label"""
        node_id = self.node_by_label.get(label.lower())
        if node_id:
            return self.nodes[node_id]
        return None
    
    def get_neighbors(
        self,
        node_id: str,
        link_type: Optional[LinkType] = None
    ) -> List[str]:
        """Get neighboring nodes"""
        neighbors = []
        node = self.nodes.get(node_id)
        
        if not node:
            return neighbors
        
        # Check outgoing links
        for link_id in node.outgoing_links:
            link = self.links.get(link_id)
            if link and (not link_type or link.link_type == link_type):
                neighbors.append(link.target_id)
        
        # Check incoming links
        for link_id in node.incoming_links:
            link = self.links.get(link_id)
            if link and link.bidirectional:
                if not link_type or link.link_type == link_type:
                    neighbors.append(link.source_id)
        
        return neighbors
    
    def activate_node(self, node_id: str, amount: float = 1.0):
        """Activate node"""
        node = self.nodes.get(node_id)
        if node:
            node.activate(amount)
            self._update_active_count()
    
    def decay_all(self, rate: float = 0.1):
        """Decay all node activations"""
        for node in self.nodes.values():
            node.decay(rate)
        self._update_active_count()
    
    def _update_active_count(self):
        """Update count of active nodes"""
        self.stats['active_nodes'] = sum(
            1 for node in self.nodes.values() if node.is_active()
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get network statistics"""
        return self.stats.copy()


class NetworkBuilder:
    """Build semantic networks"""
    
    def __init__(self):
        self.networks: Dict[str, SemanticNetwork] = {}
        
        # Statistics
        self.stats = {
            'total_networks': 0,
            'total_nodes_created': 0,
            'total_links_created': 0
        }
    
    def create_network(self, name: str) -> SemanticNetwork:
        """Create new semantic network"""
        network = SemanticNetwork(name)
        self.networks[name] = network
        
        self.stats['total_networks'] = len(self.networks)
        
        return network
    
    def add_concept(
        self,
        network: SemanticNetwork,
        label: str,
        meaning: str = ""
    ) -> str:
        """Add concept node to network"""
        node = SemanticNode(
            node_id=f"node_{uuid.uuid4().hex[:8]}",
            label=label,
            meaning=meaning
        )
        
        node_id = network.add_node(node)
        self.stats['total_nodes_created'] += 1
        
        return node_id
    
    def link_concepts(
        self,
        network: SemanticNetwork,
        source_label: str,
        target_label: str,
        link_type: LinkType,
        strength: float = 1.0,
        bidirectional: bool = False
    ) -> Optional[str]:
        """Link two concepts"""
        # Find nodes
        source_node = network.find_node(source_label)
        target_node = network.find_node(target_label)
        
        if not source_node or not target_node:
            return None
        
        # Create link
        link = SemanticLink(
            link_id=f"link_{uuid.uuid4().hex[:8]}",
            source_id=source_node.node_id,
            target_id=target_node.node_id,
            link_type=link_type,
            strength=strength,
            bidirectional=bidirectional
        )
        
        link_id = network.add_link(link)
        self.stats['total_links_created'] += 1
        
        return link_id
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get builder statistics"""
        return self.stats.copy()


class ActivationSpread:
    """
    Spreading activation algorithm
    
    Activates related concepts in semantic network
    """
    
    def __init__(self, network: SemanticNetwork):
        self.network = network
        
        # Parameters
        self.decay_rate = 0.1
        self.spread_factor = 0.5  # How much activation spreads
        
        # Statistics
        self.stats = {
            'total_activations': 0,
            'total_spreads': 0
        }
    
    def activate(
        self,
        node_id: str,
        initial_activation: float = 1.0,
        max_iterations: int = 5
    ) -> Set[str]:
        """
        Activate node and spread to neighbors
        
        Returns set of activated node IDs
        """
        activated = set()
        
        # Initial activation
        self.network.activate_node(node_id, initial_activation)
        activated.add(node_id)
        self.stats['total_activations'] += 1
        
        # Spread activation
        for iteration in range(max_iterations):
            newly_activated = self._spread_once()
            
            if not newly_activated:
                break
            
            activated.update(newly_activated)
            self.stats['total_spreads'] += 1
            
            # Decay
            self.network.decay_all(self.decay_rate)
        
        return activated
    
    def _spread_once(self) -> Set[str]:
        """Single iteration of spreading activation"""
        newly_activated = set()
        
        # For each active node
        for node_id, node in self.network.nodes.items():
            if not node.is_active():
                continue
            
            # Spread to neighbors
            neighbors = self.network.get_neighbors(node_id)
            
            for neighbor_id in neighbors:
                neighbor = self.network.get_node(neighbor_id)
                
                if neighbor and not neighbor.is_active():
                    # Calculate activation to spread
                    spread_amount = node.activation * self.spread_factor
                    
                    # Get link strength
                    link = self._find_link(node_id, neighbor_id)
                    if link:
                        spread_amount *= link.strength
                    
                    # Activate neighbor
                    neighbor.activate(spread_amount)
                    
                    if neighbor.is_active():
                        newly_activated.add(neighbor_id)
        
        return newly_activated
    
    def _find_link(
        self,
        source_id: str,
        target_id: str
    ) -> Optional[SemanticLink]:
        """Find link between nodes"""
        source = self.network.get_node(source_id)
        
        if not source:
            return None
        
        for link_id in source.outgoing_links:
            link = self.network.links.get(link_id)
            if link and link.target_id == target_id:
                return link
        
        return None
    
    def get_activated_concepts(self) -> List[str]:
        """Get currently activated concept labels"""
        labels = []
        
        for node in self.network.nodes.values():
            if node.is_active():
                labels.append(node.label)
        
        return labels
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get activation statistics"""
        return self.stats.copy()
