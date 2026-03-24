"""
Performance Learning Engine

System performance optimization through learning.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    PerformanceMetric,
    LearningEpisode,
    LearningAlgorithm,
)


class PerformanceLearningEngine:
    """
    Performance optimization learning system.
    
    Features:
    - Performance metric tracking
    - Baseline establishment
    - Improvement detection
    - Anomaly detection
    - Optimization recommendations
    - A/B testing support
    - Performance regression detection
    - Automated tuning
    
    Learning Approach:
    - Statistical learning from performance data
    - Reinforcement learning for parameter tuning
    - Bandit algorithms for configuration selection
    
    Usage:
        performance = PerformanceLearningEngine()
        
        # Record metric
        await performance.record_metric(
            component="router",
            metric_name="success_rate",
            value=0.95,
        )
        
        # Learn optimization
        result = await performance.learn_optimization(
            component="router",
            target_metric="success_rate",
        )
    """
    
    def __init__(self):
        """Initialize performance learning engine."""
        # Performance metrics storage
        self._metrics: Dict[str, List[PerformanceMetric]] = defaultdict(list)
        
        # Baselines
        self._baselines: Dict[str, float] = {}
        
        # Learning episodes
        self._episodes: List[LearningEpisode] = []
        
        # Configuration experiments
        self._experiments: Dict[str, Dict[str, Any]] = {}
        
        # Optimization recommendations
        self._recommendations: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Statistics
        self._stats = {
            "total_metrics": 0,
            "components_tracked": 0,
            "baselines_established": 0,
            "optimizations_found": 0,
            "improvements_detected": 0,
            "regressions_detected": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def record_metric(
        self,
        component: str,
        metric_name: str,
        value: float,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Record performance metric.
        
        Args:
            component: Component name
            metric_name: Metric name
            value: Metric value
            context: Optional context
            
        Returns:
            Recording result
        """
        metric_key = f"{component}:{metric_name}"
        
        # Get baseline
        baseline = self._baselines.get(metric_key)
        
        # Calculate improvement
        improvement = None
        if baseline is not None:
            improvement = (value - baseline) / baseline if baseline != 0 else 0
        
        # Create metric
        metric_id = f"metric_{len(self._metrics[metric_key])}"
        metric = PerformanceMetric(
            metric_id=metric_id,
            component=component,
            metric_name=metric_name,
            value=value,
            baseline=baseline,
            improvement=improvement,
            timestamp=datetime.utcnow(),
            context=context or {},
        )
        
        async with self._lock:
            # Store metric
            self._metrics[metric_key].append(metric)
            
            # Update statistics
            self._stats["total_metrics"] += 1
            
            # Detect improvement/regression
            if improvement is not None:
                if improvement > 0.05:  # 5% improvement
                    self._stats["improvements_detected"] += 1
                elif improvement < -0.05:  # 5% regression
                    self._stats["regressions_detected"] += 1
                    self._logger.warning(
                        f"Performance regression detected: {metric_key} = {value:.3f} "
                        f"(baseline: {baseline:.3f}, {improvement:.1%})"
                    )
        
        return {
            "success": True,
            "metric_id": metric_id,
            "improvement": improvement,
        }
    
    async def establish_baseline(
        self,
        component: str,
        metric_name: str,
        sample_size: int = 100,
    ) -> Dict[str, Any]:
        """
        Establish performance baseline.
        
        Args:
            component: Component name
            metric_name: Metric name
            sample_size: Number of samples for baseline
            
        Returns:
            Baseline result
        """
        metric_key = f"{component}:{metric_name}"
        
        # Get recent metrics
        metrics = self._metrics.get(metric_key, [])
        if len(metrics) < sample_size:
            return {
                "success": False,
                "reason": f"Insufficient data (have {len(metrics)}, need {sample_size})",
            }
        
        # Use recent samples
        recent_metrics = metrics[-sample_size:]
        values = [m.value for m in recent_metrics]
        
        # Calculate baseline (median for robustness)
        values.sort()
        median_idx = len(values) // 2
        baseline = values[median_idx]
        
        async with self._lock:
            self._baselines[metric_key] = baseline
            self._stats["baselines_established"] += 1
        
        self._logger.info(f"Established baseline for {metric_key}: {baseline:.3f}")
        
        return {
            "success": True,
            "metric_key": metric_key,
            "baseline": baseline,
            "sample_size": sample_size,
        }
    
    async def learn_optimization(
        self,
        component: str,
        target_metric: str,
        algorithm: LearningAlgorithm = LearningAlgorithm.BANDIT,
    ) -> Dict[str, Any]:
        """
        Learn performance optimization.
        
        Args:
            component: Component name
            target_metric: Metric to optimize
            algorithm: Learning algorithm
            
        Returns:
            Learning result
        """
        metric_key = f"{component}:{target_metric}"
        
        # Get metrics
        metrics = self._metrics.get(metric_key, [])
        if len(metrics) < 50:
            return {
                "success": False,
                "reason": "Insufficient data for learning",
            }
        
        # Analyze patterns
        recent_metrics = metrics[-100:]
        
        # Simple bandit: find best configuration from context
        config_performance = defaultdict(list)
        for metric in recent_metrics:
            if "config" in metric.context:
                config_key = str(metric.context["config"])
                config_performance[config_key].append(metric.value)
        
        if not config_performance:
            return {
                "success": False,
                "reason": "No configuration data in metrics",
            }
        
        # Find best configuration
        best_config = None
        best_avg = float("-inf")
        
        for config_key, values in config_performance.items():
            avg_value = sum(values) / len(values)
            if avg_value > best_avg:
                best_avg = avg_value
                best_config = config_key
        
        # Create episode
        episode = LearningEpisode(
            episode_id=f"episode_{len(self._episodes)}",
            learning_domain="performance",
            algorithm=algorithm,
            state_before={"metric_key": metric_key},
            actions_taken=[{"select_config": best_config}],
            rewards=[best_avg],
            state_after={"best_config": best_config, "expected_value": best_avg},
            total_reward=best_avg,
            success=True,
            timestamp=datetime.utcnow(),
            duration_ms=0.0,
        )
        
        async with self._lock:
            self._episodes.append(episode)
            
            # Store recommendation
            self._recommendations[metric_key].append({
                "config": best_config,
                "expected_value": best_avg,
                "confidence": len(config_performance[best_config]) / len(recent_metrics),
                "timestamp": datetime.utcnow(),
            })
            
            self._stats["optimizations_found"] += 1
        
        self._logger.info(
            f"Learned optimization for {metric_key}: {best_config} "
            f"(expected: {best_avg:.3f})"
        )
        
        return {
            "success": True,
            "episode_id": episode.episode_id,
            "best_config": best_config,
            "expected_value": best_avg,
        }
    
    async def detect_anomalies(
        self,
        component: str,
        metric_name: str,
        threshold_stds: float = 3.0,
    ) -> List[PerformanceMetric]:
        """
        Detect performance anomalies.
        
        Args:
            component: Component name
            metric_name: Metric name
            threshold_stds: Standard deviations for anomaly
            
        Returns:
            List of anomalous metrics
        """
        metric_key = f"{component}:{metric_name}"
        metrics = self._metrics.get(metric_key, [])
        
        if len(metrics) < 30:
            return []
        
        # Calculate mean and std
        values = [m.value for m in metrics]
        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        std = variance ** 0.5
        
        # Find anomalies
        anomalies = []
        for metric in metrics:
            z_score = abs(metric.value - mean) / std if std > 0 else 0
            if z_score > threshold_stds:
                anomalies.append(metric)
        
        return anomalies
    
    async def get_recommendations(
        self,
        component: str,
        metric_name: str,
    ) -> List[Dict[str, Any]]:
        """
        Get optimization recommendations.
        
        Args:
            component: Component name
            metric_name: Metric name
            
        Returns:
            List of recommendations
        """
        metric_key = f"{component}:{metric_name}"
        return self._recommendations.get(metric_key, [])
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get performance learning statistics."""
        async with self._lock:
            stats = dict(self._stats)
            stats["learning_episodes"] = len(self._episodes)
            return stats
