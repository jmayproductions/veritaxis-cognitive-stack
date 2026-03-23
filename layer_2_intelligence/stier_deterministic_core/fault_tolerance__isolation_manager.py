# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Isolation Manager
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Set
from enum import Enum
import uuid
import asyncio
import copy


class IsolationLevel(str, Enum):
    """Isolation levels."""
    NONE = "none"           # No isolation
    COPY = "copy"           # Shallow copy isolation
    DEEP_COPY = "deep_copy" # Deep copy isolation
    SNAPSHOT = "snapshot"   # Full snapshot isolation
    CONTAINER = "container" # Container-level isolation


@dataclass
class IsolationContext:
    """Isolated execution context."""
    context_id: str
    level: IsolationLevel
    created_at: datetime
    state: Dict[str, Any] = field(default_factory=dict)
    parent_id: Optional[str] = None
    changes: List[str] = field(default_factory=list)


class IsolationManager:
    """
    Manages execution isolation for fault tolerance.
    
    Provides:
    - State isolation
    - Failure containment
    - Side-effect control
    """
    
    def __init__(self, default_level: IsolationLevel = IsolationLevel.DEEP_COPY):
        self._default_level = default_level
        self._contexts: Dict[str, IsolationContext] = {}
        self._active_context: Optional[str] = None
        self._protected_keys: Set[str] = set()
    
    def create_context(
        self,
        level: Optional[IsolationLevel] = None,
        parent_id: Optional[str] = None,
        initial_state: Optional[Dict[str, Any]] = None,
    ) -> IsolationContext:
        """Create an isolated context."""
        level = level or self._default_level
        context_id = str(uuid.uuid4())
        
        # Inherit state from parent if specified
        state = {}
        if parent_id and parent_id in self._contexts:
            parent = self._contexts[parent_id]
            state = self._isolate_state(parent.state, level)
        elif initial_state:
            state = self._isolate_state(initial_state, level)
        
        context = IsolationContext(
            context_id=context_id,
            level=level,
            created_at=datetime.now(),
            state=state,
            parent_id=parent_id,
        )
        
        self._contexts[context_id] = context
        return context
    
    def _isolate_state(
        self,
        state: Dict[str, Any],
        level: IsolationLevel,
    ) -> Dict[str, Any]:
        """Isolate state based on isolation level."""
        if level == IsolationLevel.NONE:
            return state
        elif level == IsolationLevel.COPY:
            return state.copy()
        elif level in (IsolationLevel.DEEP_COPY, IsolationLevel.SNAPSHOT):
            return copy.deepcopy(state)
        else:
            return copy.deepcopy(state)
    
    def enter_context(self, context_id: str) -> bool:
        """Enter an isolation context."""
        if context_id in self._contexts:
            self._active_context = context_id
            return True
        return False
    
    def exit_context(self) -> Optional[IsolationContext]:
        """Exit current isolation context."""
        if self._active_context:
            context = self._contexts.get(self._active_context)
            self._active_context = None
            return context
        return None
    
    def get_active_context(self) -> Optional[IsolationContext]:
        """Get the active isolation context."""
        if self._active_context:
            return self._contexts.get(self._active_context)
        return None
    
    def set_state(
        self,
        key: str,
        value: Any,
        context_id: Optional[str] = None,
    ) -> bool:
        """Set state in isolation context."""
        ctx_id = context_id or self._active_context
        if not ctx_id or ctx_id not in self._contexts:
            return False
        
        if key in self._protected_keys:
            return False
        
        context = self._contexts[ctx_id]
        old_value = context.state.get(key)
        context.state[key] = self._isolate_value(value, context.level)
        
        if old_value != value:
            context.changes.append(f"{key}: {old_value} -> {value}")
        
        return True
    
    def get_state(
        self,
        key: str,
        context_id: Optional[str] = None,
        default: Any = None,
    ) -> Any:
        """Get state from isolation context."""
        ctx_id = context_id or self._active_context
        if not ctx_id or ctx_id not in self._contexts:
            return default
        
        context = self._contexts[ctx_id]
        value = context.state.get(key, default)
        
        # Return isolated copy if needed
        return self._isolate_value(value, context.level)
    
    def _isolate_value(self, value: Any, level: IsolationLevel) -> Any:
        """Isolate a single value based on level."""
        if level in (IsolationLevel.NONE, IsolationLevel.COPY):
            return value
        return copy.deepcopy(value)
    
    def protect_key(self, key: str) -> None:
        """Protect a key from modification."""
        self._protected_keys.add(key)
    
    def unprotect_key(self, key: str) -> None:
        """Remove protection from a key."""
        self._protected_keys.discard(key)
    
    def merge_to_parent(
        self,
        context_id: str,
        keys: Optional[List[str]] = None,
    ) -> bool:
        """Merge context changes to parent."""
        if context_id not in self._contexts:
            return False
        
        context = self._contexts[context_id]
        if not context.parent_id or context.parent_id not in self._contexts:
            return False
        
        parent = self._contexts[context.parent_id]
        
        keys_to_merge = keys or list(context.state.keys())
        for key in keys_to_merge:
            if key in context.state and key not in self._protected_keys:
                parent.state[key] = self._isolate_value(
                    context.state[key],
                    parent.level,
                )
        
        return True
    
    def discard_context(self, context_id: str) -> bool:
        """Discard an isolation context without merging."""
        if context_id in self._contexts:
            del self._contexts[context_id]
            if self._active_context == context_id:
                self._active_context = None
            return True
        return False
    
    def get_changes(
        self,
        context_id: Optional[str] = None,
    ) -> List[str]:
        """Get list of changes in a context."""
        ctx_id = context_id or self._active_context
        if ctx_id and ctx_id in self._contexts:
            return self._contexts[ctx_id].changes.copy()
        return []
    
    async def execute_isolated(
        self,
        func: Callable,
        *args,
        level: Optional[IsolationLevel] = None,
        initial_state: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> tuple[Any, IsolationContext]:
        """Execute a function in isolation."""
        context = self.create_context(
            level=level,
            initial_state=initial_state,
        )
        
        self.enter_context(context.context_id)
        try:
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            return result, context
        finally:
            self.exit_context()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get isolation manager statistics."""
        return {
            "total_contexts": len(self._contexts),
            "active_context": self._active_context,
            "protected_keys": len(self._protected_keys),
            "default_level": self._default_level.value,
        }
