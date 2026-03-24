"""
Graceful Degradation Engine

Main orchestrator that ties together signal collection, decision making,
strategy execution, recovery management, and audit logging.
"""

import time
from typing import Dict, Any, Optional
from dataclasses import replace

from gde.config import EngineConfig, Severity, StrategyType
from gde.signals import SystemSignals, RequestContext, SignalCollector
from gde.decisions import DecisionEngine, Decision
from gde.strategies import get_executor, StrategyResult
from gde.recovery import RecoveryManager
from gde.audit import AuditLogger


class GracefulDegradationEngine:
    """
    Main engine class for graceful degradation.
    
    Usage:
        config = EngineConfig.default_config()
        engine = GracefulDegradationEngine(config)
        
        # Process a request
        result = engine.handle_request(
            request_id="req_123",
            request_payload={"model": "gpt-4", "messages": [...]},
            user_id="user_456",
            context_kwargs={"subscription_tier": SubscriptionTier.PREMIUM}
        )
    """
    
    def __init__(self, config: EngineConfig):
        self.config = config
        self.signal_collector = SignalCollector()
        self.decision_engine = DecisionEngine(config)
        self.recovery_manager = RecoveryManager(config)
        self.audit_logger = AuditLogger()
    
    def handle_request(
        self,
        request_id: str,
        request_payload: Dict[str, Any],
        user_id: Optional[str] = None,
        context_kwargs: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Main entry point for request processing.
        
        Args:
            request_id: Unique request identifier
            request_payload: The request data (e.g., LLM API call)
            user_id: Optional user identifier
            context_kwargs: Additional context (tenant_id, subscription_tier, etc.)
        
        Returns:
            Dictionary with:
                - success: bool
                - response: Optional response data
                - modified_request: Optional modified request
                - degraded: bool
                - degradation_info: Optional degradation details
                - error: Optional error message
        """
        start_time = time.time()
        
        # Create request context
        context = RequestContext(
            request_id=request_id,
            request_payload=request_payload,
            user_id=user_id,
            **(context_kwargs or {})
        )
        
        # Collect system signals
        signals = self.signal_collector.collect()
        
        # Main degradation loop
        max_iterations = self.config.max_strategies_per_request
        iteration = 0
        final_result = None
        
        while iteration < max_iterations:
            iteration += 1
            
            # Check for degradation loops
            if not self.decision_engine.check_loop_prevention(context):
                self.audit_logger.log_loop_detected(
                    context,
                    repeated_strategy=context.degradations_applied[-1] if context.degradations_applied else "unknown"
                )
                return {
                    "success": False,
                    "error": "Degradation loop detected",
                    "degraded": True,
                    "degradation_info": {
                        "degradations_applied": context.degradations_applied
                    }
                }
            
            # Make degradation decision
            decision = self.decision_engine.decide(context, signals)
            
            # Log decision
            self.audit_logger.log_degradation_decision(
                context=context,
                failure_class=decision.failure_class,
                strategy_id=decision.strategy_id,
                severity=decision.severity,
                reason=decision.reason
            )
            
            # No degradation needed - proceed normally
            if not decision.should_degrade():
                final_result = {
                    "success": True,
                    "modified_request": context.request_payload,
                    "degraded": len(context.degradations_applied) > 0,
                    "degradation_info": {
                        "degradations_applied": context.degradations_applied,
                        "severity": decision.severity.value
                    } if context.degradations_applied else None
                }
                break
            
            # Check circuit breaker
            if decision.failure_class:
                if not self.recovery_manager.should_allow_request(decision.failure_class):
                    final_result = {
                        "success": False,
                        "error": "Circuit breaker open",
                        "degraded": True,
                        "degradation_info": {
                            "failure_class": decision.failure_class,
                            "circuit_state": "open"
                        }
                    }
                    break
            
            # Execute strategy
            exec_start = time.time()
            strategy_result = self._execute_strategy(
                decision.strategy_id,
                context,
                signals,
                decision.parameters
            )
            exec_time_ms = (time.time() - exec_start) * 1000
            
            # Log strategy execution
            self.audit_logger.log_strategy_execution(
                request_id=context.request_id,
                strategy_id=decision.strategy_id,
                success=strategy_result.success,
                execution_time_ms=exec_time_ms,
                error=strategy_result.error,
                metadata=strategy_result.metadata
            )
            
            # Record circuit breaker result
            if decision.failure_class:
                if strategy_result.success:
                    self.recovery_manager.record_success(decision.failure_class)
                else:
                    self.recovery_manager.record_failure(decision.failure_class)
            
            # Update context with degradation
            context = replace(
                context,
                degradations_applied=context.degradations_applied + [decision.strategy_id.value]
            )
            
            # Strategy returned a response (cache hit, rejection, etc.)
            if strategy_result.response:
                final_result = {
                    "success": strategy_result.success,
                    "response": strategy_result.response,
                    "degraded": True,
                    "degradation_info": {
                        "degradations_applied": context.degradations_applied,
                        "severity": decision.severity.value,
                        "failure_class": decision.failure_class,
                        "strategy": decision.strategy_id.value,
                        "metadata": strategy_result.metadata
                    }
                }
                break
            
            # Strategy modified the request - update context and continue
            if strategy_result.modified_request:
                context = replace(
                    context,
                    request_payload=strategy_result.modified_request
                )
                # Continue loop to check if further degradation needed
                continue
            
            # Strategy failed - return error
            if not strategy_result.success:
                final_result = {
                    "success": False,
                    "error": strategy_result.error or "Strategy execution failed",
                    "degraded": True,
                    "degradation_info": {
                        "degradations_applied": context.degradations_applied,
                        "severity": decision.severity.value,
                        "failure_class": decision.failure_class
                    }
                }
                break
        
        # Record metrics
        total_latency_ms = (time.time() - start_time) * 1000
        self.audit_logger.record_request_latency(
            total_latency_ms,
            degraded=len(context.degradations_applied) > 0
        )
        
        if context.estimated_cost_usd > 0:
            self.audit_logger.record_cost(
                context.estimated_cost_usd,
                context.subscription_tier.value
            )
        
        return final_result or {
            "success": False,
            "error": "Max degradation iterations exceeded",
            "degraded": True
        }
    
    def _execute_strategy(
        self,
        strategy_id: StrategyType,
        context: RequestContext,
        signals: SystemSignals,
        parameters: dict
    ) -> StrategyResult:
        """Execute a degradation strategy"""
        try:
            executor = get_executor(strategy_id, self.config)
            return executor.execute(context, signals, parameters)
        except Exception as e:
            return StrategyResult(
                success=False,
                error=f"Strategy execution error: {str(e)}"
            )
    
    def update_system_signals(
        self,
        model_health: Optional[Dict] = None,
        cache_status: Optional[Dict] = None,
        queue_status: Optional[Dict] = None,
        infrastructure: Optional[Dict] = None
    ):
        """
        Update system signals for testing or external monitoring integration.
        
        In production, signals would be collected automatically from
        monitoring systems, health endpoints, etc.
        """
        if model_health:
            # Update model health from external source
            pass
        
        if cache_status:
            # Update cache metrics
            pass
        
        # Implementation depends on actual monitoring integration
    
    def get_circuit_breaker_status(self) -> Dict[str, Any]:
        """Get status of all circuit breakers"""
        return self.recovery_manager.get_circuit_status()
    
    def reset_circuit_breaker(self, failure_class: str):
        """Manually reset a circuit breaker (admin operation)"""
        self.recovery_manager.reset_circuit_breaker(failure_class)
        self.audit_logger.log_recovery_event(
            failure_class=failure_class,
            from_state="any",
            to_state="closed",
            reason="manual_reset"
        )
    
    def force_open_circuit(self, failure_class: str):
        """Manually open a circuit breaker (admin operation)"""
        self.recovery_manager.force_open_circuit(failure_class)
        self.audit_logger.log_recovery_event(
            failure_class=failure_class,
            from_state="any",
            to_state="open",
            reason="manual_override"
        )
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get metrics snapshot for monitoring"""
        return self.audit_logger.get_metrics()
    
    def health_check(self) -> Dict[str, Any]:
        """
        Health check endpoint.
        
        Returns engine status and key metrics.
        """
        signals = self.signal_collector.collect()
        circuit_status = self.get_circuit_breaker_status()
        
        # Count open circuits
        open_circuits = sum(
            1 for status in circuit_status.values()
            if status["state"] == "open"
        )
        
        return {
            "healthy": signals.primary_model_available() and open_circuits == 0,
            "primary_model_available": signals.primary_model_available(),
            "fallback_model_available": signals.fallback_model_available(),
            "cache_available": signals.cache.available,
            "queue_utilization": signals.queue_utilization(),
            "open_circuits": open_circuits,
            "circuit_details": circuit_status
        }
