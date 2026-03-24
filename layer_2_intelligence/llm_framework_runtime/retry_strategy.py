"""
Retry Strategy Configuration
============================

Configurable retry strategies with exponential backoff, jitter, and
max retry limits for resilient operation.

HARDENING (Phase 4):
- Configurable retry strategies (RT-011)
- Exponential backoff with jitter
- Multiple retry policies
"""

from dataclasses import dataclass
from typing import Callable, Optional, TypeVar, Any, List
from enum import Enum
import time
import random
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


class BackoffStrategy(Enum):
    """Backoff calculation strategy."""
    LINEAR = "linear"               # Delay = base * attempt
    EXPONENTIAL = "exponential"     # Delay = base * (multiplier ^ attempt)
    FIBONACCI = "fibonacci"         # Delay based on Fibonacci sequence
    CONSTANT = "constant"           # Fixed delay


@dataclass
class RetryConfig:
    """Configuration for retry behavior."""
    max_retries: int = 3
    base_delay_ms: float = 100.0
    max_delay_ms: float = 30000.0
    backoff_strategy: BackoffStrategy = BackoffStrategy.EXPONENTIAL
    backoff_multiplier: float = 2.0
    jitter_enabled: bool = True
    jitter_factor: float = 0.1


@dataclass
class RetryAttempt:
    """Information about a retry attempt."""
    attempt_number: int
    delay_ms: float
    exception: Optional[Exception]
    result: Optional[Any]
    success: bool


class RetryStrategy:
    """Manages retry logic with configurable backoff."""
    
    def __init__(self, config: Optional[RetryConfig] = None):
        """Initialize retry strategy.
        
        Args:
            config: RetryConfig (uses defaults if None)
        """
        self.config = config or RetryConfig()
        self.attempts: List[RetryAttempt] = []
    
    def execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs
    ) -> T:
        """Execute function with retry logic.
        
        Args:
            func: Function to execute
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Function result
        
        Raises:
            Exception: If all retries exhausted
        """
        self.attempts = []
        last_exception = None
        
        for attempt in range(self.config.max_retries + 1):
            try:
                result = func(*args, **kwargs)
                self._log_attempt(attempt, 0, None, result, True)
                return result
            except Exception as e:
                last_exception = e
                
                # Check if we have retries left
                if attempt < self.config.max_retries:
                    delay_ms = self._calculate_delay(attempt)
                    self._log_attempt(attempt, delay_ms, e, None, False)
                    
                    # Sleep with delay
                    time.sleep(delay_ms / 1000.0)
                else:
                    self._log_attempt(attempt, 0, e, None, False)
        
        # All retries exhausted
        logger.error(
            f"All retries exhausted ({self.config.max_retries}). "
            f"Last error: {last_exception}"
        )
        raise last_exception
    
    def _calculate_delay(self, attempt: int) -> float:
        """Calculate delay for next retry.
        
        Args:
            attempt: Current attempt number (0-based)
        
        Returns:
            Delay in milliseconds
        """
        strategy = self.config.backoff_strategy
        
        if strategy == BackoffStrategy.LINEAR:
            delay = self.config.base_delay_ms * (attempt + 1)
        elif strategy == BackoffStrategy.EXPONENTIAL:
            delay = self.config.base_delay_ms * (
                self.config.backoff_multiplier ** attempt
            )
        elif strategy == BackoffStrategy.FIBONACCI:
            delay = self.config.base_delay_ms * self._fibonacci(attempt + 1)
        else:  # CONSTANT
            delay = self.config.base_delay_ms
        
        # Apply max limit
        delay = min(delay, self.config.max_delay_ms)
        
        # Apply jitter
        if self.config.jitter_enabled:
            jitter = delay * self.config.jitter_factor
            delay += random.uniform(-jitter, jitter)
        
        return max(0, delay)
    
    @staticmethod
    def _fibonacci(n: int) -> int:
        """Calculate nth Fibonacci number."""
        if n <= 0:
            return 0
        elif n == 1:
            return 1
        else:
            return RetryStrategy._fibonacci(n - 1) + RetryStrategy._fibonacci(n - 2)
    
    def _log_attempt(
        self,
        attempt: int,
        delay_ms: float,
        exception: Optional[Exception],
        result: Optional[Any],
        success: bool
    ):
        """Log retry attempt."""
        attempt_info = RetryAttempt(
            attempt_number=attempt,
            delay_ms=delay_ms,
            exception=exception,
            result=result,
            success=success
        )
        self.attempts.append(attempt_info)
        
        if success:
            logger.debug(f"Attempt {attempt}: SUCCESS")
        elif exception:
            logger.debug(f"Attempt {attempt}: FAILED - {exception}")
    
    def get_attempt_count(self) -> int:
        """Get total number of attempts made."""
        return len(self.attempts)
    
    def get_failed_attempts(self) -> List[RetryAttempt]:
        """Get list of failed attempts."""
        return [a for a in self.attempts if not a.success]
    
    def get_total_delay(self) -> float:
        """Get total time spent in delays (ms)."""
        return sum(a.delay_ms for a in self.attempts)


class RetryDecorator:
    """Decorator for adding retry logic to functions."""
    
    def __init__(self, config: Optional[RetryConfig] = None):
        """Initialize decorator.
        
        Args:
            config: RetryConfig for retry behavior
        """
        self.config = config or RetryConfig()
    
    def __call__(self, func: Callable[..., T]) -> Callable[..., T]:
        """Decorate function with retry logic.
        
        Args:
            func: Function to decorate
        
        Returns:
            Decorated function
        """
        def wrapper(*args, **kwargs) -> T:
            strategy = RetryStrategy(self.config)
            return strategy.execute(func, *args, **kwargs)
        
        return wrapper


# Common retry configurations
RETRY_CONSERVATIVE = RetryConfig(
    max_retries=2,
    base_delay_ms=100.0,
    max_delay_ms=1000.0,
    backoff_strategy=BackoffStrategy.EXPONENTIAL
)

RETRY_AGGRESSIVE = RetryConfig(
    max_retries=5,
    base_delay_ms=50.0,
    max_delay_ms=5000.0,
    backoff_strategy=BackoffStrategy.EXPONENTIAL
)

RETRY_FAST = RetryConfig(
    max_retries=3,
    base_delay_ms=10.0,
    max_delay_ms=100.0,
    backoff_strategy=BackoffStrategy.LINEAR
)
