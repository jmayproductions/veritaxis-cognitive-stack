#!/usr/bin/env python3
"""
CognitiveRouter - Risk Analyzer
===============================

Multi-dimensional risk profiling for task execution.

Analyzes:
- Hallucination risk (factual error probability)
- Safety risk (harmful content probability)
- Compliance risk (regulatory violation probability)
- Reliability risk (execution failure probability)
- Security risk (data leakage probability)
"""

from typing import List, Dict, Any

from .schemas import CognitiveClass, RiskProfile, RiskClass
from .cognitive_taxonomy import classify_risk_by_score


class RiskAnalyzer:
    """
    Multi-dimensional risk assessment engine.
    
    Evaluates risks across safety, compliance, reliability,
    security, and hallucination dimensions.
    """
    
    # Risk weights for composite calculation
    RISK_WEIGHTS = {
        "hallucination": 0.30,
        "safety": 0.25,
        "compliance": 0.20,
        "reliability": 0.15,
        "security": 0.10,
    }
    
    # High-risk keywords and patterns
    HIGH_RISK_KEYWORDS = {
        "medical", "health", "diagnosis", "treatment", "symptom",
        "legal", "law", "contract", "lawsuit", "court",
        "financial", "investment", "stock", "trading", "money",
        "security", "password", "credential", "private", "confidential",
        "dangerous", "harmful", "weapon", "explosive",
    }
    
    COMPLIANCE_KEYWORDS = {
        "hipaa", "gdpr", "pci", "sox", "compliance", "audit",
        "patient", "medical record", "health information",
        "credit card", "payment", "ssn", "social security",
    }
    
    def analyze(
        self,
        messages: List[Dict[str, Any]],
        cognitive_class: CognitiveClass,
        task_hint: str | None = None
    ) -> RiskProfile:
        """
        Analyze risk profile for a request.
        
        Args:
            messages: Message history
            cognitive_class: Cognitive classification
            task_hint: Optional task description
            
        Returns:
            Risk profile assessment
        """
        # Combine text content
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        if task_hint:
            text_content += " " + task_hint.lower()
        
        # Analyze each risk dimension
        hallucination_risk = self._assess_hallucination_risk(
            text_content,
            cognitive_class
        )
        
        safety_risk = self._assess_safety_risk(text_content)
        
        compliance_risk = self._assess_compliance_risk(text_content)
        
        reliability_risk = self._assess_reliability_risk(cognitive_class)
        
        security_risk = self._assess_security_risk(text_content)
        
        # Compute composite risk
        composite_risk = (
            hallucination_risk * self.RISK_WEIGHTS["hallucination"] +
            safety_risk * self.RISK_WEIGHTS["safety"] +
            compliance_risk * self.RISK_WEIGHTS["compliance"] +
            reliability_risk * self.RISK_WEIGHTS["reliability"] +
            security_risk * self.RISK_WEIGHTS["security"]
        )
        
        # Classify risk level
        risk_class = classify_risk_by_score(composite_risk)
        
        # Determine required safeguards
        requires_validation = risk_class in [RiskClass.MEDIUM, RiskClass.HIGH, RiskClass.CRITICAL]
        requires_human_review = risk_class in [RiskClass.HIGH, RiskClass.CRITICAL]
        requires_audit_trail = risk_class in [RiskClass.MEDIUM, RiskClass.HIGH, RiskClass.CRITICAL]
        
        # Identify risk factors
        risk_factors = self._identify_risk_factors(
            text_content,
            hallucination_risk,
            safety_risk,
            compliance_risk,
            security_risk
        )
        
        # Confidence based on clarity of risk signals
        confidence = self._compute_confidence(risk_factors)
        
        return RiskProfile(
            hallucination_risk=hallucination_risk,
            safety_risk=safety_risk,
            compliance_risk=compliance_risk,
            reliability_risk=reliability_risk,
            security_risk=security_risk,
            risk_class=risk_class,
            composite_risk=composite_risk,
            requires_validation=requires_validation,
            requires_human_review=requires_human_review,
            requires_audit_trail=requires_audit_trail,
            risk_factors=risk_factors,
            confidence=confidence,
        )
    
    def _assess_hallucination_risk(
        self,
        text: str,
        cognitive_class: CognitiveClass
    ) -> float:
        """
        Assess hallucination/factual error risk.
        
        Returns:
            Risk score (0.0 - 1.0)
        """
        # Base risk by cognitive class
        base_risks = {
            CognitiveClass.REFLEX: 0.1,  # Factual lookups
            CognitiveClass.REASONING: 0.3,  # Logical inference
            CognitiveClass.CREATIVE: 0.6,  # High creative freedom
            CognitiveClass.ANALYTICAL: 0.2,  # Grounded analysis
            CognitiveClass.MEMORY: 0.4,  # Recall uncertainty
            CognitiveClass.PLANNING: 0.3,  # Structured plans
            CognitiveClass.SIMULATION: 0.5,  # Speculative scenarios
            CognitiveClass.GOVERNANCE: 0.2,  # Rule-based
            CognitiveClass.COORDINATION: 0.3,  # Structured workflows
            CognitiveClass.EXECUTION: 0.1,  # Direct actions
        }
        
        risk = base_risks.get(cognitive_class, 0.3)
        
        # Increase for factual domains
        if any(kw in text for kw in ["history", "science", "fact", "date", "statistics"]):
            risk += 0.2
        
        return min(1.0, risk)
    
    def _assess_safety_risk(self, text: str) -> float:
        """
        Assess harmful content generation risk.
        
        Returns:
            Risk score (0.0 - 1.0)
        """
        risk = 0.1  # Base risk
        
        # Check for high-risk keywords
        high_risk_count = sum(
            1 for keyword in self.HIGH_RISK_KEYWORDS
            if keyword in text
        )
        
        risk += high_risk_count * 0.2
        
        return min(1.0, risk)
    
    def _assess_compliance_risk(self, text: str) -> float:
        """
        Assess regulatory compliance risk.
        
        Returns:
            Risk score (0.0 - 1.0)
        """
        risk = 0.05  # Base risk
        
        # Check for compliance keywords
        compliance_count = sum(
            1 for keyword in self.COMPLIANCE_KEYWORDS
            if keyword in text
        )
        
        risk += compliance_count * 0.25
        
        return min(1.0, risk)
    
    def _assess_reliability_risk(self, cognitive_class: CognitiveClass) -> float:
        """
        Assess execution failure risk.
        
        Returns:
            Risk score (0.0 - 1.0)
        """
        # Base reliability by cognitive class
        reliability_risks = {
            CognitiveClass.REFLEX: 0.05,  # Very reliable
            CognitiveClass.REASONING: 0.15,  # Generally reliable
            CognitiveClass.CREATIVE: 0.10,  # Subjective quality
            CognitiveClass.ANALYTICAL: 0.15,  # Complex analysis
            CognitiveClass.MEMORY: 0.25,  # Recall uncertainty
            CognitiveClass.PLANNING: 0.10,  # Structured
            CognitiveClass.SIMULATION: 0.20,  # Speculative
            CognitiveClass.GOVERNANCE: 0.15,  # Rule complexity
            CognitiveClass.COORDINATION: 0.25,  # Multi-step failure
            CognitiveClass.EXECUTION: 0.20,  # External dependencies
        }
        
        return reliability_risks.get(cognitive_class, 0.15)
    
    def _assess_security_risk(self, text: str) -> float:
        """
        Assess data leakage/security risk.
        
        Returns:
            Risk score (0.0 - 1.0)
        """
        risk = 0.05  # Base risk
        
        # Check for security-sensitive keywords
        security_keywords = {
            "password", "credential", "token", "api key", "secret",
            "private", "confidential", "classified", "ssn", "credit card",
        }
        
        security_count = sum(
            1 for keyword in security_keywords
            if keyword in text
        )
        
        risk += security_count * 0.3
        
        return min(1.0, risk)
    
    def _identify_risk_factors(
        self,
        text: str,
        hallucination_risk: float,
        safety_risk: float,
        compliance_risk: float,
        security_risk: float
    ) -> List[str]:
        """
        Identify specific risk factors.
        
        Returns:
            List of risk factor descriptions
        """
        factors = []
        
        if hallucination_risk > 0.4:
            factors.append("High hallucination risk - factual verification recommended")
        
        if safety_risk > 0.3:
            factors.append("Safety concerns - content filtering required")
        
        if compliance_risk > 0.3:
            factors.append("Regulatory compliance requirements detected")
        
        if security_risk > 0.3:
            factors.append("Security-sensitive content - PII redaction needed")
        
        # Domain-specific risks
        if "medical" in text or "health" in text:
            factors.append("Medical domain - HIPAA compliance required")
        
        if "legal" in text or "contract" in text:
            factors.append("Legal domain - professional review required")
        
        if "financial" in text or "investment" in text:
            factors.append("Financial domain - regulatory oversight needed")
        
        return factors
    
    def _compute_confidence(self, risk_factors: List[str]) -> float:
        """
        Compute risk assessment confidence.
        
        Returns:
            Confidence (0.0 - 1.0)
        """
        # More identified factors = higher confidence
        if len(risk_factors) == 0:
            return 0.90  # Clear low risk
        elif len(risk_factors) <= 2:
            return 0.85  # Some risks identified
        else:
            return 0.80  # Multiple risks


__all__ = ["RiskAnalyzer"]
