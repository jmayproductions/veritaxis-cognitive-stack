"""
Configuration and Policy Management

Defines all configuration structures, severity levels, and policy definitions
for the Graceful Degradation Engine.
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional, Set


class Severity(Enum):
    """Failure severity tiers (P0-P4)"""
    P0 = 0  # Service-level guarantee broken
    P1 = 1  # Significant feature degradation
    P2 = 2  # Marginal user experience impact
    P3 = 3  # No direct user impact
    P4 = 4  # Cosmetic or non-critical


class Priority(Enum):
    """Request priority for queueing and load shedding"""
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


class SubscriptionTier(Enum):
    """User subscription tiers"""
    FREE = "FREE"
    BASIC = "BASIC"
    PREMIUM = "PREMIUM"
    ENTERPRISE = "ENTERPRISE"


class StrategyType(Enum):
    """Available degradation strategies"""
    MODEL_SWITCH_FALLBACK = "model_switch_fallback"
    MODEL_SWITCH_CACHE = "model_switch_cache"
    CONTEXT_TRUNCATE = "context_truncate"
    CONTEXT_SUMMARIZE = "context_summarize"
    OUTPUT_LENGTH_REDUCE = "output_length_reduce"
    OUTPUT_SIMPLIFY_FORMAT = "output_simplify_format"
    FEATURE_DISABLE_OPTIONAL = "feature_disable_optional"
    PLUGIN_DISABLE = "plugin_disable"
    LATENCY_QUEUE = "latency_queue"
    LATENCY_SHED = "latency_shed"
    COST_LIMIT_REJECT = "cost_limit_reject"
    COST_OPTIMIZE_COMPRESS = "cost_optimize_compress"
    CACHE_STALE = "cache_stale"
    HUMAN_ESCALATE_QUEUE = "human_escalate_queue"
    HUMAN_ESCALATE_FAILOPEN = "human_escalate_failopen"
    HARD_STOP = "hard_stop"
    OUTPUT_STREAM_PARTIAL = "output_stream_partial"
    AUTH_FAIL_SECURE = "auth_fail_secure"
    TRANSACTION_ROLLBACK = "transaction_rollback"
    AUDIT_FAIL_SECURE = "audit_fail_secure"


class DegradationRequired(Enum):
    """Whether degradation is required, optional, or forbidden"""
    REQUIRED = "REQUIRED"
    OPTIONAL = "OPTIONAL"
    FORBIDDEN = "FORBIDDEN"


@dataclass
class DegradationPolicy:
    """Policy configuration for a degradation strategy"""
    enabled: bool
    priority: int  # Lower = higher priority (evaluated first)
    reversible: bool  # AUTO, MANUAL, or NEVER
    parameters: Dict[str, any] = field(default_factory=dict)


@dataclass
class ModelEndpoint:
    """Configuration for a model endpoint"""
    name: str
    url: str
    provider: str  # openai, anthropic, custom
    api_key_env: str
    default_timeout: int
    rate_limit_rpm: Optional[int] = None
    max_tokens: int = 8192
    cost_per_1k_tokens: float = 0.01


@dataclass
class FeatureDefinition:
    """Configuration for an optional feature"""
    name: str
    optional: bool
    service_name: str
    timeout_seconds: int
    required_tier: SubscriptionTier = SubscriptionTier.FREE


@dataclass
class HealthCheckConfig:
    """Health check configuration for a service"""
    name: str
    type: str  # http, tcp, custom
    endpoint: Optional[str] = None
    method: str = "GET"
    expected_status: int = 200
    headers: Dict[str, str] = field(default_factory=dict)
    timeout_seconds: int = 2
    interval_seconds: int = 5
    consecutive_failures_threshold: int = 3


@dataclass
class ThresholdConfig:
    """System threshold configuration"""
    # Model health
    model_max_latency_p99_ms: int = 5000
    model_max_consecutive_failures: int = 5
    
    # Capacity
    max_throughput_rps: int = 1000
    queue_max_size: int = 5000
    queue_high_watermark: float = 0.8
    queue_low_watermark: float = 0.5
    
    # Latency
    default_timeout_sla_seconds: int = 10
    timeout_warning_threshold: float = 0.7
    timeout_critical_threshold: float = 0.9
    
    # Cost
    default_per_request_limit_usd: float = 1.0
    default_monthly_limit_usd: float = 1000.0
    cost_warning_threshold: float = 0.8


@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration"""
    failure_threshold: int = 5
    failure_window_seconds: int = 60
    cooldown_seconds: int = 300
    half_open_timeout_seconds: int = 10
    max_cooldown_seconds: int = 1800
    exponential_backoff: bool = True


@dataclass
class RecoveryConfig:
    """Recovery behavior configuration"""
    enabled: bool = True
    circuit_breaker: CircuitBreakerConfig = field(default_factory=CircuitBreakerConfig)
    model_failback_delay_seconds: int = 60
    feature_reenable_delay_seconds: int = 120
    load_shedding_threshold_down_percent: float = 0.8


@dataclass
class SubscriptionTierConfig:
    """Configuration per subscription tier"""
    tier: SubscriptionTier
    cost_limit_monthly_usd: float
    cost_limit_per_request_usd: float
    max_wait_tolerance_seconds: int
    allow_fallback_models: bool
    allow_human_review: bool
    priority: Priority


@dataclass
class EngineConfig:
    """Complete engine configuration"""
    # Deployment
    version: str = "1.0"
    deployment_mode: str = "middleware"  # middleware, sidecar, gateway, agent
    
    # Behavior
    max_strategies_per_request: int = 5
    default_fail_mode: str = "fail_open"  # fail_open or fail_secure
    enable_degradation: bool = True
    enable_recovery: bool = True
    
    # Models
    models: Dict[str, ModelEndpoint] = field(default_factory=dict)
    primary_model: str = "gpt-4"
    fallback_model: str = "gpt-3.5-turbo"
    
    # Features
    features: Dict[str, FeatureDefinition] = field(default_factory=dict)
    
    # Health checks
    health_checks: List[HealthCheckConfig] = field(default_factory=list)
    
    # Strategies
    strategies: Dict[StrategyType, DegradationPolicy] = field(default_factory=dict)
    
    # Thresholds
    thresholds: ThresholdConfig = field(default_factory=ThresholdConfig)
    
    # Recovery
    recovery: RecoveryConfig = field(default_factory=RecoveryConfig)
    
    # Subscription tiers
    subscription_tiers: Dict[SubscriptionTier, SubscriptionTierConfig] = field(default_factory=dict)
    
    # Audit
    audit_enabled: bool = True
    audit_backend: str = "stdout"  # stdout, file, elasticsearch, loki
    log_level: str = "INFO"
    
    # User communication
    inject_headers: bool = True
    inject_response_metadata: bool = True
    
    @classmethod
    def default_config(cls) -> "EngineConfig":
        """Create default configuration with safe defaults"""
        config = cls()
        
        # Default models
        config.models = {
            "gpt-4": ModelEndpoint(
                name="gpt-4",
                url="https://api.openai.com/v1/chat/completions",
                provider="openai",
                api_key_env="OPENAI_API_KEY",
                default_timeout=30,
                rate_limit_rpm=500,
                max_tokens=8192,
                cost_per_1k_tokens=0.03,
            ),
            "gpt-3.5-turbo": ModelEndpoint(
                name="gpt-3.5-turbo",
                url="https://api.openai.com/v1/chat/completions",
                provider="openai",
                api_key_env="OPENAI_API_KEY",
                default_timeout=20,
                rate_limit_rpm=3000,
                max_tokens=4096,
                cost_per_1k_tokens=0.001,
            ),
        }
        
        # Default strategies (essential only)
        config.strategies = {
            StrategyType.AUTH_FAIL_SECURE: DegradationPolicy(
                enabled=True, priority=1, reversible=False
            ),
            StrategyType.COST_LIMIT_REJECT: DegradationPolicy(
                enabled=True, priority=5, reversible=False
            ),
            StrategyType.MODEL_SWITCH_FALLBACK: DegradationPolicy(
                enabled=True, priority=10, reversible=True
            ),
            StrategyType.CONTEXT_TRUNCATE: DegradationPolicy(
                enabled=True, priority=30, reversible=False
            ),
            StrategyType.LATENCY_SHED: DegradationPolicy(
                enabled=True, priority=90, reversible=True
            ),
            StrategyType.HARD_STOP: DegradationPolicy(
                enabled=True, priority=100, reversible=False
            ),
        }
        
        # Default subscription tiers
        config.subscription_tiers = {
            SubscriptionTier.FREE: SubscriptionTierConfig(
                tier=SubscriptionTier.FREE,
                cost_limit_monthly_usd=10.0,
                cost_limit_per_request_usd=0.1,
                max_wait_tolerance_seconds=60,
                allow_fallback_models=True,
                allow_human_review=False,
                priority=Priority.LOW,
            ),
            SubscriptionTier.BASIC: SubscriptionTierConfig(
                tier=SubscriptionTier.BASIC,
                cost_limit_monthly_usd=100.0,
                cost_limit_per_request_usd=0.5,
                max_wait_tolerance_seconds=30,
                allow_fallback_models=True,
                allow_human_review=False,
                priority=Priority.NORMAL,
            ),
            SubscriptionTier.PREMIUM: SubscriptionTierConfig(
                tier=SubscriptionTier.PREMIUM,
                cost_limit_monthly_usd=1000.0,
                cost_limit_per_request_usd=2.0,
                max_wait_tolerance_seconds=10,
                allow_fallback_models=True,
                allow_human_review=True,
                priority=Priority.HIGH,
            ),
            SubscriptionTier.ENTERPRISE: SubscriptionTierConfig(
                tier=SubscriptionTier.ENTERPRISE,
                cost_limit_monthly_usd=10000.0,
                cost_limit_per_request_usd=10.0,
                max_wait_tolerance_seconds=5,
                allow_fallback_models=False,
                allow_human_review=True,
                priority=Priority.CRITICAL,
            ),
        }
        
        return config
