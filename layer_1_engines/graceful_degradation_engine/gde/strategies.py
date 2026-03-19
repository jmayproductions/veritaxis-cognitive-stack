"""
Strategy Executors

Implementations of 20 degradation strategies from DECISION_LOGIC.md.
Each executor modifies the request or returns a response according to its strategy.
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional, Callable
from gde.config import StrategyType, EngineConfig
from gde.signals import RequestContext, SystemSignals


@dataclass
class StrategyResult:
    """Result from executing a strategy"""
    success: bool
    modified_request: Optional[Dict[str, Any]] = None
    response: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class StrategyExecutor:
    """Base class for strategy executors"""
    
    def __init__(self, config: EngineConfig):
        self.config = config
    
    def execute(
        self,
        context: RequestContext,
        signals: SystemSignals,
        parameters: dict
    ) -> StrategyResult:
        """Execute this strategy. Must be overridden."""
        raise NotImplementedError()


# ==============================================================================
# Model-Level Strategies
# ==============================================================================

class ModelSwitchCacheExecutor(StrategyExecutor):
    """Strategy: Use cached response instead of model"""
    
    def execute(self, context, signals, parameters):
        # In production, this would query cache layer
        # For now, return synthetic response indicating cache usage
        return StrategyResult(
            success=True,
            response={
                "status": "degraded",
                "data": None,  # Would be actual cached data
                "cache_hit": True
            },
            metadata={
                "strategy": "cache",
                "original_model": self.config.primary_model
            }
        )


class ModelSwitchFallbackExecutor(StrategyExecutor):
    """Strategy: Switch to cheaper/simpler model"""
    
    def execute(self, context, signals, parameters):
        fallback_model = parameters.get("fallback_model", self.config.fallback_model)
        
        modified_request = context.request_payload.copy()
        modified_request["model"] = fallback_model
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "model_fallback",
                "original_model": parameters.get("original_model"),
                "fallback_model": fallback_model
            }
        )


class ModelSwitchQuantizedExecutor(StrategyExecutor):
    """Strategy: Switch to quantized/distilled model variant"""
    
    def execute(self, context, signals, parameters):
        # Map to quantized variant
        quantized_model = self.config.primary_model + "-quantized"
        
        modified_request = context.request_payload.copy()
        modified_request["model"] = quantized_model
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "quantized_model",
                "original_model": self.config.primary_model,
                "quantized_model": quantized_model
            }
        )


# ==============================================================================
# Context/Token Strategies
# ==============================================================================

class ContextTruncateExecutor(StrategyExecutor):
    """Strategy: Truncate context to fit token limits"""
    
    def execute(self, context, signals, parameters):
        max_tokens = parameters.get("max_tokens")
        estimated_tokens = parameters.get("estimated_tokens", context.estimated_tokens)
        
        # Calculate truncation ratio
        if max_tokens and estimated_tokens > max_tokens:
            truncation_ratio = max_tokens / estimated_tokens
        else:
            truncation_ratio = 0.8  # Default to 80%
        
        modified_request = context.request_payload.copy()
        
        # Truncate messages (preserve system prompt and most recent user message)
        if "messages" in modified_request:
            messages = modified_request["messages"]
            if len(messages) > 2:
                # Keep system + last message, truncate middle
                system_msgs = [m for m in messages if m.get("role") == "system"]
                user_msgs = [m for m in messages if m.get("role") != "system"]
                
                # Keep percentage of conversation
                keep_count = max(1, int(len(user_msgs) * truncation_ratio))
                modified_request["messages"] = system_msgs + user_msgs[-keep_count:]
        
        # Reduce max_tokens if specified
        if "max_tokens" in modified_request:
            modified_request["max_tokens"] = int(modified_request["max_tokens"] * truncation_ratio)
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "context_truncate",
                "truncation_ratio": truncation_ratio,
                "original_tokens": estimated_tokens,
                "target_tokens": max_tokens
            }
        )


class ContextCompressionExecutor(StrategyExecutor):
    """Strategy: Apply lossy compression to context"""
    
    def execute(self, context, signals, parameters):
        modified_request = context.request_payload.copy()
        
        # Simplistic compression: remove formatting, extra whitespace
        if "messages" in modified_request:
            for msg in modified_request["messages"]:
                if "content" in msg and isinstance(msg["content"], str):
                    # Remove extra whitespace
                    msg["content"] = " ".join(msg["content"].split())
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "context_compression",
                "compression_type": "whitespace_removal"
            }
        )


class ContextDropToolsExecutor(StrategyExecutor):
    """Strategy: Drop tool/function definitions"""
    
    def execute(self, context, signals, parameters):
        modified_request = context.request_payload.copy()
        
        # Remove tools/functions to save tokens
        if "tools" in modified_request:
            modified_request.pop("tools")
        if "functions" in modified_request:
            modified_request.pop("functions")
        if "tool_choice" in modified_request:
            modified_request.pop("tool_choice")
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "drop_tools",
                "tools_dropped": True
            }
        )


# ==============================================================================
# Output Strategies
# ==============================================================================

class OutputLengthReduceExecutor(StrategyExecutor):
    """Strategy: Reduce max_tokens in response"""
    
    def execute(self, context, signals, parameters):
        reduction_factor = parameters.get("reduction_factor", 0.5)
        
        modified_request = context.request_payload.copy()
        
        if "max_tokens" in modified_request:
            original_max = modified_request["max_tokens"]
            modified_request["max_tokens"] = int(original_max * reduction_factor)
        else:
            # Default if not specified
            modified_request["max_tokens"] = 512
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "output_reduce",
                "reduction_factor": reduction_factor
            }
        )


class OutputStreamingExecutor(StrategyExecutor):
    """Strategy: Enable streaming responses"""
    
    def execute(self, context, signals, parameters):
        modified_request = context.request_payload.copy()
        modified_request["stream"] = True
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "streaming",
                "stream_enabled": True
            }
        )


# ==============================================================================
# Latency Strategies
# ==============================================================================

class LatencyQueueExecutor(StrategyExecutor):
    """Strategy: Queue request for later processing"""
    
    def execute(self, context, signals, parameters):
        queue_position = parameters.get("queue_position", 0)
        estimated_wait = parameters.get("estimated_wait_seconds", 30)
        
        return StrategyResult(
            success=True,
            response={
                "status": "queued",
                "queue_position": queue_position,
                "estimated_wait_seconds": estimated_wait,
                "retry_after": estimated_wait
            },
            metadata={
                "strategy": "queue",
                "queued": True
            }
        )


class LatencyShedExecutor(StrategyExecutor):
    """Strategy: Reject request with 503 + Retry-After"""
    
    def execute(self, context, signals, parameters):
        retry_after = parameters.get("retry_after_seconds", 60)
        
        return StrategyResult(
            success=False,
            response={
                "status": "rejected",
                "error": "Service temporarily overloaded",
                "retry_after": retry_after,
                "http_status": 503
            },
            error="load_shed",
            metadata={
                "strategy": "shed",
                "retry_after_seconds": retry_after
            }
        )


class LatencyTimeoutReduceExecutor(StrategyExecutor):
    """Strategy: Reduce internal timeout to fail fast"""
    
    def execute(self, context, signals, parameters):
        modified_request = context.request_payload.copy()
        
        # Reduce timeout (if supported by underlying API)
        if "timeout" in modified_request:
            modified_request["timeout"] = min(
                modified_request["timeout"],
                context.timeout_sla_seconds * 0.5
            )
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "timeout_reduce",
                "reduced_timeout": True
            }
        )


# ==============================================================================
# Cost Strategies
# ==============================================================================

class CostLimitRejectExecutor(StrategyExecutor):
    """Strategy: Reject request exceeding cost limits"""
    
    def execute(self, context, signals, parameters):
        limit = parameters.get("limit")
        estimated = parameters.get("estimated")
        
        return StrategyResult(
            success=False,
            response={
                "status": "rejected",
                "error": f"Request exceeds cost limit (${limit:.4f})",
                "estimated_cost": estimated,
                "limit": limit,
                "http_status": 402
            },
            error="cost_limit",
            metadata={
                "strategy": "cost_reject",
                "limit": limit,
                "estimated": estimated
            }
        )


class CostBudgetThrottleExecutor(StrategyExecutor):
    """Strategy: Rate-limit based on spend"""
    
    def execute(self, context, signals, parameters):
        # Similar to queue, but for cost reasons
        return StrategyResult(
            success=False,
            response={
                "status": "throttled",
                "error": "Monthly budget limit approaching",
                "retry_after": 3600,  # Retry in 1 hour
                "http_status": 429
            },
            error="budget_throttle",
            metadata={
                "strategy": "cost_throttle"
            }
        )


# ==============================================================================
# Feature Strategies
# ==============================================================================

class FeatureDisableExecutor(StrategyExecutor):
    """Strategy: Disable non-critical features"""
    
    def execute(self, context, signals, parameters):
        modified_request = context.request_payload.copy()
        
        # Disable optional features
        features_disabled = []
        if "response_format" in modified_request:
            modified_request.pop("response_format")
            features_disabled.append("response_format")
        
        if "logprobs" in modified_request:
            modified_request.pop("logprobs")
            features_disabled.append("logprobs")
        
        return StrategyResult(
            success=True,
            modified_request=modified_request,
            metadata={
                "strategy": "feature_disable",
                "features_disabled": features_disabled
            }
        )


class FeatureGateCheckExecutor(StrategyExecutor):
    """Strategy: Check feature flags before allowing"""
    
    def execute(self, context, signals, parameters):
        # In production, query feature flag service
        # For now, allow all features
        return StrategyResult(
            success=True,
            modified_request=context.request_payload.copy(),
            metadata={
                "strategy": "feature_gate",
                "all_features_allowed": True
            }
        )


# ==============================================================================
# Fail-Secure Strategies
# ==============================================================================

class AuthFailSecureExecutor(StrategyExecutor):
    """Strategy: Reject request when auth service unavailable"""
    
    def execute(self, context, signals, parameters):
        return StrategyResult(
            success=False,
            response={
                "status": "rejected",
                "error": "Authentication service unavailable",
                "http_status": 503
            },
            error="auth_fail_secure",
            metadata={
                "strategy": "auth_fail_secure",
                "reason": "auth_service_unavailable"
            }
        )


class AuditFailSecureExecutor(StrategyExecutor):
    """Strategy: Reject request when audit trail cannot be guaranteed"""
    
    def execute(self, context, signals, parameters):
        return StrategyResult(
            success=False,
            response={
                "status": "rejected",
                "error": "Audit service unavailable for compliance-required request",
                "http_status": 503
            },
            error="audit_fail_secure",
            metadata={
                "strategy": "audit_fail_secure",
                "reason": "audit_trail_required"
            }
        )


class HardStopExecutor(StrategyExecutor):
    """Strategy: Hard rejection (no further degradation possible)"""
    
    def execute(self, context, signals, parameters):
        return StrategyResult(
            success=False,
            response={
                "status": "failed",
                "error": "Service unavailable",
                "http_status": 503
            },
            error="hard_stop",
            metadata={
                "strategy": "hard_stop",
                "reason": "all_fallbacks_exhausted"
            }
        )


# ==============================================================================
# Strategy Registry
# ==============================================================================

STRATEGY_EXECUTORS: Dict[StrategyType, type] = {
    StrategyType.MODEL_SWITCH_CACHE: ModelSwitchCacheExecutor,
    StrategyType.MODEL_SWITCH_FALLBACK: ModelSwitchFallbackExecutor,
    
    StrategyType.CONTEXT_TRUNCATE: ContextTruncateExecutor,
    StrategyType.CONTEXT_SUMMARIZE: ContextCompressionExecutor,  # Map SUMMARIZE to COMPRESSION
    
    StrategyType.OUTPUT_LENGTH_REDUCE: OutputLengthReduceExecutor,
    StrategyType.OUTPUT_STREAM_PARTIAL: OutputStreamingExecutor,
    
    StrategyType.LATENCY_QUEUE: LatencyQueueExecutor,
    StrategyType.LATENCY_SHED: LatencyShedExecutor,
    
    StrategyType.COST_LIMIT_REJECT: CostLimitRejectExecutor,
    StrategyType.COST_OPTIMIZE_COMPRESS: CostBudgetThrottleExecutor,  # Map COMPRESS to THROTTLE
    
    StrategyType.FEATURE_DISABLE_OPTIONAL: FeatureDisableExecutor,
    StrategyType.PLUGIN_DISABLE: FeatureGateCheckExecutor,  # Map PLUGIN to GATE
    
    StrategyType.AUTH_FAIL_SECURE: AuthFailSecureExecutor,
    StrategyType.AUDIT_FAIL_SECURE: AuditFailSecureExecutor,
    StrategyType.HARD_STOP: HardStopExecutor,
}


def get_executor(strategy: StrategyType, config: EngineConfig) -> StrategyExecutor:
    """Get executor instance for a strategy"""
    executor_class = STRATEGY_EXECUTORS.get(strategy)
    if not executor_class:
        raise ValueError(f"Unknown strategy: {strategy}")
    return executor_class(config)
