"""
MaySkull UI Binding Fusion v1.0.0 - Unified UI bindings
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable, Set
from uuid import UUID, uuid4
from enum import Enum
import threading
import logging

logger = logging.getLogger(__name__)

class UIFramework(Enum):
    REACT = "react"
    VUE = "vue"
    SVELTE = "svelte"
    NATIVE = "native"
    CLI = "cli"
    API = "api"

class BindingType(Enum):
    STATE = "state"
    EVENT = "event"
    ACTION = "action"
    STREAM = "stream"

@dataclass
class UIBinding:
    binding_id: UUID
    name: str
    binding_type: BindingType
    source: str
    target: str
    framework: UIFramework
    handler: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class UIComponent:
    component_id: UUID
    name: str
    framework: UIFramework
    bindings: Set[UUID] = field(default_factory=set)
    props: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

class UIBindingFusion:
    """Unified UI bindings across all MaySkull systems"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._bindings: Dict[UUID, UIBinding] = {}
        self._components: Dict[UUID, UIComponent] = {}
        self._state: Dict[str, Any] = {}
        self._subscribers: Dict[str, List[Callable]] = {}
        logger.info("MaySkull UIBindingFusion initialized")
    
    def create_binding(self, name: str, binding_type: BindingType, source: str, 
                      target: str, framework: UIFramework, handler: Optional[Callable] = None) -> UIBinding:
        with self._lock:
            binding = UIBinding(
                binding_id=uuid4(), name=name, binding_type=binding_type,
                source=source, target=target, framework=framework, handler=handler
            )
            self._bindings[binding.binding_id] = binding
            return binding
    
    def register_component(self, name: str, framework: UIFramework, props: Optional[Dict] = None) -> UIComponent:
        with self._lock:
            component = UIComponent(
                component_id=uuid4(), name=name, framework=framework, props=props or {}
            )
            self._components[component.component_id] = component
            return component
    
    def bind_component(self, component_id: UUID, binding_id: UUID) -> bool:
        with self._lock:
            component = self._components.get(component_id)
            if not component or binding_id not in self._bindings:
                return False
            component.bindings.add(binding_id)
            return True
    
    def set_state(self, key: str, value: Any) -> None:
        with self._lock:
            self._state[key] = value
            self._notify_subscribers(key, value)
    
    def get_state(self, key: str, default: Any = None) -> Any:
        with self._lock:
            return self._state.get(key, default)
    
    def subscribe(self, key: str, callback: Callable) -> None:
        with self._lock:
            if key not in self._subscribers:
                self._subscribers[key] = []
            self._subscribers[key].append(callback)
    
    def _notify_subscribers(self, key: str, value: Any) -> None:
        for callback in self._subscribers.get(key, []):
            try:
                callback(key, value)
            except Exception as e:
                logger.error(f"Subscriber error for {key}: {e}")
    
    def emit_event(self, event_name: str, data: Any = None) -> None:
        for binding in self._bindings.values():
            if binding.binding_type == BindingType.EVENT and binding.source == event_name:
                if binding.handler:
                    binding.handler(data)
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_bindings": len(self._bindings),
                "total_components": len(self._components),
                "state_keys": len(self._state),
                "total_subscribers": sum(len(s) for s in self._subscribers.values())
            }
