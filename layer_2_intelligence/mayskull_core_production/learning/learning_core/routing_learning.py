"""
Routing Learning Engine

Adaptive routing optimization through learning.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    RoutingPattern,
    LearningEpisode,
    LearningAlgorithm,
)


class RoutingLearningEngine:
    """
    Routing optimization learning system.
    
    Features:
    - Routing pattern learning
    - Model selection optimization
    - Cost-performance optimization
    - Latency optimization
    - Success rate improvement
    - Context-aware routing
    - Multi-armed bandit optimization
    - Exploration-exploitation balance
    
    Learning Approach:
    - Contextual bandits for model selection
    - Reinforcement learning for routing strategies
    - Pattern mining from successful routes
    
    Usage:
        routing = RoutingLearningEngine()
        
        # Record routing outcome
        await routing.record_routing(
            input_features={"task": "classification", "size": "large"},
            model_selected="gpt-4",
            success=True,
            cost=0.05,
            latency_ms=500,
        )
        
        # Get routing recommendation
        rec = await routing.recommend_model(
            input_features={"task": "classification", "size": "large"},
        )
    """
    
    def __init__(self, exploration_rate: float = 0.1):
        """
        Initialize routing learning engine.
        
        Args:
            exploration_rate: Epsilon for exploration-exploitation
        """
        self.exploration_rate = exploration_rate
        
        # Routing patterns
        self._patterns: Dict[str, RoutingPattern] = {}
        
        # Pattern index by features
        self._feature_index: Dict[str, List[str]] = defaultdict(list)
        
        # Model performance tracking
        self._model_stats: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {
                "total_uses": 0,
                "successes": 0,
                "total_cost": 0.0,
                "total_latency_ms": 0.0,
            }
        )
        
        # Learning episodes
        self._episodes: List[LearningEpisode] = []
        
        # Statistics
        self._stats = {
            "total_routes": 0,
            "patterns_learned": 0,
            "successful_routes": 0,
            "explorations": 0,
            "exploitations": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def record_routing(
        self,
        input_features: Dict[str, Any],
        model_selected: str,
        success: bool,
        cost: float,
        latency_ms: float,
    ) -> Dict[str, Any]:
        """
        Record routing outcome.
        
        Args:
            input_features: Input features
            model_selected: Model that was selected
            success: Whether routing was successful
            cost: Routing cost
            latency_ms: Latency in milliseconds
            
        Returns:
            Recording result
        """
        # Create feature signature
        feature_sig = self._create_feature_signature(input_features)
        pattern_key = f"{feature_sig}:{model_selected}"
        
        async with self._lock:
            # Update model stats
            stats = self._model_stats[model_selected]
            stats["total_uses"] += 1
            if success:
                stats["successes"] += 1
            stats["total_cost"] += cost
            stats["total_latency_ms"] += latency_ms
            
            # Update or create pattern
            if pattern_key in self._patterns:
                pattern = self._patterns[pattern_key]
                
                # Update running averages
                old_count = pattern.usage_count
                new_count = old_count + 1
                
                pattern.success_rate = (
                    (pattern.success_rate * old_count + (1.0 if success else 0.0))
                    / new_count
                )
                pattern.avg_cost = (
                    (pattern.avg_cost * old_count + cost)
                    / new_count
                )
                pattern.avg_latency_ms = (
                    (pattern.avg_latency_ms * old_count + latency_ms)
                    / new_count
                )
                pattern.usage_count = new_count
                pattern.last_used = datetime.utcnow()
                
                # Update confidence (based on sample size)
                pattern.confidence = min(1.0, new_count / 100.0)
            else:
                # Create new pattern
                pattern_id = f"pattern_{len(self._patterns)}"
                pattern = RoutingPattern(
                    pattern_id=pattern_id,
                    input_features=input_features,
                    model_selection=model_selected,
                    success_rate=1.0 if success else 0.0,
                    avg_cost=cost,
                    avg_latency_ms=latency_ms,
                    confidence=0.01,  # Low confidence initially
                    usage_count=1,
                    last_used=datetime.utcnow(),
                )
                
                self._patterns[pattern_key] = pattern
                self._feature_index[feature_sig].append(pattern_key)
                self._stats["patterns_learned"] += 1
            
            # Update statistics
            self._stats["total_routes"] += 1
            if success:
                self._stats["successful_routes"] += 1
        
        return {
            "success": True,
            "pattern_key": pattern_key,
        }
    
    async def recommend_model(
        self,
        input_features: Dict[str, Any],
        optimize_for: str = "success_rate",  # success_rate, cost, latency
    ) -> Dict[str, Any]:
        """
        Recommend model based on learned patterns.
        
        Args:
            input_features: Input features
            optimize_for: Optimization target
            
        Returns:
            Model recommendation
        """
        feature_sig = self._create_feature_signature(input_features)
        
        # Get matching patterns
        pattern_keys = self._feature_index.get(feature_sig, [])
        
        if not pattern_keys:
            # No learned patterns - return exploration recommendation
            async with self._lock:
                self._stats["explorations"] += 1
            
            return {
                "model": "gpt-3.5-turbo",  # Default fallback
                "reason": "exploration",
                "confidence": 0.0,
            }
        
        # Epsilon-greedy: explore vs exploit
        import random
        if random.random() < self.exploration_rate:
            # Explore: select random model
            pattern = self._patterns[random.choice(pattern_keys)]
            
            async with self._lock:
                self._stats["explorations"] += 1
            
            return {
                "model": pattern.model_selection,
                "reason": "exploration",
                "confidence": pattern.confidence,
            }
        
        # Exploit: select best model based on optimization target
        patterns = [self._patterns[pk] for pk in pattern_keys]
        
        # Filter by confidence threshold
        confident_patterns = [p for p in patterns if p.confidence >= 0.3]
        if not confident_patterns:
            confident_patterns = patterns
        
        # Select best pattern
        if optimize_for == "success_rate":
            best_pattern = max(confident_patterns, key=lambda p: p.success_rate)
        elif optimize_for == "cost":
            best_pattern = min(confident_patterns, key=lambda p: p.avg_cost)
        elif optimize_for == "latency":
            best_pattern = min(confident_patterns, key=lambda p: p.avg_latency_ms)
        else:
            # Multi-objective: balance all
            best_pattern = max(
                confident_patterns,
                key=lambda p: p.success_rate - (p.avg_cost * 10) - (p.avg_latency_ms / 1000)
            )
        
        async with self._lock:
            self._stats["exploitations"] += 1
        
        return {
            "model": best_pattern.model_selection,
            "reason": "exploitation",
            "confidence": best_pattern.confidence,
            "expected_success_rate": best_pattern.success_rate,
            "expected_cost": best_pattern.avg_cost,
            "expected_latency_ms": best_pattern.avg_latency_ms,
        }
    
    async def learn_routing_strategy(
        self,
        time_window_hours: int = 24,
    ) -> Dict[str, Any]:
        """
        Learn overall routing strategy.
        
        Args:
            time_window_hours: Time window for learning
            
        Returns:
            Learning result
        """
        # Analyze patterns
        patterns = list(self._patterns.values())
        
        if not patterns:
            return {
                "success": False,
                "reason": "No patterns to learn from",
            }
        
        # Find best patterns per feature set
        feature_best: Dict[str, RoutingPattern] = {}
        
        for pattern in patterns:
            if pattern.usage_count < 10:
                continue
            
            feature_sig = self._create_feature_signature(pattern.input_features)
            
            if feature_sig not in feature_best:
                feature_best[feature_sig] = pattern
            else:
                current_best = feature_best[feature_sig]
                # Compare quality score
                pattern_score = pattern.success_rate - (pattern.avg_cost * 5)
                current_score = current_best.success_rate - (current_best.avg_cost * 5)
                
                if pattern_score > current_score:
                    feature_best[feature_sig] = pattern
        
        # Create episode
        episode = LearningEpisode(
            episode_id=f"episode_{len(self._episodes)}",
            learning_domain="routing",
            algorithm=LearningAlgorithm.BANDIT,
            state_before={"patterns": len(patterns)},
            actions_taken=[{"optimize_routing": True}],
            rewards=[len(feature_best)],
            state_after={"best_patterns": len(feature_best)},
            total_reward=len(feature_best),
            success=True,
            timestamp=datetime.utcnow(),
            duration_ms=0.0,
        )
        
        async with self._lock:
            self._episodes.append(episode)
        
        return {
            "success": True,
            "episode_id": episode.episode_id,
            "best_patterns_found": len(feature_best),
            "total_patterns": len(patterns),
        }
    
    async def get_model_performance(
        self,
        model_id: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Get learned model performance.
        
        Args:
            model_id: Model identifier
            
        Returns:
            Performance statistics
        """
        stats = self._model_stats.get(model_id)
        if not stats:
            return None
        
        success_rate = (
            stats["successes"] / stats["total_uses"]
            if stats["total_uses"] > 0 else 0.0
        )
        avg_cost = (
            stats["total_cost"] / stats["total_uses"]
            if stats["total_uses"] > 0 else 0.0
        )
        avg_latency = (
            stats["total_latency_ms"] / stats["total_uses"]
            if stats["total_uses"] > 0 else 0.0
        )
        
        return {
            "model_id": model_id,
            "total_uses": stats["total_uses"],
            "success_rate": success_rate,
            "avg_cost": avg_cost,
            "avg_latency_ms": avg_latency,
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get routing learning statistics."""
        async with self._lock:
            stats = dict(self._stats)
            
            if stats["total_routes"] > 0:
                stats["success_rate"] = (
                    stats["successful_routes"] / stats["total_routes"]
                )
                stats["exploration_rate"] = (
                    stats["explorations"] / stats["total_routes"]
                )
            
            return stats
    
    def _create_feature_signature(
        self,
        features: Dict[str, Any],
    ) -> str:
        """Create feature signature for pattern matching."""
        # Sort keys for consistency
        sorted_items = sorted(features.items())
        return ":".join(f"{k}={v}" for k, v in sorted_items)
