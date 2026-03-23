"""
GovernanceCore - Governance Router
==================================

Central orchestration for all governance functions.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional

from .schemas import (
    GovernanceContext,
    Decision,
    DecisionType,
    RiskLevel,
    TrustLevel,
    AuditEventType,
    PolicyType,
    ComplianceFramework,
    LineageType,
    ExplainabilityMethod,
)

from .audit_trail import AuditTrailManager
from .lineage import LineageTracker
from .policy_engine import PolicyEngine
from .request_lineage import RequestLineage
from .prompt_lineage import PromptLineage


class GovernanceRouter:
    """
    Central governance orchestration.
    
    Coordinates:
    - Policy enforcement
    - Audit logging
    - Lineage tracking
    - Compliance checking
    - Trust evaluation
    - Explainability
    """
    
    def __init__(
        self,
        enable_audit: bool = True,
        enable_lineage: bool = True,
        enable_policy: bool = True,
        enable_compliance: bool = True,
        compliance_modes: Optional[List[ComplianceFramework]] = None,
        default_risk_tolerance: RiskLevel = RiskLevel.MEDIUM
    ):
        """
        Initialize governance router.
        
        Args:
            enable_audit: Enable audit trail
            enable_lineage: Enable lineage tracking
            enable_policy: Enable policy enforcement
            enable_compliance: Enable compliance checks
            compliance_modes: Active compliance frameworks
            default_risk_tolerance: Default risk tolerance
        """
        # Feature flags
        self.enable_audit = enable_audit
        self.enable_lineage = enable_lineage
        self.enable_policy = enable_policy
        self.enable_compliance = enable_compliance
        
        # Configuration
        self.compliance_modes = compliance_modes or []
        self.default_risk_tolerance = default_risk_tolerance
        
        # Core components
        self.audit = AuditTrailManager() if enable_audit else None
        self.lineage_tracker = LineageTracker() if enable_lineage else None
        self.policy_engine = PolicyEngine() if enable_policy else None
        
        # Lineage managers
        self.request_lineage = RequestLineage(self.lineage_tracker) if enable_lineage else None
        self.prompt_lineage = PromptLineage(self.lineage_tracker) if enable_lineage else None
        
        # Statistics
        self._stats = {
            "total_requests": 0,
            "requests_allowed": 0,
            "requests_denied": 0,
            "requests_reviewed": 0,
            "violations_detected": 0
        }
        
        # Lock for thread-safety
        self._lock = asyncio.Lock()
    
    async def start(self):
        """Start governance router."""
        pass  # Initialization complete in __init__
    
    async def stop(self):
        """Stop governance router."""
        pass  # Cleanup if needed
    
    async def govern_request(
        self,
        request_id: str,
        request_data: Dict[str, Any],
        user_id: str = "",
        session_id: str = "",
        context: Optional[GovernanceContext] = None
    ) -> Decision:
        """
        Apply governance to a request.
        
        Args:
            request_id: Request identifier
            request_data: Request data
            user_id: User identifier
            session_id: Session identifier
            context: Governance context
            
        Returns:
            Governance decision
        """
        async with self._lock:
            start_time = datetime.utcnow()
            
            # Create default context if not provided
            if not context:
                context = GovernanceContext(
                    request_id=request_id,
                    session_id=session_id,
                    user_id=user_id,
                    risk_tolerance=self.default_risk_tolerance,
                    compliance_modes=self.compliance_modes
                )
            
            decision = Decision(
                request_id=request_id,
                session_id=session_id,
                user_id=user_id,
                decision_type=DecisionType.ALLOW,
                description="Request governance evaluation",
                decision_maker="governance_router",
                decision_maker_type="automated"
            )
            
            # Track request lineage
            if self.enable_lineage and self.request_lineage:
                try:
                    node = await self.request_lineage.track_request_received(
                        request_id=request_id,
                        source=request_data.get("source", "unknown"),
                        endpoint=request_data.get("endpoint", "/"),
                        method=request_data.get("method", "POST"),
                        metadata={"user_id": user_id, "session_id": session_id}
                    )
                    decision.lineage_graph_id = node.node_id
                except Exception as e:
                    # Log but don't fail
                    if self.enable_audit and self.audit:
                        await self.audit.log(
                            event_type=AuditEventType.LINEAGE,
                            action="track_request",
                            resource=request_id,
                            outcome="error",
                            metadata={"error": str(e)}
                        )
            
            # Policy evaluation
            if self.enable_policy and self.policy_engine:
                try:
                    evaluation = await self.policy_engine.evaluate(
                        request_id=request_id,
                        context={
                            **request_data,
                            "user_id": user_id,
                            "session_id": session_id,
                            "risk_tolerance": context.risk_tolerance.value
                        }
                    )
                    
                    # Update decision based on policy
                    decision.decision_type = evaluation.decision
                    decision.rationale = evaluation.explanation
                    decision.confidence = evaluation.confidence
                    decision.risk_assessment = evaluation.risk_level
                    decision.policies_applied = evaluation.rules_evaluated
                    decision.rules_triggered = evaluation.rules_triggered
                    
                    # Record violations
                    if evaluation.violations:
                        self._stats["violations_detected"] += len(evaluation.violations)
                        decision.metadata["violations"] = evaluation.violations
                    
                except Exception as e:
                    # Log but default to REVIEW for safety
                    decision.decision_type = DecisionType.REVIEW
                    decision.rationale = f"Policy evaluation error: {str(e)}"
                    
                    if self.enable_audit and self.audit:
                        await self.audit.log(
                            event_type=AuditEventType.POLICY_CHECK,
                            action="evaluate_policies",
                            resource=request_id,
                            outcome="error",
                            metadata={"error": str(e)}
                        )
            
            # Compliance checks
            if self.enable_compliance and self.compliance_modes:
                # Verify compliance requirements
                compliance_results = {}
                for framework in self.compliance_modes:
                    # Basic compliance check (can be extended)
                    compliance_results[framework.value] = (
                        decision.decision_type != DecisionType.DENY
                    )
                
                decision.metadata["compliance_results"] = compliance_results
            
            # Audit logging
            if self.enable_audit and self.audit:
                try:
                    await self.audit.log(
                        event_type=AuditEventType.DECISION,
                        action="govern_request",
                        resource=request_id,
                        outcome=decision.decision_type.value,
                        request_id=request_id,
                        session_id=session_id,
                        user_id=user_id,
                        policy_decision=decision.decision_type,
                        risk_level=decision.risk_assessment,
                        compliance_frameworks=self.compliance_modes,
                        metadata={
                            "policies_applied": len(decision.policies_applied),
                            "violations": len(decision.rules_triggered),
                            "duration_ms": (datetime.utcnow() - start_time).total_seconds() * 1000
                        }
                    )
                except Exception as e:
                    # Log error but don't fail governance
                    pass
            
            # Update statistics
            self._stats["total_requests"] += 1
            if decision.decision_type == DecisionType.ALLOW:
                self._stats["requests_allowed"] += 1
            elif decision.decision_type == DecisionType.DENY:
                self._stats["requests_denied"] += 1
            elif decision.decision_type == DecisionType.REVIEW:
                self._stats["requests_reviewed"] += 1
            
            return decision
    
    async def track_prompt_lineage(
        self,
        prompt_id: str,
        prompt: str,
        template_id: Optional[str] = None,
        variables: Optional[Dict[str, Any]] = None,
        parent_request_id: Optional[str] = None
    ) -> str:
        """
        Track prompt lineage.
        
        Args:
            prompt_id: Prompt identifier
            prompt: Prompt content
            template_id: Template ID if used
            variables: Template variables
            parent_request_id: Parent request ID
            
        Returns:
            Lineage node ID
        """
        if not self.enable_lineage or not self.prompt_lineage:
            return ""
        
        try:
            if template_id:
                # Track template
                template_node = await self.prompt_lineage.track_prompt_template(
                    prompt_id=template_id,
                    template=prompt,
                    variables=list(variables.keys()) if variables else []
                )
                
                # Track rendering
                rendered_node = await self.prompt_lineage.track_prompt_rendered(
                    prompt_id=prompt_id,
                    rendered_prompt=prompt,
                    variables_used=variables or {},
                    parent_node_id=template_node.node_id
                )
                
                return rendered_node.node_id
            else:
                # Track direct prompt
                node = await self.prompt_lineage.track_prompt_template(
                    prompt_id=prompt_id,
                    template=prompt
                )
                return node.node_id
        
        except Exception as e:
            if self.enable_audit and self.audit:
                await self.audit.log(
                    event_type=AuditEventType.LINEAGE,
                    action="track_prompt",
                    resource=prompt_id,
                    outcome="error",
                    metadata={"error": str(e)}
                )
            return ""
    
    async def add_safety_policy(
        self,
        name: str,
        description: str,
        conditions: Dict[str, Any],
        action: DecisionType = DecisionType.DENY,
        priority: int = 100
    ) -> str:
        """
        Add a safety policy.
        
        Args:
            name: Policy name
            description: Policy description
            conditions: Policy conditions
            action: Action to take
            priority: Policy priority
            
        Returns:
            Policy rule ID
        """
        if not self.enable_policy or not self.policy_engine:
            return ""
        
        rule = await self.policy_engine.add_rule(
            name=name,
            description=description,
            policy_type=PolicyType.SAFETY,
            conditions=conditions,
            action=action,
            priority=priority,
            tags=["safety"]
        )
        
        if self.enable_audit and self.audit:
            await self.audit.log(
                event_type=AuditEventType.POLICY_CHECK,
                action="add_policy",
                resource=rule.rule_id,
                outcome="success",
                metadata={
                    "policy_name": name,
                    "policy_type": "safety",
                    "action": action.value
                }
            )
        
        return rule.rule_id
    
    async def get_audit_trail(
        self,
        request_id: Optional[str] = None,
        user_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get audit trail entries.
        
        Args:
            request_id: Filter by request
            user_id: Filter by user
            start_time: Start time
            end_time: End time
            limit: Maximum entries
            
        Returns:
            List of audit entries
        """
        if not self.enable_audit or not self.audit:
            return []
        
        entries = await self.audit.query(
            request_id=request_id,
            user_id=user_id,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        return [
            {
                "entry_id": e.entry_id,
                "timestamp": e.timestamp.isoformat(),
                "event_type": e.event_type.value,
                "action": e.action,
                "outcome": e.outcome,
                "request_id": e.request_id,
                "user_id": e.user_id,
                "checksum": e.checksum
            }
            for e in entries
        ]
    
    async def verify_audit_integrity(
        self,
        start_entry_id: Optional[str] = None,
        end_entry_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Verify audit trail integrity.
        
        Args:
            start_entry_id: Start of chain
            end_entry_id: End of chain
            
        Returns:
            Verification results
        """
        if not self.enable_audit or not self.audit:
            return {"verified": False, "error": "Audit not enabled"}
        
        return await self.audit.verify_chain(start_entry_id, end_entry_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get governance statistics."""
        stats = dict(self._stats)
        
        if self.enable_audit and self.audit:
            stats["audit"] = self.audit.get_statistics()
        
        if self.enable_lineage and self.lineage_tracker:
            stats["lineage"] = self.lineage_tracker.get_statistics()
        
        if self.enable_policy and self.policy_engine:
            stats["policy"] = self.policy_engine.get_statistics()
        
        return stats
