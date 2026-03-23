# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Degraded Mode Executor
# ═══════════════════════════════════════════════════════════════════════════════
# Executes in degraded mode when full functionality unavailable.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import BaseModule, Result, Ok, Err, CoreException


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class DegradationLevel(Enum):
    """Levels of system degradation."""
    FULL = auto()           # All features available
    REDUCED = auto()        # Some features disabled
    MINIMAL = auto()        # Core features only
    EMERGENCY = auto()      # Bare minimum functionality
    OFFLINE = auto()        # No external calls


class FeatureFlag(Enum):
    """Features that can be degraded."""
    LLM_CALLS = auto()
    TOOL_EXECUTION = auto()
    MEMORY_PERSISTENCE = auto()
    VECTOR_SEARCH = auto()
    STREAMING = auto()
    MULTI_AGENT = auto()
    PLUGINS = auto()
    TELEMETRY = auto()


@dataclass
class DegradedModeConfig:
    """Configuration for degraded mode."""
    # Level configurations
    level_features: Dict[DegradationLevel, Set[FeatureFlag]] = field(default_factory=lambda: {
        DegradationLevel.FULL: {f for f in FeatureFlag},
        DegradationLevel.REDUCED: {
            FeatureFlag.LLM_CALLS,
            FeatureFlag.TOOL_EXECUTION,
            FeatureFlag.MEMORY_PERSISTENCE,
        },
        DegradationLevel.MINIMAL: {
            FeatureFlag.LLM_CALLS,
        },
        DegradationLevel.EMERGENCY: set(),
        DegradationLevel.OFFLINE: set(),
    })
    
    # Fallback behaviors
    fallback_responses: Dict[str, str] = field(default_factory=lambda: {
        "llm": "I'm currently operating in degraded mode. Please try again later.",
        "tool": "Tool execution is temporarily unavailable.",
        "memory": "Memory operations are limited.",
    })
    
    # Auto-recovery
    auto_recovery_check_interval: timedelta = field(default_factory=lambda: timedelta(minutes=5))
    auto_recovery_enabled: bool = True


@dataclass
class DegradationMetrics:
    """Metrics for degraded mode."""
    current_level: DegradationLevel = DegradationLevel.FULL
    level_changes: List[Dict[str, Any]] = field(default_factory=list)
    requests_handled: int = 0
    requests_degraded: int = 0
    feature_unavailable_count: Dict[str, int] = field(default_factory=dict)
    time_in_degraded_mode: timedelta = field(default_factory=lambda: timedelta())


# ═══════════════════════════════════════════════════════════════════════════════
# DEGRADED MODE EXECUTOR
# ═══════════════════════════════════════════════════════════════════════════════

class DegradedModeExecutor(BaseModule):
    """
    Executes requests in degraded mode.
    
    Provides:
    - Feature flag management
    - Graceful degradation
    - Fallback responses
    - Auto-recovery
    
    Example:
        executor = DegradedModeExecutor()
        
        # Check feature availability
        if executor.is_feature_available(FeatureFlag.LLM_CALLS):
            result = await call_llm()
        else:
            result = executor.get_fallback_response("llm")
        
        # Force degradation
        executor.degrade_to(DegradationLevel.MINIMAL)
    """
    
    MODULE_NAME: ClassVar[str] = "DegradedModeExecutor"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"degraded_mode", "graceful_degradation"}
    
    def __init__(
        self,
        config: Optional[DegradedModeConfig] = None,
        **kwargs,
    ):
        """
        Initialize degraded mode executor.
        
        Args:
            config: Configuration
            **kwargs: BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._config = config or DegradedModeConfig()
        self._metrics = DegradationMetrics()
        self._degraded_since: Optional[datetime] = None
        
        # Feature handlers
        self._feature_handlers: Dict[FeatureFlag, Callable[..., Any]] = {}
        self._fallback_handlers: Dict[FeatureFlag, Callable[..., Any]] = {}
        
        # Listeners
        self._level_listeners: List[Callable[[DegradationLevel, DegradationLevel], None]] = []
    
    @property
    def current_level(self) -> DegradationLevel:
        """Get current degradation level."""
        return self._metrics.current_level
    
    @property
    def metrics(self) -> DegradationMetrics:
        """Get degradation metrics."""
        return self._metrics
    
    def is_feature_available(self, feature: FeatureFlag) -> bool:
        """Check if a feature is available at current level."""
        available_features = self._config.level_features.get(
            self._metrics.current_level,
            set(),
        )
        return feature in available_features
    
    def get_available_features(self) -> Set[FeatureFlag]:
        """Get all available features at current level."""
        return self._config.level_features.get(
            self._metrics.current_level,
            set(),
        ).copy()
    
    def add_level_listener(
        self,
        listener: Callable[[DegradationLevel, DegradationLevel], None],
    ) -> None:
        """Add a level change listener."""
        self._level_listeners.append(listener)
    
    def register_feature_handler(
        self,
        feature: FeatureFlag,
        handler: Callable[..., T],
        fallback: Optional[Callable[..., T]] = None,
    ) -> None:
        """
        Register handlers for a feature.
        
        Args:
            feature: Feature flag
            handler: Normal handler
            fallback: Fallback handler when feature unavailable
        """
        self._feature_handlers[feature] = handler
        if fallback:
            self._fallback_handlers[feature] = fallback
    
    def degrade_to(self, level: DegradationLevel) -> None:
        """
        Manually set degradation level.
        
        Args:
            level: Target level
        """
        if level == self._metrics.current_level:
            return
        
        old_level = self._metrics.current_level
        self._metrics.current_level = level
        
        self._metrics.level_changes.append({
            "from": old_level.name,
            "to": level.name,
            "timestamp": datetime.utcnow().isoformat(),
            "reason": "manual",
        })
        
        # Track degraded mode time
        if level != DegradationLevel.FULL:
            if self._degraded_since is None:
                self._degraded_since = datetime.utcnow()
        else:
            if self._degraded_since:
                elapsed = datetime.utcnow() - self._degraded_since
                self._metrics.time_in_degraded_mode += elapsed
                self._degraded_since = None
        
        self._logger.warning(f"Degradation level: {old_level.name} -> {level.name}")
        
        # Notify listeners
        for listener in self._level_listeners:
            try:
                listener(old_level, level)
            except Exception:
                pass
    
    def recover(self) -> None:
        """Attempt to recover to full functionality."""
        self.degrade_to(DegradationLevel.FULL)
    
    def get_fallback_response(self, key: str) -> str:
        """Get a fallback response."""
        return self._config.fallback_responses.get(
            key,
            "Service temporarily unavailable.",
        )
    
    async def execute_feature(
        self,
        feature: FeatureFlag,
        *args,
        **kwargs,
    ) -> Result[Any, Exception]:
        """
        Execute a feature with degradation handling.
        
        Args:
            feature: Feature to execute
            *args: Arguments
            **kwargs: Keyword arguments
            
        Returns:
            Result from handler or fallback
        """
        self._metrics.requests_handled += 1
        
        if self.is_feature_available(feature):
            # Feature available - use normal handler
            handler = self._feature_handlers.get(feature)
            if handler:
                try:
                    result = handler(*args, **kwargs)
                    if hasattr(result, '__await__'):
                        result = await result
                    return Ok(result)
                except Exception as e:
                    return Err(e)
            return Err(CoreException(f"No handler for feature: {feature.name}"))
        
        # Feature not available - use fallback
        self._metrics.requests_degraded += 1
        
        # Track unavailability
        feature_name = feature.name
        self._metrics.feature_unavailable_count[feature_name] = (
            self._metrics.feature_unavailable_count.get(feature_name, 0) + 1
        )
        
        fallback = self._fallback_handlers.get(feature)
        if fallback:
            try:
                result = fallback(*args, **kwargs)
                if hasattr(result, '__await__'):
                    result = await result
                return Ok(result)
            except Exception as e:
                return Err(e)
        
        # Return generic fallback
        return Err(CoreException(
            f"Feature {feature.name} unavailable at {self._metrics.current_level.name} level"
        ))
    
    async def execute_with_degradation(
        self,
        func: Callable[..., T],
        *args,
        fallback_value: Optional[T] = None,
        required_features: Optional[Set[FeatureFlag]] = None,
        **kwargs,
    ) -> Result[T, Exception]:
        """
        Execute function with automatic degradation.
        
        Args:
            func: Function to execute
            *args: Arguments
            fallback_value: Value to return if degraded
            required_features: Features required for execution
            **kwargs: Keyword arguments
            
        Returns:
            Result from function or fallback
        """
        self._metrics.requests_handled += 1
        
        # Check required features
        if required_features:
            for feature in required_features:
                if not self.is_feature_available(feature):
                    self._metrics.requests_degraded += 1
                    
                    if fallback_value is not None:
                        return Ok(fallback_value)
                    
                    return Err(CoreException(
                        f"Required feature {feature.name} unavailable"
                    ))
        
        # Execute function
        try:
            result = func(*args, **kwargs)
            if hasattr(result, '__await__'):
                result = await result
            return Ok(result)
        except Exception as e:
            # On failure, return fallback if available
            if fallback_value is not None:
                self._metrics.requests_degraded += 1
                return Ok(fallback_value)
            return Err(e)
    
    def get_degradation_summary(self) -> Dict[str, Any]:
        """Get summary of degradation state."""
        return {
            "current_level": self._metrics.current_level.name,
            "available_features": [f.name for f in self.get_available_features()],
            "requests_handled": self._metrics.requests_handled,
            "requests_degraded": self._metrics.requests_degraded,
            "degradation_rate": (
                self._metrics.requests_degraded / self._metrics.requests_handled
                if self._metrics.requests_handled > 0 else 0.0
            ),
            "time_degraded": str(self._metrics.time_in_degraded_mode),
            "level_changes": len(self._metrics.level_changes),
        }
