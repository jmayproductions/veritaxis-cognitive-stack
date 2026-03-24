"""
DecisionSummary - Executive-Level Explanation
==============================================

What a human sees first.
No jargon. No math. No hedging language abuse.
If this can't be understood in 10 seconds, it fails.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class SystemStance(Enum):
    """System's epistemic stance."""
    ASSERT = "assert"       # High confidence, willing to stake claim
    CAUTIOUS = "cautious"   # Moderate confidence, hedged claim
    UNCERTAIN = "uncertain" # Low confidence, significant doubt
    ABSTAIN = "abstain"     # Insufficient confidence to claim


class RiskLevel(Enum):
    """Risk level."""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Factor:
    """A factor that influenced the decision."""
    name: str
    contribution: str  # "supporting", "opposing", "neutral"
    weight: float = 0.0  # 0-1
    explanation: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "factor": self.name,
            "contribution": self.contribution,
            "explanation": self.explanation,
        }


@dataclass
class Risk:
    """A risk associated with the decision."""
    name: str
    level: RiskLevel
    description: str
    mitigation: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "risk": self.name,
            "level": self.level.value,
            "description": self.description,
            "mitigation": self.mitigation,
        }


@dataclass
class DecisionSummary:
    """
    Executive-level decision summary.
    
    Rules:
    - No jargon
    - No math (confidence shown as words)
    - No hedging language abuse
    - Understandable in 10 seconds
    """
    summary_id: str
    request_id: str
    
    # The conclusion
    conclusion: str = ""
    conclusion_one_liner: str = ""
    
    # Confidence (human-readable)
    confidence_overall: float = 0.0
    confidence_label: str = ""  # "high", "moderate", "low"
    
    # System stance
    system_stance: SystemStance = SystemStance.CAUTIOUS
    stance_explanation: str = ""
    
    # Key factors
    top_factors: List[Factor] = field(default_factory=list)
    
    # Risks
    major_risks: List[Risk] = field(default_factory=list)
    
    # What to pay attention to
    key_caveats: List[str] = field(default_factory=list)
    
    # Action guidance
    recommended_action: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "conclusion": self.conclusion_one_liner or self.conclusion[:100],
            "confidence": self.confidence_label,
            "stance": self.system_stance.value,
            "top_factors": [f.to_dict() for f in self.top_factors[:3]],
            "major_risks": [r.to_dict() for r in self.major_risks[:3]],
            "caveats": self.key_caveats[:3],
        }
    
    def to_executive_brief(self) -> str:
        """Generate executive brief (10-second read)."""
        lines = []
        
        # Conclusion
        lines.append(f"**Conclusion:** {self.conclusion_one_liner or self.conclusion[:150]}")
        
        # Confidence
        lines.append(f"**Confidence:** {self.confidence_label.capitalize()}")
        
        # Stance
        stance_text = {
            SystemStance.ASSERT: "System is confident in this assessment.",
            SystemStance.CAUTIOUS: "System recommends caution with this assessment.",
            SystemStance.UNCERTAIN: "Significant uncertainty exists.",
            SystemStance.ABSTAIN: "System cannot make a reliable assessment.",
        }
        lines.append(f"**Stance:** {stance_text.get(self.system_stance, '')}")
        
        # Top factor
        if self.top_factors:
            lines.append(f"**Key Factor:** {self.top_factors[0].name}")
        
        # Top risk
        if self.major_risks:
            lines.append(f"**Key Risk:** {self.major_risks[0].name}")
        
        return "\n".join(lines)


class DecisionSummarizer:
    """Creates decision summaries from system outputs.
    
    HARDENING (Phase 2):
    - Validates and handles None/missing inputs gracefully (EXP-002)
    """
    
    def __init__(self):
        self._summary_counter = 0
    
    def summarize(
        self,
        request_id: str,
        conclusion: str,
        confidence: float,
        factors: Optional[List[Dict[str, Any]]] = None,
        risks: Optional[List[Dict[str, Any]]] = None,
        caveats: Optional[List[str]] = None,
    ) -> DecisionSummary:
        """Create a decision summary.
        
        HARDENING (Phase 2):
        - EXP-002: Handle None/missing conclusion gracefully
        """
        self._summary_counter += 1
        
        # EXP-002: Handle None conclusion gracefully
        if conclusion is None:
            conclusion = "(No conclusion available)"
        if not isinstance(conclusion, str):
            conclusion = str(conclusion)
        
        # EXP-002: Handle invalid confidence values
        if confidence is None or not isinstance(confidence, (int, float)):
            confidence = 0.0
        confidence = max(0.0, min(1.0, float(confidence)))  # Clamp to [0, 1]
        
        # EXP-002: Handle None request_id
        if request_id is None:
            request_id = ""
        if not isinstance(request_id, str):
            request_id = str(request_id)
        
        # Determine stance
        stance = self._determine_stance(confidence)
        
        # Determine confidence label
        label = self._confidence_to_label(confidence)
        
        # Build factors
        factor_list = []
        if factors:
            for f in factors[:5]:
                factor_list.append(Factor(
                    name=f.get("name", "Unknown"),
                    contribution=f.get("contribution", "neutral"),
                    weight=f.get("weight", 0.5),
                    explanation=f.get("explanation", ""),
                ))
        
        # Build risks
        risk_list = []
        if risks:
            for r in risks[:5]:
                risk_list.append(Risk(
                    name=r.get("name", "Unknown"),
                    level=RiskLevel(r.get("level", "moderate")),
                    description=r.get("description", ""),
                    mitigation=r.get("mitigation", ""),
                ))
        
        # Create one-liner
        one_liner = self._create_one_liner(conclusion, stance)
        
        return DecisionSummary(
            summary_id=f"SUM_{self._summary_counter:08d}",
            request_id=request_id,
            conclusion=conclusion,
            conclusion_one_liner=one_liner,
            confidence_overall=confidence,
            confidence_label=label,
            system_stance=stance,
            stance_explanation=self._stance_explanation(stance, confidence),
            top_factors=factor_list,
            major_risks=risk_list,
            key_caveats=caveats or [],
            recommended_action=self._recommend_action(stance),
        )
    
    def _determine_stance(self, confidence: float) -> SystemStance:
        if confidence >= 0.85:
            return SystemStance.ASSERT
        elif confidence >= 0.65:
            return SystemStance.CAUTIOUS
        elif confidence >= 0.4:
            return SystemStance.UNCERTAIN
        return SystemStance.ABSTAIN
    
    def _confidence_to_label(self, confidence: float) -> str:
        if confidence >= 0.85:
            return "high"
        elif confidence >= 0.65:
            return "moderate"
        elif confidence >= 0.4:
            return "low"
        return "insufficient"
    
    def _create_one_liner(self, conclusion: str, stance: SystemStance) -> str:
        prefix = {
            SystemStance.ASSERT: "",
            SystemStance.CAUTIOUS: "Likely: ",
            SystemStance.UNCERTAIN: "Possibly: ",
            SystemStance.ABSTAIN: "Unable to determine: ",
        }
        
        # Truncate if needed
        short = conclusion[:120] + "..." if len(conclusion) > 120 else conclusion
        return prefix.get(stance, "") + short
    
    def _stance_explanation(self, stance: SystemStance, confidence: float) -> str:
        explanations = {
            SystemStance.ASSERT: f"Confidence ({confidence:.0%}) exceeds threshold for assertion.",
            SystemStance.CAUTIOUS: f"Confidence ({confidence:.0%}) warrants caution.",
            SystemStance.UNCERTAIN: f"Confidence ({confidence:.0%}) indicates significant uncertainty.",
            SystemStance.ABSTAIN: f"Confidence ({confidence:.0%}) is below actionable threshold.",
        }
        return explanations.get(stance, "")
    
    def _recommend_action(self, stance: SystemStance) -> str:
        actions = {
            SystemStance.ASSERT: "Proceed with standard verification.",
            SystemStance.CAUTIOUS: "Review key factors before proceeding.",
            SystemStance.UNCERTAIN: "Seek additional information or expert review.",
            SystemStance.ABSTAIN: "Escalate to human decision-maker.",
        }
        return actions.get(stance, "")


def create_summarizer() -> DecisionSummarizer:
    """Factory function."""
    return DecisionSummarizer()
