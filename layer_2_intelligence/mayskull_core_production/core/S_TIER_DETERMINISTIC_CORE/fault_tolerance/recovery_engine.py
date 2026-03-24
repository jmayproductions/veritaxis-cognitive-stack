# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Recovery Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid
import asyncio


class RecoveryStrategy(str, Enum):
    """Recovery strategies."""
    RETRY = "retry"             # Retry the operation
    ROLLBACK = "rollback"       # Rollback to previous state
    RESTART = "restart"         # Restart the component
    FAILOVER = "failover"       # Switch to backup
    COMPENSATE = "compensate"   # Run compensating action
    IGNORE = "ignore"           # Ignore and continue


@dataclass
class RecoveryAttempt:
    """Record of a recovery attempt."""
    attempt_id: str
    strategy: RecoveryStrategy
    component: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    success: bool = False
    error: Optional[str] = None


@dataclass
class RecoveryPlan:
    """Plan for recovering a component."""
    plan_id: str
    component: str
    strategies: List[RecoveryStrategy]
    max_attempts: int = 3
    delay_seconds: float = 1.0
    backoff_multiplier: float = 2.0


class RecoveryEngine:
    """
    Manages recovery from failures.
    
    Provides:
    - Multiple recovery strategies
    - Automatic retry with backoff
    - Recovery tracking
    """
    
    def __init__(self):
        self._plans: Dict[str, RecoveryPlan] = {}
        self._attempts: List[RecoveryAttempt] = []
        self._handlers: Dict[RecoveryStrategy, Callable] = {}
        self._component_states: Dict[str, str] = {}
    
    def register_plan(
        self,
        component: str,
        strategies: List[RecoveryStrategy],
        max_attempts: int = 3,
        delay_seconds: float = 1.0,
        backoff_multiplier: float = 2.0,
    ) -> RecoveryPlan:
        """Register a recovery plan for a component."""
        plan = RecoveryPlan(
            plan_id=str(uuid.uuid4()),
            component=component,
            strategies=strategies,
            max_attempts=max_attempts,
            delay_seconds=delay_seconds,
            backoff_multiplier=backoff_multiplier,
        )
        self._plans[component] = plan
        return plan
    
    def register_handler(
        self,
        strategy: RecoveryStrategy,
        handler: Callable,
    ) -> None:
        """Register a handler for a recovery strategy."""
        self._handlers[strategy] = handler
    
    async def recover(
        self,
        component: str,
        error: Exception,
        context: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Attempt to recover a component from failure.
        
        Args:
            component: Component name
            error: The exception that occurred
            context: Additional context for recovery
            
        Returns:
            True if recovery succeeded
        """
        plan = self._plans.get(component)
        if not plan:
            return False
        
        context = context or {}
        delay = plan.delay_seconds
        
        for attempt_num in range(plan.max_attempts):
            for strategy in plan.strategies:
                attempt = RecoveryAttempt(
                    attempt_id=str(uuid.uuid4()),
                    strategy=strategy,
                    component=component,
                    started_at=datetime.now(),
                )
                
                try:
                    success = await self._execute_strategy(
                        strategy,
                        component,
                        error,
                        context,
                    )
                    
                    attempt.completed_at = datetime.now()
                    attempt.success = success
                    self._attempts.append(attempt)
                    
                    if success:
                        self._component_states[component] = "recovered"
                        return True
                    
                except Exception as e:
                    attempt.completed_at = datetime.now()
                    attempt.error = str(e)
                    self._attempts.append(attempt)
            
            # Wait before next attempt round
            if attempt_num < plan.max_attempts - 1:
                await asyncio.sleep(delay)
                delay *= plan.backoff_multiplier
        
        self._component_states[component] = "failed"
        return False
    
    async def _execute_strategy(
        self,
        strategy: RecoveryStrategy,
        component: str,
        error: Exception,
        context: Dict[str, Any],
    ) -> bool:
        """Execute a single recovery strategy."""
        handler = self._handlers.get(strategy)
        if handler:
            if asyncio.iscoroutinefunction(handler):
                return await handler(component, error, context)
            return handler(component, error, context)
        
        # Default handlers
        if strategy == RecoveryStrategy.RETRY:
            return await self._default_retry(component, error, context)
        elif strategy == RecoveryStrategy.IGNORE:
            return True  # Always succeeds
        
        return False
    
    async def _default_retry(
        self,
        component: str,
        error: Exception,
        context: Dict[str, Any],
    ) -> bool:
        """Default retry handler."""
        retry_func = context.get("retry_func")
        if retry_func:
            try:
                if asyncio.iscoroutinefunction(retry_func):
                    await retry_func()
                else:
                    retry_func()
                return True
            except Exception:
                return False
        return False
    
    async def execute_with_recovery(
        self,
        func: Callable,
        component: str,
        *args,
        **kwargs,
    ) -> Any:
        """
        Execute a function with automatic recovery.
        
        Args:
            func: Function to execute
            component: Component name for recovery lookup
            
        Returns:
            Function result
            
        Raises:
            Exception if all recovery attempts fail
        """
        try:
            if asyncio.iscoroutinefunction(func):
                return await func(*args, **kwargs)
            return func(*args, **kwargs)
        except Exception as e:
            context = {
                "retry_func": lambda: func(*args, **kwargs),
                "args": args,
                "kwargs": kwargs,
            }
            
            recovered = await self.recover(component, e, context)
            
            if recovered:
                # Retry after recovery
                if asyncio.iscoroutinefunction(func):
                    return await func(*args, **kwargs)
                return func(*args, **kwargs)
            
            raise
    
    def get_attempts(
        self,
        component: Optional[str] = None,
        strategy: Optional[RecoveryStrategy] = None,
        limit: int = 100,
    ) -> List[RecoveryAttempt]:
        """Get recovery attempts."""
        attempts = self._attempts
        
        if component:
            attempts = [a for a in attempts if a.component == component]
        if strategy:
            attempts = [a for a in attempts if a.strategy == strategy]
        
        return attempts[-limit:]
    
    def get_component_state(self, component: str) -> str:
        """Get current state of a component."""
        return self._component_states.get(component, "unknown")
    
    def reset_component(self, component: str) -> None:
        """Reset component recovery state."""
        if component in self._component_states:
            del self._component_states[component]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get recovery statistics."""
        successful = sum(1 for a in self._attempts if a.success)
        failed = sum(1 for a in self._attempts if not a.success)
        
        return {
            "total_attempts": len(self._attempts),
            "successful_attempts": successful,
            "failed_attempts": failed,
            "success_rate": successful / len(self._attempts) if self._attempts else 0,
            "registered_plans": len(self._plans),
            "registered_handlers": len(self._handlers),
        }
