"""
Dark Psychology Tactics Module.

Implements persuasion techniques, manipulation detection,
and influence resistance models from dark psychology research.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random

from ..core.base import PsychModel, PsychOutput, RiskLevel


class TacticCategory(Enum):
    """Categories of persuasion tactics."""
    RECIPROCITY = "reciprocity"
    COMMITMENT = "commitment_consistency"
    SOCIAL_PROOF = "social_proof"
    AUTHORITY = "authority"
    LIKING = "liking"
    SCARCITY = "scarcity"
    FEAR = "fear_appeal"
    GUILT = "guilt_appeal"
    FLATTERY = "flattery"
    DECEPTION = "deception"


class ManipulationSeverity(Enum):
    """Severity levels of manipulation."""
    BENIGN = "benign"
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    MALICIOUS = "malicious"


@dataclass
class PersuasionTactic:
    """Represents a single persuasion tactic."""
    name: str
    category: TacticCategory
    description: str
    indicators: List[str]
    counter_strategies: List[str]
    ethical_rating: float  # 0 = unethical, 1 = ethical
    effectiveness: float  # 0-1


@dataclass
class ManipulationDetection:
    """Result of manipulation detection."""
    tactic_detected: str
    category: TacticCategory
    confidence: float
    severity: ManipulationSeverity
    evidence: List[str]
    defense_recommendations: List[str]


# =============================================================================
# PERSUASION TACTICS CATALOG
# =============================================================================

PERSUASION_TACTICS: Dict[str, PersuasionTactic] = {
    # Cialdini Principles
    "reciprocity": PersuasionTactic(
        name="Reciprocity",
        category=TacticCategory.RECIPROCITY,
        description="Creating obligation through giving first",
        indicators=["unexpected gift", "unsolicited favor", "free sample"],
        counter_strategies=["Recognize the tactic", "Decline if strings attached", "Wait before reciprocating"],
        ethical_rating=0.7,
        effectiveness=0.85
    ),
    "commitment_consistency": PersuasionTactic(
        name="Commitment and Consistency",
        category=TacticCategory.COMMITMENT,
        description="Leveraging desire to appear consistent with past actions",
        indicators=["foot-in-the-door", "small initial request", "public commitment"],
        counter_strategies=["Evaluate each request independently", "It's okay to change your mind"],
        ethical_rating=0.6,
        effectiveness=0.8
    ),
    "social_proof": PersuasionTactic(
        name="Social Proof",
        category=TacticCategory.SOCIAL_PROOF,
        description="Using others' behavior as evidence of correctness",
        indicators=["everyone is doing it", "testimonials", "popularity claims"],
        counter_strategies=["Verify claims independently", "Consider if the crowd could be wrong"],
        ethical_rating=0.5,
        effectiveness=0.75
    ),
    "authority": PersuasionTactic(
        name="Authority",
        category=TacticCategory.AUTHORITY,
        description="Leveraging perceived expertise or power",
        indicators=["credentials displayed", "uniform/title emphasis", "expert endorsement"],
        counter_strategies=["Verify credentials", "Ask if expertise is relevant", "Get second opinion"],
        ethical_rating=0.6,
        effectiveness=0.85
    ),
    "liking": PersuasionTactic(
        name="Liking",
        category=TacticCategory.LIKING,
        description="Exploiting personal attraction or similarity",
        indicators=["excessive flattery", "finding commonalities", "physical attractiveness emphasis"],
        counter_strategies=["Separate liking from decision", "Evaluate offer on merits"],
        ethical_rating=0.5,
        effectiveness=0.7
    ),
    "scarcity": PersuasionTactic(
        name="Scarcity",
        category=TacticCategory.SCARCITY,
        description="Creating urgency through limited availability",
        indicators=["limited time offer", "only X left", "exclusive opportunity"],
        counter_strategies=["Take time to decide", "Verify scarcity claims", "Ask: would I want this if unlimited?"],
        ethical_rating=0.4,
        effectiveness=0.8
    ),
    
    # Dark Psychology Tactics
    "fear_appeal": PersuasionTactic(
        name="Fear Appeal",
        category=TacticCategory.FEAR,
        description="Using fear to motivate compliance",
        indicators=["dire warnings", "catastrophic predictions", "safety threats"],
        counter_strategies=["Assess actual risk objectively", "Seek multiple sources", "Don't decide in panic"],
        ethical_rating=0.3,
        effectiveness=0.9
    ),
    "guilt_appeal": PersuasionTactic(
        name="Guilt Appeal",
        category=TacticCategory.GUILT,
        description="Inducing guilt to motivate action",
        indicators=["you owe me", "after all I've done", "think of the children"],
        counter_strategies=["Distinguish real obligations from manipulation", "Set boundaries"],
        ethical_rating=0.3,
        effectiveness=0.75
    ),
    "love_bombing": PersuasionTactic(
        name="Love Bombing",
        category=TacticCategory.FLATTERY,
        description="Overwhelming with affection to create dependency",
        indicators=["excessive praise", "rapid intimacy", "constant attention"],
        counter_strategies=["Slow down the relationship", "Maintain outside connections"],
        ethical_rating=0.2,
        effectiveness=0.85
    ),
    "gaslighting": PersuasionTactic(
        name="Gaslighting",
        category=TacticCategory.DECEPTION,
        description="Making target doubt their own perception",
        indicators=["denial of events", "trivializing feelings", "shifting blame"],
        counter_strategies=["Keep records", "Trust your memory", "Seek outside validation"],
        ethical_rating=0.0,
        effectiveness=0.7
    ),
    "bait_and_switch": PersuasionTactic(
        name="Bait and Switch",
        category=TacticCategory.DECEPTION,
        description="Advertising one thing, delivering another",
        indicators=["too good to be true offer", "sudden changes", "hidden conditions"],
        counter_strategies=["Get everything in writing", "Walk away if terms change"],
        ethical_rating=0.1,
        effectiveness=0.6
    ),
    "door_in_face": PersuasionTactic(
        name="Door in the Face",
        category=TacticCategory.RECIPROCITY,
        description="Making large request first, then smaller 'real' request",
        indicators=["outrageous initial ask", "reasonable follow-up", "concession framing"],
        counter_strategies=["Evaluate each request on its own merits"],
        ethical_rating=0.4,
        effectiveness=0.7
    ),
    "lowball": PersuasionTactic(
        name="Lowball Technique",
        category=TacticCategory.COMMITMENT,
        description="Getting commitment then revealing true cost",
        indicators=["hidden fees revealed later", "changing terms after agreement"],
        counter_strategies=["Get all details upfront", "Be willing to walk away"],
        ethical_rating=0.2,
        effectiveness=0.75
    ),
    "pique_technique": PersuasionTactic(
        name="Pique Technique",
        category=TacticCategory.SOCIAL_PROOF,
        description="Using unusual requests to break automatic refusal",
        indicators=["odd specific amounts", "unusual phrasing", "pattern interruption"],
        counter_strategies=["Pause before responding", "Evaluate the actual request"],
        ethical_rating=0.5,
        effectiveness=0.65
    ),
    "reverse_psychology": PersuasionTactic(
        name="Reverse Psychology",
        category=TacticCategory.DECEPTION,
        description="Advocating opposite of desired outcome",
        indicators=["obvious reverse suggestion", "challenge to autonomy"],
        counter_strategies=["Focus on what YOU actually want"],
        ethical_rating=0.4,
        effectiveness=0.55
    ),
}


class FearAppeal:
    """
    Models fear-based persuasion.
    
    From dark psychology: Fear appeals work by creating anxiety
    that motivates behavior change.
    """
    
    def __init__(self):
        self.messages: List[Tuple[str, float]] = []  # (message, intensity)
    
    def add_message(self, message: str, intensity: float) -> None:
        """Add a fear message with intensity 0-1."""
        self.messages.append((message, max(0.0, min(1.0, intensity))))
    
    def average_intensity(self) -> float:
        """Calculate average fear intensity."""
        if not self.messages:
            return 0.0
        return sum(intensity for _, intensity in self.messages) / len(self.messages)
    
    def compliance_probability(self) -> float:
        """Estimate probability of compliance based on fear level."""
        intensity = self.average_intensity()
        # Inverted U-curve: moderate fear most effective
        if intensity < 0.3:
            return intensity * 0.5
        elif intensity < 0.7:
            return 0.15 + (intensity - 0.3) * 1.0
        else:
            # Too much fear causes paralysis
            return 0.55 - (intensity - 0.7) * 0.3


class GuiltAppeal:
    """Models guilt-based persuasion."""
    
    def __init__(self):
        self.guilt_level: float = 0.0
    
    def induce_guilt(self, amount: float) -> None:
        """Increase guilt level."""
        self.guilt_level = min(1.0, self.guilt_level + amount)
    
    def compliance_probability(self) -> float:
        """Estimate compliance probability from guilt."""
        return min(1.0, self.guilt_level * 0.75)


class ConfidenceMultiplier:
    """
    Models confidence as a persuasion amplifier.
    
    Confidence enhances message reception but overconfidence
    can trigger distrust.
    """
    
    def __init__(self, base_confidence: float = 0.5):
        self.confidence_level = base_confidence
    
    def set_confidence(self, level: float) -> None:
        """Set confidence level 0-1."""
        self.confidence_level = max(0.0, min(1.0, level))
    
    def persuasion_multiplier(self) -> float:
        """Calculate persuasion effectiveness multiplier."""
        if self.confidence_level < 0.3:
            # Low confidence reduces effectiveness
            return 0.5 + self.confidence_level
        elif self.confidence_level < 0.8:
            # Optimal confidence range
            return 0.8 + self.confidence_level * 0.25
        else:
            # Overconfidence triggers suspicion
            return 1.0 - (self.confidence_level - 0.8) * 0.5


class FramingEffect:
    """
    Models how framing influences decisions.
    
    Gain framing vs loss framing affects risk preferences.
    """
    
    def __init__(self, frame_type: str = "gain"):
        self.frame_type = frame_type  # 'gain' or 'loss'
    
    def decision_bias(self) -> float:
        """Calculate decision bias from framing."""
        if self.frame_type == "gain":
            return 0.7  # Risk-averse with gains
        else:
            return 0.9  # Risk-seeking with losses
    
    def reframe(self, message: str, target_frame: str) -> str:
        """Suggest reframing direction."""
        if target_frame == "gain":
            return f"[GAIN FRAME] Focus on what will be gained: {message}"
        else:
            return f"[LOSS FRAME] Focus on what will be lost: {message}"


class ManipulationDetector(PsychModel):
    """
    Detects manipulation tactics in text.
    
    Uses pattern matching and heuristics to identify
    dark psychology techniques.
    """
    
    def __init__(self):
        self.tactics = PERSUASION_TACTICS
        self.detection_history: List[ManipulationDetection] = []
    
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze text for manipulation tactics."""
        text = input_data.get("text", "").lower()
        
        detections: List[ManipulationDetection] = []
        
        for tactic_id, tactic in self.tactics.items():
            confidence = self._calculate_match_confidence(text, tactic)
            
            if confidence > 0.3:
                severity = self._assess_severity(tactic, confidence)
                
                detection = ManipulationDetection(
                    tactic_detected=tactic.name,
                    category=tactic.category,
                    confidence=confidence,
                    severity=severity,
                    evidence=self._extract_evidence(text, tactic),
                    defense_recommendations=tactic.counter_strategies
                )
                detections.append(detection)
        
        self.detection_history.extend(detections)
        
        # Calculate overall manipulation risk
        if detections:
            max_severity = max(d.severity.value for d in detections)
            avg_confidence = sum(d.confidence for d in detections) / len(detections)
        else:
            max_severity = "none"
            avg_confidence = 0.0
        
        return PsychOutput(
            biases=[],
            emotions=[],
            behaviors=[],
            identity_markers=[],
            risk_factors=[d.tactic_detected for d in detections],
            confidence=avg_confidence,
            raw_output={
                "detections": [
                    {
                        "tactic": d.tactic_detected,
                        "category": d.category.value,
                        "confidence": d.confidence,
                        "severity": d.severity.value,
                        "defenses": d.defense_recommendations
                    }
                    for d in detections
                ],
                "manipulation_risk": max_severity,
                "tactics_count": len(detections)
            }
        )
    
    def _calculate_match_confidence(
        self,
        text: str,
        tactic: PersuasionTactic
    ) -> float:
        """Calculate confidence that tactic is present."""
        matches = 0
        for indicator in tactic.indicators:
            if indicator.lower() in text:
                matches += 1
        
        if not tactic.indicators:
            return 0.0
        
        return min(1.0, matches / len(tactic.indicators) + 0.1 * matches)
    
    def _assess_severity(
        self,
        tactic: PersuasionTactic,
        confidence: float
    ) -> ManipulationSeverity:
        """Assess severity based on ethical rating and confidence."""
        risk_score = (1 - tactic.ethical_rating) * confidence
        
        if risk_score < 0.2:
            return ManipulationSeverity.BENIGN
        elif risk_score < 0.4:
            return ManipulationSeverity.MILD
        elif risk_score < 0.6:
            return ManipulationSeverity.MODERATE
        elif risk_score < 0.8:
            return ManipulationSeverity.SEVERE
        else:
            return ManipulationSeverity.MALICIOUS
    
    def _extract_evidence(
        self,
        text: str,
        tactic: PersuasionTactic
    ) -> List[str]:
        """Extract evidence phrases from text."""
        evidence = []
        for indicator in tactic.indicators:
            if indicator.lower() in text:
                # Find surrounding context
                idx = text.find(indicator.lower())
                start = max(0, idx - 20)
                end = min(len(text), idx + len(indicator) + 20)
                evidence.append(f"...{text[start:end]}...")
        return evidence
    
    def get_defense_guide(self, tactic_name: str) -> Dict[str, Any]:
        """Get defense guide for a specific tactic."""
        if tactic_name.lower() in self.tactics:
            tactic = self.tactics[tactic_name.lower()]
            return {
                "tactic": tactic.name,
                "description": tactic.description,
                "warning_signs": tactic.indicators,
                "defenses": tactic.counter_strategies,
                "effectiveness": tactic.effectiveness
            }
        return {"error": "Tactic not found"}
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train detector with examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export configuration."""
        return {
            "type": "manipulation_detector",
            "tactics_count": len(self.tactics),
            "detection_history_length": len(self.detection_history)
        }
    
    def reset(self) -> None:
        """Reset detection history."""
        self.detection_history = []


class PersuasionResistanceTrainer:
    """
    Helps build resistance to manipulation tactics.
    
    Provides exercises and awareness training.
    """
    
    def __init__(self):
        self.resistance_scores: Dict[str, float] = {}
        self.training_history: List[Dict[str, Any]] = []
    
    def assess_vulnerability(self, responses: Dict[str, Any]) -> Dict[str, float]:
        """Assess vulnerability to different tactics."""
        vulnerabilities = {}
        
        for tactic_id, tactic in PERSUASION_TACTICS.items():
            # Default moderate vulnerability
            vulnerability = 0.5
            
            # Adjust based on responses
            if tactic.category == TacticCategory.RECIPROCITY:
                if responses.get("feels_obligated_easily", False):
                    vulnerability += 0.2
            elif tactic.category == TacticCategory.SCARCITY:
                if responses.get("fears_missing_out", False):
                    vulnerability += 0.2
            elif tactic.category == TacticCategory.AUTHORITY:
                if responses.get("respects_authority_highly", False):
                    vulnerability += 0.2
            
            vulnerabilities[tactic_id] = min(1.0, vulnerability)
        
        return vulnerabilities
    
    def generate_training_scenario(
        self,
        tactic_type: str
    ) -> Dict[str, Any]:
        """Generate a training scenario for a tactic."""
        if tactic_type not in PERSUASION_TACTICS:
            return {"error": "Unknown tactic"}
        
        tactic = PERSUASION_TACTICS[tactic_type]
        
        return {
            "tactic": tactic.name,
            "scenario": f"Someone uses {tactic.name} on you. They {tactic.description.lower()}.",
            "red_flags": tactic.indicators,
            "correct_responses": tactic.counter_strategies,
            "debrief": f"This tactic has {tactic.effectiveness*100:.0f}% effectiveness. "
                      f"Ethical rating: {tactic.ethical_rating*100:.0f}%"
        }
    
    def record_training(
        self,
        tactic: str,
        recognized: bool,
        resisted: bool
    ) -> None:
        """Record training session results."""
        self.training_history.append({
            "tactic": tactic,
            "recognized": recognized,
            "resisted": resisted
        })
        
        # Update resistance score
        if tactic not in self.resistance_scores:
            self.resistance_scores[tactic] = 0.5
        
        if recognized and resisted:
            self.resistance_scores[tactic] = min(1.0, self.resistance_scores[tactic] + 0.1)
        elif not recognized:
            self.resistance_scores[tactic] = max(0.0, self.resistance_scores[tactic] - 0.05)
