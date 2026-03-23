"""
Social Influence Mapper
=======================

Maps influence propagation through social networks using graph theory and social psychology.
Identifies influence hubs, information cascades, and network manipulation.

Applications:
- Influence operation detection
- Disinformation spread tracking
- Key influencer identification
- Bot network detection
- OSINT network analysis
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional, Set, Tuple
from enum import Enum
import statistics


class NodeType(Enum):
    """Network node types"""
    ORGANIC_USER = "organic_user"
    INFLUENCER = "influencer"
    BOT_SUSPECTED = "bot_suspected"
    AMPLIFIER = "amplifier"
    BRIDGE = "bridge"
    GATEKEEPER = "gatekeeper"


class InfluenceType(Enum):
    """Types of influence"""
    INFORMATIONAL = "informational"
    NORMATIVE = "normative"
    EMOTIONAL = "emotional"
    COERCIVE = "coercive"


class CascadeType(Enum):
    """Information cascade patterns"""
    VIRAL_ORGANIC = "viral_organic"
    COORDINATED_INAUTHENTIC = "coordinated_inauthentic"
    BOT_AMPLIFIED = "bot_amplified"
    ASTROTURF = "astroturf"
    AUTHENTIC_GRASSROOTS = "authentic_grassroots"


@dataclass
class Node:
    """Network node (user/account)"""
    node_id: str
    name: str
    
    # Classification
    node_type: NodeType = NodeType.ORGANIC_USER
    
    # Metrics
    follower_count: int = 0
    following_count: int = 0
    post_count: int = 0
    
    # Influence metrics
    reach: int = 0  # Potential audience
    engagement_rate: float = 0.0
    
    # Network position
    centrality_degree: float = 0.0  # Connection count
    centrality_betweenness: float = 0.0  # Bridge position
    centrality_eigenvector: float = 0.0  # Connected to influential nodes
    
    # Behavior
    posting_frequency: float = 0.0  # Posts per day
    repost_ratio: float = 0.0  # Repost vs original
    
    # Flags
    verified: bool = False
    bot_probability: float = 0.0  # 0-1
    coordinated_behavior: bool = False


@dataclass
class Edge:
    """Network connection"""
    edge_id: str
    source_id: str  # From
    target_id: str  # To
    
    # Relationship
    relationship_type: str = "follows"  # follows, retweets, mentions
    
    # Strength
    interaction_count: int = 0
    weight: float = 1.0
    
    # Timing
    first_interaction: Optional[datetime] = None
    last_interaction: Optional[datetime] = None


@dataclass
class Message:
    """Message/content spreading through network"""
    message_id: str
    content: str
    
    # Origin
    original_author_id: str
    timestamp: datetime
    
    # Spread
    repost_count: int = 0
    reach_count: int = 0
    
    # Content analysis
    sentiment: str = "neutral"  # positive, negative, neutral
    contains_disinfo: bool = False
    manipulation_detected: bool = False


@dataclass
class Cascade:
    """Information cascade"""
    cascade_id: str
    message_id: str
    
    # Spread pattern
    nodes_reached: List[str] = field(default_factory=list)
    edges_used: List[str] = field(default_factory=list)
    
    # Timing
    start_time: datetime = field(default_factory=datetime.now)
    spread_duration_hours: float = 0.0
    
    # Characteristics
    cascade_type: CascadeType = CascadeType.VIRAL_ORGANIC
    peak_velocity: float = 0.0  # Max spread rate
    
    # Analysis
    bot_amplification_detected: bool = False
    coordination_detected: bool = False
    organic_ratio: float = 1.0  # Organic vs inauthentic


@dataclass
class InfluenceAnalysis:
    """Network influence analysis"""
    analysis_id: str
    analysis_date: datetime
    
    # Network stats
    total_nodes: int = 0
    total_edges: int = 0
    
    # Influence metrics
    top_influencers: List[Tuple[str, float]] = field(default_factory=list)  # (node_id, score)
    bridge_nodes: List[str] = field(default_factory=list)
    bot_clusters: List[List[str]] = field(default_factory=list)
    
    # Cascade analysis
    cascades_analyzed: int = 0
    organic_cascades: int = 0
    inauthentic_cascades: int = 0
    
    # Manipulation detection
    coordinated_networks: List[List[str]] = field(default_factory=list)
    amplification_rings: List[List[str]] = field(default_factory=list)
    
    # Risk assessment
    manipulation_risk: float = 0.0  # 0-1
    bot_prevalence: float = 0.0  # 0-1
    
    # Recommendations
    red_flags: List[str] = field(default_factory=list)
    assessment_summary: str = ""


class InfluenceMapper:
    """
    Social Influence Mapper
    
    Maps influence using:
    - Centrality metrics (degree, betweenness, eigenvector)
    - Information cascade analysis
    - Bot detection algorithms
    - Coordinated behavior detection
    - Network manipulation identification
    
    OSINT Applications:
    - Influence operation detection
    - Disinformation network mapping
    - Key influencer identification
    - Bot network discovery
    """
    
    # Thresholds
    INFLUENCER_THRESHOLD = 10000  # Followers
    BOT_PROBABILITY_THRESHOLD = 0.7
    HIGH_POSTING_RATE = 50  # Posts per day
    COORDINATION_SIMILARITY = 0.8
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: Dict[str, Edge] = {}
        self.messages: Dict[str, Message] = {}
        self.cascades: Dict[str, Cascade] = {}
        self.analyses: Dict[str, InfluenceAnalysis] = {}
        self.analysis_count = 0
    
    def add_node(self, node: Node) -> None:
        """Add node to network"""
        self.nodes[node.node_id] = node
    
    def add_edge(self, edge: Edge) -> None:
        """Add edge to network"""
        self.edges[edge.edge_id] = edge
    
    def add_message(self, message: Message) -> None:
        """Add message"""
        self.messages[message.message_id] = message
    
    def add_cascade(self, cascade: Cascade) -> None:
        """Add information cascade"""
        self.cascades[cascade.cascade_id] = cascade
    
    def analyze_influence(
        self,
        analysis_id: str = "analysis_001"
    ) -> InfluenceAnalysis:
        """
        Analyze network influence patterns.
        
        Args:
            analysis_id: Unique analysis identifier
            
        Returns:
            InfluenceAnalysis with findings
        """
        self.analysis_count += 1
        
        analysis = InfluenceAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now()
        )
        
        analysis.total_nodes = len(self.nodes)
        analysis.total_edges = len(self.edges)
        
        # Calculate centrality metrics
        self._calculate_centrality(analysis)
        
        # Identify influencers
        self._identify_influencers(analysis)
        
        # Detect bots
        self._detect_bots(analysis)
        
        # Analyze cascades
        self._analyze_cascades(analysis)
        
        # Detect coordination
        self._detect_coordination(analysis)
        
        # Generate assessment
        self._generate_assessment(analysis)
        
        self.analyses[analysis_id] = analysis
        
        return analysis
    
    def _calculate_centrality(self, analysis: InfluenceAnalysis) -> None:
        """Calculate network centrality metrics"""
        # Simple degree centrality
        for node in self.nodes.values():
            connections = sum(1 for e in self.edges.values() 
                            if e.source_id == node.node_id or e.target_id == node.node_id)
            node.centrality_degree = connections
            
            # Rough betweenness (nodes with high degree likely bridges)
            if connections > statistics.mean([n.centrality_degree for n in self.nodes.values()]) * 2:
                node.centrality_betweenness = 0.8
                analysis.bridge_nodes.append(node.node_id)
    
    def _identify_influencers(self, analysis: InfluenceAnalysis) -> None:
        """Identify influential nodes"""
        influence_scores = []
        
        for node in self.nodes.values():
            # Calculate influence score
            score = 0.0
            
            # Follower count
            score += node.follower_count * 0.4
            
            # Engagement rate
            score += node.engagement_rate * 1000 * 0.3
            
            # Centrality
            score += node.centrality_degree * 100 * 0.2
            score += node.centrality_betweenness * 500 * 0.1
            
            influence_scores.append((node.node_id, score))
        
        # Sort by influence score
        influence_scores.sort(key=lambda x: x[1], reverse=True)
        analysis.top_influencers = influence_scores[:10]
    
    def _detect_bots(self, analysis: InfluenceAnalysis) -> None:
        """Detect bot accounts"""
        for node in self.nodes.values():
            bot_score = 0.0
            
            # High posting frequency
            if node.posting_frequency > self.HIGH_POSTING_RATE:
                bot_score += 0.3
            
            # High repost ratio
            if node.repost_ratio > 0.9:
                bot_score += 0.25
            
            # Low engagement despite high activity
            if node.posting_frequency > 20 and node.engagement_rate < 0.01:
                bot_score += 0.25
            
            # Suspicious follower/following ratio
            if node.following_count > 0:
                ratio = node.follower_count / node.following_count
                if ratio < 0.1 or ratio > 10:
                    bot_score += 0.2
            
            node.bot_probability = min(1.0, bot_score)
            
            if node.bot_probability >= self.BOT_PROBABILITY_THRESHOLD:
                node.node_type = NodeType.BOT_SUSPECTED
        
        # Cluster bots
        bot_nodes = [n.node_id for n in self.nodes.values() 
                    if n.bot_probability >= self.BOT_PROBABILITY_THRESHOLD]
        
        if bot_nodes:
            analysis.bot_clusters.append(bot_nodes)
        
        analysis.bot_prevalence = len(bot_nodes) / len(self.nodes) if self.nodes else 0.0
    
    def _analyze_cascades(self, analysis: InfluenceAnalysis) -> None:
        """Analyze information cascades"""
        analysis.cascades_analyzed = len(self.cascades)
        
        for cascade in self.cascades.values():
            # Check for bot amplification
            bot_count = sum(1 for node_id in cascade.nodes_reached 
                          if self.nodes.get(node_id) and 
                          self.nodes[node_id].bot_probability >= self.BOT_PROBABILITY_THRESHOLD)
            
            if bot_count > len(cascade.nodes_reached) * 0.3:
                cascade.bot_amplification_detected = True
                cascade.cascade_type = CascadeType.BOT_AMPLIFIED
            
            # Calculate organic ratio
            if cascade.nodes_reached:
                cascade.organic_ratio = 1.0 - (bot_count / len(cascade.nodes_reached))
            
            # Classify cascade
            if cascade.coordination_detected and cascade.bot_amplification_detected:
                cascade.cascade_type = CascadeType.COORDINATED_INAUTHENTIC
                analysis.inauthentic_cascades += 1
            elif cascade.organic_ratio > 0.8:
                cascade.cascade_type = CascadeType.VIRAL_ORGANIC
                analysis.organic_cascades += 1
            else:
                analysis.inauthentic_cascades += 1
    
    def _detect_coordination(self, analysis: InfluenceAnalysis) -> None:
        """Detect coordinated behavior"""
        # Look for accounts with identical posting patterns
        posting_patterns = {}
        
        for node in self.nodes.values():
            # Group by posting frequency bucket
            bucket = int(node.posting_frequency / 10) * 10
            if bucket not in posting_patterns:
                posting_patterns[bucket] = []
            posting_patterns[bucket].append(node.node_id)
        
        # Find suspiciously similar groups
        for bucket, nodes in posting_patterns.items():
            if len(nodes) >= 5 and bucket > 20:  # High-frequency coordinated group
                # Check if they also have similar repost ratios
                ratios = [self.nodes[n].repost_ratio for n in nodes if n in self.nodes]
                if ratios and statistics.stdev(ratios) < 0.1:  # Very similar
                    analysis.coordinated_networks.append(nodes)
                    
                    # Mark nodes as coordinated
                    for node_id in nodes:
                        if node_id in self.nodes:
                            self.nodes[node_id].coordinated_behavior = True
    
    def _generate_assessment(self, analysis: InfluenceAnalysis) -> None:
        """Generate overall assessment"""
        # Calculate manipulation risk
        risk = 0.0
        
        # Bot prevalence
        risk += analysis.bot_prevalence * 0.4
        
        # Inauthentic cascades
        if analysis.cascades_analyzed > 0:
            inauthentic_ratio = analysis.inauthentic_cascades / analysis.cascades_analyzed
            risk += inauthentic_ratio * 0.3
        
        # Coordinated networks
        if analysis.coordinated_networks:
            risk += min(0.3, len(analysis.coordinated_networks) * 0.1)
        
        analysis.manipulation_risk = min(1.0, risk)
        
        # Red flags
        if analysis.bot_prevalence > 0.3:
            analysis.red_flags.append(
                f"🚨 HIGH bot prevalence ({analysis.bot_prevalence:.0%})"
            )
        
        if analysis.coordinated_networks:
            analysis.red_flags.append(
                f"🚨 {len(analysis.coordinated_networks)} coordinated networks detected"
            )
        
        if analysis.inauthentic_cascades > analysis.organic_cascades:
            analysis.red_flags.append(
                f"🚨 More inauthentic ({analysis.inauthentic_cascades}) than organic ({analysis.organic_cascades}) cascades"
            )
        
        if analysis.manipulation_risk >= 0.7:
            analysis.red_flags.append(
                f"🚨 CRITICAL manipulation risk ({analysis.manipulation_risk:.0%})"
            )
        
        # Summary
        top_influencer_count = len(analysis.top_influencers)
        bridge_count = len(analysis.bridge_nodes)
        
        analysis.assessment_summary = (
            f"Network: {analysis.total_nodes} nodes, {analysis.total_edges} edges. "
            f"Influence: {top_influencer_count} key influencers, {bridge_count} bridge nodes. "
            f"Manipulation risk: {analysis.manipulation_risk:.0%}. "
            f"Bots: {analysis.bot_prevalence:.0%}. "
            f"Cascades: {analysis.organic_cascades} organic, {analysis.inauthentic_cascades} inauthentic."
        )
    
    def get_statistics(self) -> Dict[str, any]:
        """Get mapper statistics"""
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "total_messages": len(self.messages),
            "total_cascades": len(self.cascades),
            "analyses_performed": self.analysis_count
        }


# Test
if __name__ == "__main__":
    print("="*80)
    print("SOCIAL INFLUENCE MAPPER - Test Case")
    print("="*80)
    
    mapper = InfluenceMapper()
    
    # Add organic influencer
    mapper.add_node(Node(
        node_id="user_001",
        name="Organic Influencer",
        node_type=NodeType.INFLUENCER,
        follower_count=50000,
        following_count=500,
        post_count=2000,
        engagement_rate=0.05,
        posting_frequency=3.0,
        repost_ratio=0.3,
        verified=True,
        bot_probability=0.1
    ))
    
    # Add normal users
    for i in range(10):
        mapper.add_node(Node(
            node_id=f"user_{i+2:03d}",
            name=f"Normal User {i+1}",
            follower_count=500 + i*100,
            following_count=300 + i*50,
            post_count=100 + i*20,
            engagement_rate=0.02,
            posting_frequency=2.0 + i*0.5,
            repost_ratio=0.5,
            bot_probability=0.2
        ))
    
    # Add bot network
    for i in range(5):
        mapper.add_node(Node(
            node_id=f"bot_{i+1:03d}",
            name=f"Suspicious Account {i+1}",
            node_type=NodeType.ORGANIC_USER,
            follower_count=50 + i*10,
            following_count=5000,
            post_count=10000,
            engagement_rate=0.001,
            posting_frequency=100.0,
            repost_ratio=0.95,
            coordinated_behavior=True,
            bot_probability=0.9
        ))
    
    # Add edges (connections)
    edge_counter = 0
    for i in range(1, 12):
        edge_counter += 1
        mapper.add_edge(Edge(
            edge_id=f"edge_{edge_counter:03d}",
            source_id=f"user_{i:03d}",
            target_id="user_001",
            relationship_type="follows",
            interaction_count=10
        ))
    
    for i in range(1, 6):
        edge_counter += 1
        mapper.add_edge(Edge(
            edge_id=f"edge_{edge_counter:03d}",
            source_id=f"bot_{i:03d}",
            target_id="user_001",
            relationship_type="follows",
            interaction_count=1
        ))
    
    # Add messages and cascades
    msg1 = Message(
        message_id="msg_001",
        content="Important organic information",
        original_author_id="user_001",
        timestamp=datetime.now(),
        repost_count=50,
        reach_count=10000,
        sentiment="neutral"
    )
    mapper.add_message(msg1)
    
    cascade1 = Cascade(
        cascade_id="casc_001",
        message_id="msg_001",
        nodes_reached=["user_001"] + [f"user_{i:03d}" for i in range(2, 12)],
        spread_duration_hours=12.0,
        cascade_type=CascadeType.VIRAL_ORGANIC,
        organic_ratio=0.9
    )
    mapper.add_cascade(cascade1)
    
    # Bot-amplified message
    msg2 = Message(
        message_id="msg_002",
        content="Suspicious coordinated message",
        original_author_id="bot_001",
        timestamp=datetime.now(),
        repost_count=500,
        reach_count=1000,
        sentiment="negative",
        manipulation_detected=True
    )
    mapper.add_message(msg2)
    
    cascade2 = Cascade(
        cascade_id="casc_002",
        message_id="msg_002",
        nodes_reached=[f"bot_{i:03d}" for i in range(1, 6)] + ["user_002", "user_003"],
        spread_duration_hours=1.0,
        cascade_type=CascadeType.BOT_AMPLIFIED,
        bot_amplification_detected=True,
        coordination_detected=True,
        organic_ratio=0.3
    )
    mapper.add_cascade(cascade2)
    
    # Analyze
    print("\n" + "="*80)
    print("NETWORK INFLUENCE ANALYSIS")
    print("="*80)
    
    analysis = mapper.analyze_influence()
    
    print(f"\nNetwork Overview:")
    print(f"  Total Nodes: {analysis.total_nodes}")
    print(f"  Total Edges: {analysis.total_edges}")
    
    print(f"\n{'='*80}")
    print("TOP INFLUENCERS")
    print("="*80)
    for i, (node_id, score) in enumerate(analysis.top_influencers[:5], 1):
        node = mapper.nodes[node_id]
        print(f"{i}. {node.name} (ID: {node_id})")
        print(f"   Influence Score: {score:.0f}")
        print(f"   Followers: {node.follower_count:,}")
        print(f"   Engagement Rate: {node.engagement_rate:.1%}")
    
    print(f"\n{'='*80}")
    print("BRIDGE NODES")
    print("="*80)
    print(f"Identified: {len(analysis.bridge_nodes)} bridge nodes")
    for node_id in analysis.bridge_nodes[:5]:
        node = mapper.nodes[node_id]
        print(f"  • {node.name} (Degree: {node.centrality_degree})")
    
    print(f"\n{'='*80}")
    print("BOT DETECTION")
    print("="*80)
    print(f"Bot Prevalence: {analysis.bot_prevalence:.0%}")
    
    if analysis.bot_clusters:
        print(f"Bot Clusters: {len(analysis.bot_clusters)}")
        for i, cluster in enumerate(analysis.bot_clusters, 1):
            print(f"\n  Cluster {i}: {len(cluster)} accounts")
            for node_id in cluster[:3]:
                node = mapper.nodes[node_id]
                print(f"    • {node.name} (Bot prob: {node.bot_probability:.0%}, "
                      f"Posts/day: {node.posting_frequency:.0f})")
    
    print(f"\n{'='*80}")
    print("CASCADE ANALYSIS")
    print("="*80)
    print(f"Cascades Analyzed: {analysis.cascades_analyzed}")
    print(f"Organic Cascades: {analysis.organic_cascades}")
    print(f"Inauthentic Cascades: {analysis.inauthentic_cascades}")
    
    for cascade_id, cascade in mapper.cascades.items():
        print(f"\n  {cascade_id}:")
        print(f"    Type: {cascade.cascade_type.value}")
        print(f"    Nodes Reached: {len(cascade.nodes_reached)}")
        print(f"    Organic Ratio: {cascade.organic_ratio:.0%}")
        if cascade.bot_amplification_detected:
            print(f"    ⚠️  Bot amplification detected")
        if cascade.coordination_detected:
            print(f"    ⚠️  Coordination detected")
    
    print(f"\n{'='*80}")
    print("COORDINATED BEHAVIOR")
    print("="*80)
    if analysis.coordinated_networks:
        print(f"Coordinated Networks: {len(analysis.coordinated_networks)}")
        for i, network in enumerate(analysis.coordinated_networks, 1):
            print(f"\n  Network {i}: {len(network)} accounts")
            print(f"    Pattern: High-frequency coordinated posting")
    else:
        print("No coordinated networks detected")
    
    print(f"\n{'='*80}")
    print("RISK ASSESSMENT")
    print("="*80)
    print(f"Manipulation Risk: {analysis.manipulation_risk:.0%} "
          f"{'🚨' if analysis.manipulation_risk >= 0.7 else '⚠️' if analysis.manipulation_risk >= 0.4 else ''}")
    
    if analysis.red_flags:
        print(f"\n🚨 RED FLAGS:")
        for flag in analysis.red_flags:
            print(f"  {flag}")
    
    print(f"\n{'='*80}")
    print("SUMMARY")
    print("="*80)
    print(analysis.assessment_summary)
    
    # Statistics
    print("\n\n" + "="*80)
    print("MAPPER STATISTICS")
    print("="*80)
    
    stats = mapper.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Social Influence Mapper: OPERATIONAL")
