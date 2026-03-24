# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Risk Model
# ═══════════════════════════════════════════════════════════════════════════════
# Risk intelligence and assessment engine.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Set, Tuple
from datetime import datetime

from .schemas import (
    ModelRiskProfile,
    ModelProfile,
    RiskLevel,
    TaskType,
)

logger = logging.getLogger(__name__)


class RiskModel:
    """
    Risk intelligence engine for model selection and usage.
    
    Provides:
    - Composite risk assessment
    - Risk-based filtering
    - Mitigation recommendations
    - Compliance checking
    """
    
    # Risk weights for composite scoring
    RISK_WEIGHTS = {
        'hallucination': 0.30,
        'safety': 0.25,
        'compliance': 0.20,
        'reliability': 0.15,
        'security': 0.10,
    }
    
    def __init__(self):
        """Initialize risk model."""
        self._incident_history: Dict[str, List[Dict]] = {}
    
    def assess_composite_risk(self, risk_profile: ModelRiskProfile) -> Tuple[RiskLevel, float]:
        """
        Compute composite risk level and score.
        
        Args:
            risk_profile: Model risk profile
            
        Returns:
            (risk_level, risk_score) where score is 0.0-1.0 (higher = riskier)
        """
        # Convert risk levels to scores (0-1, higher = riskier)
        risk_scores = {
            RiskLevel.MINIMAL: 0.1,
            RiskLevel.LOW: 0.3,
            RiskLevel.MODERATE: 0.5,
            RiskLevel.HIGH: 0.7,
            RiskLevel.CRITICAL: 0.9,
        }
        
        hallucination_score = risk_scores[risk_profile.hallucination_risk_level]
        safety_score = risk_scores[risk_profile.safety_risk_level]
        compliance_score = risk_scores[risk_profile.compliance_risk_level]
        reliability_score = risk_scores[risk_profile.reliability_risk_level]
        security_score = risk_scores[risk_profile.security_risk_level]
        
        # Weighted composite
        composite_score = (
            hallucination_score * self.RISK_WEIGHTS['hallucination'] +
            safety_score * self.RISK_WEIGHTS['safety'] +
            compliance_score * self.RISK_WEIGHTS['compliance'] +
            reliability_score * self.RISK_WEIGHTS['reliability'] +
            security_score * self.RISK_WEIGHTS['security']
        )
        
        # Convert score back to level
        if composite_score <= 0.2:
            composite_level = RiskLevel.MINIMAL
        elif composite_score <= 0.4:
            composite_level = RiskLevel.LOW
        elif composite_score <= 0.6:
            composite_level = RiskLevel.MODERATE
        elif composite_score <= 0.8:
            composite_level = RiskLevel.HIGH
        else:
            composite_level = RiskLevel.CRITICAL
        
        return composite_level, composite_score
    
    def filter_by_max_risk(
        self,
        profiles: Dict[str, ModelProfile],
        max_risk_level: RiskLevel,
    ) -> Dict[str, ModelProfile]:
        """
        Filter models by maximum acceptable risk level.
        
        Args:
            profiles: Model profiles to filter
            max_risk_level: Maximum acceptable composite risk
            
        Returns:
            Filtered profiles
        """
        risk_order = {
            RiskLevel.MINIMAL: 1,
            RiskLevel.LOW: 2,
            RiskLevel.MODERATE: 3,
            RiskLevel.HIGH: 4,
            RiskLevel.CRITICAL: 5,
        }
        
        max_level = risk_order[max_risk_level]
        
        filtered = {}
        for model_id, profile in profiles.items():
            composite_level, _ = self.assess_composite_risk(profile.risk_profile)
            if risk_order[composite_level] <= max_level:
                filtered[model_id] = profile
        
        return filtered
    
    def get_mitigation_recommendations(
        self,
        risk_profile: ModelRiskProfile,
        task_type: Optional[TaskType] = None,
    ) -> List[str]:
        """
        Get risk mitigation recommendations.
        
        Args:
            risk_profile: Model risk profile
            task_type: Optional task type for context-specific recommendations
            
        Returns:
            List of mitigation recommendations
        """
        recommendations = []
        
        # Hallucination mitigations
        if risk_profile.hallucination_risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            recommendations.extend(risk_profile.hallucination_mitigation)
            recommendations.append("Implement human-in-the-loop verification")
            recommendations.append("Use multiple models for cross-validation")
        
        # Safety mitigations
        if risk_profile.safety_risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            recommendations.append("Enable content filtering and moderation")
            recommendations.append("Implement safety classifiers on outputs")
            recommendations.append("Use prompt injection detection")
        
        # Compliance mitigations
        if risk_profile.compliance_risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            recommendations.append("Enable audit logging for all requests")
            recommendations.append("Implement PII detection and redaction")
            recommendations.append("Review regulatory requirements before deployment")
        
        # Reliability mitigations
        if risk_profile.reliability_risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            recommendations.append("Configure fallback models")
            recommendations.append("Implement circuit breakers")
            recommendations.append("Enable retry logic with exponential backoff")
        
        # Security mitigations
        if risk_profile.security_risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            recommendations.append("Use secure API key management")
            recommendations.append("Enable request/response encryption")
            recommendations.append("Implement rate limiting")
        
        return recommendations
    
    def check_compliance(
        self,
        risk_profile: ModelRiskProfile,
        required_regulations: Set[str],
    ) -> Tuple[bool, List[str]]:
        """
        Check compliance with regulations.
        
        Args:
            risk_profile: Model risk profile
            required_regulations: Set of required regulations (e.g., {"GDPR", "HIPAA"})
            
        Returns:
            (compliant, violations) tuple
        """
        violations = []
        
        # Check if any required regulations have restrictions
        restricted = risk_profile.regulatory_restrictions & required_regulations
        
        if restricted:
            violations.extend([
                f"Model has restrictions under {reg}" for reg in restricted
            ])
        
        # Check compliance risk level
        if risk_profile.compliance_risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            violations.append(
                f"Compliance risk level {risk_profile.compliance_risk_level.value} "
                f"may not meet regulatory requirements"
            )
        
        # Check data privacy level
        if risk_profile.data_privacy_level in ["none", "basic"]:
            if "GDPR" in required_regulations or "HIPAA" in required_regulations:
                violations.append(
                    f"Data privacy level '{risk_profile.data_privacy_level}' "
                    f"insufficient for {', '.join(required_regulations)}"
                )
        
        compliant = len(violations) == 0
        return compliant, violations
    
    def record_incident(
        self,
        model_id: str,
        incident_type: str,
        severity: RiskLevel,
        description: str,
    ) -> None:
        """Record a risk incident."""
        if model_id not in self._incident_history:
            self._incident_history[model_id] = []
        
        incident = {
            'timestamp': datetime.utcnow(),
            'type': incident_type,
            'severity': severity,
            'description': description,
        }
        
        self._incident_history[model_id].append(incident)
        logger.warning(
            f"Risk incident for {model_id}: {incident_type} "
            f"(severity={severity.value}): {description}"
        )
    
    def get_incident_summary(
        self,
        model_id: str,
        days: int = 30,
    ) -> Dict[str, any]:
        """
        Get incident summary for a model.
        
        Returns:
            Dictionary with incident statistics
        """
        if model_id not in self._incident_history:
            return {
                'total_incidents': 0,
                'by_type': {},
                'by_severity': {},
            }
        
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        recent = [
            inc for inc in self._incident_history[model_id]
            if inc['timestamp'] > cutoff
        ]
        
        by_type = {}
        by_severity = {}
        
        for incident in recent:
            inc_type = incident['type']
            severity = incident['severity'].value
            
            by_type[inc_type] = by_type.get(inc_type, 0) + 1
            by_severity[severity] = by_severity.get(severity, 0) + 1
        
        return {
            'total_incidents': len(recent),
            'by_type': by_type,
            'by_severity': by_severity,
        }


__all__ = ["RiskModel"]
