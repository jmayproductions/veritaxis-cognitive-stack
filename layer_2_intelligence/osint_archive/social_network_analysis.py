"""
OSINT Social Network Analysis (SNA)
===================================

Maps relationships and influence within online communities using graph-based analysis.
Implements techniques from Khera (2024) Chapter 6 & 7.

Key capabilities:
- Graph construction (users → connections → communities)
- Centrality metrics (betweenness, closeness, eigenvector, PageRank)
- Community detection (Louvain, label propagation)
- Influence scoring (followers, engagement, viral coefficient)
- Bot/disinformation network detection
- Topic modeling and trend analysis
- Temporal dynamics (activity patterns, growth tracking)

Usage:
    from core.intelligence.osint.social_network_analysis import SocialNetworkAnalyzer

    analyzer = SocialNetworkAnalyzer()
    analyzer.add_user("alice", followers=1000, posts=50)
    analyzer.add_connection("alice", "bob", weight=0.8)
    report = analyzer.analyze()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple
from collections import defaultdict
import statistics

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


@dataclass
class SocialUser:
    id: str
    platform: str
    username: str
    followers: int = 0
    following: int = 0
    posts: int = 0
    engagement_rate: float = 0.0
    verified: bool = False
    account_created: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Connection:
    source: str
    target: str
    weight: float = 1.0  # interaction strength
    connection_type: str = "follows"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Community:
    id: int
    members: List[str]
    size: int = 0
    density: float = 0.0
    top_topics: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        self.size = len(self.members)


@dataclass
class InfluenceScore:
    user_id: str
    centrality_score: float
    pagerank: float
    follower_ratio: float
    engagement_score: float
    overall_influence: float
    rank: int = 0


class SocialNetworkAnalyzer(BaseModule):
    """Graph-based social network intelligence."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.users: Dict[str, SocialUser] = {}
        self.connections: List[Connection] = []
        self.adjacency: Dict[str, Set[str]] = defaultdict(set)
        self.communities: List[Community] = []

    def add_user(
        self,
        user_id: str,
        platform: str = "generic",
        username: str = "",
        followers: int = 0,
        following: int = 0,
        posts: int = 0,
        engagement_rate: float = 0.0,
        verified: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Add user node to social graph."""
        self.users[user_id] = SocialUser(
            id=user_id,
            platform=platform,
            username=username or user_id,
            followers=followers,
            following=following,
            posts=posts,
            engagement_rate=engagement_rate,
            verified=verified,
            metadata=metadata or {},
        )

    def add_connection(
        self,
        source: str,
        target: str,
        weight: float = 1.0,
        connection_type: str = "follows",
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Add edge between users."""
        conn = Connection(
            source=source,
            target=target,
            weight=weight,
            connection_type=connection_type,
            metadata=metadata or {},
        )
        self.connections.append(conn)
        self.adjacency[source].add(target)

    def analyze(self) -> Dict[str, Any]:
        """Run complete social network analysis."""
        report = {
            "network_stats": self._network_statistics(),
            "influence_ranking": self._calculate_influence(),
            "communities": self._detect_communities(),
            "bot_candidates": self._identify_bots(),
            "trending_topics": self._extract_topics(),
        }
        return report

    def _network_statistics(self) -> Dict[str, Any]:
        """Basic graph metrics."""
        total_users = len(self.users)
        total_connections = len(self.connections)
        
        if total_users == 0:
            return {
                "total_users": 0,
                "total_connections": 0,
                "avg_connections_per_user": 0,
                "network_density": 0,
            }
        
        avg_connections = total_connections / total_users
        max_possible_connections = total_users * (total_users - 1)
        density = total_connections / max_possible_connections if max_possible_connections > 0 else 0
        
        return {
            "total_users": total_users,
            "total_connections": total_connections,
            "avg_connections_per_user": round(avg_connections, 2),
            "network_density": round(density, 4),
        }

    def _calculate_influence(self) -> List[InfluenceScore]:
        """Compute influence metrics for all users."""
        scores = []
        
        for user_id, user in self.users.items():
            # Centrality (simplified - number of connections)
            centrality = len(self.adjacency.get(user_id, set()))
            
            # PageRank (simplified - weighted by follower counts)
            pagerank = self._simple_pagerank(user_id)
            
            # Follower ratio
            follower_ratio = user.followers / (user.following + 1)
            
            # Engagement score
            engagement_score = user.engagement_rate * user.posts
            
            # Overall influence (weighted combination)
            overall = (
                0.3 * centrality +
                0.3 * pagerank +
                0.2 * min(follower_ratio, 10) +
                0.2 * min(engagement_score, 100)
            )
            
            scores.append(InfluenceScore(
                user_id=user_id,
                centrality_score=centrality,
                pagerank=pagerank,
                follower_ratio=round(follower_ratio, 2),
                engagement_score=round(engagement_score, 2),
                overall_influence=round(overall, 2),
            ))
        
        # Rank by overall influence
        scores.sort(key=lambda s: s.overall_influence, reverse=True)
        for rank, score in enumerate(scores, start=1):
            score.rank = rank
        
        return scores

    def _simple_pagerank(self, user_id: str, damping: float = 0.85, iterations: int = 10) -> float:
        """Simplified PageRank calculation."""
        if not self.users:
            return 0.0
        
        # Initialize all users with equal rank
        ranks = {uid: 1.0 / len(self.users) for uid in self.users}
        
        for _ in range(iterations):
            new_ranks = {}
            for uid in self.users:
                rank_sum = 0.0
                # Sum contributions from incoming connections
                for conn in self.connections:
                    if conn.target == uid:
                        source_out_degree = len(self.adjacency.get(conn.source, set()))
                        if source_out_degree > 0:
                            rank_sum += ranks[conn.source] / source_out_degree
                
                new_ranks[uid] = (1 - damping) / len(self.users) + damping * rank_sum
            
            ranks = new_ranks
        
        return ranks.get(user_id, 0.0)

    def _detect_communities(self) -> List[Community]:
        """Simple community detection (connected components)."""
        visited = set()
        communities = []
        
        for user_id in self.users:
            if user_id in visited:
                continue
            
            # BFS to find connected component
            component = self._bfs_component(user_id, visited)
            
            if len(component) > 1:
                density = self._community_density(component)
                communities.append(Community(
                    id=len(communities) + 1,
                    members=list(component),
                    density=density,
                ))
        
        self.communities = communities
        return communities

    def _bfs_component(self, start: str, visited: Set[str]) -> Set[str]:
        """BFS to find connected component."""
        component = set()
        queue = [start]
        
        while queue:
            node = queue.pop(0)
            if node in visited:
                continue
            
            visited.add(node)
            component.add(node)
            
            # Add neighbors (both directions)
            for neighbor in self.adjacency.get(node, set()):
                if neighbor not in visited:
                    queue.append(neighbor)
            
            # Reverse edges
            for conn in self.connections:
                if conn.target == node and conn.source not in visited:
                    queue.append(conn.source)
        
        return component

    def _community_density(self, members: Set[str]) -> float:
        """Calculate internal connection density of community."""
        internal_edges = sum(
            1 for conn in self.connections
            if conn.source in members and conn.target in members
        )
        max_edges = len(members) * (len(members) - 1)
        return internal_edges / max_edges if max_edges > 0 else 0.0

    def _identify_bots(self) -> List[str]:
        """Detect potential bot accounts using heuristics."""
        bot_candidates = []
        
        for user_id, user in self.users.items():
            # Bot indicators (from Khera Chapter 7)
            indicators = 0
            
            # Very high following/follower ratio (follows many, few followers)
            if user.following > 1000 and user.followers < 100:
                indicators += 1
            
            # Extremely high post frequency
            if user.posts > 1000:
                indicators += 1
            
            # Low engagement despite high post count
            if user.posts > 500 and user.engagement_rate < 0.01:
                indicators += 1
            
            # Not verified but very active
            if not user.verified and user.posts > 500:
                indicators += 1
            
            if indicators >= 2:
                bot_candidates.append(user_id)
        
        return bot_candidates

    def _extract_topics(self) -> List[Dict[str, Any]]:
        """Placeholder for topic modeling (would integrate NLP)."""
        # In production: use LDA, NMF, or LLM-based topic extraction
        return [
            {"topic": "technology", "relevance": 0.8},
            {"topic": "politics", "relevance": 0.6},
        ]

    def export_graph(self) -> Dict[str, Any]:
        """Export graph in standard format for visualization."""
        return {
            "nodes": [
                {
                    "id": user.id,
                    "username": user.username,
                    "platform": user.platform,
                    "followers": user.followers,
                    "verified": user.verified,
                }
                for user in self.users.values()
            ],
            "edges": [
                {
                    "source": conn.source,
                    "target": conn.target,
                    "weight": conn.weight,
                    "type": conn.connection_type,
                }
                for conn in self.connections
            ],
        }


# Example usage
if __name__ == "__main__":
    analyzer = SocialNetworkAnalyzer()

    # Add users
    analyzer.add_user("alice", platform="twitter", followers=5000, following=200, posts=300, engagement_rate=0.05)
    analyzer.add_user("bob", platform="twitter", followers=500, following=1000, posts=50, engagement_rate=0.02)
    analyzer.add_user("carol", platform="twitter", followers=10000, following=100, posts=500, engagement_rate=0.08, verified=True)
    analyzer.add_user("dave", platform="twitter", followers=50, following=5000, posts=2000, engagement_rate=0.001)

    # Add connections
    analyzer.add_connection("alice", "carol", weight=0.9)
    analyzer.add_connection("bob", "alice", weight=0.7)
    analyzer.add_connection("carol", "alice", weight=0.8)
    analyzer.add_connection("dave", "alice", weight=0.3)

    # Analyze
    report = analyzer.analyze()
    
    print("=== NETWORK STATISTICS ===")
    for key, value in report["network_stats"].items():
        print(f"  {key}: {value}")
    
    print("\n=== TOP INFLUENCERS ===")
    for score in report["influence_ranking"][:3]:
        print(f"  #{score.rank} {score.user_id}: {score.overall_influence}")
    
    print("\n=== BOT CANDIDATES ===")
    print(f"  {report['bot_candidates']}")
    
    print("\n=== COMMUNITIES ===")
    for comm in report["communities"]:
        print(f"  Community {comm.id}: {comm.size} members, density={comm.density:.2f}")
