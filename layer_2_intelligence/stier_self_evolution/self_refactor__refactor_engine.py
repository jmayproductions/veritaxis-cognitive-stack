# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Refactor Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class RefactorType(str, Enum):
    """Types of refactoring."""
    EXTRACT = "extract"          # Extract component
    INLINE = "inline"            # Inline component
    RENAME = "rename"            # Rename element
    MOVE = "move"                # Move element
    MERGE = "merge"              # Merge elements
    SPLIT = "split"              # Split element
    SIMPLIFY = "simplify"        # Simplify structure


class RefactorStatus(str, Enum):
    """Status of refactoring."""
    PROPOSED = "proposed"
    APPROVED = "approved"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REJECTED = "rejected"
    ROLLED_BACK = "rolled_back"


@dataclass
class RefactorProposal:
    """A refactoring proposal."""
    proposal_id: str
    refactor_type: RefactorType
    target: str
    description: str
    impact: str
    risk: float
    benefit: float
    status: RefactorStatus = RefactorStatus.PROPOSED


@dataclass
class RefactorResult:
    """Result of a refactoring operation."""
    result_id: str
    proposal: RefactorProposal
    status: RefactorStatus
    changes_made: List[Dict[str, Any]]
    metrics_before: Dict[str, float]
    metrics_after: Dict[str, float]
    timestamp: datetime = field(default_factory=datetime.now)


class RefactorEngine:
    """
    Core engine for self-refactoring.
    
    Coordinates:
    - Refactoring proposals
    - Impact analysis
    - Refactoring execution
    - Rollback capability
    """
    
    def __init__(self):
        self._proposals: List[RefactorProposal] = []
        self._results: List[RefactorResult] = []
        self._handlers: Dict[RefactorType, Callable] = {}
        self._approval_threshold = 0.6  # Benefit/risk ratio
        self._snapshots: Dict[str, Any] = {}
    
    def register_handler(
        self,
        refactor_type: RefactorType,
        handler: Callable[[RefactorProposal], Dict[str, Any]],
    ) -> None:
        """Register a handler for a refactoring type."""
        self._handlers[refactor_type] = handler
    
    def propose(
        self,
        refactor_type: RefactorType,
        target: str,
        description: str,
    ) -> RefactorProposal:
        """Propose a refactoring."""
        # Analyze impact
        impact, risk, benefit = self._analyze_impact(refactor_type, target)
        
        proposal = RefactorProposal(
            proposal_id=str(uuid.uuid4()),
            refactor_type=refactor_type,
            target=target,
            description=description,
            impact=impact,
            risk=risk,
            benefit=benefit,
        )
        
        self._proposals.append(proposal)
        return proposal
    
    def _analyze_impact(
        self,
        refactor_type: RefactorType,
        target: str,
    ) -> tuple:
        """Analyze impact of proposed refactoring."""
        # Risk and benefit estimation based on type
        risk_estimates = {
            RefactorType.EXTRACT: 0.3,
            RefactorType.INLINE: 0.4,
            RefactorType.RENAME: 0.2,
            RefactorType.MOVE: 0.5,
            RefactorType.MERGE: 0.6,
            RefactorType.SPLIT: 0.5,
            RefactorType.SIMPLIFY: 0.3,
        }
        
        benefit_estimates = {
            RefactorType.EXTRACT: 0.6,
            RefactorType.INLINE: 0.4,
            RefactorType.RENAME: 0.3,
            RefactorType.MOVE: 0.5,
            RefactorType.MERGE: 0.7,
            RefactorType.SPLIT: 0.6,
            RefactorType.SIMPLIFY: 0.8,
        }
        
        risk = risk_estimates.get(refactor_type, 0.5)
        benefit = benefit_estimates.get(refactor_type, 0.5)
        impact = f"{refactor_type.value} on {target}"
        
        return impact, risk, benefit
    
    def auto_approve(self, proposal: RefactorProposal) -> bool:
        """Auto-approve based on benefit/risk ratio."""
        if proposal.risk == 0:
            ratio = float('inf')
        else:
            ratio = proposal.benefit / proposal.risk
        
        if ratio >= self._approval_threshold:
            proposal.status = RefactorStatus.APPROVED
            return True
        return False
    
    def approve(self, proposal_id: str) -> Optional[RefactorProposal]:
        """Manually approve a proposal."""
        proposal = next((p for p in self._proposals if p.proposal_id == proposal_id), None)
        if proposal:
            proposal.status = RefactorStatus.APPROVED
        return proposal
    
    def reject(self, proposal_id: str) -> Optional[RefactorProposal]:
        """Reject a proposal."""
        proposal = next((p for p in self._proposals if p.proposal_id == proposal_id), None)
        if proposal:
            proposal.status = RefactorStatus.REJECTED
        return proposal
    
    def execute(self, proposal: RefactorProposal) -> RefactorResult:
        """Execute an approved refactoring."""
        if proposal.status != RefactorStatus.APPROVED:
            proposal.status = RefactorStatus.REJECTED
            return RefactorResult(
                result_id=str(uuid.uuid4()),
                proposal=proposal,
                status=RefactorStatus.REJECTED,
                changes_made=[],
                metrics_before={},
                metrics_after={},
            )
        
        proposal.status = RefactorStatus.IN_PROGRESS
        
        # Create snapshot for rollback
        snapshot_id = f"{proposal.target}_{datetime.now().isoformat()}"
        self._snapshots[snapshot_id] = {"target": proposal.target, "proposal_id": proposal.proposal_id}
        
        # Get metrics before
        metrics_before = self._collect_metrics(proposal.target)
        
        # Execute refactoring
        changes = []
        if proposal.refactor_type in self._handlers:
            try:
                changes = self._handlers[proposal.refactor_type](proposal)
            except Exception as e:
                proposal.status = RefactorStatus.ROLLED_BACK
                return RefactorResult(
                    result_id=str(uuid.uuid4()),
                    proposal=proposal,
                    status=RefactorStatus.ROLLED_BACK,
                    changes_made=[{"error": str(e)}],
                    metrics_before=metrics_before,
                    metrics_after=metrics_before,
                )
        else:
            changes = self._default_execute(proposal)
        
        # Get metrics after
        metrics_after = self._collect_metrics(proposal.target)
        
        proposal.status = RefactorStatus.COMPLETED
        
        result = RefactorResult(
            result_id=str(uuid.uuid4()),
            proposal=proposal,
            status=RefactorStatus.COMPLETED,
            changes_made=changes if isinstance(changes, list) else [changes],
            metrics_before=metrics_before,
            metrics_after=metrics_after,
        )
        
        self._results.append(result)
        return result
    
    def _default_execute(self, proposal: RefactorProposal) -> List[Dict[str, Any]]:
        """Default refactoring execution."""
        return [{
            "type": proposal.refactor_type.value,
            "target": proposal.target,
            "status": "simulated",
        }]
    
    def _collect_metrics(self, target: str) -> Dict[str, float]:
        """Collect metrics for a target."""
        return {
            "complexity": 0.5,
            "coupling": 0.4,
            "cohesion": 0.7,
            "size": 100,
        }
    
    def rollback(self, result_id: str) -> bool:
        """Rollback a refactoring."""
        result = next((r for r in self._results if r.result_id == result_id), None)
        
        if not result:
            return False
        
        if result.status == RefactorStatus.ROLLED_BACK:
            return False
        
        result.status = RefactorStatus.ROLLED_BACK
        result.proposal.status = RefactorStatus.ROLLED_BACK
        
        return True
    
    def get_pending_proposals(self) -> List[RefactorProposal]:
        """Get all pending proposals."""
        return [p for p in self._proposals if p.status == RefactorStatus.PROPOSED]
    
    def get_approved_proposals(self) -> List[RefactorProposal]:
        """Get all approved proposals."""
        return [p for p in self._proposals if p.status == RefactorStatus.APPROVED]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get refactor engine statistics."""
        by_type = {}
        by_status = {}
        
        for p in self._proposals:
            by_type[p.refactor_type.value] = by_type.get(p.refactor_type.value, 0) + 1
            by_status[p.status.value] = by_status.get(p.status.value, 0) + 1
        
        return {
            "total_proposals": len(self._proposals),
            "total_results": len(self._results),
            "handlers_registered": len(self._handlers),
            "snapshots_stored": len(self._snapshots),
            "by_type": by_type,
            "by_status": by_status,
        }
