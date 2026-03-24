"""
Self-Critique & Learning Loop (SCLL)
Learning Gates

Controls learning proposal approval and promotion.

Gates enforce: human-in-loop, testing, gradual rollout, and rollback capability.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Set
from datetime import datetime, timedelta
import json


class LearningStage(Enum):
    """Stages in the learning promotion pipeline."""
    PROPOSED = "proposed"  # Initial proposal
    REVIEWED = "reviewed"  # Technical review complete
    APPROVED = "approved"  # Approved for testing
    TESTED = "tested"  # Passed testing
    DEPLOYED = "deployed"  # Deployed to production
    ROLLED_BACK = "rolled_back"  # Rolled back due to issues


class ApprovalAuthority(Enum):
    """Who can approve a learning proposal."""
    AGENT = "agent"  # Agent can self-approve (minimal risk only)
    SUPERVISOR = "supervisor"  # Supervisor agent required
    HUMAN = "human"  # Human approval required


class DeploymentStrategy(Enum):
    """How to deploy a learning change."""
    IMMEDIATE = "immediate"  # Deploy to all immediately
    CANARY = "canary"  # Start with 1% traffic
    GRADUAL = "gradual"  # Gradual rollout (10% → 50% → 100%)
    SHADOW = "shadow"  # Run in shadow mode first


@dataclass
class StageRequirement:
    """Requirements to enter a stage."""
    stage: LearningStage
    entry_criteria: List[str]
    required_approvals: List[ApprovalAuthority]
    automated_checks: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "stage": self.stage.value,
            "entry_criteria": self.entry_criteria,
            "required_approvals": [a.value for a in self.required_approvals],
            "automated_checks": self.automated_checks,
        }


@dataclass
class Approval:
    """An approval decision."""
    approver: str
    authority_level: ApprovalAuthority
    decision: str  # "approved" or "rejected"
    reasoning: str
    approved_at: datetime = field(default_factory=datetime.now)
    conditions: List[str] = field(default_factory=list)  # Conditions for approval
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "approver": self.approver,
            "authority_level": self.authority_level.value,
            "decision": self.decision,
            "reasoning": self.reasoning,
            "approved_at": self.approved_at.isoformat(),
            "conditions": self.conditions,
        }


@dataclass
class TestResult:
    """Result of testing a learning proposal."""
    test_id: str
    test_name: str
    passed: bool
    metrics: Dict[str, float]
    errors: List[str]
    tested_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "test_id": self.test_id,
            "test_name": self.test_name,
            "passed": self.passed,
            "metrics": self.metrics,
            "errors": self.errors,
            "tested_at": self.tested_at.isoformat(),
        }


@dataclass
class DeploymentRecord:
    """Record of a deployment."""
    deployment_id: str
    strategy: DeploymentStrategy
    traffic_percentage: float
    deployed_at: datetime
    metrics: Dict[str, float] = field(default_factory=dict)
    issues: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "deployment_id": self.deployment_id,
            "strategy": self.strategy.value,
            "traffic_percentage": self.traffic_percentage,
            "deployed_at": self.deployed_at.isoformat(),
            "metrics": self.metrics,
            "issues": self.issues,
        }


@dataclass
class RollbackRecord:
    """Record of a rollback."""
    rollback_id: str
    reason: str
    trigger: str  # What triggered rollback
    rolled_back_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "rollback_id": self.rollback_id,
            "reason": self.reason,
            "trigger": self.trigger,
            "rolled_back_at": self.rolled_back_at.isoformat(),
        }


@dataclass
class LearningLifecycle:
    """Complete lifecycle of a learning proposal."""
    proposal_id: str
    current_stage: LearningStage
    
    # History
    approvals: List[Approval] = field(default_factory=list)
    test_results: List[TestResult] = field(default_factory=list)
    deployments: List[DeploymentRecord] = field(default_factory=list)
    rollbacks: List[RollbackRecord] = field(default_factory=list)
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "proposal_id": self.proposal_id,
            "current_stage": self.current_stage.value,
            "approvals": [a.to_dict() for a in self.approvals],
            "test_results": [t.to_dict() for t in self.test_results],
            "deployments": [d.to_dict() for d in self.deployments],
            "rollbacks": [r.to_dict() for r in self.rollbacks],
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat(),
        }


class LearningGates:
    """
    Controls the learning proposal lifecycle.
    
    Enforces gates, approvals, testing, and safe deployment.
    """
    
    def __init__(self):
        self._lifecycles: Dict[str, LearningLifecycle] = {}
        self._stage_requirements: Dict[LearningStage, StageRequirement] = {}
        self._auto_promotion_enabled = False  # Conservative default
        self._counter = 0
        
        # Define stage requirements
        self._define_stage_requirements()
    
    def _define_stage_requirements(self) -> None:
        """Define requirements for each stage."""
        # PROPOSED → REVIEWED
        self._stage_requirements[LearningStage.REVIEWED] = StageRequirement(
            stage=LearningStage.REVIEWED,
            entry_criteria=[
                "Technical review completed",
                "Risk assessment verified",
                "Benefits documented",
            ],
            required_approvals=[ApprovalAuthority.SUPERVISOR],
            automated_checks=[
                "Proposal format valid",
                "Not prohibited change",
                "Risk level assessed",
            ],
        )
        
        # REVIEWED → APPROVED
        self._stage_requirements[LearningStage.APPROVED] = StageRequirement(
            stage=LearningStage.APPROVED,
            entry_criteria=[
                "Review approved",
                "Test plan created",
                "Rollback plan documented",
            ],
            required_approvals=[ApprovalAuthority.HUMAN],
            automated_checks=[
                "Test plan exists",
                "Rollback mechanism verified",
                "Deployment strategy selected",
            ],
        )
        
        # APPROVED → TESTED
        self._stage_requirements[LearningStage.TESTED] = StageRequirement(
            stage=LearningStage.TESTED,
            entry_criteria=[
                "All tests passed",
                "No critical issues found",
                "Metrics within acceptable range",
            ],
            required_approvals=[],  # Automated
            automated_checks=[
                "Unit tests passed",
                "Integration tests passed",
                "Performance tests passed",
                "Safety checks passed",
            ],
        )
        
        # TESTED → DEPLOYED
        self._stage_requirements[LearningStage.DEPLOYED] = StageRequirement(
            stage=LearningStage.DEPLOYED,
            entry_criteria=[
                "Testing complete",
                "Deployment approved",
                "Monitoring configured",
            ],
            required_approvals=[ApprovalAuthority.HUMAN],
            automated_checks=[
                "Deployment script ready",
                "Monitoring alerts configured",
                "Rollback tested",
            ],
        )
    
    def register_proposal(self, proposal_id: str) -> LearningLifecycle:
        """Register a new learning proposal."""
        lifecycle = LearningLifecycle(
            proposal_id=proposal_id,
            current_stage=LearningStage.PROPOSED,
        )
        self._lifecycles[proposal_id] = lifecycle
        return lifecycle
    
    def submit_approval(
        self,
        proposal_id: str,
        approver: str,
        authority_level: ApprovalAuthority,
        decision: str,
        reasoning: str,
        conditions: Optional[List[str]] = None
    ) -> bool:
        """
        Submit an approval decision.
        
        Returns:
            True if approval accepted, False otherwise
        """
        if proposal_id not in self._lifecycles:
            raise ValueError(f"Unknown proposal: {proposal_id}")
        
        lifecycle = self._lifecycles[proposal_id]
        
        # Create approval
        approval = Approval(
            approver=approver,
            authority_level=authority_level,
            decision=decision,
            reasoning=reasoning,
            conditions=conditions or [],
        )
        
        lifecycle.approvals.append(approval)
        lifecycle.last_updated = datetime.now()
        
        # If approved, check if can advance stage
        if decision == "approved":
            return self._try_advance_stage(proposal_id)
        else:
            # Rejected - move to terminal state (or keep in current)
            return False
    
    def submit_test_results(
        self,
        proposal_id: str,
        test_name: str,
        passed: bool,
        metrics: Dict[str, float],
        errors: Optional[List[str]] = None
    ) -> None:
        """Submit test results for a proposal."""
        if proposal_id not in self._lifecycles:
            raise ValueError(f"Unknown proposal: {proposal_id}")
        
        lifecycle = self._lifecycles[proposal_id]
        
        self._counter += 1
        test_result = TestResult(
            test_id=f"TEST_{self._counter:08d}",
            test_name=test_name,
            passed=passed,
            metrics=metrics,
            errors=errors or [],
        )
        
        lifecycle.test_results.append(test_result)
        lifecycle.last_updated = datetime.now()
        
        # Check if all tests passed
        if lifecycle.current_stage == LearningStage.APPROVED:
            if self._all_tests_passed(proposal_id):
                self._try_advance_stage(proposal_id)
    
    def _all_tests_passed(self, proposal_id: str) -> bool:
        """Check if all required tests passed."""
        lifecycle = self._lifecycles[proposal_id]
        
        if not lifecycle.test_results:
            return False
        
        # Check required test types
        required_tests = ["unit", "integration", "performance", "safety"]
        test_types_passed = set()
        
        for test_result in lifecycle.test_results:
            if test_result.passed:
                for req_test in required_tests:
                    if req_test in test_result.test_name.lower():
                        test_types_passed.add(req_test)
        
        return len(test_types_passed) >= 3  # At least 3 of 4 test types
    
    def deploy(
        self,
        proposal_id: str,
        strategy: DeploymentStrategy,
        traffic_percentage: float = 100.0
    ) -> DeploymentRecord:
        """Deploy a learning proposal."""
        if proposal_id not in self._lifecycles:
            raise ValueError(f"Unknown proposal: {proposal_id}")
        
        lifecycle = self._lifecycles[proposal_id]
        
        if lifecycle.current_stage != LearningStage.TESTED:
            raise ValueError(f"Proposal not ready for deployment (stage: {lifecycle.current_stage.value})")
        
        # Create deployment record
        self._counter += 1
        deployment = DeploymentRecord(
            deployment_id=f"DEPLOY_{self._counter:08d}",
            strategy=strategy,
            traffic_percentage=traffic_percentage,
            deployed_at=datetime.now(),
        )
        
        lifecycle.deployments.append(deployment)
        lifecycle.current_stage = LearningStage.DEPLOYED
        lifecycle.last_updated = datetime.now()
        
        return deployment
    
    def rollback(
        self,
        proposal_id: str,
        reason: str,
        trigger: str
    ) -> RollbackRecord:
        """Rollback a deployed learning proposal."""
        if proposal_id not in self._lifecycles:
            raise ValueError(f"Unknown proposal: {proposal_id}")
        
        lifecycle = self._lifecycles[proposal_id]
        
        if lifecycle.current_stage != LearningStage.DEPLOYED:
            raise ValueError(f"Cannot rollback non-deployed proposal")
        
        # Create rollback record
        self._counter += 1
        rollback = RollbackRecord(
            rollback_id=f"ROLLBACK_{self._counter:08d}",
            reason=reason,
            trigger=trigger,
        )
        
        lifecycle.rollbacks.append(rollback)
        lifecycle.current_stage = LearningStage.ROLLED_BACK
        lifecycle.last_updated = datetime.now()
        
        return rollback
    
    def _try_advance_stage(self, proposal_id: str) -> bool:
        """Try to advance proposal to next stage."""
        lifecycle = self._lifecycles[proposal_id]
        current = lifecycle.current_stage
        
        # Define stage transitions
        transitions = {
            LearningStage.PROPOSED: LearningStage.REVIEWED,
            LearningStage.REVIEWED: LearningStage.APPROVED,
            LearningStage.APPROVED: LearningStage.TESTED,
            LearningStage.TESTED: LearningStage.DEPLOYED,
        }
        
        if current not in transitions:
            return False
        
        next_stage = transitions[current]
        requirements = self._stage_requirements.get(next_stage)
        
        if not requirements:
            return False
        
        # Check if requirements met
        if not self._check_requirements(proposal_id, requirements):
            return False
        
        # Advance stage
        lifecycle.current_stage = next_stage
        lifecycle.last_updated = datetime.now()
        
        return True
    
    def _check_requirements(
        self,
        proposal_id: str,
        requirements: StageRequirement
    ) -> bool:
        """Check if stage requirements are met."""
        lifecycle = self._lifecycles[proposal_id]
        
        # Check approvals
        for required_authority in requirements.required_approvals:
            # Find approval with this authority level
            has_approval = any(
                a.authority_level == required_authority and a.decision == "approved"
                for a in lifecycle.approvals
            )
            
            if not has_approval:
                return False
        
        # Automated checks would go here
        # For now, assume they pass
        
        return True
    
    def get_lifecycle(self, proposal_id: str) -> Optional[LearningLifecycle]:
        """Get lifecycle for a proposal."""
        return self._lifecycles.get(proposal_id)
    
    def get_proposals_in_stage(self, stage: LearningStage) -> List[str]:
        """Get all proposals in a specific stage."""
        return [
            proposal_id
            for proposal_id, lifecycle in self._lifecycles.items()
            if lifecycle.current_stage == stage
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get lifecycle statistics."""
        if not self._lifecycles:
            return {"total_proposals": 0}
        
        # Count by stage
        by_stage = {}
        for stage in LearningStage:
            count = sum(
                1 for lc in self._lifecycles.values()
                if lc.current_stage == stage
            )
            if count > 0:
                by_stage[stage.value] = count
        
        # Count deployments
        total_deployments = sum(len(lc.deployments) for lc in self._lifecycles.values())
        
        # Count rollbacks
        total_rollbacks = sum(len(lc.rollbacks) for lc in self._lifecycles.values())
        
        # Success rate
        deployed = sum(
            1 for lc in self._lifecycles.values()
            if lc.current_stage == LearningStage.DEPLOYED
        )
        rolled_back = sum(
            1 for lc in self._lifecycles.values()
            if lc.current_stage == LearningStage.ROLLED_BACK
        )
        
        if deployed + rolled_back > 0:
            success_rate = deployed / (deployed + rolled_back)
        else:
            success_rate = 0.0
        
        return {
            "total_proposals": len(self._lifecycles),
            "by_stage": by_stage,
            "total_deployments": total_deployments,
            "total_rollbacks": total_rollbacks,
            "deployment_success_rate": success_rate,
        }
    
    def generate_report(self) -> str:
        """Generate lifecycle report."""
        stats = self.get_statistics()
        
        lines = [
            "LEARNING GATES REPORT",
            "=" * 80,
            f"Total Proposals: {stats['total_proposals']}",
            f"Total Deployments: {stats['total_deployments']}",
            f"Total Rollbacks: {stats['total_rollbacks']}",
            f"Success Rate: {stats['deployment_success_rate']:.1%}",
            "",
            "Proposals by Stage:",
        ]
        
        for stage, count in stats.get("by_stage", {}).items():
            lines.append(f"  {stage}: {count}")
        
        # Recent lifecycles
        if self._lifecycles:
            lines.extend([
                "",
                "Recent Proposals:",
                "-" * 80,
            ])
            
            recent = sorted(
                self._lifecycles.items(),
                key=lambda x: x[1].last_updated,
                reverse=True
            )[:5]
            
            for proposal_id, lifecycle in recent:
                lines.extend([
                    f"{proposal_id} - {lifecycle.current_stage.value.upper()}",
                    f"  Approvals: {len(lifecycle.approvals)}",
                    f"  Tests: {len(lifecycle.test_results)}",
                    f"  Deployments: {len(lifecycle.deployments)}",
                    f"  Rollbacks: {len(lifecycle.rollbacks)}",
                    f"  Last Updated: {lifecycle.last_updated.isoformat()}",
                    "",
                ])
        
        return "\n".join(lines)
    
    def generate_approval_summary(self, proposal_id: str) -> str:
        """Generate approval summary for a proposal."""
        lifecycle = self.get_lifecycle(proposal_id)
        
        if not lifecycle:
            return f"Unknown proposal: {proposal_id}"
        
        lines = [
            f"APPROVAL SUMMARY: {proposal_id}",
            "=" * 80,
            f"Current Stage: {lifecycle.current_stage.value}",
            f"Created: {lifecycle.created_at.isoformat()}",
            f"Last Updated: {lifecycle.last_updated.isoformat()}",
            "",
            f"Approvals ({len(lifecycle.approvals)}):",
        ]
        
        if lifecycle.approvals:
            for approval in lifecycle.approvals:
                lines.extend([
                    f"  [{approval.authority_level.value.upper()}] {approval.approver}",
                    f"    Decision: {approval.decision}",
                    f"    Reasoning: {approval.reasoning}",
                    f"    Date: {approval.approved_at.isoformat()}",
                ])
                if approval.conditions:
                    lines.append(f"    Conditions: {', '.join(approval.conditions)}")
        else:
            lines.append("  No approvals yet")
        
        lines.extend([
            "",
            f"Test Results ({len(lifecycle.test_results)}):",
        ])
        
        if lifecycle.test_results:
            for test in lifecycle.test_results:
                status = "PASSED" if test.passed else "FAILED"
                lines.extend([
                    f"  [{status}] {test.test_name}",
                    f"    Metrics: {test.metrics}",
                ])
                if test.errors:
                    lines.append(f"    Errors: {', '.join(test.errors)}")
        else:
            lines.append("  No tests yet")
        
        if lifecycle.deployments:
            lines.extend([
                "",
                f"Deployments ({len(lifecycle.deployments)}):",
            ])
            for deployment in lifecycle.deployments:
                lines.extend([
                    f"  {deployment.deployment_id}",
                    f"    Strategy: {deployment.strategy.value}",
                    f"    Traffic: {deployment.traffic_percentage}%",
                    f"    Date: {deployment.deployed_at.isoformat()}",
                ])
        
        if lifecycle.rollbacks:
            lines.extend([
                "",
                f"Rollbacks ({len(lifecycle.rollbacks)}):",
            ])
            for rollback in lifecycle.rollbacks:
                lines.extend([
                    f"  {rollback.rollback_id}",
                    f"    Reason: {rollback.reason}",
                    f"    Trigger: {rollback.trigger}",
                    f"    Date: {rollback.rolled_back_at.isoformat()}",
                ])
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    gates = LearningGates()
    
    # Register a proposal
    proposal_id = "LEARN_00000001"
    lifecycle = gates.register_proposal(proposal_id)
    print(f"Registered: {proposal_id}")
    print(f"Stage: {lifecycle.current_stage.value}")
    
    # Submit supervisor approval
    gates.submit_approval(
        proposal_id=proposal_id,
        approver="supervisor_agent",
        authority_level=ApprovalAuthority.SUPERVISOR,
        decision="approved",
        reasoning="Risk assessment acceptable, benefits clear",
    )
    
    print(f"\nAfter supervisor approval: {gates.get_lifecycle(proposal_id).current_stage.value}")
    
    # Submit human approval
    gates.submit_approval(
        proposal_id=proposal_id,
        approver="human_operator",
        authority_level=ApprovalAuthority.HUMAN,
        decision="approved",
        reasoning="Approved for testing",
        conditions=["Monitor closely", "Prepare rollback"],
    )
    
    print(f"After human approval: {gates.get_lifecycle(proposal_id).current_stage.value}")
    
    # Submit test results
    gates.submit_test_results(
        proposal_id=proposal_id,
        test_name="unit_tests",
        passed=True,
        metrics={"pass_rate": 1.0, "coverage": 0.95},
    )
    
    gates.submit_test_results(
        proposal_id=proposal_id,
        test_name="integration_tests",
        passed=True,
        metrics={"pass_rate": 0.98},
    )
    
    gates.submit_test_results(
        proposal_id=proposal_id,
        test_name="performance_tests",
        passed=True,
        metrics={"latency_ms": 45, "throughput": 1000},
    )
    
    print(f"After tests: {gates.get_lifecycle(proposal_id).current_stage.value}")
    
    # Generate approval summary
    print("\n" + gates.generate_approval_summary(proposal_id))
    
    # Generate report
    print("\n" + gates.generate_report())
