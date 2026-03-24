"""
TrustPolicy - What Can Be Shown to Whom
========================================

Same decision. Different views. No contradictions.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Set
from enum import Enum


class Audience(Enum):
    """Target audience for explanation."""
    INTERNAL = "internal"       # System/developer
    ANALYST = "analyst"         # Technical analyst
    EXECUTIVE = "executive"     # Business decision maker
    LEGAL = "legal"             # Legal/compliance
    REGULATOR = "regulator"     # External regulator
    PUBLIC = "public"           # Public disclosure


class DetailDepth(Enum):
    """Level of detail allowed."""
    FULL = "full"               # Everything
    DETAILED = "detailed"       # Most details
    SUMMARY = "summary"         # Key points only
    MINIMAL = "minimal"         # Bare minimum
    REDACTED = "redacted"       # Heavily redacted


@dataclass
class RedactionRule:
    """A rule for what to redact."""
    field_pattern: str          # What to redact
    reason: str                 # Why
    replacement: str = "[REDACTED]"
    applies_to: Set[Audience] = field(default_factory=set)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern": self.field_pattern,
            "reason": self.reason,
            "applies_to": [a.value for a in self.applies_to],
        }


@dataclass
class AudiencePolicy:
    """Policy for a specific audience."""
    audience: Audience
    
    # What depth is allowed
    allowed_depth: DetailDepth = DetailDepth.SUMMARY
    
    # What sections are allowed
    allowed_sections: Set[str] = field(default_factory=lambda: {
        "conclusion", "confidence", "summary"
    })
    
    # What must be hidden
    hidden_sections: Set[str] = field(default_factory=set)
    
    # Redaction rules
    redactions: List[RedactionRule] = field(default_factory=list)
    
    # Formatting
    use_technical_language: bool = False
    include_numbers: bool = True
    include_charts: bool = False
    max_length: int = 1000
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "audience": self.audience.value,
            "depth": self.allowed_depth.value,
            "allowed_sections": list(self.allowed_sections),
            "hidden_sections": list(self.hidden_sections),
            "technical_language": self.use_technical_language,
        }


@dataclass
class TrustView:
    """An audience-specific view of a decision."""
    audience: Audience
    
    # Content
    conclusion: str = ""
    confidence_display: str = ""  # May be word or number
    summary: str = ""
    
    # Sections included
    sections: Dict[str, str] = field(default_factory=dict)
    
    # Redactions applied
    redactions_applied: int = 0
    
    # Warnings
    warnings: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "audience": self.audience.value,
            "conclusion": self.conclusion,
            "confidence": self.confidence_display,
            "summary": self.summary,
            "sections": list(self.sections.keys()),
            "redactions_applied": self.redactions_applied,
        }


class TrustPolicy:
    """
    Controls what can be shown to whom.
    
    Same decision. Different views. No contradictions.
    """
    
    def __init__(self):
        self.audience_policies: Dict[Audience, AudiencePolicy] = {}
        self._setup_default_policies()
    
    def _setup_default_policies(self):
        """Setup default audience policies."""
        # Internal - full access
        self.audience_policies[Audience.INTERNAL] = AudiencePolicy(
            audience=Audience.INTERNAL,
            allowed_depth=DetailDepth.FULL,
            allowed_sections={"all"},
            use_technical_language=True,
            include_numbers=True,
            include_charts=True,
            max_length=10000,
        )
        
        # Analyst - detailed access
        self.audience_policies[Audience.ANALYST] = AudiencePolicy(
            audience=Audience.ANALYST,
            allowed_depth=DetailDepth.DETAILED,
            allowed_sections={
                "conclusion", "confidence", "reasoning", "factors",
                "risks", "sensitivity", "counterfactual", "disagreement"
            },
            use_technical_language=True,
            include_numbers=True,
            include_charts=True,
            max_length=5000,
        )
        
        # Executive - summary level
        self.audience_policies[Audience.EXECUTIVE] = AudiencePolicy(
            audience=Audience.EXECUTIVE,
            allowed_depth=DetailDepth.SUMMARY,
            allowed_sections={
                "conclusion", "confidence", "summary", "top_factors",
                "major_risks", "recommendation"
            },
            hidden_sections={"reasoning_trace", "execution_path"},
            use_technical_language=False,
            include_numbers=True,
            include_charts=True,
            max_length=1000,
        )
        
        # Legal - detailed but careful
        self.audience_policies[Audience.LEGAL] = AudiencePolicy(
            audience=Audience.LEGAL,
            allowed_depth=DetailDepth.DETAILED,
            allowed_sections={
                "conclusion", "confidence", "reasoning", "factors",
                "risks", "escalation", "counterfactual", "disagreement",
                "policy_compliance"
            },
            use_technical_language=False,
            include_numbers=True,
            max_length=3000,
        )
        
        # Regulator - formal, complete
        self.audience_policies[Audience.REGULATOR] = AudiencePolicy(
            audience=Audience.REGULATOR,
            allowed_depth=DetailDepth.DETAILED,
            allowed_sections={
                "conclusion", "confidence", "methodology", "factors",
                "risks", "limitations", "policy_compliance", "audit_trail"
            },
            use_technical_language=False,
            include_numbers=True,
            max_length=5000,
            redactions=[
                RedactionRule(
                    field_pattern="internal_*",
                    reason="Internal implementation details",
                    applies_to={Audience.REGULATOR},
                )
            ],
        )
        
        # Public - minimal
        self.audience_policies[Audience.PUBLIC] = AudiencePolicy(
            audience=Audience.PUBLIC,
            allowed_depth=DetailDepth.MINIMAL,
            allowed_sections={"conclusion", "confidence", "summary"},
            hidden_sections={
                "reasoning_trace", "execution_path", "internal",
                "costs", "agent_details"
            },
            use_technical_language=False,
            include_numbers=False,  # Use words
            max_length=500,
        )
    
    def get_policy(self, audience: Audience) -> AudiencePolicy:
        """Get policy for audience."""
        return self.audience_policies.get(audience, self.audience_policies[Audience.PUBLIC])
    
    def set_policy(self, policy: AudiencePolicy):
        """Set policy for audience."""
        self.audience_policies[policy.audience] = policy
    
    def create_view(
        self,
        full_explanation: Dict[str, Any],
        audience: Audience,
    ) -> TrustView:
        """Create audience-appropriate view of explanation."""
        policy = self.get_policy(audience)
        
        view = TrustView(audience=audience)
        
        # Conclusion - always included
        view.conclusion = self._format_conclusion(
            full_explanation.get("conclusion", ""),
            policy
        )
        
        # Confidence
        confidence = full_explanation.get("confidence", 0.0)
        view.confidence_display = self._format_confidence(confidence, policy)
        
        # Summary
        if "summary" in policy.allowed_sections or "all" in policy.allowed_sections:
            view.summary = self._truncate(
                full_explanation.get("summary", ""),
                policy.max_length // 2
            )
        
        # Other sections
        for section, content in full_explanation.items():
            if self._is_allowed(section, policy):
                formatted = self._format_section(section, content, policy)
                if formatted:
                    view.sections[section] = formatted
                    view.redactions_applied += self._count_redactions(formatted)
        
        # Warnings
        view.warnings = self._generate_warnings(full_explanation, policy)
        
        return view
    
    def _is_allowed(self, section: str, policy: AudiencePolicy) -> bool:
        """Check if section is allowed for policy."""
        if section in policy.hidden_sections:
            return False
        if "all" in policy.allowed_sections:
            return True
        return section in policy.allowed_sections
    
    def _format_conclusion(self, conclusion: str, policy: AudiencePolicy) -> str:
        """Format conclusion for audience."""
        if policy.use_technical_language:
            return conclusion
        # Simplify for non-technical
        return conclusion.replace("likely", "probably").replace("significant", "important")
    
    def _format_confidence(self, confidence: float, policy: AudiencePolicy) -> str:
        """Format confidence for audience."""
        if policy.include_numbers:
            return f"{confidence:.0%}"
        
        # Use words for public
        if confidence >= 0.85:
            return "High"
        elif confidence >= 0.65:
            return "Moderate"
        elif confidence >= 0.4:
            return "Low"
        return "Insufficient"
    
    def _format_section(
        self,
        section: str,
        content: Any,
        policy: AudiencePolicy
    ) -> Optional[str]:
        """Format a section for audience."""
        if content is None:
            return None
        
        if isinstance(content, dict):
            content = str(content)
        elif isinstance(content, list):
            content = "\n".join(str(item) for item in content[:5])
        else:
            content = str(content)
        
        # Apply redactions
        for rule in policy.redactions:
            if policy.audience in rule.applies_to:
                # Simple pattern matching
                if rule.field_pattern.replace("*", "") in section.lower():
                    return rule.replacement
        
        # Truncate
        return self._truncate(content, policy.max_length // 4)
    
    def _truncate(self, text: str, max_len: int) -> str:
        """Truncate text to max length."""
        if len(text) <= max_len:
            return text
        return text[:max_len-3] + "..."
    
    def _count_redactions(self, text: str) -> int:
        """Count redactions in text."""
        return text.count("[REDACTED]")
    
    def _generate_warnings(
        self,
        explanation: Dict[str, Any],
        policy: AudiencePolicy
    ) -> List[str]:
        """Generate audience-appropriate warnings."""
        warnings = []
        
        confidence = explanation.get("confidence", 0.0)
        
        if confidence < 0.5:
            if policy.audience == Audience.EXECUTIVE:
                warnings.append("Confidence is below recommended threshold for action")
            elif policy.audience == Audience.LEGAL:
                warnings.append("Low confidence assessment - exercise caution in reliance")
        
        if explanation.get("escalated"):
            warnings.append("This assessment required human review")
        
        if explanation.get("disagreement_count", 0) > 0:
            warnings.append("Components disagreed on aspects of this assessment")
        
        return warnings


def create_trust_policy() -> TrustPolicy:
    """Factory function."""
    return TrustPolicy()
