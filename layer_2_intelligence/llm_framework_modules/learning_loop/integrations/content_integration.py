"""
Content Generator Integration
==============================

Adapter for content generation systems to use learning loop.

Tracks:
- Was the content useful?
- Was the generator confident?
- Was content wrong/low quality?
- Should content rules update?
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

from ..learning_loop import LearningLoop
from ..feedback_collector import FeedbackType
from ..error_detector import ErrorType

logger = logging.getLogger(__name__)


class ContentIntegration:
    """
    Integration adapter for content generation systems.
    
    Example:
        content_loop = ContentIntegration(learning_loop)
        
        # Generate content
        content_id = "content_123"
        content_loop.generate_content(
            content_id=content_id,
            content="Check out our summer sale!",
            content_type="marketing_email",
            confidence=0.8
        )
        
        # User engaged
        content_loop.record_engagement(
            content_id=content_id,
            engagement_type="click",
            value=1
        )
        
        # Quality feedback
        content_loop.add_quality_feedback(
            content_id=content_id,
            is_high_quality=True,
            rating=4
        )
        
        # Run learning
        content_loop.learn()
    """
    
    def __init__(self, learning_loop: LearningLoop):
        """
        Initialize content integration.
        
        Args:
            learning_loop: LearningLoop instance
        """
        self.loop = learning_loop
        self.content_items: Dict[str, Dict[str, Any]] = {}
        
        logger.info("[OK] Initialized Content Integration")
    
    def generate_content(
        self,
        content_id: str,
        content: str,
        content_type: str,
        confidence: float,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Record generated content.
        
        Args:
            content_id: Unique content ID
            content: The content text
            content_type: Type of content (email, post, article, etc)
            confidence: Generation confidence (0-1)
            metadata: Optional metadata
        """
        self.content_items[content_id] = {
            "content": content,
            "content_type": content_type,
            "confidence": confidence,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
            "engagements": [],
            "total_engagement_value": 0.0
        }
        
        # Evaluate confidence
        self.loop.evaluate_confidence(
            output_id=content_id,
            score=confidence,
            reasoning=f"Generated {content_type}"
        )
        
        # Check for content errors
        errors = self.loop.detect_errors(
            output_id=content_id,
            output=content,
            context={
                "type": content_type,
                "length": len(content)
            }
        )
        
        if errors:
            logger.warning(f"[WARN] Detected {len(errors)} errors in content {content_id}")
        
        logger.debug(f"[OK] Recorded content {content_id} ({content_type})")
    
    def record_engagement(
        self,
        content_id: str,
        engagement_type: str,
        value: float = 1.0
    ) -> None:
        """
        Record user engagement with content.
        
        Args:
            content_id: Content ID
            engagement_type: Type (view, click, share, comment, like, etc)
            value: Engagement value weight
        """
        if content_id not in self.content_items:
            logger.warning(f"[WARN] Unknown content: {content_id}")
            return
        
        self.content_items[content_id]["engagements"].append({
            "type": engagement_type,
            "value": value,
            "timestamp": datetime.now().isoformat()
        })
        
        self.content_items[content_id]["total_engagement_value"] += value
        
        # Positive feedback for engagement
        rating = min(5, int(value * 5))  # Scale to 1-5
        
        self.loop.add_feedback(
            output_id=content_id,
            feedback_type=FeedbackType.USEFUL,
            rating=rating,
            comment=f"User engagement: {engagement_type}"
        )
        
        logger.debug(f"[OK] Recorded {engagement_type} for content {content_id}")
    
    def add_quality_feedback(
        self,
        content_id: str,
        is_high_quality: bool,
        rating: int,
        feedback_text: Optional[str] = None
    ) -> None:
        """
        Add quality feedback for content.
        
        Args:
            content_id: Content ID
            is_high_quality: Whether high quality
            rating: Rating 0-5
            feedback_text: Optional feedback text
        """
        feedback_type = FeedbackType.EXCELLENT if is_high_quality else FeedbackType.POOR
        
        self.loop.add_feedback(
            output_id=content_id,
            feedback_type=feedback_type,
            rating=rating,
            comment=feedback_text
        )
        
        logger.debug(f"[OK] Added quality feedback for {content_id}: quality={is_high_quality}")
    
    def report_quality_issue(
        self,
        content_id: str,
        issue_type: str,
        description: str,
        severity: int = 3
    ) -> None:
        """
        Report quality issue with content.
        
        Args:
            content_id: Content ID
            issue_type: Type of issue (grammar, tone, accuracy, etc)
            description: Issue description
            severity: Severity 1-5
        """
        error_type_map = {
            "grammar": ErrorType.FORMAT_ERROR,
            "tone": ErrorType.BIAS,
            "accuracy": ErrorType.FACTUAL_ERROR,
            "incomplete": ErrorType.INCOMPLETE,
            "repetition": ErrorType.REPETITION,
            "inappropriate": ErrorType.UNSAFE
        }
        
        error_type = error_type_map.get(issue_type.lower(), ErrorType.UNKNOWN)
        
        self.loop.error_detector.add_error(
            output_id=content_id,
            error_type=error_type,
            description=description,
            severity=severity,
            detected_by="quality_review"
        )
        
        logger.warning(f"[WARN] Quality issue reported for {content_id}: {issue_type}")
    
    def get_engagement_rate(self, content_type: Optional[str] = None) -> float:
        """
        Calculate engagement rate.
        
        Args:
            content_type: Optional content type to filter
            
        Returns:
            Engagement rate as percentage
        """
        items = self.content_items.values()
        
        if content_type:
            items = [i for i in items if i["content_type"] == content_type]
        
        if not items:
            return 0.0
        
        engaged = sum(1 for i in items if len(i["engagements"]) > 0)
        return (engaged / len(items)) * 100
    
    def get_average_engagement_value(self, content_type: Optional[str] = None) -> float:
        """
        Calculate average engagement value per content.
        
        Args:
            content_type: Optional content type to filter
            
        Returns:
            Average engagement value
        """
        items = self.content_items.values()
        
        if content_type:
            items = [i for i in items if i["content_type"] == content_type]
        
        if not items:
            return 0.0
        
        total_value = sum(i["total_engagement_value"] for i in items)
        return total_value / len(items)
    
    def get_top_content(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Get top performing content.
        
        Args:
            top_n: Number of top items
            
        Returns:
            List of content performance dictionaries
        """
        content_performance = []
        
        for content_id, item in self.content_items.items():
            perf = {
                "content_id": content_id,
                "content_type": item["content_type"],
                "engagement_value": item["total_engagement_value"],
                "engagement_count": len(item["engagements"]),
                "confidence": item["confidence"]
            }
            content_performance.append(perf)
        
        return sorted(
            content_performance,
            key=lambda x: x["engagement_value"],
            reverse=True
        )[:top_n]
    
    def learn(self, auto_update: bool = True) -> Dict[str, Any]:
        """
        Run learning cycle and return insights.
        
        Args:
            auto_update: Whether to auto-update rules
            
        Returns:
            Learning insights dictionary
        """
        cycle = self.loop.run_cycle(auto_update=auto_update)
        
        insights = {
            "cycle_id": cycle.cycle_id,
            "content_generated": len(self.content_items),
            "engagement_rate": self.get_engagement_rate(),
            "avg_engagement_value": self.get_average_engagement_value(),
            "rules_updated": cycle.rules_updated,
            "timestamp": cycle.end_time
        }
        
        logger.info(
            f"[OK] Content learning cycle completed: "
            f"{insights['content_generated']} items, "
            f"{insights['engagement_rate']:.1f}% engagement"
        )
        
        return insights
    
    def analyze_content_performance_by_type(self) -> Dict[str, Dict[str, Any]]:
        """
        Analyze performance by content type.
        
        Returns:
            Dictionary of performance stats by type
        """
        type_stats: Dict[str, Dict[str, Any]] = {}
        
        for item in self.content_items.values():
            content_type = item["content_type"]
            
            if content_type not in type_stats:
                type_stats[content_type] = {
                    "count": 0,
                    "total_engagement": 0.0,
                    "engaged_count": 0
                }
            
            stats = type_stats[content_type]
            stats["count"] += 1
            stats["total_engagement"] += item["total_engagement_value"]
            
            if len(item["engagements"]) > 0:
                stats["engaged_count"] += 1
        
        # Calculate rates
        for stats in type_stats.values():
            stats["engagement_rate"] = (stats["engaged_count"] / stats["count"]) * 100
            stats["avg_engagement"] = stats["total_engagement"] / stats["count"]
        
        return type_stats
