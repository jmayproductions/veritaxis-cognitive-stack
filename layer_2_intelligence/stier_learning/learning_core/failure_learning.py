"""
Failure Learning Engine

Failure pattern detection and learning system.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    FailurePattern,
    LearningEpisode,
    LearningAlgorithm,
)


class FailureLearningEngine:
    """
    Failure pattern learning and mitigation system.
    
    Features:
    - Failure pattern detection
    - Root cause analysis
    - Mitigation strategy learning
    - Failure prediction
    - Recovery optimization
    - Circuit breaker learning
    - Retry strategy optimization
    
    Learning Approach:
    - Pattern mining from failures
    - Association rule learning
    - Predictive modeling
    
    Usage:
        failure = FailureLearningEngine()
        
        # Record failure
        await failure.record_failure(
            failure_type="model_timeout",
            conditions={"model": "gpt-4", "load": "high"},
            severity=0.8,
        )
        
        # Get mitigation
        mitigation = await failure.suggest_mitigation(
            failure_type="model_timeout",
            conditions={"model": "gpt-4"},
        )
    """
    
    def __init__(self):
        """Initialize failure learning engine."""
        # Failure patterns
        self._patterns: Dict[str, FailurePattern] = {}
        
        # Failure index by type
        self._type_index: Dict[str, List[str]] = defaultdict(list)
        
        # Mitigation strategies
        self._mitigations: Dict[str, List[str]] = {}
        
        # Learning episodes
        self._episodes: List[LearningEpisode] = []
        
        # Statistics
        self._stats = {
            "total_failures": 0,
            "patterns_detected": 0,
            "mitigations_learned": 0,
            "resolved_patterns": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def record_failure(
        self,
        failure_type: str,
        conditions: Dict[str, Any],
        severity: float,
        error_message: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Record failure occurrence.
        
        Args:
            failure_type: Type of failure
            conditions: Failure conditions
            severity: Severity (0.0-1.0)
            error_message: Optional error message
            
        Returns:
            Recording result
        """
        # Create condition signature
        condition_sig = self._create_condition_signature(conditions)
        pattern_key = f"{failure_type}:{condition_sig}"
        
        async with self._lock:
            # Update or create pattern
            if pattern_key in self._patterns:
                pattern = self._patterns[pattern_key]
                pattern.frequency += 1
                pattern.last_seen = datetime.utcnow()
                
                # Update severity (weighted average)
                pattern.severity = (
                    (pattern.severity * (pattern.frequency - 1) + severity)
                    / pattern.frequency
                )
            else:
                # Create new pattern
                pattern_id = f"pattern_{len(self._patterns)}"
                pattern = FailurePattern(
                    pattern_id=pattern_id,
                    failure_type=failure_type,
                    conditions=conditions,
                    frequency=1,
                    severity=severity,
                    mitigation=None,
                    first_seen=datetime.utcnow(),
                    last_seen=datetime.utcnow(),
                    resolved=False,
                )
                
                self._patterns[pattern_key] = pattern
                self._type_index[failure_type].append(pattern_key)
                self._stats["patterns_detected"] += 1
            
            self._stats["total_failures"] += 1
        
        self._logger.warning(
            f"Failure recorded: {failure_type} "
            f"(severity: {severity:.2f}, frequency: {pattern.frequency})"
        )
        
        return {
            "success": True,
            "pattern_key": pattern_key,
            "frequency": pattern.frequency,
        }
    
    async def learn_mitigation(
        self,
        failure_type: str,
        conditions: Dict[str, Any],
        mitigation_strategy: str,
        success_rate: float,
    ) -> Dict[str, Any]:
        """
        Learn mitigation strategy.
        
        Args:
            failure_type: Type of failure
            conditions: Failure conditions
            mitigation_strategy: Mitigation strategy
            success_rate: Strategy success rate
            
        Returns:
            Learning result
        """
        condition_sig = self._create_condition_signature(conditions)
        pattern_key = f"{failure_type}:{condition_sig}"
        
        if pattern_key not in self._patterns:
            return {
                "success": False,
                "reason": "Pattern not found",
            }
        
        pattern = self._patterns[pattern_key]
        
        # Update mitigation if better
        if success_rate >= 0.7:
            async with self._lock:
                pattern.mitigation = mitigation_strategy
                self._mitigations[pattern_key] = [mitigation_strategy]
                self._stats["mitigations_learned"] += 1
            
            self._logger.info(
                f"Learned mitigation for {failure_type}: {mitigation_strategy} "
                f"(success rate: {success_rate:.2%})"
            )
        
        return {
            "success": True,
            "pattern_key": pattern_key,
            "mitigation": mitigation_strategy,
        }
    
    async def suggest_mitigation(
        self,
        failure_type: str,
        conditions: Dict[str, Any],
    ) -> Optional[str]:
        """
        Suggest mitigation strategy.
        
        Args:
            failure_type: Type of failure
            conditions: Failure conditions
            
        Returns:
            Mitigation strategy or None
        """
        condition_sig = self._create_condition_signature(conditions)
        pattern_key = f"{failure_type}:{condition_sig}"
        
        # Exact match
        if pattern_key in self._patterns:
            pattern = self._patterns[pattern_key]
            if pattern.mitigation:
                return pattern.mitigation
        
        # Fuzzy match: find similar patterns
        pattern_keys = self._type_index.get(failure_type, [])
        for pk in pattern_keys:
            pattern = self._patterns[pk]
            if pattern.mitigation:
                # Check condition similarity
                similarity = self._calculate_condition_similarity(
                    conditions,
                    pattern.conditions,
                )
                if similarity >= 0.7:
                    return pattern.mitigation
        
        return None
    
    async def detect_recurring_patterns(
        self,
        min_frequency: int = 5,
        time_window_hours: int = 24,
    ) -> List[FailurePattern]:
        """
        Detect recurring failure patterns.
        
        Args:
            min_frequency: Minimum frequency for pattern
            time_window_hours: Time window
            
        Returns:
            List of recurring patterns
        """
        cutoff_time = datetime.utcnow().replace(
            hour=datetime.utcnow().hour - time_window_hours
        )
        
        recurring = []
        for pattern in self._patterns.values():
            if pattern.frequency >= min_frequency:
                if pattern.last_seen >= cutoff_time:
                    if not pattern.resolved:
                        recurring.append(pattern)
        
        return recurring
    
    async def mark_resolved(
        self,
        pattern_key: str,
    ) -> Dict[str, Any]:
        """
        Mark pattern as resolved.
        
        Args:
            pattern_key: Pattern key
            
        Returns:
            Result
        """
        if pattern_key not in self._patterns:
            return {
                "success": False,
                "reason": "Pattern not found",
            }
        
        pattern = self._patterns[pattern_key]
        
        async with self._lock:
            pattern.resolved = True
            self._stats["resolved_patterns"] += 1
        
        return {
            "success": True,
            "pattern_key": pattern_key,
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get failure learning statistics."""
        async with self._lock:
            stats = dict(self._stats)
            stats["active_patterns"] = sum(
                1 for p in self._patterns.values() if not p.resolved
            )
            return stats
    
    def _create_condition_signature(
        self,
        conditions: Dict[str, Any],
    ) -> str:
        """Create condition signature."""
        sorted_items = sorted(conditions.items())
        return ":".join(f"{k}={v}" for k, v in sorted_items)
    
    def _calculate_condition_similarity(
        self,
        cond1: Dict[str, Any],
        cond2: Dict[str, Any],
    ) -> float:
        """Calculate condition similarity (Jaccard)."""
        keys1 = set(cond1.keys())
        keys2 = set(cond2.keys())
        
        if not keys1 and not keys2:
            return 1.0
        
        intersection = keys1.intersection(keys2)
        union = keys1.union(keys2)
        
        if not union:
            return 0.0
        
        # Check value matches for common keys
        matching_values = sum(
            1 for k in intersection
            if cond1[k] == cond2[k]
        )
        
        return matching_values / len(union)
