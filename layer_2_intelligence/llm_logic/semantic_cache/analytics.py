"""
Cache Analytics and Performance Monitoring

Provides detailed analytics and optimization suggestions for semantic cache:
- Performance metrics tracking
- Hit rate analysis
- Cost savings calculation
- Optimization recommendations
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import statistics


class MetricType(Enum):
    """Types of cache metrics"""
    HIT_RATE = "hit_rate"
    MISS_RATE = "miss_rate"
    AVG_LOOKUP_TIME = "avg_lookup_time"
    TIME_SAVED = "time_saved"
    TOKENS_SAVED = "tokens_saved"
    COST_SAVED = "cost_saved"
    CACHE_SIZE = "cache_size"


@dataclass
class CacheMetrics:
    """Detailed cache performance metrics"""
    # Hit/Miss metrics
    total_queries: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    hit_rate: float = 0.0
    miss_rate: float = 0.0
    
    # Performance metrics
    avg_lookup_time_ms: float = 0.0
    min_lookup_time_ms: float = 0.0
    max_lookup_time_ms: float = 0.0
    p50_lookup_time_ms: float = 0.0
    p95_lookup_time_ms: float = 0.0
    p99_lookup_time_ms: float = 0.0
    
    # Savings metrics
    total_time_saved_ms: float = 0.0
    total_tokens_saved: int = 0
    estimated_cost_saved_usd: float = 0.0
    
    # Cache health
    cache_size: int = 0
    max_cache_size: int = 0
    cache_utilization: float = 0.0
    
    # Eviction metrics
    total_evictions: int = 0
    expired_evictions: int = 0
    size_evictions: int = 0
    
    # Similarity metrics
    avg_hit_similarity: float = 0.0
    min_hit_similarity: float = 0.0
    max_hit_similarity: float = 0.0
    
    # Temporal metrics
    measurement_start: datetime = field(default_factory=datetime.now)
    measurement_end: datetime = field(default_factory=datetime.now)
    duration_seconds: float = 0.0


@dataclass
class PerformanceReport:
    """Comprehensive performance report"""
    metrics: CacheMetrics
    recommendations: List['OptimizationSuggestion']
    summary: str
    generated_at: datetime = field(default_factory=datetime.now)


@dataclass
class OptimizationSuggestion:
    """Suggestion for cache optimization"""
    category: str  # 'threshold', 'size', 'ttl', 'backend'
    priority: str  # 'high', 'medium', 'low'
    title: str
    description: str
    current_value: Any
    suggested_value: Any
    expected_improvement: str


class CacheAnalytics:
    """
    Analytics engine for semantic cache.
    
    Tracks detailed metrics and provides optimization recommendations.
    """
    
    def __init__(self):
        """Initialize analytics engine"""
        self.query_logs: List[Dict[str, Any]] = []
        self.hit_logs: List[Dict[str, Any]] = []
        self.miss_logs: List[Dict[str, Any]] = []
        self.start_time = datetime.now()
    
    def log_query(
        self,
        query: str,
        hit: bool,
        lookup_time_ms: float,
        similarity: float = 0.0,
        time_saved_ms: float = 0.0,
        tokens_saved: int = 0
    ):
        """
        Log a cache query.
        
        Args:
            query: Query string
            hit: Whether it was a cache hit
            lookup_time_ms: Lookup time in milliseconds
            similarity: Similarity score for hits
            time_saved_ms: Time saved by cache hit
            tokens_saved: Tokens saved by cache hit
        """
        log_entry = {
            'timestamp': datetime.now(),
            'query': query,
            'hit': hit,
            'lookup_time_ms': lookup_time_ms,
            'similarity': similarity,
            'time_saved_ms': time_saved_ms,
            'tokens_saved': tokens_saved,
        }
        
        self.query_logs.append(log_entry)
        
        if hit:
            self.hit_logs.append(log_entry)
        else:
            self.miss_logs.append(log_entry)
    
    def calculate_metrics(
        self,
        cache_size: int,
        max_cache_size: int,
        eviction_stats: Optional[Dict[str, int]] = None,
        cost_per_1k_tokens: float = 0.002  # Default: $0.002 per 1k tokens
    ) -> CacheMetrics:
        """
        Calculate comprehensive metrics.
        
        Args:
            cache_size: Current cache size
            max_cache_size: Maximum cache size
            eviction_stats: Eviction statistics
            cost_per_1k_tokens: Cost per 1000 tokens (for savings calculation)
            
        Returns:
            Detailed metrics
        """
        metrics = CacheMetrics()
        
        if not self.query_logs:
            return metrics
        
        # Hit/Miss metrics
        metrics.total_queries = len(self.query_logs)
        metrics.cache_hits = len(self.hit_logs)
        metrics.cache_misses = len(self.miss_logs)
        metrics.hit_rate = metrics.cache_hits / metrics.total_queries if metrics.total_queries > 0 else 0.0
        metrics.miss_rate = 1.0 - metrics.hit_rate
        
        # Lookup time metrics
        lookup_times = [log['lookup_time_ms'] for log in self.query_logs]
        if lookup_times:
            metrics.avg_lookup_time_ms = statistics.mean(lookup_times)
            metrics.min_lookup_time_ms = min(lookup_times)
            metrics.max_lookup_time_ms = max(lookup_times)
            
            sorted_times = sorted(lookup_times)
            n = len(sorted_times)
            metrics.p50_lookup_time_ms = sorted_times[n // 2]
            metrics.p95_lookup_time_ms = sorted_times[int(n * 0.95)]
            metrics.p99_lookup_time_ms = sorted_times[int(n * 0.99)]
        
        # Savings metrics
        metrics.total_time_saved_ms = sum(log['time_saved_ms'] for log in self.hit_logs)
        metrics.total_tokens_saved = sum(log['tokens_saved'] for log in self.hit_logs)
        metrics.estimated_cost_saved_usd = (metrics.total_tokens_saved / 1000) * cost_per_1k_tokens
        
        # Cache health
        metrics.cache_size = cache_size
        metrics.max_cache_size = max_cache_size
        metrics.cache_utilization = cache_size / max_cache_size if max_cache_size > 0 else 0.0
        
        # Eviction metrics
        if eviction_stats:
            metrics.total_evictions = eviction_stats.get('total', 0)
            metrics.expired_evictions = eviction_stats.get('expired', 0)
            metrics.size_evictions = eviction_stats.get('size', 0)
        
        # Similarity metrics
        if self.hit_logs:
            similarities = [log['similarity'] for log in self.hit_logs]
            metrics.avg_hit_similarity = statistics.mean(similarities)
            metrics.min_hit_similarity = min(similarities)
            metrics.max_hit_similarity = max(similarities)
        
        # Temporal metrics
        metrics.measurement_start = self.start_time
        metrics.measurement_end = datetime.now()
        metrics.duration_seconds = (metrics.measurement_end - metrics.measurement_start).total_seconds()
        
        return metrics
    
    def generate_recommendations(
        self,
        metrics: CacheMetrics,
        current_threshold: float,
        current_ttl: int
    ) -> List[OptimizationSuggestion]:
        """
        Generate optimization recommendations.
        
        Args:
            metrics: Current metrics
            current_threshold: Current similarity threshold
            current_ttl: Current TTL in seconds
            
        Returns:
            List of optimization suggestions
        """
        recommendations = []
        
        # 1. Similarity threshold optimization
        if metrics.hit_rate < 0.3 and metrics.avg_hit_similarity > 0.9:
            # Low hit rate but high similarity - threshold too strict
            recommendations.append(OptimizationSuggestion(
                category='threshold',
                priority='high',
                title='Lower similarity threshold',
                description='Hit rate is low but matches have high similarity. Lowering threshold could increase hit rate.',
                current_value=current_threshold,
                suggested_value=max(0.75, current_threshold - 0.05),
                expected_improvement='15-25% increase in hit rate'
            ))
        elif metrics.hit_rate > 0.7 and metrics.avg_hit_similarity < 0.88:
            # High hit rate but low similarity - threshold too loose
            recommendations.append(OptimizationSuggestion(
                category='threshold',
                priority='medium',
                title='Raise similarity threshold',
                description='Hit rate is high but similarity is low. Consider raising threshold for better quality.',
                current_value=current_threshold,
                suggested_value=min(0.95, current_threshold + 0.03),
                expected_improvement='Better response quality, slight hit rate decrease'
            ))
        
        # 2. Cache size optimization
        if metrics.cache_utilization > 0.9:
            # Cache nearly full
            recommendations.append(OptimizationSuggestion(
                category='size',
                priority='high',
                title='Increase cache size',
                description='Cache is nearly full. Increasing size could improve hit rate.',
                current_value=metrics.max_cache_size,
                suggested_value=int(metrics.max_cache_size * 1.5),
                expected_improvement='5-15% increase in hit rate'
            ))
        elif metrics.cache_utilization < 0.3:
            # Cache underutilized
            recommendations.append(OptimizationSuggestion(
                category='size',
                priority='low',
                title='Consider reducing cache size',
                description='Cache is underutilized. Could reduce size to save memory.',
                current_value=metrics.max_cache_size,
                suggested_value=int(metrics.max_cache_size * 0.7),
                expected_improvement='Memory savings with no impact'
            ))
        
        # 3. TTL optimization
        if metrics.expired_evictions > metrics.size_evictions * 2:
            # Many entries expiring before size limit
            recommendations.append(OptimizationSuggestion(
                category='ttl',
                priority='medium',
                title='Increase TTL',
                description='Many entries expiring before cache fills. Longer TTL could improve hit rate.',
                current_value=current_ttl,
                suggested_value=int(current_ttl * 1.5),
                expected_improvement='10-20% increase in hit rate'
            ))
        
        # 4. Lookup time optimization
        if metrics.avg_lookup_time_ms > 10:
            # Slow lookups
            recommendations.append(OptimizationSuggestion(
                category='backend',
                priority='medium',
                title='Optimize backend',
                description='Cache lookups are slow. Consider using faster backend (memory or Redis).',
                current_value='current backend',
                suggested_value='memory or Redis',
                expected_improvement='50-90% faster lookups'
            ))
        
        # 5. Cost optimization
        if metrics.estimated_cost_saved_usd > 10 and metrics.hit_rate < 0.5:
            # Good savings but room for improvement
            recommendations.append(OptimizationSuggestion(
                category='threshold',
                priority='high',
                title='Optimize for cost savings',
                description=f'Already saved ${metrics.estimated_cost_saved_usd:.2f}. Optimizing threshold could save more.',
                current_value=current_threshold,
                suggested_value=current_threshold - 0.05,
                expected_improvement='20-40% more cost savings'
            ))
        
        return recommendations
    
    def generate_report(
        self,
        cache_size: int,
        max_cache_size: int,
        current_threshold: float,
        current_ttl: int,
        eviction_stats: Optional[Dict[str, int]] = None
    ) -> PerformanceReport:
        """
        Generate comprehensive performance report.
        
        Args:
            cache_size: Current cache size
            max_cache_size: Maximum cache size
            current_threshold: Current similarity threshold
            current_ttl: Current TTL
            eviction_stats: Eviction statistics
            
        Returns:
            Complete performance report
        """
        # Calculate metrics
        metrics = self.calculate_metrics(cache_size, max_cache_size, eviction_stats)
        
        # Generate recommendations
        recommendations = self.generate_recommendations(metrics, current_threshold, current_ttl)
        
        # Generate summary
        summary = self._generate_summary(metrics, recommendations)
        
        return PerformanceReport(
            metrics=metrics,
            recommendations=recommendations,
            summary=summary
        )
    
    def _generate_summary(
        self,
        metrics: CacheMetrics,
        recommendations: List[OptimizationSuggestion]
    ) -> str:
        """Generate human-readable summary"""
        lines = [
            "=== Semantic Cache Performance Report ===",
            "",
            f"Duration: {metrics.duration_seconds:.1f} seconds",
            f"Total Queries: {metrics.total_queries}",
            f"Cache Hit Rate: {metrics.hit_rate:.1%}",
            f"Average Lookup Time: {metrics.avg_lookup_time_ms:.2f}ms",
            "",
            "Savings:",
            f"  Time Saved: {metrics.total_time_saved_ms / 1000:.1f} seconds",
            f"  Tokens Saved: {metrics.total_tokens_saved:,}",
            f"  Estimated Cost Saved: ${metrics.estimated_cost_saved_usd:.4f}",
            "",
            f"Cache Health:",
            f"  Size: {metrics.cache_size} / {metrics.max_cache_size} ({metrics.cache_utilization:.1%})",
            f"  Evictions: {metrics.total_evictions}",
            "",
        ]
        
        if metrics.cache_hits > 0:
            lines.extend([
                "Hit Quality:",
                f"  Average Similarity: {metrics.avg_hit_similarity:.3f}",
                f"  Similarity Range: {metrics.min_hit_similarity:.3f} - {metrics.max_hit_similarity:.3f}",
                "",
            ])
        
        if recommendations:
            lines.append(f"Recommendations: {len(recommendations)} suggestions")
            for i, rec in enumerate(recommendations[:3], 1):  # Show top 3
                lines.append(f"  {i}. [{rec.priority.upper()}] {rec.title}")
        else:
            lines.append("Recommendations: Cache is well-optimized!")
        
        return "\n".join(lines)
    
    def reset(self):
        """Reset analytics data"""
        self.query_logs.clear()
        self.hit_logs.clear()
        self.miss_logs.clear()
        self.start_time = datetime.now()
    
    def export_logs(self) -> Dict[str, Any]:
        """Export logs for external analysis"""
        return {
            'query_logs': [
                {
                    **log,
                    'timestamp': log['timestamp'].isoformat()
                }
                for log in self.query_logs
            ],
            'start_time': self.start_time.isoformat(),
            'end_time': datetime.now().isoformat(),
        }
