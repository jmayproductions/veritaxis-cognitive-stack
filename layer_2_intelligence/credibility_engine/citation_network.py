"""
Citation Network
================

Analyses citation patterns: who cites whom, circular citations,
and trust propagation through the source network.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger("veritaxis.credibility.citations")

try:
    import networkx as nx
    NX_AVAILABLE = True
except ImportError:
    NX_AVAILABLE = False


@dataclass
class Citation:
    """A citation link: source A cites source B."""
    citing_source: str
    cited_source: str
    url: str = ""
    context: str = ""
    timestamp: str = ""


class CitationNetwork:
    """
    Builds and analyse a source-to-source citation graph.
    Computes citation trust via PageRank.
    """

    def __init__(self):
        self._graph: Optional[Any] = None
        self._citations: List[Citation] = []

        if NX_AVAILABLE:
            self._graph = nx.DiGraph()
            logger.info("CitationNetwork initialised (networkx)")
        else:
            logger.warning("networkx unavailable — citation network disabled")

    def add_citation(self, citation: Citation) -> None:
        self._citations.append(citation)
        if self._graph is not None:
            self._graph.add_edge(
                citation.citing_source,
                citation.cited_source,
                url=citation.url,
                context=citation.context[:200],
            )

    def add_citations_bulk(self, citations: List[Citation]) -> int:
        for c in citations:
            self.add_citation(c)
        return len(citations)

    def citation_trust_scores(self) -> Dict[str, float]:
        """
        Compute PageRank-based trust scores.
        Higher score = more cited by trusted sources.
        """
        if self._graph is None or self._graph.number_of_nodes() == 0:
            return {}
        try:
            pr = nx.pagerank(self._graph, alpha=0.85)
            # Normalise to 0–1
            max_pr = max(pr.values()) if pr else 1.0
            return {k: v / max_pr for k, v in pr.items()}
        except Exception as exc:
            logger.error(f"PageRank failed: {exc}")
            return {}

    def circular_citation_clusters(self) -> List[List[str]]:
        """Detect circular citation rings (potential coordinated inauthenticity)."""
        if self._graph is None:
            return []
        try:
            cycles = list(nx.simple_cycles(self._graph))
            return [c for c in cycles if len(c) >= 2]
        except Exception:
            return []

    def get_source_citations(self, source_name: str) -> Dict[str, Any]:
        if self._graph is None:
            return {"cited_by": [], "cites": []}
        cited_by = list(self._graph.predecessors(source_name)) if source_name in self._graph else []
        cites = list(self._graph.successors(source_name)) if source_name in self._graph else []
        return {"cited_by": cited_by, "cites": cites}
