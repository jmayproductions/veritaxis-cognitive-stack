"""
Graph Writer
=============

Writes resolved entities and extracted relations into Neo4j
(or an in-memory NetworkX fallback when Neo4j is unavailable).
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

logger = logging.getLogger("veritaxis.graph.writer")

try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False
    logger.warning("neo4j driver not installed — using in-memory graph")

try:
    import networkx as nx
    NX_AVAILABLE = True
except ImportError:
    NX_AVAILABLE = False
    logger.warning("networkx not installed — graph fallback unavailable")

from core.graph_intelligence.entity_resolver import ResolvedEntity
from core.graph_intelligence.relation_extractor import ExtractedRelation, RelationType


class GraphWriter:
    """
    Writes entity/relation data to Neo4j.
    Falls back to NetworkX in-memory graph.
    """

    def __init__(
        self,
        neo4j_uri: Optional[str] = None,
        neo4j_user: Optional[str] = None,
        neo4j_password: Optional[str] = None,
    ):
        self._driver: Optional[Any] = None
        self._graph: Optional[Any] = None   # NetworkX fallback
        self._stats = {"nodes_written": 0, "relations_written": 0}

        if neo4j_uri and NEO4J_AVAILABLE:
            try:
                self._driver = GraphDatabase.driver(
                    neo4j_uri,
                    auth=(neo4j_user or "neo4j", neo4j_password or ""),
                )
                self._driver.verify_connectivity()
                logger.info(f"Neo4j connected: {neo4j_uri}")
            except Exception as exc:
                logger.warning(f"Neo4j connection failed: {exc}")
                self._driver = None

        if not self._driver and NX_AVAILABLE:
            self._graph = nx.DiGraph()
            logger.info("Using in-memory NetworkX graph")

    @property
    def backend(self) -> str:
        if self._driver:
            return "neo4j"
        if self._graph is not None:
            return "networkx"
        return "none"

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    def write_entities(self, entities: List[ResolvedEntity]) -> int:
        count = 0
        for ent in entities:
            if self._driver:
                self._write_entity_neo4j(ent)
            elif self._graph is not None:
                self._write_entity_nx(ent)
            count += 1
        self._stats["nodes_written"] += count
        return count

    def write_relations(self, relations: List[ExtractedRelation]) -> int:
        count = 0
        for rel in relations:
            if self._driver:
                self._write_relation_neo4j(rel)
            elif self._graph is not None:
                self._write_relation_nx(rel)
            count += 1
        self._stats["relations_written"] += count
        return count

    def get_stats(self) -> Dict[str, Any]:
        stats = dict(self._stats)
        stats["backend"] = self.backend
        if self._graph is not None:
            stats["nx_nodes"] = self._graph.number_of_nodes()
            stats["nx_edges"] = self._graph.number_of_edges()
        return stats

    def close(self) -> None:
        if self._driver:
            self._driver.close()

    # ------------------------------------------------------------------
    # Neo4j writes
    # ------------------------------------------------------------------

    def _write_entity_neo4j(self, ent: ResolvedEntity) -> None:
        query = """
        MERGE (e:Entity {canonical_id: $cid})
        SET e.name = $name,
            e.type = $etype,
            e.aliases = $aliases,
            e.mention_count = $mentions,
            e.updated_at = $now
        """
        with self._driver.session() as session:
            session.run(
                query,
                cid=ent.canonical_id,
                name=ent.canonical_name,
                etype=ent.entity_type.value,
                aliases=ent.aliases,
                mentions=ent.mention_count,
                now=datetime.now(timezone.utc).isoformat(),
            )

    def _write_relation_neo4j(self, rel: ExtractedRelation) -> None:
        query = f"""
        MATCH (a:Entity {{canonical_id: $src}})
        MATCH (b:Entity {{canonical_id: $tgt}})
        MERGE (a)-[r:{rel.relation_type.value}]->(b)
        SET r.confidence = $conf,
            r.evidence = $evidence,
            r.doc_id = $doc_id,
            r.updated_at = $now
        """
        with self._driver.session() as session:
            session.run(
                query,
                src=rel.source_entity_id,
                tgt=rel.target_entity_id,
                conf=rel.confidence,
                evidence=rel.evidence_text[:500],
                doc_id=rel.source_doc_id,
                now=datetime.now(timezone.utc).isoformat(),
            )

    # ------------------------------------------------------------------
    # NetworkX fallback
    # ------------------------------------------------------------------

    def _write_entity_nx(self, ent: ResolvedEntity) -> None:
        self._graph.add_node(
            ent.canonical_id,
            name=ent.canonical_name,
            type=ent.entity_type.value,
            aliases=ent.aliases,
            mention_count=ent.mention_count,
        )

    def _write_relation_nx(self, rel: ExtractedRelation) -> None:
        self._graph.add_edge(
            rel.source_entity_id,
            rel.target_entity_id,
            relation=rel.relation_type.value,
            confidence=rel.confidence,
            evidence=rel.evidence_text[:500],
            doc_id=rel.source_doc_id,
        )
