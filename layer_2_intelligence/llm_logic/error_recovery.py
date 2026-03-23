"""
🔄 Error Recovery & Retry Logic
Production-grade error handling with exponential backoff, circuit breakers, and fallback strategies

Based on: Oshin M. Learning LangChain 2025 (Error handling and resilience patterns)
Function #7 from LangChain/LangGraph 2025

Enhanced with FailoverHandler integration for multi-provider reliability
"""

import asyncio
import logging
import time
from typing import Dict, List, Any, Optional, Callable, Type, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from abc import ABC, abstractmethod
import random

# Import the new FailoverHandler
try:
    from .failover_handler import (
        FailoverHandler, FailoverConfig, FailoverResult,
        CircuitState, FailureType
    )
except ImportError:
    FailoverHandler = None
    FailoverConfig = None
    FailoverResult = None
    CircuitState = None
    FailureType = None

logger = logging.getLogger(__name__)


class RetryStrategy(Enum):
    """Retry strategy types"""
    FIXED = "fixed"                    # Fixed delay between retries
    EXPONENTIAL = "exponential"        # Exponential backoff
    LINEAR = "linear"                  # Linear increase in delay
    JITTER = "jitter"                  # Add randomness to prevent thundering herd


@dataclass
class RetryConfig:
    """Configuration for retry behavior"""
    max_attempts: int = 3
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL
    base_delay_seconds: float = 1.0
    max_delay_seconds: float = 60.0
    backoff_multiplier: float = 2.0
    jitter: bool = True
    retry_on_exceptions: List[Type[Exception]] = field(default_factory=lambda: [Exception])
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay for given attempt number"""
        if self.strategy == RetryStrategy.FIXED:
            delay = self.base_delay_seconds
        elif self.strategy == RetryStrategy.EXPONENTIAL:
            delay = self.base_delay_seconds * (self.backoff_multiplier ** (attempt - 1))
        elif self.strategy == RetryStrategy.LINEAR:
            delay = self.base_delay_seconds * attempt
        else:  # JITTER
            delay = self.base_delay_seconds * (self.backoff_multiplier ** (attempt - 1))
        
        # Apply max delay
        delay = min(delay, self.max_delay_seconds)
        
        # Add jitter if enabled (±25%)
        if self.jitter:
            jitter_range = delay * 0.25
            delay = delay + random.uniform(-jitter_range, jitter_range)
        
        return max(0, delay)


@dataclass
class RetryResult:
    """Result of a retry operation"""
    success: bool
    result: Any = None
    error: Optional[Exception] = None
    attempts: int = 0
    total_time_seconds: float = 0.0
    retry_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "success": self.success,
            "result": self.result,
            "error": str(self.error) if self.error else None,
            "attempts": self.attempts,
            "total_time_seconds": self.total_time_seconds,
            "retry_count": len(self.retry_history)
        }


class CircuitBreaker:
    """
    Circuit breaker pattern implementation
    
    Prevents cascading failures by stopping requests when error rate is high
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout_seconds: float = 60.0,
        success_threshold: int = 2
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout_seconds = recovery_timeout_seconds
        self.success_threshold = success_threshold
        
        # State
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.state_changed_at = datetime.now()
        
        # Statistics
        self.total_calls = 0
        self.total_failures = 0
        self.total_rejections = 0
    
    def can_execute(self) -> bool:
        """Check if execution is allowed"""
        self.total_calls += 1
        
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            # Check if recovery timeout has elapsed
            if self.last_failure_time:
                elapsed = (datetime.now() - self.last_failure_time).total_seconds()
                if elapsed >= self.recovery_timeout_seconds:
                    logger.info("Circuit breaker transitioning to HALF_OPEN")
                    self.state = CircuitState.HALF_OPEN
                    self.success_count = 0
                    self.state_changed_at = datetime.now()
                    return True
            
            self.total_rejections += 1
            return False
        
        # HALF_OPEN state
        return True
    
    def record_success(self) -> None:
        """Record successful execution"""
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                logger.info("Circuit breaker transitioning to CLOSED (recovered)")
                self.state = CircuitState.CLOSED
                self.failure_count = 0
                self.state_changed_at = datetime.now()
        elif self.state == CircuitState.CLOSED:
            # Reset failure count on success
            self.failure_count = 0
    
    def record_failure(self) -> None:
        """Record failed execution"""
        self.total_failures += 1
        self.last_failure_time = datetime.now()
        
        if self.state == CircuitState.HALF_OPEN:
            logger.info("Circuit breaker transitioning to OPEN (test failed)")
            self.state = CircuitState.OPEN
            self.failure_count = 0
            self.state_changed_at = datetime.now()
        elif self.state == CircuitState.CLOSED:
            self.failure_count += 1
            if self.failure_count >= self.failure_threshold:
                logger.warning(f"Circuit breaker transitioning to OPEN "
                             f"(threshold: {self.failure_threshold})")
                self.state = CircuitState.OPEN
                self.state_changed_at = datetime.now()
    
    def get_state(self) -> Dict[str, Any]:
        """Get current circuit breaker state"""
        return {
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "total_calls": self.total_calls,
            "total_failures": self.total_failures,
            "total_rejections": self.total_rejections,
            "state_duration_seconds": (datetime.now() - self.state_changed_at).total_seconds()
        }


class RetryExecutor:
    """
    Execute operations with retry logic
    
    Features:
    - Multiple retry strategies
    - Configurable backoff
    - Exception filtering
    - Retry history tracking
    """
    
    def __init__(self, config: Optional[RetryConfig] = None):
        self.config = config or RetryConfig()
        
        # Statistics
        self.total_executions = 0
        self.total_retries = 0
        self.total_successes = 0
        self.total_failures = 0
    
    async def execute(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> RetryResult:
        """
        Execute function with retry logic
        
        Args:
            func: Function to execute (sync or async)
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            RetryResult containing outcome
        """
        self.total_executions += 1
        start_time = time.time()
        retry_history = []
        
        for attempt in range(1, self.config.max_attempts + 1):
            try:
                # Execute function
                if asyncio.iscoroutinefunction(func):
                    result = await func(*args, **kwargs)
                else:
                    result = func(*args, **kwargs)
                
                # Success
                total_time = time.time() - start_time
                self.total_successes += 1
                
                return RetryResult(
                    success=True,
                    result=result,
                    attempts=attempt,
                    total_time_seconds=total_time,
                    retry_history=retry_history
                )
            
            except Exception as e:
                # Check if exception is retryable
                if not self._is_retryable(e):
                    logger.error(f"Non-retryable exception: {type(e).__name__}")
                    total_time = time.time() - start_time
                    self.total_failures += 1
                    return RetryResult(
                        success=False,
                        error=e,
                        attempts=attempt,
                        total_time_seconds=total_time,
                        retry_history=retry_history
                    )
                
                # Record retry
                retry_history.append({
                    "attempt": attempt,
                    "error": str(e),
                    "error_type": type(e).__name__,
                    "timestamp": datetime.now().isoformat()
                })
                
                # Last attempt
                if attempt >= self.config.max_attempts:
                    logger.error(f"All {self.config.max_attempts} attempts failed")
                    total_time = time.time() - start_time
                    self.total_failures += 1
                    return RetryResult(
                        success=False,
                        error=e,
                        attempts=attempt,
                        total_time_seconds=total_time,
                        retry_history=retry_history
                    )
                
                # Calculate delay and retry
                delay = self.config.calculate_delay(attempt)
                logger.info(f"Attempt {attempt} failed, retrying in {delay:.2f}s: {e}")
                self.total_retries += 1
                await asyncio.sleep(delay)
        
        # Should not reach here
        total_time = time.time() - start_time
        return RetryResult(
            success=False,
            error=Exception("Max attempts reached"),
            attempts=self.config.max_attempts,
            total_time_seconds=total_time,
            retry_history=retry_history
        )
    
    def _is_retryable(self, exception: Exception) -> bool:
        """Check if exception is retryable"""
        for exc_type in self.config.retry_on_exceptions:
            if isinstance(exception, exc_type):
                return True
        return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get retry statistics"""
        return {
            "total_executions": self.total_executions,
            "total_retries": self.total_retries,
            "total_successes": self.total_successes,
            "total_failures": self.total_failures,
            "success_rate": self.total_successes / self.total_executions if self.total_executions > 0 else 0,
            "average_retries": self.total_retries / self.total_executions if self.total_executions > 0 else 0
        }


class FallbackExecutor:
    """
    Execute with fallback strategies
    
    Try primary operation, fall back to alternatives on failure
    """
    
    def __init__(self, fallback_chain: List[Callable]):
        self.fallback_chain = fallback_chain
        self.total_executions = 0
        self.fallback_usage = [0] * len(fallback_chain)
    
    async def execute(self, *args, **kwargs) -> RetryResult:
        """
        Execute with fallback chain
        
        Returns:
            RetryResult from first successful operation
        """
        self.total_executions += 1
        start_time = time.time()
        errors = []
        
        for i, func in enumerate(self.fallback_chain):
            try:
                if asyncio.iscoroutinefunction(func):
                    result = await func(*args, **kwargs)
                else:
                    result = func(*args, **kwargs)
                
                # Success
                total_time = time.time() - start_time
                self.fallback_usage[i] += 1
                
                return RetryResult(
                    success=True,
                    result=result,
                    attempts=i + 1,
                    total_time_seconds=total_time,
                    retry_history=[{"fallback_index": j, "error": str(e)} 
                                  for j, e in enumerate(errors)]
                )
            
            except Exception as e:
                logger.warning(f"Fallback {i} failed: {e}")
                errors.append(e)
        
        # All fallbacks failed
        total_time = time.time() - start_time
        return RetryResult(
            success=False,
            error=Exception(f"All {len(self.fallback_chain)} fallbacks failed"),
            attempts=len(self.fallback_chain),
            total_time_seconds=total_time,
            retry_history=[{"fallback_index": i, "error": str(e)} 
                          for i, e in enumerate(errors)]
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get fallback statistics"""
        return {
            "total_executions": self.total_executions,
            "fallback_usage": self.fallback_usage,
            "primary_success_rate": self.fallback_usage[0] / self.total_executions if self.total_executions > 0 else 0
        }


class ResilientExecutor:
    """
    Combines retry logic, circuit breaker, and fallbacks
    
    High-level executor with multiple resilience patterns
    """
    
    def __init__(
        self,
        retry_config: Optional[RetryConfig] = None,
        circuit_breaker: Optional[CircuitBreaker] = None,
        fallback_chain: Optional[List[Callable]] = None
    ):
        self.retry_executor = RetryExecutor(retry_config)
        self.circuit_breaker = circuit_breaker
        self.fallback_executor = FallbackExecutor(fallback_chain) if fallback_chain else None
        
        self.total_executions = 0
        self.circuit_rejections = 0
    
    async def execute(
        self,
        func: Callable,
        *args,
        use_circuit_breaker: bool = True,
        use_fallback: bool = True,
        **kwargs
    ) -> RetryResult:
        """
        Execute with full resilience stack
        
        Args:
            func: Primary function to execute
            use_circuit_breaker: Whether to use circuit breaker
            use_fallback: Whether to use fallback on failure
            *args, **kwargs: Arguments for function
            
        Returns:
            RetryResult
        """
        self.total_executions += 1
        
        # Check circuit breaker
        if use_circuit_breaker and self.circuit_breaker:
            if not self.circuit_breaker.can_execute():
                logger.warning("Circuit breaker is OPEN, rejecting request")
                self.circuit_rejections += 1
                
                # Try fallback if available
                if use_fallback and self.fallback_executor:
                    return await self.fallback_executor.execute(*args, **kwargs)
                
                return RetryResult(
                    success=False,
                    error=Exception("Circuit breaker is OPEN"),
                    attempts=0,
                    total_time_seconds=0.0
                )
        
        # Execute with retry
        result = await self.retry_executor.execute(func, *args, **kwargs)
        
        # Update circuit breaker
        if self.circuit_breaker:
            if result.success:
                self.circuit_breaker.record_success()
            else:
                self.circuit_breaker.record_failure()
        
        # Try fallback on failure
        if not result.success and use_fallback and self.fallback_executor:
            logger.info("Primary execution failed, trying fallback chain")
            fallback_result = await self.fallback_executor.execute(*args, **kwargs)
            
            # Merge retry histories
            fallback_result.retry_history = result.retry_history + fallback_result.retry_history
            fallback_result.total_time_seconds += result.total_time_seconds
            
            return fallback_result
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        stats = {
            "total_executions": self.total_executions,
            "circuit_rejections": self.circuit_rejections,
            "retry_stats": self.retry_executor.get_statistics()
        }
        
        if self.circuit_breaker:
            stats["circuit_breaker"] = self.circuit_breaker.get_state()
        
        if self.fallback_executor:
            stats["fallback_stats"] = self.fallback_executor.get_statistics()
        
        return stats


# Helper functions

def with_retry(
    max_attempts: int = 3,
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL,
    base_delay: float = 1.0
):
    """
    Decorator for automatic retry
    
    Usage:
        @with_retry(max_attempts=5, strategy=RetryStrategy.EXPONENTIAL)
        async def my_function():
            ...
    """
    def decorator(func: Callable):
        async def wrapper(*args, **kwargs):
            config = RetryConfig(
                max_attempts=max_attempts,
                strategy=strategy,
                base_delay_seconds=base_delay
            )
            executor = RetryExecutor(config)
            result = await executor.execute(func, *args, **kwargs)
            
            if not result.success:
                raise result.error
            
            return result.result
        
        return wrapper
    return decorator


if __name__ == "__main__":
    # Example usage
    async def main():
        print("=" * 80)
        print("ERROR RECOVERY & RETRY LOGIC - EXAMPLES")
        print("=" * 80)
        
        # Example 1: Basic retry
        print("\n1. Basic Retry Logic...")
        
        attempt_count = {"count": 0}
        
        async def flaky_operation():
            """Operation that fails first 2 times"""
            attempt_count["count"] += 1
            if attempt_count["count"] < 3:
                raise ValueError(f"Temporary failure (attempt {attempt_count['count']})")
            return "Success!"
        
        config = RetryConfig(max_attempts=5, strategy=RetryStrategy.EXPONENTIAL)
        executor = RetryExecutor(config)
        
        result = await executor.execute(flaky_operation)
        print(f"   Result: {result.result}")
        print(f"   Attempts: {result.attempts}")
        print(f"   Total time: {result.total_time_seconds:.2f}s")
        
        # Example 2: Circuit breaker
        print("\n2. Circuit Breaker...")
        
        breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=2)
        
        async def failing_operation():
            raise Exception("Operation failed")
        
        # Trigger circuit breaker
        for i in range(5):
            if breaker.can_execute():
                try:
                    await failing_operation()
                    breaker.record_success()
                except:
                    breaker.record_failure()
                    print(f"   Attempt {i+1}: Failed")
            else:
                print(f"   Attempt {i+1}: Circuit OPEN - rejected")
        
        state = breaker.get_state()
        print(f"   Circuit state: {state['state']}")
        print(f"   Total rejections: {state['total_rejections']}")
        
        # Example 3: Fallback chain
        print("\n3. Fallback Chain...")
        
        async def primary():
            raise Exception("Primary failed")
        
        async def fallback1():
            raise Exception("Fallback 1 failed")
        
        async def fallback2():
            return "Fallback 2 succeeded!"
        
        fallback_exec = FallbackExecutor([primary, fallback1, fallback2])
        result = await fallback_exec.execute()
        
        print(f"   Result: {result.result}")
        print(f"   Fallback index: {result.attempts - 1}")
        
        # Example 4: Resilient executor (all patterns)
        print("\n4. Resilient Executor (Full Stack)...")
        
        resilient = ResilientExecutor(
            retry_config=RetryConfig(max_attempts=2),
            circuit_breaker=CircuitBreaker(failure_threshold=3),
            fallback_chain=[lambda: "Fallback result"]
        )
        
        async def sometimes_works():
            if random.random() < 0.3:
                return "Primary success"
            raise Exception("Primary failed")
        
        result = await resilient.execute(sometimes_works)
        print(f"   Result: {result.result}")
        print(f"   Success: {result.success}")
        
        # Example 5: Statistics
        print("\n5. Execution Statistics:")
        stats = executor.get_statistics()
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        print("\n✅ Error recovery examples completed!")
    
    asyncio.run(main())


class ResilientLLMExecutor:
    """
    Production-ready LLM executor with integrated failover
    
    Combines error_recovery retry logic with failover_handler multi-provider support.
    Use this for LLM calls that need:
    - Exponential backoff retry
    - Multi-provider failover
    - Circuit breaker protection
    - Comprehensive error handling
    """
    
    def __init__(
        self,
        retry_config: Optional[RetryConfig] = None,
        failover_config: Optional[FailoverConfig] = None
    ):
        """
        Initialize resilient LLM executor
        
        Args:
            retry_config: Configuration for retry logic
            failover_config: Configuration for provider failover
        """
        self.retry_executor = RetryExecutor(retry_config)
        self.failover_handler = FailoverHandler(failover_config)
        
        # Statistics
        self.total_llm_calls = 0
        self.successful_calls = 0
        self.failed_calls = 0
        self.failover_count = 0
    
    async def execute_llm_call(
        self,
        request: Dict[str, Any],
        providers: List[str],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute LLM call with full resilience stack
        
        Process:
        1. Retry executor wraps the call
        2. Failover handler manages provider selection
        3. Circuit breaker prevents cascading failures
        4. Statistics tracked for monitoring
        
        Args:
            request: LLM request dict
            providers: List of provider names to try
            **kwargs: Additional parameters
        
        Returns:
            LLM response or error
        """
        self.total_llm_calls += 1
        
        # Execute with retry logic wrapping failover handler
        async def _call_with_failover():
            result = await self.failover_handler.execute_with_failover(
                request=request,
                providers=providers,
                **kwargs
            )
            
            if result.failed_over:
                self.failover_count += 1
            
            return result
        
        retry_result = await self.retry_executor.execute(_call_with_failover)
        
        if retry_result.success:
            self.successful_calls += 1
        else:
            self.failed_calls += 1
        
        return {
            "success": retry_result.success,
            "result": retry_result.result,
            "error": str(retry_result.error) if retry_result.error else None,
            "attempts": retry_result.attempts,
            "total_time": retry_result.total_time_seconds,
            "failover_occurred": self.failover_count > 0,
            "stats": self.get_stats()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        return {
            "total_calls": self.total_llm_calls,
            "successful": self.successful_calls,
            "failed": self.failed_calls,
            "failover_count": self.failover_count,
            "success_rate": self.successful_calls / max(1, self.total_llm_calls),
            "failover_rate": self.failover_count / max(1, self.total_llm_calls)
        }

