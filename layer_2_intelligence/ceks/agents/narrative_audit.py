"""NarrativeAuditAgent — detects framing bias in historical/media narratives (CEKS-007)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from ..models import CEKSRegistry, NarrativeFrameType


@dataclass
class NarrativeAuditResult:
    scope:            str
    frames_found:     List[str]
    mean_bias_score:  float
    dominant_frame:   Optional[str]
    suppressed_terms: List[str]
    dominant_terms:   List[str]
    obfuscation_index: float
    flags:            List[str]

    def summary(self) -> Dict:
        return {
            "scope":             self.scope,
            "frame_count":       len(self.frames_found),
            "mean_bias":         self.mean_bias_score,
            "dominant_frame":    self.dominant_frame,
            "obfuscation_index": self.obfuscation_index,
            "flags":             self.flags,
        }


class NarrativeAuditAgent:
    """Audits narrative framing and bias across colonial events and eras."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry

    def _score_frames(self, frames) -> NarrativeAuditResult:
        if not frames:
            return NarrativeAuditResult(
                scope="empty", frames_found=[], mean_bias_score=0.0,
                dominant_frame=None, suppressed_terms=[], dominant_terms=[],
                obfuscation_index=0.0, flags=["NO_FRAMES_FOUND"],
            )
        mean_bias = sum(f.bias_score for f in frames) / len(frames)
        dominant = max(frames, key=lambda f: f.bias_score)
        suppressed: List[str] = []
        dominant_terms: List[str] = []
        for f in frames:
            suppressed.extend(f.suppressed_terms)
            dominant_terms.extend(f.dominant_terms)

        flags: List[str] = []
        if mean_bias >= 80:
            flags.append("SEVERE_NARRATIVE_BIAS")
        elif mean_bias >= 60:
            flags.append("SIGNIFICANT_BIAS")
        if dominant.frame_type == NarrativeFrameType.CIVILIZING_MISSION:
            flags.append("CIVILIZING_MISSION_FRAMING")
        if dominant.frame_type == NarrativeFrameType.FREE_TRADE:
            flags.append("FREE_TRADE_REFRAMING")
        if dominant.frame_type == NarrativeFrameType.DEVELOPMENT_AID:
            flags.append("DEVELOPMENT_AID_FRAMING")

        return NarrativeAuditResult(
            scope="multi", frames_found=[f.frame_id for f in frames],
            mean_bias_score=round(mean_bias, 2),
            dominant_frame=dominant.frame_type.value,
            suppressed_terms=list(set(suppressed)),
            dominant_terms=list(set(dominant_terms)),
            obfuscation_index=round(mean_bias / 100.0, 4),
            flags=flags,
        )

    def audit_event(self, event_id: str) -> NarrativeAuditResult:
        frames = [
            f for f in self._r.narrative_frames.values()
            if event_id in f.linked_events
        ]
        result = self._score_frames(frames)
        result.scope = f"event:{event_id}"
        return result

    def audit_all(self) -> NarrativeAuditResult:
        frames = list(self._r.narrative_frames.values())
        result = self._score_frames(frames)
        result.scope = "system"
        return result

    def rank_by_bias(self) -> List[Tuple[str, float]]:
        return sorted(
            [(f.frame_id, f.bias_score) for f in self._r.narrative_frames.values()],
            key=lambda x: x[1], reverse=True,
        )

    def obfuscation_index(self) -> float:
        frames = list(self._r.narrative_frames.values())
        if not frames:
            return 0.0
        return round(sum(f.bias_score for f in frames) / len(frames), 2)

    def most_suppressed_terms(self, top_n: int = 5) -> List[Tuple[str, int]]:
        freq: Dict[str, int] = {}
        for f in self._r.narrative_frames.values():
            for term in f.suppressed_terms:
                freq[term] = freq.get(term, 0) + 1
        return sorted(freq.items(), key=lambda x: x[1], reverse=True)[:top_n]
