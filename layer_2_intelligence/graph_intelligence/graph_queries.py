"""
Graph Queries
=============

High-level query interface over the knowledge graph
(Neo4j or NetworkX fallback).

Supports:
- Actor → Narrative linkage
- Narrative amplification paths
- Entity neighbourhood expansion
- Shortest-path between actors
"""

import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger("veritaxis.graph.queries")

try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False

try:
    import networkx as nx
    NX_AVAILABLE = True
except ImportError:
    NX_AVAILABLE = False


class GraphQueries:
    """
    Query facade over the knowledge graph.
    Works with both Neo4j and NetworkX backends.
    """

    def __init__(self, graph_writer=None):
        self._writer = graph_writer
        self._driver = getattr(graph_writer, "_driver", None) if graph_writer else None
        self._graph = getattr(graph_writer, "_graph", None) if graph_writer else None
        logger.info(f"GraphQueries initialised (backend={self.backend})")

    @property
    def backend(self) -> str:
        if self._driver:
            return "neo4j"
        if self._graph is not None:
            return "networkx"
        return "none"

    # ------------------------------------------------------------------
    # Actor queries
    # ------------------------------------------------------------------

    def actors_promoting_narrative(self, narrative_topic: str) -> List[Dict[str, Any]]:
        """
        MATCH (a:Actor)-[:PROMOTES|AMPLIFIES]->(n:Narrative)
        WHERE n.topic = $topic
        RETURN a
        """
        if self._driver:
            return self._neo4j_query(
                """
                MATCH (a:Entity)-[:PROMOTES|AMPLIFIES]->(n:Entity)
                WHERE toLower(n.name) CONTAINS toLower($topic)
                RETURN a.canonical_id AS id, a.name AS name, a.type AS type
                """,
                {"topic": narrative_topic},
            )
        return self._nx_actors_by_relation(narrative_topic, {"PROMOTES", "AMPLIFIES"})

    def narrative_amplification_chain(self, narrative_topic: str) -> List[Dict[str, Any]]:
        """Full amplification chain for a narrative."""
        if self._driver:
            return self._neo4j_query(
                """
                MATCH path = (a:Entity)-[:AMPLIFIES*1..5]->(n:Entity)
                WHERE toLower(n.name) CONTAINS toLower($topic)
                RETURN [node IN nodes(path) | {id: node.canonical_id, name: node.name}] AS chain
                """,
                {"topic": narrative_topic},
            )
        return self._nx_chain(narrative_topic, "AMPLIFIES")

    def entity_neighbourhood(self, entity_id: str, depth: int = 2) -> Dict[str, Any]:
        """Return the subgraph around an entity."""
        if self._driver:
            rows = self._neo4j_query(
                """
                MATCH (e:Entity {canonical_id: $eid})-[r*1..$depth]-(n:Entity)
                RETURN DISTINCT n.canonical_id AS id, n.name AS name, n.type AS type,
                       type(last(r)) AS relation
                """,
                {"eid": entity_id, "depth": depth},
            )
            return {"center": entity_id, "neighbours": rows}

        if self._graph is not None and entity_id in self._graph:
            from networkx import ego_graph
            sub = ego_graph(self._graph, entity_id, radius=depth)
            nodes = [
                {"id": n, **self._graph.nodes[n]}
                for n in sub.nodes
            ]
            edges = [
                {"source": u, "target": v, **d}
                for u, v, d in sub.edges(data=True)
            ]
            return {"center": entity_id, "nodes": nodes, "edges": edges}

        return {"center": entity_id, "neighbours": []}

    def shortest_path(self, entity_a: str, entity_b: str) -> List[str]:
        """Shortest path between two entities."""
        if self._graph is not None:
            try:
                return nx.shortest_path(self._graph, entity_a, entity_b)
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                return []
        return []

    def get_all_entities(self, entity_type: Optional[str] = None) -> List[Dict[str, Any]]:
        if self._driver:
            if entity_type:
                return self._neo4j_query(
                    "MATCH (e:Entity) WHERE e.type = $t RETURN e.canonical_id AS id, e.name AS name, e.type AS type",
                    {"t": entity_type},
                )
            return self._neo4j_query(
                "MATCH (e:Entity) RETURN e.canonical_id AS id, e.name AS name, e.type AS type",
                {},
            )

        if self._graph is not None:
            nodes = []
            for n, data in self._graph.nodes(data=True):
                if entity_type and data.get("type") != entity_type:
                    continue
                nodes.append({"id": n, "name": data.get("name", n), "type": data.get("type", "UNKNOWN")})
            return nodes
        return []

    def get_all_relations(self) -> List[Dict[str, Any]]:
        if self._graph is not None:
            return [
                {"source": u, "target": v, "relation": d.get("relation", ""), "confidence": d.get("confidence", 0)}
                for u, v, d in self._graph.edges(data=True)
            ]
        return []

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _neo4j_query(self, cypher: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        try:
            with self._driver.session() as session:
                result = session.run(cypher, **params)
                return [dict(record) for record in result]
        except Exception as exc:
            logger.error(f"Neo4j query error: {exc}")
            return []

    def _nx_actors_by_relation(
        self, topic: str, rel_types: set
    ) -> List[Dict[str, Any]]:
        if self._graph is None:
            return []
        results = []
        topic_lower = topic.lower()
        for u, v, d in self._graph.edges(data=True):
            if d.get("relation") in rel_types:
                tgt_name = self._graph.nodes[v].get("name", "").lower()
                if topic_lower in tgt_name:
                    results.append({
                        "id": u,
                        "name": self._graph.nodes[u].get("name", u),
                        "type": self._graph.nodes[u].get("type", "UNKNOWN"),
                    })
        return results

    def _nx_chain(self, topic: str, rel_type: str) -> List[Dict[str, Any]]:
        if self._graph is None:
            return []
        # Find target nodes matching topic
        targets = [
            n for n, d in self._graph.nodes(data=True)
            if topic.lower() in d.get("name", "").lower()
        ]
        chains = []
        for t in targets:
            for pred in self._graph.predecessors(t):
                edge = self._graph.edges[pred, t]
                if edge.get("relation") == rel_type:
                    chains.append({
                        "source": pred,
                        "target": t,
                        "source_name": self._graph.nodes[pred].get("name", pred),
                        "target_name": self._graph.nodes[t].get("name", t),
                    })
        return chains
