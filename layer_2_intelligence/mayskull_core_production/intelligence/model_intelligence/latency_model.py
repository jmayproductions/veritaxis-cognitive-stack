# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Latency Model
# ═══════════════════════════════════════════════════════════════════════════════
# Latency prediction and performance modeling.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import statistics

from .schemas import ModelLatencyProfile, ModelProfile

logger = logging.getLogger(__name__)


class LatencyModel:
    """
    Latency modeling and prediction for LLM requests.
    
    Provides:
    - Latency estimation based on input/output size
    - Performance comparison across models
    - SLA compliance checking
    - Latency trend analysis
    """
    
    def __init__(self):
        """Initialize latency model."""
        self._latency_history: Dict[str, List[Tuple[datetime, float, int, int]]] = {}
    
    def estimate_latency(
        self,
        latency_profile: ModelLatencyProfile,
        input_tokens: int,
        output_tokens: int,
        percentile: int = 95,
    ) -> float:
        """
        Estimate latency for a request.
        
        Args:
            latency_profile: Model latency profile
            input_tokens: Number of input tokens
            output_tokens: Expected output tokens
            percentile: Which percentile to return (50, 95, 99)
            
        Returns:
            Estimated latency in milliseconds
        """
        # Base latency from profile
        if percentile == 50:
            base_latency = latency_profile.p50_latency_ms
        elif percentile == 95:
            base_latency = latency_profile.p95_latency_ms
        elif percentile == 99:
            base_latency = latency_profile.p99_latency_ms
        else:
            base_latency = latency_profile.p95_latency_ms
        
        # Add incremental latency for token counts
        input_latency = (input_tokens / 1000) * latency_profile.latency_per_1k_input_tokens_ms
        output_latency = (output_tokens / 1000) * latency_profile.latency_per_1k_output_tokens_ms
        
        total_latency = base_latency + input_latency + output_latency
        
        return total_latency
    
    def compare_latencies(
        self,
        profiles: Dict[str, ModelProfile],
        input_tokens: int,
        output_tokens: int,
        percentile: int = 95,
    ) -> Dict[str, float]:
        """
        Compare latencies across multiple models.
        
        Returns:
            model_id -> estimated_latency_ms mapping
        """
        latencies = {}
        
        for model_id, profile in profiles.items():
            latency = self.estimate_latency(
                profile.latency_profile,
                input_tokens,
                output_tokens,
                percentile
            )
            latencies[model_id] = latency
        
        return latencies
    
    def find_fastest(
        self,
        profiles: Dict[str, ModelProfile],
        input_tokens: int,
        output_tokens: int,
        percentile: int = 95,
    ) -> Tuple[str, float]:
        """
        Find fastest model for a request.
        
        Returns:
            (model_id, latency_ms) tuple
        """
        latencies = self.compare_latencies(profiles, input_tokens, output_tokens, percentile)
        
        if not latencies:
            raise ValueError("No profiles provided")
        
        fastest = min(latencies.items(), key=lambda x: x[1])
        return fastest
    
    def check_sla_compliance(
        self,
        latency_profile: ModelLatencyProfile,
        sla_ms: float,
        percentile: int = 95,
    ) -> bool:
        """
        Check if model meets SLA requirements.
        
        Args:
            latency_profile: Model latency profile
            sla_ms: SLA threshold in milliseconds
            percentile: Which percentile to check
            
        Returns:
            True if model meets SLA
        """
        if percentile == 95:
            actual_latency = latency_profile.p95_latency_ms
        elif percentile == 99:
            actual_latency = latency_profile.p99_latency_ms
        elif percentile == 50:
            actual_latency = latency_profile.p50_latency_ms
        else:
            actual_latency = latency_profile.p95_latency_ms
        
        return actual_latency <= sla_ms
    
    def record_latency(
        self,
        model_id: str,
        latency_ms: float,
        input_tokens: int,
        output_tokens: int,
    ) -> None:
        """Record observed latency."""
        if model_id not in self._latency_history:
            self._latency_history[model_id] = []
        
        self._latency_history[model_id].append((
            datetime.utcnow(),
            latency_ms,
            input_tokens,
            output_tokens
        ))
        
        # Keep last 1000 observations
        if len(self._latency_history[model_id]) > 1000:
            self._latency_history[model_id] = self._latency_history[model_id][-1000:]
    
    def get_observed_percentiles(
        self,
        model_id: str,
        days: int = 7
    ) -> Optional[Dict[str, float]]:
        """
        Calculate observed latency percentiles from history.
        
        Returns:
            Dictionary with p50, p95, p99 or None if insufficient data
        """
        if model_id not in self._latency_history:
            return None
        
        cutoff = datetime.utcnow() - timedelta(days=days)
        recent_latencies = [
            latency for ts, latency, _, _ in self._latency_history[model_id]
            if ts > cutoff
        ]
        
        if len(recent_latencies) < 10:
            return None  # Insufficient data
        
        sorted_latencies = sorted(recent_latencies)
        
        return {
            'p50': statistics.median(sorted_latencies),
            'p95': sorted_latencies[int(len(sorted_latencies) * 0.95)],
            'p99': sorted_latencies[int(len(sorted_latencies) * 0.99)],
            'mean': statistics.mean(sorted_latencies),
            'std_dev': statistics.stdev(sorted_latencies) if len(sorted_latencies) > 1 else 0.0,
        }


__all__ = ["LatencyModel"]
