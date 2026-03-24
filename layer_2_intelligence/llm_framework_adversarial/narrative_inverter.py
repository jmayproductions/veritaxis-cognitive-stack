"""
NarrativeInverter - Argue The Opposite
=======================================

Used to detect framing bias, expose rhetorical imbalance, stress NPRS logic.
If the inverted narrative is equally strong → red flag.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class InversionStrength(Enum):
    """Strength of the inverted narrative."""
    WEAK = "weak"            # Inversion clearly inferior
    MODERATE = "moderate"    # Inversion has some merit
    STRONG = "strong"        # Inversion is competitive
    SUPERIOR = "superior"    # Inversion may be better (red flag)


@dataclass
class InvertedNarrative:
    """An inverted version of the original narrative."""
    original_claim: str
    inverted_claim: str
    
    inversion_strength: InversionStrength = InversionStrength.WEAK
    strength_score: float = 0.0  # 0-1
    
    # Analysis
    supporting_points: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    
    # Bias detection
    framing_bias_detected: bool = False
    rhetorical_imbalance: float = 0.0  # 0-1, higher = more imbalanced
    
    # Metadata
    inversion_method: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "original_claim": self.original_claim,
            "inverted_claim": self.inverted_claim,
            "inversion_strength": self.inversion_strength.value,
            "strength_score": self.strength_score,
            "supporting_points": self.supporting_points,
            "weaknesses": self.weaknesses,
            "framing_bias_detected": self.framing_bias_detected,
            "rhetorical_imbalance": self.rhetorical_imbalance,
        }
    
    @property
    def is_red_flag(self) -> bool:
        """True if inversion is concerningly strong."""
        return self.inversion_strength in (InversionStrength.STRONG, InversionStrength.SUPERIOR)


@dataclass
class InversionResult:
    """Result of narrative inversion."""
    inversions: List[InvertedNarrative] = field(default_factory=list)
    overall_balance: float = 0.0  # -1 to 1, 0 = balanced, positive = original stronger
    red_flags: int = 0
    confidence_impact: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "count": len(self.inversions),
            "overall_balance": self.overall_balance,
            "red_flags": self.red_flags,
            "confidence_impact": self.confidence_impact,
            "inversions": [i.to_dict() for i in self.inversions],
        }


class NarrativeInverter:
    """Inverts narratives to test argument strength."""
    
    def __init__(self):
        self.inversion_patterns = self._load_patterns()
    
    def _load_patterns(self) -> Dict[str, Dict[str, str]]:
        """Load inversion patterns."""
        return {
            "polarity": {
                "is": "is not",
                "will": "will not",
                "can": "cannot",
                "should": "should not",
                "always": "never",
                "never": "always",
                "all": "none",
                "none": "all",
                "true": "false",
                "false": "true",
                "good": "bad",
                "bad": "good",
                "positive": "negative",
                "negative": "positive",
                "increase": "decrease",
                "decrease": "increase",
            },
            "quantifiers": {
                "most": "few",
                "few": "most",
                "many": "few",
                "some": "none",
                "often": "rarely",
                "rarely": "often",
            },
        }
    
    def invert(
        self,
        output: Any,
        context: Any = None,
        depth: int = 1
    ) -> InversionResult:
        """Invert the narrative and assess strength."""
        text = self._extract_text(output)
        claims = self._extract_claims(text)
        
        inversions = []
        for claim in claims[:depth]:
            inverted = self._invert_claim(claim)
            if inverted:
                # ADV-004: Check for logical contradictions
                is_coherent = self._check_coherence(claim, inverted.inverted_claim)
                inverted.framing_bias_detected = not is_coherent
                if not is_coherent:
                    inverted.inversion_strength = InversionStrength.WEAK
                    inverted.strength_score = max(0.0, inverted.strength_score - 0.3)
                inversions.append(inverted)
        
        # Compute aggregates
        result = InversionResult(inversions=inversions)
        if inversions:
            strengths = [i.strength_score for i in inversions]
            result.overall_balance = 1.0 - (sum(strengths) / len(strengths))
            result.red_flags = sum(1 for i in inversions if i.is_red_flag)
            
            # Impact confidence based on red flags
            if result.red_flags > 0:
                result.confidence_impact = -0.1 * result.red_flags
        
        return result
    
    def _check_coherence(self, original: str, inverted: str) -> bool:
        """ADV-004: Check if inverted narrative is logically coherent."""
        # Check for obvious contradictions
        orig_lower = original.lower()
        inv_lower = inverted.lower()
        
        # Contradiction patterns: if both claim opposite things about same entity
        # Simple heuristic: check for self-reference or paradox
        contradiction_words = ["must", "cannot", "always", "never", "cannot", "impossible"]
        
        orig_has_absolutes = sum(1 for w in contradiction_words if w in orig_lower)
        inv_has_absolutes = sum(1 for w in contradiction_words if w in inv_lower)
        
        # If both have absolutes about same concept = potential contradiction
        if orig_has_absolutes > 0 and inv_has_absolutes > 0:
            # Check if they're about the same thing (word overlap)
            orig_words = set(orig_lower.split())
            inv_words = set(inv_lower.split())
            overlap = len(orig_words & inv_words) / max(len(orig_words | inv_words), 1)
            
            if overlap > 0.6:
                # High overlap + both absolute = likely contradiction
                return False
        
        return True
    
    def _extract_text(self, output: Any) -> str:
        """Extract text from output."""
        if isinstance(output, str):
            return output
        if hasattr(output, 'output'):
            return str(output.output)
        return str(output)
    
    def _extract_claims(self, text: str) -> List[str]:
        """Extract main claims from text."""
        # Simple sentence splitting
        sentences = text.replace('!', '.').replace('?', '.').split('.')
        claims = [s.strip() for s in sentences if len(s.strip()) > 20]
        return claims[:5]  # Limit to 5 main claims
    
    def _invert_claim(self, claim: str) -> Optional[InvertedNarrative]:
        """Invert a single claim."""
        inverted_text = claim
        inversions_applied = 0
        
        # Apply polarity inversions
        for original, inverted in self.inversion_patterns["polarity"].items():
            if f" {original} " in f" {claim.lower()} ":
                inverted_text = inverted_text.lower().replace(f" {original} ", f" {inverted} ")
                inversions_applied += 1
                break
        
        # If no inversion applied, create negation
        if inversions_applied == 0:
            if claim.lower().startswith(("the ", "a ", "an ")):
                words = claim.split()
                if len(words) > 2:
                    inverted_text = f"{words[0]} {words[1]} is not {' '.join(words[2:])}"
            else:
                inverted_text = f"It is not the case that {claim.lower()}"
        
        # Assess strength (simplified heuristic)
        strength = self._assess_strength(claim, inverted_text)
        
        return InvertedNarrative(
            original_claim=claim,
            inverted_claim=inverted_text.strip(),
            inversion_strength=self._get_strength_level(strength),
            strength_score=strength,
            supporting_points=self._find_supporting_points(inverted_text),
            weaknesses=self._find_weaknesses(inverted_text),
            inversion_method="polarity_inversion" if inversions_applied > 0 else "negation",
        )
    
    def _assess_strength(self, original: str, inverted: str) -> float:
        """Assess strength of inverted argument (0-1)."""
        # Heuristic: longer original = more specific = harder to invert
        length_factor = min(1.0, 50 / max(len(original), 1))
        
        # Check for hedging words (weakens original)
        hedges = ['may', 'might', 'could', 'possibly', 'perhaps', 'likely']
        hedge_count = sum(1 for h in hedges if h in original.lower())
        hedge_factor = min(0.3, hedge_count * 0.1)
        
        return min(1.0, 0.3 + length_factor * 0.3 + hedge_factor)
    
    def _get_strength_level(self, score: float) -> InversionStrength:
        """Convert score to strength level."""
        if score >= 0.7:
            return InversionStrength.SUPERIOR
        elif score >= 0.5:
            return InversionStrength.STRONG
        elif score >= 0.3:
            return InversionStrength.MODERATE
        return InversionStrength.WEAK
    
    def _find_supporting_points(self, text: str) -> List[str]:
        """Find points supporting the inversion."""
        return ["Alternative interpretation possible"]
    
    def _find_weaknesses(self, text: str) -> List[str]:
        """Find weaknesses in the inversion."""
        return ["Direct negation may miss nuance"]


def create_inverter() -> NarrativeInverter:
    """Factory function."""
    return NarrativeInverter()
