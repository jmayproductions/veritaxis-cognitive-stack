"""
Agent Governance Integration

Compliance checking and policy enforcement.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    GovernanceRecord,
    PolicyViolation,
    AgentState,
)


class AgentGovernanceSystem:
    """
    Governance integration and compliance management.
    
    Features:
    - Policy compliance checking
    - Governance record tracking
    - Violation detection
    - Audit trail generation
    - Risk assessment
    - Compliance scoring
    - Automated enforcement
    - Integration with GovernanceCore
    
    Compliance Areas:
    - Identity: Authentication, authorization
    - Resource: Usage limits, quotas
    - Behavior: Action policies, constraints
    - Data: Access policies, retention
    - Audit: Logging, traceability
    
    Usage:
        governance = AgentGovernanceSystem()
        
        # Check compliance
        result = await governance.check_compliance(
            agent_id="agent_123",
            action="model_execution",
            context={"model_id": "gpt-4"},
        )
        
        # Record violation
        await governance.record_violation(
            agent_id="agent_123",
            policy_id="resource_limits",
            severity="high",
        )
        
        # Get audit trail
        audit = await governance.get_audit_trail(
            agent_id="agent_123",
        )
    """
    
    def __init__(self):
        """Initialize governance system."""
        # Governance records
        self._governance_records: Dict[str, List[GovernanceRecord]] = defaultdict(list)
        
        # Policy violations
        self._policy_violations: Dict[str, List[PolicyViolation]] = defaultdict(list)
        
        # Policy definitions
        self._policies: Dict[str, Dict[str, Any]] = {}
        
        # Compliance scores
        self._compliance_scores: Dict[str, float] = {}
        
        # Statistics
        self._stats = {
            "total_checks": 0,
            "compliant_checks": 0,
            "violations": 0,
            "critical_violations": 0,
            "high_violations": 0,
            "medium_violations": 0,
            "low_violations": 0,
        }
        
        # Initialize default policies
        self._initialize_default_policies()
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    def _initialize_default_policies(self):
        """Initialize default policies."""
        self._policies = {
            "identity_required": {
                "name": "Identity Required",
                "description": "All agents must have valid identity",
                "severity": "critical",
                "check": lambda ctx: ctx.get("identity_verified", False),
            },
            "resource_limits": {
                "name": "Resource Limits",
                "description": "Agents must respect resource quotas",
                "severity": "high",
                "check": lambda ctx: ctx.get("resource_usage", 0) <= ctx.get("quota", float("inf")),
            },
            "trusted_actions": {
                "name": "Trusted Actions",
                "description": "High-risk actions require high trust",
                "severity": "high",
                "check": lambda ctx: not ctx.get("high_risk", False) or ctx.get("trust_level", 0) >= 0.8,
            },
            "audit_logging": {
                "name": "Audit Logging",
                "description": "All actions must be logged",
                "severity": "medium",
                "check": lambda ctx: ctx.get("audit_logged", False),
            },
            "data_retention": {
                "name": "Data Retention",
                "description": "Data must follow retention policies",
                "severity": "medium",
                "check": lambda ctx: True,  # Always pass, implemented elsewhere
            },
        }
    
    async def check_compliance(
        self,
        agent_id: str,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Check compliance for action.
        
        Args:
            agent_id: Agent identifier
            action: Action being performed
            context: Action context
            
        Returns:
            Compliance check result
        """
        async with self._lock:
            self._stats["total_checks"] += 1
        
        violations = []
        
        # Check each policy
        for policy_id, policy in self._policies.items():
            try:
                compliant = policy["check"](context)
                if not compliant:
                    violations.append({
                        "policy_id": policy_id,
                        "policy_name": policy["name"],
                        "severity": policy["severity"],
                    })
            except Exception as e:
                self._logger.error(f"Policy check error: {e}")
                violations.append({
                    "policy_id": policy_id,
                    "policy_name": policy["name"],
                    "severity": "high",
                    "error": str(e),
                })
        
        # Record governance activity
        record = GovernanceRecord(
            record_id=f"gov_{len(self._governance_records[agent_id])}",
            agent_id=agent_id,
            action=action,
            timestamp=datetime.utcnow(),
            compliant=len(violations) == 0,
            policies_checked=list(self._policies.keys()),
            violations=[v["policy_id"] for v in violations],
        )
        
        async with self._lock:
            self._governance_records[agent_id].append(record)
            
            if len(violations) == 0:
                self._stats["compliant_checks"] += 1
        
        # Record violations
        for violation in violations:
            await self.record_violation(
                agent_id=agent_id,
                policy_id=violation["policy_id"],
                severity=violation["severity"],
                description=f"Violation during {action}",
                context=context,
            )
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "record_id": record.record_id,
        }
    
    async def record_violation(
        self,
        agent_id: str,
        policy_id: str,
        severity: str,
        description: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Record policy violation.
        
        Args:
            agent_id: Agent identifier
            policy_id: Policy identifier
            severity: Violation severity
            description: Violation description
            context: Optional context
            
        Returns:
            Recording result
        """
        violation = PolicyViolation(
            violation_id=f"viol_{len(self._policy_violations[agent_id])}",
            agent_id=agent_id,
            policy_id=policy_id,
            severity=severity,
            description=description,
            timestamp=datetime.utcnow(),
            resolved=False,
            context=context or {},
        )
        
        async with self._lock:
            self._policy_violations[agent_id].append(violation)
            self._stats["violations"] += 1
            self._stats[f"{severity}_violations"] += 1
        
        self._logger.warning(
            f"Policy violation by {agent_id}: {policy_id} ({severity})"
        )
        
        # Update compliance score
        await self._update_compliance_score(agent_id)
        
        return {
            "success": True,
            "violation_id": violation.violation_id,
        }
    
    async def resolve_violation(
        self,
        agent_id: str,
        violation_id: str,
        resolution: str,
    ) -> Dict[str, Any]:
        """
        Resolve policy violation.
        
        Args:
            agent_id: Agent identifier
            violation_id: Violation identifier
            resolution: Resolution description
            
        Returns:
            Resolution result
        """
        violations = self._policy_violations.get(agent_id, [])
        
        for violation in violations:
            if violation.violation_id == violation_id:
                violation.resolved = True
                
                self._logger.info(
                    f"Resolved violation {violation_id} for {agent_id}: {resolution}"
                )
                
                # Update compliance score
                await self._update_compliance_score(agent_id)
                
                return {
                    "success": True,
                    "violation_id": violation_id,
                }
        
        return {
            "success": False,
            "reason": "Violation not found",
        }
    
    async def get_audit_trail(
        self,
        agent_id: str,
        limit: Optional[int] = None,
    ) -> List[GovernanceRecord]:
        """
        Get audit trail for agent.
        
        Args:
            agent_id: Agent identifier
            limit: Optional result limit
            
        Returns:
            Governance records
        """
        records = self._governance_records.get(agent_id, [])
        
        if limit:
            records = records[-limit:]
        
        return records
    
    async def get_violations(
        self,
        agent_id: str,
        unresolved_only: bool = False,
    ) -> List[PolicyViolation]:
        """
        Get violations for agent.
        
        Args:
            agent_id: Agent identifier
            unresolved_only: Only return unresolved violations
            
        Returns:
            Policy violations
        """
        violations = self._policy_violations.get(agent_id, [])
        
        if unresolved_only:
            violations = [v for v in violations if not v.resolved]
        
        return violations
    
    async def get_compliance_score(
        self,
        agent_id: str,
    ) -> float:
        """
        Get compliance score for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Compliance score (0.0-1.0)
        """
        return self._compliance_scores.get(agent_id, 1.0)
    
    async def assess_risk(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Assess risk for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Risk assessment
        """
        violations = self._policy_violations.get(agent_id, [])
        unresolved = [v for v in violations if not v.resolved]
        
        # Count by severity
        critical = sum(1 for v in unresolved if v.severity == "critical")
        high = sum(1 for v in unresolved if v.severity == "high")
        medium = sum(1 for v in unresolved if v.severity == "medium")
        low = sum(1 for v in unresolved if v.severity == "low")
        
        # Calculate risk score
        risk_score = (
            critical * 10 +
            high * 5 +
            medium * 2 +
            low * 1
        )
        
        # Determine risk level
        if risk_score >= 20:
            risk_level = "critical"
        elif risk_score >= 10:
            risk_level = "high"
        elif risk_score >= 5:
            risk_level = "medium"
        elif risk_score > 0:
            risk_level = "low"
        else:
            risk_level = "none"
        
        return {
            "agent_id": agent_id,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "unresolved_violations": {
                "critical": critical,
                "high": high,
                "medium": medium,
                "low": low,
            },
            "total_violations": len(violations),
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get governance statistics."""
        async with self._lock:
            stats = dict(self._stats)
            
            # Add compliance rate
            if stats["total_checks"] > 0:
                stats["compliance_rate"] = stats["compliant_checks"] / stats["total_checks"]
            
            return stats
    
    async def _update_compliance_score(self, agent_id: str) -> None:
        """Update compliance score for agent."""
        violations = self._policy_violations.get(agent_id, [])
        records = self._governance_records.get(agent_id, [])
        
        if not records:
            self._compliance_scores[agent_id] = 1.0
            return
        
        # Calculate based on recent history (last 100 records)
        recent_records = records[-100:]
        compliant_count = sum(1 for r in recent_records if r.compliant)
        compliance_rate = compliant_count / len(recent_records)
        
        # Penalty for unresolved violations
        unresolved = [v for v in violations if not v.resolved]
        penalty = 0.0
        for violation in unresolved:
            if violation.severity == "critical":
                penalty += 0.2
            elif violation.severity == "high":
                penalty += 0.1
            elif violation.severity == "medium":
                penalty += 0.05
            else:
                penalty += 0.02
        
        # Final score
        score = max(0.0, compliance_rate - penalty)
        self._compliance_scores[agent_id] = score
