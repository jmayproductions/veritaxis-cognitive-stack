"""
Decision Engine

Deterministic decision graph that evaluates system state and request context
to select appropriate degradation strategies.
"""

from dataclasses import dataclass
from typing import List, Optional
from gde.config import (
    EngineConfig,
    Severity,
    StrategyType,
    DegradationRequired,
)
from gde.signals import SystemSignals, RequestContext


class FailureClass(str):
    """Failure class identifiers from SYSTEM_BOUNDARY.md"""
    PRIMARY_MODEL_UNAVAILABLE = "2.1"
    MODEL_OUTPUT_MALFORMATION = "2.2"
    MODEL_RATE_LIMITING = "2.3"
    MODEL_UNSAFE_OUTPUT = "2.4"
    
    API_GATEWAY_OVERLOAD = "2.6"
    CACHE_LAYER_FAILURE = "2.7"
    DATABASE_POOL_EXHAUSTION = "2.8"
    
    REQUEST_TIMEOUT = "2.11"
    CASCADING_LATENCY = "2.12"
    RESOURCE_STARVATION = "2.13"
    
    TOKEN_COST_EXPLOSION = "2.14"
    CONTEXT_WINDOW_OVERFLOW = "2.16"
    OUTPUT_LENGTH_VIOLATION = "2.17"
    
    EMBEDDING_SERVICE_UNAVAILABLE = "2.19"
    AUTH_SERVICE_FAILURE = "2.20"
    
    FEATURE_FLAG_SERVICE_FAILURE = "2.23"
    PLUGIN_CRASH = "2.24"
    
    TRANSACTION_ROLLBACK = "2.29"
    AUDIT_TRAIL_CORRUPTION = "2.30"


@dataclass
class Decision:
    """Degradation decision result"""
    strategy_id: Optional[StrategyType]
    failure_class: Optional[str]
    severity: Optional[Severity]
    reason: str
    parameters: dict
    degradations_applied: List[str]
    
    def should_degrade(self) -> bool:
        """Check if degradation should be applied"""
        return self.strategy_id is not None


def assess_severity(
    signals: SystemSignals,
    context: RequestContext,
    config: EngineConfig
) -> Severity:
    """
    Assess failure severity based on system state and request context.
    
    Priority order (highest to lowest severity):
    - Auth/Audit failures → P0
    - Primary model unavailable → P0
    - High error rates → P1
    - Latency degradation → P2
    - Cost anomalies → P3
    - Normal operation → P4
    """
    
    # P0: Fail-secure conditions
    if not signals.auth_service_available:
        return Severity.P0
    
    if context.requires_audit and not signals.audit_service_available:
        return Severity.P0
    
    if not signals.any_model_available():
        return Severity.P0
    
    # P1: Significant degradation
    if not signals.primary_model_available():
        return Severity.P1
    
    if signals.model_health.rate_limited:
        return Severity.P1
    
    if signals.model_health.primary.error_rate > 0.25:
        return Severity.P1
    
    if signals.is_overloaded(threshold=1.5):
        return Severity.P1
    
    # P2: Marginal impact
    if context.elapsed_time_seconds > (context.timeout_sla_seconds * 0.7):
        return Severity.P2
    
    if signals.model_health.primary.latency_p99_ms > config.thresholds.model_max_latency_p99_ms:
        return Severity.P2
    
    if signals.queue_utilization() > config.thresholds.queue_high_watermark:
        return Severity.P2
    
    # P3: Internal quality issues
    if context.estimated_cost_usd > (config.thresholds.default_per_request_limit_usd * 0.8):
        return Severity.P3
    
    if not signals.cache.available:
        return Severity.P3
    
    # P4: Normal operation
    return Severity.P4


class DecisionEngine:
    """
    Evaluates request context and system state to select degradation strategy.
    
    Implements the decision graph from DECISION_LOGIC.md with 11 priority rules.
    """
    
    def __init__(self, config: EngineConfig):
        self.config = config
    
    def decide(
        self,
        context: RequestContext,
        signals: SystemSignals
    ) -> Decision:
        """
        Execute decision graph to select degradation strategy.
        
        Returns Decision object with selected strategy or None if no degradation needed.
        """
        
        # Rule 0: Check overrides (not implemented in this basic version)
        # In production, check global/user/tenant/route overrides here
        
        # Rule 1: Fail-secure checks
        if not signals.auth_service_available:
            return Decision(
                strategy_id=StrategyType.AUTH_FAIL_SECURE,
                failure_class=FailureClass.AUTH_SERVICE_FAILURE,
                severity=Severity.P0,
                reason="auth-service-unavailable",
                parameters={},
                degradations_applied=context.degradations_applied.copy()
            )
        
        if context.requires_audit and not signals.audit_service_available:
            return Decision(
                strategy_id=StrategyType.AUDIT_FAIL_SECURE,
                failure_class=FailureClass.AUDIT_TRAIL_CORRUPTION,
                severity=Severity.P0,
                reason="audit-service-unavailable",
                parameters={},
                degradations_applied=context.degradations_applied.copy()
            )
        
        # Rule 2: Cost guardrails
        tier_config = self.config.subscription_tiers.get(context.subscription_tier)
        if tier_config:
            # Check per-request limit
            if context.estimated_cost_usd > tier_config.cost_limit_per_request_usd:
                return Decision(
                    strategy_id=StrategyType.COST_LIMIT_REJECT,
                    failure_class=FailureClass.TOKEN_COST_EXPLOSION,
                    severity=Severity.P1,
                    reason="per-request-cost-limit-exceeded",
                    parameters={
                        "limit": tier_config.cost_limit_per_request_usd,
                        "estimated": context.estimated_cost_usd
                    },
                    degradations_applied=context.degradations_applied.copy()
                )
        
        # Rule 3: Context overflow
        model = self.config.models.get(self.config.primary_model)
        if model and context.estimated_tokens > model.max_tokens:
            return Decision(
                strategy_id=StrategyType.CONTEXT_TRUNCATE,
                failure_class=FailureClass.CONTEXT_WINDOW_OVERFLOW,
                severity=Severity.P1,
                reason="context-overflow",
                parameters={
                    "max_tokens": model.max_tokens,
                    "estimated_tokens": context.estimated_tokens
                },
                degradations_applied=context.degradations_applied.copy()
            )
        
        # Rule 4: Load shedding
        if signals.is_overloaded(threshold=1.5):
            # Check queue capacity
            if signals.queue_utilization() > 1.0:
                # Queue full, shed load for non-critical requests
                if context.priority.value >= 2:  # NORMAL or LOW
                    return Decision(
                        strategy_id=StrategyType.LATENCY_SHED,
                        failure_class=FailureClass.API_GATEWAY_OVERLOAD,
                        severity=Severity.P1,
                        reason="overload-shed-load",
                        parameters={"retry_after_seconds": 30},
                        degradations_applied=context.degradations_applied.copy()
                    )
            
            # Queue available and user accepts async
            elif context.accept_async and signals.queue_utilization() < 1.0:
                return Decision(
                    strategy_id=StrategyType.LATENCY_QUEUE,
                    failure_class=FailureClass.API_GATEWAY_OVERLOAD,
                    severity=Severity.P2,
                    reason="rate-limit-queue",
                    parameters={
                        "queue_position": signals.queue.depth + 1,
                        "estimated_wait_seconds": int(signals.queue.average_wait_seconds)
                    },
                    degradations_applied=context.degradations_applied.copy()
                )
        
        # Rule 5: Model availability
        if not signals.primary_model_available():
            # Try cache first
            if signals.cache.available and signals.cache.hit_rate > 0:
                return Decision(
                    strategy_id=StrategyType.MODEL_SWITCH_CACHE,
                    failure_class=FailureClass.PRIMARY_MODEL_UNAVAILABLE,
                    severity=Severity.P1,
                    reason="primary-unavailable-use-cache",
                    parameters={},
                    degradations_applied=context.degradations_applied.copy()
                )
            
            # Fallback to alternative model
            if signals.fallback_model_available() and context.allow_fallback:
                return Decision(
                    strategy_id=StrategyType.MODEL_SWITCH_FALLBACK,
                    failure_class=FailureClass.PRIMARY_MODEL_UNAVAILABLE,
                    severity=Severity.P1,
                    reason="primary-unavailable",
                    parameters={
                        "original_model": self.config.primary_model,
                        "fallback_model": self.config.fallback_model
                    },
                    degradations_applied=context.degradations_applied.copy()
                )
            
            # No fallback available
            return Decision(
                strategy_id=StrategyType.HARD_STOP,
                failure_class=FailureClass.PRIMARY_MODEL_UNAVAILABLE,
                severity=Severity.P0,
                reason="all-models-unavailable",
                parameters={},
                degradations_applied=context.degradations_applied.copy()
            )
        
        # Handle rate limiting
        if signals.model_health.rate_limited:
            if signals.cache.available:
                return Decision(
                    strategy_id=StrategyType.MODEL_SWITCH_CACHE,
                    failure_class=FailureClass.MODEL_RATE_LIMITING,
                    severity=Severity.P1,
                    reason="rate-limited-use-cache",
                    parameters={},
                    degradations_applied=context.degradations_applied.copy()
                )
            
            if signals.fallback_model_available() and context.allow_fallback:
                return Decision(
                    strategy_id=StrategyType.MODEL_SWITCH_FALLBACK,
                    failure_class=FailureClass.MODEL_RATE_LIMITING,
                    severity=Severity.P1,
                    reason="rate-limited",
                    parameters={},
                    degradations_applied=context.degradations_applied.copy()
                )
        
        # Rule 6: Latency budget
        if context.elapsed_time_seconds > (context.timeout_sla_seconds * 0.7):
            return Decision(
                strategy_id=StrategyType.OUTPUT_LENGTH_REDUCE,
                failure_class=FailureClass.REQUEST_TIMEOUT,
                severity=Severity.P2,
                reason="timeout-budget-exceeded",
                parameters={"reduction_factor": 0.5},
                degradations_applied=context.degradations_applied.copy()
            )
        
        if context.elapsed_time_seconds > (context.timeout_sla_seconds * 0.9):
            return Decision(
                strategy_id=StrategyType.HARD_STOP,
                failure_class=FailureClass.REQUEST_TIMEOUT,
                severity=Severity.P1,
                reason="timeout",
                parameters={},
                degradations_applied=context.degradations_applied.copy()
            )
        
        # Rule 11: No degradation needed
        return Decision(
            strategy_id=None,
            failure_class=None,
            severity=Severity.P4,
            reason="no-degradation-needed",
            parameters={},
            degradations_applied=context.degradations_applied.copy()
        )
    
    def check_loop_prevention(self, context: RequestContext) -> bool:
        """
        Check if we're in a degradation loop.
        
        Returns True if safe to continue, False if loop detected.
        """
        if context.degradation_count() >= self.config.max_strategies_per_request:
            return False
        
        # Check for repeated strategies
        if len(context.degradations_applied) != len(set(context.degradations_applied)):
            return False
        
        return True
