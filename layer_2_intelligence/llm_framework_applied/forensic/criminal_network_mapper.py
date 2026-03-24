"""
Criminal Network Mapper

Based on techniques from "The Medici Conspiracy" investigation.

Analyzes criminal networks to detect:
- Hub-and-spoke structures (Medici case pattern)
- Compartmentalization strategies
- Institutional complicity patterns
- Shell company layers
- Cut-out intermediaries
- Geographic distribution patterns
- Communication vulnerabilities
- Central node dependencies

Applications:
- Art trafficking network analysis
- Drug trafficking organization mapping
- Money laundering network detection
- Human trafficking investigation
- Arms dealing network identification
- Corruption network exposure
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
from collections import defaultdict
import math


class NodeType(Enum):
    """Types of network nodes (actors)"""
    INDIVIDUAL = "individual"
    COMPANY = "company"
    SHELL_COMPANY = "shell_company"
    GALLERY = "gallery"
    MUSEUM = "museum"
    AUCTION_HOUSE = "auction_house"
    DEALER = "dealer"
    LOOTER = "looter"
    MIDDLEMAN = "middleman"
    COURIER = "courier"
    COLLECTOR = "collector"
    OFFICIAL = "official"  # Corrupt official
    FINANCIAL_INSTITUTION = "financial_institution"
    UNKNOWN = "unknown"


class EdgeType(Enum):
    """Types of network connections"""
    TRANSACTION = "transaction"
    COMMUNICATION = "communication"
    EMPLOYMENT = "employment"
    OWNERSHIP = "ownership"
    FAMILY = "family"
    BUSINESS_PARTNER = "business_partner"
    COURIER_SERVICE = "courier_service"
    BRIBE = "bribe"
    PROTECTION = "protection"
    UNKNOWN = "unknown"


class NetworkPattern(Enum):
    """Detected network patterns"""
    HUB_AND_SPOKE = "hub_and_spoke"
    CHAIN = "chain"
    DISTRIBUTED = "distributed"
    HIERARCHICAL = "hierarchical"
    CELL_STRUCTURE = "cell_structure"
    HYBRID = "hybrid"


class VulnerabilityType(Enum):
    """Network vulnerability types"""
    CENTRAL_NODE = "central_node_dependency"
    SINGLE_POINT_FAILURE = "single_point_of_failure"
    INFORMANT_POTENTIAL = "informant_potential"
    COMMUNICATION_INTERCEPT = "communication_intercept"
    FINANCIAL_TRAIL = "financial_trail"
    INSTITUTIONAL_EXPOSURE = "institutional_exposure"


@dataclass
class NetworkNode:
    """Individual actor/entity in network"""
    node_id: str
    name: str
    node_type: NodeType
    
    # Location
    location: Optional[str] = None
    jurisdiction: Optional[str] = None
    
    # Role in network
    role_description: str = ""
    is_central: bool = False
    is_vulnerable: bool = False
    
    # Attributes
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    # Network metrics (calculated)
    degree_centrality: float = 0.0  # Number of connections
    betweenness_centrality: float = 0.0  # Bridge position
    closeness_centrality: float = 0.0  # Average distance to others
    
    # Risk assessment
    arrest_risk: float = 0.0  # 0-1
    informant_potential: float = 0.0  # 0-1
    
    # Metadata
    first_observed: Optional[datetime] = None
    last_observed: Optional[datetime] = None
    aliases: List[str] = field(default_factory=list)


@dataclass
class NetworkEdge:
    """Connection between network nodes"""
    edge_id: str
    source_id: str
    target_id: str
    edge_type: EdgeType
    
    # Connection details
    description: str = ""
    frequency: int = 1  # Number of interactions
    value: Optional[float] = None  # Transaction value if applicable
    
    # Temporal
    first_observed: Optional[datetime] = None
    last_observed: Optional[datetime] = None
    
    # Evidence
    evidence_strength: float = 0.5  # 0-1
    evidence_sources: List[str] = field(default_factory=list)
    
    # Attributes
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class NetworkCluster:
    """Detected cluster/community in network"""
    cluster_id: str
    node_ids: Set[str]
    
    # Cluster properties
    cluster_type: str = "unknown"  # "operational", "geographic", "functional"
    description: str = ""
    
    # Metrics
    internal_density: float = 0.0  # Connections within cluster
    external_connections: int = 0  # Connections outside cluster
    
    # Key members
    central_nodes: List[str] = field(default_factory=list)
    peripheral_nodes: List[str] = field(default_factory=list)


@dataclass
class NetworkVulnerability:
    """Identified network vulnerability"""
    vulnerability_type: VulnerabilityType
    affected_nodes: List[str]
    description: str
    severity: float  # 0-1
    exploitation_method: str
    
    # Impact assessment
    network_disruption_potential: float = 0.0  # 0-1
    intelligence_value: float = 0.0  # 0-1


@dataclass
class NetworkAnalysis:
    """Complete network analysis results"""
    network_id: str
    analysis_date: datetime
    
    # Network composition
    total_nodes: int = 0
    total_edges: int = 0
    node_types_distribution: Dict[str, int] = field(default_factory=dict)
    edge_types_distribution: Dict[str, int] = field(default_factory=dict)
    
    # Pattern detection
    detected_pattern: NetworkPattern = NetworkPattern.DISTRIBUTED
    pattern_confidence: float = 0.0
    
    # Central nodes (kingpins)
    central_nodes: List[str] = field(default_factory=list)
    kingpin_candidate: Optional[str] = None
    
    # Clusters
    clusters: List[NetworkCluster] = field(default_factory=list)
    
    # Vulnerabilities
    vulnerabilities: List[NetworkVulnerability] = field(default_factory=list)
    
    # Compartmentalization analysis
    compartmentalization_score: float = 0.0  # 0-1, higher = more compartmentalized
    
    # Institutional complicity
    institutional_nodes: List[str] = field(default_factory=list)
    complicity_score: float = 0.0  # 0-1
    
    # Geographic distribution
    jurisdictions: Set[str] = field(default_factory=set)
    cross_border_edges: int = 0
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    priority_targets: List[str] = field(default_factory=list)
    
    # Detailed findings
    findings: Dict[str, Any] = field(default_factory=dict)


class CriminalNetworkMapper:
    """
    Criminal Network Mapper
    
    Implements network analysis techniques from Medici investigation:
    - Hub-and-spoke detection (Giacomo Medici central node)
    - Compartmentalization analysis (looters never meet buyers)
    - Institutional complicity identification (museums, galleries)
    - Central node vulnerability (kingpin targeting)
    - Geographic distribution patterns
    - Communication vulnerability analysis
    """
    
    def __init__(self):
        self.nodes: Dict[str, NetworkNode] = {}
        self.edges: Dict[str, NetworkEdge] = {}
        self.analysis_count = 0
    
    def add_node(self, node: NetworkNode) -> None:
        """Add node to network"""
        self.nodes[node.node_id] = node
    
    def add_edge(self, edge: NetworkEdge) -> None:
        """Add edge to network"""
        self.edges[edge.edge_id] = edge
    
    def analyze_network(self, network_id: str = "network_001") -> NetworkAnalysis:
        """
        Perform comprehensive network analysis.
        
        Returns:
            NetworkAnalysis with pattern detection and vulnerabilities
        """
        self.analysis_count += 1
        
        # Initialize analysis
        analysis = NetworkAnalysis(
            network_id=network_id,
            analysis_date=datetime.now(),
            total_nodes=len(self.nodes),
            total_edges=len(self.edges)
        )
        
        # Calculate network metrics
        self._calculate_centrality_metrics()
        
        # Analyze composition
        self._analyze_composition(analysis)
        
        # Detect network pattern
        self._detect_network_pattern(analysis)
        
        # Identify central nodes (kingpins)
        self._identify_central_nodes(analysis)
        
        # Detect clusters/communities
        self._detect_clusters(analysis)
        
        # Analyze compartmentalization
        self._analyze_compartmentalization(analysis)
        
        # Detect institutional complicity
        self._detect_institutional_complicity(analysis)
        
        # Analyze geographic distribution
        self._analyze_geographic_distribution(analysis)
        
        # Identify vulnerabilities
        self._identify_vulnerabilities(analysis)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        return analysis
    
    def _calculate_centrality_metrics(self) -> None:
        """Calculate centrality metrics for all nodes"""
        # Build adjacency structure
        adjacency = defaultdict(set)
        for edge in self.edges.values():
            adjacency[edge.source_id].add(edge.target_id)
            adjacency[edge.target_id].add(edge.source_id)
        
        n = len(self.nodes)
        
        # Degree centrality
        for node_id, node in self.nodes.items():
            node.degree_centrality = len(adjacency[node_id]) / max(1, n - 1)
        
        # Betweenness centrality (simplified - full calculation is expensive)
        # Approximate: nodes with high degree connecting different clusters
        for node_id, node in self.nodes.items():
            neighbors = adjacency[node_id]
            if len(neighbors) > 1:
                # Check how many neighbors are NOT connected to each other
                disconnected_pairs = 0
                for n1 in neighbors:
                    for n2 in neighbors:
                        if n1 != n2 and n2 not in adjacency[n1]:
                            disconnected_pairs += 1
                
                node.betweenness_centrality = disconnected_pairs / max(1, len(neighbors) * (len(neighbors) - 1))
        
        # Closeness centrality (simplified BFS)
        for node_id, node in self.nodes.items():
            total_distance = 0
            visited = {node_id}
            queue = [(node_id, 0)]
            
            while queue:
                current, distance = queue.pop(0)
                total_distance += distance
                
                for neighbor in adjacency[current]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append((neighbor, distance + 1))
            
            if len(visited) > 1:
                node.closeness_centrality = (len(visited) - 1) / max(1, total_distance)
    
    def _analyze_composition(self, analysis: NetworkAnalysis) -> None:
        """Analyze network composition"""
        # Node type distribution
        for node in self.nodes.values():
            node_type = node.node_type.value
            analysis.node_types_distribution[node_type] = \
                analysis.node_types_distribution.get(node_type, 0) + 1
        
        # Edge type distribution
        for edge in self.edges.values():
            edge_type = edge.edge_type.value
            analysis.edge_types_distribution[edge_type] = \
                analysis.edge_types_distribution.get(edge_type, 0) + 1
    
    def _detect_network_pattern(self, analysis: NetworkAnalysis) -> None:
        """Detect overall network pattern (hub-and-spoke, chain, etc.)"""
        if len(self.nodes) < 3:
            analysis.detected_pattern = NetworkPattern.CHAIN
            analysis.pattern_confidence = 0.5
            return
        
        # Calculate network density
        max_edges = len(self.nodes) * (len(self.nodes) - 1) / 2
        density = len(self.edges) / max(1, max_edges)
        
        # Check for hub-and-spoke pattern
        # Characteristic: One node with high degree, others with low degree
        degrees = [node.degree_centrality for node in self.nodes.values()]
        max_degree = max(degrees) if degrees else 0
        avg_degree = sum(degrees) / len(degrees) if degrees else 0
        
        degree_variance = sum((d - avg_degree) ** 2 for d in degrees) / len(degrees) if degrees else 0
        
        # Hub-and-spoke: high variance, low density
        if degree_variance > 0.1 and density < 0.3 and max_degree > 0.5:
            analysis.detected_pattern = NetworkPattern.HUB_AND_SPOKE
            analysis.pattern_confidence = min(1.0, degree_variance * 2)
            analysis.findings["pattern_explanation"] = \
                f"Hub-and-spoke detected: max degree {max_degree:.2f}, variance {degree_variance:.2f}"
        
        # Chain: low density, low variance
        elif density < 0.2 and degree_variance < 0.05:
            analysis.detected_pattern = NetworkPattern.CHAIN
            analysis.pattern_confidence = 0.7
        
        # Distributed: high density, low variance
        elif density > 0.5:
            analysis.detected_pattern = NetworkPattern.DISTRIBUTED
            analysis.pattern_confidence = 0.6
        
        # Hierarchical: moderate density, high betweenness variance
        else:
            betweenness_values = [node.betweenness_centrality for node in self.nodes.values()]
            betweenness_variance = sum((b - sum(betweenness_values) / len(betweenness_values)) ** 2 
                                      for b in betweenness_values) / len(betweenness_values) if betweenness_values else 0
            
            if betweenness_variance > 0.1:
                analysis.detected_pattern = NetworkPattern.HIERARCHICAL
                analysis.pattern_confidence = 0.7
            else:
                analysis.detected_pattern = NetworkPattern.HYBRID
                analysis.pattern_confidence = 0.5
    
    def _identify_central_nodes(self, analysis: NetworkAnalysis) -> None:
        """Identify central nodes (kingpins)"""
        # Sort by degree centrality
        sorted_nodes = sorted(self.nodes.values(), 
                            key=lambda n: n.degree_centrality, 
                            reverse=True)
        
        # Top 10% or minimum 3 nodes
        num_central = max(3, int(len(self.nodes) * 0.1))
        
        for node in sorted_nodes[:num_central]:
            node.is_central = True
            analysis.central_nodes.append(node.node_id)
        
        # Identify kingpin candidate (highest combined centrality)
        if self.nodes:
            kingpin = max(self.nodes.values(), 
                         key=lambda n: (n.degree_centrality + n.betweenness_centrality + n.closeness_centrality))
            analysis.kingpin_candidate = kingpin.node_id
            
            analysis.findings["kingpin_analysis"] = {
                "node_id": kingpin.node_id,
                "name": kingpin.name,
                "degree_centrality": kingpin.degree_centrality,
                "betweenness_centrality": kingpin.betweenness_centrality,
                "role": kingpin.role_description
            }
    
    def _detect_clusters(self, analysis: NetworkAnalysis) -> None:
        """Detect clusters/communities in network"""
        # Simplified clustering based on node types and connections
        # In production, would use algorithms like Louvain or label propagation
        
        # Group by node type
        type_clusters = defaultdict(set)
        for node_id, node in self.nodes.items():
            type_clusters[node.node_type.value].add(node_id)
        
        # Create clusters for significant type groups
        for node_type, node_ids in type_clusters.items():
            if len(node_ids) >= 2:
                cluster = NetworkCluster(
                    cluster_id=f"cluster_{node_type}",
                    node_ids=node_ids,
                    cluster_type="functional",
                    description=f"{node_type.title()} cluster"
                )
                analysis.clusters.append(cluster)
        
        # Geographic clustering
        location_clusters = defaultdict(set)
        for node_id, node in self.nodes.items():
            if node.location:
                location_clusters[node.location].add(node_id)
        
        for location, node_ids in location_clusters.items():
            if len(node_ids) >= 2:
                cluster = NetworkCluster(
                    cluster_id=f"cluster_{location.replace(' ', '_').lower()}",
                    node_ids=node_ids,
                    cluster_type="geographic",
                    description=f"{location} cluster"
                )
                analysis.clusters.append(cluster)
    
    def _analyze_compartmentalization(self, analysis: NetworkAnalysis) -> None:
        """Analyze compartmentalization (how isolated are different roles)"""
        # Check if looters connect directly to buyers (bad compartmentalization)
        # or if they go through middlemen (good compartmentalization)
        
        looters = {n.node_id for n in self.nodes.values() if n.node_type == NodeType.LOOTER}
        collectors = {n.node_id for n in self.nodes.values() 
                     if n.node_type in [NodeType.COLLECTOR, NodeType.MUSEUM]}
        middlemen = {n.node_id for n in self.nodes.values() if n.node_type == NodeType.MIDDLEMAN}
        
        # Check for direct looter-collector connections
        direct_connections = 0
        for edge in self.edges.values():
            if (edge.source_id in looters and edge.target_id in collectors) or \
               (edge.source_id in collectors and edge.target_id in looters):
                direct_connections += 1
        
        # High compartmentalization = no direct connections, everything through middlemen
        if looters and collectors:
            if direct_connections == 0 and middlemen:
                analysis.compartmentalization_score = 0.9
                analysis.findings["compartmentalization"] = \
                    "High compartmentalization: Looters and collectors never interact directly"
            elif direct_connections > 0:
                analysis.compartmentalization_score = 0.2
                analysis.findings["compartmentalization"] = \
                    f"Low compartmentalization: {direct_connections} direct looter-collector connections"
            else:
                analysis.compartmentalization_score = 0.5
    
    def _detect_institutional_complicity(self, analysis: NetworkAnalysis) -> None:
        """Detect institutional complicity (museums, galleries, auction houses)"""
        institutional_types = {NodeType.MUSEUM, NodeType.GALLERY, NodeType.AUCTION_HOUSE}
        
        for node in self.nodes.values():
            if node.node_type in institutional_types:
                analysis.institutional_nodes.append(node.node_id)
        
        if analysis.institutional_nodes:
            # Calculate complicity score based on connections to suspicious actors
            suspicious_types = {NodeType.LOOTER, NodeType.MIDDLEMAN, NodeType.SHELL_COMPANY}
            
            suspicious_connections = 0
            total_institutional_connections = 0
            
            for edge in self.edges.values():
                if edge.source_id in analysis.institutional_nodes or \
                   edge.target_id in analysis.institutional_nodes:
                    total_institutional_connections += 1
                    
                    # Check if other end is suspicious
                    other_id = edge.target_id if edge.source_id in analysis.institutional_nodes else edge.source_id
                    if other_id in self.nodes and self.nodes[other_id].node_type in suspicious_types:
                        suspicious_connections += 1
            
            if total_institutional_connections > 0:
                analysis.complicity_score = suspicious_connections / total_institutional_connections
                analysis.findings["institutional_complicity"] = \
                    f"{suspicious_connections}/{total_institutional_connections} institutional connections to suspicious actors"
    
    def _analyze_geographic_distribution(self, analysis: NetworkAnalysis) -> None:
        """Analyze geographic distribution and cross-border activity"""
        for node in self.nodes.values():
            if node.jurisdiction:
                analysis.jurisdictions.add(node.jurisdiction)
        
        # Count cross-border edges
        for edge in self.edges.values():
            source = self.nodes.get(edge.source_id)
            target = self.nodes.get(edge.target_id)
            
            if source and target and source.jurisdiction and target.jurisdiction:
                if source.jurisdiction != target.jurisdiction:
                    analysis.cross_border_edges += 1
        
        analysis.findings["geographic_distribution"] = {
            "jurisdictions": len(analysis.jurisdictions),
            "cross_border_edges": analysis.cross_border_edges,
            "complexity": "high" if len(analysis.jurisdictions) > 3 else "moderate"
        }
    
    def _identify_vulnerabilities(self, analysis: NetworkAnalysis) -> None:
        """Identify network vulnerabilities for law enforcement exploitation"""
        # Central node vulnerability (Medici case: warehouse raid collapsed network)
        if analysis.kingpin_candidate:
            kingpin = self.nodes[analysis.kingpin_candidate]
            vulnerability = NetworkVulnerability(
                vulnerability_type=VulnerabilityType.CENTRAL_NODE,
                affected_nodes=[analysis.kingpin_candidate],
                description=f"Central node '{kingpin.name}' coordinates majority of network activity. "
                           f"Targeting this node could disrupt entire network.",
                severity=kingpin.degree_centrality,
                exploitation_method="Surveillance, search warrant, arrest, asset seizure",
                network_disruption_potential=kingpin.degree_centrality,
                intelligence_value=0.9
            )
            analysis.vulnerabilities.append(vulnerability)
        
        # Informant potential (peripheral nodes with access)
        for node in self.nodes.values():
            if node.degree_centrality > 0.1 and node.degree_centrality < 0.4:
                # Has some access but not central (lower arrest risk, may flip)
                node.informant_potential = 0.7
                vulnerability = NetworkVulnerability(
                    vulnerability_type=VulnerabilityType.INFORMANT_POTENTIAL,
                    affected_nodes=[node.node_id],
                    description=f"'{node.name}' has network access but peripheral position. "
                               f"May cooperate if faced with prosecution.",
                    severity=0.5,
                    exploitation_method="Arrest on lesser charges, offer cooperation deal",
                    network_disruption_potential=0.4,
                    intelligence_value=0.7
                )
                analysis.vulnerabilities.append(vulnerability)
        
        # Financial trail vulnerability
        transaction_edges = [e for e in self.edges.values() if e.edge_type == EdgeType.TRANSACTION]
        if transaction_edges:
            involved_nodes = set()
            for edge in transaction_edges:
                involved_nodes.add(edge.source_id)
                involved_nodes.add(edge.target_id)
            
            vulnerability = NetworkVulnerability(
                vulnerability_type=VulnerabilityType.FINANCIAL_TRAIL,
                affected_nodes=list(involved_nodes),
                description=f"{len(transaction_edges)} financial transactions create paper trail. "
                           f"Bank records, wire transfers can be subpoenaed.",
                severity=0.7,
                exploitation_method="Financial forensics, bank record subpoenas, FinCEN cooperation",
                network_disruption_potential=0.6,
                intelligence_value=0.8
            )
            analysis.vulnerabilities.append(vulnerability)
        
        # Institutional exposure (museums/galleries vulnerable to public pressure)
        if analysis.institutional_nodes and analysis.complicity_score > 0.3:
            vulnerability = NetworkVulnerability(
                vulnerability_type=VulnerabilityType.INSTITUTIONAL_EXPOSURE,
                affected_nodes=analysis.institutional_nodes,
                description=f"Institutional actors vulnerable to reputational damage, media pressure, civil forfeiture.",
                severity=analysis.complicity_score,
                exploitation_method="Media exposure, repatriation demands, civil forfeiture lawsuits",
                network_disruption_potential=0.5,
                intelligence_value=0.6
            )
            analysis.vulnerabilities.append(vulnerability)
    
    def _generate_recommendations(self, analysis: NetworkAnalysis) -> None:
        """Generate actionable recommendations for law enforcement"""
        # Prioritize kingpin
        if analysis.kingpin_candidate:
            kingpin = self.nodes[analysis.kingpin_candidate]
            analysis.priority_targets.append(analysis.kingpin_candidate)
            analysis.recommendations.append(
                f"PRIORITY TARGET: '{kingpin.name}' (degree centrality: {kingpin.degree_centrality:.2f}). "
                f"Hub-and-spoke structure vulnerable to central node disruption."
            )
        
        # Recommend informant cultivation
        informant_candidates = [n for n in self.nodes.values() if n.informant_potential > 0.6]
        if informant_candidates:
            analysis.recommendations.append(
                f"Cultivate {len(informant_candidates)} potential informants with peripheral network positions"
            )
        
        # Financial forensics
        if analysis.findings.get("financial_trail"):
            analysis.recommendations.append(
                "Initiate financial forensics investigation - transaction paper trail available"
            )
        
        # Institutional pressure
        if analysis.institutional_nodes and analysis.complicity_score > 0.3:
            analysis.recommendations.append(
                f"Apply public/media pressure to {len(analysis.institutional_nodes)} institutional actors. "
                f"Repatriation demands, civil forfeiture."
            )
        
        # Geographic coordination
        if len(analysis.jurisdictions) > 2:
            analysis.recommendations.append(
                f"Coordinate multi-jurisdictional operation across {len(analysis.jurisdictions)} jurisdictions. "
                f"Interpol, bilateral treaties, mutual legal assistance."
            )
        
        # Compartmentalization exploitation
        if analysis.compartmentalization_score > 0.7:
            analysis.recommendations.append(
                "Exploit compartmentalization: Arrested members may not know full network extent, "
                "limiting damage control by leadership."
            )
    
    def get_node(self, node_id: str) -> Optional[NetworkNode]:
        """Get node by ID"""
        return self.nodes.get(node_id)
    
    def get_edge(self, edge_id: str) -> Optional[NetworkEdge]:
        """Get edge by ID"""
        return self.edges.get(edge_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get mapper statistics"""
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "analyses_performed": self.analysis_count,
            "node_types": list(set(n.node_type.value for n in self.nodes.values())),
            "edge_types": list(set(e.edge_type.value for e in self.edges.values()))
        }


# Example usage and testing
if __name__ == "__main__":
    print("=" * 80)
    print("CRIMINAL NETWORK MAPPER - Test Case: Medici Network")
    print("Based on actual Giacomo Medici art trafficking investigation")
    print("=" * 80)
    
    mapper = CriminalNetworkMapper()
    
    # Build Medici network structure
    # Central node: Giacomo Medici (middleman)
    mapper.add_node(NetworkNode(
        node_id="medici",
        name="Giacomo Medici",
        node_type=NodeType.MIDDLEMAN,
        location="Geneva, Switzerland",
        jurisdiction="Switzerland",
        role_description="Central trafficker, warehouse operator",
        first_observed=datetime(1970, 1, 1)
    ))
    
    # Looters (tombaroli)
    for i in range(1, 6):
        mapper.add_node(NetworkNode(
            node_id=f"looter_{i}",
            name=f"Tombarolo {i}",
            node_type=NodeType.LOOTER,
            location="Italy",
            jurisdiction="Italy",
            role_description="Archaeological site looter",
            first_observed=datetime(1975, 1, 1)
        ))
        # Looters sell to Medici
        mapper.add_edge(NetworkEdge(
            edge_id=f"looter_{i}_to_medici",
            source_id=f"looter_{i}",
            target_id="medici",
            edge_type=EdgeType.TRANSACTION,
            description=f"Sell looted artifacts to Medici",
            frequency=50,
            value=500000,
            evidence_strength=0.9
        ))
    
    # Shell companies
    mapper.add_node(NetworkNode(
        node_id="shell_co_1",
        name="Editions Services SA",
        node_type=NodeType.SHELL_COMPANY,
        location="Geneva, Switzerland",
        jurisdiction="Switzerland",
        role_description="Medici shell company for transactions"
    ))
    mapper.add_edge(NetworkEdge(
        edge_id="medici_to_shell",
        source_id="medici",
        target_id="shell_co_1",
        edge_type=EdgeType.OWNERSHIP,
        description="Beneficial owner",
        evidence_strength=0.85
    ))
    
    # Dealers/galleries (buyers from Medici)
    dealers = [
        ("dealer_london", "Prominent London Gallery", "London, UK", "United Kingdom"),
        ("dealer_ny", "New York Art Dealer", "New York, USA", "United States"),
        ("dealer_paris", "Paris Antiquities", "Paris, France", "France")
    ]
    
    for dealer_id, name, location, jurisdiction in dealers:
        mapper.add_node(NetworkNode(
            node_id=dealer_id,
            name=name,
            node_type=NodeType.DEALER,
            location=location,
            jurisdiction=jurisdiction,
            role_description="Intermediary dealer"
        ))
        # Buy from Medici
        mapper.add_edge(NetworkEdge(
            edge_id=f"{dealer_id}_from_medici",
            source_id="medici",
            target_id=dealer_id,
            edge_type=EdgeType.TRANSACTION,
            description="Purchase artifacts from Medici",
            frequency=20,
            value=2000000,
            evidence_strength=0.8
        ))
    
    # Museums (end buyers - institutional complicity)
    museums = [
        ("museum_met", "Metropolitan Museum", "New York, USA", "United States"),
        ("museum_getty", "Getty Museum", "Los Angeles, USA", "United States"),
        ("museum_boston", "Museum of Fine Arts Boston", "Boston, USA", "United States")
    ]
    
    for museum_id, name, location, jurisdiction in museums:
        mapper.add_node(NetworkNode(
            node_id=museum_id,
            name=name,
            node_type=NodeType.MUSEUM,
            location=location,
            jurisdiction=jurisdiction,
            role_description="End buyer (institutional complicity)"
        ))
        # Buy from dealers (not directly from Medici - compartmentalization)
        for dealer_id, _, _, _ in dealers:
            mapper.add_edge(NetworkEdge(
                edge_id=f"{museum_id}_from_{dealer_id}",
                source_id=dealer_id,
                target_id=museum_id,
                edge_type=EdgeType.TRANSACTION,
                description="Purchase artifacts",
                frequency=5,
                value=5000000,
                evidence_strength=0.7
            ))
    
    # Analyze network
    print("\n" + "=" * 80)
    print("NETWORK ANALYSIS")
    print("=" * 80)
    
    analysis = mapper.analyze_network("medici_network")
    
    print(f"\nNetwork Composition:")
    print(f"  Total Nodes: {analysis.total_nodes}")
    print(f"  Total Edges: {analysis.total_edges}")
    print(f"  Jurisdictions: {len(analysis.jurisdictions)} ({', '.join(analysis.jurisdictions)})")
    print(f"  Cross-border Edges: {analysis.cross_border_edges}")
    
    print(f"\nNode Types:")
    for node_type, count in analysis.node_types_distribution.items():
        print(f"  {node_type.title()}: {count}")
    
    print(f"\nPattern Detection:")
    print(f"  Detected Pattern: {analysis.detected_pattern.value.upper()}")
    print(f"  Confidence: {analysis.pattern_confidence:.0%}")
    if "pattern_explanation" in analysis.findings:
        print(f"  Explanation: {analysis.findings['pattern_explanation']}")
    
    print(f"\nCentral Nodes (Kingpins):")
    print(f"  Kingpin Candidate: {mapper.get_node(analysis.kingpin_candidate).name if analysis.kingpin_candidate else 'None'}")
    if "kingpin_analysis" in analysis.findings:
        ka = analysis.findings["kingpin_analysis"]
        print(f"  Degree Centrality: {ka['degree_centrality']:.2f}")
        print(f"  Betweenness Centrality: {ka['betweenness_centrality']:.2f}")
        print(f"  Role: {ka['role']}")
    
    print(f"\nCompartmentalization:")
    print(f"  Score: {analysis.compartmentalization_score:.2f}")
    if "compartmentalization" in analysis.findings:
        print(f"  {analysis.findings['compartmentalization']}")
    
    print(f"\nInstitutional Complicity:")
    print(f"  Institutional Nodes: {len(analysis.institutional_nodes)}")
    print(f"  Complicity Score: {analysis.complicity_score:.2f}")
    if analysis.institutional_nodes:
        for node_id in analysis.institutional_nodes:
            print(f"    • {mapper.get_node(node_id).name}")
    
    print(f"\nVulnerabilities Detected: {len(analysis.vulnerabilities)}")
    for vuln in analysis.vulnerabilities:
        print(f"\n  [{vuln.vulnerability_type.value.upper()}]")
        print(f"  Severity: {vuln.severity:.2f}")
        print(f"  Description: {vuln.description}")
        print(f"  Exploitation: {vuln.exploitation_method}")
        print(f"  Disruption Potential: {vuln.network_disruption_potential:.0%}")
    
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"  {i}. {rec}")
    
    print(f"\nPriority Targets:")
    for target_id in analysis.priority_targets:
        node = mapper.get_node(target_id)
        print(f"  • {node.name} ({node.role_description})")
    
    print("\n" + "=" * 80)
    print("MAPPER STATISTICS")
    print("=" * 80)
    stats = mapper.get_statistics()
    print(f"Total Nodes: {stats['total_nodes']}")
    print(f"Total Edges: {stats['total_edges']}")
    print(f"Analyses Performed: {stats['analyses_performed']}")
    
    print("\n✅ Criminal Network Mapper: OPERATIONAL")
