"""
Narrative Tracker
=================

Persists discovered narratives over time so the system can measure:
- velocity (growth rate)
- sentiment drift
- actor linkage evolution
- contradictions between narratives
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta
from dataclasses import dataclass, field, asdict
import json

logger = logging.getLogger("veritaxis.narrative.tracker")

from core.narrative_discovery.narrative_classifier import NarrativeClassification, NarrativeFrame


@dataclass
class TrackedNarrative:
    """A narrative tracked across time."""
    narrative_id: str
    label: str
    primary_frame: str
    confidence: float
    keywords: List[str]
    actors: List[str]
    first_seen: datetime
    last_updated: datetime
    document_count: int = 0
    velocity_per_hour: float = 0.0
    sentiment_trend: float = 0.0       # -1 to +1
    contradicts: List[str] = field(default_factory=list)  # narrative_ids
    promoting_sources: List[str] = field(default_factory=list)
    snapshots: List[Dict[str, Any]] = field(default_factory=list)


class NarrativeTracker:
    """
    Maintains a registry of active narratives and their evolution.
    """

    def __init__(self):
        self._narratives: Dict[str, TrackedNarrative] = {}
        self._archive: List[TrackedNarrative] = []
        logger.info("NarrativeTracker initialised")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def update(
        self,
        classification: NarrativeClassification,
        source_names: Optional[List[str]] = None,
        doc_count: int = 1,
    ) -> TrackedNarrative:
        """
        Upsert a narrative from a classification result.
        If a matching narrative exists (same frame + overlapping keywords),
        update it; otherwise create new.
        """
        existing = self._find_matching(classification)
        now = datetime.now(timezone.utc)

        if existing:
            existing.document_count += doc_count
            existing.last_updated = now
            existing.confidence = max(existing.confidence, classification.confidence)
            # Merge keywords
            for kw in classification.keywords:
                if kw not in existing.keywords:
                    existing.keywords.append(kw)
            # Merge sources
            for src in (source_names or []):
                if src not in existing.promoting_sources:
                    existing.promoting_sources.append(src)
            # Snapshot
            existing.snapshots.append({
                "time": now.isoformat(),
                "doc_count": existing.document_count,
                "confidence": existing.confidence,
            })
            self._update_velocity(existing)
            return existing

        # New narrative
        nid = f"narr-{classification.cluster_topic_id}-{now.strftime('%Y%m%d%H%M%S')}"
        narrative = TrackedNarrative(
            narrative_id=nid,
            label=classification.label,
            primary_frame=classification.primary_frame.value if isinstance(classification.primary_frame, NarrativeFrame) else str(classification.primary_frame),
            confidence=classification.confidence,
            keywords=list(classification.keywords),
            actors=list(classification.actors),
            first_seen=now,
            last_updated=now,
            document_count=doc_count,
            promoting_sources=list(source_names or []),
            snapshots=[{"time": now.isoformat(), "doc_count": doc_count, "confidence": classification.confidence}],
        )
        self._narratives[nid] = narrative
        logger.info(f"New narrative tracked: {nid} — {narrative.label}")
        return narrative

    def get_active(self, max_age_hours: int = 72) -> List[TrackedNarrative]:
        """Return narratives updated within the last N hours."""
        cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
        return [
            n for n in self._narratives.values()
            if n.last_updated >= cutoff
        ]

    def get_top_velocity(self, top_n: int = 10) -> List[TrackedNarrative]:
        """Return narratives sorted by velocity (fastest-growing first)."""
        active = self.get_active()
        return sorted(active, key=lambda n: n.velocity_per_hour, reverse=True)[:top_n]

    def get_narrative(self, narrative_id: str) -> Optional[TrackedNarrative]:
        return self._narratives.get(narrative_id)

    def get_all(self) -> List[TrackedNarrative]:
        return list(self._narratives.values())

    def mark_contradiction(self, narr_a_id: str, narr_b_id: str) -> None:
        a = self._narratives.get(narr_a_id)
        b = self._narratives.get(narr_b_id)
        if a and narr_b_id not in a.contradicts:
            a.contradicts.append(narr_b_id)
        if b and narr_a_id not in b.contradicts:
            b.contradicts.append(narr_a_id)

    def export_json(self) -> str:
        return json.dumps([asdict(n) for n in self._narratives.values()], default=str, indent=2)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _find_matching(self, classification: NarrativeClassification) -> Optional[TrackedNarrative]:
        """Find an existing narrative with the same frame and significant keyword overlap."""
        target_frame = classification.primary_frame.value if isinstance(classification.primary_frame, NarrativeFrame) else str(classification.primary_frame)
        target_kw = set(classification.keywords)

        for n in self._narratives.values():
            if n.primary_frame != target_frame:
                continue
            overlap = target_kw & set(n.keywords)
            if len(overlap) >= max(2, len(target_kw) * 0.3):
                return n
        return None

    def _update_velocity(self, narrative: TrackedNarrative) -> None:
        if len(narrative.snapshots) < 2:
            narrative.velocity_per_hour = 0.0
            return
        first = narrative.snapshots[0]
        last = narrative.snapshots[-1]
        try:
            t0 = datetime.fromisoformat(first["time"])
            t1 = datetime.fromisoformat(last["time"])
            hours = max((t1 - t0).total_seconds() / 3600, 0.01)
            narrative.velocity_per_hour = narrative.document_count / hours
        except Exception:
            narrative.velocity_per_hour = 0.0
