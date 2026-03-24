"""
Recommender System Integration
================================

Adapter for recommendation systems to use learning loop.

Tracks:
- Was the recommendation useful?
- Was it confident?
- Was it wrong (user didn't engage)?
- Should recommendation rules update?
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

from ..learning_loop import LearningLoop
from ..feedback_collector import FeedbackType
from ..error_detector import ErrorType

logger = logging.getLogger(__name__)


class RecommenderIntegration:
    """
    Integration adapter for recommendation systems.
    
    Example:
        rec_loop = RecommenderIntegration(learning_loop)
        
        # Make recommendation
        rec_id = "rec_123"
        rec_loop.make_recommendation(
            recommendation_id=rec_id,
            item_id="product_456",
            user_id="user_789",
            score=0.85,
            reasoning="Based on past purchases"
        )
        
        # User clicked
        rec_loop.record_click(rec_id)
        
        # User purchased
        rec_loop.record_conversion(rec_id, value=49.99)
        
        # Or user ignored
        rec_loop.record_ignore(rec_id)
        
        # Run learning
        rec_loop.learn()
    """
    
    def __init__(self, learning_loop: LearningLoop):
        """
        Initialize recommender integration.
        
        Args:
            learning_loop: LearningLoop instance
        """
        self.loop = learning_loop
        self.recommendations: Dict[str, Dict[str, Any]] = {}
        
        logger.info("[OK] Initialized Recommender Integration")
    
    def make_recommendation(
        self,
        recommendation_id: str,
        item_id: str,
        user_id: str,
        score: float,
        reasoning: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Record a recommendation.
        
        Args:
            recommendation_id: Unique recommendation ID
            item_id: Recommended item ID
            user_id: User ID
            score: Recommendation confidence (0-1)
            reasoning: Why recommended
            context: Optional context
        """
        self.recommendations[recommendation_id] = {
            "item_id": item_id,
            "user_id": user_id,
            "score": score,
            "reasoning": reasoning,
            "context": context or {},
            "timestamp": datetime.now().isoformat(),
            "clicked": False,
            "converted": False,
            "ignored": False
        }
        
        # Evaluate confidence
        self.loop.evaluate_confidence(
            output_id=recommendation_id,
            score=score,
            reasoning=reasoning or f"Recommended {item_id} to {user_id}"
        )
        
        logger.debug(f"[OK] Recorded recommendation {recommendation_id}: {item_id}")
    
    def record_click(self, recommendation_id: str) -> None:
        """
        Record that user clicked recommendation.
        
        Args:
            recommendation_id: Recommendation ID
        """
        if recommendation_id not in self.recommendations:
            logger.warning(f"[WARN] Unknown recommendation: {recommendation_id}")
            return
        
        self.recommendations[recommendation_id]["clicked"] = True
        
        # Positive feedback
        self.loop.add_feedback(
            output_id=recommendation_id,
            feedback_type=FeedbackType.USEFUL,
            rating=3,
            comment="User clicked"
        )
        
        logger.debug(f"[OK] Recorded click for {recommendation_id}")
    
    def record_conversion(
        self,
        recommendation_id: str,
        value: Optional[float] = None
    ) -> None:
        """
        Record that user converted (purchased, signed up, etc).
        
        Args:
            recommendation_id: Recommendation ID
            value: Optional conversion value
        """
        if recommendation_id not in self.recommendations:
            logger.warning(f"[WARN] Unknown recommendation: {recommendation_id}")
            return
        
        self.recommendations[recommendation_id]["converted"] = True
        self.recommendations[recommendation_id]["conversion_value"] = value
        
        # Very positive feedback
        self.loop.add_feedback(
            output_id=recommendation_id,
            feedback_type=FeedbackType.EXCELLENT,
            rating=5,
            comment=f"User converted (value: {value})"
        )
        
        logger.info(f"[OK] Recorded conversion for {recommendation_id}")
    
    def record_ignore(self, recommendation_id: str) -> None:
        """
        Record that user ignored recommendation.
        
        Args:
            recommendation_id: Recommendation ID
        """
        if recommendation_id not in self.recommendations:
            logger.warning(f"[WARN] Unknown recommendation: {recommendation_id}")
            return
        
        self.recommendations[recommendation_id]["ignored"] = True
        
        # Negative feedback
        self.loop.add_feedback(
            output_id=recommendation_id,
            feedback_type=FeedbackType.NOT_USEFUL,
            rating=1,
            comment="User ignored"
        )
        
        # Mark as error (irrelevant recommendation)
        self.loop.error_detector.add_error(
            output_id=recommendation_id,
            error_type=ErrorType.IRRELEVANT,
            description="User did not engage with recommendation",
            severity=2
        )
        
        logger.debug(f"[OK] Recorded ignore for {recommendation_id}")
    
    def get_click_through_rate(self, user_id: Optional[str] = None) -> float:
        """
        Calculate click-through rate.
        
        Args:
            user_id: Optional user to filter by
            
        Returns:
            CTR as percentage
        """
        recs = self.recommendations.values()
        
        if user_id:
            recs = [r for r in recs if r["user_id"] == user_id]
        
        if not recs:
            return 0.0
        
        clicked = sum(1 for r in recs if r["clicked"])
        return (clicked / len(recs)) * 100
    
    def get_conversion_rate(self, user_id: Optional[str] = None) -> float:
        """
        Calculate conversion rate.
        
        Args:
            user_id: Optional user to filter by
            
        Returns:
            Conversion rate as percentage
        """
        recs = self.recommendations.values()
        
        if user_id:
            recs = [r for r in recs if r["user_id"] == user_id]
        
        if not recs:
            return 0.0
        
        converted = sum(1 for r in recs if r["converted"])
        return (converted / len(recs)) * 100
    
    def get_total_revenue(self, user_id: Optional[str] = None) -> float:
        """
        Calculate total revenue from conversions.
        
        Args:
            user_id: Optional user to filter by
            
        Returns:
            Total revenue
        """
        recs = self.recommendations.values()
        
        if user_id:
            recs = [r for r in recs if r["user_id"] == user_id]
        
        return sum(
            r.get("conversion_value", 0.0)
            for r in recs
            if r["converted"]
        )
    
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
            "recommendations_made": len(self.recommendations),
            "click_through_rate": self.get_click_through_rate(),
            "conversion_rate": self.get_conversion_rate(),
            "total_revenue": self.get_total_revenue(),
            "rules_updated": cycle.rules_updated,
            "timestamp": cycle.end_time
        }
        
        logger.info(
            f"[OK] Recommender learning cycle completed: "
            f"CTR={insights['click_through_rate']:.1f}%, "
            f"CVR={insights['conversion_rate']:.1f}%"
        )
        
        return insights
    
    def get_best_performing_items(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Get best performing recommended items.
        
        Args:
            top_n: Number of top items
            
        Returns:
            List of item performance dictionaries
        """
        item_stats: Dict[str, Dict[str, Any]] = {}
        
        for rec in self.recommendations.values():
            item_id = rec["item_id"]
            
            if item_id not in item_stats:
                item_stats[item_id] = {
                    "item_id": item_id,
                    "recommendations": 0,
                    "clicks": 0,
                    "conversions": 0,
                    "revenue": 0.0
                }
            
            stats = item_stats[item_id]
            stats["recommendations"] += 1
            
            if rec["clicked"]:
                stats["clicks"] += 1
            
            if rec["converted"]:
                stats["conversions"] += 1
                stats["revenue"] += rec.get("conversion_value", 0.0)
        
        # Calculate rates
        for stats in item_stats.values():
            stats["click_rate"] = (stats["clicks"] / stats["recommendations"]) * 100
            stats["conversion_rate"] = (stats["conversions"] / stats["recommendations"]) * 100
        
        # Sort by conversion rate
        sorted_items = sorted(
            item_stats.values(),
            key=lambda x: x["conversion_rate"],
            reverse=True
        )
        
        return sorted_items[:top_n]
