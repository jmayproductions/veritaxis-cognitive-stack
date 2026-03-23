"""
Social Network Intelligence (SNI) v1.0
Layer 2 Intelligence — M-192 / Stack AC

Network topology analysis, community detection, influence mapping,
and cluster evolution tracking for social and political networks.

Algorithms:
  CommunityDetector    — Label propagation + modularity-based detection
  InfluenceMapper      — PageRank + betweenness centrality approximation
  NetworkTopology      — Structural metrics (density, diameter, clustering)
  ClusterEvolution     — Temporal community tracking
  SocialNetworkAnalyzer — Master orchestrator

Cross-hooks: M-109 mindforge_osint, M-190 behavioral_profiling, M-108 agenda_influence
"""

from __future__ import annotations

import math
import statistics
from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class NodeRole(str, Enum):
    HUB          = "Hub"           # high-degree connector
    BRIDGE       = "Bridge"        # between-cluster connector
    PERIPHERAL   = "Peripheral"    # low connectivity
    INFLUENCER   = "Influencer"    # high PageRank
    GATEKEEPER   = "Gatekeeper"   # controls information flow
    ISOLATE      = "Isolate"       # no connections


class CommunityType(str, Enum):
    IDEOLOGICAL  = "Ideological Cluster"
    GEOGRAPHIC   = "Geographic Cluster"
    OCCUPATIONAL = "Occupational Cluster"
    ECHO_CHAMBER = "Echo Chamber"
    BRIDGE_COMMUNITY = "Bridge Community"
    UNKNOWN      = "Unknown"


class NetworkVulnerability(str, Enum):
    ROBUST       = "Robust"
    FRAGILE_HUB  = "Fragile (Hub-dependent)"
    FRAGILE_BRIDGE = "Fragile (Bridge-dependent)"
    DISCONNECTED = "Already Disconnected"


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

@dataclass
class NetworkNode:
    node_id: str
    label: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    # Computed fields
    degree: int = 0
    pagerank: float = 0.0
    betweenness: float = 0.0
    community_id: Optional[int] = None
    role: NodeRole = NodeRole.PERIPHERAL


@dataclass
class NetworkEdge:
    source: str
    target: str
    weight: float = 1.0
    edge_type: str = "undirected"    # "undirected", "directed", "weak", "strong"


@dataclass
class Community:
    community_id: int
    members: List[str]              # node_ids
    community_type: CommunityType
    modularity_contribution: float  # 0-1
    internal_density: float         # edges within / possible edges
    bridge_nodes: List[str]         # nodes connecting to other communities
    dominant_attribute: Optional[str] = None


@dataclass
class TopologyMetrics:
    node_count: int
    edge_count: int
    density: float                  # actual / possible edges
    average_degree: float
    max_degree: int
    clustering_coefficient: float   # local clustering average
    is_connected: bool
    estimated_diameter: int         # BFS-estimated
    hub_nodes: List[str]            # top-5 by degree
    vulnerability: NetworkVulnerability


@dataclass
class InfluenceMap:
    pagerank_ranking: List[Tuple[str, float]]     # (node_id, score) sorted desc
    betweenness_ranking: List[Tuple[str, float]]  # (node_id, score) sorted desc
    top_influencers: List[str]                    # top-10 combined
    information_flow_bottlenecks: List[str]       # high-betweenness bridges


@dataclass
class SNIResult:
    """Full social network intelligence report."""
    network_name: str
    topology: TopologyMetrics
    communities: List[Community]
    influence_map: InfluenceMap
    echo_chamber_score: float       # 0-1 (1 = fully siloed)
    polarization_index: float       # 0-1 (ideological spread)
    key_findings: List[str]

    # Cross-module outputs
    znie_entropy_boost: float = 0.0
    esa_deception_modifier: float = 1.0
    politigon_composite: float = 0.0


# ---------------------------------------------------------------------------
# Graph representation (adjacency list — no external deps)
# ---------------------------------------------------------------------------

class Graph:
    """
    Simple undirected weighted graph.
    Adjacency: node_id → {neighbor_id → weight}
    """

    def __init__(self) -> None:
        self._adj: Dict[str, Dict[str, float]] = defaultdict(dict)
        self._nodes: Dict[str, NetworkNode] = {}

    def add_node(self, node: NetworkNode) -> None:
        self._nodes[node.node_id] = node
        if node.node_id not in self._adj:
            self._adj[node.node_id] = {}

    def add_edge(self, edge: NetworkEdge) -> None:
        # Ensure nodes exist
        for nid in (edge.source, edge.target):
            if nid not in self._nodes:
                self._nodes[nid] = NetworkNode(node_id=nid, label=nid)
            if nid not in self._adj:
                self._adj[nid] = {}

        self._adj[edge.source][edge.target] = edge.weight
        if edge.edge_type != "directed":
            self._adj[edge.target][edge.source] = edge.weight

    @property
    def nodes(self) -> Dict[str, NetworkNode]:
        return self._nodes

    @property
    def node_ids(self) -> List[str]:
        return list(self._nodes.keys())

    def neighbors(self, node_id: str) -> Dict[str, float]:
        return self._adj.get(node_id, {})

    def degree(self, node_id: str) -> int:
        return len(self._adj.get(node_id, {}))

    def edge_count(self) -> int:
        return sum(len(nbrs) for nbrs in self._adj.values()) // 2

    def bfs_distances(self, start: str) -> Dict[str, int]:
        """BFS from start; returns distances to all reachable nodes."""
        dist: Dict[str, int] = {start: 0}
        queue: deque = deque([start])
        while queue:
            node = queue.popleft()
            for nbr in self._adj.get(node, {}):
                if nbr not in dist:
                    dist[nbr] = dist[node] + 1
                    queue.append(nbr)
        return dist

    def connected_components(self) -> List[Set[str]]:
        """Return list of connected component node sets."""
        visited: Set[str] = set()
        components: List[Set[str]] = []
        for nid in self._nodes:
            if nid not in visited:
                component: Set[str] = set()
                stack = [nid]
                while stack:
                    n = stack.pop()
                    if n in visited:
                        continue
                    visited.add(n)
                    component.add(n)
                    stack.extend(self._adj.get(n, {}).keys())
                components.append(component)
        return components


# ---------------------------------------------------------------------------
# 1. Network Topology Analyzer
# ---------------------------------------------------------------------------

class NetworkTopology:
    """
    Computes structural metrics: density, degree distribution,
    clustering coefficient, diameter estimation, hub identification.
    """

    def analyze(self, graph: Graph) -> TopologyMetrics:
        n = len(graph.node_ids)
        if n == 0:
            return TopologyMetrics(0, 0, 0.0, 0.0, 0, 0.0, False, 0, [], NetworkVulnerability.DISCONNECTED)

        e = graph.edge_count()
        max_edges = n * (n - 1) // 2
        density = e / max_edges if max_edges > 0 else 0.0

        degrees = {nid: graph.degree(nid) for nid in graph.node_ids}
        avg_degree = statistics.mean(degrees.values()) if degrees else 0.0
        max_degree = max(degrees.values(), default=0)

        # Local clustering coefficient
        cc_values: List[float] = []
        for nid, nbrs_dict in [(n, graph.neighbors(n)) for n in graph.node_ids]:
            nbrs = list(nbrs_dict.keys())
            k = len(nbrs)
            if k < 2:
                cc_values.append(0.0)
                continue
            triangles = sum(
                1 for i in range(len(nbrs))
                for j in range(i + 1, len(nbrs))
                if nbrs[j] in graph.neighbors(nbrs[i])
            )
            cc_values.append(2 * triangles / (k * (k - 1)))
        clustering = statistics.mean(cc_values) if cc_values else 0.0

        # Connectivity check
        components = graph.connected_components()
        is_connected = len(components) == 1

        # Diameter estimation: BFS from highest-degree node
        hub_nid = max(degrees, key=degrees.__getitem__) if degrees else ""
        diameter = 0
        if hub_nid:
            bfs = graph.bfs_distances(hub_nid)
            diameter = max(bfs.values(), default=0)

        # Hub nodes: top-5 by degree
        hub_nodes = sorted(degrees, key=degrees.__getitem__, reverse=True)[:5]

        # Vulnerability
        if not is_connected:
            vuln = NetworkVulnerability.DISCONNECTED
        elif max_degree > avg_degree * 3:
            vuln = NetworkVulnerability.FRAGILE_HUB
        elif density < 0.1:
            vuln = NetworkVulnerability.FRAGILE_BRIDGE
        else:
            vuln = NetworkVulnerability.ROBUST

        return TopologyMetrics(
            node_count=n, edge_count=e, density=round(density, 4),
            average_degree=round(avg_degree, 2), max_degree=max_degree,
            clustering_coefficient=round(clustering, 4),
            is_connected=is_connected, estimated_diameter=diameter,
            hub_nodes=hub_nodes, vulnerability=vuln,
        )


# ---------------------------------------------------------------------------
# 2. Community Detector (Label Propagation)
# ---------------------------------------------------------------------------

class CommunityDetector:
    """
    Label propagation community detection.
    Each node adopts the most common label among its neighbors.
    Converges in O(E) per iteration; terminates when stable or max_iter reached.
    """

    def detect(
        self,
        graph: Graph,
        max_iter: int = 50,
        seed_labels: Optional[Dict[str, int]] = None,
    ) -> List[Community]:
        if not graph.node_ids:
            return []

        # Initialize labels
        labels: Dict[str, int] = {}
        for i, nid in enumerate(graph.node_ids):
            labels[nid] = seed_labels.get(nid, i) if seed_labels else i

        # Label propagation
        for _ in range(max_iter):
            changed = False
            for nid in graph.node_ids:
                nbrs = graph.neighbors(nid)
                if not nbrs:
                    continue
                # Most frequent neighbor label (weighted by edge weight)
                label_weights: Dict[int, float] = {}
                for nbr, w in nbrs.items():
                    lbl = labels[nbr]
                    label_weights[lbl] = label_weights.get(lbl, 0.0) + w
                best_label = max(label_weights, key=label_weights.__getitem__)
                if best_label != labels[nid]:
                    labels[nid] = best_label
                    changed = True
            if not changed:
                break

        # Build communities from labels
        community_members: Dict[int, List[str]] = defaultdict(list)
        for nid, lbl in labels.items():
            community_members[lbl].append(nid)

        # Re-index community IDs sequentially
        communities: List[Community] = []
        for new_id, (lbl, members) in enumerate(community_members.items()):
            member_set = set(members)
            n = len(members)
            if n < 2:
                continue

            # Internal density
            internal_edges = sum(
                1 for m in members
                for nbr in graph.neighbors(m)
                if nbr in member_set
            ) // 2
            max_internal = n * (n - 1) // 2
            int_density = internal_edges / max_internal if max_internal > 0 else 0.0

            # Bridge nodes: nodes with edges to other communities
            bridges = [
                m for m in members
                if any(labels.get(nbr) != lbl for nbr in graph.neighbors(m))
            ]

            # Modularity contribution proxy: internal - expected
            total_degree = sum(graph.degree(m) for m in members)
            mod_contrib = max(0.0, int_density - (total_degree / (2 * max(graph.edge_count(), 1))) ** 2)

            communities.append(Community(
                community_id=new_id,
                members=members,
                community_type=CommunityType.UNKNOWN,
                modularity_contribution=round(mod_contrib, 4),
                internal_density=round(int_density, 4),
                bridge_nodes=bridges[:5],
            ))

        # Classify largest communities
        communities.sort(key=lambda c: len(c.members), reverse=True)
        for i, comm in enumerate(communities[:3]):
            if comm.internal_density > 0.7:
                comm.community_type = CommunityType.ECHO_CHAMBER
            elif comm.bridge_nodes:
                comm.community_type = CommunityType.BRIDGE_COMMUNITY
            else:
                comm.community_type = CommunityType.IDEOLOGICAL

        return communities


# ---------------------------------------------------------------------------
# 3. Influence Mapper (PageRank + Betweenness approximation)
# ---------------------------------------------------------------------------

class InfluenceMapper:
    """
    PageRank: power iteration, damping d=0.85, max_iter=100.
    Betweenness: BFS-based approximation (Brandes-inspired, sampled).
    """

    def __init__(self, damping: float = 0.85, max_iter: int = 100) -> None:
        self.damping = damping
        self.max_iter = max_iter

    def pagerank(self, graph: Graph) -> Dict[str, float]:
        """Compute PageRank for all nodes."""
        nodes = graph.node_ids
        n = len(nodes)
        if n == 0:
            return {}

        pr: Dict[str, float] = {nid: 1.0 / n for nid in nodes}
        for _ in range(self.max_iter):
            new_pr: Dict[str, float] = {}
            for nid in nodes:
                # Sum contributions from all nodes that link to nid
                incoming = sum(
                    pr[src] / max(graph.degree(src), 1)
                    for src in nodes
                    if nid in graph.neighbors(src)
                )
                new_pr[nid] = (1 - self.damping) / n + self.damping * incoming

            # Check convergence
            delta = sum(abs(new_pr[n] - pr[n]) for n in nodes)
            pr = new_pr
            if delta < 1e-6:
                break

        return pr

    def betweenness_centrality(self, graph: Graph, sample_fraction: float = 0.3) -> Dict[str, float]:
        """
        Approximate betweenness centrality via sampled BFS.
        Samples up to 30% of nodes as sources (min 10 sources).
        """
        nodes = graph.node_ids
        n = len(nodes)
        if n < 3:
            return {nid: 0.0 for nid in nodes}

        sample_size = max(10, int(n * sample_fraction))
        import random
        rng = random.Random(42)
        sources = rng.sample(nodes, min(sample_size, n))

        centrality: Dict[str, float] = {nid: 0.0 for nid in nodes}

        for s in sources:
            # BFS to find shortest path lengths and counts
            dist = {s: 0}
            sigma: Dict[str, float] = {nid: 0.0 for nid in nodes}
            sigma[s] = 1.0
            queue: deque = deque([s])
            stack: List[str] = []
            predecessors: Dict[str, List[str]] = defaultdict(list)

            while queue:
                v = queue.popleft()
                stack.append(v)
                for w in graph.neighbors(v):
                    if w not in dist:
                        dist[w] = dist[v] + 1
                        queue.append(w)
                    if dist.get(w) == dist[v] + 1:
                        sigma[w] += sigma[v]
                        predecessors[w].append(v)

            # Back-propagation
            delta: Dict[str, float] = {nid: 0.0 for nid in nodes}
            while stack:
                w = stack.pop()
                for v in predecessors[w]:
                    if sigma[w] > 0:
                        delta[v] += (sigma[v] / sigma[w]) * (1 + delta[w])
                if w != s:
                    centrality[w] += delta[w]

        # Normalize by sample fraction
        scale = (n / sample_size) / max((n - 1) * (n - 2), 1)
        return {nid: round(c * scale, 6) for nid, c in centrality.items()}

    def build_influence_map(self, graph: Graph) -> InfluenceMap:
        pr = self.pagerank(graph)
        bc = self.betweenness_centrality(graph)

        pr_ranked = sorted(pr.items(), key=lambda x: x[1], reverse=True)
        bc_ranked = sorted(bc.items(), key=lambda x: x[1], reverse=True)

        # Combined top influencers: average of PR and BC normalized ranks
        n = len(pr_ranked)
        pr_rank = {nid: i for i, (nid, _) in enumerate(pr_ranked)}
        bc_rank = {nid: i for i, (nid, _) in enumerate(bc_ranked)}

        combined = sorted(
            graph.node_ids,
            key=lambda nid: (pr_rank.get(nid, n) + bc_rank.get(nid, n)) / 2
        )
        top_influencers = combined[:10]

        # Bottlenecks: top betweenness nodes that are bridges
        bottlenecks = [nid for nid, _ in bc_ranked[:5] if bc.get(nid, 0) > 0]

        return InfluenceMap(
            pagerank_ranking=pr_ranked[:20],
            betweenness_ranking=bc_ranked[:20],
            top_influencers=top_influencers,
            information_flow_bottlenecks=bottlenecks,
        )


# ---------------------------------------------------------------------------
# 4. Cluster Evolution Tracker
# ---------------------------------------------------------------------------

@dataclass
class EvolutionStep:
    timestamp: int
    community_count: int
    avg_community_size: float
    echo_chamber_fraction: float    # fraction of communities that are echo chambers
    new_communities: int
    dissolved_communities: int


class ClusterEvolution:
    """
    Tracks how communities evolve across temporal snapshots.
    Detects fragmentation, merging, and echo chamber formation trends.
    """

    def __init__(self) -> None:
        self._history: List[Tuple[int, List[Community]]] = []

    def record_snapshot(self, timestamp: int, communities: List[Community]) -> None:
        self._history.append((timestamp, communities))

    def compute_evolution(self) -> List[EvolutionStep]:
        steps: List[EvolutionStep] = []
        prev_ids: Set[int] = set()

        for t, communities in self._history:
            curr_ids = {c.community_id for c in communities}
            new = len(curr_ids - prev_ids)
            dissolved = len(prev_ids - curr_ids)

            echo_frac = (
                sum(1 for c in communities if c.community_type == CommunityType.ECHO_CHAMBER) /
                max(len(communities), 1)
            )
            avg_size = statistics.mean(len(c.members) for c in communities) if communities else 0.0

            steps.append(EvolutionStep(
                timestamp=t,
                community_count=len(communities),
                avg_community_size=avg_size,
                echo_chamber_fraction=round(echo_frac, 3),
                new_communities=new,
                dissolved_communities=dissolved,
            ))
            prev_ids = curr_ids

        return steps


# ---------------------------------------------------------------------------
# 5. Social Network Analyzer (Master Orchestrator)
# ---------------------------------------------------------------------------

class SocialNetworkAnalyzer:
    """
    M-192 SNI — full social network intelligence orchestrator.
    Builds graph, runs topology analysis, community detection, influence mapping.
    """

    def __init__(self) -> None:
        self.topology_analyzer = NetworkTopology()
        self.community_detector = CommunityDetector()
        self.influence_mapper   = InfluenceMapper()

    def build_graph(
        self,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
    ) -> Graph:
        """
        Build graph from dicts.
        nodes: [{node_id, label, **attributes}]
        edges: [{source, target, weight=1.0, edge_type="undirected"}]
        """
        g = Graph()
        for n in nodes:
            g.add_node(NetworkNode(
                node_id=n["node_id"],
                label=n.get("label", n["node_id"]),
                attributes={k: v for k, v in n.items() if k not in ("node_id", "label")},
            ))
        for e in edges:
            g.add_edge(NetworkEdge(
                source=e["source"],
                target=e["target"],
                weight=float(e.get("weight", 1.0)),
                edge_type=e.get("edge_type", "undirected"),
            ))
        return g

    def analyze(
        self,
        network_name: str,
        nodes: List[Dict[str, Any]],
        edges: List[Dict[str, Any]],
    ) -> SNIResult:
        """Full SNI analysis pipeline."""
        graph = self.build_graph(nodes, edges)

        # Topology
        topology = self.topology_analyzer.analyze(graph)

        # Communities
        communities = self.community_detector.detect(graph)

        # Influence
        influence = self.influence_mapper.build_influence_map(graph)

        # Update node roles
        for nid, node in graph.nodes.items():
            node.degree = graph.degree(nid)
            pr_score = next((s for n, s in influence.pagerank_ranking if n == nid), 0.0)
            bc_score = next((s for n, s in influence.betweenness_ranking if n == nid), 0.0)
            node.pagerank = pr_score
            node.betweenness = bc_score
            if nid in topology.hub_nodes[:3]:
                node.role = NodeRole.HUB
            elif nid in influence.information_flow_bottlenecks:
                node.role = NodeRole.BRIDGE
            elif pr_score > 0.05:
                node.role = NodeRole.INFLUENCER
            elif node.degree == 0:
                node.role = NodeRole.ISOLATE

        # Echo chamber score
        echo_count = sum(1 for c in communities if c.community_type == CommunityType.ECHO_CHAMBER)
        echo_chamber_score = echo_count / max(len(communities), 1)

        # Polarization: stdev of community internal densities
        if len(communities) > 1:
            densities = [c.internal_density for c in communities]
            polarization = min(1.0, statistics.stdev(densities) * 3)
        else:
            polarization = 0.0

        # Key findings
        findings: List[str] = [
            f"Network: {topology.node_count} nodes, {topology.edge_count} edges, density={topology.density:.3f}",
            f"Communities: {len(communities)} detected, {echo_count} echo chambers",
            f"Top influencers: {', '.join(influence.top_influencers[:5])}",
            f"Vulnerability: {topology.vulnerability.value}",
            f"Echo chamber score: {echo_chamber_score:.0%} | Polarization: {polarization:.0%}",
        ]

        # Cross-module outputs
        znie_boost = min(0.4, (echo_chamber_score * 0.3 + polarization * 0.1))
        esa_mod = 0.90 if echo_chamber_score > 0.5 else 1.0
        politigon = min(10.0, polarization * 10)

        return SNIResult(
            network_name=network_name,
            topology=topology,
            communities=communities,
            influence_map=influence,
            echo_chamber_score=round(echo_chamber_score, 3),
            polarization_index=round(polarization, 3),
            key_findings=findings,
            znie_entropy_boost=round(znie_boost, 3),
            esa_deception_modifier=esa_mod,
            politigon_composite=round(politigon, 2),
        )


def create_social_network_analyzer() -> SocialNetworkAnalyzer:
    return SocialNetworkAnalyzer()
