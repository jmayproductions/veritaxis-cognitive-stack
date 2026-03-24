"""
Feedback Engine

Unified feedback ingestion and processing system.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    FeedbackSignal,
    FeedbackType,
    FeedbackSentiment,
)


class FeedbackEngine:
    """
    Unified feedback ingestion and routing engine.
    
    Features:
    - Multi-source feedback ingestion
    - Sentiment analysis
    - Feedback classification
    - Priority scoring
    - Feedback aggregation
    - Real-time processing
    - Batch processing
    - Feedback routing to learning domains
    
    Feedback Sources:
    - User interactions
    - System performance metrics
    - Error signals
    - Governance events
    - Economic signals
    - Agent performance
    - Security events
    
    Usage:
        feedback = FeedbackEngine()
        
        # Ingest feedback
        await feedback.ingest_feedback(
            feedback_type=FeedbackType.USER,
            source="user_123",
            target="response_quality",
            score=0.8,
            content={"rating": 4, "comment": "helpful"},
        )
        
        # Get aggregated feedback
        agg = await feedback.get_aggregated_feedback(
            target="routing",
            time_window_hours=24,
        )
    """
    
    def __init__(self):
        """Initialize feedback engine."""
        # Feedback storage
        self._feedback_signals: Dict[str, FeedbackSignal] = {}
        
        # Target index (what component feedback is about)
        self._target_index: Dict[str, List[str]] = defaultdict(list)
        
        # Type index
        self._type_index: Dict[FeedbackType, List[str]] = defaultdict(list)
        
        # Unprocessed queue
        self._unprocessed_queue: List[str] = []
        
        # Aggregations cache
        self._aggregations_cache: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "total_signals": 0,
            "processed_signals": 0,
            "user_feedback": 0,
            "system_feedback": 0,
            "performance_feedback": 0,
            "error_signals": 0,
            "positive_sentiment": 0,
            "negative_sentiment": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def ingest_feedback(
        self,
        feedback_type: FeedbackType,
        source: str,
        target: str,
        score: float,
        content: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Ingest feedback signal.
        
        Args:
            feedback_type: Type of feedback
            source: Feedback source (user_id, component)
            target: Feedback target (component/aspect)
            score: Feedback score (-1.0 to 1.0)
            content: Feedback content
            context: Optional context
            
        Returns:
            Ingestion result
        """
        # Validate score
        score = max(-1.0, min(1.0, score))
        
        # Determine sentiment
        sentiment = self._score_to_sentiment(score)
        
        # Create signal
        signal_id = f"signal_{len(self._feedback_signals)}"
        signal = FeedbackSignal(
            signal_id=signal_id,
            feedback_type=feedback_type,
            sentiment=sentiment,
            source=source,
            target=target,
            score=score,
            content=content,
            context=context or {},
            timestamp=datetime.utcnow(),
            processed=False,
        )
        
        async with self._lock:
            # Store signal
            self._feedback_signals[signal_id] = signal
            
            # Index
            self._target_index[target].append(signal_id)
            self._type_index[feedback_type].append(signal_id)
            
            # Queue for processing
            self._unprocessed_queue.append(signal_id)
            
            # Update statistics
            self._stats["total_signals"] += 1
            self._stats[f"{feedback_type.value}_feedback"] += 1
            self._stats[f"{sentiment.value}_sentiment"] += 1
            
            # Invalidate cache for target
            if target in self._aggregations_cache:
                del self._aggregations_cache[target]
        
        self._logger.info(
            f"Ingested {feedback_type.value} feedback for {target}: "
            f"score={score:.2f}, sentiment={sentiment.value}"
        )
        
        return {
            "success": True,
            "signal_id": signal_id,
            "sentiment": sentiment.value,
        }
    
    async def process_feedback(
        self,
        signal_id: str,
    ) -> Dict[str, Any]:
        """
        Process feedback signal.
        
        Args:
            signal_id: Signal identifier
            
        Returns:
            Processing result
        """
        if signal_id not in self._feedback_signals:
            return {
                "success": False,
                "reason": "Signal not found",
            }
        
        signal = self._feedback_signals[signal_id]
        
        if signal.processed:
            return {
                "success": False,
                "reason": "Already processed",
            }
        
        async with self._lock:
            signal.processed = True
            
            # Remove from unprocessed queue
            if signal_id in self._unprocessed_queue:
                self._unprocessed_queue.remove(signal_id)
            
            self._stats["processed_signals"] += 1
        
        return {
            "success": True,
            "signal_id": signal_id,
        }
    
    async def get_aggregated_feedback(
        self,
        target: str,
        time_window_hours: Optional[int] = None,
        feedback_types: Optional[List[FeedbackType]] = None,
    ) -> Dict[str, Any]:
        """
        Get aggregated feedback for target.
        
        Args:
            target: Feedback target
            time_window_hours: Time window (None = all time)
            feedback_types: Optional type filter
            
        Returns:
            Aggregated feedback
        """
        # Check cache
        cache_key = f"{target}:{time_window_hours}:{feedback_types}"
        if cache_key in self._aggregations_cache:
            return self._aggregations_cache[cache_key]
        
        # Get signals for target
        signal_ids = self._target_index.get(target, [])
        
        if not signal_ids:
            return {
                "target": target,
                "count": 0,
                "avg_score": 0.0,
                "sentiment_distribution": {},
            }
        
        # Filter signals
        signals = []
        cutoff_time = None
        if time_window_hours:
            cutoff_time = datetime.utcnow()
            cutoff_time = cutoff_time.replace(
                hour=cutoff_time.hour - time_window_hours
            )
        
        for signal_id in signal_ids:
            signal = self._feedback_signals[signal_id]
            
            # Time filter
            if cutoff_time and signal.timestamp < cutoff_time:
                continue
            
            # Type filter
            if feedback_types and signal.feedback_type not in feedback_types:
                continue
            
            signals.append(signal)
        
        if not signals:
            return {
                "target": target,
                "count": 0,
                "avg_score": 0.0,
                "sentiment_distribution": {},
            }
        
        # Aggregate
        avg_score = sum(s.score for s in signals) / len(signals)
        
        sentiment_dist = defaultdict(int)
        for signal in signals:
            sentiment_dist[signal.sentiment.value] += 1
        
        type_dist = defaultdict(int)
        for signal in signals:
            type_dist[signal.feedback_type.value] += 1
        
        aggregation = {
            "target": target,
            "count": len(signals),
            "avg_score": avg_score,
            "min_score": min(s.score for s in signals),
            "max_score": max(s.score for s in signals),
            "sentiment_distribution": dict(sentiment_dist),
            "type_distribution": dict(type_dist),
            "time_window_hours": time_window_hours,
        }
        
        # Cache result
        self._aggregations_cache[cache_key] = aggregation
        
        return aggregation
    
    async def get_unprocessed_feedback(
        self,
        limit: Optional[int] = None,
    ) -> List[FeedbackSignal]:
        """
        Get unprocessed feedback signals.
        
        Args:
            limit: Maximum signals to return
            
        Returns:
            List of unprocessed signals
        """
        signal_ids = self._unprocessed_queue[:limit] if limit else self._unprocessed_queue
        return [self._feedback_signals[sid] for sid in signal_ids]
    
    async def get_feedback_by_type(
        self,
        feedback_type: FeedbackType,
        limit: Optional[int] = None,
    ) -> List[FeedbackSignal]:
        """
        Get feedback by type.
        
        Args:
            feedback_type: Feedback type
            limit: Maximum signals to return
            
        Returns:
            List of signals
        """
        signal_ids = self._type_index.get(feedback_type, [])
        if limit:
            signal_ids = signal_ids[-limit:]
        
        return [self._feedback_signals[sid] for sid in signal_ids]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get feedback statistics."""
        async with self._lock:
            stats = dict(self._stats)
            stats["unprocessed_count"] = len(self._unprocessed_queue)
            stats["cache_size"] = len(self._aggregations_cache)
            
            if stats["total_signals"] > 0:
                stats["processing_rate"] = (
                    stats["processed_signals"] / stats["total_signals"]
                )
            
            return stats
    
    def _score_to_sentiment(self, score: float) -> FeedbackSentiment:
        """Convert score to sentiment."""
        if score >= 0.5:
            return FeedbackSentiment.POSITIVE
        elif score <= -0.5:
            if score <= -0.8:
                return FeedbackSentiment.CRITICAL
            return FeedbackSentiment.NEGATIVE
        else:
            return FeedbackSentiment.NEUTRAL
