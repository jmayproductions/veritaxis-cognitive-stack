# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Core Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type, TYPE_CHECKING

if TYPE_CHECKING:
    from ..core.testbed_engine import IntelligenceTestbed


@dataclass
class CoreConnection:
    """Represents a connection to a core framework component."""
    name: str
    component: Any
    healthy: bool = True
    last_check: Optional[float] = None


class CoreBridge:
    """
    Bridge connecting testbed to S_TIER_LLM_CORE framework.
    
    Provides unified access to all framework components
    for testing purposes.
    """
    
    def __init__(self):
        self._connections: Dict[str, CoreConnection] = {}
        self._core = None
        self._initialized = False
    
    async def initialize(self, core_module: Any = None) -> bool:
        """
        Initialize connection to framework core.
        
        Args:
            core_module: Optional core module reference
            
        Returns:
            True if initialization successful
        """
        if core_module:
            self._core = core_module
        else:
            # Try to import core module
            try:
                from S_TIER_LLM_CORE import core
                self._core = core
            except ImportError:
                # Try relative import
                try:
                    from ... import core
                    self._core = core
                except ImportError:
                    return False
        
        self._initialized = True
        return True
    
    def register_component(
        self,
        name: str,
        component: Any,
    ) -> None:
        """Register a core component for testing."""
        self._connections[name] = CoreConnection(
            name=name,
            component=component,
        )
    
    def get_component(self, name: str) -> Optional[Any]:
        """Get a registered component by name."""
        conn = self._connections.get(name)
        return conn.component if conn else None
    
    def get_registry(self, registry_name: str) -> Optional[Any]:
        """Get a framework registry by name."""
        if not self._core:
            return None
        
        # Try to get registry from core
        registry_map = {
            "provider": "ProviderRegistry",
            "agent": "AgentRegistry",
            "tool": "ToolRegistry",
            "memory": "MemoryRegistry",
            "rag": "RAGRegistry",
            "orchestrator": "OrchestratorRegistry",
            "plugin": "PluginRegistry",
        }
        
        registry_class = registry_map.get(registry_name)
        if registry_class and hasattr(self._core, registry_class):
            return getattr(self._core, registry_class)
        
        return None
    
    async def health_check(self) -> Dict[str, bool]:
        """Check health of all connected components."""
        import time
        
        results = {}
        
        for name, conn in self._connections.items():
            try:
                if hasattr(conn.component, 'health_check'):
                    healthy = await conn.component.health_check()
                elif hasattr(conn.component, 'is_healthy'):
                    healthy = conn.component.is_healthy()
                elif hasattr(conn.component, 'ping'):
                    healthy = await conn.component.ping()
                else:
                    healthy = conn.component is not None
                
                conn.healthy = healthy
                conn.last_check = time.time()
                results[name] = healthy
                
            except Exception:
                conn.healthy = False
                results[name] = False
        
        return results
    
    def get_all_components(self) -> Dict[str, Any]:
        """Get all registered components."""
        return {
            name: conn.component
            for name, conn in self._connections.items()
        }
    
    def get_healthy_components(self) -> Dict[str, Any]:
        """Get only healthy components."""
        return {
            name: conn.component
            for name, conn in self._connections.items()
            if conn.healthy
        }
    
    @property
    def is_initialized(self) -> bool:
        """Check if bridge is initialized."""
        return self._initialized
    
    @property
    def core(self) -> Optional[Any]:
        """Get core module reference."""
        return self._core
    
    def create_test_context(self) -> Dict[str, Any]:
        """Create a context dictionary for tests."""
        return {
            "core": self._core,
            "components": self.get_all_components(),
            "bridge": self,
        }
