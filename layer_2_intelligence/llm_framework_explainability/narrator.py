"""
Human-Readable Narration Engine

Converts structured decision data into natural language explanations.
Focuses on narration logic for decision transparency.
"""

from typing import Dict, Any, List, Optional

try:
    # Try relative import first (when used as part of package)
    from .decision_core import (
        DecisionPath,
        Alternative,
        ConfidenceScore,
        RiskFlag,
        ConfidenceLevel,
        RiskLevel,
        RiskCategory,
        RejectionReason,
        UncertaintyType
    )
except ImportError:
    # Fall back to absolute import (when loaded directly)
    from decision_core import (
        DecisionPath,
        Alternative,
        ConfidenceScore,
        RiskFlag,
        ConfidenceLevel,
        RiskLevel,
        RiskCategory,
        RejectionReason,
        UncertaintyType
    )


class ExplanationNarrator:
    """
    Generates human-readable narratives from decision paths
    
    Focuses on clear, honest communication about:
    - What was decided and why
    - What alternatives existed and why they were rejected
    - How confident the system is and where uncertainty exists
    - What risks were identified
    """
    
    def __init__(self, verbosity: str = "standard"):
        """
        Initialize narrator
        
        Args:
            verbosity: Level of detail ("brief", "standard", "detailed")
        """
        self.verbosity = verbosity
    
    def narrate_full_decision(self, decision_path: DecisionPath) -> str:
        """
        Generate complete narrative explanation
        
        Args:
            decision_path: Decision to explain
        
        Returns:
            Human-readable narrative
        """
        sections = []
        
        # 1. The Decision
        sections.append(self._narrate_decision(decision_path))
        
        # 2. Why This Path Was Chosen
        sections.append(self._narrate_reasoning(decision_path))
        
        # 3. Confidence and Uncertainty
        if decision_path.confidence:
            sections.append(self._narrate_confidence(decision_path.confidence))
        
        # 4. Alternatives Rejected
        if decision_path.alternatives:
            sections.append(self._narrate_alternatives(decision_path.alternatives))
        
        # 5. Risks Identified
        if decision_path.risks:
            sections.append(self._narrate_risks(decision_path.risks))
        
        # 6. Key Assumptions
        if decision_path.assumptions:
            sections.append(self._narrate_assumptions(decision_path.assumptions))
        
        return "\n\n".join(sections)
    
    def _narrate_decision(self, decision_path: DecisionPath) -> str:
        """Narrate the decision itself"""
        lines = ["=== DECISION ==="]
        lines.append(f"{decision_path.decision}")
        
        if self.verbosity == "detailed":
            lines.append(f"\nDecision Type: {decision_path.decision_type}")
            lines.append(f"Decision ID: {decision_path.decision_id}")
            lines.append(f"Timestamp: {decision_path.timestamp}")
        
        return "\n".join(lines)
    
    def _narrate_reasoning(self, decision_path: DecisionPath) -> str:
        """Narrate why this path was chosen"""
        lines = ["=== WHY THIS PATH WAS CHOSEN ==="]
        lines.append(decision_path.primary_reasoning)
        
        if decision_path.decision_drivers:
            lines.append("\nKey factors that drove this decision:")
            for i, driver in enumerate(decision_path.decision_drivers, 1):
                lines.append(f"{i}. {driver}")
        
        if decision_path.constraints and self.verbosity != "brief":
            lines.append("\nConstraints applied:")
            for constraint in decision_path.constraints:
                lines.append(f"  • {constraint}")
        
        if self.verbosity == "detailed" and decision_path.reasoning_steps:
            lines.append(f"\nReasoning Process ({len(decision_path.reasoning_steps)} steps):")
            for i, step in enumerate(decision_path.reasoning_steps, 1):
                lines.append(f"{i}. {step.description}: {step.reasoning}")
        
        return "\n".join(lines)
    
    def _narrate_confidence(self, confidence: ConfidenceScore) -> str:
        """Narrate confidence and uncertainty"""
        lines = ["=== CONFIDENCE & UNCERTAINTY ==="]
        
        # Confidence level
        level_desc = self._confidence_level_description(confidence.level)
        lines.append(f"Confidence Level: {level_desc} ({confidence.value:.1%})")
        
        if confidence.explanation:
            lines.append(f"\n{confidence.explanation}")
        
        # Uncertainty breakdown
        if confidence.uncertainties:
            lines.append("\nSources of Uncertainty:")
            total_uncertainty = confidence.total_uncertainty()
            
            for uncertainty_type, amount in sorted(
                confidence.uncertainties.items(),
                key=lambda x: x[1],
                reverse=True
            ):
                if amount > 0.01:  # Only show significant uncertainties
                    percentage = (amount / total_uncertainty * 100) if total_uncertainty > 0 else 0
                    desc = self._uncertainty_description(uncertainty_type)
                    lines.append(f"  • {desc}: {percentage:.0f}% of total uncertainty")
        
        # Confidence bounds
        if confidence.lower_bound is not None and confidence.upper_bound is not None:
            lines.append(f"\nConfidence Range: {confidence.lower_bound:.1%} to {confidence.upper_bound:.1%}")
            range_size = confidence.upper_bound - confidence.lower_bound
            if range_size > 0.3:
                lines.append("Note: Wide confidence range indicates significant uncertainty.")
        
        # What affects confidence
        if confidence.confidence_factors and self.verbosity != "brief":
            lines.append("\nWhat affects this confidence score:")
            for factor, weight in sorted(
                confidence.confidence_factors.items(),
                key=lambda x: abs(x[1]),
                reverse=True
            )[:5]:  # Top 5 factors
                direction = "increases" if weight > 0 else "decreases"
                lines.append(f"  • {factor} {direction} confidence")
        
        return "\n".join(lines)
    
    def _narrate_alternatives(self, alternatives: List[Alternative]) -> str:
        """Narrate rejected alternatives"""
        lines = ["=== ALTERNATIVES CONSIDERED & REJECTED ==="]
        lines.append(f"{len(alternatives)} alternative(s) were evaluated but not chosen.\n")
        
        for i, alt in enumerate(alternatives, 1):
            lines.append(f"Alternative {i}: {alt.description}")
            
            # Why it was rejected
            rejection_desc = self._rejection_reason_description(alt.rejection_reason)
            lines.append(f"Rejected because: {rejection_desc}")
            lines.append(f"Explanation: {alt.rejection_explanation}")
            
            # How close was it?
            if alt.closeness_score is not None:
                if alt.closeness_score > 0.8:
                    lines.append("Note: This was a close call - this alternative was seriously considered.")
                elif alt.closeness_score > 0.5:
                    lines.append("Note: This alternative had merit but clear weaknesses.")
                else:
                    lines.append("Note: This alternative was clearly inferior to the chosen path.")
            
            # Pros and cons if detailed
            if self.verbosity == "detailed":
                if alt.pros:
                    lines.append("  Pros:")
                    for pro in alt.pros:
                        lines.append(f"    + {pro}")
                if alt.cons:
                    lines.append("  Cons:")
                    for con in alt.cons:
                        lines.append(f"    - {con}")
            
            # Confidence comparison
            if alt.confidence and self.verbosity != "brief":
                lines.append(f"  Confidence in this alternative: {alt.confidence.value:.1%}")
            
            lines.append("")  # Blank line between alternatives
        
        return "\n".join(lines)
    
    def _narrate_risks(self, risks: List[RiskFlag]) -> str:
        """Narrate identified risks"""
        lines = ["=== RISK FLAGS ==="]
        
        # Group by level
        critical_risks = [r for r in risks if r.level == RiskLevel.CRITICAL]
        high_risks = [r for r in risks if r.level == RiskLevel.HIGH]
        medium_risks = [r for r in risks if r.level == RiskLevel.MEDIUM]
        low_risks = [r for r in risks if r.level == RiskLevel.LOW]
        
        if critical_risks:
            lines.append("\n🚨 CRITICAL RISKS:")
            for risk in critical_risks:
                lines.append(f"  • {risk.description}")
                lines.append(f"    Category: {risk.category.value.replace('_', ' ').title()}")
                if risk.impact_description:
                    lines.append(f"    Impact: {risk.impact_description}")
                if risk.mitigation_available:
                    lines.append(f"    Mitigation: {', '.join(risk.mitigation_steps)}")
                if risk.requires_human_review:
                    lines.append("    ⚠️  REQUIRES HUMAN REVIEW")
                lines.append("")
        
        if high_risks:
            lines.append("\n⚠️  HIGH RISKS:")
            for risk in high_risks:
                lines.append(f"  • {risk.description}")
                if risk.mitigation_available:
                    lines.append(f"    Mitigation available: {risk.mitigation_steps[0] if risk.mitigation_steps else 'See details'}")
                lines.append("")
        
        if medium_risks and self.verbosity != "brief":
            lines.append("\nMEDIUM RISKS:")
            for risk in medium_risks:
                lines.append(f"  • {risk.description}")
        
        if low_risks and self.verbosity == "detailed":
            lines.append(f"\nLOW RISKS: {len(low_risks)} identified (details available on request)")
        
        # Overall risk assessment
        if critical_risks or high_risks:
            lines.append("\n⚠️  RECOMMENDATION: Given the identified risks, human review is strongly recommended before proceeding.")
        elif medium_risks:
            lines.append("\nRECOMMENDATION: Proceed with awareness of identified risks.")
        else:
            lines.append("\nNo significant risks identified for this decision.")
        
        return "\n".join(lines)
    
    def _narrate_assumptions(self, assumptions: List[str]) -> str:
        """Narrate key assumptions"""
        lines = ["=== KEY ASSUMPTIONS ==="]
        lines.append("This decision is based on the following assumptions:")
        
        for i, assumption in enumerate(assumptions, 1):
            lines.append(f"{i}. {assumption}")
        
        lines.append("\nIf any of these assumptions are invalid, the decision should be reconsidered.")
        
        return "\n".join(lines)
    
    def narrate_brief_summary(self, decision_path: DecisionPath) -> str:
        """Generate brief executive summary"""
        lines = []
        
        # Decision
        lines.append(f"DECISION: {decision_path.decision}")
        
        # Confidence
        if decision_path.confidence:
            level_desc = self._confidence_level_description(decision_path.confidence.level)
            lines.append(f"CONFIDENCE: {level_desc} ({decision_path.confidence.value:.1%})")
        
        # Key reason
        if decision_path.decision_drivers:
            lines.append(f"KEY REASON: {decision_path.decision_drivers[0]}")
        
        # Top risk
        highest_risk = decision_path.highest_risk()
        if highest_risk:
            lines.append(f"TOP RISK: [{highest_risk.level.value.upper()}] {highest_risk.description}")
        
        # Alternatives
        if decision_path.alternatives:
            lines.append(f"ALTERNATIVES CONSIDERED: {len(decision_path.alternatives)}")
        
        return " | ".join(lines)
    
    def narrate_comparison(
        self,
        chosen: DecisionPath,
        alternative: Alternative
    ) -> str:
        """Generate side-by-side comparison narrative"""
        lines = ["=== DECISION COMPARISON ===\n"]
        
        lines.append(f"CHOSEN: {chosen.decision}")
        lines.append(f"ALTERNATIVE: {alternative.description}\n")
        
        lines.append("Why the chosen path is better:")
        lines.append(f"  • {chosen.primary_reasoning}")
        
        if chosen.confidence and alternative.confidence:
            conf_diff = chosen.confidence.value - alternative.confidence.value
            if conf_diff > 0:
                lines.append(f"  • Higher confidence ({chosen.confidence.value:.1%} vs {alternative.confidence.value:.1%})")
        
        lines.append(f"\nWhy the alternative was rejected:")
        lines.append(f"  • {alternative.rejection_explanation}")
        
        if alternative.closeness_score and alternative.closeness_score > 0.7:
            lines.append("\n⚠️  Note: This was a close decision. Consider monitoring for conditions where the alternative might become preferable.")
        
        return "\n".join(lines)
    
    # Helper methods for descriptions
    
    def _confidence_level_description(self, level: ConfidenceLevel) -> str:
        """Get human-readable confidence level description"""
        descriptions = {
            ConfidenceLevel.VERY_HIGH: "Very High - Strong evidence supports this decision",
            ConfidenceLevel.HIGH: "High - Good evidence supports this decision",
            ConfidenceLevel.MODERATE: "Moderate - Reasonable evidence, but some uncertainty",
            ConfidenceLevel.LOW: "Low - Limited evidence, significant uncertainty",
            ConfidenceLevel.VERY_LOW: "Very Low - Weak evidence, high uncertainty"
        }
        return descriptions.get(level, "Unknown")
    
    def _uncertainty_description(self, uncertainty_type: UncertaintyType) -> str:
        """Get human-readable uncertainty type description"""
        descriptions = {
            UncertaintyType.EPISTEMIC: "Knowledge limitation (we don't know enough)",
            UncertaintyType.ALEATORIC: "Inherent randomness (unpredictable by nature)",
            UncertaintyType.MODEL: "Model uncertainty (limitations of the AI model)",
            UncertaintyType.DATA: "Data quality/quantity (insufficient or noisy data)",
            UncertaintyType.AMBIGUITY: "Ambiguity (multiple valid interpretations)"
        }
        return descriptions.get(uncertainty_type, str(uncertainty_type))
    
    def _rejection_reason_description(self, reason: RejectionReason) -> str:
        """Get human-readable rejection reason description"""
        descriptions = {
            RejectionReason.LOWER_CONFIDENCE: "Lower confidence than chosen alternative",
            RejectionReason.HIGHER_RISK: "Higher risk profile",
            RejectionReason.COMPLIANCE_VIOLATION: "Would violate compliance requirements",
            RejectionReason.INSUFFICIENT_EVIDENCE: "Insufficient evidence to support",
            RejectionReason.CONTRADICTS_CONSTRAINTS: "Contradicts stated constraints",
            RejectionReason.DOMINATED_BY_BETTER_OPTION: "Clearly inferior to chosen option",
            RejectionReason.OUTSIDE_SCOPE: "Outside the scope of this decision",
            RejectionReason.RESOURCE_CONSTRAINTS: "Would require unavailable resources"
        }
        return descriptions.get(reason, str(reason))


class StructuredExplainer:
    """
    Generates structured (JSON) explanations suitable for programmatic use
    """
    
    @staticmethod
    def explain_as_json(decision_path: DecisionPath) -> Dict[str, Any]:
        """Convert decision path to structured JSON explanation"""
        return {
            "decision": {
                "id": decision_path.decision_id,
                "type": decision_path.decision_type,
                "decision": decision_path.decision,
                "timestamp": decision_path.timestamp
            },
            "reasoning": {
                "primary": decision_path.primary_reasoning,
                "decision_drivers": decision_path.decision_drivers,
                "reasoning_steps": [
                    {
                        "step": s.step_id,
                        "description": s.description,
                        "reasoning": s.reasoning
                    }
                    for s in decision_path.reasoning_steps
                ],
                "constraints": decision_path.constraints,
                "assumptions": decision_path.assumptions
            },
            "confidence": decision_path.confidence.to_dict() if decision_path.confidence else None,
            "risks": [r.to_dict() for r in decision_path.risks],
            "alternatives": [a.to_dict() for a in decision_path.alternatives],
            "evidence": [e.to_dict() for e in decision_path.evidence],
            "metadata": {
                "model_used": decision_path.model_used,
                "total_evidence": decision_path.total_evidence_count(),
                "reasoning_steps_count": len(decision_path.reasoning_steps),
                "alternatives_count": len(decision_path.alternatives),
                "risks_count": len(decision_path.risks),
                "highest_risk_level": decision_path.highest_risk().level.value 
                    if decision_path.highest_risk() else None
            }
        }
    
    @staticmethod
    def explain_confidence(confidence: ConfidenceScore) -> Dict[str, Any]:
        """Detailed confidence explanation"""
        return {
            "score": confidence.value,
            "level": confidence.level.value,
            "interpretation": confidence.explanation,
            "uncertainty_breakdown": {
                k.value: v for k, v in confidence.uncertainties.items()
            },
            "dominant_uncertainty": confidence.dominant_uncertainty().value 
                if confidence.dominant_uncertainty() else None,
            "total_uncertainty": confidence.total_uncertainty(),
            "confidence_bounds": {
                "lower": confidence.lower_bound,
                "upper": confidence.upper_bound,
                "range": confidence.upper_bound - confidence.lower_bound 
                    if confidence.upper_bound and confidence.lower_bound else None
            },
            "influencing_factors": confidence.confidence_factors
        }
    
    @staticmethod
    def explain_risks(risks: List[RiskFlag]) -> Dict[str, Any]:
        """Detailed risk explanation"""
        return {
            "total_risks": len(risks),
            "by_level": {
                "critical": len([r for r in risks if r.level == RiskLevel.CRITICAL]),
                "high": len([r for r in risks if r.level == RiskLevel.HIGH]),
                "medium": len([r for r in risks if r.level == RiskLevel.MEDIUM]),
                "low": len([r for r in risks if r.level == RiskLevel.LOW])
            },
            "by_category": {},
            "requires_human_review": any(r.requires_human_review for r in risks),
            "risks": [r.to_dict() for r in risks]
        }
