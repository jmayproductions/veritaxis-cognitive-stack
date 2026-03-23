import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

@dataclass
class BiasCheckResult:
    framing_bias: bool
    omission_detected: bool
    sentiment_skew: str # "negative" | "neutral" | "positive"
    symmetry_violation: bool
    bias_score: float
    details: Dict[str, Any] = field(default_factory=dict)

class BiasCheckAgent:
    """
    BiasCheck — Narrative Shape & Framing Analysis
    
    Evaluate how the story is told, not whether it is “right”.
    Detect: Framing bias, Omission bias, Selective sourcing, 
    Emotional amplification, Language intensity drift, Asymmetric standards.
    """
    
    def __init__(self):
        self.name = "BiasCheck"
        
    # Enhanced pattern libraries
    loaded_language = {
        "negative": ["destroy", "devastate", "catastrophe", "disaster", "horrific", 
                    "nightmare", "crisis", "collapse", "fail", "brutal", "savage",
                    "attack", "threaten", "danger", "terror", "corrupt"],
        "positive": ["triumph", "victory", "success", "excellent", "perfect",
                    "amazing", "brilliant", "glorious", "wonderful", "heroic",
                    "extraordinary", "magnificent", "exceptional"]
    }
    
    absolutist_markers = ["always", "never", "everyone", "nobody", "all", 
                          "none", "every", "only", "impossible", "certain",
                          "absolutely", "completely", "entirely"]
    
    symmetry_violations = ["unlike them", "unique right", "special case",
                           "exception", "different standard", "they don't",
                           "we deserve", "they should"]
    
    omission_signals = ["however", "but", "although", "despite", "yet",
                        "on the other hand", "in contrast", "nevertheless"]
    
    def analyze(self, text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze text for narrative bias using enhanced NLP techniques.
        """
        context = context or {}
        text_lower = text.lower()
        words = text_lower.split()
        word_count = len(words)
        
        # 1. Detect framing bias (absolutist language)
        absolutist_count = sum(1 for marker in self.absolutist_markers if marker in text_lower)
        framing_bias = absolutist_count > 0
        
        # 2. Detect omission patterns
        omission_detected = self._detect_omission(text_lower, word_count)
        
        # 3. Analyze sentiment skew with intensity
        sentiment_skew, emotional_intensity = self._analyze_sentiment(text_lower)
        
        # 4. Detect symmetry violations
        symmetry_violation = any(marker in text_lower for marker in self.symmetry_violations)
        
        # 5. Count loaded language
        loaded_language_count = self._count_loaded_language(text_lower)
        
        # 6. Analyze source balance (if sources provided in context)
        source_balance = self._analyze_source_balance(context)
        
        # 7. Calculate comprehensive bias score
        bias_score = self._calculate_bias_score(
            framing_bias, symmetry_violation, emotional_intensity,
            loaded_language_count, source_balance, word_count
        )
        
        result = BiasCheckResult(
            framing_bias=framing_bias,
            omission_detected=omission_detected,
            sentiment_skew=sentiment_skew,
            symmetry_violation=symmetry_violation,
            bias_score=bias_score,
            details={
                "analyzed_length": word_count,
                "absolutist_markers": absolutist_count,
                "loaded_language_count": loaded_language_count,
                "emotional_intensity": emotional_intensity,
                "source_balance": source_balance,
                "has_context": bool(context)
            }
        )
        
        return {
            "biascheck": {
                "framing_bias": result.framing_bias,
                "omission_detected": result.omission_detected,
                "sentiment_skew": result.sentiment_skew,
                "symmetry_violation": result.symmetry_violation,
                "bias_score": result.bias_score,
                "loaded_language_count": loaded_language_count,
                "emotional_intensity": emotional_intensity,
                "source_balance": source_balance,
                "confidence": min(0.85, 0.5 + (word_count / 200))
            }
        }
    
    def _detect_omission(self, text_lower: str, word_count: int) -> bool:
        """Detect potential information omission"""
        if word_count < 20:
            return True  # Too short for complete analysis
        
        # Check for missing counterpoints
        omission_signal_count = sum(1 for signal in self.omission_signals 
                                   if signal in text_lower)
        
        # If no contrasting perspectives mentioned
        return omission_signal_count == 0 and word_count > 50
    
    def _analyze_sentiment(self, text_lower: str) -> tuple[str, float]:
        """Analyze sentiment with intensity measurement"""
        negative_count = sum(1 for word in self.loaded_language["negative"] 
                           if word in text_lower)
        positive_count = sum(1 for word in self.loaded_language["positive"] 
                           if word in text_lower)
        
        total_emotional = negative_count + positive_count
        
        if total_emotional == 0:
            return "neutral", 0.0
        
        # Determine dominant sentiment
        if negative_count > positive_count * 1.5:
            sentiment = "negative"
            intensity = min(1.0, negative_count / 5.0)
        elif positive_count > negative_count * 1.5:
            sentiment = "positive"
            intensity = min(1.0, positive_count / 5.0)
        else:
            sentiment = "mixed"
            intensity = min(1.0, total_emotional / 10.0)
        
        return sentiment, intensity
    
    def _count_loaded_language(self, text_lower: str) -> int:
        """Count instances of emotionally loaded language"""
        count = 0
        for word_list in self.loaded_language.values():
            count += sum(1 for word in word_list if word in text_lower)
        return count
    
    def _analyze_source_balance(self, context: Dict[str, Any]) -> float:
        """Analyze balance of sources (1.0 = balanced, 0.0 = one-sided)"""
        sources = context.get("sources", [])
        if not sources:
            return 0.5  # Unknown
        
        # Count unique source perspectives
        perspectives = set(s.get("perspective", "unknown") for s in sources)
        
        # Balanced if multiple perspectives
        if len(perspectives) > 1:
            return min(1.0, len(perspectives) / 3.0)
        else:
            return 0.2  # Single perspective
    
    def _calculate_bias_score(self, framing_bias: bool, symmetry_violation: bool,
                              emotional_intensity: float, loaded_count: int,
                              source_balance: float, word_count: int) -> float:
        """Calculate comprehensive bias score (0-1)"""
        score = 0.0
        
        # Framing bias contribution
        if framing_bias:
            score += 0.25
        
        # Symmetry violation (higher weight)
        if symmetry_violation:
            score += 0.35
        
        # Emotional intensity
        score += emotional_intensity * 0.20
        
        # Loaded language density
        if word_count > 0:
            density = loaded_count / (word_count / 10)  # Per 10 words
            score += min(0.15, density * 0.15)
        
        # Source imbalance
        score += (1.0 - source_balance) * 0.05
        
        return min(1.0, score)
