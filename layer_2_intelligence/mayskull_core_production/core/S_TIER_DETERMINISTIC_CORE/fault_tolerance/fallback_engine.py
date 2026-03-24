# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Fallback Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, Generic, List, Optional, TypeVar
from enum import Enum
import uuid
import asyncio

T = TypeVar('T')


class FallbackType(str, Enum):
    """Types of fallback strategies."""
    STATIC = "static"       # Return static value
    FUNCTION = "function"   # Call fallback function
    CACHE = "cache"         # Return cached value
    DEFAULT = "default"     # Return type default
    PROPAGATE = "propagate" # Re-raise exception


@dataclass
class FallbackOption:
    """A single fallback option."""
    option_id: str
    fallback_type: FallbackType
    handler: Optional[Callable] = None
    value: Optional[Any] = None
    condition: Optional[Callable[[Exception], bool]] = None
    priority: int = 0


@dataclass
class FallbackResult:
    """Result of fallback execution."""
    success: bool
    value: Any
    fallback_used: Optional[str] = None
    attempts: int = 0
    errors: List[str] = field(default_factory=list)


class FallbackChain:
    """Chain of fallback options."""
    
    def __init__(self):
        self._options: List[FallbackOption] = []
    
    def add(
        self,
        fallback_type: FallbackType,
        handler: Optional[Callable] = None,
        value: Optional[Any] = None,
        condition: Optional[Callable[[Exception], bool]] = None,
        priority: int = 0,
    ) -> FallbackChain:
        """Add a fallback option to the chain."""
        option = FallbackOption(
            option_id=str(uuid.uuid4()),
            fallback_type=fallback_type,
            handler=handler,
            value=value,
            condition=condition,
            priority=priority,
        )
        self._options.append(option)
        self._options.sort(key=lambda x: x.priority, reverse=True)
        return self
    
    def static(self, value: Any, priority: int = 0) -> FallbackChain:
        """Add a static value fallback."""
        return self.add(FallbackType.STATIC, value=value, priority=priority)
    
    def function(
        self,
        handler: Callable,
        condition: Optional[Callable[[Exception], bool]] = None,
        priority: int = 0,
    ) -> FallbackChain:
        """Add a function fallback."""
        return self.add(
            FallbackType.FUNCTION,
            handler=handler,
            condition=condition,
            priority=priority,
        )
    
    def default(self, priority: int = -100) -> FallbackChain:
        """Add a default value fallback (lowest priority)."""
        return self.add(FallbackType.DEFAULT, priority=priority)
    
    @property
    def options(self) -> List[FallbackOption]:
        return self._options.copy()


class FallbackEngine(Generic[T]):
    """
    Manages fallback strategies for fault tolerance.
    
    Provides:
    - Fallback chains
    - Conditional fallbacks
    - Fallback metrics
    """
    
    def __init__(self):
        self._chains: Dict[str, FallbackChain] = {}
        self._cache: Dict[str, Any] = {}
        self._stats: Dict[str, int] = {
            "total_fallbacks": 0,
            "successful_fallbacks": 0,
            "failed_fallbacks": 0,
        }
    
    def register_chain(self, name: str, chain: FallbackChain) -> None:
        """Register a fallback chain."""
        self._chains[name] = chain
    
    def get_chain(self, name: str) -> Optional[FallbackChain]:
        """Get a registered fallback chain."""
        return self._chains.get(name)
    
    def cache_value(self, key: str, value: T) -> None:
        """Cache a value for fallback."""
        self._cache[key] = value
    
    def get_cached(self, key: str) -> Optional[T]:
        """Get a cached value."""
        return self._cache.get(key)
    
    async def execute_with_fallback(
        self,
        func: Callable[..., T],
        *args,
        chain: Optional[FallbackChain] = None,
        chain_name: Optional[str] = None,
        cache_key: Optional[str] = None,
        **kwargs,
    ) -> FallbackResult:
        """
        Execute a function with fallback support.
        
        Args:
            func: Primary function to execute
            chain: Fallback chain to use
            chain_name: Name of registered chain
            cache_key: Key for caching result
            
        Returns:
            FallbackResult with value and metadata
        """
        # Get fallback chain
        if chain is None and chain_name:
            chain = self._chains.get(chain_name)
        
        errors = []
        attempts = 0
        
        # Try primary function
        try:
            attempts += 1
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            
            # Cache successful result
            if cache_key:
                self._cache[cache_key] = result
            
            return FallbackResult(
                success=True,
                value=result,
                attempts=attempts,
            )
        except Exception as e:
            errors.append(str(e))
            primary_error = e
        
        # Try fallbacks
        if chain:
            for option in chain.options:
                # Check condition
                if option.condition and not option.condition(primary_error):
                    continue
                
                try:
                    attempts += 1
                    self._stats["total_fallbacks"] += 1
                    
                    value = await self._execute_fallback(
                        option,
                        primary_error,
                        cache_key,
                    )
                    
                    self._stats["successful_fallbacks"] += 1
                    
                    return FallbackResult(
                        success=True,
                        value=value,
                        fallback_used=option.option_id,
                        attempts=attempts,
                        errors=errors,
                    )
                except Exception as e:
                    errors.append(f"Fallback failed: {str(e)}")
                    self._stats["failed_fallbacks"] += 1
        
        # All fallbacks failed
        return FallbackResult(
            success=False,
            value=None,
            attempts=attempts,
            errors=errors,
        )
    
    async def _execute_fallback(
        self,
        option: FallbackOption,
        error: Exception,
        cache_key: Optional[str],
    ) -> Any:
        """Execute a single fallback option."""
        if option.fallback_type == FallbackType.STATIC:
            return option.value
        
        elif option.fallback_type == FallbackType.FUNCTION:
            if option.handler:
                if asyncio.iscoroutinefunction(option.handler):
                    return await option.handler(error)
                return option.handler(error)
        
        elif option.fallback_type == FallbackType.CACHE:
            if cache_key and cache_key in self._cache:
                return self._cache[cache_key]
            raise ValueError("No cached value available")
        
        elif option.fallback_type == FallbackType.DEFAULT:
            return None
        
        elif option.fallback_type == FallbackType.PROPAGATE:
            raise error
        
        return None
    
    def create_chain(self) -> FallbackChain:
        """Create a new fallback chain."""
        return FallbackChain()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get fallback statistics."""
        return {
            **self._stats,
            "registered_chains": len(self._chains),
            "cached_values": len(self._cache),
        }
