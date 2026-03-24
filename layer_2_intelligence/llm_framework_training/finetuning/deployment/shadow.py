"""
Shadow Deployment - Zero-Risk Model Testing

Runs new model alongside production without affecting responses.
Perfect for:
- A/B testing
- Performance comparison
- Regression detection in production
- Confidence building before traffic switch
"""

import asyncio
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)


class ShadowMode(Enum):
    """Shadow deployment mode"""
    PARALLEL = "parallel"  # Run both models, compare results
    REPLAY = "replay"  # Replay production traffic to shadow
    SAMPLING = "sampling"  # Sample % of production traffic


@dataclass
class ShadowConfig:
    """Shadow deployment configuration"""
    
    production_model_id: str
    shadow_model_id: str
    
    # Shadow mode
    mode: ShadowMode = ShadowMode.PARALLEL
    
    # Traffic sampling
    sample_rate: float = 1.0  # 1.0 = all traffic, 0.1 = 10% sample
    
    # Duration
    duration_minutes: float = 60.0
    min_requests: int = 100  # Minimum requests before analysis
    
    # Comparison thresholds
    max_latency_increase_pct: float = 20.0
    max_error_rate_increase_pct: float = 5.0
    max_output_divergence: float = 0.3  # 30% different outputs triggers review
    
    # Analysis
    track_metrics: List[str] = field(default_factory=lambda: [
        'latency', 'error_rate', 'output_similarity', 'cost'
    ])
    
    # Callbacks
    on_divergence_detected: Optional[Callable] = None
    on_error_spike: Optional[Callable] = None


@dataclass
class ShadowMetrics:
    """Metrics collected during shadow deployment"""
    
    # Request counts
    total_requests: int = 0
    shadow_requests: int = 0
    comparison_count: int = 0
    
    # Latency
    prod_latency_p50: float = 0.0
    prod_latency_p90: float = 0.0
    prod_latency_p99: float = 0.0
    shadow_latency_p50: float = 0.0
    shadow_latency_p90: float = 0.0
    shadow_latency_p99: float = 0.0
    
    # Error rates
    prod_error_rate: float = 0.0
    shadow_error_rate: float = 0.0
    
    # Output comparison
    output_similarity: float = 1.0  # 1.0 = identical, 0.0 = completely different
    divergent_outputs: int = 0
    
    # Cost
    prod_cost_per_request: float = 0.0
    shadow_cost_per_request: float = 0.0
    
    # Time
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    
    def duration_minutes(self) -> float:
        """Get duration in minutes"""
        end = self.end_time or time.time()
        return (end - self.start_time) / 60.0


@dataclass
class ShadowResult:
    """Result of shadow deployment"""
    
    config: ShadowConfig
    metrics: ShadowMetrics
    
    # Overall assessment
    passed: bool
    recommendation: str
    issues: List[str] = field(default_factory=list)
    
    # Detailed comparison
    output_examples: List[Dict[str, Any]] = field(default_factory=list)
    
    def summary(self) -> str:
        """Human-readable summary"""
        status = "✅ PASSED" if self.passed else "❌ FAILED"
        
        lines = [
            "=" * 60,
            f"Shadow Deployment Result: {status}",
            "=" * 60,
            f"Production Model: {self.config.production_model_id}",
            f"Shadow Model: {self.config.shadow_model_id}",
            f"Duration: {self.metrics.duration_minutes():.1f} minutes",
            f"Requests Compared: {self.metrics.comparison_count}",
            "",
            "Performance Comparison:",
            f"  Latency P90:",
            f"    Production: {self.metrics.prod_latency_p90:.0f}ms",
            f"    Shadow: {self.metrics.shadow_latency_p90:.0f}ms",
            f"    Delta: {self.metrics.shadow_latency_p90 - self.metrics.prod_latency_p90:+.0f}ms",
            "",
            f"  Error Rate:",
            f"    Production: {self.metrics.prod_error_rate:.2%}",
            f"    Shadow: {self.metrics.shadow_error_rate:.2%}",
            "",
            f"  Output Similarity: {self.metrics.output_similarity:.1%}",
            f"  Divergent Outputs: {self.metrics.divergent_outputs}",
            "",
            f"Recommendation: {self.recommendation}"
        ]
        
        if self.issues:
            lines.append("\nIssues Detected:")
            for issue in self.issues:
                lines.append(f"  ⚠️  {issue}")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)


class ShadowDeployment:
    """
    Shadow deployment controller.
    
    Runs shadow model in parallel with production, collecting metrics
    without affecting user-facing responses.
    """
    
    def __init__(self, config: ShadowConfig):
        self.config = config
        self.metrics = ShadowMetrics()
        self.running = False
        
        # Storage for comparisons
        self.latency_samples_prod = []
        self.latency_samples_shadow = []
        self.error_count_prod = 0
        self.error_count_shadow = 0
        self.output_comparisons = []
    
    async def start(self) -> str:
        """
        Start shadow deployment.
        
        Returns deployment_id for monitoring.
        """
        if self.running:
            raise RuntimeError("Shadow deployment already running")
        
        self.running = True
        self.metrics.start_time = time.time()
        
        deployment_id = f"shadow_{self.config.shadow_model_id}_{int(time.time())}"
        
        logger.info(
            f"Started shadow deployment {deployment_id}: "
            f"{self.config.shadow_model_id} shadowing {self.config.production_model_id}"
        )
        
        # Start monitoring loop
        asyncio.create_task(self._monitor_loop())
        
        return deployment_id
    
    async def stop(self) -> ShadowResult:
        """
        Stop shadow deployment and return results.
        """
        self.running = False
        self.metrics.end_time = time.time()
        
        # Compute final metrics
        self._compute_final_metrics()
        
        # Analyze results
        passed, recommendation, issues = self._analyze_results()
        
        result = ShadowResult(
            config=self.config,
            metrics=self.metrics,
            passed=passed,
            recommendation=recommendation,
            issues=issues,
            output_examples=self.output_comparisons[:10]  # First 10 examples
        )
        
        logger.info(f"Shadow deployment stopped: {recommendation}")
        
        return result
    
    async def handle_request(
        self,
        request_id: str,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Handle single request through shadow pipeline.
        
        Returns production response (shadow runs in background).
        """
        self.metrics.total_requests += 1
        
        # Sample decision
        should_shadow = self._should_shadow_request()
        
        if not should_shadow:
            # Production only
            return await self._call_production_model(request_id, input_data)
        
        self.metrics.shadow_requests += 1
        
        # Run both models (parallel or sequential based on mode)
        if self.config.mode == ShadowMode.PARALLEL:
            prod_result, shadow_result = await asyncio.gather(
                self._call_production_model(request_id, input_data),
                self._call_shadow_model(request_id, input_data),
                return_exceptions=True
            )
        else:
            # Sequential: prod first, shadow in background
            prod_result = await self._call_production_model(request_id, input_data)
            asyncio.create_task(self._call_shadow_model(request_id, input_data))
            shadow_result = None
        
        # Compare results if both available
        if shadow_result and not isinstance(shadow_result, Exception):
            await self._compare_results(request_id, input_data, prod_result, shadow_result)
        
        # ALWAYS return production result
        return prod_result
    
    def _should_shadow_request(self) -> bool:
        """Decide whether to shadow this request"""
        if self.config.sample_rate >= 1.0:
            return True
        
        import random
        return random.random() < self.config.sample_rate
    
    async def _call_production_model(
        self,
        request_id: str,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Call production model"""
        start = time.time()
        
        try:
            # Configure actual LLM provider
            if not hasattr(self, '_prod_client') or self._prod_client is None:
                raise NotImplementedError(
                    "Production model client not configured. "
                    "Set up LLM provider client (OpenAI, Anthropic, local model, etc.) "
                    "in ShadowDeployment.__init__(). Example: "
                    "from openai import AsyncOpenAI; self._prod_client = AsyncOpenAI()"
                )
            
            # Call actual model - replace with real client call
            # result = await self._prod_client.chat.completions.create(...)
            
        except Exception as e:
            self.error_count_prod += 1
            logger.error(f"Production model error: {e}")
            raise
    
    async def _call_shadow_model(
        self,
        request_id: str,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Call shadow model"""
        start = time.time()
        
        try:
            # Configure actual LLM provider
            if not hasattr(self, '_shadow_client') or self._shadow_client is None:
                raise NotImplementedError(
                    "Shadow model client not configured. "
                    "Set up LLM provider client for shadow model (may be different provider/version). "
                    "Configure in ShadowDeployment.__init__() similar to production client."
                )
            
            # Call actual model - replace with real client call
            # result = await self._shadow_client.chat.completions.create(...)
            # Placeholder return for unimplemented shadow client
            result = {"error": "Shadow client not implemented", "request_data": request_data}
            
            return result
            
        except Exception as e:
            self.error_count_shadow += 1
            logger.warning(f"Shadow model error: {e}")
            
            if self.config.on_error_spike:
                self.config.on_error_spike(e)
            
            raise
    
    async def _compare_results(
        self,
        request_id: str,
        input_data: Dict[str, Any],
        prod_result: Dict[str, Any],
        shadow_result: Dict[str, Any]
    ):
        """Compare production and shadow results"""
        self.metrics.comparison_count += 1
        
        # Compare outputs
        similarity = self._compute_output_similarity(
            prod_result['output'],
            shadow_result['output']
        )
        
        comparison = {
            'request_id': request_id,
            'input': input_data,
            'prod_output': prod_result['output'],
            'shadow_output': shadow_result['output'],
            'similarity': similarity,
            'prod_latency': prod_result['latency_ms'],
            'shadow_latency': shadow_result['latency_ms']
        }
        
        self.output_comparisons.append(comparison)
        
        # Check for divergence
        if similarity < (1.0 - self.config.max_output_divergence):
            self.metrics.divergent_outputs += 1
            
            if self.config.on_divergence_detected:
                self.config.on_divergence_detected(comparison)
            
            logger.warning(
                f"Output divergence detected: {similarity:.1%} similarity "
                f"(request {request_id})"
            )
    
    def _compute_output_similarity(
        self,
        output1: str,
        output2: str
    ) -> float:
        """
        Compute similarity between two outputs.
        
        Simple Jaccard similarity on words.
        In production, use semantic similarity (embeddings).
        """
        words1 = set(str(output1).lower().split())
        words2 = set(str(output2).lower().split())
        
        if not words1 and not words2:
            return 1.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union) if union else 0.0
    
    async def _monitor_loop(self):
        """Background monitoring loop"""
        while self.running:
            await asyncio.sleep(60)  # Check every minute
            
            # Check if minimum duration/requests met
            if self.metrics.duration_minutes() >= self.config.duration_minutes:
                if self.metrics.comparison_count >= self.config.min_requests:
                    logger.info("Shadow deployment complete - stopping")
                    await self.stop()
                    break
    
    def _compute_final_metrics(self):
        """Compute final aggregated metrics"""
        import numpy as np
        
        # Latency percentiles
        if self.latency_samples_prod:
            self.metrics.prod_latency_p50 = np.percentile(self.latency_samples_prod, 50)
            self.metrics.prod_latency_p90 = np.percentile(self.latency_samples_prod, 90)
            self.metrics.prod_latency_p99 = np.percentile(self.latency_samples_prod, 99)
        
        if self.latency_samples_shadow:
            self.metrics.shadow_latency_p50 = np.percentile(self.latency_samples_shadow, 50)
            self.metrics.shadow_latency_p90 = np.percentile(self.latency_samples_shadow, 90)
            self.metrics.shadow_latency_p99 = np.percentile(self.latency_samples_shadow, 99)
        
        # Error rates
        if self.metrics.shadow_requests > 0:
            self.metrics.prod_error_rate = self.error_count_prod / self.metrics.shadow_requests
            self.metrics.shadow_error_rate = self.error_count_shadow / self.metrics.shadow_requests
        
        # Output similarity
        if self.output_comparisons:
            similarities = [c['similarity'] for c in self.output_comparisons]
            self.metrics.output_similarity = np.mean(similarities)
    
    def _analyze_results(self) -> tuple[bool, str, List[str]]:
        """
        Analyze shadow deployment results.
        
        Returns: (passed, recommendation, issues)
        """
        passed = True
        issues = []
        
        # Check latency increase
        if self.metrics.shadow_latency_p90 > 0:
            latency_increase_pct = (
                (self.metrics.shadow_latency_p90 - self.metrics.prod_latency_p90) /
                self.metrics.prod_latency_p90 * 100
            )
            
            if latency_increase_pct > self.config.max_latency_increase_pct:
                passed = False
                issues.append(
                    f"Latency increased {latency_increase_pct:.1f}% "
                    f"(max: {self.config.max_latency_increase_pct:.1f}%)"
                )
        
        # Check error rate increase
        error_increase_pct = (
            (self.metrics.shadow_error_rate - self.metrics.prod_error_rate) * 100
        )
        
        if error_increase_pct > self.config.max_error_rate_increase_pct:
            passed = False
            issues.append(
                f"Error rate increased {error_increase_pct:.1f}pp "
                f"(max: {self.config.max_error_rate_increase_pct:.1f}pp)"
            )
        
        # Check output divergence
        divergence_rate = self.metrics.divergent_outputs / max(self.metrics.comparison_count, 1)
        
        if divergence_rate > self.config.max_output_divergence:
            passed = False
            issues.append(
                f"Output divergence {divergence_rate:.1%} exceeds threshold "
                f"{self.config.max_output_divergence:.1%}"
            )
        
        # Generate recommendation
        if passed:
            if self.metrics.shadow_latency_p90 < self.metrics.prod_latency_p90:
                recommendation = "✅ RECOMMEND PROMOTION - Shadow model faster and stable"
            else:
                recommendation = "✅ SAFE TO PROMOTE - Shadow model performs acceptably"
        else:
            recommendation = "❌ DO NOT PROMOTE - Shadow model shows degradation"
        
        return passed, recommendation, issues


async def run_shadow_deployment(
    production_model_id: str,
    shadow_model_id: str,
    duration_minutes: float = 60.0,
    sample_rate: float = 1.0
) -> ShadowResult:
    """
    Convenience function to run shadow deployment.
    
    Example:
        result = await run_shadow_deployment(
            production_model_id="prod_v1.2",
            shadow_model_id="candidate_v1.3",
            duration_minutes=30.0,
            sample_rate=0.1  # 10% sampling
        )
        
        if result.passed:
            print("Safe to promote!")
        else:
            print(f"Issues: {result.issues}")
    """
    config = ShadowConfig(
        production_model_id=production_model_id,
        shadow_model_id=shadow_model_id,
        duration_minutes=duration_minutes,
        sample_rate=sample_rate
    )
    
    deployment = ShadowDeployment(config)
    deployment_id = await deployment.start()
    
    # Wait for completion
    while deployment.running:
        await asyncio.sleep(10)
    
    return await deployment.stop()
