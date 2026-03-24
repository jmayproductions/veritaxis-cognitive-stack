# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Centralized Configuration Manager
# ═══════════════════════════════════════════════════════════════════════════════
# Provides a unified configuration system with hierarchical overrides:
# Environment variables > YAML files > Defaults
# ═══════════════════════════════════════════════════════════════════════════════

"""
Centralized Configuration Manager

This module provides a singleton configuration manager that loads settings from:
1. Environment variables (S_TIER_* prefix) - Highest priority
2. YAML configuration files (.s_tier.yaml, s_tier.yaml)
3. .env files (python-dotenv support)
4. Default values - Lowest priority

Features:
- Type-safe configuration with pydantic validation
- Hot-reload capability for YAML configs
- Environment variable overrides with S_TIER_* prefix
- Nested configuration access via dot notation
- Configuration validation at startup
- Export current configuration to YAML

Usage:
    from mayskull.core.core.config_manager import get_config, ConfigManager
    
    # Get configuration instance
    config = get_config()
    
    # Access configuration values
    api_key = config.get("providers.openai.api_key")
    max_tokens = config.get("providers.openai.max_tokens", default=2000)
    
    # Load custom config file
    config.load_yaml("custom_config.yaml")
    
    # Export current configuration
    config.export_yaml("current_config.yaml")
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional, Union, List
from pydantic import BaseModel, Field, field_validator, model_validator
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# Configuration Models
# ═══════════════════════════════════════════════════════════════════════════════

class ProviderConfig(BaseModel):
    """Configuration for LLM providers."""
    api_key: Optional[str] = Field(default=None, description="API key for the provider")
    api_base: Optional[str] = Field(default=None, description="Base URL for API requests")
    max_tokens: int = Field(default=2000, ge=1, le=128000, description="Maximum tokens per request")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    timeout: int = Field(default=60, ge=1, le=600, description="Request timeout in seconds")
    max_retries: int = Field(default=3, ge=0, le=10, description="Maximum retry attempts")
    retry_delay: float = Field(default=1.0, ge=0.1, le=60.0, description="Delay between retries")
    
    @field_validator("api_key")
    @classmethod
    def validate_api_key(cls, v: Optional[str]) -> Optional[str]:
        """Validate API key format."""
        if v and len(v) < 10:
            logger.warning("API key appears to be too short")
        return v


class OpenAIConfig(ProviderConfig):
    """OpenAI-specific configuration."""
    model: str = Field(default="gpt-4", description="Model name")
    max_tokens: int = Field(default=4000, ge=1, le=128000, description="Maximum tokens per request")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0, description="Sampling temperature")
    organization: Optional[str] = Field(default=None, description="OpenAI organization ID")


class AnthropicConfig(ProviderConfig):
    """Anthropic-specific configuration."""
    model: str = Field(default="claude-3-5-sonnet-20241022", description="Model name")


class ProvidersConfig(BaseModel):
    """Configuration for all LLM providers."""
    openai: OpenAIConfig = Field(default_factory=OpenAIConfig)
    anthropic: AnthropicConfig = Field(default_factory=AnthropicConfig)


class CacheConfig(BaseModel):
    """Configuration for caching systems."""
    enabled: bool = Field(default=True, description="Enable caching")
    type: str = Field(default="memory", description="Cache backend: memory, redis, disk")
    ttl: int = Field(default=3600, ge=0, description="Time to live in seconds")
    max_size: int = Field(default=1000, ge=1, description="Maximum cache entries")
    redis_url: Optional[str] = Field(default=None, description="Redis connection URL")
    disk_path: Optional[str] = Field(default=".cache", description="Disk cache directory")


class ObservabilityConfig(BaseModel):
    """Configuration for observability features."""
    enabled: bool = Field(default=True, description="Enable observability")
    log_level: str = Field(default="INFO", description="Logging level")
    metrics_enabled: bool = Field(default=True, description="Enable metrics collection")
    tracing_enabled: bool = Field(default=False, description="Enable distributed tracing")
    prometheus_port: int = Field(default=9090, ge=1024, le=65535, description="Prometheus metrics port")
    otlp_endpoint: Optional[str] = Field(default=None, description="OpenTelemetry collector endpoint")


class SecurityConfig(BaseModel):
    """Configuration for security features."""
    api_key_rotation: bool = Field(default=False, description="Enable automatic API key rotation")
    encryption_enabled: bool = Field(default=False, description="Enable data encryption at rest")
    pii_detection: bool = Field(default=True, description="Enable PII detection and redaction")
    audit_logging: bool = Field(default=True, description="Enable audit logging")
    rate_limiting: bool = Field(default=True, description="Enable rate limiting")
    max_requests_per_minute: int = Field(default=60, ge=1, description="Maximum requests per minute")


class PerformanceConfig(BaseModel):
    """Configuration for performance settings."""
    max_workers: int = Field(default=4, ge=1, le=32, description="Maximum concurrent workers")
    batch_size: int = Field(default=10, ge=1, le=1000, description="Default batch size")
    connection_pool_size: int = Field(default=10, ge=1, le=100, description="HTTP connection pool size")
    enable_async: bool = Field(default=True, description="Enable async processing")


class FrameworkConfig(BaseModel):
    """Root configuration model."""
    environment: str = Field(default="development", description="Environment: development, staging, production")
    providers: ProvidersConfig = Field(default_factory=ProvidersConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    observability: ObservabilityConfig = Field(default_factory=ObservabilityConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    
    @model_validator(mode='after')
    def validate_config(self) -> 'FrameworkConfig':
        """Cross-field validation."""
        # Warn if Redis backend selected but no URL provided
        if self.cache.type == "redis" and not self.cache.redis_url:
            logger.warning("Redis cache backend selected but redis_url not provided")
        
        # Warn if tracing enabled but no OTLP endpoint
        if self.observability.tracing_enabled and not self.observability.otlp_endpoint:
            logger.warning("Tracing enabled but otlp_endpoint not provided")
        
        return self


# ═══════════════════════════════════════════════════════════════════════════════
# Configuration Manager
# ═══════════════════════════════════════════════════════════════════════════════

class ConfigManager:
    """
    Singleton configuration manager with hierarchical override system.
    
    Override priority (highest to lowest):
    1. Environment variables (S_TIER_*)
    2. YAML configuration files
    3. Default values
    
    Environment variable mapping:
    - S_TIER_PROVIDERS_OPENAI_API_KEY -> providers.openai.api_key
    - S_TIER_CACHE_ENABLED -> cache.enabled
    - S_TIER_OBSERVABILITY_LOG_LEVEL -> observability.log_level
    """
    
    _instance: Optional['ConfigManager'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'ConfigManager':
        """Singleton pattern - ensure only one instance exists."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize configuration manager."""
        if self._initialized:
            return
        
        self._config: FrameworkConfig = FrameworkConfig()
        self._extra_config: Dict[str, Any] = {}  # Store arbitrary runtime config values
        self._config_files: List[Path] = []
        self._env_prefix = "S_TIER_"
        
        # Load configurations in order of priority (lowest to highest)
        self._load_defaults()
        self._load_dotenv()
        self._load_yaml_files()
        self._load_environment_variables()
        
        self._initialized = True
        logger.info("[OK] Configuration manager initialized")
    
    def _load_defaults(self) -> None:
        """Load default configuration values."""
        # Defaults are already set in pydantic models
        logger.debug("Loaded default configuration values")
    
    def _load_dotenv(self) -> None:
        """Load environment variables from .env file."""
        env_paths = [
            Path.cwd() / ".env",
            Path.cwd() / "mayskull.core" / ".env",
            Path.home() / ".s_tier" / ".env",
        ]
        
        for env_path in env_paths:
            if env_path.exists():
                load_dotenv(env_path, override=False)
                logger.info(f"[OK] Loaded environment variables from {env_path}")
                break
    
    def _load_yaml_files(self) -> None:
        """Load configuration from YAML files."""
        config_paths = [
            Path.cwd() / ".s_tier.yaml",
            Path.cwd() / "s_tier.yaml",
            Path.cwd() / "mayskull.core" / "config.yaml",
            Path.home() / ".s_tier" / "config.yaml",
        ]
        
        for config_path in config_paths:
            if config_path.exists():
                try:
                    self.load_yaml(config_path)
                except Exception as e:
                    logger.warning(f"[WARN] Failed to load {config_path}: {e}")
    
    def _load_environment_variables(self) -> None:
        """Load configuration from environment variables with S_TIER_ prefix."""
        env_overrides = {}
        
        for key, value in os.environ.items():
            if key.startswith(self._env_prefix):
                # Convert S_TIER_PROVIDERS_OPENAI_API_KEY -> providers.openai.api_key
                # This is more complex because field names can contain underscores
                env_suffix = key[len(self._env_prefix):]
                config_path = self._env_suffix_to_config_path(env_suffix)
                if config_path:
                    self._set_nested_value(env_overrides, config_path, value)
        
        if env_overrides:
            self._merge_config(env_overrides)
            logger.info(f"[OK] Loaded {len(env_overrides)} environment variable overrides")
    
    def _env_suffix_to_config_path(self, suffix: str) -> Optional[str]:
        """
        Convert environment variable suffix to configuration path.
        
        For example:
        - PROVIDERS_OPENAI_API_KEY -> providers.openai.api_key
        - CACHE_TYPE -> cache.type
        - PROVIDERS_OPENAI_MAX_TOKENS -> providers.openai.max_tokens
        
        This uses the actual field names from the models to determine where to split.
        """
        # Split by underscore and convert to lowercase
        parts = [p.lower() for p in suffix.split("_")]
        
        # Try to match field names from the schema
        def find_path(config_model, remaining_parts, current_path=[]):
            if not remaining_parts:
                return current_path
            
            # Get the fields of the current model
            if hasattr(config_model, 'model_fields'):
                fields = config_model.model_fields
            else:
                return None
            
            # Try to match remaining parts with field names (greedy match)
            # We want to consume as many parts as possible for each field
            for field_name in fields:
                field_name_lower = field_name.lower()
                
                # Try different lengths of remaining_parts
                for num_parts in range(len(remaining_parts), 0, -1):
                    # Join the first num_parts with underscores and compare
                    joined = "_".join(remaining_parts[:num_parts])
                    if joined == field_name_lower:
                        # Found a matching field!
                        new_path = current_path + [field_name]
                        
                        # If there are more parts, recurse into the field type
                        if len(remaining_parts) > num_parts:
                            field_type = fields[field_name].annotation
                            # Handle Optional types
                            if hasattr(field_type, '__origin__'):
                                if field_type.__origin__ is Union:
                                    # Get the non-None type
                                    field_type = next((t for t in field_type.__args__ if t is not type(None)), field_type)
                            
                            result = find_path(field_type, remaining_parts[num_parts:], new_path)
                            if result is not None:
                                return result
                        else:
                            # No more parts, return the path
                            return new_path
            
            return None
        
        path = find_path(FrameworkConfig, parts)
        if path:
            return ".".join(path)
        
        # Fallback: just do simple lowercase conversion if no matching fields found
        return suffix.lower().replace("_", ".")
    
    def _set_nested_value(self, config: Dict[str, Any], path: str, value: str) -> None:
        """Set a nested configuration value using dot notation."""
        keys = path.split(".")
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Type conversion
        final_key = keys[-1]
        if value.lower() in ("true", "false"):
            current[final_key] = value.lower() == "true"
        elif value.isdigit():
            current[final_key] = int(value)
        elif self._is_float(value):
            current[final_key] = float(value)
        else:
            current[final_key] = value
    
    @staticmethod
    def _is_float(value: str) -> bool:
        """Check if string represents a float."""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def _merge_config(self, overrides: Dict[str, Any]) -> None:
        """Merge override configuration into existing config."""
        try:
            # Convert current config to dict
            current_dict = self._config.model_dump()
            
            # Deep merge
            merged = self._deep_merge(current_dict, overrides)
            
            # Check for fields that would be dropped by Pydantic
            # Extract any top-level keys that aren't in the schema
            schema_keys = set(FrameworkConfig.model_fields.keys())
            extra_keys = {k: v for k, v in merged.items() if k not in schema_keys}
            
            # Store extra keys in _extra_config as dotted paths
            def flatten_extra(d, prefix=""):
                for k, v in d.items():
                    full_path = f"{prefix}.{k}" if prefix else k
                    if isinstance(v, dict):
                        flatten_extra(v, full_path)
                    else:
                        self._extra_config[full_path] = v
            
            flatten_extra(extra_keys)
            
            # Remove extra keys from merged dict before validation
            for key in extra_keys:
                del merged[key]
            
            # Validate and recreate config
            self._config = FrameworkConfig(**merged)
        except Exception as e:
            logger.error(f"[ERROR] Failed to merge configuration: {e}")
            raise
    
    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two dictionaries."""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def load_yaml(self, path: Union[str, Path]) -> None:
        """
        Load configuration from a YAML file.
        
        Args:
            path: Path to YAML configuration file
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If YAML is invalid
        """
        path = Path(path)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
        
        if config_data:
            self._merge_config(config_data)
            self._config_files.append(path)
            logger.info(f"[OK] Loaded configuration from {path}")
    
    def get(self, path: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.
        
        Args:
            path: Dot-separated path to configuration value (e.g., "providers.openai.api_key")
            default: Default value if path doesn't exist
            
        Returns:
            Configuration value or default
            
        Examples:
            >>> config = get_config()
            >>> api_key = config.get("providers.openai.api_key")
            >>> max_tokens = config.get("providers.openai.max_tokens", default=2000)
        """
        # First check extra_config for any runtime values (simple or dotted keys)
        if path in self._extra_config:
            return self._extra_config[path]
        
        # Then check the structured config via dot notation
        keys = path.split(".")
        current = self._config.model_dump()
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                # Path not found in structured config, return default
                return default
        
        return current
    
    def set(self, path: str, value: Any) -> None:
        """
        Set a configuration value using dot notation.
        
        Args:
            path: Dot-separated path to configuration value
            value: Value to set
            
        Examples:
            >>> config = get_config()
            >>> config.set("providers.openai.max_tokens", 4000)
        """
        # Try to set in structured config first if it's a known schema path
        if "." in path:
            overrides = {}
            self._set_nested_value(overrides, path, str(value))
            
            # Try to merge - this will validate against the schema
            try:
                self._merge_config(overrides)
                logger.debug(f"Set configuration: {path} = {value}")
                return
            except Exception:
                # If merging fails (path not in schema), store in extra_config
                pass
        
        # For simple keys or paths that don't match the schema, store in extra_config
        self._extra_config[path] = value
        logger.debug(f"Set configuration: {path} = {value}")
    
    def export_yaml(self, path: Union[str, Path]) -> None:
        """
        Export current configuration to a YAML file.
        
        Args:
            path: Destination file path
        """
        path = Path(path)
        
        config_dict = self._config.model_dump()
        
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"[OK] Exported configuration to {path}")
    
    def reload(self) -> None:
        """Reload all configuration sources."""
        logger.info("Reloading configuration...")
        
        # Reset to defaults
        self._config = FrameworkConfig()
        self._extra_config = {}  # Clear runtime config values
        
        # Reload in priority order
        self._load_defaults()
        self._load_dotenv()
        
        # Reload previously loaded YAML files
        config_files = self._config_files.copy()
        self._config_files.clear()
        for config_file in config_files:
            try:
                self.load_yaml(config_file)
            except Exception as e:
                logger.warning(f"[WARN] Failed to reload {config_file}: {e}")
        
        self._load_yaml_files()
        self._load_environment_variables()
        
        logger.info("[OK] Configuration reloaded")
    
    def validate(self) -> bool:
        """
        Validate current configuration.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        try:
            # Pydantic validation happens automatically during model creation
            _ = FrameworkConfig(**self._config.model_dump())
            logger.info("[OK] Configuration validation passed")
            return True
        except Exception as e:
            logger.error(f"[ERROR] Configuration validation failed: {e}")
            return False
    
    @property
    def config(self) -> FrameworkConfig:
        """Get the current configuration object."""
        return self._config
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<ConfigManager config_files={len(self._config_files)}>"


# ═══════════════════════════════════════════════════════════════════════════════
# Convenience Functions
# ═══════════════════════════════════════════════════════════════════════════════

_global_config: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """
    Get the global configuration manager instance.
    
    Returns:
        ConfigManager singleton instance
        
    Examples:
        >>> from mayskull.core.core.config_manager import get_config
        >>> config = get_config()
        >>> api_key = config.get("providers.openai.api_key")
    """
    global _global_config
    if _global_config is None:
        _global_config = ConfigManager()
    return _global_config


def reset_config() -> None:
    """
    Reset the global configuration manager.
    Useful for testing or forcing a reload.
    """
    global _global_config
    if _global_config is not None:
        ConfigManager._instance = None
        ConfigManager._initialized = False
        _global_config = None
    logger.info("[OK] Configuration manager reset")


__all__ = [
    "ConfigManager",
    "get_config",
    "reset_config",
    "FrameworkConfig",
    "ProvidersConfig",
    "OpenAIConfig",
    "AnthropicConfig",
    "CacheConfig",
    "ObservabilityConfig",
    "SecurityConfig",
    "PerformanceConfig",
]
