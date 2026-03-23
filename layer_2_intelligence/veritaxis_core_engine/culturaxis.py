import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

@dataclass
class CulturaxisResult:
    context_erasure: bool
    civilizational_flattening: bool
    comparative_context_missing: List[str]
    distortion_risk: float
    civilization_bias_score: float
    era_normalization_detected: bool
    assumed_universals: bool
    details: Dict[str, Any] = field(default_factory=dict)

class CulturaxisAgent:
    """
    Culturaxis — Cultural, Historical & Civilizational Context
    
    Analyze whether the narrative:
    Erases historical context, Applies foreign moral frameworks selectively,
    Flattens cultural complexity, Projects modern norms backward.
    """
    
    def __init__(self):
        self.name = "Culturaxis"
        
        # Enhanced pattern libraries for cultural bias detection
        self.civilizational_bias_markers = {
            "eurocentric": ["western values", "civilized", "modern", "enlightened", "backward", "primitive"],
            "orientalist": ["exotic", "mysterious east", "inscrutable", "ancient wisdom"],
            "colonial": ["discovered", "civilizing mission", "brought progress", "savage"],
            "temporal": ["medieval", "stone age", "pre-modern", "tribal"]
        }
        
        self.temporal_bias_markers = {
            "presentism": ["obviously", "clearly wrong", "should have known", "primitive belief"],
            "progressivism": ["inevitable progress", "arc of history", "evolution toward"],
            "teleological": ["destined", "natural endpoint", "culmination of"]
        }
        
        self.context_erasure_markers = [
            "unprovoked", "history started", "suddenly", "without reason",
            "came from nowhere", "always been", "eternal conflict"
        ]
        
        self.civilizational_flattening_markers = [
            "all of them", "inherently", "naturally", "their nature",
            "fundamentally", "essentially", "by definition"
        ]
        
        self.universalism_assumptions = [
            "universal values", "human nature", "natural law", "self-evident",
            "common sense", "obviously", "anyone would", "normal behavior"
        ]
        
        self.cultural_norm_impositions = [
            "should adopt", "must accept", "civilized societies", "backward culture",
            "need to modernize", "stuck in the past", "refuse to progress"
        ]
    
    def analyze(self, text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Analyze text for cultural, historical, and civilizational bias
        using enhanced pattern detection.
        """
        context = context or {}
        text_lower = text.lower()
        words = text_lower.split()
        word_count = len(words)
        
        # 1. Detect context erasure
        context_erasure = any(marker in text_lower for marker in self.context_erasure_markers)
        
        # 2. Detect civilizational flattening
        civilizational_flattening = any(marker in text_lower for marker in self.civilizational_flattening_markers)
        
        # 3. Detect civilizational bias patterns
        civ_bias_type, civ_bias_count = self._detect_civilizational_bias(text_lower)
        
        # 4. Detect temporal/era bias
        temporal_bias_type, temporal_bias_count = self._detect_temporal_bias(text_lower)
        
        # 5. Detect assumed universals
        universal_count = sum(1 for marker in self.universalism_assumptions if marker in text_lower)
        assumed_universals = universal_count > 0
        
        # 6. Detect cultural norm impositions
        imposition_count = sum(1 for marker in self.cultural_norm_impositions if marker in text_lower)
        norm_imposition_detected = imposition_count > 0
        
        # 7. Check for missing historical context
        missing_context = self._check_missing_context(text_lower)
        
        # 8. Analyze context sensitivity
        context_awareness = self._analyze_context_awareness(text_lower, context)
        
        # 9. Calculate comprehensive civilization bias score
        civilization_bias_score = self._calculate_civilization_bias(
            civ_bias_count, temporal_bias_count, universal_count,
            imposition_count, context_awareness, word_count
        )
        
        # 10. Calculate distortion risk
        distortion_risk = 0.0
        if context_erasure:
            distortion_risk += 0.4
        if civilizational_flattening:
            distortion_risk += 0.3
        distortion_risk += civilization_bias_score * 0.3
        distortion_risk = min(1.0, distortion_risk)
        
        result = CulturaxisResult(
            context_erasure=context_erasure,
            civilizational_flattening=civilizational_flattening,
            comparative_context_missing=missing_context,
            distortion_risk=distortion_risk,
            civilization_bias_score=civilization_bias_score,
            era_normalization_detected=temporal_bias_count > 0,
            assumed_universals=assumed_universals,
            details={
                "analyzed_length": word_count,
                "civilizational_bias_type": civ_bias_type,
                "civilizational_bias_count": civ_bias_count,
                "temporal_bias_type": temporal_bias_type,
                "temporal_bias_count": temporal_bias_count,
                "universal_assumption_count": universal_count,
                "norm_imposition_count": imposition_count,
                "norm_imposition_detected": norm_imposition_detected,
                "context_awareness": context_awareness,
                "has_context": bool(context)
            }
        )
        
        return {
            "culturaxis": {
                "context_erasure": result.context_erasure,
                "civilizational_flattening": result.civilizational_flattening,
                "comparative_context_missing": result.comparative_context_missing,
                "distortion_risk": result.distortion_risk,
                "civilization_bias_score": result.civilization_bias_score,
                "era_normalization_detected": result.era_normalization_detected,
                "assumed_universals": result.assumed_universals,
                "civilizational_bias_type": civ_bias_type,
                "temporal_bias_type": temporal_bias_type,
                "norm_imposition_detected": norm_imposition_detected,
                "context_awareness": context_awareness,
                "confidence": min(0.80, 0.5 + (word_count / 250))
            }
        }
    
    def _detect_civilizational_bias(self, text_lower: str) -> tuple[Optional[str], int]:
        """Detect civilizational bias patterns"""
        bias_counts = {}
        
        for bias_type, markers in self.civilizational_bias_markers.items():
            count = sum(1 for marker in markers if marker in text_lower)
            if count > 0:
                bias_counts[bias_type] = count
        
        if not bias_counts:
            return None, 0
        
        # Return dominant bias type
        dominant_type = max(bias_counts.items(), key=lambda x: x[1])
        return dominant_type[0], dominant_type[1]
    
    def _detect_temporal_bias(self, text_lower: str) -> tuple[Optional[str], int]:
        """Detect temporal/era bias patterns"""
        bias_counts = {}
        
        for bias_type, markers in self.temporal_bias_markers.items():
            count = sum(1 for marker in markers if marker in text_lower)
            if count > 0:
                bias_counts[bias_type] = count
        
        if not bias_counts:
            return None, 0
        
        dominant_type = max(bias_counts.items(), key=lambda x: x[1])
        return dominant_type[0], dominant_type[1]
    
    def _check_missing_context(self, text_lower: str) -> List[str]:
        """Check for missing historical/cultural context"""
        missing = []
        
        # Check for conflict mentions without timeline
        if "conflict" in text_lower:
            timeline_markers = ["1948", "1967", "1973", "2001", "2014"]
            if not any(marker in text_lower for marker in timeline_markers):
                missing.append("historical_timeline")
        
        # Check for cultural claims without qualification
        if any(word in text_lower for word in ["culture", "tradition", "custom"]):
            qualifiers = ["historically", "traditionally", "in context"]
            if not any(q in text_lower for q in qualifiers):
                missing.append("cultural_qualification")
        
        return missing
    
    def _analyze_context_awareness(self, text_lower: str, context: Dict[str, Any]) -> float:
        """
        Analyze how context-aware the text is (1.0 = highly aware, 0.0 = none)
        """
        # Check for context qualifiers
        qualifiers = ["in this context", "culturally", "historically", "at that time",
                     "in that region", "for this group", "considering", "given"]
        
        qualifier_count = sum(1 for q in qualifiers if q in text_lower)
        
        # Check if context metadata is provided
        has_cultural_context = bool(context.get("cultural_context"))
        has_historical_context = bool(context.get("historical_period"))
        
        awareness_score = 0.0
        awareness_score += min(0.5, qualifier_count * 0.1)  # Up to 0.5 from qualifiers
        if has_cultural_context:
            awareness_score += 0.25
        if has_historical_context:
            awareness_score += 0.25
        
        return min(1.0, awareness_score)
    
    def _calculate_civilization_bias(self, civ_bias_count: int, temporal_bias_count: int,
                                    universal_count: int, imposition_count: int,
                                    context_awareness: float, word_count: int) -> float:
        """Calculate comprehensive civilization bias score (0-1)"""
        score = 0.0
        
        # Civilizational bias (highest weight)
        if word_count > 0:
            civ_density = civ_bias_count / (word_count / 10)
            score += min(0.35, civ_density * 0.35)
        
        # Temporal bias
        if word_count > 0:
            temporal_density = temporal_bias_count / (word_count / 10)
            score += min(0.25, temporal_density * 0.25)
        
        # Assumed universals
        if word_count > 0:
            universal_density = universal_count / (word_count / 10)
            score += min(0.20, universal_density * 0.20)
        
        # Cultural norm impositions
        if word_count > 0:
            imposition_density = imposition_count / (word_count / 10)
            score += min(0.20, imposition_density * 0.20)
        
        # Reduce score if context-aware
        score = score * (1.0 - context_awareness * 0.3)
        
        return min(1.0, score)
