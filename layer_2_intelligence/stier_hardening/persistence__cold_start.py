# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Cold Start Restorer
# ═══════════════════════════════════════════════════════════════════════════════
# Restores system state after cold start or crash.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set

from ...core import BaseModule, Result, Ok, Err, CoreException
from .session_state import SessionState
from .persistence_engine import StatePersistenceEngine


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class RestorationStrategy(Enum):
    """Strategies for cold start restoration."""
    FULL = auto()           # Restore everything
    MINIMAL = auto()        # Only restore essential state
    LAZY = auto()           # Restore on demand
    CHECKPOINT = auto()     # Restore from last checkpoint
    SELECTIVE = auto()      # Restore specific components


@dataclass
class RestorationPlan:
    """Plan for system restoration."""
    strategy: RestorationStrategy
    components: List[str] = field(default_factory=list)
    sessions_to_restore: List[str] = field(default_factory=list)
    checkpoints_to_use: List[str] = field(default_factory=list)
    priority_order: List[str] = field(default_factory=list)


@dataclass
class RestorationResult:
    """Result of restoration."""
    success: bool
    strategy: RestorationStrategy
    components_restored: List[str] = field(default_factory=list)
    components_failed: List[str] = field(default_factory=list)
    sessions_restored: int = 0
    duration_ms: float = 0.0
    errors: List[str] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# COLD START RESTORER
# ═══════════════════════════════════════════════════════════════════════════════

class ColdStartRestorer(BaseModule):
    """
    Manages system restoration after cold start.
    
    Features:
    - Component restoration
    - Session recovery
    - Checkpoint restoration
    - Lazy loading
    - Priority ordering
    
    Example:
        restorer = ColdStartRestorer(
            persistence_engine=engine,
            strategy=RestorationStrategy.CHECKPOINT,
        )
        
        async with restorer.lifecycle():
            # Create restoration plan
            plan = await restorer.create_plan()
            
            # Execute restoration
            result = await restorer.restore(plan)
            
            if result.success:
                print(f"Restored {result.sessions_restored} sessions")
    """
    
    MODULE_NAME: ClassVar[str] = "ColdStartRestorer"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"restoration", "recovery", "cold-start"}
    
    def __init__(
        self,
        persistence_engine: Optional[StatePersistenceEngine] = None,
        strategy: RestorationStrategy = RestorationStrategy.FULL,
        **kwargs,
    ):
        """
        Initialize the cold start restorer.
        
        Args:
            persistence_engine: Engine for state persistence
            strategy: Default restoration strategy
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._persistence_engine = persistence_engine
        self._strategy = strategy
        
        # Component restoration handlers
        self._component_handlers: Dict[str, Callable] = {}
        self._component_priorities: Dict[str, int] = {}
        
        # Restoration state
        self._restoration_in_progress = False
        self._last_restoration: Optional[RestorationResult] = None
    
    def register_component(
        self,
        name: str,
        restore_handler: Callable,
        priority: int = 0,
    ) -> None:
        """
        Register a component for restoration.
        
        Args:
            name: Component name
            restore_handler: Async function to restore component
            priority: Higher priority = restored first
        """
        self._component_handlers[name] = restore_handler
        self._component_priorities[name] = priority
    
    async def create_plan(
        self,
        strategy: Optional[RestorationStrategy] = None,
        components: Optional[List[str]] = None,
    ) -> RestorationPlan:
        """
        Create a restoration plan.
        
        Args:
            strategy: Override default strategy
            components: Specific components to restore
            
        Returns:
            Restoration plan
        """
        strategy = strategy or self._strategy
        
        # Get components to restore
        if components:
            target_components = components
        else:
            target_components = list(self._component_handlers.keys())
        
        # Sort by priority
        target_components.sort(
            key=lambda c: self._component_priorities.get(c, 0),
            reverse=True,
        )
        
        # Get sessions to restore
        sessions_to_restore = []
        if self._persistence_engine and strategy != RestorationStrategy.MINIMAL:
            sessions_to_restore = await self._persistence_engine.list_sessions()
        
        return RestorationPlan(
            strategy=strategy,
            components=target_components,
            sessions_to_restore=sessions_to_restore,
            priority_order=target_components,
        )
    
    async def restore(
        self,
        plan: Optional[RestorationPlan] = None,
    ) -> RestorationResult:
        """
        Execute restoration plan.
        
        Args:
            plan: Restoration plan (created if not provided)
            
        Returns:
            Restoration result
        """
        import time
        start_time = time.time()
        
        if self._restoration_in_progress:
            return RestorationResult(
                success=False,
                strategy=self._strategy,
                errors=["Restoration already in progress"],
            )
        
        self._restoration_in_progress = True
        
        try:
            # Create plan if not provided
            if not plan:
                plan = await self.create_plan()
            
            components_restored = []
            components_failed = []
            errors = []
            
            # Restore components
            for component in plan.components:
                if component not in self._component_handlers:
                    components_failed.append(component)
                    errors.append(f"No handler for component: {component}")
                    continue
                
                try:
                    handler = self._component_handlers[component]
                    result = handler()
                    if hasattr(result, '__await__'):
                        result = await result
                    
                    if result:
                        components_restored.append(component)
                    else:
                        components_failed.append(component)
                        
                except Exception as e:
                    components_failed.append(component)
                    errors.append(f"Failed to restore {component}: {e}")
            
            # Restore sessions
            sessions_restored = 0
            if self._persistence_engine and plan.strategy != RestorationStrategy.LAZY:
                for session_id in plan.sessions_to_restore:
                    try:
                        result = await self._persistence_engine.restore(session_id)
                        if result.is_ok():
                            sessions_restored += 1
                    except Exception as e:
                        errors.append(f"Failed to restore session {session_id}: {e}")
            
            duration_ms = (time.time() - start_time) * 1000
            
            result = RestorationResult(
                success=len(components_failed) == 0,
                strategy=plan.strategy,
                components_restored=components_restored,
                components_failed=components_failed,
                sessions_restored=sessions_restored,
                duration_ms=duration_ms,
                errors=errors,
            )
            
            self._last_restoration = result
            return result
            
        finally:
            self._restoration_in_progress = False
    
    async def restore_lazy(
        self,
        component: str,
    ) -> Result[bool, Exception]:
        """
        Lazy restore a single component on demand.
        
        Args:
            component: Component to restore
            
        Returns:
            Result indicating success
        """
        if component not in self._component_handlers:
            return Err(CoreException(f"Unknown component: {component}"))
        
        try:
            handler = self._component_handlers[component]
            result = handler()
            if hasattr(result, '__await__'):
                result = await result
            
            return Ok(bool(result))
            
        except Exception as e:
            return Err(e)
    
    async def restore_session_on_demand(
        self,
        session_id: str,
    ) -> Result[SessionState, Exception]:
        """
        Restore a specific session on demand.
        
        Args:
            session_id: Session to restore
            
        Returns:
            Result containing session state
        """
        if not self._persistence_engine:
            return Err(CoreException("No persistence engine configured"))
        
        return await self._persistence_engine.restore(session_id)
    
    @property
    def is_restoring(self) -> bool:
        """Check if restoration is in progress."""
        return self._restoration_in_progress
    
    @property
    def last_restoration(self) -> Optional[RestorationResult]:
        """Get the last restoration result."""
        return self._last_restoration
