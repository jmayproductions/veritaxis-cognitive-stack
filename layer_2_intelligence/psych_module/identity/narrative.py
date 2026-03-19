"""
Narrative Psychology Analysis.

Models for analyzing personal narratives, meaning-making,
and story-driven identity construction.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from ..core.base import PsychModel, PsychOutput, AnalysisDomain
from ..core.schemas import NarrativeFrame, IdentityMarker, IdentityType


class NarrativeType(Enum):
    """Types of personal narratives."""
    REDEMPTION = "redemption"  # Bad to good
    CONTAMINATION = "contamination"  # Good to bad
    GROWTH = "growth"  # Continuous improvement
    STABILITY = "stability"  # Consistent identity
    HEROIC = "heroic"  # Overcoming challenges
    VICTIM = "victim"  # Being acted upon
    AGENCY = "agency"  # Taking control


class NarrativeTheme(Enum):
    """Common narrative themes."""
    AUTONOMY = "autonomy"
    COMMUNION = "communion"
    ACHIEVEMENT = "achievement"
    POWER = "power"
    INTIMACY = "intimacy"
    GENERATIVITY = "generativity"
    MEANING = "meaning"
    SURVIVAL = "survival"


class WorldviewType(Enum):
    """Worldview orientations."""
    HIERARCHICAL = "hierarchical"
    EGALITARIAN = "egalitarian"
    INDIVIDUALIST = "individualist"
    COMMUNITARIAN = "communitarian"
    FATALIST = "fatalist"
    AUTONOMIST = "autonomist"


@dataclass
class PersonalNarrative:
    """Represents a personal life narrative."""
    
    # Core narrative structure
    primary_type: NarrativeType
    themes: List[NarrativeTheme]
    
    # Key elements
    turning_points: List[str]
    key_characters: List[str]
    central_conflict: str
    resolution_pattern: str
    
    # Narrative qualities
    coherence: float = 0.5  # How well story holds together
    agency_level: float = 0.5  # Protagonist as actor vs acted upon
    emotional_tone: str = "mixed"  # positive, negative, mixed
    
    # Identity integration
    identity_integration: float = 0.5  # How well narrative connects to identity
    future_orientation: float = 0.5  # Openness to narrative change


@dataclass
class NarrativeConflict:
    """
    Represents a conflict between narratives.
    
    From "Wrong" - how conflicting narratives create polarization.
    """
    narrative_a: str
    narrative_b: str
    conflict_type: str  # values, facts, identity, process
    intensity: float
    resolution_difficulty: float
    
    # Emotional components
    emotional_stakes_a: float = 0.5
    emotional_stakes_b: float = 0.5
    
    # Identity entanglement
    identity_entanglement: float = 0.5


# =============================================================================
# NARRATIVE ARCHETYPES
# =============================================================================

NARRATIVE_ARCHETYPES: Dict[str, Dict[str, Any]] = {
    "the_hero": {
        "name": "The Hero's Journey",
        "description": "Leaving comfort, facing trials, returning transformed",
        "stages": ["call", "threshold", "trials", "abyss", "transformation", "return"],
        "strength": "resilience and growth through challenge",
        "shadow": "may seek conflict unnecessarily",
    },
    "the_caregiver": {
        "name": "The Caregiver",
        "description": "Finding meaning through nurturing others",
        "themes": ["sacrifice", "nurturing", "protection", "generativity"],
        "strength": "deep connection and purpose through service",
        "shadow": "may neglect self, enable dependency",
    },
    "the_seeker": {
        "name": "The Seeker",
        "description": "Constant search for truth and meaning",
        "themes": ["exploration", "authenticity", "freedom", "discovery"],
        "strength": "openness and continuous growth",
        "shadow": "may never feel satisfied or settled",
    },
    "the_creator": {
        "name": "The Creator",
        "description": "Making meaning through creation",
        "themes": ["expression", "innovation", "vision", "legacy"],
        "strength": "unique contribution and self-expression",
        "shadow": "perfectionism, may value creation over connection",
    },
    "the_sage": {
        "name": "The Sage",
        "description": "Finding truth through understanding",
        "themes": ["wisdom", "knowledge", "truth", "reflection"],
        "strength": "deep insight and perspective",
        "shadow": "may be disconnected from emotion and action",
    },
    "the_survivor": {
        "name": "The Survivor",
        "description": "Enduring and overcoming adversity",
        "themes": ["resilience", "endurance", "strength", "recovery"],
        "strength": "profound resilience and empathy",
        "shadow": "may remain in survival mode when not needed",
    },
}


class NarrativeAnalyzer(PsychModel):
    """
    Analyzes personal narratives and meaning-making patterns.
    """
    
    def __init__(self):
        self.archetypes = NARRATIVE_ARCHETYPES
        self.narratives: List[PersonalNarrative] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze narrative patterns in input."""
        text = input_data.get("text", "")
        context = input_data.get("context", {})
        
        # Detect narrative elements
        narrative = self.extract_narrative(text, context)
        
        # Detect narrative frame
        frame = self.detect_frame(text)
        
        # Identify archetype
        archetype = self.identify_archetype(narrative)
        
        return PsychOutput(
            biases=[],
            emotions=[],
            behaviors=[],
            identity_markers=[
                IdentityMarker(
                    identity_type=IdentityType.CULTURAL,
                    strength=narrative.identity_integration,
                    rigidity=1 - narrative.coherence,
                    associated_beliefs=[narrative.central_conflict],
                )
            ],
            risk_factors=[],
            confidence=0.6,
            raw_output={
                "narrative": narrative.__dict__,
                "frame": frame.__dict__ if frame else None,
                "archetype": archetype,
            }
        )
    
    def extract_narrative(
        self,
        text: str,
        context: Dict[str, Any]
    ) -> PersonalNarrative:
        """Extract narrative structure from text."""
        # Detect narrative type
        narrative_type = self._detect_narrative_type(text)
        
        # Detect themes
        themes = self._detect_themes(text)
        
        # Calculate qualities
        coherence = self._assess_coherence(text)
        agency = self._assess_agency(text)
        
        narrative = PersonalNarrative(
            primary_type=narrative_type,
            themes=themes,
            turning_points=context.get("turning_points", []),
            key_characters=context.get("key_characters", []),
            central_conflict=context.get("central_conflict", "unspecified"),
            resolution_pattern=context.get("resolution", "ongoing"),
            coherence=coherence,
            agency_level=agency,
            emotional_tone=self._detect_tone(text),
            identity_integration=context.get("identity_integration", 0.5),
            future_orientation=context.get("future_orientation", 0.5),
        )
        
        self.narratives.append(narrative)
        return narrative
    
    def _detect_narrative_type(self, text: str) -> NarrativeType:
        """Detect primary narrative type from text."""
        text_lower = text.lower()
        
        type_indicators = {
            NarrativeType.REDEMPTION: ["turned around", "got better", "overcame", "redeemed"],
            NarrativeType.CONTAMINATION: ["ruined", "destroyed", "lost everything", "fell apart"],
            NarrativeType.GROWTH: ["learned", "grew", "developed", "improved"],
            NarrativeType.HEROIC: ["fought", "conquered", "defeated", "won"],
            NarrativeType.VICTIM: ["happened to me", "was forced", "had no choice", "they did"],
            NarrativeType.AGENCY: ["i chose", "i decided", "i made", "i took control"],
        }
        
        scores = {}
        for ntype, indicators in type_indicators.items():
            scores[ntype] = sum(1 for i in indicators if i in text_lower)
        
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return NarrativeType.STABILITY
    
    def _detect_themes(self, text: str) -> List[NarrativeTheme]:
        """Detect narrative themes in text."""
        text_lower = text.lower()
        themes = []
        
        theme_indicators = {
            NarrativeTheme.AUTONOMY: ["independence", "freedom", "self", "own path"],
            NarrativeTheme.COMMUNION: ["together", "connection", "relationship", "love"],
            NarrativeTheme.ACHIEVEMENT: ["success", "goal", "accomplished", "achieved"],
            NarrativeTheme.POWER: ["control", "influence", "authority", "impact"],
            NarrativeTheme.MEANING: ["purpose", "meaning", "why", "matter"],
            NarrativeTheme.SURVIVAL: ["survived", "endured", "made it through"],
        }
        
        for theme, indicators in theme_indicators.items():
            if any(i in text_lower for i in indicators):
                themes.append(theme)
        
        return themes if themes else [NarrativeTheme.MEANING]
    
    def _assess_coherence(self, text: str) -> float:
        """Assess narrative coherence."""
        # Simple heuristic based on text structure
        coherence = 0.5
        
        # Temporal markers suggest coherence
        temporal = ["then", "after", "before", "next", "finally", "first"]
        coherence += sum(0.05 for t in temporal if t in text.lower())
        
        # Causal markers suggest coherence
        causal = ["because", "so", "therefore", "as a result", "led to"]
        coherence += sum(0.05 for c in causal if c in text.lower())
        
        return min(coherence, 1.0)
    
    def _assess_agency(self, text: str) -> float:
        """Assess level of agency in narrative."""
        text_lower = text.lower()
        
        agency_markers = ["i decided", "i chose", "i made", "i created", "i did"]
        passivity_markers = ["happened to", "was forced", "had to", "couldn't", "they made me"]
        
        agency_count = sum(1 for a in agency_markers if a in text_lower)
        passivity_count = sum(1 for p in passivity_markers if p in text_lower)
        
        total = agency_count + passivity_count
        if total == 0:
            return 0.5
        
        return agency_count / total
    
    def _detect_tone(self, text: str) -> str:
        """Detect emotional tone of narrative."""
        text_lower = text.lower()
        
        positive = ["happy", "joy", "success", "love", "hope", "grateful"]
        negative = ["sad", "angry", "failed", "lost", "fear", "regret"]
        
        pos_count = sum(1 for p in positive if p in text_lower)
        neg_count = sum(1 for n in negative if n in text_lower)
        
        if pos_count > neg_count * 1.5:
            return "positive"
        elif neg_count > pos_count * 1.5:
            return "negative"
        return "mixed"
    
    def detect_frame(self, text: str) -> Optional[NarrativeFrame]:
        """Detect narrative framing in text."""
        text_lower = text.lower()
        
        # Detect worldview
        worldview_markers = {
            "hierarchical": ["tradition", "authority", "order", "proper"],
            "egalitarian": ["equality", "fairness", "justice", "rights"],
            "individualist": ["freedom", "choice", "personal", "individual"],
            "communitarian": ["community", "together", "collective", "shared"],
        }
        
        worldview = "mixed"
        max_count = 0
        for wv, markers in worldview_markers.items():
            count = sum(1 for m in markers if m in text_lower)
            if count > max_count:
                max_count = count
                worldview = wv
        
        return NarrativeFrame(
            worldview=worldview,
            core_values=self._extract_values(text),
            threat_perception=self._assess_threat_perception(text),
            in_group_definition="",
            out_group_characterization="",
            moral_foundation="care",  # Default
        )
    
    def _extract_values(self, text: str) -> List[str]:
        """Extract values from text."""
        value_words = ["believe", "value", "important", "matters", "care about"]
        # Simplified extraction
        return [w for w in value_words if w in text.lower()]
    
    def _assess_threat_perception(self, text: str) -> float:
        """Assess level of threat perception."""
        threat_words = ["threat", "danger", "attack", "destroy", "harm", "enemy"]
        count = sum(1 for t in threat_words if t in text.lower())
        return min(count / 5, 1.0)
    
    def identify_archetype(
        self,
        narrative: PersonalNarrative
    ) -> Dict[str, Any]:
        """Identify narrative archetype match."""
        scores = {}
        
        for arch_id, archetype in self.archetypes.items():
            score = 0.0
            
            # Match based on narrative type
            if narrative.primary_type == NarrativeType.HEROIC and arch_id == "the_hero":
                score += 0.3
            if narrative.primary_type == NarrativeType.GROWTH and arch_id == "the_seeker":
                score += 0.3
            if NarrativeTheme.GENERATIVITY in narrative.themes and arch_id == "the_caregiver":
                score += 0.3
            if NarrativeTheme.MEANING in narrative.themes and arch_id == "the_sage":
                score += 0.2
            
            # Match based on agency
            if narrative.agency_level > 0.6 and arch_id in ["the_hero", "the_creator"]:
                score += 0.2
            
            scores[arch_id] = score
        
        best_match = max(scores, key=scores.get)
        
        return {
            "primary_archetype": best_match,
            "archetype_name": self.archetypes[best_match]["name"],
            "match_strength": scores[best_match],
            "all_scores": scores,
            "archetype_info": self.archetypes[best_match],
        }
    
    def analyze_narrative_conflict(
        self,
        narrative_a: str,
        narrative_b: str,
        context: Dict[str, Any]
    ) -> NarrativeConflict:
        """
        Analyze conflict between two narratives.
        """
        # Assess conflict intensity
        intensity = context.get("intensity", 0.5)
        
        # Calculate emotional stakes
        emotional_a = self._assess_emotional_investment(narrative_a)
        emotional_b = self._assess_emotional_investment(narrative_b)
        
        # Calculate identity entanglement
        identity_markers_a = self._count_identity_markers(narrative_a)
        identity_markers_b = self._count_identity_markers(narrative_b)
        entanglement = (identity_markers_a + identity_markers_b) / 10
        
        # Resolution difficulty
        resolution = self._calculate_resolution_difficulty(
            emotional_a, emotional_b, entanglement
        )
        
        return NarrativeConflict(
            narrative_a=narrative_a,
            narrative_b=narrative_b,
            conflict_type=context.get("conflict_type", "values"),
            intensity=intensity,
            resolution_difficulty=resolution,
            emotional_stakes_a=emotional_a,
            emotional_stakes_b=emotional_b,
            identity_entanglement=entanglement,
        )
    
    def _assess_emotional_investment(self, text: str) -> float:
        """Assess emotional investment in narrative."""
        emotional_words = [
            "love", "hate", "fear", "believe", "must", "always",
            "never", "everything", "nothing", "sacred", "evil"
        ]
        count = sum(1 for e in emotional_words if e in text.lower())
        return min(count / 10, 1.0)
    
    def _count_identity_markers(self, text: str) -> int:
        """Count identity markers in text."""
        identity_words = ["we", "our", "us", "they", "them", "my people", "my group"]
        return sum(1 for i in identity_words if i in text.lower())
    
    def _calculate_resolution_difficulty(
        self,
        emotional_a: float,
        emotional_b: float,
        entanglement: float
    ) -> float:
        """Calculate difficulty of resolving narrative conflict."""
        avg_emotion = (emotional_a + emotional_b) / 2
        difficulty = (avg_emotion * 0.4) + (entanglement * 0.6)
        return min(difficulty, 1.0)
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on narrative examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "narrative_analyzer",
            "narrative_count": len(self.narratives),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.narratives = []
