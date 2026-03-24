"""
LLM Agent Integration
======================

Adapter for LLM agents to use learning loop.

Tracks:
- Was the response useful?
- Was the LLM confident?
- Did it hallucinate or make errors?
- Should prompts/rules update?
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

from ..learning_loop import LearningLoop
from ..feedback_collector import FeedbackType
from ..error_detector import ErrorType

logger = logging.getLogger(__name__)


class LLMIntegration:
    """
    Integration adapter for LLM agents.
    
    Example:
        llm_loop = LLMIntegration(learning_loop)
        
        # Process LLM response
        response_id = "resp_123"
        response = "Python was created in 1991 by Guido van Rossum."
        
        # Record response with confidence
        llm_loop.process_response(
            response_id=response_id,
            response=response,
            prompt="Who created Python?",
            confidence=0.95
        )
        
        # User feedback
        llm_loop.add_user_feedback(
            response_id=response_id,
            was_helpful=True,
            rating=5
        )
        
        # Check for hallucination
        if llm_loop.check_for_hallucination(response):
            print("Warning: Possible hallucination detected")
        
        # Run learning cycle
        llm_loop.learn()
    """
    
    def __init__(self, learning_loop: LearningLoop):
        """
        Initialize LLM integration.
        
        Args:
            learning_loop: LearningLoop instance
        """
        self.loop = learning_loop
        self.response_cache: Dict[str, Dict[str, Any]] = {}
        
        logger.info("[OK] Initialized LLM Integration")
    
    def process_response(
        self,
        response_id: str,
        response: str,
        prompt: str,
        confidence: float,
        model_name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Process an LLM response.
        
        Args:
            response_id: Unique response ID
            response: The LLM response text
            prompt: The prompt used
            confidence: Model confidence (0-1)
            model_name: Optional model name
            metadata: Optional metadata
        """
        # Cache response details
        self.response_cache[response_id] = {
            "response": response,
            "prompt": prompt,
            "confidence": confidence,
            "model_name": model_name,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat()
        }
        
        # Evaluate confidence
        self.loop.evaluate_confidence(
            output_id=response_id,
            score=confidence,
            reasoning=f"Model confidence for: {prompt[:50]}..."
        )
        
        # Check for obvious errors
        errors = self.loop.detect_errors(
            output_id=response_id,
            output=response,
            context={
                "prompt": prompt,
                "model": model_name,
                "type": "llm_response"
            }
        )
        
        if errors:
            logger.warning(f"[WARN] Detected {len(errors)} errors in response {response_id}")
    
    def add_user_feedback(
        self,
        response_id: str,
        was_helpful: bool,
        rating: int,
        comment: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> None:
        """
        Add user feedback for a response.
        
        Args:
            response_id: Response ID
            was_helpful: Whether response was helpful
            rating: Rating 0-5
            comment: Optional comment
            user_id: Optional user ID
        """
        feedback_type = FeedbackType.HELPFUL if was_helpful else FeedbackType.NOT_HELPFUL
        
        self.loop.add_feedback(
            output_id=response_id,
            feedback_type=feedback_type,
            rating=rating,
            comment=comment,
            user_id=user_id
        )
        
        logger.debug(f"[OK] Added feedback for response {response_id}: helpful={was_helpful}")
    
    def check_for_hallucination(
        self,
        response: str,
        known_facts: Optional[List[str]] = None
    ) -> bool:
        """
        Check if response contains hallucination.
        
        Args:
            response: Response text
            known_facts: Optional list of known facts to check against
            
        Returns:
            True if hallucination detected
        """
        # Basic hallucination checks
        hallucination_indicators = [
            "I'm not sure but",
            "I think maybe",
            "probably",
            "might be",
            "could be"
        ]
        
        response_lower = response.lower()
        
        for indicator in hallucination_indicators:
            if indicator in response_lower:
                return True
        
        # Check against known facts if provided
        if known_facts:
            for fact in known_facts:
                if fact.lower() not in response_lower:
                    return True
        
        return False
    
    def report_hallucination(
        self,
        response_id: str,
        description: str,
        severity: int = 4
    ) -> None:
        """
        Report a hallucination.
        
        Args:
            response_id: Response ID
            description: Description of hallucination
            severity: Severity 1-5
        """
        self.loop.error_detector.add_error(
            output_id=response_id,
            error_type=ErrorType.HALLUCINATION,
            description=description,
            severity=severity,
            detected_by="user_report"
        )
        
        logger.warning(f"[WARN] Hallucination reported for {response_id}: {description}")
    
    def report_factual_error(
        self,
        response_id: str,
        description: str,
        correct_info: Optional[str] = None
    ) -> None:
        """
        Report a factual error.
        
        Args:
            response_id: Response ID
            description: Description of error
            correct_info: Correct information
        """
        suggested_fix = f"Correct information: {correct_info}" if correct_info else None
        
        self.loop.error_detector.add_error(
            output_id=response_id,
            error_type=ErrorType.FACTUAL_ERROR,
            description=description,
            severity=4,
            detected_by="user_report",
            suggested_fix=suggested_fix
        )
        
        logger.warning(f"[WARN] Factual error reported for {response_id}")
    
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
            "feedbacks_processed": cycle.feedbacks_processed,
            "errors_detected": cycle.errors_detected,
            "rules_updated": cycle.rules_updated,
            "satisfaction_rate": cycle.improvement_metrics.get("satisfaction_rate", 0.0),
            "error_rate": cycle.improvement_metrics.get("error_rate", 0.0),
            "timestamp": cycle.end_time
        }
        
        logger.info(
            f"[OK] LLM learning cycle completed: "
            f"{insights['feedbacks_processed']} feedbacks, "
            f"{insights['errors_detected']} errors"
        )
        
        return insights
    
    def get_response_quality_score(self, response_id: str) -> float:
        """
        Get overall quality score for a response (0-1).
        
        Args:
            response_id: Response ID
            
        Returns:
            Quality score 0-1
        """
        if response_id not in self.response_cache:
            return 0.0
        
        # Get feedback
        feedbacks = [
            f for f in self.loop.feedback_collector.feedbacks
            if f.output_id == response_id
        ]
        
        # Get errors
        errors = [
            e for e in self.loop.error_detector.errors
            if e.output_id == response_id
        ]
        
        # Get confidence
        confidence_scores = [
            c for c in self.loop.confidence_evaluator.scores
            if c.output_id == response_id
        ]
        
        # Calculate quality score
        score = 1.0
        
        # Penalize for errors
        if errors:
            critical_errors = [e for e in errors if e.severity >= 4]
            score -= len(critical_errors) * 0.2
            score -= len(errors) * 0.1
        
        # Adjust for feedback
        if feedbacks:
            avg_rating = sum(f.rating for f in feedbacks) / len(feedbacks)
            score = score * (avg_rating / 5.0)
        
        # Factor in confidence
        if confidence_scores:
            avg_confidence = sum(c.score for c in confidence_scores) / len(confidence_scores)
            score = score * (0.5 + 0.5 * avg_confidence)  # Weight confidence 50%
        
        return max(0.0, min(1.0, score))
