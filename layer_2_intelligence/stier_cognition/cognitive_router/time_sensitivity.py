#!/usr/bin/env python3
"""
CognitiveRouter - Time Sensitivity Analyzer
===========================================

Analyzes latency and time constraint requirements for tasks.

Determines:
- Time sensitivity classification (realtime, near_realtime, batch, async)
- Latency constraints
- Streaming capabilities
- Interactivity requirements
"""

from typing import List, Dict, Any, Optional

from .schemas import (
    CognitiveClass,
    TimeSensitivity,
    TimeConstraints,
)


class TimeSensitivityAnalyzer:
    """
    Time sensitivity and latency analysis engine.
    
    Classifies time constraints and latency requirements.
    """
    
    # Time-sensitive keywords
    REALTIME_KEYWORDS = {
        "immediate", "now", "instantly", "real-time", "live",
        "interactive", "quick", "fast", "asap", "urgent",
    }
    
    ASYNC_KEYWORDS = {
        "batch", "background", "later", "whenever", "eventually",
        "async", "queue", "schedule", "no rush",
    }
    
    def analyze(
        self,
        messages: List[Dict[str, Any]],
        cognitive_class: CognitiveClass,
        max_latency_ms: Optional[float] = None
    ) -> TimeConstraints:
        """
        Analyze time constraints for a request.
        
        Args:
            messages: Message history
            cognitive_class: Cognitive classification
            max_latency_ms: Optional hard latency constraint
            
        Returns:
            Time constraints analysis
        """
        # Extract text content
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        # Classify time sensitivity
        sensitivity = self._classify_time_sensitivity(
            text_content,
            cognitive_class,
            max_latency_ms
        )
        
        # Determine latency targets
        target_latency_ms, max_latency_override = self._determine_latency_targets(
            sensitivity,
            cognitive_class,
            max_latency_ms
        )
        
        # Check interactivity
        is_interactive = sensitivity in [
            TimeSensitivity.REALTIME,
            TimeSensitivity.NEAR_REALTIME,
        ]
        
        # Check streaming support
        is_streaming = self._supports_streaming(text_content, cognitive_class)
        
        # Confidence
        confidence = self._compute_confidence(text_content, max_latency_ms)
        
        return TimeConstraints(
            sensitivity=sensitivity,
            max_latency_ms=max_latency_override,
            deadline=None,  # Could be extracted from text in future
            target_latency_ms=target_latency_ms,
            is_interactive=is_interactive,
            is_streaming=is_streaming,
            confidence=confidence,
        )
    
    def _classify_time_sensitivity(
        self,
        text: str,
        cognitive_class: CognitiveClass,
        max_latency_ms: Optional[float]
    ) -> TimeSensitivity:
        """
        Classify time sensitivity level.
        
        Returns:
            Time sensitivity classification
        """
        # Explicit latency constraint provided
        if max_latency_ms is not None:
            if max_latency_ms < 100:
                return TimeSensitivity.REALTIME
            elif max_latency_ms < 1000:
                return TimeSensitivity.NEAR_REALTIME
            elif max_latency_ms < 10000:
                return TimeSensitivity.BATCH
            else:
                return TimeSensitivity.ASYNC
        
        # Check for time-sensitive keywords
        realtime_count = sum(1 for kw in self.REALTIME_KEYWORDS if kw in text)
        async_count = sum(1 for kw in self.ASYNC_KEYWORDS if kw in text)
        
        if realtime_count >= 1:
            return TimeSensitivity.REALTIME
        
        if async_count >= 1:
            return TimeSensitivity.ASYNC
        
        # Infer from cognitive class
        # Reflex and execution are typically interactive
        if cognitive_class in [CognitiveClass.REFLEX, CognitiveClass.EXECUTION]:
            return TimeSensitivity.NEAR_REALTIME
        
        # Analytical and planning can be batch
        if cognitive_class in [CognitiveClass.ANALYTICAL, CognitiveClass.PLANNING]:
            return TimeSensitivity.BATCH
        
        # Default to near-realtime (conversational)
        return TimeSensitivity.NEAR_REALTIME
    
    def _determine_latency_targets(
        self,
        sensitivity: TimeSensitivity,
        cognitive_class: CognitiveClass,
        max_latency_ms: Optional[float]
    ) -> tuple[float, Optional[float]]:
        """
        Determine target and max latency.
        
        Returns:
            (target_latency_ms, max_latency_ms)
        """
        # Base targets by sensitivity
        base_targets = {
            TimeSensitivity.REALTIME: 100.0,
            TimeSensitivity.NEAR_REALTIME: 1000.0,
            TimeSensitivity.BATCH: 5000.0,
            TimeSensitivity.ASYNC: 30000.0,
        }
        
        target = base_targets.get(sensitivity, 1000.0)
        
        # Max latency is 2x target or explicit constraint
        if max_latency_ms is not None:
            max_lat = max_latency_ms
        else:
            max_lat = target * 2.0
        
        return target, max_lat
    
    def _supports_streaming(
        self,
        text: str,
        cognitive_class: CognitiveClass
    ) -> bool:
        """
        Determine if streaming response is suitable.
        
        Returns:
            True if streaming is appropriate
        """
        # Streaming keywords
        if any(kw in text for kw in ["stream", "progressive", "incremental"]):
            return True
        
        # Creative and generative tasks benefit from streaming
        if cognitive_class in [
            CognitiveClass.CREATIVE,
            CognitiveClass.REASONING,
            CognitiveClass.ANALYTICAL,
        ]:
            return True
        
        # Reflex tasks are too fast for streaming
        if cognitive_class == CognitiveClass.REFLEX:
            return False
        
        # Default: streaming is beneficial
        return True
    
    def _compute_confidence(
        self,
        text: str,
        max_latency_ms: Optional[float]
    ) -> float:
        """
        Compute time sensitivity confidence.
        
        Returns:
            Confidence (0.0 - 1.0)
        """
        # Explicit constraint = high confidence
        if max_latency_ms is not None:
            return 0.95
        
        # Explicit time keywords = high confidence
        time_keyword_count = sum(
            1 for kw in self.REALTIME_KEYWORDS | self.ASYNC_KEYWORDS
            if kw in text
        )
        
        if time_keyword_count >= 2:
            return 0.90
        elif time_keyword_count >= 1:
            return 0.85
        else:
            return 0.75


__all__ = ["TimeSensitivityAnalyzer"]
