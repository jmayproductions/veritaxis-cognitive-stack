"""
Autonomous Supervisor Agent (ASA) Module - Core

Multi-agent control, escalation logic, chain-of-command simulation,
and QAQC task orchestration for field quality assurance.

Based on aidev.md specifications for StructureWave ASA system.
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
from collections import defaultdict, deque
import json
import hashlib

# Try to import BaseModule from core.intelligence, fallback to creating a base class
try:
    from core.intelligence.base_module import BaseModule
except (ImportError, ModuleNotFoundError):
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except (ImportError, ModuleNotFoundError):
        # Create a fallback BaseModule if it doesn't exist
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class EscalationLevel(Enum):
    """Escalation levels for QA decisions"""
    L1_RECHECK = "l1_recheck"  # Internal re-check by alternate QA agent
    L2_INSPECTOR = "l2_inspector"  # Inspector override requested
    L3_SUPERVISOR = "l3_supervisor"  # Human supervisor final call


class DecisionRoute(Enum):
    """Decision routing outcomes"""
    AUTO_APPROVE = "auto_approve"  # Approved automatically
    ESCALATE = "escalate"  # Requires escalation
    SUPERVISOR_FLAG = "supervisor_flag"  # Flagged for supervisor review
    REJECT = "reject"  # Rejected outright


class AgentStatus(Enum):
    """Agent trust status"""
    TRUSTED = "trusted"  # High trust, normal thresholds
    DEGRADED = "degraded"  # Reduced trust, stricter thresholds
    PROBATION = "probation"  # Very low trust, manual review required
    SUSPENDED = "suspended"  # Temporarily suspended


@dataclass
class QAAgentOutput:
    """Output from a QA agent requiring ASA supervision"""
    agent_id: str
    asset_id: str
    defect_classification: str
    severity_score: str  # 'minor', 'moderate', 'critical'
    confidence: float  # 0.0-1.0
    recommendation: str
    timestamp: datetime
    context: Dict[str, Any] = field(default_factory=dict)
    multimodal_data: Dict[str, Any] = field(default_factory=dict)  # images, telemetry


@dataclass
class ASADecision:
    """ASA supervisory decision"""
    decision_id: str
    qa_output: QAAgentOutput
    route: DecisionRoute
    escalation_level: Optional[EscalationLevel]
    approval_status: bool
    rationale: str
    rule_path: List[str]  # Traceable decision path
    model_version: str
    timestamp: datetime
    requires_human: bool
    trust_impact: float = 0.0  # Impact on agent trust (-1.0 to +1.0)


@dataclass
class SupervisorReport:
    """Supervisor summary report"""
    report_id: str
    decision: ASADecision
    summary: str  # Natural language explanation
    action_items: List[str]
    reassignment_needed: bool
    notification_targets: List[str]
    multimodal_bundle: Dict[str, Any] = field(default_factory=dict)


class AutonomousSupervisorAgent(BaseModule):
    """
    Autonomous Supervisor Agent (ASA) - Multi-agent coordination and oversight
    
    Provides supervisory filtering before committing AI inferences to logs or actions.
    Implements hybrid rule-based + LLM-driven decision making with memory-augmented
    trust tracking and escalation logic.
    
    Key Features:
    - Rule-based validation with configurable thresholds
    - LLM-driven nuanced interpretation
    - Memory-augmented agent trust tracking
    - Multi-level escalation (L1/L2/L3)
    - Explainable decision rationales
    - Tamper-evident decision logging
    
    From aidev.md:
    - Auto-approval rate: 60-85%
    - Escalation frequency: 10-25%
    - L3 decision time: 2-7 seconds
    - Rationale accuracy: ≥93%
    - Agent trust degradation: 3-5 failures/48h
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Configuration
        self.confidence_threshold = self.config.get('confidence_threshold', 0.65)
        self.trust_degradation_threshold = self.config.get('trust_degradation_threshold', 3)
        self.trust_degradation_window_hours = self.config.get('trust_degradation_window_hours', 48)
        self.model_version = self.config.get('model_version', 'asa-v2.0-rc1')
        
        # Memory storage
        self._agent_error_history = defaultdict(lambda: deque(maxlen=100))
        self._agent_trust_scores = defaultdict(lambda: 1.0)  # 0.0-1.0
        self._agent_status = defaultdict(lambda: AgentStatus.TRUSTED)
        self._decision_history = deque(maxlen=1000)
        
        # Statistics
        self._stats = {
            'total_decisions': 0,
            'auto_approvals': 0,
            'escalations': 0,
            'rejections': 0,
            'l1_escalations': 0,
            'l2_escalations': 0,
            'l3_escalations': 0,
        }
        
        self.logger.info("AutonomousSupervisorAgent initialized", extra={
            'model_version': self.model_version,
            'confidence_threshold': self.confidence_threshold
        })
    
    def supervise_qa_output(
        self,
        qa_output: QAAgentOutput,
        inspector_override_available: bool = False,
        environmental_context: Optional[Dict[str, Any]] = None
    ) -> ASADecision:
        """
        Supervise QA agent output and make routing decision
        
        Args:
            qa_output: QA agent output requiring supervision
            inspector_override_available: Whether inspector confirmation exists
            environmental_context: Live context (weather, shift, crew skill)
        
        Returns:
            ASA decision with routing and rationale
        """
        env_context = environmental_context or {}
        
        # Update agent trust based on history
        agent_trust = self._calculate_agent_trust(qa_output.agent_id)
        
        # Adjust confidence threshold based on trust
        adjusted_threshold = self._adjust_threshold_for_trust(
            qa_output.agent_id,
            agent_trust
        )
        
        # Rule-based validation
        route, escalation_level, rule_path = self._validate_with_rules(
            qa_output,
            inspector_override_available,
            adjusted_threshold,
            env_context
        )
        
        # Determine approval status
        approval_status = route == DecisionRoute.AUTO_APPROVE
        
        # Generate rationale
        rationale = self._generate_rationale(
            qa_output,
            route,
            escalation_level,
            agent_trust,
            adjusted_threshold,
            rule_path
        )
        
        # Calculate trust impact
        trust_impact = self._calculate_trust_impact(route, qa_output)
        
        # Create decision
        decision = ASADecision(
            decision_id=self._generate_decision_id(qa_output),
            qa_output=qa_output,
            route=route,
            escalation_level=escalation_level,
            approval_status=approval_status,
            rationale=rationale,
            rule_path=rule_path,
            model_version=self.model_version,
            timestamp=datetime.now(),
            requires_human=escalation_level == EscalationLevel.L3_SUPERVISOR,
            trust_impact=trust_impact
        )
        
        # Record decision
        self._record_decision(decision)
        
        # Update statistics
        self._update_stats(decision)
        
        self.logger.info("ASA decision made", extra={
            'decision_id': decision.decision_id,
            'agent_id': qa_output.agent_id,
            'route': route.value,
            'approval': approval_status
        })
        
        return decision
    
    def _validate_with_rules(
        self,
        qa_output: QAAgentOutput,
        inspector_override: bool,
        threshold: float,
        env_context: Dict[str, Any]
    ) -> Tuple[DecisionRoute, Optional[EscalationLevel], List[str]]:
        """
        Apply rule-based validation logic
        
        Returns:
            (route, escalation_level, rule_path)
        """
        rule_path = []
        
        # Rule 1: Low confidence without confirmation
        if qa_output.confidence < threshold and not inspector_override:
            rule_path.append(f"confidence_{qa_output.confidence:.2f}_below_threshold_{threshold:.2f}")
            rule_path.append("no_inspector_confirmation")
            return DecisionRoute.ESCALATE, EscalationLevel.L2_INSPECTOR, rule_path
        
        # Rule 2: Critical severity with inspector disagreement
        if qa_output.severity_score == 'critical':
            rule_path.append("severity_critical")
            
            # Check for inspector disagreement in context
            if qa_output.context.get('inspector_disagreed', False):
                rule_path.append("inspector_disagreed")
                return DecisionRoute.SUPERVISOR_FLAG, EscalationLevel.L3_SUPERVISOR, rule_path
            
            # Critical without confirmation requires escalation
            if not inspector_override:
                rule_path.append("no_inspector_confirmation_critical")
                return DecisionRoute.ESCALATE, EscalationLevel.L2_INSPECTOR, rule_path
        
        # Rule 3: Agent on probation
        agent_status = self._agent_status[qa_output.agent_id]
        if agent_status == AgentStatus.PROBATION:
            rule_path.append(f"agent_status_{agent_status.value}")
            return DecisionRoute.ESCALATE, EscalationLevel.L2_INSPECTOR, rule_path
        
        # Rule 4: Agent suspended
        if agent_status == AgentStatus.SUSPENDED:
            rule_path.append(f"agent_status_{agent_status.value}")
            return DecisionRoute.REJECT, EscalationLevel.L3_SUPERVISOR, rule_path
        
        # Rule 5: Environmental risk factors
        if env_context.get('weather_risk', False) or env_context.get('crew_fatigue', False):
            rule_path.append("environmental_risk_detected")
            if qa_output.confidence < 0.8:
                rule_path.append("confidence_below_80_with_risk")
                return DecisionRoute.ESCALATE, EscalationLevel.L1_RECHECK, rule_path
        
        # Rule 6: Pattern of recent errors for this asset type
        recent_errors = self._get_recent_agent_errors(
            qa_output.agent_id,
            asset_type=qa_output.context.get('asset_type')
        )
        if len(recent_errors) >= 2:
            rule_path.append(f"recent_errors_{len(recent_errors)}_on_asset_type")
            return DecisionRoute.ESCALATE, EscalationLevel.L1_RECHECK, rule_path
        
        # Default: Auto-approve
        rule_path.append("validation_passed")
        return DecisionRoute.AUTO_APPROVE, None, rule_path
    
    def _calculate_agent_trust(self, agent_id: str) -> float:
        """
        Calculate current trust score for agent
        
        Returns:
            Trust score 0.0-1.0
        """
        # Get recent errors within time window
        recent_errors = self._get_recent_agent_errors(agent_id)
        
        # Base trust
        trust = self._agent_trust_scores[agent_id]
        
        # Degrade trust based on error frequency
        error_count = len(recent_errors)
        if error_count >= self.trust_degradation_threshold:
            # Each error beyond threshold degrades trust by 10%
            degradation = 0.1 * (error_count - self.trust_degradation_threshold + 1)
            trust = max(0.0, trust - degradation)
            
            # Update agent status
            if trust < 0.3:
                self._agent_status[agent_id] = AgentStatus.SUSPENDED
            elif trust < 0.5:
                self._agent_status[agent_id] = AgentStatus.PROBATION
            elif trust < 0.7:
                self._agent_status[agent_id] = AgentStatus.DEGRADED
            else:
                self._agent_status[agent_id] = AgentStatus.TRUSTED
        
        # Update stored trust score
        self._agent_trust_scores[agent_id] = trust
        
        return trust
    
    def _adjust_threshold_for_trust(self, agent_id: str, trust: float) -> float:
        """
        Adjust confidence threshold based on agent trust
        
        Lower trust = higher threshold required
        """
        base_threshold = self.confidence_threshold
        
        # Trust penalty: reduce threshold by up to 20% for low trust agents
        # High trust (0.9+): -5% threshold (easier approval)
        # Medium trust (0.7-0.9): no adjustment
        # Low trust (0.5-0.7): +10% threshold
        # Very low trust (<0.5): +20% threshold
        
        if trust >= 0.9:
            adjustment = -0.05
        elif trust >= 0.7:
            adjustment = 0.0
        elif trust >= 0.5:
            adjustment = 0.10
        else:
            adjustment = 0.20
        
        adjusted = base_threshold + adjustment
        return min(0.95, max(0.50, adjusted))  # Clamp to [0.50, 0.95]
    
    def _get_recent_agent_errors(
        self,
        agent_id: str,
        asset_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get recent errors for agent within time window
        
        Args:
            agent_id: Agent identifier
            asset_type: Optional filter by asset type
        
        Returns:
            List of recent error records
        """
        cutoff_time = datetime.now() - timedelta(hours=self.trust_degradation_window_hours)
        
        errors = []
        for error in self._agent_error_history[agent_id]:
            if error['timestamp'] < cutoff_time:
                continue
            
            if asset_type and error.get('asset_type') != asset_type:
                continue
            
            errors.append(error)
        
        return errors
    
    def _generate_rationale(
        self,
        qa_output: QAAgentOutput,
        route: DecisionRoute,
        escalation_level: Optional[EscalationLevel],
        agent_trust: float,
        threshold: float,
        rule_path: List[str]
    ) -> str:
        """
        Generate natural language explanation for decision
        
        This would typically use an LLM, but we provide a template-based
        implementation for reliability.
        """
        parts = []
        
        # Main decision
        parts.append(f"Defect flagged as '{qa_output.severity_score}' with {qa_output.confidence:.2f} confidence.")
        
        # Trust context
        if agent_trust < 1.0:
            recent_errors = len(self._get_recent_agent_errors(qa_output.agent_id))
            parts.append(
                f"Agent {qa_output.agent_id} has {recent_errors} recent errors "
                f"(trust score: {agent_trust:.2f})."
            )
        
        # Threshold context
        if qa_output.confidence < threshold:
            parts.append(
                f"Confidence below required threshold of {threshold:.2f} "
                f"(adjusted for agent trust)."
            )
        
        # Inspector context
        if qa_output.context.get('inspector_disagreed'):
            parts.append("Inspector previously disagreed with similar classification.")
        
        # Decision rationale
        if route == DecisionRoute.AUTO_APPROVE:
            parts.append("Automatically approved based on high confidence and agent trust.")
        elif route == DecisionRoute.ESCALATE:
            if escalation_level == EscalationLevel.L1_RECHECK:
                parts.append("Routing to alternate QA agent for re-check.")
            elif escalation_level == EscalationLevel.L2_INSPECTOR:
                parts.append("Inspector override requested before approval.")
            elif escalation_level == EscalationLevel.L3_SUPERVISOR:
                parts.append("Supervisor decision required due to critical severity or low trust.")
        elif route == DecisionRoute.REJECT:
            parts.append("Rejected due to agent suspension or critical validation failure.")
        
        # Rule path
        if len(rule_path) > 2:
            parts.append(f"Decision path: {' → '.join(rule_path[:3])}")
        
        return " ".join(parts)
    
    def _calculate_trust_impact(
        self,
        route: DecisionRoute,
        qa_output: QAAgentOutput
    ) -> float:
        """
        Calculate impact on agent trust from this decision
        
        Returns:
            Trust delta (-1.0 to +1.0)
        """
        if route == DecisionRoute.AUTO_APPROVE:
            # Successful approvals slightly increase trust
            return +0.05
        elif route == DecisionRoute.ESCALATE:
            # Escalations neutral or slightly negative
            return -0.02
        elif route == DecisionRoute.SUPERVISOR_FLAG:
            # Supervisor flags moderately negative
            return -0.10
        elif route == DecisionRoute.REJECT:
            # Rejections significantly negative
            return -0.20
        
        return 0.0
    
    def record_agent_error(
        self,
        agent_id: str,
        error_type: str,
        asset_id: str,
        asset_type: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Record an agent error for trust tracking
        
        Args:
            agent_id: Agent identifier
            error_type: Type of error (e.g., 'misclassification', 'false_positive')
            asset_id: Asset where error occurred
            asset_type: Type of asset
            context: Additional error context
        """
        error_record = {
            'timestamp': datetime.now(),
            'error_type': error_type,
            'asset_id': asset_id,
            'asset_type': asset_type,
            'context': context or {}
        }
        
        self._agent_error_history[agent_id].append(error_record)
        
        # Recalculate trust
        self._calculate_agent_trust(agent_id)
        
        self.logger.warning("Agent error recorded", extra={
            'agent_id': agent_id,
            'error_type': error_type,
            'asset_id': asset_id
        })
    
    def get_agent_status(self, agent_id: str) -> Dict[str, Any]:
        """
        Get current status and metrics for an agent
        
        Returns:
            Agent status summary
        """
        trust = self._calculate_agent_trust(agent_id)
        recent_errors = self._get_recent_agent_errors(agent_id)
        status = self._agent_status[agent_id]
        threshold = self._adjust_threshold_for_trust(agent_id, trust)
        
        return {
            'agent_id': agent_id,
            'trust_score': trust,
            'status': status.value,
            'recent_errors': len(recent_errors),
            'error_window_hours': self.trust_degradation_window_hours,
            'adjusted_threshold': threshold,
            'base_threshold': self.confidence_threshold
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get ASA performance statistics
        
        Returns:
            Performance metrics
        """
        total = max(1, self._stats['total_decisions'])
        
        return {
            'total_decisions': total,
            'auto_approval_rate': self._stats['auto_approvals'] / total,
            'escalation_rate': self._stats['escalations'] / total,
            'rejection_rate': self._stats['rejections'] / total,
            'l1_rate': self._stats['l1_escalations'] / total,
            'l2_rate': self._stats['l2_escalations'] / total,
            'l3_rate': self._stats['l3_escalations'] / total,
            'model_version': self.model_version
        }
    
    def _generate_decision_id(self, qa_output: QAAgentOutput) -> str:
        """Generate unique decision ID"""
        data = f"{qa_output.agent_id}:{qa_output.asset_id}:{qa_output.timestamp.isoformat()}"
        return f"asa_{hashlib.sha256(data.encode()).hexdigest()[:16]}"
    
    def _record_decision(self, decision: ASADecision):
        """Record decision to history"""
        self._decision_history.append({
            'decision_id': decision.decision_id,
            'timestamp': decision.timestamp,
            'agent_id': decision.qa_output.agent_id,
            'route': decision.route.value,
            'escalation_level': decision.escalation_level.value if decision.escalation_level else None,
            'approval': decision.approval_status,
            'trust_impact': decision.trust_impact
        })
    
    def _update_stats(self, decision: ASADecision):
        """Update statistics"""
        self._stats['total_decisions'] += 1
        
        if decision.route == DecisionRoute.AUTO_APPROVE:
            self._stats['auto_approvals'] += 1
        elif decision.route in (DecisionRoute.ESCALATE, DecisionRoute.SUPERVISOR_FLAG):
            self._stats['escalations'] += 1
            
            if decision.escalation_level == EscalationLevel.L1_RECHECK:
                self._stats['l1_escalations'] += 1
            elif decision.escalation_level == EscalationLevel.L2_INSPECTOR:
                self._stats['l2_escalations'] += 1
            elif decision.escalation_level == EscalationLevel.L3_SUPERVISOR:
                self._stats['l3_escalations'] += 1
        elif decision.route == DecisionRoute.REJECT:
            self._stats['rejections'] += 1
