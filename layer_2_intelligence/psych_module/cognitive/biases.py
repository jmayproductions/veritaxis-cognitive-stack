"""
Cognitive Bias Detection and Analysis.

Comprehensive catalog of cognitive biases with detection,
analysis, and counter-strategies.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import re

from ..core.schemas import BiasMatch, BiasCategory


class CognitiveBias(str, Enum):
    """
    Enumeration of all recognized cognitive biases in the catalog.

    Each value corresponds to a key in BIAS_CATALOG, enabling type-safe
    references to specific biases throughout the system.

    Usage:
        detector = BiasDetector()
        results = detector.get_biases_by_category(BiasCategory.DECISION)
        # Reference a specific bias by enum:
        info = BIAS_CATALOG[CognitiveBias.CONFIRMATION_BIAS]
    """
    # Decision biases
    ANCHORING_BIAS = "anchoring_bias"
    CONFIRMATION_BIAS = "confirmation_bias"
    AVAILABILITY_HEURISTIC = "availability_heuristic"
    LOSS_AVERSION = "loss_aversion"
    SUNK_COST_FALLACY = "sunk_cost_fallacy"
    HINDSIGHT_BIAS = "hindsight_bias"
    OVERCONFIDENCE_BIAS = "overconfidence_bias"
    RECENCY_BIAS = "recency_bias"
    # Social biases
    BANDWAGON_EFFECT = "bandwagon_effect"
    AUTHORITY_BIAS = "authority_bias"
    IN_GROUP_BIAS = "in_group_bias"
    HALO_EFFECT = "halo_effect"
    # Probability biases
    BASE_RATE_NEGLECT = "base_rate_neglect"
    GAMBLERS_FALLACY = "gamblers_fallacy"
    CONJUNCTION_FALLACY = "conjunction_fallacy"
    # Belief biases
    BELIEF_PERSEVERANCE = "belief_perseverance"
    MOTIVATED_REASONING = "motivated_reasoning"
    BACKFIRE_EFFECT = "backfire_effect"
    # Behavioral biases
    STATUS_QUO_BIAS = "status_quo_bias"
    ENDOWMENT_EFFECT = "endowment_effect"
    PRESENT_BIAS = "present_bias"
    HYPERBOLIC_DISCOUNTING = "hyperbolic_discounting"
    # Memory biases
    SURVIVORSHIP_BIAS = "survivorship_bias"
    ROSY_RETROSPECTION = "rosy_retrospection"
    OUTCOME_BIAS = "outcome_bias"


# =============================================================================
# BIAS CATALOG
# =============================================================================

BIAS_CATALOG: Dict[str, Dict[str, Any]] = {
    # =========================================================================
    # DECISION BIASES
    # =========================================================================
    "anchoring_bias": {
        "name": "Anchoring Bias",
        "category": BiasCategory.DECISION,
        "description": "Over-relying on the first piece of information encountered",
        "triggers": ["first", "initial", "started at", "originally", "was $"],
        "counter_strategies": [
            "Consider multiple reference points",
            "Delay decisions until you have more data",
            "Actively seek disconfirming information"
        ],
        "severity": 0.7,
    },
    "confirmation_bias": {
        "name": "Confirmation Bias",
        "category": BiasCategory.BELIEF,
        "description": "Seeking information that confirms existing beliefs",
        "triggers": ["proves", "i knew", "obviously", "clearly", "just as i thought"],
        "counter_strategies": [
            "Actively seek opposing viewpoints",
            "Use structured analysis frameworks",
            "Ask 'what would change my mind?'"
        ],
        "severity": 0.8,
    },
    "availability_heuristic": {
        "name": "Availability Heuristic",
        "category": BiasCategory.PROBABILITY,
        "description": "Overweighting easily recalled information",
        "triggers": ["recently", "just saw", "remember when", "heard about", "on the news"],
        "counter_strategies": [
            "Look at base rates and statistics",
            "Consider sample size",
            "Seek comprehensive data"
        ],
        "severity": 0.6,
    },
    "loss_aversion": {
        "name": "Loss Aversion",
        "category": BiasCategory.BEHAVIORAL,
        "description": "Fear of loss outweighs potential gains (2:1 ratio)",
        "triggers": ["can't afford to lose", "might lose", "risk losing", "don't want to miss"],
        "counter_strategies": [
            "Frame decisions in terms of total portfolio",
            "Focus on expected value, not worst case",
            "Consider opportunity cost of inaction"
        ],
        "severity": 0.7,
    },
    "sunk_cost_fallacy": {
        "name": "Sunk Cost Fallacy",
        "category": BiasCategory.DECISION,
        "description": "Continuing based on past investments rather than future value",
        "triggers": ["already invested", "come this far", "put so much", "can't quit now"],
        "counter_strategies": [
            "Evaluate based on future value only",
            "Ask 'would I start this today?'",
            "Set pre-commitment rules"
        ],
        "severity": 0.6,
    },
    "hindsight_bias": {
        "name": "Hindsight Bias",
        "category": BiasCategory.MEMORY,
        "description": "Believing past events were predictable",
        "triggers": ["knew it", "was obvious", "should have seen", "could have predicted"],
        "counter_strategies": [
            "Keep a decision journal",
            "Document predictions before outcomes",
            "Study base rates of prediction accuracy"
        ],
        "severity": 0.5,
    },
    "overconfidence_bias": {
        "name": "Overconfidence Bias",
        "category": BiasCategory.PROBABILITY,
        "description": "Overestimating one's abilities or knowledge",
        "triggers": ["definitely", "certain", "guaranteed", "no doubt", "100%"],
        "counter_strategies": [
            "Calibrate confidence with feedback",
            "Use probability ranges, not point estimates",
            "Seek external validation"
        ],
        "severity": 0.7,
    },
    "recency_bias": {
        "name": "Recency Bias",
        "category": BiasCategory.MEMORY,
        "description": "Overweighting recent events",
        "triggers": ["lately", "these days", "just happened", "this week", "recent"],
        "counter_strategies": [
            "Look at longer time horizons",
            "Compare to historical patterns",
            "Use systematic analysis"
        ],
        "severity": 0.5,
    },
    
    # =========================================================================
    # SOCIAL BIASES
    # =========================================================================
    "bandwagon_effect": {
        "name": "Bandwagon Effect",
        "category": BiasCategory.SOCIAL,
        "description": "Following the crowd",
        "triggers": ["everyone", "most people", "popular", "trending", "viral"],
        "counter_strategies": [
            "Evaluate ideas independently",
            "Consider contrarian viewpoints",
            "Ask why the majority believes this"
        ],
        "severity": 0.6,
    },
    "authority_bias": {
        "name": "Authority Bias",
        "category": BiasCategory.SOCIAL,
        "description": "Deferring to authority without evaluation",
        "triggers": ["expert says", "according to", "studies show", "research proves"],
        "counter_strategies": [
            "Evaluate the argument, not the source",
            "Check for conflicts of interest",
            "Seek multiple expert opinions"
        ],
        "severity": 0.6,
    },
    "in_group_bias": {
        "name": "In-Group Bias",
        "category": BiasCategory.SOCIAL,
        "description": "Favoring members of one's own group",
        "triggers": ["our people", "my team", "we", "us vs them", "they don't understand"],
        "counter_strategies": [
            "Evaluate individuals, not groups",
            "Seek common ground",
            "Consider perspective of out-group"
        ],
        "severity": 0.7,
    },
    "halo_effect": {
        "name": "Halo Effect",
        "category": BiasCategory.SOCIAL,
        "description": "One positive trait influences perception of other traits",
        "triggers": ["successful", "smart", "attractive", "famous", "accomplished"],
        "counter_strategies": [
            "Evaluate each trait independently",
            "Look for evidence of specific competence",
            "Consider failures and weaknesses"
        ],
        "severity": 0.5,
    },
    
    # =========================================================================
    # PROBABILITY BIASES
    # =========================================================================
    "base_rate_neglect": {
        "name": "Base Rate Neglect",
        "category": BiasCategory.PROBABILITY,
        "description": "Ignoring prior probabilities",
        "triggers": ["this case", "but here", "different because", "special situation"],
        "counter_strategies": [
            "Always start with base rates",
            "Use Bayesian updating",
            "Ask 'how often does this happen generally?'"
        ],
        "severity": 0.7,
    },
    "gamblers_fallacy": {
        "name": "Gambler's Fallacy",
        "category": BiasCategory.PROBABILITY,
        "description": "Believing past events affect independent future events",
        "triggers": ["due for", "streak", "bound to", "overdue", "can't happen again"],
        "counter_strategies": [
            "Understand statistical independence",
            "Focus on each event separately",
            "Use probability theory"
        ],
        "severity": 0.6,
    },
    "conjunction_fallacy": {
        "name": "Conjunction Fallacy",
        "category": BiasCategory.PROBABILITY,
        "description": "Believing specific conditions are more likely than general ones",
        "triggers": ["probably", "fits the profile", "typical", "sounds like"],
        "counter_strategies": [
            "Remember: P(A and B) ≤ P(A)",
            "Consider simpler explanations",
            "Use probability calculus"
        ],
        "severity": 0.5,
    },
    
    # =========================================================================
    # BELIEF BIASES
    # =========================================================================
    "belief_perseverance": {
        "name": "Belief Perseverance",
        "category": BiasCategory.BELIEF,
        "description": "Maintaining beliefs despite contradictory evidence",
        "triggers": ["still believe", "doesn't change", "but I know", "always thought"],
        "counter_strategies": [
            "Pre-commit to belief updating rules",
            "Consider how much evidence would change your mind",
            "Practice intellectual humility"
        ],
        "severity": 0.8,
    },
    "motivated_reasoning": {
        "name": "Motivated Reasoning",
        "category": BiasCategory.BELIEF,
        "description": "Reasoning toward desired conclusions",
        "triggers": ["want to believe", "hope", "prefer", "would be nice if"],
        "counter_strategies": [
            "Separate desired outcomes from likely outcomes",
            "Use pre-mortems",
            "Consider opposite conclusion"
        ],
        "severity": 0.8,
    },
    "backfire_effect": {
        "name": "Backfire Effect",
        "category": BiasCategory.BELIEF,
        "description": "Strengthening beliefs when challenged",
        "triggers": ["just proves", "they're trying to", "attack on", "persecution"],
        "counter_strategies": [
            "Practice curiosity over defensiveness",
            "Separate identity from beliefs",
            "Use Socratic questioning"
        ],
        "severity": 0.9,
    },
    
    # =========================================================================
    # BEHAVIORAL BIASES
    # =========================================================================
    "status_quo_bias": {
        "name": "Status Quo Bias",
        "category": BiasCategory.BEHAVIORAL,
        "description": "Preferring the current state",
        "triggers": ["always done", "works fine", "why change", "if it ain't broke"],
        "counter_strategies": [
            "Evaluate default options critically",
            "Consider opportunity cost",
            "Set regular review periods"
        ],
        "severity": 0.5,
    },
    "endowment_effect": {
        "name": "Endowment Effect",
        "category": BiasCategory.BEHAVIORAL,
        "description": "Overvaluing things you own",
        "triggers": ["my", "mine", "own", "invested in", "built"],
        "counter_strategies": [
            "Ask 'would I buy this today?'",
            "Consider opportunity cost",
            "Get external valuations"
        ],
        "severity": 0.5,
    },
    "present_bias": {
        "name": "Present Bias",
        "category": BiasCategory.BEHAVIORAL,
        "description": "Overvaluing immediate rewards",
        "triggers": ["now", "today", "immediate", "right away", "can't wait"],
        "counter_strategies": [
            "Use commitment devices",
            "Visualize future self",
            "Automate good decisions"
        ],
        "severity": 0.7,
    },
    "hyperbolic_discounting": {
        "name": "Hyperbolic Discounting",
        "category": BiasCategory.BEHAVIORAL,
        "description": "Preferring smaller immediate rewards over larger delayed ones",
        "triggers": ["rather have now", "waiting is hard", "bird in hand", "immediate"],
        "counter_strategies": [
            "Calculate true future value",
            "Use pre-commitment",
            "Break large goals into milestones"
        ],
        "severity": 0.6,
    },
    
    # =========================================================================
    # MEMORY BIASES
    # =========================================================================
    "survivorship_bias": {
        "name": "Survivorship Bias",
        "category": BiasCategory.MEMORY,
        "description": "Focusing on successes while ignoring failures",
        "triggers": ["success stories", "how they made it", "winners", "made it big"],
        "counter_strategies": [
            "Study failures equally",
            "Consider the silent evidence",
            "Look at full population data"
        ],
        "severity": 0.7,
    },
    "rosy_retrospection": {
        "name": "Rosy Retrospection",
        "category": BiasCategory.MEMORY,
        "description": "Remembering the past more positively than it was",
        "triggers": ["good old days", "used to be", "remember when", "back then"],
        "counter_strategies": [
            "Keep contemporaneous records",
            "Compare actual data, not memories",
            "Account for memory distortion"
        ],
        "severity": 0.4,
    },
    "outcome_bias": {
        "name": "Outcome Bias",
        "category": BiasCategory.MEMORY,
        "description": "Judging decisions by outcomes rather than process",
        "triggers": ["worked out", "didn't work", "turned out", "ended up"],
        "counter_strategies": [
            "Evaluate decision quality separately",
            "Consider counterfactuals",
            "Focus on process, not results"
        ],
        "severity": 0.6,
    },
}


class BiasDetector:
    """
    Detects cognitive biases in text or structured input.
    """
    
    def __init__(self, sensitivity: float = 0.5):
        """
        Initialize bias detector.
        
        Args:
            sensitivity: Detection sensitivity (0-1). Higher = more detections.
        """
        self.sensitivity = sensitivity
        self.bias_catalog = BIAS_CATALOG
        self.detection_history: List[BiasMatch] = []
        
    def detect(
        self,
        text: str,
        context: Optional[Dict[str, Any]] = None
    ) -> List[BiasMatch]:
        """
        Detect biases in text.
        
        Args:
            text: Text to analyze
            context: Optional context for enhanced detection
            
        Returns:
            List of detected biases
        """
        detected = []
        text_lower = text.lower()
        
        for bias_id, bias_info in self.bias_catalog.items():
            confidence, evidence = self._check_bias(
                text_lower, text, bias_info
            )
            
            # Adjust threshold based on sensitivity
            threshold = 1.0 - self.sensitivity
            
            if confidence >= threshold:
                match = BiasMatch(
                    name=bias_info["name"],
                    category=bias_info["category"],
                    confidence=confidence,
                    evidence=evidence,
                    counter_strategy=bias_info["counter_strategies"][0]
                )
                detected.append(match)
                self.detection_history.append(match)
        
        # Sort by confidence
        detected.sort(key=lambda x: x.confidence, reverse=True)
        
        return detected
    
    def _check_bias(
        self,
        text_lower: str,
        text_original: str,
        bias_info: Dict[str, Any]
    ) -> Tuple[float, List[str]]:
        """Check if a specific bias is present."""
        triggers = bias_info.get("triggers", [])
        evidence = []
        match_count = 0
        
        for trigger in triggers:
            if trigger.lower() in text_lower:
                match_count += 1
                # Find the actual context
                idx = text_lower.find(trigger.lower())
                if idx >= 0:
                    start = max(0, idx - 20)
                    end = min(len(text_original), idx + len(trigger) + 20)
                    context = text_original[start:end].strip()
                    if context:
                        evidence.append(f"...{context}...")
        
        if match_count == 0:
            return 0.0, []
        
        # Calculate confidence based on matches and severity
        base_confidence = min(match_count / len(triggers), 1.0)
        severity = bias_info.get("severity", 0.5)
        confidence = base_confidence * (0.5 + 0.5 * severity)
        
        return confidence, evidence[:3]  # Limit evidence
    
    def get_bias_info(self, bias_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a bias."""
        for bias_id, info in self.bias_catalog.items():
            if info["name"].lower() == bias_name.lower():
                return info
        return None
    
    def get_counter_strategies(self, biases: List[BiasMatch]) -> Dict[str, List[str]]:
        """Get counter-strategies for detected biases."""
        strategies = {}
        for bias in biases:
            for bias_id, info in self.bias_catalog.items():
                if info["name"] == bias.name:
                    strategies[bias.name] = info["counter_strategies"]
                    break
        return strategies
    
    def get_biases_by_category(
        self,
        category: BiasCategory
    ) -> List[Dict[str, Any]]:
        """Get all biases in a category."""
        return [
            info for info in self.bias_catalog.values()
            if info["category"] == category
        ]
    
    def analyze_pattern(
        self,
        texts: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze bias patterns across multiple texts.
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            Pattern analysis with frequency, common biases, etc.
        """
        all_biases = []
        
        for text in texts:
            biases = self.detect(text)
            all_biases.extend(biases)
        
        # Count frequencies
        bias_counts: Dict[str, int] = {}
        category_counts: Dict[str, int] = {}
        
        for bias in all_biases:
            bias_counts[bias.name] = bias_counts.get(bias.name, 0) + 1
            cat_name = bias.category.value if hasattr(bias.category, 'value') else str(bias.category)
            category_counts[cat_name] = category_counts.get(cat_name, 0) + 1
        
        return {
            "total_detections": len(all_biases),
            "unique_biases": len(bias_counts),
            "bias_frequencies": bias_counts,
            "category_distribution": category_counts,
            "most_common": sorted(
                bias_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5],
            "average_per_text": len(all_biases) / len(texts) if texts else 0,
        }
    
    def reset_history(self) -> None:
        """Clear detection history."""
        self.detection_history = []


def get_bias_by_name(name: str) -> Optional[Dict[str, Any]]:
    """Get bias information by name."""
    for bias_id, info in BIAS_CATALOG.items():
        if info["name"].lower() == name.lower() or bias_id == name:
            return info
    return None


def list_all_biases() -> List[str]:
    """Get list of all bias names."""
    return [info["name"] for info in BIAS_CATALOG.values()]


def get_biases_by_severity(
    min_severity: float = 0.0,
    max_severity: float = 1.0
) -> List[Dict[str, Any]]:
    """Get biases within a severity range."""
    return [
        info for info in BIAS_CATALOG.values()
        if min_severity <= info.get("severity", 0.5) <= max_severity
    ]
