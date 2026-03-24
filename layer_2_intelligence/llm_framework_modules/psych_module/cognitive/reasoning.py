"""
Reasoning Analysis Module.

Analyzes reasoning patterns, logical fallacies, and
motivated reasoning behaviors.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from ..core.base import PsychModel, PsychOutput, AnalysisDomain
from ..core.schemas import BiasMatch, BiasCategory
from ..core.metrics import calculate_belief_adoption_score


class ReasoningType(Enum):
    """Types of reasoning."""
    DEDUCTIVE = "deductive"
    INDUCTIVE = "inductive"
    ABDUCTIVE = "abductive"
    ANALOGICAL = "analogical"
    CAUSAL = "causal"
    MOTIVATED = "motivated"
    EMOTIONAL = "emotional"
    HEURISTIC = "heuristic"


class FallacyType(Enum):
    """Types of logical fallacies."""
    FORMAL = "formal"
    INFORMAL = "informal"
    RELEVANCE = "relevance"
    PRESUMPTION = "presumption"
    AMBIGUITY = "ambiguity"


@dataclass
class LogicalFallacy:
    """Represents a detected logical fallacy."""
    name: str
    type: FallacyType
    description: str
    evidence: List[str]
    confidence: float
    correction: str


@dataclass
class ReasoningPattern:
    """Represents a reasoning pattern."""
    type: ReasoningType
    strength: float
    supporting_evidence: List[str]
    vulnerabilities: List[str]


# =============================================================================
# FALLACY CATALOG
# =============================================================================

FALLACY_CATALOG: Dict[str, Dict[str, Any]] = {
    # =========================================================================
    # RELEVANCE FALLACIES
    # =========================================================================
    "ad_hominem": {
        "name": "Ad Hominem",
        "type": FallacyType.RELEVANCE,
        "description": "Attacking the person rather than the argument",
        "triggers": ["you're just", "people like you", "of course you would", "that's because you"],
        "correction": "Evaluate the argument on its merits, not the person making it",
    },
    "appeal_to_authority": {
        "name": "Appeal to Authority",
        "type": FallacyType.RELEVANCE,
        "description": "Using authority as evidence without proper justification",
        "triggers": ["expert says", "according to", "studies show", "scientists believe"],
        "correction": "Evaluate the evidence directly, not just the source's credentials",
    },
    "appeal_to_emotion": {
        "name": "Appeal to Emotion",
        "type": FallacyType.RELEVANCE,
        "description": "Using emotions instead of logic",
        "triggers": ["think of the children", "heartbreaking", "disgusting", "terrifying"],
        "correction": "Separate emotional response from logical evaluation",
    },
    "appeal_to_nature": {
        "name": "Appeal to Nature",
        "type": FallacyType.RELEVANCE,
        "description": "Assuming natural = good",
        "triggers": ["natural", "organic", "the way nature intended", "artificial is bad"],
        "correction": "Natural and good are independent qualities",
    },
    "red_herring": {
        "name": "Red Herring",
        "type": FallacyType.RELEVANCE,
        "description": "Introducing irrelevant information",
        "triggers": ["but what about", "the real issue is", "let's not forget"],
        "correction": "Stay focused on the original argument",
    },
    "straw_man": {
        "name": "Straw Man",
        "type": FallacyType.RELEVANCE,
        "description": "Misrepresenting an argument to attack it",
        "triggers": ["so you're saying", "what you really mean", "in other words"],
        "correction": "Represent opposing arguments accurately",
    },
    "tu_quoque": {
        "name": "Tu Quoque",
        "type": FallacyType.RELEVANCE,
        "description": "Deflecting criticism by pointing to others",
        "triggers": ["you do it too", "what about when you", "you're one to talk"],
        "correction": "An argument's validity is independent of who makes it",
    },
    
    # =========================================================================
    # PRESUMPTION FALLACIES
    # =========================================================================
    "false_dichotomy": {
        "name": "False Dichotomy",
        "type": FallacyType.PRESUMPTION,
        "description": "Presenting only two options when more exist",
        "triggers": ["either/or", "only two choices", "if not X then Y", "you must choose"],
        "correction": "Consider the full spectrum of possibilities",
    },
    "slippery_slope": {
        "name": "Slippery Slope",
        "type": FallacyType.PRESUMPTION,
        "description": "Claiming one event inevitably leads to extreme outcomes",
        "triggers": ["next thing you know", "where does it end", "leads to", "opens the door"],
        "correction": "Evaluate each step's probability independently",
    },
    "hasty_generalization": {
        "name": "Hasty Generalization",
        "type": FallacyType.PRESUMPTION,
        "description": "Drawing broad conclusions from limited samples",
        "triggers": ["all", "every", "always", "never", "typical"],
        "correction": "Consider sample size and representativeness",
    },
    "circular_reasoning": {
        "name": "Circular Reasoning",
        "type": FallacyType.PRESUMPTION,
        "description": "Using the conclusion as a premise",
        "triggers": ["because it is", "that's just how it is", "it's true because"],
        "correction": "Provide independent evidence for claims",
    },
    "begging_question": {
        "name": "Begging the Question",
        "type": FallacyType.PRESUMPTION,
        "description": "Assuming what you're trying to prove",
        "triggers": ["obviously", "clearly", "everyone knows", "it goes without saying"],
        "correction": "Make implicit assumptions explicit and justify them",
    },
    
    # =========================================================================
    # FORMAL FALLACIES
    # =========================================================================
    "affirming_consequent": {
        "name": "Affirming the Consequent",
        "type": FallacyType.FORMAL,
        "description": "If A then B; B therefore A (invalid)",
        "triggers": ["since B happened", "because B is true", "B proves A"],
        "correction": "Multiple causes can lead to the same effect",
    },
    "denying_antecedent": {
        "name": "Denying the Antecedent",
        "type": FallacyType.FORMAL,
        "description": "If A then B; not A therefore not B (invalid)",
        "triggers": ["since A didn't happen", "without A", "A isn't true so"],
        "correction": "The consequent may still be true for other reasons",
    },
}


class ReasoningAnalyzer(PsychModel):
    """
    Analyzes reasoning patterns and detects fallacies.
    """
    
    def __init__(self, sensitivity: float = 0.5):
        """
        Initialize reasoning analyzer.
        
        Args:
            sensitivity: Detection sensitivity (0-1)
        """
        self.sensitivity = sensitivity
        self.fallacy_catalog = FALLACY_CATALOG
        self.detection_history: List[LogicalFallacy] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze reasoning in input data."""
        text = input_data.get("text", "")
        context = input_data.get("context", {})
        
        # Detect fallacies
        fallacies = self.detect_fallacies(text)
        
        # Analyze motivated reasoning
        motivated = self.detect_motivated_reasoning(
            text,
            identity_centrality=context.get("identity_centrality", 0.5),
            emotional_intensity=context.get("emotional_intensity", 0.5),
            social_reinforcement=context.get("social_reinforcement", 0.5),
            truth_alignment=context.get("truth_alignment", 0.5)
        )
        
        # Convert fallacies to bias matches for compatibility
        biases = [
            BiasMatch(
                name=f.name,
                category=BiasCategory.BELIEF,
                confidence=f.confidence,
                evidence=f.evidence,
                counter_strategy=f.correction
            )
            for f in fallacies
        ]
        
        return PsychOutput(
            biases=biases,
            emotions=[],
            behaviors=[],
            identity_markers=[],
            risk_factors=[
                f"Motivated reasoning score: {motivated['score']:.2f}"
            ] if motivated["score"] > 0.5 else [],
            confidence=0.7,
            raw_output={
                "fallacies": [f.__dict__ for f in fallacies],
                "motivated_reasoning": motivated,
            }
        )
    
    def detect_fallacies(self, text: str) -> List[LogicalFallacy]:
        """
        Detect logical fallacies in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of detected fallacies
        """
        detected = []
        text_lower = text.lower()
        
        for fallacy_id, fallacy_info in self.fallacy_catalog.items():
            confidence, evidence = self._check_fallacy(
                text_lower, text, fallacy_info
            )
            
            threshold = 1.0 - self.sensitivity
            
            if confidence >= threshold:
                fallacy = LogicalFallacy(
                    name=fallacy_info["name"],
                    type=fallacy_info["type"],
                    description=fallacy_info["description"],
                    evidence=evidence,
                    confidence=confidence,
                    correction=fallacy_info["correction"]
                )
                detected.append(fallacy)
                self.detection_history.append(fallacy)
        
        detected.sort(key=lambda x: x.confidence, reverse=True)
        return detected
    
    def _check_fallacy(
        self,
        text_lower: str,
        text_original: str,
        fallacy_info: Dict[str, Any]
    ) -> Tuple[float, List[str]]:
        """Check for a specific fallacy."""
        triggers = fallacy_info.get("triggers", [])
        evidence = []
        match_count = 0
        
        for trigger in triggers:
            if trigger.lower() in text_lower:
                match_count += 1
                idx = text_lower.find(trigger.lower())
                if idx >= 0:
                    start = max(0, idx - 30)
                    end = min(len(text_original), idx + len(trigger) + 30)
                    context = text_original[start:end].strip()
                    if context:
                        evidence.append(f"...{context}...")
        
        if match_count == 0:
            return 0.0, []
        
        confidence = min(match_count / len(triggers), 1.0) * 0.8
        return confidence, evidence[:3]
    
    def detect_motivated_reasoning(
        self,
        text: str,
        identity_centrality: float = 0.5,
        emotional_intensity: float = 0.5,
        social_reinforcement: float = 0.5,
        truth_alignment: float = 0.5
    ) -> Dict[str, Any]:
        """
        Detect motivated reasoning patterns.
        
        Uses the Belief Adoption Score (BAS) formula:
        BAS = (I × E) + (R × (1 - T))
        
        Args:
            text: Text to analyze
            identity_centrality: How central to identity (0-1)
            emotional_intensity: Emotional trigger level (0-1)
            social_reinforcement: Group reinforcement (0-1)
            truth_alignment: Alignment with evidence (0-1)
            
        Returns:
            Motivated reasoning analysis
        """
        # Calculate BAS
        bas = calculate_belief_adoption_score(
            identity_centrality,
            emotional_intensity,
            social_reinforcement,
            truth_alignment
        )
        
        # Detect linguistic markers of motivated reasoning
        markers = self._detect_motivated_markers(text.lower())
        
        return {
            "score": bas,
            "identity_component": identity_centrality * emotional_intensity,
            "social_component": social_reinforcement * (1 - truth_alignment),
            "markers": markers,
            "risk_level": "high" if bas > 0.7 else "moderate" if bas > 0.4 else "low",
            "interpretation": self._interpret_motivated_score(bas)
        }
    
    def _detect_motivated_markers(self, text: str) -> List[str]:
        """Detect linguistic markers of motivated reasoning."""
        markers = []
        
        marker_patterns = {
            "identity_fusion": ["we believe", "our group", "people like us", "our side"],
            "emotional_reasoning": ["i feel that", "my gut says", "i just know"],
            "dismissal": ["fake news", "they're lying", "propaganda", "agenda"],
            "certainty_inflation": ["absolutely", "definitely", "no doubt", "100%"],
            "group_loyalty": ["true believers", "real americans", "our people"],
        }
        
        for category, patterns in marker_patterns.items():
            for pattern in patterns:
                if pattern in text:
                    markers.append(f"{category}: '{pattern}'")
        
        return markers
    
    def _interpret_motivated_score(self, score: float) -> str:
        """Interpret motivated reasoning score."""
        if score > 0.8:
            return "Very high motivated reasoning - conclusions likely predetermined"
        elif score > 0.6:
            return "High motivated reasoning - significant bias toward desired conclusion"
        elif score > 0.4:
            return "Moderate motivated reasoning - some bias present"
        elif score > 0.2:
            return "Low motivated reasoning - relatively objective"
        else:
            return "Minimal motivated reasoning - highly objective analysis"
    
    def analyze_argument_structure(
        self,
        premises: List[str],
        conclusion: str
    ) -> Dict[str, Any]:
        """
        Analyze the structure of an argument.
        
        Args:
            premises: List of premises
            conclusion: The conclusion
            
        Returns:
            Argument structure analysis
        """
        analysis = {
            "premise_count": len(premises),
            "has_explicit_conclusion": bool(conclusion),
            "potential_issues": [],
            "strength": 0.5,
        }
        
        # Check for common structural issues
        if len(premises) < 2:
            analysis["potential_issues"].append(
                "Single premise - argument may be unsupported"
            )
            analysis["strength"] -= 0.1
        
        # Check each premise for fallacies
        all_fallacies = []
        for premise in premises:
            fallacies = self.detect_fallacies(premise)
            all_fallacies.extend(fallacies)
        
        if all_fallacies:
            analysis["potential_issues"].append(
                f"Found {len(all_fallacies)} potential fallacies in premises"
            )
            analysis["strength"] -= 0.1 * len(all_fallacies)
        
        # Check conclusion for fallacies
        conclusion_fallacies = self.detect_fallacies(conclusion)
        if conclusion_fallacies:
            analysis["potential_issues"].append(
                "Conclusion contains potential fallacies"
            )
            analysis["strength"] -= 0.15
        
        analysis["strength"] = max(analysis["strength"], 0.0)
        analysis["all_fallacies"] = [f.__dict__ for f in all_fallacies + conclusion_fallacies]
        
        return analysis
    
    def evaluate_evidence_quality(
        self,
        evidence: List[str],
        source_credibility: float = 0.5
    ) -> Dict[str, Any]:
        """
        Evaluate the quality of evidence.
        
        Args:
            evidence: List of evidence statements
            source_credibility: Credibility of sources (0-1)
            
        Returns:
            Evidence quality assessment
        """
        quality_factors = {
            "quantity": min(len(evidence) / 5, 1.0),
            "credibility": source_credibility,
            "diversity": 0.5,  # Would need source analysis
            "recency": 0.5,  # Would need date analysis
            "relevance": 0.5,  # Would need semantic analysis
        }
        
        # Check for weak evidence patterns
        weak_patterns = ["might", "could", "possibly", "some say", "it seems"]
        weak_count = 0
        for e in evidence:
            for pattern in weak_patterns:
                if pattern in e.lower():
                    weak_count += 1
                    break
        
        quality_factors["certainty"] = 1.0 - (weak_count / max(len(evidence), 1))
        
        # Calculate overall quality
        overall = sum(quality_factors.values()) / len(quality_factors)
        
        return {
            "overall_quality": overall,
            "factors": quality_factors,
            "interpretation": self._interpret_evidence_quality(overall),
            "weak_evidence_count": weak_count,
        }
    
    def _interpret_evidence_quality(self, quality: float) -> str:
        """Interpret evidence quality score."""
        if quality > 0.8:
            return "Strong evidence base"
        elif quality > 0.6:
            return "Moderate evidence - additional support recommended"
        elif quality > 0.4:
            return "Weak evidence - conclusions should be tentative"
        else:
            return "Very weak evidence - insufficient for conclusions"
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on reasoning examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "reasoning_analyzer",
            "sensitivity": self.sensitivity,
            "history_length": len(self.detection_history),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.detection_history = []
