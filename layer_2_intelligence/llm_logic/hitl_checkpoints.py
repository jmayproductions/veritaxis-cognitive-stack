"""
🤝 Human-in-the-Loop (HITL) Checkpoint System
Production-grade human review gates with approval workflows, feedback capture, and audit trails

Based on: Oshin M. Learning LangChain 2025 (Human-in-the-loop patterns)

INTEGRATED: Complete audit trail for all human decisions and interactions
"""

import asyncio
import logging
import json
import uuid
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
import pickle

# Import audit trail for HITL logging
try:
    from .audit_trail import AuditTrail, EventType
except ImportError:
    class AuditTrail:
        pass
    class EventType:
        pass

logger = logging.getLogger(__name__)


class ReviewStatus(Enum):
    """Status of a human review"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class ReviewPriority(Enum):
    """Priority level for review requests"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ReviewType(Enum):
    """Type of review required"""
    APPROVAL = "approval"              # Simple approve/reject
    VALIDATION = "validation"          # Validate correctness
    SELECTION = "selection"            # Choose from options
    FEEDBACK = "feedback"              # Provide feedback/corrections
    ESCALATION = "escalation"          # Escalated decision


@dataclass
class ReviewRequest:
    """A request for human review"""
    request_id: str
    title: str
    description: str
    review_type: ReviewType
    priority: ReviewPriority
    context: Dict[str, Any] = field(default_factory=dict)
    options: Optional[List[str]] = None  # For SELECTION type
    required_by: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    created_by: str = "system"
    assignee: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "request_id": self.request_id,
            "title": self.title,
            "description": self.description,
            "review_type": self.review_type.value,
            "priority": self.priority.value,
            "context": self.context,
            "options": self.options,
            "required_by": self.required_by.isoformat() if self.required_by else None,
            "created_at": self.created_at.isoformat(),
            "created_by": self.created_by,
            "assignee": self.assignee,
            "metadata": self.metadata
        }


@dataclass
class ReviewResponse:
    """Response from a human reviewer"""
    request_id: str
    status: ReviewStatus
    decision: Union[bool, str, Dict[str, Any]]  # Flexible decision format
    feedback: Optional[str] = None
    corrections: Optional[Dict[str, Any]] = None
    reviewer_id: str = "unknown"
    reviewed_at: datetime = field(default_factory=datetime.now)
    review_duration_seconds: float = 0.0
    confidence: float = 1.0  # Reviewer confidence 0.0-1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "request_id": self.request_id,
            "status": self.status.value,
            "decision": self.decision,
            "feedback": self.feedback,
            "corrections": self.corrections,
            "reviewer_id": self.reviewer_id,
            "reviewed_at": self.reviewed_at.isoformat(),
            "review_duration_seconds": self.review_duration_seconds,
            "confidence": self.confidence,
            "metadata": self.metadata
        }


@dataclass
class HITLCheckpoint:
    """A checkpoint requiring human intervention"""
    checkpoint_id: str
    workflow_id: str
    node_id: str
    request: ReviewRequest
    response: Optional[ReviewResponse] = None
    state_snapshot: Optional[Dict[str, Any]] = None
    created_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None
    timeout_at: Optional[datetime] = None
    escalated: bool = False
    
    def is_resolved(self) -> bool:
        """Check if checkpoint is resolved"""
        return self.response is not None and self.response.status in [
            ReviewStatus.APPROVED,
            ReviewStatus.REJECTED,
            ReviewStatus.ESCALATED
        ]
    
    def is_timed_out(self) -> bool:
        """Check if checkpoint has timed out"""
        if self.timeout_at and not self.is_resolved():
            return datetime.now() > self.timeout_at
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "checkpoint_id": self.checkpoint_id,
            "workflow_id": self.workflow_id,
            "node_id": self.node_id,
            "request": self.request.to_dict(),
            "response": self.response.to_dict() if self.response else None,
            "state_snapshot": self.state_snapshot,
            "created_at": self.created_at.isoformat(),
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "timeout_at": self.timeout_at.isoformat() if self.timeout_at else None,
            "escalated": self.escalated
        }


class HITLCheckpointManager:
    """
    Manages human-in-the-loop checkpoints
    
    Features:
    - Create review requests
    - Await human responses
    - Timeout handling
    - Escalation workflows
    - Audit trail persistence (INTEGRATED)
    - Complete HITL decision logging (INTEGRATED)
    """
    
    def __init__(
        self,
        checkpoint_dir: Optional[Path] = None,
        default_timeout_minutes: int = 60,
        auto_escalate: bool = True,
        enable_audit: bool = True  # NEW
    ):
        self.checkpoint_dir = checkpoint_dir or Path("hitl_checkpoints")
        self.checkpoint_dir.mkdir(exist_ok=True)
        self.default_timeout_minutes = default_timeout_minutes
        self.auto_escalate = auto_escalate
        self.enable_audit = enable_audit
        
        # Initialize audit trail
        if enable_audit:
            self.audit = AuditTrail()
        
        # Active checkpoints
        self.checkpoints: Dict[str, HITLCheckpoint] = {}
        self.pending_requests: Dict[str, ReviewRequest] = {}
        
        # Callbacks
        self.on_request_created: List[Callable] = []
        self.on_response_received: List[Callable] = []
        self.on_timeout: List[Callable] = []
        self.on_escalation: List[Callable] = []
        
        # Statistics
        self.total_requests = 0
        self.total_approved = 0
        self.total_rejected = 0
        self.total_timeouts = 0
        self.total_escalations = 0
    
    async def create_checkpoint(
        self,
        workflow_id: str,
        node_id: str,
        title: str,
        description: str,
        review_type: ReviewType = ReviewType.APPROVAL,
        priority: ReviewPriority = ReviewPriority.MEDIUM,
        context: Optional[Dict[str, Any]] = None,
        options: Optional[List[str]] = None,
        timeout_minutes: Optional[int] = None,
        assignee: Optional[str] = None,
        state_snapshot: Optional[Dict[str, Any]] = None
    ) -> HITLCheckpoint:
        """
        Create a new HITL checkpoint
        
        Args:
            workflow_id: ID of the workflow
            node_id: ID of the node requiring review
            title: Short title for the review
            description: Detailed description
            review_type: Type of review required
            priority: Priority level
            context: Additional context data
            options: Options for SELECTION type reviews
            timeout_minutes: Custom timeout (uses default if None)
            assignee: Specific reviewer to assign
            state_snapshot: Snapshot of workflow state
            
        Returns:
            Created HITLCheckpoint
        """
        request_id = str(uuid.uuid4())
        checkpoint_id = str(uuid.uuid4())
        
        # Create review request
        request = ReviewRequest(
            request_id=request_id,
            title=title,
            description=description,
            review_type=review_type,
            priority=priority,
            context=context or {},
            options=options,
            required_by=datetime.now() + timedelta(
                minutes=timeout_minutes or self.default_timeout_minutes
            ),
            assignee=assignee
        )
        
        # Create checkpoint
        checkpoint = HITLCheckpoint(
            checkpoint_id=checkpoint_id,
            workflow_id=workflow_id,
            node_id=node_id,
            request=request,
            state_snapshot=state_snapshot,
            timeout_at=request.required_by
        )
        
        # Store checkpoint
        self.checkpoints[checkpoint_id] = checkpoint
        self.pending_requests[request_id] = request
        self.total_requests += 1
        
        # Audit: Log HITL request creation
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.HITL,
                component="hitl_checkpoints",
                details={
                    "action": "request_created",
                    "request_id": request_id,
                    "checkpoint_id": checkpoint_id,
                    "workflow_id": workflow_id,
                    "node_id": node_id,
                    "review_type": review_type.value,
                    "priority": priority.value,
                    "title": title,
                    "timeout_minutes": timeout_minutes or self.default_timeout_minutes,
                    "assignee": assignee
                },
                user_id=assignee or "system"
            )
        
        # Save to disk
        await self._save_checkpoint(checkpoint)

        # Trigger callbacks
        for callback in self.on_request_created:
            await self._call_callback(callback, request)
        
        logger.info(f"Created HITL checkpoint: {checkpoint_id} for workflow {workflow_id}")
        
        return checkpoint
    
    async def await_response(
        self,
        checkpoint: HITLCheckpoint,
        poll_interval_seconds: float = 1.0
    ) -> ReviewResponse:
        """
        Wait for human response to checkpoint
        
        Args:
            checkpoint: The checkpoint to wait for
            poll_interval_seconds: How often to check for response
            
        Returns:
            ReviewResponse when received
            
        Raises:
            TimeoutError: If checkpoint times out
        """
        logger.info(f"Awaiting response for checkpoint {checkpoint.checkpoint_id}")
        
        while not checkpoint.is_resolved():
            # Check for timeout
            if checkpoint.is_timed_out():
                logger.warning(f"Checkpoint {checkpoint.checkpoint_id} timed out")
                self.total_timeouts += 1
                
                # Handle timeout
                if self.auto_escalate:
                    await self._escalate_checkpoint(checkpoint)
                else:
                    # Create timeout response
                    checkpoint.response = ReviewResponse(
                        request_id=checkpoint.request.request_id,
                        status=ReviewStatus.TIMEOUT,
                        decision=False,
                        feedback="Request timed out"
                    )
                    checkpoint.resolved_at = datetime.now()
                    
                    # Trigger timeout callbacks
                    for callback in self.on_timeout:
                        await self._call_callback(callback, checkpoint)
                    
                    raise TimeoutError(f"Checkpoint {checkpoint.checkpoint_id} timed out")
            
            # Wait before next check
            await asyncio.sleep(poll_interval_seconds)
        
        logger.info(f"Received response for checkpoint {checkpoint.checkpoint_id}: "
                   f"{checkpoint.response.status.value}")
        
        return checkpoint.response
    
    async def submit_response(
        self,
        request_id: str,
        decision: Union[bool, str, Dict[str, Any]],
        status: ReviewStatus = ReviewStatus.APPROVED,
        feedback: Optional[str] = None,
        corrections: Optional[Dict[str, Any]] = None,
        reviewer_id: str = "human_reviewer",
        confidence: float = 1.0
    ) -> ReviewResponse:
        """
        Submit a human review response
        
        Args:
            request_id: ID of the review request
            decision: The decision (format depends on review type)
            status: Review status
            feedback: Optional feedback text
            corrections: Optional corrections/modifications
            reviewer_id: ID of the reviewer
            confidence: Reviewer confidence level
            
        Returns:
            Created ReviewResponse
        """
        # Find checkpoint
        checkpoint = None
        for cp in self.checkpoints.values():
            if cp.request.request_id == request_id:
                checkpoint = cp
                break
        
        if not checkpoint:
            raise ValueError(f"No checkpoint found for request {request_id}")
        
        if checkpoint.is_resolved():
            logger.warning(f"Checkpoint {checkpoint.checkpoint_id} already resolved")
            return checkpoint.response
        
        # Calculate review duration
        duration = (datetime.now() - checkpoint.created_at).total_seconds()
        
        # Create response
        response = ReviewResponse(
            request_id=request_id,
            status=status,
            decision=decision,
            feedback=feedback,
            corrections=corrections,
            reviewer_id=reviewer_id,
            review_duration_seconds=duration,
            confidence=confidence
        )
        
        # Update checkpoint
        checkpoint.response = response
        checkpoint.resolved_at = datetime.now()
        
        # Audit: Log human decision
        if self.enable_audit:
            self.audit.log_event(
                event_type=EventType.HITL,
                component="hitl_checkpoints",
                details={
                    "request_id": request_id,
                    "checkpoint_id": checkpoint.checkpoint_id,
                    "workflow_id": checkpoint.workflow_id,
                    "node_id": checkpoint.node_id,
                    "status": status.value,
                    "decision": str(decision)[:100],  # Truncate for logging
                    "has_feedback": feedback is not None,
                    "has_corrections": corrections is not None,
                    "review_duration_seconds": duration,
                    "confidence": confidence
                },
                user_id=reviewer_id
            )
        
        # Update statistics
        if status == ReviewStatus.APPROVED:
            self.total_approved += 1
        elif status == ReviewStatus.REJECTED:
            self.total_rejected += 1
        elif status == ReviewStatus.ESCALATED:
            self.total_escalations += 1
        
        # Remove from pending
        if request_id in self.pending_requests:
            del self.pending_requests[request_id]
        
        # Save checkpoint
        await self._save_checkpoint(checkpoint)

        # Trigger callbacks
        for callback in self.on_response_received:
            await self._call_callback(callback, response)
        
        logger.info(f"Response submitted for request {request_id}: {status.value}")
        
        return response
    
    async def _escalate_checkpoint(self, checkpoint: HITLCheckpoint) -> None:
        """Escalate a timed-out checkpoint"""
        logger.info(f"Escalating checkpoint {checkpoint.checkpoint_id}")
        
        checkpoint.escalated = True
        self.total_escalations += 1
        
        # Create escalation response
        checkpoint.response = ReviewResponse(
            request_id=checkpoint.request.request_id,
            status=ReviewStatus.ESCALATED,
            decision={"escalated": True, "reason": "timeout"},
            feedback="Automatically escalated due to timeout"
        )
        checkpoint.resolved_at = datetime.now()
        
        # Save
        await self._save_checkpoint(checkpoint)
        
        # Trigger callbacks
        for callback in self.on_escalation:
            await self._call_callback(callback, checkpoint)
    
    async def _save_checkpoint(self, checkpoint: HITLCheckpoint) -> None:
        """Save checkpoint to disk"""
        # Save pickle
        pkl_path = self.checkpoint_dir / f"{checkpoint.checkpoint_id}.pkl"
        with open(pkl_path, 'wb') as f:
            pickle.dump(checkpoint, f)
        
        # Save JSON for readability
        json_path = self.checkpoint_dir / f"{checkpoint.checkpoint_id}.json"
        with open(json_path, 'w') as f:
            json.dump(checkpoint.to_dict(), f, indent=2)
    
    async def load_checkpoint(self, checkpoint_id: str) -> HITLCheckpoint:
        """Load checkpoint from disk"""
        pkl_path = self.checkpoint_dir / f"{checkpoint_id}.pkl"
        
        if not pkl_path.exists():
            raise FileNotFoundError(f"Checkpoint {checkpoint_id} not found")
        
        with open(pkl_path, 'rb') as f:
            checkpoint = pickle.load(f)
        
        return checkpoint
    
    def get_pending_checkpoints(
        self,
        workflow_id: Optional[str] = None,
        priority: Optional[ReviewPriority] = None,
        assignee: Optional[str] = None
    ) -> List[HITLCheckpoint]:
        """Get list of pending checkpoints with optional filters"""
        pending = [
            cp for cp in self.checkpoints.values()
            if not cp.is_resolved() and not cp.is_timed_out()
        ]
        
        if workflow_id:
            pending = [cp for cp in pending if cp.workflow_id == workflow_id]
        
        if priority:
            pending = [cp for cp in pending if cp.request.priority == priority]
        
        if assignee:
            pending = [cp for cp in pending if cp.request.assignee == assignee]
        
        # Sort by priority and creation time
        priority_order = {
            ReviewPriority.CRITICAL: 0,
            ReviewPriority.HIGH: 1,
            ReviewPriority.MEDIUM: 2,
            ReviewPriority.LOW: 3
        }
        
        pending.sort(key=lambda cp: (
            priority_order[cp.request.priority],
            cp.created_at
        ))
        
        return pending
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get checkpoint statistics"""
        pending_count = len([cp for cp in self.checkpoints.values() if not cp.is_resolved()])
        
        return {
            "total_requests": self.total_requests,
            "total_approved": self.total_approved,
            "total_rejected": self.total_rejected,
            "total_timeouts": self.total_timeouts,
            "total_escalations": self.total_escalations,
            "pending_count": pending_count,
            "approval_rate": self.total_approved / self.total_requests if self.total_requests > 0 else 0,
            "active_checkpoints": len(self.checkpoints)
        }
    
    async def _call_callback(self, callback: Callable, *args, **kwargs) -> None:
        """Call callback function"""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(*args, **kwargs)
            else:
                callback(*args, **kwargs)
        except Exception as e:
            logger.error(f"Callback error: {e}")


class ReviewWorkflow:
    """
    Manages multi-step review workflows
    
    Use cases:
    - Sequential approvals (multiple reviewers)
    - Parallel reviews with consensus
    - Conditional review routing
    """
    
    def __init__(
        self,
        workflow_id: str,
        manager: HITLCheckpointManager
    ):
        self.workflow_id = workflow_id
        self.manager = manager
        self.steps: List[Dict[str, Any]] = []
        self.current_step = 0
    
    def add_review_step(
        self,
        step_name: str,
        title: str,
        description: str,
        review_type: ReviewType = ReviewType.APPROVAL,
        priority: ReviewPriority = ReviewPriority.MEDIUM,
        assignee: Optional[str] = None,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    ) -> 'ReviewWorkflow':
        """Add a review step to the workflow"""
        self.steps.append({
            "step_name": step_name,
            "title": title,
            "description": description,
            "review_type": review_type,
            "priority": priority,
            "assignee": assignee,
            "condition": condition
        })
        return self
    
    async def execute(
        self,
        initial_context: Optional[Dict[str, Any]] = None
    ) -> List[ReviewResponse]:
        """Execute the review workflow"""
        context = initial_context or {}
        responses = []
        
        for step_idx, step in enumerate(self.steps):
            # Check condition if present
            if step["condition"] and not step["condition"](context):
                logger.info(f"Skipping step {step['step_name']} due to condition")
                continue
            
            # Create checkpoint
            checkpoint = await self.manager.create_checkpoint(
                workflow_id=self.workflow_id,
                node_id=step["step_name"],
                title=step["title"],
                description=step["description"],
                review_type=step["review_type"],
                priority=step["priority"],
                assignee=step["assignee"],
                context=context
            )
            
            # Wait for response
            response = await self.manager.await_response(checkpoint)
            responses.append(response)
            
            # Update context with response
            context[f"step_{step_idx}_response"] = response.to_dict()
            context[f"step_{step_idx}_decision"] = response.decision
            
            # Check if rejected
            if response.status == ReviewStatus.REJECTED:
                logger.info(f"Workflow {self.workflow_id} rejected at step {step['step_name']}")
                break
            
            self.current_step = step_idx + 1
        
        return responses


class FeedbackCollector:
    """
    Collects and aggregates human feedback for model improvement
    
    Features:
    - Feedback categorization
    - Quality scoring
    - Feedback aggregation
    - Export for training
    """
    
    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = storage_dir or Path("feedback_data")
        self.storage_dir.mkdir(exist_ok=True)
        self.feedback_items: List[Dict[str, Any]] = []
    
    async def collect_feedback(
        self,
        item_id: str,
        item_type: str,  # "response", "retrieval", "reasoning", etc.
        rating: int,  # 1-5 stars
        feedback_text: Optional[str] = None,
        corrections: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Collect a feedback item"""
        feedback = {
            "feedback_id": str(uuid.uuid4()),
            "item_id": item_id,
            "item_type": item_type,
            "rating": rating,
            "feedback_text": feedback_text,
            "corrections": corrections,
            "tags": tags or [],
            "metadata": metadata or {},
            "collected_at": datetime.now().isoformat()
        }
        
        self.feedback_items.append(feedback)
        
        # Save to disk
        feedback_path = self.storage_dir / f"{feedback['feedback_id']}.json"
        with open(feedback_path, 'w') as f:
            json.dump(feedback, f, indent=2)
        
        logger.info(f"Collected feedback: {feedback['feedback_id']} "
                   f"(rating: {rating}/5)")
        
        return feedback
    
    def get_average_rating(self, item_type: Optional[str] = None) -> float:
        """Get average rating, optionally filtered by item type"""
        items = self.feedback_items
        if item_type:
            items = [f for f in items if f["item_type"] == item_type]
        
        if not items:
            return 0.0
        
        return sum(f["rating"] for f in items) / len(items)
    
    def get_feedback_summary(self) -> Dict[str, Any]:
        """Get summary of collected feedback"""
        if not self.feedback_items:
            return {"total_feedback": 0}
        
        ratings = [f["rating"] for f in self.feedback_items]
        
        return {
            "total_feedback": len(self.feedback_items),
            "average_rating": sum(ratings) / len(ratings),
            "rating_distribution": {
                str(i): sum(1 for r in ratings if r == i)
                for i in range(1, 6)
            },
            "items_with_corrections": sum(
                1 for f in self.feedback_items if f.get("corrections")
            ),
            "items_with_text": sum(
                1 for f in self.feedback_items if f.get("feedback_text")
            )
        }


# Helper functions

async def create_simple_approval(
    manager: HITLCheckpointManager,
    workflow_id: str,
    title: str,
    description: str,
    context: Optional[Dict[str, Any]] = None,
    priority: ReviewPriority = ReviewPriority.MEDIUM
) -> bool:
    """
    Simple helper for approval workflows
    
    Returns:
        True if approved, False if rejected
    """
    checkpoint = await manager.create_checkpoint(
        workflow_id=workflow_id,
        node_id="approval",
        title=title,
        description=description,
        review_type=ReviewType.APPROVAL,
        priority=priority,
        context=context
    )
    
    response = await manager.await_response(checkpoint)
    
    return response.status == ReviewStatus.APPROVED and response.decision is True


async def create_selection_review(
    manager: HITLCheckpointManager,
    workflow_id: str,
    title: str,
    description: str,
    options: List[str],
    context: Optional[Dict[str, Any]] = None
) -> str:
    """
    Simple helper for selection workflows
    
    Returns:
        Selected option
    """
    checkpoint = await manager.create_checkpoint(
        workflow_id=workflow_id,
        node_id="selection",
        title=title,
        description=description,
        review_type=ReviewType.SELECTION,
        priority=ReviewPriority.MEDIUM,
        options=options,
        context=context
    )
    
    response = await manager.await_response(checkpoint)
    
    return str(response.decision)


if __name__ == "__main__":
    # Example usage
    async def main():
        print("=" * 80)
        print("HITL CHECKPOINT SYSTEM - EXAMPLES")
        print("=" * 80)
        
        manager = HITLCheckpointManager(
            checkpoint_dir=Path("example_hitl_checkpoints"),
            default_timeout_minutes=1  # Short timeout for demo
        )
        
        # Example 1: Simple approval
        print("\n1. Creating approval checkpoint...")
        checkpoint = await manager.create_checkpoint(
            workflow_id="forensic_001",
            node_id="evidence_validation",
            title="Approve Evidence Collection",
            description="Review and approve collected digital evidence",
            review_type=ReviewType.APPROVAL,
            priority=ReviewPriority.HIGH,
            context={"evidence_items": 15, "sources": ["laptop", "phone"]}
        )
        
        print(f"   Checkpoint created: {checkpoint.checkpoint_id}")
        print(f"   Status: Waiting for approval...")
        
        # Simulate human response
        await asyncio.sleep(0.5)
        response = await manager.submit_response(
            request_id=checkpoint.request.request_id,
            decision=True,
            status=ReviewStatus.APPROVED,
            feedback="Evidence collection looks complete",
            reviewer_id="forensic_expert_001",
            confidence=0.95
        )
        
        print(f"   ✅ Approved by {response.reviewer_id}")
        print(f"   Feedback: {response.feedback}")
        
        # Example 2: Statistics
        print("\n2. Checkpoint Statistics:")
        stats = manager.get_statistics()
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        print("\n✅ HITL checkpoint examples completed!")
    
    asyncio.run(main())
