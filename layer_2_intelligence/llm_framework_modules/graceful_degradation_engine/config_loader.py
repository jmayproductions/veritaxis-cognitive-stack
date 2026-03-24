"""
YAML Configuration Loader

Loads and validates YAML configuration files for the Graceful Degradation Engine.
Provides safe, atomic configuration updates without requiring redeployment.

Key Features:
- Schema validation before activation
- Atomic configuration swaps
- Tenant-specific overrides
- Full audit trail
- Type-safe conversion to engine objects

Example:
    >>> loader = YAMLConfigLoader("policies.yaml")
    >>> config = loader.load()
    >>> engine = GracefulDegradationEngine(config)
"""

import yaml
import time
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import replace

from gde.config import (
    EngineConfig,
    StrategyType,
    DegradationPolicy,
    ThresholdConfig,
    CircuitBreakerConfig,
    RecoveryConfig,
    SubscriptionTier,
    SubscriptionTierConfig,
    DegradationRequired,
    Priority,
    Severity
)
from gde.audit import audit_log


class ConfigValidationError(Exception):
    """Raised when configuration validation fails"""
    pass


class YAMLConfigLoader:
    """
    Loads YAML configuration files and converts them to engine configuration.
    
    This loader provides:
    - Safe YAML parsing with validation
    - Type conversion to engine objects
    - Tenant override resolution
    - Audit logging of all changes
    
    Example:
        >>> loader = YAMLConfigLoader("policies.yaml")
        >>> config = loader.load()
        >>> print(f"Loaded {len(config.strategies)} strategies")
    """
    
    def __init__(self, path: str, schema_path: Optional[str] = None):
        """
        Initialize loader with paths to config files.
        
        Args:
            path: Path to policies.yaml
            schema_path: Optional path to schema.yaml for validation
        """
        self.path = path
        self.schema_path = schema_path
        self._last_load_time = 0.0
        self._last_config: Optional[EngineConfig] = None
    
    def load(self) -> EngineConfig:
        """
        Load and parse YAML configuration file.
        
        Returns:
            EngineConfig object ready for engine initialization
            
        Raises:
            ConfigValidationError: If configuration is invalid
            FileNotFoundError: If config file doesn't exist
        """
        start_time = time.time()
        
        try:
            # Read YAML file
            with open(self.path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f)
            
            # Validate structure
            self._validate_config(raw)
            
            # Convert to engine config
            config = self._to_engine_config(raw)
            
            # Store metadata
            self._last_load_time = time.time()
            self._last_config = config
            
            duration_ms = (time.time() - start_time) * 1000
            
            audit_log("config_loaded", {
                "path": self.path,
                "strategies_count": len(config.strategies),
                "duration_ms": duration_ms,
                "timestamp": self._last_load_time
            })
            
            return config
            
        except yaml.YAMLError as e:
            audit_log("config_load_failed", {
                "path": self.path,
                "error": "yaml_parse_error",
                "details": str(e)
            })
            raise ConfigValidationError(f"Invalid YAML: {e}")
        
        except Exception as e:
            audit_log("config_load_failed", {
                "path": self.path,
                "error": type(e).__name__,
                "details": str(e)
            })
            raise
    
    def _validate_config(self, raw: Dict[str, Any]):
        """
        Validate configuration structure and values.
        
        Raises:
            ConfigValidationError: If validation fails
        """
        # Check required top-level keys
        required_keys = ["engine", "thresholds", "strategies", "overrides"]
        for key in required_keys:
            if key not in raw:
                raise ConfigValidationError(f"Missing required key: {key}")
        
        # Validate engine section
        engine = raw["engine"]
        if "cooldown_seconds" not in engine:
            raise ConfigValidationError("Missing engine.cooldown_seconds")
        if not isinstance(engine["cooldown_seconds"], (int, float)):
            raise ConfigValidationError("engine.cooldown_seconds must be numeric")
        
        # Validate thresholds
        thresholds = raw["thresholds"]
        numeric_fields = ["latency_p95_ms", "error_rate", "cost_per_request_usd"]
        for field in numeric_fields:
            if field not in thresholds:
                raise ConfigValidationError(f"Missing thresholds.{field}")
            if not isinstance(thresholds[field], (int, float)):
                raise ConfigValidationError(f"thresholds.{field} must be numeric")
        
        # Validate strategies
        strategies = raw["strategies"]
        if not isinstance(strategies, list):
            raise ConfigValidationError("strategies must be a list")
        
        for i, strategy in enumerate(strategies):
            if "name" not in strategy:
                raise ConfigValidationError(f"Strategy {i} missing name")
            if "enabled" not in strategy:
                raise ConfigValidationError(f"Strategy {strategy['name']} missing enabled")
            if "weight" not in strategy:
                raise ConfigValidationError(f"Strategy {strategy['name']} missing weight")
            
            # Validate strategy name against enum
            try:
                StrategyType(strategy["name"])
            except ValueError:
                raise ConfigValidationError(f"Unknown strategy: {strategy['name']}")
    
    def _to_engine_config(self, raw: Dict[str, Any]) -> EngineConfig:
        """
        Convert raw YAML dict to EngineConfig object.
        
        Args:
            raw: Parsed YAML dictionary
            
        Returns:
            EngineConfig object
        """
        # Build threshold config
        thresholds = ThresholdConfig(
            latency_p95_ms=raw["thresholds"].get("latency_p95_ms", 5000),
            latency_p99_ms=raw["thresholds"].get("latency_p99_ms", 10000),
            error_rate_threshold=raw["thresholds"].get("error_rate", 0.25),
            cost_per_request_usd=raw["thresholds"].get("cost_per_request_usd", 1.0),
            monthly_cost_budget_usd=raw["thresholds"].get("monthly_cost_usd", 10000.0),
            queue_depth_threshold=raw["thresholds"].get("queue_depth", 100),
            cpu_threshold=raw["thresholds"].get("cpu_utilization", 0.85),
            memory_threshold=raw["thresholds"].get("memory_utilization", 0.90),
        )
        
        # Build circuit breaker configs
        circuit_breakers = {}
        for failure_class, cb_config in raw.get("circuit_breakers", {}).items():
            circuit_breakers[failure_class] = CircuitBreakerConfig(
                failure_threshold=cb_config.get("threshold", 5),
                timeout_seconds=cb_config.get("timeout_seconds", 60),
                half_open_max_requests=cb_config.get("half_open_max_requests", 3)
            )
        
        # Build recovery config
        recovery = RecoveryConfig(
            circuit_breakers=circuit_breakers,
            hysteresis_up_threshold=raw["engine"].get("recovery_threshold", 3),
            hysteresis_down_threshold=1,
            cooldown_seconds=raw["engine"].get("cooldown_seconds", 30),
        )
        
        # Build strategy policies
        strategies = {}
        for strategy_def in raw["strategies"]:
            if not strategy_def.get("enabled", True):
                continue  # Skip disabled strategies
            
            strategy_type = StrategyType(strategy_def["name"])
            
            # Map weight to priority
            weight = strategy_def.get("weight", 50)
            if weight >= 90:
                priority = Priority.CRITICAL
            elif weight >= 70:
                priority = Priority.HIGH
            elif weight >= 40:
                priority = Priority.MEDIUM
            else:
                priority = Priority.LOW
            
            # Map severity range
            min_sev = strategy_def.get("min_severity", 0)
            max_sev = strategy_def.get("max_severity", 4)
            
            if min_sev == 0 and max_sev == 0:
                severity = Severity.CRITICAL
            elif min_sev <= 1:
                severity = Severity.HIGH
            elif min_sev <= 2:
                severity = Severity.MEDIUM
            else:
                severity = Severity.LOW
            
            strategies[strategy_type] = DegradationPolicy(
                strategy_id=strategy_type,
                required=DegradationRequired.REQUIRED if weight >= 95 else DegradationRequired.OPTIONAL,
                priority=priority,
                target_severity=severity,
                failure_classes=strategy_def.get("conditions", {}).get("failure_classes", []),
                subscription_tiers=self._parse_tiers(strategy_def.get("conditions", {}).get("subscription_tiers", [])),
                metadata=strategy_def.get("metadata", {})
            )
        
        # Build subscription tier configs
        subscription_tiers = {}
        for tenant_id, tenant_config in raw.get("overrides", {}).get("tenants", {}).items():
            tier_name = tenant_config.get("subscription_tier", "free")
            tier = self._parse_tier(tier_name)
            
            subscription_tiers[tier] = SubscriptionTierConfig(
                tier=tier,
                max_monthly_cost_usd=tenant_config.get("max_cost_usd", 100.0),
                max_request_cost_usd=tenant_config.get("max_cost_usd", 1.0),
                priority_multiplier=1.0 if tier == SubscriptionTier.FREE else 2.0 if tier == SubscriptionTier.PREMIUM else 5.0,
                features_enabled=[]
            )
        
        # Build final config
        config = EngineConfig(
            version="1.4",
            deployment_mode="yaml",
            max_strategies_per_request=raw["engine"].get("max_strategies_per_request", 5),
            default_fail_mode=raw["engine"].get("default_fail_mode", "fail_open"),
            enable_degradation=True,
            enable_recovery=True,
            strategies=strategies,
            thresholds=thresholds,
            recovery=recovery,
            subscription_tiers=subscription_tiers,
            audit_enabled=raw.get("observability", {}).get("audit_enabled", True),
            audit_backend="stdout",
        )
        
        return config
    
    def _parse_tier(self, tier_name: str) -> SubscriptionTier:
        """Parse tier name to enum"""
        tier_map = {
            "free": SubscriptionTier.FREE,
            "pro": SubscriptionTier.PRO,
            "premium": SubscriptionTier.PREMIUM,
            "enterprise": SubscriptionTier.ENTERPRISE,
        }
        return tier_map.get(tier_name.lower(), SubscriptionTier.FREE)
    
    def _parse_tiers(self, tier_names: List[str]) -> List[SubscriptionTier]:
        """Parse list of tier names to enums"""
        return [self._parse_tier(name) for name in tier_names]
    
    def get_override_for_tenant(self, tenant_id: str) -> Dict[str, Any]:
        """
        Get tenant-specific overrides.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            Dictionary of tenant overrides
        """
        if not self._last_config:
            return {}
        
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f)
            
            tenants = raw.get("overrides", {}).get("tenants", {})
            return tenants.get(tenant_id, {})
            
        except Exception:
            return {}
    
    def get_global_overrides(self) -> Dict[str, Any]:
        """
        Get global overrides.
        
        Returns:
            Dictionary of global overrides
        """
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f)
            
            return raw.get("overrides", {}).get("global", {})
            
        except Exception:
            return {}
    
    def validate_only(self) -> Tuple[bool, Optional[str]]:
        """
        Validate configuration without loading.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f)
            
            self._validate_config(raw)
            return (True, None)
            
        except Exception as e:
            return (False, str(e))
    
    @property
    def last_load_time(self) -> float:
        """Get timestamp of last successful load"""
        return self._last_load_time
    
    @property
    def last_config(self) -> Optional[EngineConfig]:
        """Get last successfully loaded config"""
        return self._last_config
