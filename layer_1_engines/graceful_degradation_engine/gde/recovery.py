"""
Recovery Manager

Circuit breakers, cooldown management, and automatic recovery logic.
Implements recovery conditions from DECISION_LOGIC.md.
"""

import time
from dataclasses import dataclass, field
from typing import Dict, Optional
from enum import Enum
from gde.config import EngineConfig, StrategyType, CircuitBreakerConfig
from gde.signals import SystemSignals


class CircuitState(str, Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failure detected, blocking requests
    HALF_OPEN = "half_open"  # Testing recovery


@dataclass
class CircuitBreaker:
    """
    Circuit breaker for a specific failure class or strategy.
    
    Implements pattern:
    - CLOSED → failures exceed threshold → OPEN
    - OPEN → cooldown expires → HALF_OPEN
    - HALF_OPEN → success → CLOSED
    - HALF_OPEN → failure → OPEN
    """
    name: str
    failure_threshold: int = 5
    cooldown_seconds: float = 60.0
    half_open_max_requests: int = 3
    
    state: CircuitState = CircuitState.CLOSED
    failure_count: int = 0
    success_count: int = 0
    opened_at: Optional[float] = None
    half_open_attempts: int = 0
    last_state_change: float = field(default_factory=time.time)
    
    def record_success(self) -> None:
        """Record successful execution"""
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            self.half_open_attempts += 1
            
            # Enough successes to close circuit
            if self.success_count >= self.half_open_max_requests:
                self._transition_to(CircuitState.CLOSED)
                self.failure_count = 0
                self.success_count = 0
        
        elif self.state == CircuitState.CLOSED:
            # Reset failure count on success
            self.failure_count = max(0, self.failure_count - 1)
    
    def record_failure(self) -> None:
        """Record failed execution"""
        if self.state == CircuitState.HALF_OPEN:
            # Failure during half-open → back to open
            self._transition_to(CircuitState.OPEN)
            self.half_open_attempts = 0
            self.success_count = 0
        
        elif self.state == CircuitState.CLOSED:
            self.failure_count += 1
            
            # Threshold exceeded → open circuit
            if self.failure_count >= self.failure_threshold:
                self._transition_to(CircuitState.OPEN)
    
    def should_allow_request(self) -> bool:
        """Check if request should be allowed through"""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            # Check if cooldown expired
            if self.opened_at and (time.time() - self.opened_at) >= self.cooldown_seconds:
                self._transition_to(CircuitState.HALF_OPEN)
                self.half_open_attempts = 0
                return True
            return False
        
        if self.state == CircuitState.HALF_OPEN:
            # Allow limited requests during half-open
            return self.half_open_attempts < self.half_open_max_requests
        
        return False
    
    def _transition_to(self, new_state: CircuitState) -> None:
        """Transition to new state"""
        self.state = new_state
        self.last_state_change = time.time()
        
        if new_state == CircuitState.OPEN:
            self.opened_at = time.time()


@dataclass
class RecoveryCondition:
    """Conditions that must be met for automatic recovery"""
    min_health_duration_seconds: float = 120.0
    required_error_rate_threshold: float = 0.05
    required_latency_p99_ms: int = 1000
    required_success_count: int = 10


class RecoveryManager:
    """
    Manages circuit breakers and recovery logic for degradation strategies.
    
    Tracks:
    - Circuit breaker state per failure class
    - Cooldown timers
    - Recovery condition monitoring
    - Hysteresis to prevent flapping
    """
    
    def __init__(self, config: EngineConfig):
        self.config = config
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.strategy_cooldowns: Dict[StrategyType, float] = {}
        self.recovery_conditions = RecoveryCondition(
            min_health_duration_seconds=120.0,  # Default 2 minutes
            required_error_rate_threshold=0.05,
            required_latency_p99_ms=config.thresholds.model_max_latency_p99_ms,
            required_success_count=10
        )
    
    def get_circuit_breaker(self, name: str) -> CircuitBreaker:
        """Get or create circuit breaker for a failure class"""
        if name not in self.circuit_breakers:
            # Get circuit breaker config from recovery config
            cb_config = self.config.recovery.circuit_breaker if hasattr(self.config.recovery, 'circuit_breaker') else CircuitBreakerConfig()
            
            self.circuit_breakers[name] = CircuitBreaker(
                name=name,
                failure_threshold=cb_config.failure_threshold,
                cooldown_seconds=cb_config.cooldown_seconds,
                half_open_max_requests=3  # Default
            )
        return self.circuit_breakers[name]
    
    def should_allow_request(self, failure_class: str) -> bool:
        """Check if request should be allowed based on circuit breaker"""
        breaker = self.get_circuit_breaker(failure_class)
        return breaker.should_allow_request()
    
    def record_success(self, failure_class: str) -> None:
        """Record successful execution for a failure class"""
        breaker = self.get_circuit_breaker(failure_class)
        breaker.record_success()
    
    def record_failure(self, failure_class: str) -> None:
        """Record failed execution for a failure class"""
        breaker = self.get_circuit_breaker(failure_class)
        breaker.record_failure()
    
    def is_strategy_in_cooldown(self, strategy: StrategyType) -> bool:
        """Check if strategy is in cooldown period"""
        if strategy not in self.strategy_cooldowns:
            return False
        
        cooldown_until = self.strategy_cooldowns[strategy]
        return time.time() < cooldown_until
    
    def set_strategy_cooldown(
        self,
        strategy: StrategyType,
        duration_seconds: float = 60.0
    ) -> None:
        """Set cooldown period for a strategy"""
        self.strategy_cooldowns[strategy] = time.time() + duration_seconds
    
    def check_recovery_conditions(
        self,
        signals: SystemSignals,
        failure_class: str
    ) -> bool:
        """
        Check if system has recovered and can exit degradation.
        
        Implements hysteresis: require sustained health before recovery
        to prevent flapping between degraded and normal states.
        """
        breaker = self.get_circuit_breaker(failure_class)
        
        # Circuit must be closed or half-open
        if breaker.state == CircuitState.OPEN:
            return False
        
        # Check model health
        if not signals.primary_model_available():
            return False
        
        primary = signals.model_health.primary
        
        # Error rate must be below threshold
        if primary.error_rate > self.recovery_conditions.required_error_rate_threshold:
            return False
        
        # Latency must be acceptable
        if primary.latency_p99_ms > self.recovery_conditions.required_latency_p99_ms:
            return False
        
        # Must have sustained health
        time_since_last_change = time.time() - breaker.last_state_change
        if time_since_last_change < self.recovery_conditions.min_health_duration_seconds:
            return False
        
        # Infrastructure checks
        if signals.is_overloaded(threshold=0.9):  # Allow recovery at 90% capacity
            return False
        
        return True
    
    def get_circuit_status(self) -> Dict[str, Dict]:
        """Get status of all circuit breakers for observability"""
        return {
            name: {
                "state": breaker.state.value,
                "failure_count": breaker.failure_count,
                "success_count": breaker.success_count,
                "opened_at": breaker.opened_at,
                "last_state_change": breaker.last_state_change,
                "cooldown_remaining": (
                    max(0, breaker.cooldown_seconds - (time.time() - breaker.opened_at))
                    if breaker.opened_at else 0
                )
            }
            for name, breaker in self.circuit_breakers.items()
        }
    
    def reset_circuit_breaker(self, name: str) -> None:
        """Manually reset a circuit breaker (admin operation)"""
        if name in self.circuit_breakers:
            breaker = self.circuit_breakers[name]
            breaker._transition_to(CircuitState.CLOSED)
            breaker.failure_count = 0
            breaker.success_count = 0
            breaker.opened_at = None
    
    def force_open_circuit(self, name: str) -> None:
        """Manually open a circuit breaker (admin operation)"""
        breaker = self.get_circuit_breaker(name)
        breaker._transition_to(CircuitState.OPEN)
    
    def clear_strategy_cooldowns(self) -> None:
        """Clear all strategy cooldowns (admin operation)"""
        self.strategy_cooldowns.clear()
