"""
Self-Critique Feedback Collection
=================================

Collect and track feedback on LLM outputs for learning loops.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import json
import hashlib


class FeedbackType(Enum):
    """Types of feedback."""
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    RATING = "rating"  # 1-5 scale
    CORRECTION = "correction"  # User provided correct answer
    FLAG = "flag"  # User flagged as problematic
    SKIP = "skip"  # User skipped/ignored output
    USE = "use"  # User used the output


class FeedbackSource(Enum):
    """Source of feedback."""
    USER = "user"
    SUPERVISOR = "supervisor"
    AUTOMATED = "automated"
    SELF_CRITIQUE = "self_critique"


@dataclass
class FeedbackRecord:
    """A single feedback record."""
    
    feedback_id: str
    timestamp: datetime
    
    # What was evaluated
    output_id: str
    output_hash: str
    
    # The feedback
    feedback_type: FeedbackType
    source: FeedbackSource
    
    # Content
    rating: Optional[int] = None  # 1-5 for RATING type
    correction: Optional[str] = None  # For CORRECTION type
    comment: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    
    # Context
    context_snapshot: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "feedback_id": self.feedback_id,
            "timestamp": self.timestamp.isoformat(),
            "output_id": self.output_id,
            "output_hash": self.output_hash,
            "feedback_type": self.feedback_type.value,
            "source": self.source.value,
            "rating": self.rating,
            "correction": self.correction,
            "comment": self.comment,
            "tags": self.tags,
        }


class FeedbackCollector:
    """
    Collects and manages feedback on LLM outputs.
    
    Provides:
    - Feedback recording
    - Aggregation and statistics
    - Export for learning loops
    
    Example:
        collector = FeedbackCollector()
        
        # Record feedback
        collector.add_feedback(
            output_id="out_123",
            output="LLM response here",
            feedback_type=FeedbackType.THUMBS_UP,
            source=FeedbackSource.USER,
        )
        
        # Get statistics
        stats = collector.get_statistics()
        print(f"Positive rate: {stats['positive_rate']:.2%}")
    """
    
    def __init__(self, max_records: int = 10000):
        """
        Initialize feedback collector.
        
        Args:
            max_records: Maximum records to keep in memory
        """
        self.max_records = max_records
        self._records: List[FeedbackRecord] = []
        self._feedback_count = 0
    
    def add_feedback(
        self,
        output_id: str,
        output: str,
        feedback_type: FeedbackType,
        source: FeedbackSource = FeedbackSource.USER,
        rating: Optional[int] = None,
        correction: Optional[str] = None,
        comment: Optional[str] = None,
        tags: Optional[List[str]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> FeedbackRecord:
        """
        Add a feedback record.
        
        Args:
            output_id: Identifier for the output
            output: The actual output text
            feedback_type: Type of feedback
            source: Source of the feedback
            rating: Rating value (1-5) for RATING type
            correction: Correct answer for CORRECTION type
            comment: Optional comment
            tags: Optional tags
            context: Optional context snapshot
            
        Returns:
            The created FeedbackRecord
        """
        # Validate
        if feedback_type == FeedbackType.RATING:
            if rating is None or not 1 <= rating <= 5:
                raise ValueError("RATING feedback requires rating 1-5")
        
        if feedback_type == FeedbackType.CORRECTION:
            if not correction:
                raise ValueError("CORRECTION feedback requires correction text")
        
        # Generate ID
        self._feedback_count += 1
        timestamp = datetime.now()
        feedback_id = f"fb_{timestamp.strftime('%Y%m%d%H%M%S')}_{self._feedback_count:06d}"
        
        # Hash output
        output_hash = hashlib.sha256(output.encode()).hexdigest()[:16]
        
        # Create record
        record = FeedbackRecord(
            feedback_id=feedback_id,
            timestamp=timestamp,
            output_id=output_id,
            output_hash=output_hash,
            feedback_type=feedback_type,
            source=source,
            rating=rating,
            correction=correction,
            comment=comment,
            tags=tags or [],
            context_snapshot=context or {},
        )
        
        # Store
        self._records.append(record)
        
        # Trim if needed
        if len(self._records) > self.max_records:
            self._records = self._records[-self.max_records:]
        
        return record
    
    def get_feedback_for_output(self, output_id: str) -> List[FeedbackRecord]:
        """Get all feedback for a specific output."""
        return [r for r in self._records if r.output_id == output_id]
    
    def get_recent_feedback(self, count: int = 100) -> List[FeedbackRecord]:
        """Get most recent feedback records."""
        return self._records[-count:]
    
    def get_statistics(
        self,
        since: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Get feedback statistics.
        
        Args:
            since: Only include feedback after this time
            
        Returns:
            Statistics dictionary
        """
        records = self._records
        if since:
            records = [r for r in records if r.timestamp >= since]
        
        if not records:
            return {
                "total_count": 0,
                "positive_rate": 0.0,
                "negative_rate": 0.0,
                "average_rating": 0.0,
                "correction_rate": 0.0,
            }
        
        # Count by type
        type_counts = {}
        for r in records:
            type_counts[r.feedback_type] = type_counts.get(r.feedback_type, 0) + 1
        
        # Calculate rates
        total = len(records)
        positive = type_counts.get(FeedbackType.THUMBS_UP, 0) + type_counts.get(FeedbackType.USE, 0)
        negative = type_counts.get(FeedbackType.THUMBS_DOWN, 0) + type_counts.get(FeedbackType.FLAG, 0)
        corrections = type_counts.get(FeedbackType.CORRECTION, 0)
        
        # Average rating
        ratings = [r.rating for r in records if r.rating is not None]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0.0
        
        return {
            "total_count": total,
            "positive_rate": positive / total if total > 0 else 0.0,
            "negative_rate": negative / total if total > 0 else 0.0,
            "average_rating": avg_rating,
            "correction_rate": corrections / total if total > 0 else 0.0,
            "type_distribution": {t.value: c for t, c in type_counts.items()},
        }
    
    def get_corrections(self) -> List[FeedbackRecord]:
        """Get all correction feedback (for training data)."""
        return [r for r in self._records if r.feedback_type == FeedbackType.CORRECTION]
    
    def get_flagged(self) -> List[FeedbackRecord]:
        """Get all flagged feedback (for review)."""
        return [r for r in self._records if r.feedback_type == FeedbackType.FLAG]
    
    def export_for_learning(self) -> List[Dict[str, Any]]:
        """Export feedback in format suitable for learning loops."""
        return [
            {
                "output_id": r.output_id,
                "output_hash": r.output_hash,
                "feedback_type": r.feedback_type.value,
                "rating": r.rating,
                "correction": r.correction,
                "timestamp": r.timestamp.isoformat(),
                "source": r.source.value,
            }
            for r in self._records
        ]
    
    def to_json(self, indent: int = 2) -> str:
        """Export all records as JSON."""
        return json.dumps(
            [r.to_dict() for r in self._records],
            indent=indent,
        )
    
    def clear(self):
        """Clear all records."""
        self._records.clear()
