"""
Fallback and Recovery Patterns
================================

Graceful degradation and fallback mechanisms for reliability.

Features:
- Automatic fallback to cached responses
- Retry strategies with exponential backoff
- Circuit breaker integration
- Fallback chains
"""

from typing import Callable, Optional, Any, TypeVar, List
from dataclasses import dataclass
import time
import logging
from functools import wraps

logger = logging.getLogger(__name__)

T = TypeVar('T')


@dataclass
class RetryConfig:
    """Configuration for retry behavior."""
    max_attempts: int = 3
    initial_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True


class FallbackHandler:
    """
    Provides fallback mechanisms for failed operations.
    
    Example:
    ```python
    handler = FallbackHandler()
    
    @handler.with_fallback(fallback_value="cached_data")
    def fetch_data():
        return api.get("/data")
    
    result = fetch_data()  # Returns cached_data on failure
    ```
    """
    
    def __init__(self, name: str = "fallback"):
        """
        Initialize fallback handler.
        
        Args:
            name: Identifier for this handler
        """
        self.name = name
        self.stats = {
            "total_calls": 0,
            "fallback_invocations": 0,
            "successful_recoveries": 0,
        }
        logger.info(f"🛡️ FallbackHandler '{name}' initialized")
    
    def with_fallback(
        self,
        fallback_value: Optional[T] = None,
        fallback_fn: Optional[Callable[[], T]] = None
    ) -> Callable:
        """
        Decorator to add fallback behavior to a function.
        
        Args:
            fallback_value: Static value to return on failure
            fallback_fn: Function to call for fallback value
            
        Returns:
            Decorated function with fallback behavior
        """
        def decorator(func: Callable[..., T]) -> Callable[..., T]:
            @wraps(func)
            def wrapper(*args, **kwargs) -> T:
                self.stats["total_calls"] += 1
                
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    self.stats["fallback_invocations"] += 1
                    logger.warning(
                        f"⚠️ FallbackHandler '{self.name}': "
                        f"Operation failed, using fallback ({type(e).__name__})"
                    )
                    
                    if fallback_fn is not None:
                        try:
                            result = fallback_fn()
                            self.stats["successful_recoveries"] += 1
                            return result
                        except Exception as fallback_error:
                            logger.error(
                                f"❌ FallbackHandler '{self.name}': "
                                f"Fallback function also failed: {fallback_error}"
                            )
                            raise
                    
                    if fallback_value is not None:
                        self.stats["successful_recoveries"] += 1
                        return fallback_value
                    
                    # No fallback available
                    raise
            
            return wrapper
        return decorator
    
    def with_retry(
        self,
        config: Optional[RetryConfig] = None,
        retryable_exceptions: tuple = (Exception,)
    ) -> Callable:
        """
        Decorator to add retry logic with exponential backoff.
        
        Args:
            config: Retry configuration
            retryable_exceptions: Tuple of exceptions to retry on
            
        Returns:
            Decorated function with retry behavior
        """
        cfg = config or RetryConfig()
        
        def decorator(func: Callable[..., T]) -> Callable[..., T]:
            @wraps(func)
            def wrapper(*args, **kwargs) -> T:
                delay = cfg.initial_delay
                last_exception = None
                
                for attempt in range(cfg.max_attempts):
                    try:
                        result = func(*args, **kwargs)
                        if attempt > 0:
                            logger.info(
                                f"✅ FallbackHandler '{self.name}': "
                                f"Retry successful on attempt {attempt + 1}"
                            )
                            self.stats["successful_recoveries"] += 1
                        return result
                    
                    except retryable_exceptions as e:
                        last_exception = e
                        
                        if attempt < cfg.max_attempts - 1:
                            logger.warning(
                                f"⚠️ FallbackHandler '{self.name}': "
                                f"Attempt {attempt + 1} failed, retrying in {delay:.2f}s"
                            )
                            time.sleep(delay)
                            
                            # Exponential backoff
                            delay = min(
                                delay * cfg.exponential_base,
                                cfg.max_delay
                            )
                        else:
                            logger.error(
                                f"❌ FallbackHandler '{self.name}': "
                                f"All {cfg.max_attempts} attempts failed"
                            )
                
                if last_exception:
                    raise last_exception
                
                raise RuntimeError("Retry logic failed unexpectedly")
            
            return wrapper
        return decorator
    
    def fallback_chain(
        self,
        *fallback_fns: Callable[[], T]
    ) -> Callable[[Callable[[], T]], Callable[[], T]]:
        """
        Create a chain of fallback functions.
        
        Args:
            *fallback_fns: Functions to try in order
            
        Returns:
            Decorated function that tries fallbacks in sequence
        """
        def decorator(func: Callable[[], T]) -> Callable[[], T]:
            @wraps(func)
            def wrapper() -> T:
                self.stats["total_calls"] += 1
                
                # Try primary function
                try:
                    return func()
                except Exception as e:
                    logger.warning(
                        f"⚠️ FallbackHandler '{self.name}': "
                        f"Primary function failed: {type(e).__name__}"
                    )
                
                # Try fallbacks in order
                for i, fallback_fn in enumerate(fallback_fns):
                    try:
                        self.stats["fallback_invocations"] += 1
                        result = fallback_fn()
                        logger.info(
                            f"✅ FallbackHandler '{self.name}': "
                            f"Fallback #{i+1} succeeded"
                        )
                        self.stats["successful_recoveries"] += 1
                        return result
                    except Exception as e:
                        logger.warning(
                            f"⚠️ FallbackHandler '{self.name}': "
                            f"Fallback #{i+1} failed: {type(e).__name__}"
                        )
                        continue
                
                # All fallbacks exhausted
                logger.error(
                    f"❌ FallbackHandler '{self.name}': "
                    f"All fallbacks exhausted"
                )
                raise RuntimeError("All fallback strategies failed")
            
            return wrapper
        return decorator
    
    def get_stats(self) -> dict:
        """Get fallback handler statistics."""
        return self.stats.copy()


# Export public API
__all__ = [
    "FallbackHandler",
    "RetryConfig",
]
