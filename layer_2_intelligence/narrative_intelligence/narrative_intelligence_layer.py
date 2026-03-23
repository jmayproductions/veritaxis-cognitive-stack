"""
Narrative Intelligence Layer (NIL)

Extracts narrative structure from raw evidence and timelines:
- Narrative beats (inciting_incident, escalation, climax, resolution, denouement)
- Arc mapping (conflict, romance, redemption, tragedy, investigation arcs)
- Turning points (causal_reorientation, emotional_inflection, revelation, crisis)
- Tension curve (time-series 0.0–1.0)
- Scene segmentation
- Emotional state maps per entity

Produces nil_data consumed by EquilibriumNarrativeSynthesizer.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class NarrativeBeat:
    beat_id: str
    beat_type: str          # inciting_incident | escalation | climax | resolution | denouement | complication
    timestamp: float
    description: str
    confidence: float       # 0–1
    sentiment: float        # -1 (negative) to +1 (positive)
    evidence_refs: List[str] = field(default_factory=list)
    entity_refs: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "beat_id": self.beat_id,
            "beat_type": self.beat_type,
            "timestamp": self.timestamp,
            "description": self.description,
            "confidence": self.confidence,
            "sentiment": self.sentiment,
            "evidence_refs": self.evidence_refs,
            "entity_refs": self.entity_refs,
        }


@dataclass
class NarrativeArc:
    arc_id: str
    arc_type: str           # conflict | investigation | redemption | tragedy | alliance | betrayal
    start_time: float
    end_time: float
    beats: List[str]        # beat IDs
    entities_involved: List[str] = field(default_factory=list)
    arc_tension: float = 0.5
    resolution_status: str = "unresolved"   # unresolved | partial | resolved

    def to_dict(self) -> dict:
        return {
            "arc_id": self.arc_id,
            "arc_type": self.arc_type,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "beats": self.beats,
            "entities_involved": self.entities_involved,
            "arc_tension": self.arc_tension,
            "resolution_status": self.resolution_status,
        }


@dataclass
class TurningPoint:
    tp_id: str
    tp_type: str        # causal_reorientation | emotional_inflection | revelation | crisis | resolution
    timestamp: float
    impact: float       # 0–1, narrative impact magnitude
    description: str
    before_state: str = ""
    after_state: str = ""
    entities_affected: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "tp_id": self.tp_id,
            "tp_type": self.tp_type,
            "timestamp": self.timestamp,
            "impact": self.impact,
            "description": self.description,
            "before_state": self.before_state,
            "after_state": self.after_state,
            "entities_affected": self.entities_affected,
        }


@dataclass
class NarrativeScene:
    scene_id: str
    scene_type: str         # confrontation | revelation | negotiation | escape | betrayal | alliance | neutral
    start_time: float
    end_time: float
    entities_present: List[str] = field(default_factory=list)
    dominant_emotion: str = "neutral"
    tension_level: float = 0.5

    def to_dict(self) -> dict:
        return {
            "scene_id": self.scene_id,
            "scene_type": self.scene_type,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "entities_present": self.entities_present,
            "dominant_emotion": self.dominant_emotion,
            "tension_level": self.tension_level,
        }


@dataclass
class EmotionalStatePoint:
    timestamp: float
    state: str              # neutral | anxious | aggressive | fearful | triumphant | defeated | cautious | defiant
    valence: float          # -1 to +1
    arousal: float          # 0 to 1

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "state": self.state,
            "valence": self.valence,
            "arousal": self.arousal,
        }


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class NarrativeIntelligenceLayer:
    """
    Extracts narrative structure from evidence fabric, timeline, and KG data.

    Produces nil_data with:
    - narrative_beats: classified events with sentiment
    - arc_map: detected narrative arcs and their structure
    - turning_points: high-impact inflection moments
    - tension_curve: time-series tension values
    - scenes: segmented scene boundaries
    - emotional_state_map: per-entity emotional trajectories
    """

    BEAT_TYPES = [
        "inciting_incident",
        "escalation",
        "climax",
        "resolution",
        "denouement",
        "complication",
    ]

    ARC_TYPES = [
        "conflict",
        "investigation",
        "redemption",
        "tragedy",
        "alliance",
        "betrayal",
    ]

    TURNING_POINT_TYPES = [
        "causal_reorientation",
        "emotional_inflection",
        "revelation",
        "crisis",
        "resolution",
    ]

    SCENE_TYPES = [
        "confrontation",
        "revelation",
        "negotiation",
        "escape",
        "betrayal",
        "alliance",
        "neutral",
    ]

    EMOTIONAL_STATES = [
        "neutral",
        "anxious",
        "aggressive",
        "fearful",
        "triumphant",
        "defeated",
        "cautious",
        "defiant",
    ]

    # Sentiment keywords for beat classification
    _NEGATIVE_KEYWORDS = {
        "attack", "assault", "threaten", "confront", "destroy", "escape",
        "flee", "betray", "deceive", "lie", "deny", "kill", "harm",
        "aggressive", "hostile", "conflict", "fight", "argue",
    }
    _POSITIVE_KEYWORDS = {
        "cooperate", "agree", "resolve", "peace", "alliance", "help",
        "support", "confirm", "reveal", "discover", "achieve", "success",
    }

    def __init__(self, investigation_path: str):
        self.investigation_path = Path(investigation_path)
        self.nil_dir = self.investigation_path / "nil"
        self.nil_dir.mkdir(parents=True, exist_ok=True)

        self.beats: List[NarrativeBeat] = []
        self.arcs: List[NarrativeArc] = []
        self.turning_points: List[TurningPoint] = []
        self.tension_curve: List[float] = []
        self.scenes: List[NarrativeScene] = []
        self.emotional_state_map: Dict[str, List[EmotionalStatePoint]] = {}

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def process_investigation(
        self,
        evidence_fabric: dict,
        timeline_data: dict,
        kg_data: dict,
    ) -> dict:
        """
        Full NIL pipeline. Returns nil_data dict.

        Args:
            evidence_fabric: multimodal evidence slots + bundles
            timeline_data: ordered event timeline
            kg_data: knowledge graph with entities and relations

        Returns:
            nil_data dict with keys:
                narrative_beats, arc_map, turning_points,
                tension_curve, scenes, emotional_state_map
        """
        entities = self._extract_entities(kg_data, evidence_fabric)
        events = self._extract_events(timeline_data, evidence_fabric)

        # Stage 1: beat extraction
        self.beats = self._extract_beats(events, entities)

        # Stage 2: turning point detection
        self.turning_points = self._detect_turning_points(self.beats, events)

        # Stage 3: scene segmentation
        self.scenes = self._segment_scenes(events, self.beats, entities)

        # Stage 4: arc mapping
        self.arcs = self._map_arcs(self.beats, self.turning_points, entities)

        # Stage 5: tension curve
        self.tension_curve = self._compute_tension_curve(self.beats, self.turning_points)

        # Stage 6: emotional state map
        self.emotional_state_map = self._build_emotional_state_map(entities, events, self.beats)

        nil_data = self._build_nil_data()
        self._write_output(nil_data)
        return nil_data

    # ------------------------------------------------------------------
    # Internal stages
    # ------------------------------------------------------------------

    def _extract_entities(self, kg_data: dict, evidence_fabric: dict) -> List[str]:
        entities = set()
        if kg_data:
            for e in kg_data.get("entities", []):
                if isinstance(e, dict):
                    entities.add(e.get("id", e.get("name", "")))
                elif isinstance(e, str):
                    entities.add(e)
            for r in kg_data.get("relations", []):
                if isinstance(r, dict):
                    entities.add(r.get("source", ""))
                    entities.add(r.get("target", ""))
        if evidence_fabric:
            for slot in evidence_fabric.get("slots", []):
                meta = slot.get("metadata", {})
                entity = meta.get("entity", meta.get("actor", ""))
                if entity:
                    entities.add(entity)
        return sorted(e for e in entities if e)

    def _extract_events(self, timeline_data: dict, evidence_fabric: dict) -> List[dict]:
        events = []
        if timeline_data:
            for e in timeline_data.get("events", []):
                events.append(e)
        if evidence_fabric:
            for slot in evidence_fabric.get("slots", []):
                if not any(e.get("id") == slot.get("slot_id") for e in events):
                    events.append({
                        "id": slot.get("slot_id", ""),
                        "timestamp": slot.get("timestamp", 0.0),
                        "description": slot.get("metadata", {}).get("detected", ""),
                        "confidence": slot.get("confidence", 0.5),
                        "modality": slot.get("modality", "unknown"),
                    })
        events.sort(key=lambda e: e.get("timestamp", 0.0))
        return events

    def _classify_beat_type(self, idx: int, total: int, description: str) -> str:
        """Classify beat type by position in timeline and description keywords."""
        desc_lower = description.lower()
        ratio = idx / max(total - 1, 1)

        # Keyword-driven classification
        if any(w in desc_lower for w in ("enter", "begin", "start", "first", "initial")):
            return "inciting_incident"
        if any(w in desc_lower for w in ("escalat", "intensif", "aggress", "conflict")):
            return "escalation"
        if any(w in desc_lower for w in ("peak", "climax", "maximum", "worst", "critical")):
            return "climax"
        if any(w in desc_lower for w in ("resolv", "end", "final", "conclud", "settl")):
            return "resolution"
        if any(w in desc_lower for w in ("reveal", "disclose", "discover", "expos")):
            return "complication"

        # Position-based fallback
        if ratio < 0.15:
            return "inciting_incident"
        if ratio < 0.40:
            return "escalation"
        if ratio < 0.65:
            return "climax"
        if ratio < 0.85:
            return "resolution"
        return "denouement"

    def _compute_sentiment(self, description: str) -> float:
        desc_lower = description.lower()
        neg = sum(1 for w in self._NEGATIVE_KEYWORDS if w in desc_lower)
        pos = sum(1 for w in self._POSITIVE_KEYWORDS if w in desc_lower)
        total = neg + pos
        if total == 0:
            return 0.0
        return round((pos - neg) / total, 3)

    def _extract_beats(self, events: List[dict], entities: List[str]) -> List[NarrativeBeat]:
        beats = []
        total = len(events)
        for idx, event in enumerate(events):
            desc = event.get("description", event.get("event_type", ""))
            beat_type = self._classify_beat_type(idx, total, desc)
            sentiment = self._compute_sentiment(desc)
            entity_refs = [
                e for e in entities
                if e.lower() in desc.lower()
            ]
            beats.append(NarrativeBeat(
                beat_id=f"nb_{idx:03d}",
                beat_type=beat_type,
                timestamp=float(event.get("timestamp", 0.0)),
                description=desc or f"Event at t={event.get('timestamp', 0)}",
                confidence=float(event.get("confidence", 0.7)),
                sentiment=sentiment,
                evidence_refs=[event.get("id", "")] if event.get("id") else [],
                entity_refs=entity_refs,
            ))
        return beats

    def _detect_turning_points(
        self, beats: List[NarrativeBeat], events: List[dict]
    ) -> List[TurningPoint]:
        tps = []
        for i, beat in enumerate(beats):
            impact = 0.0
            tp_type = None

            # Climax → always a turning point
            if beat.beat_type == "climax":
                tp_type = "crisis"
                impact = 0.85 + beat.confidence * 0.1

            # Large sentiment shift
            if i > 0:
                prev = beats[i - 1]
                delta = abs(beat.sentiment - prev.sentiment)
                if delta >= 0.5:
                    tp_type = tp_type or "emotional_inflection"
                    impact = max(impact, min(1.0, delta + 0.3))

            # Complication beats
            if beat.beat_type == "complication" and not tp_type:
                tp_type = "revelation"
                impact = beat.confidence * 0.9

            if tp_type and impact >= 0.5:
                tps.append(TurningPoint(
                    tp_id=f"tp_{len(tps):03d}",
                    tp_type=tp_type,
                    timestamp=beat.timestamp,
                    impact=round(min(impact, 1.0), 3),
                    description=f"{tp_type.replace('_', ' ').title()}: {beat.description}",
                    entities_affected=beat.entity_refs,
                ))
        return tps

    def _segment_scenes(
        self,
        events: List[dict],
        beats: List[NarrativeBeat],
        entities: List[str],
    ) -> List[NarrativeScene]:
        if not events:
            return []
        scenes = []
        # Simple segmentation: group beats into scenes by beat_type clusters
        beat_groups: List[List[NarrativeBeat]] = []
        current_group: List[NarrativeBeat] = []
        for beat in beats:
            if not current_group:
                current_group.append(beat)
            elif beat.beat_type in ("resolution", "denouement") and current_group[-1].beat_type not in ("resolution", "denouement"):
                beat_groups.append(current_group)
                current_group = [beat]
            else:
                current_group.append(beat)
        if current_group:
            beat_groups.append(current_group)

        for g_idx, group in enumerate(beat_groups):
            start = group[0].timestamp
            end = group[-1].timestamp if len(group) > 1 else start + 10.0
            # Classify scene type by dominant beat type
            type_counts: Dict[str, int] = {}
            for b in group:
                type_counts[b.beat_type] = type_counts.get(b.beat_type, 0) + 1
            dominant_beat = max(type_counts, key=type_counts.get)
            scene_type_map = {
                "inciting_incident": "confrontation",
                "escalation": "confrontation",
                "climax": "revelation",
                "complication": "negotiation",
                "resolution": "alliance",
                "denouement": "neutral",
            }
            scene_type = scene_type_map.get(dominant_beat, "neutral")
            avg_sentiment = sum(b.sentiment for b in group) / len(group)
            tension = round(min(1.0, max(0.0, 0.5 - avg_sentiment * 0.5 + type_counts.get("climax", 0) * 0.3)), 3)
            dominant_emotion = "neutral"
            if avg_sentiment < -0.4:
                dominant_emotion = "aggressive"
            elif avg_sentiment < -0.1:
                dominant_emotion = "anxious"
            elif avg_sentiment > 0.3:
                dominant_emotion = "triumphant"

            all_entity_refs = [e for b in group for e in b.entity_refs]
            entities_present = sorted(set(all_entity_refs)) or entities[:3]

            scenes.append(NarrativeScene(
                scene_id=f"scene_{g_idx:03d}",
                scene_type=scene_type,
                start_time=start,
                end_time=end,
                entities_present=entities_present,
                dominant_emotion=dominant_emotion,
                tension_level=tension,
            ))
        return scenes

    def _map_arcs(
        self,
        beats: List[NarrativeBeat],
        turning_points: List[TurningPoint],
        entities: List[str],
    ) -> List[NarrativeArc]:
        if not beats:
            return []
        # Detect arc type from overall sentiment trajectory
        sentiments = [b.sentiment for b in beats]
        avg = sum(sentiments) / len(sentiments)
        trend = sentiments[-1] - sentiments[0] if len(sentiments) > 1 else 0.0
        has_climax = any(b.beat_type == "climax" for b in beats)
        has_resolution = any(b.beat_type in ("resolution", "denouement") for b in beats)

        if avg < -0.3 and not has_resolution:
            arc_type = "tragedy"
        elif avg < 0 and has_climax and has_resolution:
            arc_type = "conflict"
        elif trend > 0.3:
            arc_type = "redemption"
        elif any(b.beat_type == "complication" for b in beats):
            arc_type = "investigation"
        else:
            arc_type = "conflict"

        resolution_status = "resolved" if has_resolution else ("partial" if has_climax else "unresolved")
        avg_tension = round(sum(abs(s) for s in sentiments) / len(sentiments), 3)

        arc = NarrativeArc(
            arc_id="arc_000",
            arc_type=arc_type,
            start_time=beats[0].timestamp,
            end_time=beats[-1].timestamp,
            beats=[b.beat_id for b in beats],
            entities_involved=entities[:5],
            arc_tension=avg_tension,
            resolution_status=resolution_status,
        )
        return [arc]

    def _compute_tension_curve(
        self,
        beats: List[NarrativeBeat],
        turning_points: List[TurningPoint],
    ) -> List[float]:
        if not beats:
            return [0.0]
        base = []
        for i, beat in enumerate(beats):
            ratio = i / max(len(beats) - 1, 1)
            # Bell-shaped base curve peaking at climax
            tension = 0.2 + 0.6 * (1 - abs(ratio - 0.6) / 0.6) - beat.sentiment * 0.2
            # Boost at turning points
            tp_boost = sum(
                tp.impact * 0.3
                for tp in turning_points
                if abs(tp.timestamp - beat.timestamp) < 5.0
            )
            tension = round(min(1.0, max(0.0, tension + tp_boost)), 3)
            base.append(tension)
        return base

    def _build_emotional_state_map(
        self,
        entities: List[str],
        events: List[dict],
        beats: List[NarrativeBeat],
    ) -> Dict[str, List[EmotionalStatePoint]]:
        state_map: Dict[str, List[EmotionalStatePoint]] = {}
        for entity in entities:
            trajectory: List[EmotionalStatePoint] = []
            entity_lower = entity.lower()
            for beat in beats:
                if entity_lower in [e.lower() for e in beat.entity_refs] or not beat.entity_refs:
                    valence = beat.sentiment
                    arousal = abs(beat.sentiment) + (0.3 if beat.beat_type == "climax" else 0.0)
                    if valence < -0.4:
                        state = "aggressive" if arousal > 0.6 else "fearful"
                    elif valence < -0.1:
                        state = "anxious"
                    elif valence > 0.3:
                        state = "triumphant" if beat.beat_type in ("resolution", "denouement") else "defiant"
                    else:
                        if beat.beat_type == "climax":
                            state = "cautious"
                        else:
                            state = "neutral"
                    trajectory.append(EmotionalStatePoint(
                        timestamp=beat.timestamp,
                        state=state,
                        valence=round(valence, 3),
                        arousal=round(min(1.0, arousal), 3),
                    ))
            if trajectory:
                state_map[entity] = trajectory
        return state_map

    def _build_nil_data(self) -> dict:
        return {
            "narrative_beats": [b.to_dict() for b in self.beats],
            "arc_map": {
                "arcs": [a.to_dict() for a in self.arcs],
                "total_arcs": len(self.arcs),
            },
            "turning_points": [tp.to_dict() for tp in self.turning_points],
            "tension_curve": self.tension_curve,
            "scenes": [s.to_dict() for s in self.scenes],
            "emotional_state_map": {
                entity: [p.to_dict() for p in points]
                for entity, points in self.emotional_state_map.items()
            },
            "summary": {
                "beat_count": len(self.beats),
                "arc_count": len(self.arcs),
                "turning_point_count": len(self.turning_points),
                "scene_count": len(self.scenes),
                "entity_count": len(self.emotional_state_map),
                "peak_tension": max(self.tension_curve) if self.tension_curve else 0.0,
                "avg_tension": round(
                    sum(self.tension_curve) / len(self.tension_curve), 3
                ) if self.tension_curve else 0.0,
            },
        }

    def _write_output(self, nil_data: dict) -> None:
        out = self.nil_dir / "nil_data.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(nil_data, f, indent=2)
