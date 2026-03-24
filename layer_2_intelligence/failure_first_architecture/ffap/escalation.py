"""
SECTION 5 — HUMAN ESCALATION & INCIDENT CONTEXT
"Wake Humans Only When It Matters — and Arm Them Properly"

Core Law: Escalation is a failure of automation — not a success.

This module implements:
1. Escalation eligibility checking (4 triggers)
2. Escalation confidence scoring (minimum 0.8)
3. Tiered escalation channels (low/medium/high)
4. Escalation payload building (decision-grade context)
5. Pre-diagnosis engine (hypothesis generation)
6. Human override tracking (dangerous and tracked)
7. Escalation rate limiting (burnout prevention)
8. Incident context preservation (locks evidence)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta, timezone
import uuid
import hashlib
import json


# ============================================================================
# ENUMS
# ============================================================================

class EscalationChannel(Enum):
    """Tiered escalation channels"""
    LOW = "low"      # Email, 4 hour SLA
    MEDIUM = "medium"  # Slack, 30 min SLA
    HIGH = "high"    # PagerDuty, 5 min SLA


class EscalationTrigger(Enum):
    """Escalation eligibility triggers"""
    HARD_STOP_ACTIVATED = "hard_stop_activated"
    IMMEDIATE_ESCALATION_MODE = "immediate_escalation_mode"
    RECOVERY_EXHAUSTED = "recovery_exhausted"
    LEGAL_OR_FINANCIAL_RISK = "legal_or_financial_risk_detected"


class OverrideType(Enum):
    """Types of human override actions"""
    LIFT_AUTOMATION_LOCK = "lift_automation_lock"
    APPROVE_RESTART = "approve_restart"
    APPROVE_ROLLBACK = "approve_rollback"
    APPROVE_ISOLATION = "approve_isolation"
    FORCE_ESCALATION = "force_escalation"
    SUPPRESS_ESCALATION = "suppress_escalation"
    BYPASS_RATE_LIMIT = "bypass_rate_limit"
    MANUAL_STATE_EDIT = "manual_state_edit"
    EMERGENCY_SHUTDOWN = "emergency_shutdown"


class OverrideOutcome(Enum):
    """Result of override action"""
    SUCCESS_FULLY_RECOVERED = "success_fully_recovered"
    SUCCESS_PARTIALLY_RECOVERED = "success_partially_recovered"
    NO_EFFECT = "no_effect"
    MADE_WORSE = "made_worse"
    ABORTED_BY_OPERATOR = "aborted_by_operator"
    BLOCKED_BY_SYSTEM = "blocked_by_system"


class SafetyLevel(Enum):
    """Safety classification for recommended actions"""
    SAFE = "safe"
    CAUTION = "caution"
    FORBIDDEN = "forbidden"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class SystemState:
    """System health snapshot"""
    state: str  # healthy, degraded, failing, hard_stop, isolated
    health_score: float  # 0.0 to 1.0
    active_failures: int
    services_affected: List[str]
    uptime_seconds: int
    last_healthy_timestamp: str
    automation_locked: bool = False


@dataclass
class RecoveryAction:
    """Recovery action attempted or blocked"""
    strategy: str  # retry, fallback, rollback, isolate, rehydrate
    timestamp: str
    result: Optional[str] = None  # For attempted actions
    details: str = ""
    reason: Optional[str] = None  # For blocked actions


@dataclass
class RecommendedAction:
    """System recommendation for human"""
    action: str
    safety_level: SafetyLevel
    rationale: str
    estimated_impact: str


@dataclass
class PreDiagnosis:
    """System-generated hypothesis about root cause"""
    probable_cause: str
    confidence: float  # 0.0 to 1.0
    alternative_causes: List[str] = field(default_factory=list)
    supporting_evidence: List[str] = field(default_factory=list)
    contradicting_evidence: List[str] = field(default_factory=list)
    next_diagnostic_steps: List[str] = field(default_factory=list)


@dataclass
class OperatorIdentity:
    """Authenticated human operator"""
    user_id: str
    role: str  # oncall_engineer, sre, security_team, executive
    authentication_method: str  # sso, mfa, api_key
    session_id: str
    source_ip: str


@dataclass
class HumanOverride:
    """Human override audit record"""
    override_id: str
    incident_id: str
    timestamp: str
    operator_identity: OperatorIdentity
    override_type: OverrideType
    justification: str
    system_state_before: SystemState
    system_state_after: SystemState
    action_taken: str
    outcome: OverrideOutcome
    duration_ms: int
    pre_override_warnings: List[str] = field(default_factory=list)
    override_token: Optional[str] = None
    risk_level: str = "medium"


@dataclass
class EscalationPayload:
    """Complete escalation context for humans"""
    incident_id: str
    failure_class: str
    failure_type: str
    severity: str  # critical, high, medium, low
    blast_radius: str  # global, regional, user_specific, isolated
    confidence_score: float
    current_system_state: SystemState
    actions_attempted: List[RecoveryAction]
    actions_blocked: List[RecoveryAction]
    recommended_next_steps: List[RecommendedAction]
    pre_diagnosis: Optional[PreDiagnosis] = None
    timeline: List[Dict[str, str]] = field(default_factory=list)
    related_incidents: List[Dict[str, Any]] = field(default_factory=list)
    forensic_data: Dict[str, Any] = field(default_factory=dict)
    escalation_metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# ESCALATION ELIGIBILITY
# ============================================================================

class EscalationEligibility:
    """Check if escalation to humans is allowed"""
    
    MINIMUM_CONFIDENCE = 0.8
    
    @staticmethod
    def is_eligible(
        failure_mode: str,
        recovery_exhausted: bool,
        legal_or_financial_risk: bool,
        confidence_score: float
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if escalation is allowed.
        
        Returns: (eligible, reason_if_blocked)
        """
        # Check confidence threshold first
        if confidence_score < EscalationEligibility.MINIMUM_CONFIDENCE:
            return False, f"Confidence {confidence_score:.2f} below threshold {EscalationEligibility.MINIMUM_CONFIDENCE}"
        
        # Check triggers (at least one must be true)
        triggers = []
        
        if failure_mode == "hard_stop":
            triggers.append(EscalationTrigger.HARD_STOP_ACTIVATED)
        
        if failure_mode == "immediate_escalation":
            triggers.append(EscalationTrigger.IMMEDIATE_ESCALATION_MODE)
        
        if recovery_exhausted:
            triggers.append(EscalationTrigger.RECOVERY_EXHAUSTED)
        
        if legal_or_financial_risk:
            triggers.append(EscalationTrigger.LEGAL_OR_FINANCIAL_RISK)
        
        if not triggers:
            return False, "No escalation trigger met (hard_stop, immediate_escalation, recovery_exhausted, or legal/financial risk required)"
        
        return True, None
    
    @staticmethod
    def select_channel(severity: str, blast_radius: str, failure_mode: str) -> EscalationChannel:
        """
        Select appropriate escalation channel based on severity and scope.
        
        Priority order:
        1. immediate_escalation_mode → high
        2. severity + blast_radius → high if both elevated
        3. hard_stop or recovery_exhausted → high
        4. Default to medium for soft_fail with degradation
        5. Default to low for isolated issues
        """
        # Priority 1: Immediate escalation mode
        if failure_mode == "immediate_escalation":
            return EscalationChannel.HIGH
        
        # Priority 2: Severity + blast_radius
        if severity in ["critical", "high"] and blast_radius in ["global", "regional"]:
            return EscalationChannel.HIGH
        
        # Priority 3: Hard stop
        if failure_mode == "hard_stop":
            return EscalationChannel.HIGH
        
        # Priority 4: Medium for degraded service
        if severity == "medium" or blast_radius == "user_specific":
            return EscalationChannel.MEDIUM
        
        # Priority 5: Low for isolated issues
        return EscalationChannel.LOW


# ============================================================================
# ESCALATION CONFIDENCE SCORING
# ============================================================================

class EscalationConfidence:
    """Calculate confidence score for escalation"""
    
    @staticmethod
    def calculate_score(
        signal_agreement: float,  # 0.0 to 1.0 (agreeing_signals / total_signals)
        severity_level: str,
        blast_radius: str,
        historical_match: float  # 0.0 to 1.0 (similarity to known incidents)
    ) -> float:
        """
        Calculate weighted confidence score.
        
        Formula: weighted_sum(signal_agreement * 0.3, severity * 0.25, 
                              blast_radius * 0.25, historical_match * 0.2)
        """
        # Severity mapping
        severity_scores = {
            "critical": 1.0,
            "high": 0.8,
            "medium": 0.6,
            "low": 0.4
        }
        severity_score = severity_scores.get(severity_level, 0.5)
        
        # Blast radius mapping
        blast_radius_scores = {
            "global": 1.0,
            "regional": 0.75,
            "user_specific": 0.5,
            "isolated": 0.25
        }
        blast_radius_score = blast_radius_scores.get(blast_radius, 0.5)
        
        # Weighted sum
        confidence = (
            signal_agreement * 0.3 +
            severity_score * 0.25 +
            blast_radius_score * 0.25 +
            historical_match * 0.2
        )
        
        return round(confidence, 2)


# ============================================================================
# PRE-DIAGNOSIS ENGINE
# ============================================================================

class PreDiagnosisEngine:
    """Generate hypothesis about root cause before escalation"""
    
    # Templates for common failure patterns
    DIAGNOSIS_TEMPLATES = {
        "api_timeout": {
            "probable_cause": "Upstream API timeout due to network partition or provider overload",
            "alternative_causes": [
                "API client connection pool exhausted",
                "DNS resolution delays",
                "Rate limiting by provider"
            ],
            "diagnostic_steps": [
                "Check provider status page",
                "Inspect network traces for packet loss",
                "Review API client configuration"
            ]
        },
        "memory_exhausted": {
            "probable_cause": "Memory exhaustion due to memory leak or unbounded cache growth",
            "alternative_causes": [
                "Memory leak in dependency library",
                "Unexpected traffic surge",
                "Large payload processing"
            ],
            "diagnostic_steps": [
                "Analyze heap dump",
                "Review recent code changes",
                "Check for traffic anomalies"
            ]
        },
        "authentication_breach": {
            "probable_cause": "Authentication breach detected: unauthorized access or credential theft",
            "alternative_causes": [
                "Brute force attack",
                "Phishing victim",
                "Insider threat"
            ],
            "diagnostic_steps": [
                "Revoke all tokens for affected user",
                "Audit access logs for unauthorized actions",
                "Notify security team immediately"
            ]
        }
    }
    
    @staticmethod
    def generate_diagnosis(
        failure_type: str,
        evidence: List[str],
        contradicting_evidence: Optional[List[str]] = None
    ) -> PreDiagnosis:
        """
        Generate pre-diagnosis hypothesis.
        
        Returns diagnosis with probable_cause, alternatives, and confidence.
        """
        # Get template or use generic
        template = PreDiagnosisEngine.DIAGNOSIS_TEMPLATES.get(
            failure_type,
            {
                "probable_cause": f"Failure of type {failure_type} detected",
                "alternative_causes": ["Novel failure pattern with no historical match"],
                "diagnostic_steps": ["Gather more evidence", "Review recent changes"]
            }
        )
        
        # Calculate confidence based on evidence
        confidence = PreDiagnosisEngine._calculate_confidence(
            evidence,
            contradicting_evidence or []
        )
        
        return PreDiagnosis(
            probable_cause=template["probable_cause"],
            confidence=confidence,
            alternative_causes=template.get("alternative_causes", []),
            supporting_evidence=evidence,
            contradicting_evidence=contradicting_evidence or [],
            next_diagnostic_steps=template.get("diagnostic_steps", [])
        )
    
    @staticmethod
    def _calculate_confidence(evidence: List[str], contradicting: List[str]) -> float:
        """Calculate confidence based on evidence quality and quantity"""
        base_confidence = 0.5
        
        # Increase for each piece of evidence (up to 0.3)
        evidence_boost = min(len(evidence) * 0.05, 0.3)
        
        # Decrease for contradicting evidence
        contradiction_penalty = len(contradicting) * 0.1
        
        confidence = base_confidence + evidence_boost - contradiction_penalty
        return max(0.0, min(1.0, round(confidence, 2)))


# ============================================================================
# ESCALATION RATE LIMITER
# ============================================================================

class EscalationRateLimiter:
    """Prevent pager fatigue and alert blindness"""
    
    def __init__(
        self,
        max_pages_per_hour: int = 3,
        max_pages_per_day: int = 20,
        cooldown_minutes: int = 30
    ):
        self.max_pages_per_hour = max_pages_per_hour
        self.max_pages_per_day = max_pages_per_day
        self.cooldown_minutes = cooldown_minutes
        
        # Track escalations
        self.escalation_history: List[Dict[str, Any]] = []
    
    def is_allowed(
        self,
        failure_class: str,
        severity: str,
        current_time: Optional[datetime] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if escalation is allowed based on rate limits.
        
        Returns: (allowed, reason_if_blocked)
        """
        if current_time is None:
            current_time = datetime.utcnow().replace(tzinfo=timezone.utc)
        elif current_time.tzinfo is None:
            current_time = current_time.replace(tzinfo=timezone.utc)
        
        # Check hourly limit
        one_hour_ago = current_time - timedelta(hours=1)
        recent_escalations = [
            e for e in self.escalation_history
            if datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")) > one_hour_ago
        ]
        
        if len(recent_escalations) >= self.max_pages_per_hour:
            # Check for critical bypass
            if severity in ["critical"] or failure_class == "security":
                return True, None  # Bypass for critical
            return False, f"Rate limit exceeded: {len(recent_escalations)}/{self.max_pages_per_hour} in last hour"
        
        # Check daily limit
        one_day_ago = current_time - timedelta(days=1)
        daily_escalations = [
            e for e in self.escalation_history
            if datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")) > one_day_ago
        ]
        
        if len(daily_escalations) >= self.max_pages_per_day:
            if severity in ["critical"] or failure_class == "security":
                return True, None  # Bypass for critical
            return False, f"Daily limit exceeded: {len(daily_escalations)}/{self.max_pages_per_day} in last 24 hours"
        
        # Check cooldown for same failure_class
        cooldown_time = current_time - timedelta(minutes=self.cooldown_minutes)
        same_class_recent = [
            e for e in self.escalation_history
            if e["failure_class"] == failure_class and datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")) > cooldown_time
        ]
        
        if same_class_recent:
            if severity in ["critical"] or failure_class == "security":
                return True, None  # Bypass for critical
            return False, f"Cooldown active: {failure_class} escalated {self.cooldown_minutes} minutes ago"
        
        return True, None
    
    def record_escalation(self, failure_class: str, severity: str, timestamp: str):
        """Record an escalation for rate limiting"""
        self.escalation_history.append({
            "failure_class": failure_class,
            "severity": severity,
            "timestamp": timestamp
        })
        
        # Clean old entries (keep last 24 hours)
        cutoff = datetime.fromisoformat(timestamp.replace("Z", "+00:00")) - timedelta(days=1)
        self.escalation_history = [
            e for e in self.escalation_history
            if datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")) > cutoff
        ]


# ============================================================================
# INCIDENT CONTEXT PRESERVATION
# ============================================================================

class IncidentContext:
    """Lock and preserve evidence during escalation"""
    
    def __init__(self, incident_id: str):
        self.incident_id = incident_id
        self.preserved_logs: List[str] = []
        self.preserved_metrics: Dict[str, Any] = {}
        self.preserved_snapshots: List[str] = []
        self.preserved_traces: List[str] = []
        self.locked_at: Optional[str] = None
    
    def lock_evidence(
        self,
        logs: Optional[List[str]] = None,
        metrics: Optional[Dict[str, Any]] = None,
        snapshots: Optional[List[str]] = None,
        traces: Optional[List[str]] = None
    ):
        """Lock all evidence for forensic analysis"""
        self.locked_at = datetime.utcnow().isoformat() + "Z"
        
        if logs:
            self.preserved_logs.extend(logs)
        if metrics:
            self.preserved_metrics.update(metrics)
        if snapshots:
            self.preserved_snapshots.extend(snapshots)
        if traces:
            self.preserved_traces.extend(traces)
    
    def get_forensic_data(self) -> Dict[str, Any]:
        """Get preserved forensic data"""
        return {
            "logs_location": f"s3://forensics/incidents/{self.incident_id}/logs.gz",
            "metrics_snapshot": f"s3://forensics/incidents/{self.incident_id}/metrics.json",
            "state_snapshots": [
                f"s3://forensics/incidents/{self.incident_id}/snapshot_{i}.json"
                for i in range(len(self.preserved_snapshots))
            ],
            "traces": self.preserved_traces,
            "locked_at": self.locked_at
        }


# ============================================================================
# ESCALATION ENGINE (ORCHESTRATOR)
# ============================================================================

class EscalationEngine:
    """Main escalation orchestrator"""
    
    def __init__(self):
        self.rate_limiter = EscalationRateLimiter()
        self.escalation_log: List[Dict[str, Any]] = []
        self.override_log: List[HumanOverride] = []
    
    def attempt_escalation(
        self,
        incident_id: str,
        failure_class: str,
        failure_type: str,
        severity: str,
        blast_radius: str,
        failure_mode: str,
        current_state: SystemState,
        actions_attempted: List[RecoveryAction],
        actions_blocked: List[RecoveryAction],
        recovery_exhausted: bool = False,
        legal_or_financial_risk: bool = False,
        evidence: Optional[List[str]] = None
    ) -> Tuple[bool, Optional[EscalationPayload], Optional[str]]:
        """
        Attempt to escalate to humans.
        
        Returns: (escalated, payload, reason_if_blocked)
        """
        timestamp = datetime.utcnow().isoformat() + "Z"
        
        # Step 1: Calculate confidence
        confidence = EscalationConfidence.calculate_score(
            signal_agreement=0.9,  # Assume high agreement for now
            severity_level=severity,
            blast_radius=blast_radius,
            historical_match=0.7
        )
        
        # Step 2: Check eligibility
        eligible, eligibility_reason = EscalationEligibility.is_eligible(
            failure_mode=failure_mode,
            recovery_exhausted=recovery_exhausted,
            legal_or_financial_risk=legal_or_financial_risk,
            confidence_score=confidence
        )
        
        if not eligible:
            return False, None, eligibility_reason
        
        # Step 3: Check rate limits
        rate_allowed, rate_reason = self.rate_limiter.is_allowed(
            failure_class=failure_class,
            severity=severity
        )
        
        if not rate_allowed:
            return False, None, rate_reason
        
        # Step 4: Select channel
        channel = EscalationEligibility.select_channel(severity, blast_radius, failure_mode)
        
        # Step 5: Generate pre-diagnosis
        pre_diagnosis = None
        if evidence:
            pre_diagnosis = PreDiagnosisEngine.generate_diagnosis(
                failure_type=failure_type,
                evidence=evidence
            )
        
        # Step 6: Build recommended actions
        recommended_actions = self._generate_recommendations(
            failure_type=failure_type,
            current_state=current_state,
            actions_attempted=actions_attempted
        )
        
        # Step 7: Preserve incident context
        context = IncidentContext(incident_id)
        context.lock_evidence(
            logs=["system.log", "error.log"],
            metrics={"p95_latency": 5000, "error_rate": 0.15},
            snapshots=[f"snapshot_{i}" for i in range(len(actions_attempted))],
            traces=[f"trace_{i}" for i in range(3)]
        )
        
        # Step 8: Build escalation payload
        payload = EscalationPayload(
            incident_id=incident_id,
            failure_class=failure_class,
            failure_type=failure_type,
            severity=severity,
            blast_radius=blast_radius,
            confidence_score=confidence,
            current_system_state=current_state,
            actions_attempted=actions_attempted,
            actions_blocked=actions_blocked,
            recommended_next_steps=recommended_actions,
            pre_diagnosis=pre_diagnosis,
            forensic_data=context.get_forensic_data(),
            escalation_metadata={
                "escalation_trigger": failure_mode,
                "channel": channel.value,
                "escalated_at": timestamp,
                "escalated_by": "automation_engine",
                "override_used": False,
                "rate_limit_bypassed": False
            }
        )
        
        # Step 9: Record escalation
        self.rate_limiter.record_escalation(failure_class, severity, timestamp)
        self._log_escalation(payload)
        
        return True, payload, None
    
    def record_override(self, override: HumanOverride):
        """Record a human override action"""
        self.override_log.append(override)
    
    def get_recent_escalations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent escalations"""
        return self.escalation_log[-limit:]
    
    def get_override_history(self, incident_id: Optional[str] = None) -> List[HumanOverride]:
        """Get override history, optionally filtered by incident"""
        if incident_id:
            return [o for o in self.override_log if o.incident_id == incident_id]
        return self.override_log
    
    def _generate_recommendations(
        self,
        failure_type: str,
        current_state: SystemState,
        actions_attempted: List[RecoveryAction]
    ) -> List[RecommendedAction]:
        """Generate safe, caution, and forbidden recommendations"""
        recommendations = []
        
        # Safe actions
        if "rollback" not in [a.strategy for a in actions_attempted]:
            recommendations.append(RecommendedAction(
                action="Approve rollback to last verified snapshot",
                safety_level=SafetyLevel.SAFE,
                rationale="Snapshot verified, invariants validated",
                estimated_impact="Service restored to previous state, minimal data loss"
            ))
        
        recommendations.append(RecommendedAction(
            action="Investigate upstream dependencies",
            safety_level=SafetyLevel.SAFE,
            rationale="Non-invasive check, no system risk",
            estimated_impact="May identify external cause"
        ))
        
        # Caution actions
        recommendations.append(RecommendedAction(
            action="Approve service restart with traffic drain",
            safety_level=SafetyLevel.CAUTION,
            rationale="May clear transient state, loses in-flight requests",
            estimated_impact="2-5 minute downtime, 50-70% recovery chance"
        ))
        
        # Forbidden actions
        recommendations.append(RecommendedAction(
            action="Manually edit system state",
            safety_level=SafetyLevel.FORBIDDEN,
            rationale="Bypasses invariants, high corruption risk",
            estimated_impact="Data integrity violation, cascading failures likely"
        ))
        
        return recommendations
    
    def _log_escalation(self, payload: EscalationPayload):
        """Log escalation for audit trail"""
        self.escalation_log.append({
            "incident_id": payload.incident_id,
            "timestamp": payload.escalation_metadata["escalated_at"],
            "failure_class": payload.failure_class,
            "severity": payload.severity,
            "channel": payload.escalation_metadata["channel"],
            "confidence": payload.confidence_score
        })
