"""
Engine Instrumentation - Minimal, Centralized Observability

Patches engine methods to add metrics, tracing, and logging
without modifying core engine code.
"""

import time
from typing import Optional
from functools import wraps

from gde.observability.metrics import (
    record_evaluation,
    record_degradation,
    record_latency,
    record_cost,
    record_decision_latency,
    record_tenant_budget,
    record_fairness_action,
    record_strategy_blocked,
)

from gde.observability.tracing import (
    GDESpan,
    trace_evaluation,
    trace_strategy_execution,
    trace_tenant_evaluation,
    get_correlation_id,
    set_correlation_id,
)

from gde.observability.logging import (
    log_decision,
    log_degradation,
    log_error,
    log_tenant_action,
)


def instrument_engine(engine):
    """
    Instrument GracefulDegradationEngine with observability.
    
    Adds metrics, tracing, and logging to:
    - handle_request()
    - Decision evaluation
    - Strategy execution
    
    Args:
        engine: GracefulDegradationEngine instance
        
    Example:
        engine = GracefulDegradationEngine(config)
        instrument_engine(engine)
    """
    # Patch handle_request
    original_handle = engine.handle_request
    
    @wraps(original_handle)
    def instrumented_handle(request_id, payload, user_id, *args, **kwargs):
        # Set correlation ID for this request
        set_correlation_id(request_id)
        
        start_time = time.time()
        
        try:
            # Execute with tracing
            with GDESpan("gde.handle_request", request_id) as span:
                span.set("user_id", user_id[:8] if user_id else "none")  # Truncate for privacy
                
                result = original_handle(request_id, payload, user_id, *args, **kwargs)
                
                # Record metrics
                record_evaluation()
                
                if result.strategy:
                    record_degradation(result.strategy.value)
                    span.set("strategy", result.strategy.value)
                
                # Log decision
                log_decision(
                    strategy=result.strategy.value if result.strategy else None,
                    latency_ms=0,  # Would need signal context
                    cost_usd=0,
                    correlation_id=request_id,
                )
                
                span.ok()
                return result
                
        except Exception as e:
            log_error(e, "handle_request", correlation_id=request_id)
            raise
    
    engine.handle_request = instrumented_handle
    
    return engine


def instrument_tenant_engine(tenant_engine):
    """
    Instrument TenantAwareEngine with observability.
    
    Adds metrics, tracing, and logging to:
    - evaluate()
    - Budget tracking
    - Fairness enforcement
    - Strategy filtering
    
    Args:
        tenant_engine: TenantAwareEngine instance
        
    Example:
        tenant_engine = TenantAwareEngine(base_engine)
        instrument_tenant_engine(tenant_engine)
    """
    # Patch evaluate
    original_evaluate = tenant_engine.evaluate
    
    @wraps(original_evaluate)
    def instrumented_evaluate(signals, tenant_profile, global_load, cost_usd=0.0, latency_ms=0, *args, **kwargs):
        start_time = time.time()
        correlation_id = get_correlation_id()
        
        try:
            with trace_tenant_evaluation(
                tenant_profile.tenant_id,
                tenant_profile.tier.value,
                correlation_id
            ) as span:
                span.set("global_load", global_load)
                span.set("cost_usd", cost_usd)
                span.set("latency_ms", latency_ms)
                
                # Record request metrics
                record_evaluation()
                if latency_ms > 0:
                    record_latency(latency_ms)
                if cost_usd > 0:
                    record_cost(cost_usd)
                
                # Execute evaluation
                strategy = original_evaluate(
                    signals, tenant_profile, global_load,
                    cost_usd, latency_ms, *args, **kwargs
                )
                
                # Record decision latency
                decision_time_ms = (time.time() - start_time) * 1000
                record_decision_latency(decision_time_ms)
                
                if strategy:
                    record_degradation(strategy.value)
                    span.set("strategy", strategy.value)
                
                # Log decision
                log_decision(
                    strategy=strategy.value if strategy else None,
                    latency_ms=latency_ms,
                    cost_usd=cost_usd,
                    correlation_id=correlation_id,
                )
                
                span.ok()
                return strategy
                
        except Exception as e:
            log_error(e, "tenant_evaluate", correlation_id=correlation_id)
            raise
    
    tenant_engine.evaluate = instrumented_evaluate
    
    # Patch budget tracking to emit metrics
    original_track = tenant_engine.budgets.track
    
    @wraps(original_track)
    def instrumented_track(tenant_id, cost, latency_ms):
        original_track(tenant_id, cost, latency_ms)
        
        # Check if over budget
        profile = tenant_engine.registry.get(tenant_id)
        if profile:
            is_over = tenant_engine.budgets.is_over_budget(
                tenant_id,
                profile.max_cost_usd,
                profile.max_latency_ms
            )
            
            if is_over:
                record_tenant_budget(profile.tier.value)
                log_tenant_action(
                    "budget_exceeded",
                    tenant_id,
                    profile.tier.value,
                    cost=cost,
                    latency_ms=latency_ms,
                )
    
    tenant_engine.budgets.track = instrumented_track
    
    return tenant_engine


def observe_strategy_execution(strategy_name: str):
    """
    Decorator to observe strategy execution.
    
    Args:
        strategy_name: Strategy name
        
    Example:
        @observe_strategy_execution("cache_stale")
        def execute_cache_stale(context):
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            correlation_id = get_correlation_id()
            
            try:
                with trace_strategy_execution(strategy_name, correlation_id) as span:
                    result = func(*args, **kwargs)
                    
                    execution_time_ms = (time.time() - start_time) * 1000
                    success = getattr(result, 'success', True)
                    
                    log_degradation(
                        strategy_name,
                        success,
                        execution_time_ms,
                        correlation_id=correlation_id,
                    )
                    
                    span.set("success", success)
                    span.ok()
                    return result
                    
            except Exception as e:
                execution_time_ms = (time.time() - start_time) * 1000
                log_degradation(
                    strategy_name,
                    False,
                    execution_time_ms,
                    correlation_id=correlation_id,
                    error=str(e),
                )
                raise
        
        return wrapper
    return decorator
