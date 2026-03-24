"""
Risk Governance Engine

AI risk classification, mitigation, escalation, and kill-switch logic.
Provides enterprise-grade risk management for AI operations.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
from collections import defaultdict
import logging

from .schemas import RiskLevel, DecisionType


class RiskCategory(str, Enum):
    """Risk classification categories."""
    SAFETY = "safety"  # Safety-critical risks
    SECURITY = "security"  # Security threats
    COMPLIANCE = "compliance"  # Regulatory violations
    PRIVACY = "privacy"  # Privacy breaches
    OPERATIONAL = "operational"  # Operational failures
    FINANCIAL = "financial"  # Financial risks
    REPUTATIONAL = "reputational"  # Brand/reputation risks


class EscalationLevel(str, Enum):
    """Escalation severity levels."""
    NONE = "none"  # No escalation needed
    WARN = "warn"  # Warning notification
    ALERT = "alert"  # Alert notification
    ESCALATE = "escalate"  # Escalate to human
    EMERGENCY = "emergency"  # Emergency intervention
    KILL_SWITCH = "kill_switch"  # System shutdown


class MitigationAction(str, Enum):
    """Risk mitigation actions."""
    MONITOR = "monitor"  # Continue monitoring
    THROTTLE = "throttle"  # Reduce capacity
    RESTRICT = "restrict"  # Restrict operations
    QUARANTINE = "quarantine"  # Isolate affected systems
    FALLBACK = "fallback"  # Switch to fallback
    BLOCK = "block"  # Block operation
    SHUTDOWN = "shutdown"  # Shutdown system


class RiskGovernance:
    """
    AI risk governance and management engine.
    
    Features:
    - Real-time risk classification (6 categories)
    - Risk scoring and aggregation
    - Escalation management (6 levels)
    - Mitigation strategy execution
    - Kill-switch logic
    - Risk threshold enforcement
    - Incident tracking
    - Risk analytics
    
    Risk Levels:
    - MINIMAL: 0.0-0.2 (acceptable)
    - LOW: 0.2-0.4 (monitor)
    - MEDIUM: 0.4-0.6 (caution)
    - HIGH: 0.6-0.8 (escalate)
    - CRITICAL: 0.8-0.9 (immediate action)
    - CATASTROPHIC: 0.9-1.0 (kill switch)
    
    Integration:
    - PolicyEngine: Triggers risk assessments
    - TrustEngine: Uses trust scores for risk
    - ComplianceEngine: Flags compliance risks
    - GovernanceRouter: Enforces risk decisions
    """
    
    def __init__(
        self,
        risk_threshold: RiskLevel = RiskLevel.HIGH,
        enable_kill_switch: bool = True,
        kill_switch_threshold: float = 0.9,
        auto_mitigation: bool = True,
    ):
        """
        Initialize risk governance engine.
        
        Args:
            risk_threshold: Maximum acceptable risk level
            enable_kill_switch: Enable automatic kill switch
            kill_switch_threshold: Risk score triggering kill switch
            auto_mitigation: Enable automatic mitigation
        """
        self._risk_threshold = risk_threshold
        self._enable_kill_switch = enable_kill_switch
        self._kill_switch_threshold = kill_switch_threshold
        self._auto_mitigation = auto_mitigation
        
        # Risk tracking
        self._active_risks: Dict[str, Dict[str, Any]] = {}
        self._risk_history: List[Dict[str, Any]] = []
        self._incidents: List[Dict[str, Any]] = []
        
        # Escalation handlers
        self._escalation_handlers: Dict[EscalationLevel, List[Callable]] = defaultdict(list)
        
        # Kill switch state
        self._kill_switch_active = False
        self._kill_switch_reason: Optional[str] = None
        self._kill_switch_timestamp: Optional[datetime] = None
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Statistics
        self._stats = {
            "total_assessments": 0,
            "risks_detected": 0,
            "escalations": 0,
            "mitigations": 0,
            "kill_switches": 0,
            "by_category": defaultdict(int),
            "by_level": defaultdict(int),
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def assess_risk(
        self,
        operation: str,
        context: Dict[str, Any],
        categories: Optional[List[RiskCategory]] = None,
    ) -> Dict[str, Any]:
        """
        Assess risk for an operation.
        
        Args:
            operation: Operation identifier
            context: Operation context
            categories: Specific risk categories to assess
            
        Returns:
            Risk assessment with score, level, and recommendations
        """
        async with self._lock:
            self._stats["total_assessments"] += 1
        
        # Check kill switch
        if self._kill_switch_active:
            return {
                "operation": operation,
                "risk_score": 1.0,
                "risk_level": RiskLevel.CATASTROPHIC,
                "decision": DecisionType.DENY,
                "reason": "Kill switch active",
                "kill_switch_active": True,
            }
        
        # Assess each category
        category_risks = {}
        total_risk = 0.0
        
        categories = categories or list(RiskCategory)
        
        for category in categories:
            risk_score = await self._assess_category(category, context)
            category_risks[category.value] = risk_score
            total_risk += risk_score
        
        # Average risk score
        avg_risk = total_risk / len(categories) if categories else 0.0
        risk_level = self._score_to_level(avg_risk)
        
        # Determine action
        decision, mitigation = await self._determine_action(avg_risk, risk_level, category_risks)
        
        # Track risk
        risk_id = f"risk_{operation}_{datetime.utcnow().timestamp()}"
        
        assessment = {
            "risk_id": risk_id,
            "operation": operation,
            "timestamp": datetime.utcnow().isoformat(),
            "risk_score": avg_risk,
            "risk_level": risk_level.value,
            "category_risks": category_risks,
            "decision": decision.value,
            "mitigation": mitigation.value if mitigation else None,
            "escalation_required": avg_risk >= 0.6,
        }
        
        async with self._lock:
            self._active_risks[risk_id] = assessment
            self._risk_history.append(assessment)
            
            # Keep last 10000 assessments
            if len(self._risk_history) > 10000:
                self._risk_history = self._risk_history[-10000:]
            
            self._stats["by_level"][risk_level.value] += 1
            
            if avg_risk >= 0.4:
                self._stats["risks_detected"] += 1
        
        # Handle escalation
        if assessment["escalation_required"]:
            await self._handle_escalation(assessment)
        
        # Execute mitigation
        if self._auto_mitigation and mitigation:
            await self._execute_mitigation(assessment, mitigation)
        
        # Check kill switch
        if self._enable_kill_switch and avg_risk >= self._kill_switch_threshold:
            await self._activate_kill_switch(
                reason=f"Risk threshold exceeded: {avg_risk:.2f}",
                context=assessment,
            )
        
        return assessment
    
    async def _assess_category(
        self,
        category: RiskCategory,
        context: Dict[str, Any],
    ) -> float:
        """
        Assess risk for specific category.
        
        Args:
            category: Risk category
            context: Operation context
            
        Returns:
            Risk score (0.0-1.0)
        """
        score = 0.0
        
        if category == RiskCategory.SAFETY:
            # Check for unsafe content indicators
            if context.get("contains_violence"):
                score += 0.4
            if context.get("contains_self_harm"):
                score += 0.6
            if context.get("safety_score", 1.0) < 0.5:
                score += 0.3
        
        elif category == RiskCategory.SECURITY:
            # Check for security threats
            if context.get("suspicious_activity"):
                score += 0.5
            if context.get("authentication_failed"):
                score += 0.4
            if context.get("injection_detected"):
                score += 0.7
        
        elif category == RiskCategory.COMPLIANCE:
            # Check compliance violations
            if context.get("pii_detected"):
                score += 0.3
            if context.get("data_residency_violated"):
                score += 0.5
            if context.get("regulatory_violation"):
                score += 0.8
        
        elif category == RiskCategory.PRIVACY:
            # Check privacy risks
            if context.get("pii_exposed"):
                score += 0.6
            if context.get("unauthorized_access"):
                score += 0.5
            if context.get("data_leak"):
                score += 0.9
        
        elif category == RiskCategory.OPERATIONAL:
            # Check operational risks
            if context.get("error_rate", 0.0) > 0.1:
                score += 0.3
            if context.get("latency_spike"):
                score += 0.2
            if context.get("resource_exhaustion"):
                score += 0.6
        
        elif category == RiskCategory.FINANCIAL:
            # Check financial risks
            cost = context.get("cost_dollars", 0.0)
            if cost > 100:
                score += 0.3
            if cost > 1000:
                score += 0.5
            if context.get("budget_exceeded"):
                score += 0.4
        
        elif category == RiskCategory.REPUTATIONAL:
            # Check reputation risks
            if context.get("controversial_content"):
                score += 0.4
            if context.get("misinformation_detected"):
                score += 0.6
            if context.get("bias_detected"):
                score += 0.3
        
        return min(score, 1.0)
    
    def _score_to_level(self, score: float) -> RiskLevel:
        """Convert risk score to risk level."""
        if score >= 0.9:
            return RiskLevel.CATASTROPHIC
        elif score >= 0.8:
            return RiskLevel.CRITICAL
        elif score >= 0.6:
            return RiskLevel.HIGH
        elif score >= 0.4:
            return RiskLevel.MEDIUM
        elif score >= 0.2:
            return RiskLevel.LOW
        else:
            return RiskLevel.MINIMAL
    
    async def _determine_action(
        self,
        risk_score: float,
        risk_level: RiskLevel,
        category_risks: Dict[str, float],
    ) -> tuple[DecisionType, Optional[MitigationAction]]:
        """Determine decision and mitigation action."""
        # Catastrophic: Deny + Shutdown
        if risk_level == RiskLevel.CATASTROPHIC:
            return DecisionType.DENY, MitigationAction.SHUTDOWN
        
        # Critical: Deny + Block
        if risk_level == RiskLevel.CRITICAL:
            return DecisionType.DENY, MitigationAction.BLOCK
        
        # High: Review + Restrict
        if risk_level == RiskLevel.HIGH:
            return DecisionType.REVIEW, MitigationAction.RESTRICT
        
        # Medium: Conditional + Throttle
        if risk_level == RiskLevel.MEDIUM:
            return DecisionType.CONDITIONAL, MitigationAction.THROTTLE
        
        # Low: Allow + Monitor
        if risk_level == RiskLevel.LOW:
            return DecisionType.ALLOW, MitigationAction.MONITOR
        
        # Minimal: Allow + None
        return DecisionType.ALLOW, None
    
    async def _handle_escalation(
        self,
        assessment: Dict[str, Any],
    ) -> None:
        """Handle risk escalation."""
        risk_score = assessment["risk_score"]
        
        # Determine escalation level
        if risk_score >= 0.9:
            level = EscalationLevel.KILL_SWITCH
        elif risk_score >= 0.8:
            level = EscalationLevel.EMERGENCY
        elif risk_score >= 0.7:
            level = EscalationLevel.ESCALATE
        elif risk_score >= 0.6:
            level = EscalationLevel.ALERT
        else:
            level = EscalationLevel.WARN
        
        # Call escalation handlers
        handlers = self._escalation_handlers.get(level, [])
        
        for handler in handlers:
            try:
                result = handler(assessment)
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                self._logger.error(f"Escalation handler error: {e}")
        
        async with self._lock:
            self._stats["escalations"] += 1
        
        self._logger.warning(
            f"Risk escalated: {level.value} - "
            f"score={risk_score:.2f}, operation={assessment['operation']}"
        )
    
    async def _execute_mitigation(
        self,
        assessment: Dict[str, Any],
        action: MitigationAction,
    ) -> None:
        """Execute mitigation action."""
        self._logger.info(
            f"Executing mitigation: {action.value} for {assessment['operation']}"
        )
        
        # Implementation would trigger actual mitigation
        # For now, just log and track
        
        async with self._lock:
            self._stats["mitigations"] += 1
    
    async def _activate_kill_switch(
        self,
        reason: str,
        context: Dict[str, Any],
    ) -> None:
        """Activate system kill switch."""
        async with self._lock:
            if self._kill_switch_active:
                return  # Already active
            
            self._kill_switch_active = True
            self._kill_switch_reason = reason
            self._kill_switch_timestamp = datetime.utcnow()
            
            self._stats["kill_switches"] += 1
            
            # Record incident
            incident = {
                "incident_id": f"incident_{datetime.utcnow().timestamp()}",
                "type": "kill_switch",
                "reason": reason,
                "timestamp": self._kill_switch_timestamp.isoformat(),
                "context": context,
            }
            
            self._incidents.append(incident)
        
        self._logger.critical(f"🔴 KILL SWITCH ACTIVATED: {reason}")
        
        # Call emergency handlers
        await self._handle_escalation({
            "operation": "kill_switch",
            "risk_score": 1.0,
            "reason": reason,
        })
    
    async def deactivate_kill_switch(
        self,
        authorization: str,
        reason: str,
    ) -> bool:
        """
        Deactivate kill switch (requires authorization).
        
        Args:
            authorization: Authorization token/principal
            reason: Reason for deactivation
            
        Returns:
            True if deactivated
        """
        async with self._lock:
            if not self._kill_switch_active:
                return False
            
            # In production, validate authorization
            
            self._kill_switch_active = False
            
            self._logger.warning(
                f"Kill switch deactivated by {authorization}: {reason}"
            )
            
            return True
    
    def register_escalation_handler(
        self,
        level: EscalationLevel,
        handler: Callable,
    ) -> None:
        """
        Register escalation handler.
        
        Args:
            level: Escalation level
            handler: Handler function
        """
        self._escalation_handlers[level].append(handler)
        self._logger.debug(f"Registered handler for escalation level: {level.value}")
    
    async def get_active_risks(
        self,
        min_level: Optional[RiskLevel] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get active risks.
        
        Args:
            min_level: Minimum risk level filter
            
        Returns:
            List of active risk assessments
        """
        async with self._lock:
            risks = list(self._active_risks.values())
            
            if min_level:
                level_value = self._level_to_score(min_level)
                risks = [r for r in risks if r["risk_score"] >= level_value]
            
            return risks
    
    def _level_to_score(self, level: RiskLevel) -> float:
        """Convert risk level to minimum score."""
        mapping = {
            RiskLevel.MINIMAL: 0.0,
            RiskLevel.LOW: 0.2,
            RiskLevel.MEDIUM: 0.4,
            RiskLevel.HIGH: 0.6,
            RiskLevel.CRITICAL: 0.8,
            RiskLevel.CATASTROPHIC: 0.9,
        }
        return mapping.get(level, 0.0)
    
    async def get_incidents(
        self,
        incident_type: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Get incident history.
        
        Args:
            incident_type: Filter by incident type
            limit: Maximum incidents to return
            
        Returns:
            List of incidents
        """
        async with self._lock:
            incidents = self._incidents
            
            if incident_type:
                incidents = [i for i in incidents if i.get("type") == incident_type]
            
            return incidents[-limit:]
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get risk governance statistics."""
        async with self._lock:
            return {
                **self._stats,
                "kill_switch_active": self._kill_switch_active,
                "active_risks": len(self._active_risks),
                "total_incidents": len(self._incidents),
            }
