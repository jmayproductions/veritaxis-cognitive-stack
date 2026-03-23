"""
Event Graph Writer
==================

Writes canonical events into the knowledge graph,
linking them to actors and locations.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

logger = logging.getLogger("veritaxis.events.graph_writer")

from core.event_intelligence.event_deduplicator import CanonicalEvent

try:
    from core.graph_intelligence.graph_writer import GraphWriter
    from core.graph_intelligence.entity_resolver import ResolvedEntity
    from core.graph_intelligence.entity_extractor import EntityType
    GRAPH_AVAILABLE = True
except ImportError:
    GRAPH_AVAILABLE = False
    logger.warning("Graph intelligence module not available")


class EventGraphWriter:
    """
    Writes events and their actor/location links to the knowledge graph.
    """

    def __init__(self, graph_writer: Optional[Any] = None):
        self._writer = graph_writer
        self._written: int = 0
        logger.info("EventGraphWriter initialised")

    def write_events(self, events: List[CanonicalEvent]) -> int:
        """Write events to the graph, creating nodes and edges."""
        if not self._writer:
            logger.warning("No graph writer — events not persisted to graph")
            return 0

        count = 0
        for event in events:
            self._write_event_node(event)
            self._write_event_edges(event)
            count += 1
        self._written += count
        logger.info(f"Wrote {count} events to graph (total: {self._written})")
        return count

    def get_stats(self) -> Dict[str, Any]:
        return {"events_written": self._written, "graph_available": self._writer is not None}

    # ------------------------------------------------------------------

    def _write_event_node(self, event: CanonicalEvent) -> None:
        if not GRAPH_AVAILABLE or not self._writer:
            return

        entity = ResolvedEntity(
            canonical_id=event.canonical_id,
            canonical_name=event.description[:100],
            entity_type=EntityType.EVENT,
            aliases=[],
            mention_count=event.source_count,
            source_doc_ids=event.raw_event_ids,
            metadata={
                "event_type": event.event_type,
                "location": event.location,
                "date": event.date.isoformat() if event.date else "",
                "sources": event.sources,
                "confidence": event.confidence,
            },
        )
        self._writer.write_entities([entity])

    def _write_event_edges(self, event: CanonicalEvent) -> None:
        if not GRAPH_AVAILABLE or not self._writer:
            return

        from core.graph_intelligence.relation_extractor import ExtractedRelation, RelationType

        for actor in event.actors:
            # Actor → INVOLVED_IN → Event
            # We use MENTIONED_WITH as a general relation
            rel = ExtractedRelation(
                source_entity_id=f"actor-{self._safe_id(actor)}",
                target_entity_id=event.canonical_id,
                relation_type=RelationType.MENTIONED_WITH,
                confidence=event.confidence,
                evidence_text=event.description[:300],
                metadata={"event_type": event.event_type},
            )
            self._writer.write_relations([rel])

    @staticmethod
    def _safe_id(text: str) -> str:
        return "".join(c if c.isalnum() else "_" for c in text.lower())[:50]
