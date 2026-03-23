# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Core Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional, TYPE_CHECKING
import uuid


@dataclass
class BridgeConfig:
    """Configuration for core bridge."""
    enable_snapshots: bool = True
    enable_hashing: bool = True
    enable_auditing: bool = True
    enable_rollback: bool = True


class CoreBridge:
    """
    Bridge to S_TIER_LLM_CORE framework.
    
    Integrates:
    - Deterministic execution
    - State management
    - Lifecycle hooks
    """
    
    def __init__(
        self,
        config: Optional[BridgeConfig] = None,
    ):
        self.config = config or BridgeConfig()
        self._core_instance = None
        self._initialized = False
        self._hooks: Dict[str, list] = {
            "pre_execute": [],
            "post_execute": [],
            "on_state_change": [],
            "on_error": [],
        }
    
    def initialize(
        self,
        core_instance: Any = None,
    ) -> bool:
        """Initialize the bridge with a core instance."""
        self._core_instance = core_instance
        self._initialized = True
        return True
    
    def is_initialized(self) -> bool:
        """Check if bridge is initialized."""
        return self._initialized
    
    def wrap_execution(
        self,
        func: callable,
        execution_id: Optional[str] = None,
    ) -> callable:
        """Wrap a function with deterministic execution."""
        execution_id = execution_id or str(uuid.uuid4())
        
        async def wrapped(*args, **kwargs):
            # Pre-execution hooks
            context = {
                "execution_id": execution_id,
                "args": args,
                "kwargs": kwargs,
                "started_at": datetime.now(),
            }
            
            for hook in self._hooks["pre_execute"]:
                await self._call_hook(hook, context)
            
            try:
                # Execute function
                import asyncio
                if asyncio.iscoroutinefunction(func):
                    result = await func(*args, **kwargs)
                else:
                    result = func(*args, **kwargs)
                
                context["result"] = result
                context["success"] = True
                
            except Exception as e:
                context["error"] = e
                context["success"] = False
                
                for hook in self._hooks["on_error"]:
                    await self._call_hook(hook, context)
                raise
            
            finally:
                context["completed_at"] = datetime.now()
                
                for hook in self._hooks["post_execute"]:
                    await self._call_hook(hook, context)
            
            return result
        
        return wrapped
    
    async def _call_hook(self, hook: callable, context: Dict[str, Any]) -> None:
        """Call a hook function."""
        import asyncio
        if asyncio.iscoroutinefunction(hook):
            await hook(context)
        else:
            hook(context)
    
    def add_hook(self, event: str, hook: callable) -> None:
        """Add an event hook."""
        if event in self._hooks:
            self._hooks[event].append(hook)
    
    def remove_hook(self, event: str, hook: callable) -> bool:
        """Remove an event hook."""
        if event in self._hooks and hook in self._hooks[event]:
            self._hooks[event].remove(hook)
            return True
        return False
    
    def get_state(self, key: str) -> Optional[Any]:
        """Get state from core instance."""
        if self._core_instance and hasattr(self._core_instance, "get_state"):
            return self._core_instance.get_state(key)
        return None
    
    def set_state(self, key: str, value: Any) -> bool:
        """Set state in core instance."""
        if self._core_instance and hasattr(self._core_instance, "set_state"):
            self._core_instance.set_state(key, value)
            
            for hook in self._hooks["on_state_change"]:
                try:
                    hook({"key": key, "value": value})
                except Exception:
                    pass
            
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        return {
            "initialized": self._initialized,
            "has_core": self._core_instance is not None,
            "hooks": {k: len(v) for k, v in self._hooks.items()},
            "config": {
                "snapshots": self.config.enable_snapshots,
                "hashing": self.config.enable_hashing,
                "auditing": self.config.enable_auditing,
                "rollback": self.config.enable_rollback,
            },
        }
