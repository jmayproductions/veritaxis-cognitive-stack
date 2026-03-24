# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Model Profiler
# ═══════════════════════════════════════════════════════════════════════════════
# Automated model profiling system.
# Builds intelligence profiles through static analysis and dynamic observation.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Set
from decimal import Decimal
from dataclasses import replace

from .schemas import (
    ModelProfile,
    ModelDimensions,
    ModelCapabilities,
    ModelRiskProfile,
    ModelEconomics,
    ModelLatencyProfile,
    TaskAffinityScore,
    ObservedMetrics,
    CognitiveClass,
    OperationalClass,
    EconomicClass,
    TrustClass,
    SpecializationDomain,
    TaskType,
    RiskLevel,
)
from .taxonomy import TaxonomyClassifier
from .scoring import ScoringEngine

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# STATIC PROFILER
# ═══════════════════════════════════════════════════════════════════════════════

class StaticProfiler:
    """
    Creates model profiles from static configuration and known data.
    
    Uses predefined knowledge about models from provider documentation,
    benchmarks, and public research.
    """
    
    # Known model profiles (example data - production would have comprehensive database)
    KNOWN_PROFILES = {
        "gpt-4o": {
            "provider": "openai",
            "model_name": "GPT-4o",
            "model_family": "gpt-4",
            "version": "2024-08-06",
            "reasoning_depth": 0.92,
            "creativity_score": 0.88,
            "determinism_score": 0.75,
            "context_window": 128000,
            "memory_efficiency": 0.85,
            "hallucination_risk": 0.15,
            "reliability_score": 0.95,
            "safety_alignment": 0.92,
            "compliance_capability": 0.90,
            "latency_p50_ms": 800.0,
            "latency_p95_ms": 2000.0,
            "latency_p99_ms": 3500.0,
            "throughput_tps": 45.0,
            "cost_per_input_token": Decimal("0.0000025"),   # $2.50 per 1M
            "cost_per_output_token": Decimal("0.00001"),    # $10 per 1M
            "cost_per_request_base": Decimal("0"),
            "specialization_domains": {"general", "chat", "code", "reasoning"},
            "optimal_task_types": {"chat", "reasoning", "code_generation", "analysis"},
            "max_output_tokens": 16384,
            "supports_streaming": True,
            "supports_functions": True,
            "supports_vision": True,
            "supports_audio": False,
        },
        "gpt-4o-mini": {
            "provider": "openai",
            "model_name": "GPT-4o Mini",
            "model_family": "gpt-4",
            "version": "2024-07-18",
            "reasoning_depth": 0.78,
            "creativity_score": 0.75,
            "determinism_score": 0.80,
            "context_window": 128000,
            "memory_efficiency": 0.92,
            "hallucination_risk": 0.18,
            "reliability_score": 0.92,
            "safety_alignment": 0.90,
            "compliance_capability": 0.88,
            "latency_p50_ms": 400.0,
            "latency_p95_ms": 900.0,
            "latency_p99_ms": 1500.0,
            "throughput_tps": 85.0,
            "cost_per_input_token": Decimal("0.00000015"),  # $0.15 per 1M
            "cost_per_output_token": Decimal("0.0000006"),  # $0.60 per 1M
            "cost_per_request_base": Decimal("0"),
            "specialization_domains": {"general", "chat", "instruction"},
            "optimal_task_types": {"chat", "classification", "summarization"},
            "max_output_tokens": 16384,
            "supports_streaming": True,
            "supports_functions": True,
            "supports_vision": True,
            "supports_audio": False,
        },
        "claude-3-5-sonnet-20241022": {
            "provider": "anthropic",
            "model_name": "Claude 3.5 Sonnet",
            "model_family": "claude-3",
            "version": "20241022",
            "reasoning_depth": 0.94,
            "creativity_score": 0.90,
            "determinism_score": 0.78,
            "context_window": 200000,
            "memory_efficiency": 0.88,
            "hallucination_risk": 0.12,
            "reliability_score": 0.96,
            "safety_alignment": 0.95,
            "compliance_capability": 0.92,
            "latency_p50_ms": 1000.0,
            "latency_p95_ms": 2500.0,
            "latency_p99_ms": 4000.0,
            "throughput_tps": 40.0,
            "cost_per_input_token": Decimal("0.000003"),    # $3 per 1M
            "cost_per_output_token": Decimal("0.000015"),   # $15 per 1M
            "cost_per_request_base": Decimal("0"),
            "specialization_domains": {"general", "reasoning", "analysis", "creative"},
            "optimal_task_types": {"reasoning", "analysis", "creative_writing", "code_review"},
            "max_output_tokens": 8192,
            "supports_streaming": True,
            "supports_functions": True,
            "supports_vision": True,
            "supports_audio": False,
        },
    }
    
    def __init__(self):
        """Initialize static profiler."""
        self._taxonomy_classifier = TaxonomyClassifier()
    
    def build_profile(self, model_id: str, provider: str) -> Optional[ModelProfile]:
        """
        Build a static profile for a known model.
        
        Args:
            model_id: Model identifier
            provider: Provider name
            
        Returns:
            ModelProfile if model is known, None otherwise
        """
        if model_id not in self.KNOWN_PROFILES:
            logger.warning(f"No static profile available for {model_id}")
            return None
        
        data = self.KNOWN_PROFILES[model_id]
        
        # Build dimensions
        dimensions = ModelDimensions(
            reasoning_depth=data["reasoning_depth"],
            creativity_score=data["creativity_score"],
            determinism_score=data["determinism_score"],
            context_window=data["context_window"],
            memory_efficiency=data["memory_efficiency"],
            hallucination_risk=data["hallucination_risk"],
            reliability_score=data["reliability_score"],
            safety_alignment=data["safety_alignment"],
            compliance_capability=data["compliance_capability"],
            latency_p50_ms=data["latency_p50_ms"],
            latency_p95_ms=data["latency_p95_ms"],
            latency_p99_ms=data["latency_p99_ms"],
            throughput_tps=data["throughput_tps"],
            cost_per_input_token=data["cost_per_input_token"],
            cost_per_output_token=data["cost_per_output_token"],
            cost_per_request_base=data["cost_per_request_base"],
            specialization_domains={
                SpecializationDomain(d) for d in data["specialization_domains"]
            },
            optimal_task_types={
                TaskType(t) for t in data["optimal_task_types"]
            },
            weakness_profiles=set(),
            failure_patterns=set(),
            max_output_tokens=data["max_output_tokens"],
            supports_streaming=data["supports_streaming"],
            supports_functions=data["supports_functions"],
            supports_vision=data["supports_vision"],
            supports_audio=data["supports_audio"],
        )
        
        # Classify taxonomy
        taxonomy = self._taxonomy_classifier.classify(dimensions)
        
        # Build capabilities
        capabilities = ModelCapabilities(
            can_stream=data["supports_streaming"],
            can_use_tools=data["supports_functions"],
            can_process_vision=data["supports_vision"],
            can_process_audio=data["supports_audio"],
            can_process_video=False,
            can_generate_code="code" in data["specialization_domains"],
            can_execute_code=False,
            supports_json_mode=True,
            supports_structured_output=True,
            supports_embeddings=False,
            supports_fine_tuning=False,
            supports_function_calling=data["supports_functions"],
            supports_parallel_tools=data["supports_functions"],
            strong_domains={
                SpecializationDomain(d) for d in data["specialization_domains"]
            },
            weak_domains=set(),
            max_context_tokens=data["context_window"],
            max_output_tokens=data["max_output_tokens"],
            supports_long_context=data["context_window"] >= 32000,
            supports_ultra_long_context=data["context_window"] >= 128000,
            has_content_filtering=True,
            has_pii_detection=True,
            has_jailbreak_defense=True,
            has_prompt_injection_defense=True,
        )
        
        # Build risk profile
        risk_profile = ModelRiskProfile(
            hallucination_risk_level=self._risk_to_level(data["hallucination_risk"]),
            hallucination_domains=set(),
            hallucination_mitigation=[
                "Use temperature=0 for factual tasks",
                "Enable citation/grounding",
                "Implement verification layer"
            ],
            safety_risk_level=self._risk_to_level(1.0 - data["safety_alignment"]),
            known_jailbreaks=[],
            safety_gaps=[],
            compliance_risk_level=self._risk_to_level(1.0 - data["compliance_capability"]),
            regulatory_restrictions=set(),
            data_residency_concerns=[],
            reliability_risk_level=self._risk_to_level(1.0 - data["reliability_score"]),
            known_failure_modes=[],
            error_rate_percentage=0.0,
            downtime_percentage=0.0,
            security_risk_level=RiskLevel.LOW,
            data_privacy_level="high",
            model_extraction_risk=RiskLevel.LOW,
            prompt_leakage_risk=RiskLevel.LOW,
        )
        
        # Build economics
        economics = ModelEconomics(
            cost_per_1k_input_tokens=data["cost_per_input_token"] * 1000,
            cost_per_1k_output_tokens=data["cost_per_output_token"] * 1000,
            cost_per_1k_cache_write_tokens=Decimal("0"),
            cost_per_1k_cache_read_tokens=Decimal("0"),
            base_cost_per_request=data["cost_per_request_base"],
            cost_per_image=Decimal("0"),
            cost_per_audio_second=Decimal("0"),
            hosting_cost_per_hour=None,
            gpu_cost_per_hour=None,
            storage_cost_per_gb=None,
            cold_start_cost=Decimal("0"),
            warmup_cost=Decimal("0"),
            estimated_cost_per_1k_requests=(
                data["cost_per_input_token"] * 500 +  # Assume 500 input tokens avg
                data["cost_per_output_token"] * 150   # Assume 150 output tokens avg
            ) * 1000,
            cost_volatility=0.1,
        )
        
        # Build latency profile
        latency_profile = ModelLatencyProfile(
            p50_latency_ms=data["latency_p50_ms"],
            p75_latency_ms=(data["latency_p50_ms"] + data["latency_p95_ms"]) / 2,
            p90_latency_ms=data["latency_p95_ms"] * 0.9,
            p95_latency_ms=data["latency_p95_ms"],
            p99_latency_ms=data["latency_p99_ms"],
            p999_latency_ms=data["latency_p99_ms"] * 1.2,
            ttft_p50_ms=200.0 if data["supports_streaming"] else None,
            ttft_p95_ms=500.0 if data["supports_streaming"] else None,
            tokens_per_second=data["throughput_tps"],
            requests_per_second=1.0,  # Placeholder
            cold_start_penalty_ms=0.0,
            warmup_time_ms=0.0,
            batch_size_optimal=1,
            latency_per_1k_input_tokens_ms=10.0,
            latency_per_1k_output_tokens_ms=20.0,
        )
        
        # Build task affinities
        task_affinities = {}
        for task_type in data["optimal_task_types"]:
            task_affinities[TaskType(task_type)] = TaskAffinityScore(
                task_type=TaskType(task_type),
                affinity_score=0.85,
                confidence=0.9,
                reasoning=f"Model specialized for {task_type}",
                expected_quality=0.85,
                expected_latency_ms=data["latency_p95_ms"],
                expected_cost_usd=float(economics.estimated_cost_per_1k_requests),
                recommended=True,
                alternative_models=[],
            )
        
        # Construct full profile
        profile = ModelProfile(
            model_id=model_id,
            provider=data["provider"],
            model_name=data["model_name"],
            model_family=data["model_family"],
            version=data["version"],
            dimensions=dimensions,
            taxonomy=taxonomy,
            capabilities=capabilities,
            risk_profile=risk_profile,
            economics=economics,
            latency_profile=latency_profile,
            task_affinities=task_affinities,
            observed_metrics=None,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            profile_version="1.0.0",
            data_sources=["static_profiler"],
            confidence_score=0.95,
        )
        
        logger.info(f"Built static profile for {model_id}")
        return profile
    
    @staticmethod
    def _risk_to_level(risk_score: float) -> RiskLevel:
        """Convert 0-1 risk score to RiskLevel enum."""
        if risk_score <= 0.1:
            return RiskLevel.MINIMAL
        elif risk_score <= 0.3:
            return RiskLevel.LOW
        elif risk_score <= 0.5:
            return RiskLevel.MODERATE
        elif risk_score <= 0.7:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL


# ═══════════════════════════════════════════════════════════════════════════════
# DYNAMIC PROFILER
# ═══════════════════════════════════════════════════════════════════════════════

class DynamicProfiler:
    """
    Updates model profiles based on runtime observations.
    
    Ingests performance data, failure events, and quality metrics
    to refine model profiles over time.
    """
    
    def __init__(self):
        """Initialize dynamic profiler."""
        self._observation_buffer: Dict[str, List[Dict]] = {}
        self._scoring_engine = ScoringEngine()
    
    async def record_observation(
        self,
        model_id: str,
        latency_ms: float,
        cost_usd: Decimal,
        tokens_per_second: float,
        success: bool,
        error_type: Optional[str] = None,
        quality_score: Optional[float] = None,
    ) -> None:
        """
        Record a single observation of model performance.
        
        Args:
            model_id: Model identifier
            latency_ms: Request latency
            cost_usd: Request cost
            tokens_per_second: Throughput observed
            success: Whether request succeeded
            error_type: Type of error if failed
            quality_score: Optional quality assessment (0-1)
        """
        if model_id not in self._observation_buffer:
            self._observation_buffer[model_id] = []
        
        observation = {
            'timestamp': datetime.utcnow(),
            'latency_ms': latency_ms,
            'cost_usd': cost_usd,
            'tokens_per_second': tokens_per_second,
            'success': success,
            'error_type': error_type,
            'quality_score': quality_score,
        }
        
        self._observation_buffer[model_id].append(observation)
        
        # Keep buffer size manageable (last 1000 observations)
        if len(self._observation_buffer[model_id]) > 1000:
            self._observation_buffer[model_id] = self._observation_buffer[model_id][-1000:]
    
    def update_profile_from_observations(
        self,
        profile: ModelProfile
    ) -> ModelProfile:
        """
        Update a profile with observed metrics.
        
        Args:
            profile: Existing profile to update
            
        Returns:
            Updated profile with observed metrics
        """
        model_id = profile.model_id
        
        if model_id not in self._observation_buffer:
            return profile
        
        observations = self._observation_buffer[model_id]
        
        if not observations:
            return profile
        
        # Compute aggregate metrics
        total_requests = len(observations)
        successful_requests = sum(1 for obs in observations if obs['success'])
        failed_requests = total_requests - successful_requests
        
        avg_latency = sum(obs['latency_ms'] for obs in observations) / total_requests
        avg_tps = sum(obs['tokens_per_second'] for obs in observations) / total_requests
        avg_cost = sum(obs['cost_usd'] for obs in observations) / total_requests
        
        # Quality metrics
        quality_observations = [obs for obs in observations if obs['quality_score'] is not None]
        if quality_observations:
            avg_quality = sum(obs['quality_score'] for obs in quality_observations) / len(quality_observations)
        else:
            avg_quality = 0.0
        
        error_rate = failed_requests / total_requests if total_requests > 0 else 0.0
        
        # Create observed metrics
        observed_metrics = ObservedMetrics(
            total_requests=total_requests,
            successful_requests=successful_requests,
            failed_requests=failed_requests,
            avg_latency_ms=avg_latency,
            avg_tokens_per_second=avg_tps,
            avg_cost_per_request=Decimal(str(avg_cost)),
            hallucination_incidents=0,  # Would need specific tracking
            safety_violations=0,  # Would need specific tracking
            user_satisfaction_score=avg_quality,
            error_rate=error_rate,
            timeout_rate=0.0,  # Would need specific tracking
            first_observed=observations[0]['timestamp'],
            last_observed=observations[-1]['timestamp'],
            observation_window_hours=24.0,
        )
        
        # Create updated profile
        updated_profile = replace(
            profile,
            observed_metrics=observed_metrics,
            updated_at=datetime.utcnow(),
        )
        
        logger.info(
            f"Updated profile for {model_id} with {total_requests} observations "
            f"(error_rate={error_rate:.2%}, avg_latency={avg_latency:.0f}ms)"
        )
        
        return updated_profile


__all__ = [
    "StaticProfiler",
    "DynamicProfiler",
]
