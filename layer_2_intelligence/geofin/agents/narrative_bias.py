"""
GEOFIN Agent 4: Narrative Bias Analysis (GEOFIN-006 / GEOFIN-008).

Analyzes how imperial extraction events were framed vs. how they
should be characterized based on documented outcomes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from ..models import GEOFINRegistry, NarrativeFrame, NarrativeFrameType


@dataclass
class NarrativeBiasResult:
    """Result of narrative bias analysis for a historical event or era."""
    target_id:        str          # event_id or era name
    frames_found:     List[NarrativeFrame]
    mean_bias_score:  float
    dominant_frame:   str
    suppressed_terms: List[str]
    dominant_terms:   List[str]
    flags:            List[str]    = field(default_factory=list)


class NarrativeBiasAgent:
    """
    GEOFIN-008 Agent 4: Narrative Alignment / Bias Scoring.

    Analyzes:
    - Framing bias of documented historical narratives
    - Term suppression (what is hidden vs. highlighted)
    - Cross-event narrative consistency
    - Systematic obfuscation index (mean bias across all frames)
    """

    def __init__(self, registry: GEOFINRegistry) -> None:
        self.registry = registry

    def analyze_event(self, event_id: str) -> NarrativeBiasResult:
        """Analyze all frames associated with a specific extraction event."""
        frames = [
            f for f in self.registry.narrative_frames.values()
            if f.event_id == event_id
        ]
        if not frames:
            return NarrativeBiasResult(
                target_id=event_id,
                frames_found=[],
                mean_bias_score=0.0,
                dominant_frame="none",
                suppressed_terms=[],
                dominant_terms=[],
                flags=["NO_DOCUMENTED_FRAMES: No narrative frames indexed for this event."],
            )

        mean_bias = round(sum(f.bias_score for f in frames) / len(frames), 2)
        suppressed = list(set(t for f in frames for t in f.suppressed_terms))
        dominant = list(set(t for f in frames for t in f.dominant_terms))
        dominant_frame = max(frames, key=lambda f: f.bias_score).frame_type.value

        return NarrativeBiasResult(
            target_id=event_id,
            frames_found=frames,
            mean_bias_score=mean_bias,
            dominant_frame=dominant_frame,
            suppressed_terms=suppressed,
            dominant_terms=dominant,
            flags=self._generate_flags(frames, mean_bias),
        )

    def analyze_era(self, era_value: str) -> NarrativeBiasResult:
        """Analyze all narrative frames from a given era."""
        from ..models import ImperialEra
        era = ImperialEra(era_value)
        frames = [
            f for f in self.registry.narrative_frames.values()
            if f.era_of_framing == era
        ]
        mean_bias = round(sum(f.bias_score for f in frames) / len(frames), 2) if frames else 0.0
        suppressed = list(set(t for f in frames for t in f.suppressed_terms))
        dominant = list(set(t for f in frames for t in f.dominant_terms))
        dominant_frame = max(frames, key=lambda f: f.bias_score).frame_type.value if frames else "none"

        return NarrativeBiasResult(
            target_id=era_value,
            frames_found=frames,
            mean_bias_score=mean_bias,
            dominant_frame=dominant_frame,
            suppressed_terms=suppressed,
            dominant_terms=dominant,
            flags=self._generate_flags(frames, mean_bias),
        )

    def rank_by_bias(self) -> List[Tuple[str, float]]:
        """Rank narrative frames by bias score, most biased first."""
        return sorted(
            [(frame.frame_id, frame.bias_score) for frame in self.registry.narrative_frames.values()],
            key=lambda x: x[1],
            reverse=True,
        )

    def obfuscation_index(self) -> float:
        """
        System-wide mean narrative bias score.
        Higher = more systematic obfuscation in indexed narratives.
        """
        frames = list(self.registry.narrative_frames.values())
        if not frames:
            return 0.0
        return round(sum(f.bias_score for f in frames) / len(frames), 2)

    def most_suppressed_terms(self, top_n: int = 10) -> List[Tuple[str, int]]:
        """Rank suppressed terms by cross-frame frequency."""
        freq: Dict[str, int] = {}
        for frame in self.registry.narrative_frames.values():
            for term in frame.suppressed_terms:
                freq[term] = freq.get(term, 0) + 1
        return sorted(freq.items(), key=lambda x: x[1], reverse=True)[:top_n]

    def _generate_flags(self, frames: List[NarrativeFrame], mean_bias: float) -> List[str]:
        flags = []
        if mean_bias >= 80:
            flags.append(
                f"SEVERE_NARRATIVE_BIAS: Mean bias {mean_bias:.0f}/100 across {len(frames)} frame(s)."
            )
        elif mean_bias >= 60:
            flags.append(f"SIGNIFICANT_BIAS: Mean bias {mean_bias:.0f}/100.")

        if any(f.frame_type == NarrativeFrameType.FREE_TRADE for f in frames):
            flags.append("FREE_TRADE_REFRAMING: Coercive trade presented as mutual liberalization benefit.")
        if any(f.frame_type == NarrativeFrameType.CIVILIZING_MISSION for f in frames):
            flags.append("CIVILIZING_MISSION_FRAMING: Extraction framed as moral or cultural development.")
        if any(f.frame_type == NarrativeFrameType.DEVELOPMENT for f in frames):
            flags.append("DEVELOPMENT_FRAMING: Financial conditionality reframed as economic development aid.")

        return flags

    def to_veritaxis_module(self) -> dict:
        return {
            "agent_id": "geofin_narrative_bias",
            "name": "Narrative Bias Analyst",
            "layer": "layer_2_intelligence",
            "module": "geofin",
            "primary_method": "analyze_event",
            "output_type": "NarrativeBiasResult",
        }
