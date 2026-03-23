"""
ASA Rationale Generator - LLM-powered decision explanations

Generates natural language explanations for ASA decisions,
providing transparency and building trust in automated supervision.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum
from dataclasses import dataclass

from .core import (
    ASADecision,
    DecisionRoute,
    EscalationLevel,
    QAAgentOutput
)


class ExplanationStyle(Enum):
    """Explanation verbosity styles"""
    CONCISE = "concise"  # Brief, essential info only
    STANDARD = "standard"  # Balanced detail
    DETAILED = "detailed"  # Comprehensive with context
    TECHNICAL = "technical"  # Domain-specific terminology
    STAKEHOLDER = "stakeholder"  # Executive-friendly language


@dataclass
class DecisionRationale:
    """Generated rationale for ASA decision"""
    decision_id: str
    explanation: str
    style: ExplanationStyle
    key_factors: List[str]
    confidence_explanation: str
    risk_assessment: str
    recommendations: List[str]
    generated_at: datetime


class RationaleGenerator:
    """
    Generates natural language explanations for ASA decisions
    
    Provides:
    - Style-specific explanations (concise to detailed)
    - Key factor highlighting
    - Confidence and risk explanations
    - Actionable recommendations
    - Context-aware rationales
    
    Note: In production, this would use an LLM. This implementation
    provides template-based generation for reliability.
    """
    
    def __init__(self, default_style: ExplanationStyle = ExplanationStyle.STANDARD):
        self.default_style = default_style
        
        # Templates by style
        self._templates = self._init_templates()
    
    def generate_rationale(
        self,
        decision: ASADecision,
        agent_trust: Optional[float] = None,
        inspector_history: Optional[Dict[str, Any]] = None,
        style: Optional[ExplanationStyle] = None
    ) -> DecisionRationale:
        """
        Generate natural language rationale for decision
        
        Args:
            decision: ASA decision to explain
            agent_trust: Optional agent trust score
            inspector_history: Optional inspector historical data
            style: Explanation style (uses default if None)
        
        Returns:
            Complete decision rationale
        """
        style = style or self.default_style
        
        # Extract key factors
        key_factors = self._extract_key_factors(decision, agent_trust)
        
        # Generate main explanation
        explanation = self._generate_explanation(
            decision,
            agent_trust,
            inspector_history,
            style
        )
        
        # Generate confidence explanation
        confidence_explanation = self._explain_confidence(
            decision.qa_output,
            agent_trust
        )
        
        # Generate risk assessment
        risk_assessment = self._assess_risk(decision)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            decision,
            agent_trust
        )
        
        return DecisionRationale(
            decision_id=decision.decision_id,
            explanation=explanation,
            style=style,
            key_factors=key_factors,
            confidence_explanation=confidence_explanation,
            risk_assessment=risk_assessment,
            recommendations=recommendations,
            generated_at=datetime.now()
        )
    
    def _extract_key_factors(
        self,
        decision: ASADecision,
        agent_trust: Optional[float]
    ) -> List[str]:
        """Extract key factors influencing decision"""
        factors = []
        
        qa = decision.qa_output
        
        # Confidence level
        if qa.confidence < 0.5:
            factors.append("Very low confidence")
        elif qa.confidence < 0.7:
            factors.append("Low confidence")
        elif qa.confidence > 0.9:
            factors.append("High confidence")
        
        # Severity
        if qa.severity_score == 'critical':
            factors.append("Critical severity")
        elif qa.severity_score == 'moderate':
            factors.append("Moderate severity")
        
        # Agent trust
        if agent_trust is not None:
            if agent_trust < 0.5:
                factors.append("Low agent trust")
            elif agent_trust < 0.7:
                factors.append("Degraded agent trust")
        
        # Inspector context
        if qa.context.get('inspector_disagreed'):
            factors.append("Previous inspector disagreement")
        
        # Escalation
        if decision.escalation_level:
            factors.append(f"{decision.escalation_level.value.upper()} escalation")
        
        return factors
    
    def _generate_explanation(
        self,
        decision: ASADecision,
        agent_trust: Optional[float],
        inspector_history: Optional[Dict[str, Any]],
        style: ExplanationStyle
    ) -> str:
        """Generate style-appropriate explanation"""
        qa = decision.qa_output
        
        if style == ExplanationStyle.CONCISE:
            return self._generate_concise(decision, qa)
        elif style == ExplanationStyle.DETAILED:
            return self._generate_detailed(decision, qa, agent_trust, inspector_history)
        elif style == ExplanationStyle.TECHNICAL:
            return self._generate_technical(decision, qa, agent_trust)
        elif style == ExplanationStyle.STAKEHOLDER:
            return self._generate_stakeholder(decision, qa)
        else:  # STANDARD
            return self._generate_standard(decision, qa, agent_trust)
    
    def _generate_concise(self, decision: ASADecision, qa: QAAgentOutput) -> str:
        """Concise explanation"""
        route_text = {
            DecisionRoute.AUTO_APPROVE: "Approved",
            DecisionRoute.ESCALATE: "Escalated",
            DecisionRoute.SUPERVISOR_FLAG: "Flagged for supervisor",
            DecisionRoute.REJECT: "Rejected"
        }[decision.route]
        
        return (
            f"{route_text}. {qa.defect_classification} ({qa.severity_score}) "
            f"at {qa.confidence:.0%} confidence."
        )
    
    def _generate_standard(
        self,
        decision: ASADecision,
        qa: QAAgentOutput,
        agent_trust: Optional[float]
    ) -> str:
        """Standard explanation"""
        parts = []
        
        # Opening
        parts.append(
            f"QA agent {qa.agent_id} identified a {qa.severity_score} severity "
            f"{qa.defect_classification} on asset {qa.asset_id} with "
            f"{qa.confidence:.1%} confidence."
        )
        
        # Decision
        if decision.route == DecisionRoute.AUTO_APPROVE:
            parts.append(
                "The detection meets approval criteria and has been automatically approved."
            )
        elif decision.route == DecisionRoute.ESCALATE:
            parts.append(
                f"The detection requires {decision.escalation_level.value} review "
                "before approval."
            )
        elif decision.route == DecisionRoute.SUPERVISOR_FLAG:
            parts.append(
                "The detection has been flagged for supervisor review due to "
                "critical factors."
            )
        else:  # REJECT
            parts.append("The detection has been rejected.")
        
        # Agent trust context
        if agent_trust is not None and agent_trust < 0.7:
            parts.append(
                f"Agent trust score is {agent_trust:.1%}, which influenced "
                "the decision threshold."
            )
        
        # Recommendation
        parts.append(f"Recommendation: {qa.recommendation}")
        
        return " ".join(parts)
    
    def _generate_detailed(
        self,
        decision: ASADecision,
        qa: QAAgentOutput,
        agent_trust: Optional[float],
        inspector_history: Optional[Dict[str, Any]]
    ) -> str:
        """Detailed explanation with full context"""
        parts = []
        
        # Context
        parts.append(f"**Decision Context ({decision.timestamp.strftime('%Y-%m-%d %H:%M')})**")
        parts.append(
            f"QA Agent {qa.agent_id} submitted a quality assessment for asset {qa.asset_id}."
        )
        
        # Detection details
        parts.append(
            f"\n**Detection Details:**\n"
            f"- Classification: {qa.defect_classification}\n"
            f"- Severity: {qa.severity_score}\n"
            f"- Confidence: {qa.confidence:.2%}\n"
            f"- Recommendation: {qa.recommendation}"
        )
        
        # Agent trust
        if agent_trust is not None:
            parts.append(
                f"\n**Agent Performance:**\n"
                f"- Trust Score: {agent_trust:.1%}\n"
                f"- Status: {'Trusted' if agent_trust >= 0.7 else 'Degraded' if agent_trust >= 0.5 else 'Low Trust'}"
            )
        
        # Inspector history
        if inspector_history:
            parts.append(
                f"\n**Historical Context:**\n"
                f"- Previous overrides: {inspector_history.get('override_count', 0)}\n"
                f"- Agreement rate: {inspector_history.get('agreement_rate', 0.0):.1%}"
            )
        
        # Decision reasoning
        parts.append(f"\n**Decision: {decision.route.value.upper()}**")
        parts.append(f"Decision path: {' → '.join(decision.rule_path)}")
        parts.append(f"\n{decision.rationale}")
        
        # Risk assessment
        if qa.severity_score == 'critical':
            parts.append(
                "\n**Risk Note:** Critical severity detections require heightened scrutiny "
                "due to potential safety implications."
            )
        
        return "\n".join(parts)
    
    def _generate_technical(
        self,
        decision: ASADecision,
        qa: QAAgentOutput,
        agent_trust: Optional[float]
    ) -> str:
        """Technical explanation with domain terminology"""
        return (
            f"ASA Decision {decision.decision_id} (model {decision.model_version}): "
            f"Agent {qa.agent_id} classified defect as {qa.defect_classification} "
            f"(severity={qa.severity_score}, P={qa.confidence:.3f}). "
            f"Trust index={agent_trust:.3f if agent_trust else 'N/A'}. "
            f"Route={decision.route.value}, escalation={decision.escalation_level.value if decision.escalation_level else 'none'}. "
            f"Rule path: {' | '.join(decision.rule_path)}. "
            f"Requires human intervention: {decision.requires_human}."
        )
    
    def _generate_stakeholder(
        self,
        decision: ASADecision,
        qa: QAAgentOutput
    ) -> str:
        """Executive-friendly explanation"""
        if decision.route == DecisionRoute.AUTO_APPROVE:
            return (
                f"Quality check on {qa.asset_id} passed automated review. "
                f"A {qa.severity_score} issue was identified and approved for tracking. "
                "No immediate action required."
            )
        elif decision.escalation_level == EscalationLevel.L3_SUPERVISOR:
            return (
                f"Supervisor review required for {qa.asset_id}. "
                f"A {qa.severity_score} severity issue requires management decision. "
                f"This escalation ensures proper oversight of critical findings."
            )
        else:
            return (
                f"Quality assessment on {qa.asset_id} is under review. "
                f"Standard verification process initiated for {qa.severity_score} finding. "
                "Resolution expected within normal SLA."
            )
    
    def _explain_confidence(
        self,
        qa: QAAgentOutput,
        agent_trust: Optional[float]
    ) -> str:
        """Explain confidence level"""
        conf = qa.confidence
        
        if conf >= 0.9:
            base = "Very high confidence"
        elif conf >= 0.75:
            base = "High confidence"
        elif conf >= 0.6:
            base = "Moderate confidence"
        elif conf >= 0.4:
            base = "Low confidence"
        else:
            base = "Very low confidence"
        
        parts = [base + f" ({conf:.1%})"]
        
        if agent_trust is not None and agent_trust < 0.7:
            parts.append(
                f"however agent trust is {agent_trust:.1%}, "
                "which increases verification requirements"
            )
        
        return " ".join(parts) + "."
    
    def _assess_risk(self, decision: ASADecision) -> str:
        """Assess risk level"""
        qa = decision.qa_output
        
        # Risk factors
        risk_score = 0
        factors = []
        
        if qa.severity_score == 'critical':
            risk_score += 3
            factors.append("critical severity")
        elif qa.severity_score == 'moderate':
            risk_score += 1
        
        if qa.confidence < 0.6:
            risk_score += 2
            factors.append("low confidence")
        
        if qa.context.get('inspector_disagreed'):
            risk_score += 2
            factors.append("previous disagreement")
        
        # Risk level
        if risk_score >= 5:
            level = "High"
        elif risk_score >= 3:
            level = "Medium"
        else:
            level = "Low"
        
        if factors:
            return f"{level} risk ({', '.join(factors)})."
        else:
            return f"{level} risk."
    
    def _generate_recommendations(
        self,
        decision: ASADecision,
        agent_trust: Optional[float]
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        qa = decision.qa_output
        
        # Based on route
        if decision.route == DecisionRoute.ESCALATE:
            recommendations.append(
                f"Complete {decision.escalation_level.value} review within SLA"
            )
        
        # Based on severity
        if qa.severity_score == 'critical':
            recommendations.append(
                "Verify on-site conditions and document findings"
            )
            recommendations.append(
                "Notify relevant stakeholders of critical issue"
            )
        
        # Based on agent trust
        if agent_trust is not None and agent_trust < 0.5:
            recommendations.append(
                f"Consider agent {qa.agent_id} for retraining or calibration"
            )
        
        # Based on confidence
        if qa.confidence < 0.6:
            recommendations.append(
                "Request additional data or alternate assessment method"
            )
        
        return recommendations
    
    def _init_templates(self) -> Dict[ExplanationStyle, Dict[str, str]]:
        """Initialize explanation templates"""
        # Placeholder for future template expansion
        return {}
