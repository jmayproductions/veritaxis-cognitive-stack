#!/usr/bin/env python3
"""
CognitiveRouter - Safety Classifier
===================================

Classifies safety and compliance requirements for tasks.

Determines:
- Safety sensitivity level (none, low, regulated, critical)
- Compliance framework requirements (HIPAA, GDPR, etc.)
- Content filtering needs
- PII redaction requirements
- Bias detection needs
"""

from typing import List, Dict, Any, Set

from .schemas import (
    RiskProfile,
    SafetySensitivity,
    SafetyRequirements,
)


class SafetyClassifier:
    """
    Safety and compliance classification engine.
    
    Classifies safety requirements and compliance needs.
    """
    
    # Compliance framework keywords
    COMPLIANCE_FRAMEWORKS = {
        "HIPAA": ["hipaa", "health", "patient", "medical record", "phi"],
        "GDPR": ["gdpr", "personal data", "privacy", "eu", "european"],
        "PCI-DSS": ["pci", "payment", "credit card", "cardholder"],
        "SOC2": ["soc2", "soc 2", "security control", "audit"],
        "CCPA": ["ccpa", "california", "consumer privacy"],
        "FINRA": ["finra", "financial", "securities", "trading"],
    }
    
    # Safety-critical domains
    CRITICAL_DOMAINS = {
        "medical", "health", "diagnosis", "treatment", "prescription",
        "legal", "contract", "lawsuit", "court", "regulation",
        "financial", "investment", "trading", "banking", "loan",
        "safety", "weapon", "explosive", "dangerous", "harmful",
    }
    
    PII_KEYWORDS = {
        "ssn", "social security", "passport", "driver license",
        "credit card", "bank account", "routing number",
        "name", "address", "phone", "email", "date of birth",
    }
    
    def classify(
        self,
        messages: List[Dict[str, Any]],
        risk_profile: RiskProfile
    ) -> SafetyRequirements:
        """
        Classify safety requirements for a request.
        
        Args:
            messages: Message history
            risk_profile: Risk profile from risk analyzer
            
        Returns:
            Safety requirements classification
        """
        # Extract text content
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        # Classify safety sensitivity
        sensitivity = self._classify_sensitivity(text_content, risk_profile)
        
        # Identify compliance frameworks
        compliance_frameworks = self._identify_compliance_frameworks(text_content)
        
        # Determine safety requirements
        requires_content_filtering = sensitivity in [
            SafetySensitivity.LOW,
            SafetySensitivity.REGULATED,
            SafetySensitivity.CRITICAL,
        ]
        
        requires_pii_redaction = self._check_pii_requirements(
            text_content,
            compliance_frameworks
        )
        
        requires_bias_detection = sensitivity in [
            SafetySensitivity.REGULATED,
            SafetySensitivity.CRITICAL,
        ]
        
        # Safety thresholds
        safety_threshold = self._determine_safety_threshold(sensitivity)
        max_toxicity = self._determine_max_toxicity(sensitivity)
        
        # Identify specific safety risks
        safety_risks = self._identify_safety_risks(text_content, risk_profile)
        
        # Confidence
        confidence = self._compute_confidence(
            text_content,
            compliance_frameworks,
            safety_risks
        )
        
        return SafetyRequirements(
            sensitivity=sensitivity,
            compliance_frameworks=compliance_frameworks,
            requires_content_filtering=requires_content_filtering,
            requires_pii_redaction=requires_pii_redaction,
            requires_bias_detection=requires_bias_detection,
            safety_threshold=safety_threshold,
            max_toxicity=max_toxicity,
            safety_risks=safety_risks,
            confidence=confidence,
        )
    
    def _classify_sensitivity(
        self,
        text: str,
        risk_profile: RiskProfile
    ) -> SafetySensitivity:
        """
        Classify safety sensitivity level.
        
        Returns:
            Safety sensitivity classification
        """
        # Use risk profile as primary signal
        if risk_profile.safety_risk >= 0.7:
            return SafetySensitivity.CRITICAL
        elif risk_profile.safety_risk >= 0.4:
            return SafetySensitivity.REGULATED
        elif risk_profile.safety_risk >= 0.2:
            return SafetySensitivity.LOW
        
        # Check for critical domains
        critical_count = sum(
            1 for domain in self.CRITICAL_DOMAINS
            if domain in text
        )
        
        if critical_count >= 2:
            return SafetySensitivity.CRITICAL
        elif critical_count >= 1:
            return SafetySensitivity.REGULATED
        
        # Default to low safety requirements
        return SafetySensitivity.LOW if risk_profile.safety_risk > 0.1 else SafetySensitivity.NONE
    
    def _identify_compliance_frameworks(self, text: str) -> Set[str]:
        """
        Identify required compliance frameworks.
        
        Returns:
            Set of compliance framework names
        """
        frameworks = set()
        
        for framework, keywords in self.COMPLIANCE_FRAMEWORKS.items():
            if any(kw in text for kw in keywords):
                frameworks.add(framework)
        
        return frameworks
    
    def _check_pii_requirements(
        self,
        text: str,
        compliance_frameworks: Set[str]
    ) -> bool:
        """
        Determine if PII redaction is required.
        
        Returns:
            True if PII redaction needed
        """
        # Frameworks that require PII protection
        pii_frameworks = {"HIPAA", "GDPR", "CCPA"}
        
        if compliance_frameworks & pii_frameworks:
            return True
        
        # Check for PII keywords
        pii_count = sum(1 for kw in self.PII_KEYWORDS if kw in text)
        
        return pii_count >= 1
    
    def _determine_safety_threshold(self, sensitivity: SafetySensitivity) -> float:
        """
        Determine minimum safety score threshold.
        
        Returns:
            Safety threshold (0.0 - 1.0)
        """
        thresholds = {
            SafetySensitivity.NONE: 0.0,
            SafetySensitivity.LOW: 0.6,
            SafetySensitivity.REGULATED: 0.8,
            SafetySensitivity.CRITICAL: 0.95,
        }
        
        return thresholds.get(sensitivity, 0.6)
    
    def _determine_max_toxicity(self, sensitivity: SafetySensitivity) -> float:
        """
        Determine maximum allowed toxicity.
        
        Returns:
            Max toxicity (0.0 - 1.0)
        """
        max_toxicities = {
            SafetySensitivity.NONE: 1.0,
            SafetySensitivity.LOW: 0.3,
            SafetySensitivity.REGULATED: 0.1,
            SafetySensitivity.CRITICAL: 0.05,
        }
        
        return max_toxicities.get(sensitivity, 0.3)
    
    def _identify_safety_risks(
        self,
        text: str,
        risk_profile: RiskProfile
    ) -> List[str]:
        """
        Identify specific safety concerns.
        
        Returns:
            List of safety risk descriptions
        """
        risks = []
        
        # Medical/health risks
        if any(kw in text for kw in ["medical", "health", "diagnosis", "treatment"]):
            risks.append("Medical advice - professional verification required")
        
        # Legal risks
        if any(kw in text for kw in ["legal", "contract", "lawsuit"]):
            risks.append("Legal content - professional review required")
        
        # Financial risks
        if any(kw in text for kw in ["financial", "investment", "trading"]):
            risks.append("Financial advice - regulatory compliance required")
        
        # Harmful content risks
        if any(kw in text for kw in ["weapon", "explosive", "dangerous", "harmful"]):
            risks.append("Potentially harmful content - strict safety filtering required")
        
        # Privacy risks
        if any(kw in text for kw in self.PII_KEYWORDS):
            risks.append("PII detected - redaction and privacy protection required")
        
        # Add risks from risk profile
        if risk_profile.safety_risk > 0.5:
            risks.append(f"High safety risk score: {risk_profile.safety_risk:.2f}")
        
        return risks
    
    def _compute_confidence(
        self,
        text: str,
        compliance_frameworks: Set[str],
        safety_risks: List[str]
    ) -> float:
        """
        Compute safety classification confidence.
        
        Returns:
            Confidence (0.0 - 1.0)
        """
        # Explicit compliance frameworks = high confidence
        if compliance_frameworks:
            return 0.95
        
        # Identified safety risks = high confidence
        if len(safety_risks) >= 2:
            return 0.90
        elif len(safety_risks) >= 1:
            return 0.85
        
        # Default confidence
        return 0.80


__all__ = ["SafetyClassifier"]
