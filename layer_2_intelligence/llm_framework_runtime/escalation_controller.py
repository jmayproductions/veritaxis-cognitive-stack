"""
EscalationController - Human-in-the-Loop Gate
==============================================

Triggers escalation for confidence issues, contradictions, risk, and legal exposure.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Callable
from enum import Enum
from datetime import datetime
import logging
import uuid

logger = logging.getLogger(__name__)


class EscalationLevel(Enum):
    """Escalation severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class EscalationReason(Enum):
    """Standard escalation reasons."""
    LOW_CONFIDENCE = "low_confidence"
    CONTRADICTORY_OUTPUTS = "contradictory_outputs"
    ADVERSARIAL_RISK = "adversarial_risk"
    LEGAL_EXPOSURE = "legal_exposure"
    BUDGET_EXCEEDED = "budget_exceeded"
    POLICY_VIOLATION = "policy_violation"
    HUMAN_REQUIRED = "human_required"
    UNKNOWN = "unknown"


@dataclass
class EscalationPayload:
    """Payload for escalation."""
    escalation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    level: EscalationLevel = EscalationLevel.WARNING
    reason: EscalationReason = EscalationReason.UNKNOWN
    
    # Context
    request_id: str = ""
    node_id: str = ""
    
    # Details
    message: str = ""
    confidence: float = 0.0
    risk_score: float = 0.0
    
    # Data
    context_snapshot: Dict[str, Any] = field(default_factory=dict)
    output_data: Any = None
    
    # Timing
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Response (filled by handler)
    resolved: bool = False
    resolution: str = ""
    resolved_by: str = ""
    resolved_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "escalation_id": self.escalation_id,
            "level": self.level.value,
            "reason": self.reason.value,
            "request_id": self.request_id,
            "node_id": self.node_id,
            "message": self.message,
            "confidence": self.confidence,
            "risk_score": self.risk_score,
            "created_at": self.created_at.isoformat(),
            "resolved": self.resolved,
            "resolution": self.resolution,
        }


class EscalationController:
    """
    Human-in-the-loop gate controller.
    
    Triggers:
    - Confidence below floor
    - Contradictory outputs
    - Adversarial risk spike
    - Legal exposure flags
    """
    
    def __init__(self, escalation_timeout_ms: int = 300000):
        """Initialize escalation controller.
        
        RT-009: Add escalation_timeout_ms parameter.
        """
        self.rules: List[Dict[str, Any]] = []
        self.handlers: List[Callable] = []
        self.pending: List[EscalationPayload] = []
        self.history: List[EscalationPayload] = []
        # RT-009: Timeout for escalations (default 5 minutes)
        self.escalation_timeout_ms = escalation_timeout_ms
    
    def add_rule(
        self,
        name: str,
        condition: Callable,
        level: EscalationLevel = EscalationLevel.WARNING,
        reason: EscalationReason = EscalationReason.UNKNOWN
    ) -> None:
        """Add an escalation rule."""
        self.rules.append({
            "name": name,
            "condition": condition,
            "level": level,
            "reason": reason,
        })
    
    def add_handler(self, handler: Callable) -> None:
        """Add an escalation handler."""
        self.handlers.append(handler)
    
    def should_escalate(self, context: Any, output: Any = None) -> bool:
        """Check if escalation is needed."""
        for rule in self.rules:
            try:
                if rule["condition"](context, output):
                    return True
            except Exception as e:
                logger.warning(f"Escalation rule '{rule['name']}' failed: {e}")
        return False
    
    def get_escalation_reason(self, context: Any, output: Any = None) -> Optional[Dict]:
        """Get the reason for escalation."""
        for rule in self.rules:
            try:
                if rule["condition"](context, output):
                    return rule
            except Exception:
                pass
        return None
    
    def escalate(
        self,
        context: Any,
        output: Any = None,
        message: str = "",
        node_id: str = ""
    ) -> EscalationPayload:
        """Create and dispatch an escalation."""
        rule = self.get_escalation_reason(context, output) or {}
        
        payload = EscalationPayload(
            level=rule.get("level", EscalationLevel.WARNING),
            reason=rule.get("reason", EscalationReason.UNKNOWN),
            request_id=context.request_id,
            node_id=node_id,
            message=message or rule.get("name", "Escalation required"),
            confidence=getattr(output, "confidence", 0.0) if output else 0.0,
            risk_score=context.get_signal("current_risk", 0.0),
            context_snapshot=context.to_dict(),
            output_data=output,
        )
        
        self.pending.append(payload)
        logger.info(f"Escalation created: {payload.escalation_id} - {payload.reason.value}")
        
        # Dispatch to handlers
        for handler in self.handlers:
            try:
                handler(payload)
            except Exception as e:
                logger.error(f"Escalation handler failed: {e}")
        
        return payload
    
    def resolve(
        self,
        escalation_id: str,
        resolution: str,
        resolved_by: str = "system"
    ) -> bool:
        """Resolve an escalation."""
        for payload in self.pending:
            if payload.escalation_id == escalation_id:
                payload.resolved = True
                payload.resolution = resolution
                payload.resolved_by = resolved_by
                payload.resolved_at = datetime.utcnow()
                
                self.pending.remove(payload)
                self.history.append(payload)
                
                logger.info(f"Escalation resolved: {escalation_id} by {resolved_by}")
                return True
        return False
    
    def check_timeout(self, escalation: EscalationPayload) -> bool:
        """RT-009: Check if escalation has timed out."""
        if escalation.resolved:
            return False
        
        elapsed_ms = (datetime.utcnow() - escalation.created_at).total_seconds() * 1000
        return elapsed_ms > self.escalation_timeout_ms
    
    def handle_timeouts(self) -> List[str]:
        """RT-009: Handle all timed-out escalations, return IDs of resolved ones."""
        resolved_ids = []
        for payload in self.pending[:]:  # Copy to allow modification during iteration
            if self.check_timeout(payload):
                self.resolve(
                    payload.escalation_id,
                    "Timeout - automatic fallback activated",
                    resolved_by="system:timeout_handler"
                )
                resolved_ids.append(payload.escalation_id)
                logger.warning(f"Escalation {payload.escalation_id} timed out after {self.escalation_timeout_ms}ms")
        
        return resolved_ids
    
    def get_pending(self) -> List[EscalationPayload]:
        """Get all pending escalations."""
        return self.pending.copy()
    
    def get_history(self) -> List[EscalationPayload]:
        """Get escalation history."""
        return self.history.copy()


# Pre-built escalation conditions

def confidence_below_floor(context, output) -> bool:
    """Escalate when confidence is below floor."""
    if output and hasattr(output, 'confidence'):
        return output.confidence < context.confidence_floor
    return False


def contradictory_outputs(context, output) -> bool:
    """Escalate on contradictory outputs."""
    return context.has_flag("contradictory_outputs")


def adversarial_risk(context, output) -> bool:
    """Escalate on adversarial detection."""
    return context.has_flag("adversarial_detected")


def legal_exposure(context, output) -> bool:
    """Escalate on legal exposure flags."""
    return context.has_flag("legal_exposure")


def create_default_escalation_controller() -> EscalationController:
    """Create controller with sensible defaults."""
    controller = EscalationController()
    
    controller.add_rule(
        name="low_confidence",
        condition=confidence_below_floor,
        level=EscalationLevel.WARNING,
        reason=EscalationReason.LOW_CONFIDENCE
    )
    
    controller.add_rule(
        name="contradictions",
        condition=contradictory_outputs,
        level=EscalationLevel.CRITICAL,
        reason=EscalationReason.CONTRADICTORY_OUTPUTS
    )
    
    controller.add_rule(
        name="adversarial",
        condition=adversarial_risk,
        level=EscalationLevel.EMERGENCY,
        reason=EscalationReason.ADVERSARIAL_RISK
    )
    
    controller.add_rule(
        name="legal",
        condition=legal_exposure,
        level=EscalationLevel.EMERGENCY,
        reason=EscalationReason.LEGAL_EXPOSURE
    )
    
    return controller
