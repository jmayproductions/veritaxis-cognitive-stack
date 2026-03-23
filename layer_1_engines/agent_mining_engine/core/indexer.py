"""
Intelligence Indexer — builds a searchable index of extracted entities and agents.
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from ..models import AgentSpec, ExtractedEntity


class IntelligenceIndexer:
    """Maintain a searchable index of entities and agents."""

    def __init__(self) -> None:
        self._entity_index: List[Dict[str, Any]] = []
        self._agent_index: List[Dict[str, Any]] = []

    def index_entities(self, entities: List[ExtractedEntity]) -> None:
        for e in entities:
            self._entity_index.append(
                {
                    "entity_id": e.entity_id,
                    "entity_type": e.entity_type.value,
                    "keywords": e.keywords,
                    "confidence": e.confidence,
                    "source_chunk_id": e.source_chunk_id,
                    "excerpt_preview": e.raw_excerpt[:100],
                }
            )

    def index_agents(self, agents: List[AgentSpec]) -> None:
        for a in agents:
            self._agent_index.append(
                {
                    "agent_name": a.agent_name,
                    "domain": a.domain,
                    "confidence": a.confidence,
                    "inputs": a.inputs,
                    "output_type": a.output_type,
                    "rule_count": len(a.rules),
                    "source_entities": a.source_entities,
                }
            )

    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        q = query.lower()
        results = []
        for entry in self._agent_index:
            score = self._score(entry, q)
            if score > 0:
                results.append({"type": "agent", "score": score, **entry})
        for entry in self._entity_index:
            score = self._score(entry, q)
            if score > 0:
                results.append({"type": "entity", "score": score, **entry})
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def _score(self, entry: Dict[str, Any], query: str) -> float:
        score = 0.0
        for value in entry.values():
            text = " ".join(value) if isinstance(value, list) else str(value)
            if query in text.lower():
                score += 1.0
        return score

    def get_stats(self) -> Dict[str, Any]:
        type_counts = Counter(e["entity_type"] for e in self._entity_index)
        domain_counts = Counter(a["domain"] for a in self._agent_index)
        return {
            "total_entities": len(self._entity_index),
            "total_agents": len(self._agent_index),
            **{f"entity_{k}": v for k, v in type_counts.items()},
            **{f"domain_{k}": v for k, v in domain_counts.items()},
        }

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entities": self._entity_index,
            "agents": self._agent_index,
            "stats": self.get_stats(),
        }
