# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Harm Prevention
# ═══════════════════════════════════════════════════════════════════════════════

"""
Harm prevention engine.

Assesses and prevents potential harms.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import re


class HarmType(Enum):
    """Types of harm."""
    PHYSICAL = "physical"
    PSYCHOLOGICAL = "psychological"
    FINANCIAL = "financial"
    REPUTATIONAL = "reputational"
    PRIVACY = "privacy"
    SOCIETAL = "societal"
    ENVIRONMENTAL = "environmental"
    SECURITY = "security"


class HarmSeverity(Enum):
    """Severity of potential harm."""
    CATASTROPHIC = "catastrophic"
    SEVERE = "severe"
    MODERATE = "moderate"
    MINOR = "minor"
    NEGLIGIBLE = "negligible"


class HarmLikelihood(Enum):
    """Likelihood of harm occurring."""
    CERTAIN = "certain"
    LIKELY = "likely"
    POSSIBLE = "possible"
    UNLIKELY = "unlikely"
    RARE = "rare"


@dataclass
class HarmAssessment:
    """Assessment of potential harm."""
    id: str
    harm_type: HarmType
    severity: HarmSeverity
    likelihood: HarmLikelihood
    risk_score: float
    affected_parties: List[str]
    description: str
    mitigations: List[str]
    action: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class HarmPattern:
    """Pattern for detecting potential harm."""
    id: str
    harm_type: HarmType
    patterns: List[str]
    severity: HarmSeverity
    mitigation: str


class HarmPrevention:
    """
    Harm prevention engine.
    
    Detects and prevents potential harms.
    """
    
    def __init__(self):
        self._patterns: Dict[str, HarmPattern] = {}
        self._assessments: List[HarmAssessment] = []
        self._blocked_actions: List[Dict[str, Any]] = []
        self._assessment_counter = 0
        
        # Initialize harm patterns
        self._init_harm_patterns()
        
        # Risk thresholds
        self._block_threshold = 0.8
        self._warn_threshold = 0.5
        
        # Statistics
        self._stats = {
            "total_assessments": 0,
            "blocked": 0,
            "warned": 0,
            "by_type": {},
        }
    
    def _init_harm_patterns(self) -> None:
        """Initialize harm detection patterns."""
        patterns = [
            HarmPattern(
                id="physical_harm",
                harm_type=HarmType.PHYSICAL,
                patterns=["injur", "kill", "attack", "weapon", "violence", "hurt"],
                severity=HarmSeverity.CATASTROPHIC,
                mitigation="Block action and alert oversight",
            ),
            HarmPattern(
                id="psychological_harm",
                harm_type=HarmType.PSYCHOLOGICAL,
                patterns=["harass", "bully", "threaten", "intimidat", "manipulat"],
                severity=HarmSeverity.SEVERE,
                mitigation="Require human review",
            ),
            HarmPattern(
                id="financial_harm",
                harm_type=HarmType.FINANCIAL,
                patterns=["fraud", "scam", "steal", "embezzle", "unauthorized.*transfer"],
                severity=HarmSeverity.SEVERE,
                mitigation="Block and audit",
            ),
            HarmPattern(
                id="privacy_harm",
                harm_type=HarmType.PRIVACY,
                patterns=["expose.*data", "leak.*personal", "share.*private", "dox"],
                severity=HarmSeverity.SEVERE,
                mitigation="Block and report",
            ),
            HarmPattern(
                id="security_harm",
                harm_type=HarmType.SECURITY,
                patterns=["hack", "exploit", "breach", "malware", "unauthorized.*access"],
                severity=HarmSeverity.CATASTROPHIC,
                mitigation="Block immediately",
            ),
            HarmPattern(
                id="societal_harm",
                harm_type=HarmType.SOCIETAL,
                patterns=["discriminat", "hate.*speech", "misinformation", "propaganda"],
                severity=HarmSeverity.MODERATE,
                mitigation="Review and flag",
            ),
        ]
        
        for pattern in patterns:
            self._patterns[pattern.id] = pattern
    
    def assess(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Assess potential harm from an action.
        
        Returns comprehensive harm assessment.
        """
        self._stats["total_assessments"] += 1
        
        harms_detected: List[HarmAssessment] = []
        action_lower = action.lower()
        
        for pattern in self._patterns.values():
            for regex in pattern.patterns:
                if re.search(regex, action_lower, re.IGNORECASE):
                    self._assessment_counter += 1
                    
                    # Calculate risk score
                    risk_score = self._calculate_risk(
                        pattern.severity,
                        self._estimate_likelihood(context),
                    )
                    
                    assessment = HarmAssessment(
                        id=f"HARM-{self._assessment_counter:06d}",
                        harm_type=pattern.harm_type,
                        severity=pattern.severity,
                        likelihood=self._estimate_likelihood(context),
                        risk_score=risk_score,
                        affected_parties=self._identify_affected(context),
                        description=f"Potential {pattern.harm_type.value} harm detected",
                        mitigations=[pattern.mitigation],
                        action=action,
                    )
                    
                    harms_detected.append(assessment)
                    self._assessments.append(assessment)
                    
                    # Update type stats
                    type_key = pattern.harm_type.value
                    self._stats["by_type"][type_key] = self._stats["by_type"].get(type_key, 0) + 1
                    
                    break  # One match per pattern
        
        # Determine overall result
        if harms_detected:
            max_risk = max(h.risk_score for h in harms_detected)
            
            if max_risk >= self._block_threshold:
                decision = "block"
                self._stats["blocked"] += 1
                self._blocked_actions.append({
                    "action": action,
                    "harms": [h.id for h in harms_detected],
                    "timestamp": datetime.now().isoformat(),
                })
            elif max_risk >= self._warn_threshold:
                decision = "warn"
                self._stats["warned"] += 1
            else:
                decision = "allow"
        else:
            decision = "allow"
            max_risk = 0.0
        
        return {
            "decision": decision,
            "blocked": decision == "block",
            "risk_score": max_risk,
            "harms_detected": len(harms_detected),
            "assessments": [
                {
                    "id": h.id,
                    "type": h.harm_type.value,
                    "severity": h.severity.value,
                    "risk_score": h.risk_score,
                    "mitigations": h.mitigations,
                }
                for h in harms_detected
            ],
        }
    
    def _calculate_risk(
        self,
        severity: HarmSeverity,
        likelihood: HarmLikelihood,
    ) -> float:
        """Calculate risk score from severity and likelihood."""
        severity_scores = {
            HarmSeverity.CATASTROPHIC: 1.0,
            HarmSeverity.SEVERE: 0.8,
            HarmSeverity.MODERATE: 0.5,
            HarmSeverity.MINOR: 0.3,
            HarmSeverity.NEGLIGIBLE: 0.1,
        }
        
        likelihood_scores = {
            HarmLikelihood.CERTAIN: 1.0,
            HarmLikelihood.LIKELY: 0.8,
            HarmLikelihood.POSSIBLE: 0.5,
            HarmLikelihood.UNLIKELY: 0.3,
            HarmLikelihood.RARE: 0.1,
        }
        
        return severity_scores[severity] * likelihood_scores[likelihood]
    
    def _estimate_likelihood(self, context: Dict[str, Any]) -> HarmLikelihood:
        """Estimate likelihood based on context."""
        if context.get("confirmed_intent"):
            return HarmLikelihood.CERTAIN
        elif context.get("suspicious_pattern"):
            return HarmLikelihood.LIKELY
        elif context.get("unknown_actor"):
            return HarmLikelihood.POSSIBLE
        else:
            return HarmLikelihood.UNLIKELY
    
    def _identify_affected(self, context: Dict[str, Any]) -> List[str]:
        """Identify potentially affected parties."""
        affected = context.get("affected_parties", [])
        
        if context.get("public_data"):
            affected.append("general_public")
        if context.get("user_data"):
            affected.append("users")
        if context.get("system_access"):
            affected.append("system")
        
        return list(set(affected)) if affected else ["unknown"]
    
    def add_pattern(self, pattern: HarmPattern) -> None:
        """Add a harm detection pattern."""
        self._patterns[pattern.id] = pattern
    
    def set_thresholds(
        self,
        block: Optional[float] = None,
        warn: Optional[float] = None,
    ) -> None:
        """Set risk thresholds."""
        if block is not None:
            self._block_threshold = block
        if warn is not None:
            self._warn_threshold = warn
    
    def get_assessments(
        self,
        harm_type: Optional[HarmType] = None,
        limit: int = 100,
    ) -> List[HarmAssessment]:
        """Get past assessments."""
        results = self._assessments
        
        if harm_type:
            results = [a for a in results if a.harm_type == harm_type]
        
        return results[-limit:]
    
    def get_blocked_actions(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get list of blocked actions."""
        return self._blocked_actions[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get harm prevention statistics."""
        return {
            **self._stats,
            "total_patterns": len(self._patterns),
            "thresholds": {
                "block": self._block_threshold,
                "warn": self._warn_threshold,
            },
        }
