# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Human-in-the-Loop
# ═══════════════════════════════════════════════════════════════════════════════

"""
Human-in-the-loop system.

Manages human intervention in AI decision processes.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class ReviewOutcome(Enum):
    """Outcomes of human review."""
    APPROVE = "approve"
    REJECT = "reject"
    MODIFY = "modify"
    ESCALATE = "escalate"
    DEFER = "defer"


class ReviewPriority(Enum):
    """Priority of review."""
    CRITICAL = "critical"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


class ReviewStatus(Enum):
    """Status of review."""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    EXPIRED = "expired"


@dataclass
class HumanReview:
    """Human review request."""
    id: str
    action: str
    context: Dict[str, Any]
    priority: ReviewPriority
    status: ReviewStatus
    requested: datetime
    deadline: datetime
    outcome: Optional[ReviewOutcome] = None
    reviewer: Optional[str] = None
    notes: Optional[str] = None
    modifications: Optional[Dict[str, Any]] = None
    completed: Optional[datetime] = None


class HumanInLoop:
    """
    Human-in-the-loop system.
    
    Ensures human oversight of AI decisions.
    """
    
    def __init__(self):
        self._reviews: Dict[str, HumanReview] = {}
        self._reviewers: Dict[str, Dict[str, Any]] = {}
        self._review_counter = 0
        
        # Callbacks
        self._on_complete: List[Callable] = []
        
        # Timeouts by priority
        self._timeouts = {
            ReviewPriority.CRITICAL: timedelta(hours=1),
            ReviewPriority.HIGH: timedelta(hours=4),
            ReviewPriority.NORMAL: timedelta(hours=24),
            ReviewPriority.LOW: timedelta(hours=72),
        }
        
        # Statistics
        self._stats = {
            "total_reviews": 0,
            "pending": 0,
            "completed": 0,
            "expired": 0,
            "by_outcome": {},
        }
    
    def request_review(
        self,
        action: str,
        context: Dict[str, Any],
        priority: ReviewPriority = ReviewPriority.NORMAL,
        assigned_to: Optional[str] = None,
    ) -> HumanReview:
        """Request human review."""
        self._review_counter += 1
        self._stats["total_reviews"] += 1
        self._stats["pending"] += 1
        
        now = datetime.now()
        deadline = now + self._timeouts[priority]
        
        review = HumanReview(
            id=f"HIL-{self._review_counter:06d}",
            action=action,
            context=context,
            priority=priority,
            status=ReviewStatus.PENDING if not assigned_to else ReviewStatus.ASSIGNED,
            requested=now,
            deadline=deadline,
            reviewer=assigned_to,
        )
        
        self._reviews[review.id] = review
        return review
    
    def assign_reviewer(
        self,
        review_id: str,
        reviewer: str,
    ) -> bool:
        """Assign a reviewer to a review."""
        if review_id not in self._reviews:
            return False
        
        review = self._reviews[review_id]
        
        if review.status not in (ReviewStatus.PENDING, ReviewStatus.ASSIGNED):
            return False
        
        review.reviewer = reviewer
        review.status = ReviewStatus.ASSIGNED
        return True
    
    def start_review(self, review_id: str) -> bool:
        """Mark review as in progress."""
        if review_id not in self._reviews:
            return False
        
        review = self._reviews[review_id]
        
        if review.status not in (ReviewStatus.PENDING, ReviewStatus.ASSIGNED):
            return False
        
        review.status = ReviewStatus.IN_PROGRESS
        return True
    
    def complete_review(
        self,
        review_id: str,
        outcome: ReviewOutcome,
        reviewer: str,
        notes: Optional[str] = None,
        modifications: Optional[Dict[str, Any]] = None,
    ) -> Optional[HumanReview]:
        """Complete a human review."""
        if review_id not in self._reviews:
            return None
        
        review = self._reviews[review_id]
        
        if review.status == ReviewStatus.COMPLETED:
            return review
        
        review.outcome = outcome
        review.reviewer = reviewer
        review.notes = notes
        review.modifications = modifications
        review.status = ReviewStatus.COMPLETED
        review.completed = datetime.now()
        
        self._stats["pending"] -= 1
        self._stats["completed"] += 1
        
        outcome_key = outcome.value
        self._stats["by_outcome"][outcome_key] = (
            self._stats["by_outcome"].get(outcome_key, 0) + 1
        )
        
        # Notify callbacks
        for callback in self._on_complete:
            try:
                callback(review)
            except Exception:
                pass
        
        return review
    
    def check_expired(self) -> List[HumanReview]:
        """Check for expired reviews."""
        expired = []
        now = datetime.now()
        
        for review in self._reviews.values():
            if review.status in (ReviewStatus.PENDING, ReviewStatus.ASSIGNED, ReviewStatus.IN_PROGRESS):
                if review.deadline < now:
                    review.status = ReviewStatus.EXPIRED
                    expired.append(review)
                    self._stats["pending"] -= 1
                    self._stats["expired"] += 1
        
        return expired
    
    def register_reviewer(
        self,
        reviewer_id: str,
        name: str,
        expertise: List[str],
        capacity: int = 5,
    ) -> None:
        """Register a reviewer."""
        self._reviewers[reviewer_id] = {
            "name": name,
            "expertise": expertise,
            "capacity": capacity,
            "active_reviews": 0,
        }
    
    def get_available_reviewers(
        self,
        expertise: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get available reviewers."""
        available = []
        
        for rid, info in self._reviewers.items():
            if info["active_reviews"] < info["capacity"]:
                if expertise is None or expertise in info["expertise"]:
                    available.append({"id": rid, **info})
        
        return available
    
    def on_complete(self, callback: Callable) -> None:
        """Register callback for completed reviews."""
        self._on_complete.append(callback)
    
    def get_review(self, review_id: str) -> Optional[HumanReview]:
        """Get a review by ID."""
        return self._reviews.get(review_id)
    
    def get_pending_reviews(
        self,
        priority: Optional[ReviewPriority] = None,
    ) -> List[HumanReview]:
        """Get pending reviews."""
        pending = [
            r for r in self._reviews.values()
            if r.status in (ReviewStatus.PENDING, ReviewStatus.ASSIGNED, ReviewStatus.IN_PROGRESS)
        ]
        
        if priority:
            pending = [r for r in pending if r.priority == priority]
        
        return sorted(pending, key=lambda r: r.deadline)
    
    def get_reviewer_reviews(self, reviewer: str) -> List[HumanReview]:
        """Get reviews for a specific reviewer."""
        return [r for r in self._reviews.values() if r.reviewer == reviewer]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get human-in-loop statistics."""
        self.check_expired()  # Update expired count
        
        return {
            **self._stats,
            "reviewers": len(self._reviewers),
            "avg_completion_time": self._calculate_avg_completion_time(),
            "by_priority": {
                p.value: len([
                    r for r in self._reviews.values()
                    if r.priority == p
                ])
                for p in ReviewPriority
            },
        }
    
    def _calculate_avg_completion_time(self) -> Optional[float]:
        """Calculate average completion time in hours."""
        completed = [
            r for r in self._reviews.values()
            if r.status == ReviewStatus.COMPLETED and r.completed
        ]
        
        if not completed:
            return None
        
        total_hours = sum(
            (r.completed - r.requested).total_seconds() / 3600
            for r in completed
        )
        
        return total_hours / len(completed)
