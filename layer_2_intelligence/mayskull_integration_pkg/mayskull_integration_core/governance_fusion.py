"""
MaySkull Governance Fusion v1.0.0

Single governance fabric with unified audit trails,
lineage tracking, and policy enforcement.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any, Set, Callable, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
from collections import defaultdict
import json
import hashlib

from .schemas import (
    GovernancePolicy, AuditRecord, FusionState, FusionResult
)


@dataclass
class PolicyViolation:
    """Record of a policy violation"""
    violation_id: UUID
    policy_id: UUID
    actor_id: UUID
    action: str
    resource: str
    severity: str
    timestamp: datetime
    details: Dict[str, Any] = field(default_factory=dict)
    remediated: bool = False


@dataclass
class LineageNode:
    """Node in the data lineage graph"""
    node_id: UUID
    node_type: str
    name: str
    created_at: datetime
    created_by: UUID
    parents: List[UUID] = field(default_factory=list)
    children: List[UUID] = field(default_factory=list)
    transformations: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ComplianceReport:
    """Compliance assessment report"""
    report_id: UUID
    framework: str
    scope: str
    timestamp: datetime
    compliant: bool
    findings: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class GovernanceFusionEngine:
    """
    MaySkull Governance Fusion Engine
    
    Provides:
    - Single governance fabric
    - Unified audit trails
    - Unified lineage tracking
    - Unified policy enforcement
    - Compliance reporting
    """
    
    SEVERITY_LEVELS = ["low", "medium", "high", "critical"]
    ENFORCEMENT_MODES = ["strict", "warn", "log", "disabled"]
    
    def __init__(self, default_enforcement: str = "strict"):
        self._policies: Dict[UUID, GovernancePolicy] = {}
        self._audit_records: List[AuditRecord] = []
        self._violations: Dict[UUID, PolicyViolation] = {}
        self._lineage_nodes: Dict[UUID, LineageNode] = {}
        self._compliance_reports: Dict[UUID, ComplianceReport] = {}
        
        self._policy_index: Dict[str, Set[UUID]] = defaultdict(set)  # scope -> policies
        self._enforcement_mode = default_enforcement
        self._policy_hooks: Dict[UUID, List[Callable]] = defaultdict(list)
        self._lock = threading.RLock()
        
        # Audit buffer for batch writes
        self._audit_buffer: List[AuditRecord] = []
        self._audit_buffer_size = 100
    
    # =========================================================================
    # POLICY MANAGEMENT
    # =========================================================================
    
    def register_policy(
        self,
        name: str,
        version: str,
        scope: str,
        rules: List[Dict[str, Any]],
        enforcement: str = "strict",
        exceptions: Optional[List[Dict[str, Any]]] = None,
        audit_required: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GovernancePolicy:
        """Register a governance policy"""
        with self._lock:
            policy = GovernancePolicy(
                policy_id=uuid4(),
                name=name,
                version=version,
                scope=scope,
                rules=rules,
                enforcement=enforcement,
                exceptions=exceptions or [],
                audit_required=audit_required,
                metadata=metadata or {}
            )
            
            self._policies[policy.policy_id] = policy
            self._policy_index[scope].add(policy.policy_id)
            
            return policy
    
    def get_policy(self, policy_id: UUID) -> Optional[GovernancePolicy]:
        """Get policy by ID"""
        return self._policies.get(policy_id)
    
    def get_policies_for_scope(self, scope: str) -> List[GovernancePolicy]:
        """Get all policies for a scope"""
        policy_ids = self._policy_index.get(scope, set())
        
        # Also include parent scope policies
        parent_scope = ".".join(scope.split(".")[:-1])
        while parent_scope:
            policy_ids = policy_ids.union(self._policy_index.get(parent_scope, set()))
            parent_scope = ".".join(parent_scope.split(".")[:-1])
        
        return [self._policies[pid] for pid in policy_ids if pid in self._policies]
    
    def update_policy(
        self,
        policy_id: UUID,
        rules: Optional[List[Dict[str, Any]]] = None,
        enforcement: Optional[str] = None,
        exceptions: Optional[List[Dict[str, Any]]] = None
    ) -> Optional[GovernancePolicy]:
        """Update a policy"""
        with self._lock:
            policy = self._policies.get(policy_id)
            if not policy:
                return None
            
            if rules is not None:
                policy.rules = rules
            if enforcement is not None:
                policy.enforcement = enforcement
            if exceptions is not None:
                policy.exceptions = exceptions
            
            return policy
    
    def delete_policy(self, policy_id: UUID) -> bool:
        """Delete a policy"""
        with self._lock:
            policy = self._policies.get(policy_id)
            if not policy:
                return False
            
            self._policy_index[policy.scope].discard(policy_id)
            del self._policies[policy_id]
            return True
    
    # =========================================================================
    # POLICY ENFORCEMENT
    # =========================================================================
    
    def evaluate_action(
        self,
        actor_id: UUID,
        action: str,
        resource: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, List[str]]:
        """Evaluate if an action is allowed by policies"""
        context = context or {}
        reasons = []
        
        # Get applicable policies
        scope = context.get("scope", resource.split(".")[0] if "." in resource else "global")
        policies = self.get_policies_for_scope(scope)
        
        for policy in policies:
            if policy.enforcement == "disabled":
                continue
            
            allowed, reason = self._evaluate_policy(policy, actor_id, action, resource, context)
            
            if not allowed:
                if policy.enforcement == "strict":
                    # Record violation
                    self._record_violation(policy, actor_id, action, resource, reason)
                    return False, [reason]
                elif policy.enforcement == "warn":
                    reasons.append(f"Warning: {reason}")
                elif policy.enforcement == "log":
                    self._log_policy_event(policy, actor_id, action, resource, "logged")
        
        # Audit the action if any policy requires it
        audit_required = any(p.audit_required for p in policies)
        if audit_required:
            self.audit(actor_id, action, resource, "allowed", context=context)
        
        return True, reasons
    
    def _evaluate_policy(
        self,
        policy: GovernancePolicy,
        actor_id: UUID,
        action: str,
        resource: str,
        context: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """Evaluate a single policy"""
        # Check exceptions first
        for exception in policy.exceptions:
            if self._matches_exception(exception, actor_id, action, resource, context):
                return True, ""
        
        # Evaluate rules
        for rule in policy.rules:
            matches, reason = self._evaluate_rule(rule, actor_id, action, resource, context)
            if matches:
                rule_action = rule.get("action", "deny")
                if rule_action == "deny":
                    return False, reason
                elif rule_action == "allow":
                    return True, ""
        
        # Default allow if no rules matched
        return True, ""
    
    def _evaluate_rule(
        self,
        rule: Dict[str, Any],
        actor_id: UUID,
        action: str,
        resource: str,
        context: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """Evaluate a single rule"""
        # Check conditions
        conditions = rule.get("conditions", {})
        
        for key, expected in conditions.items():
            if key == "action":
                if not self._matches_pattern(action, expected):
                    return False, ""
            elif key == "resource":
                if not self._matches_pattern(resource, expected):
                    return False, ""
            elif key == "actor":
                if str(actor_id) != str(expected) and expected != "*":
                    return False, ""
            elif key.startswith("context."):
                ctx_key = key[8:]
                if context.get(ctx_key) != expected:
                    return False, ""
        
        reason = rule.get("reason", f"Policy rule matched: {rule.get('name', 'unnamed')}")
        return True, reason
    
    def _matches_exception(
        self,
        exception: Dict[str, Any],
        actor_id: UUID,
        action: str,
        resource: str,
        context: Dict[str, Any]
    ) -> bool:
        """Check if exception applies"""
        if "actor" in exception and str(actor_id) != str(exception["actor"]):
            return False
        if "action" in exception and not self._matches_pattern(action, exception["action"]):
            return False
        if "resource" in exception and not self._matches_pattern(resource, exception["resource"]):
            return False
        return True
    
    def _matches_pattern(self, value: str, pattern: str) -> bool:
        """Match value against pattern (supports * wildcard)"""
        if pattern == "*":
            return True
        if "*" in pattern:
            import fnmatch
            return fnmatch.fnmatch(value, pattern)
        return value == pattern
    
    def _record_violation(
        self,
        policy: GovernancePolicy,
        actor_id: UUID,
        action: str,
        resource: str,
        reason: str
    ) -> PolicyViolation:
        """Record a policy violation"""
        violation = PolicyViolation(
            violation_id=uuid4(),
            policy_id=policy.policy_id,
            actor_id=actor_id,
            action=action,
            resource=resource,
            severity=policy.metadata.get("severity", "medium"),
            timestamp=datetime.utcnow(),
            details={"reason": reason}
        )
        
        self._violations[violation.violation_id] = violation
        
        # Also audit the violation
        self.audit(actor_id, action, resource, "denied", policy_id=policy.policy_id)
        
        return violation
    
    def _log_policy_event(
        self,
        policy: GovernancePolicy,
        actor_id: UUID,
        action: str,
        resource: str,
        outcome: str
    ) -> None:
        """Log a policy event"""
        self.audit(actor_id, action, resource, outcome, policy_id=policy.policy_id)
    
    # =========================================================================
    # AUDIT TRAILS
    # =========================================================================
    
    def audit(
        self,
        actor_id: UUID,
        action: str,
        resource: str,
        outcome: str,
        policy_id: Optional[UUID] = None,
        details: Optional[Dict[str, Any]] = None,
        lineage: Optional[List[UUID]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> AuditRecord:
        """Record an audit event"""
        record = AuditRecord(
            record_id=uuid4(),
            timestamp=datetime.utcnow(),
            actor_id=actor_id,
            action=action,
            resource=resource,
            outcome=outcome,
            policy_id=policy_id,
            details=details or {},
            lineage=lineage or []
        )
        
        if context:
            record.details["context"] = context
        
        with self._lock:
            self._audit_buffer.append(record)
            
            if len(self._audit_buffer) >= self._audit_buffer_size:
                self._flush_audit_buffer()
        
        return record
    
    def _flush_audit_buffer(self) -> None:
        """Flush audit buffer to main storage"""
        self._audit_records.extend(self._audit_buffer)
        self._audit_buffer.clear()
    
    def get_audit_trail(
        self,
        actor_id: Optional[UUID] = None,
        action: Optional[str] = None,
        resource: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[AuditRecord]:
        """Query audit trail"""
        self._flush_audit_buffer()
        
        records = self._audit_records
        
        if actor_id:
            records = [r for r in records if r.actor_id == actor_id]
        if action:
            records = [r for r in records if r.action == action]
        if resource:
            records = [r for r in records if r.resource == resource]
        if start_time:
            records = [r for r in records if r.timestamp >= start_time]
        if end_time:
            records = [r for r in records if r.timestamp <= end_time]
        
        return sorted(records, key=lambda r: r.timestamp, reverse=True)[:limit]
    
    # =========================================================================
    # LINEAGE TRACKING
    # =========================================================================
    
    def create_lineage_node(
        self,
        name: str,
        node_type: str,
        created_by: UUID,
        parents: Optional[List[UUID]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Create a lineage node"""
        with self._lock:
            node = LineageNode(
                node_id=uuid4(),
                node_type=node_type,
                name=name,
                created_at=datetime.utcnow(),
                created_by=created_by,
                parents=parents or [],
                metadata=metadata or {}
            )
            
            self._lineage_nodes[node.node_id] = node
            
            # Update parent nodes
            for parent_id in node.parents:
                if parent_id in self._lineage_nodes:
                    self._lineage_nodes[parent_id].children.append(node.node_id)
            
            return node
    
    def add_transformation(
        self,
        node_id: UUID,
        transformation_type: str,
        description: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Add transformation to lineage node"""
        with self._lock:
            node = self._lineage_nodes.get(node_id)
            if not node:
                return False
            
            node.transformations.append({
                "type": transformation_type,
                "description": description,
                "timestamp": datetime.utcnow().isoformat(),
                "metadata": metadata or {}
            })
            
            return True
    
    def get_lineage(self, node_id: UUID, depth: int = 10) -> Dict[str, Any]:
        """Get full lineage for a node"""
        node = self._lineage_nodes.get(node_id)
        if not node:
            return {}
        
        def build_upstream(nid: UUID, current_depth: int) -> Dict[str, Any]:
            if current_depth > depth:
                return {}
            
            n = self._lineage_nodes.get(nid)
            if not n:
                return {}
            
            return {
                "node_id": str(n.node_id),
                "name": n.name,
                "type": n.node_type,
                "created_at": n.created_at.isoformat(),
                "transformations": n.transformations,
                "parents": [build_upstream(pid, current_depth + 1) for pid in n.parents]
            }
        
        def build_downstream(nid: UUID, current_depth: int) -> Dict[str, Any]:
            if current_depth > depth:
                return {}
            
            n = self._lineage_nodes.get(nid)
            if not n:
                return {}
            
            return {
                "node_id": str(n.node_id),
                "name": n.name,
                "type": n.node_type,
                "created_at": n.created_at.isoformat(),
                "children": [build_downstream(cid, current_depth + 1) for cid in n.children]
            }
        
        return {
            "node": {
                "node_id": str(node.node_id),
                "name": node.name,
                "type": node.node_type
            },
            "upstream": [build_upstream(pid, 1) for pid in node.parents],
            "downstream": [build_downstream(cid, 1) for cid in node.children]
        }
    
    # =========================================================================
    # COMPLIANCE
    # =========================================================================
    
    def generate_compliance_report(
        self,
        framework: str,
        scope: str,
        include_audit: bool = True
    ) -> ComplianceReport:
        """Generate compliance report"""
        findings = []
        recommendations = []
        compliant = True
        
        # Get policies for scope
        policies = self.get_policies_for_scope(scope)
        
        for policy in policies:
            # Check for violations
            violations = [
                v for v in self._violations.values()
                if v.policy_id == policy.policy_id and not v.remediated
            ]
            
            if violations:
                compliant = False
                findings.append({
                    "policy": policy.name,
                    "violation_count": len(violations),
                    "severity": max(v.severity for v in violations),
                    "description": f"Policy {policy.name} has {len(violations)} unresolved violations"
                })
                recommendations.append(f"Remediate violations for policy: {policy.name}")
        
        if include_audit:
            # Analyze audit trail
            recent_audits = self.get_audit_trail(limit=1000)
            denied_count = sum(1 for a in recent_audits if a.outcome == "denied")
            
            if denied_count > 100:
                findings.append({
                    "type": "high_denial_rate",
                    "count": denied_count,
                    "description": f"High number of denied actions: {denied_count}"
                })
                recommendations.append("Review access controls and user permissions")
        
        report = ComplianceReport(
            report_id=uuid4(),
            framework=framework,
            scope=scope,
            timestamp=datetime.utcnow(),
            compliant=compliant,
            findings=findings,
            recommendations=recommendations
        )
        
        self._compliance_reports[report.report_id] = report
        return report
    
    # =========================================================================
    # GOVERNANCE FUSION
    # =========================================================================
    
    def fuse_governance(
        self,
        governance_configs: List[Dict[str, Any]]
    ) -> FusionResult:
        """Fuse multiple governance systems"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="governance",
            state=FusionState.FUSING,
            source_systems=[c.get("system", "unknown") for c in governance_configs],
            target_system="mayskull.governance"
        )
        
        try:
            with self._lock:
                for config in governance_configs:
                    # Import policies
                    for policy_config in config.get("policies", []):
                        self.register_policy(
                            name=policy_config.get("name"),
                            version=policy_config.get("version", "1.0.0"),
                            scope=policy_config.get("scope", "global"),
                            rules=policy_config.get("rules", []),
                            enforcement=policy_config.get("enforcement", "strict"),
                            exceptions=policy_config.get("exceptions", []),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        result.nodes_fused += 1
                    
                    result.mappings_created += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get governance statistics"""
        self._flush_audit_buffer()
        
        violation_by_severity = defaultdict(int)
        for v in self._violations.values():
            violation_by_severity[v.severity] += 1
        
        return {
            "total_policies": len(self._policies),
            "total_audit_records": len(self._audit_records),
            "total_violations": len(self._violations),
            "unresolved_violations": sum(1 for v in self._violations.values() if not v.remediated),
            "violations_by_severity": dict(violation_by_severity),
            "lineage_nodes": len(self._lineage_nodes),
            "compliance_reports": len(self._compliance_reports),
            "enforcement_mode": self._enforcement_mode
        }
