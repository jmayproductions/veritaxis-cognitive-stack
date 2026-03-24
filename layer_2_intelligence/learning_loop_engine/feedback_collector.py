"""
Feedback Collector Module
==========================

Collects and aggregates user feedback on system outputs.

Tracks:
- Was the output useful?
- User ratings and comments
- Success/failure patterns
- Feedback trends over time
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class FeedbackType(str, Enum):
    """Types of feedback."""
    USEFUL = "useful"
    NOT_USEFUL = "not_useful"
    PARTIALLY_USEFUL = "partially_useful"
    EXCELLENT = "excellent"
    POOR = "poor"
    INCORRECT = "incorrect"
    CORRECT = "correct"
    HELPFUL = "helpful"
    NOT_HELPFUL = "not_helpful"


@dataclass
class Feedback:
    """
    Single feedback entry.
    
    Attributes:
        output_id: ID of the output being evaluated
        feedback_type: Type of feedback
        rating: Numerical rating (0-5 scale)
        comment: Optional text comment
        timestamp: When feedback was given
        user_id: ID of user providing feedback
        context: Additional context metadata
    """
    output_id: str
    feedback_type: FeedbackType
    rating: float  # 0-5 scale
    comment: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    user_id: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "output_id": self.output_id,
            "feedback_type": self.feedback_type.value,
            "rating": self.rating,
            "comment": self.comment,
            "timestamp": self.timestamp,
            "user_id": self.user_id,
            "context": self.context
        }


@dataclass
class FeedbackMetrics:
    """
    Aggregated feedback metrics.
    
    Attributes:
        total_feedback: Total feedback count
        average_rating: Average rating across all feedback
        useful_count: Count of useful feedback
        not_useful_count: Count of not useful feedback
        excellent_count: Count of excellent feedback
        poor_count: Count of poor feedback
        satisfaction_rate: Percentage of positive feedback
    """
    total_feedback: int = 0
    average_rating: float = 0.0
    useful_count: int = 0
    not_useful_count: int = 0
    excellent_count: int = 0
    poor_count: int = 0
    satisfaction_rate: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "total_feedback": self.total_feedback,
            "average_rating": self.average_rating,
            "useful_count": self.useful_count,
            "not_useful_count": self.not_useful_count,
            "excellent_count": self.excellent_count,
            "poor_count": self.poor_count,
            "satisfaction_rate": self.satisfaction_rate
        }


class FeedbackCollector:
    """
    Collects and analyzes user feedback.
    
    Example:
        collector = FeedbackCollector()
        
        # Collect feedback
        collector.add_feedback(
            output_id="output_123",
            feedback_type=FeedbackType.USEFUL,
            rating=4.5,
            comment="Very helpful response"
        )
        
        # Get metrics
        metrics = collector.get_metrics()
        print(f"Average rating: {metrics.average_rating}")
        print(f"Satisfaction: {metrics.satisfaction_rate}%")
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize feedback collector.
        
        Args:
            storage_path: Optional path to store feedback data
        """
        self.feedbacks: List[Feedback] = []
        self.storage_path = Path(storage_path) if storage_path else None
        
        # Load existing feedback if storage path provided
        if self.storage_path and self.storage_path.exists():
            self.load()
        
        logger.info("[OK] Initialized FeedbackCollector")
    
    def add_feedback(
        self,
        output_id: str,
        feedback_type: FeedbackType,
        rating: float,
        comment: Optional[str] = None,
        user_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Feedback:
        """
        Add feedback for an output.
        
        Args:
            output_id: ID of the output
            feedback_type: Type of feedback
            rating: Rating (0-5)
            comment: Optional comment
            user_id: User providing feedback
            context: Additional context
            
        Returns:
            Created Feedback object
            
        Example:
            feedback = collector.add_feedback(
                output_id="out_123",
                feedback_type=FeedbackType.USEFUL,
                rating=4.0,
                comment="Good answer"
            )
        """
        # Validate rating
        if not 0 <= rating <= 5:
            raise ValueError(f"Rating must be between 0 and 5, got {rating}")
        
        feedback = Feedback(
            output_id=output_id,
            feedback_type=feedback_type,
            rating=rating,
            comment=comment,
            user_id=user_id,
            context=context or {}
        )
        
        self.feedbacks.append(feedback)
        logger.debug(f"[OK] Added feedback for output {output_id}: {feedback_type.value}")
        
        # Auto-save if storage path set
        if self.storage_path:
            self.save()
        
        return feedback
    
    def get_feedback_for_output(self, output_id: str) -> List[Feedback]:
        """Get all feedback for specific output."""
        return [f for f in self.feedbacks if f.output_id == output_id]
    
    def get_metrics(self, output_id: Optional[str] = None) -> FeedbackMetrics:
        """
        Calculate feedback metrics.
        
        Args:
            output_id: Optional filter by output ID
            
        Returns:
            Aggregated metrics
            
        Example:
            # All feedback
            metrics = collector.get_metrics()
            
            # Specific output
            metrics = collector.get_metrics(output_id="out_123")
        """
        feedbacks = self.feedbacks if output_id is None else self.get_feedback_for_output(output_id)
        
        if not feedbacks:
            return FeedbackMetrics()
        
        total = len(feedbacks)
        average_rating = sum(f.rating for f in feedbacks) / total
        
        # Count by type
        useful = sum(1 for f in feedbacks if f.feedback_type in [FeedbackType.USEFUL, FeedbackType.HELPFUL, FeedbackType.EXCELLENT])
        not_useful = sum(1 for f in feedbacks if f.feedback_type in [FeedbackType.NOT_USEFUL, FeedbackType.NOT_HELPFUL, FeedbackType.POOR])
        excellent = sum(1 for f in feedbacks if f.feedback_type == FeedbackType.EXCELLENT)
        poor = sum(1 for f in feedbacks if f.feedback_type == FeedbackType.POOR)
        
        # Calculate satisfaction rate (% of positive feedback)
        positive = sum(1 for f in feedbacks if f.rating >= 3.5)
        satisfaction_rate = (positive / total) * 100 if total > 0 else 0
        
        return FeedbackMetrics(
            total_feedback=total,
            average_rating=round(average_rating, 2),
            useful_count=useful,
            not_useful_count=not_useful,
            excellent_count=excellent,
            poor_count=poor,
            satisfaction_rate=round(satisfaction_rate, 1)
        )
    
    def get_feedback_trends(self, days: int = 7) -> Dict[str, List[float]]:
        """
        Get feedback trends over time.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with daily metrics
            
        Example:
            trends = collector.get_feedback_trends(days=7)
            for day, ratings in trends.items():
                print(f"{day}: avg {sum(ratings)/len(ratings):.2f}")
        """
        from datetime import datetime, timedelta
        
        trends: Dict[str, List[float]] = {}
        
        for feedback in self.feedbacks:
            date = datetime.fromisoformat(feedback.timestamp).date()
            date_str = date.isoformat()
            
            if date_str not in trends:
                trends[date_str] = []
            
            trends[date_str].append(feedback.rating)
        
        return trends
    
    def get_low_rated_outputs(self, threshold: float = 2.0) -> List[str]:
        """
        Get outputs with low average ratings.
        
        Args:
            threshold: Rating threshold (outputs below this)
            
        Returns:
            List of output IDs
            
        Example:
            bad_outputs = collector.get_low_rated_outputs(threshold=2.5)
            print(f"Found {len(bad_outputs)} low-rated outputs")
        """
        output_ratings: Dict[str, List[float]] = {}
        
        for feedback in self.feedbacks:
            if feedback.output_id not in output_ratings:
                output_ratings[feedback.output_id] = []
            output_ratings[feedback.output_id].append(feedback.rating)
        
        low_rated = []
        for output_id, ratings in output_ratings.items():
            avg_rating = sum(ratings) / len(ratings)
            if avg_rating < threshold:
                low_rated.append(output_id)
        
        return low_rated
    
    def save(self, filepath: Optional[str] = None) -> None:
        """Save feedback to JSON file."""
        path = Path(filepath) if filepath else self.storage_path
        
        if not path:
            raise ValueError("No storage path specified")
        
        path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "feedbacks": [f.to_dict() for f in self.feedbacks],
            "saved_at": datetime.now().isoformat()
        }
        
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"[OK] Saved {len(self.feedbacks)} feedback entries to {path}")
    
    def load(self, filepath: Optional[str] = None) -> None:
        """Load feedback from JSON file."""
        path = Path(filepath) if filepath else self.storage_path
        
        if not path or not path.exists():
            logger.warning(f"[WARN] Feedback file not found: {path}")
            return
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        self.feedbacks = [
            Feedback(
                output_id=f["output_id"],
                feedback_type=FeedbackType(f["feedback_type"]),
                rating=f["rating"],
                comment=f.get("comment"),
                timestamp=f["timestamp"],
                user_id=f.get("user_id"),
                context=f.get("context", {})
            )
            for f in data.get("feedbacks", [])
        ]
        
        logger.info(f"[OK] Loaded {len(self.feedbacks)} feedback entries from {path}")
