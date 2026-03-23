# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - State Machine
# ═══════════════════════════════════════════════════════════════════════════════
# Finite state machine for workflow orchestration.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreException,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class State:
    """A state in the state machine."""
    id: str
    name: str
    on_enter: Optional[Callable[..., Any]] = None
    on_exit: Optional[Callable[..., Any]] = None
    is_initial: bool = False
    is_final: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Transition:
    """A transition between states."""
    id: str
    from_state: str
    to_state: str
    trigger: str
    condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    action: Optional[Callable[[Dict[str, Any]], Any]] = None
    priority: int = 0


@dataclass
class TransitionEvent:
    """Event for a transition."""
    transition_id: str
    from_state: str
    to_state: str
    trigger: str
    context: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class StateMachineConfig:
    """Configuration for state machine."""
    max_transitions: int = 1000  # Prevent infinite loops
    auto_advance: bool = False  # Auto-advance on condition-only transitions


# ═══════════════════════════════════════════════════════════════════════════════
# STATE MACHINE
# ═══════════════════════════════════════════════════════════════════════════════

class StateMachine(BaseModule[str, str]):
    """
    Finite state machine for workflow orchestration.
    
    Features:
    - State enter/exit hooks
    - Conditional transitions
    - Transition actions
    - History tracking
    
    Example:
        sm = StateMachine()
        
        sm.add_state(State(id="idle", name="Idle", is_initial=True))
        sm.add_state(State(id="processing", name="Processing"))
        sm.add_state(State(id="done", name="Done", is_final=True))
        
        sm.add_transition(Transition(
            id="start",
            from_state="idle",
            to_state="processing",
            trigger="start",
        ))
        
        sm.add_transition(Transition(
            id="complete",
            from_state="processing",
            to_state="done",
            trigger="complete",
        ))
        
        async with sm.lifecycle() as m:
            await m.trigger("start")
            await m.trigger("complete")
            print(m.current_state)  # "done"
    """
    
    MODULE_NAME: ClassVar[str] = "StateMachine"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"orchestration", "state_machine"}
    
    def __init__(
        self,
        config: Optional[StateMachineConfig] = None,
        **kwargs,
    ):
        """Initialize the state machine."""
        super().__init__(**kwargs)
        
        self._config = config or StateMachineConfig()
        self._states: Dict[str, State] = {}
        self._transitions: Dict[str, Transition] = {}
        self._current_state: Optional[str] = None
        self._context: Dict[str, Any] = {}
        self._history: List[TransitionEvent] = []
        self._transition_count = 0
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CONFIGURATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_state(self, state: State) -> None:
        """Add a state to the machine."""
        self._states[state.id] = state
        if state.is_initial and self._current_state is None:
            self._current_state = state.id
    
    def add_states(self, states: List[State]) -> None:
        """Add multiple states."""
        for state in states:
            self.add_state(state)
    
    def add_transition(self, transition: Transition) -> None:
        """Add a transition to the machine."""
        self._transitions[transition.id] = transition
    
    def add_transitions(self, transitions: List[Transition]) -> None:
        """Add multiple transitions."""
        for transition in transitions:
            self.add_transition(transition)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROPERTIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def current_state(self) -> Optional[str]:
        """Get the current state ID."""
        return self._current_state
    
    @property
    def current_state_object(self) -> Optional[State]:
        """Get the current state object."""
        if self._current_state:
            return self._states.get(self._current_state)
        return None
    
    @property
    def context(self) -> Dict[str, Any]:
        """Get the context."""
        return self._context.copy()
    
    @property
    def history(self) -> List[TransitionEvent]:
        """Get transition history."""
        return self._history.copy()
    
    @property
    def is_in_final_state(self) -> bool:
        """Check if in a final state."""
        state = self.current_state_object
        return state.is_final if state else False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # OPERATIONS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_context(self, key: str, value: Any) -> None:
        """Set a context value."""
        self._context[key] = value
    
    def update_context(self, data: Dict[str, Any]) -> None:
        """Update context with multiple values."""
        self._context.update(data)
    
    def reset(self) -> None:
        """Reset to initial state."""
        self._context.clear()
        self._history.clear()
        self._transition_count = 0
        
        # Find initial state
        for state in self._states.values():
            if state.is_initial:
                self._current_state = state.id
                return
        
        # Fall back to first state
        if self._states:
            self._current_state = next(iter(self._states.keys()))
    
    def get_available_triggers(self) -> List[str]:
        """Get triggers available from current state."""
        if not self._current_state:
            return []
        
        triggers = set()
        for transition in self._transitions.values():
            if transition.from_state == self._current_state:
                triggers.add(transition.trigger)
        
        return list(triggers)
    
    async def trigger(
        self,
        trigger_name: str,
        data: Optional[Dict[str, Any]] = None,
    ) -> Result[str, Exception]:
        """
        Trigger a transition.
        
        Args:
            trigger_name: Name of the trigger
            data: Optional data to add to context
            
        Returns:
            Result containing new state or error
        """
        if not self._current_state:
            return Err(CoreException("State machine not initialized"))
        
        if self._transition_count >= self._config.max_transitions:
            return Err(CoreException("Max transitions exceeded"))
        
        # Update context
        if data:
            self._context.update(data)
        
        # Find matching transition
        candidates = [
            t for t in self._transitions.values()
            if t.from_state == self._current_state and t.trigger == trigger_name
        ]
        
        if not candidates:
            return Err(CoreException(
                f"No transition '{trigger_name}' from state '{self._current_state}'"
            ))
        
        # Sort by priority
        candidates.sort(key=lambda t: t.priority, reverse=True)
        
        # Find first transition with passing condition
        selected = None
        for transition in candidates:
            if transition.condition is None:
                selected = transition
                break
            try:
                if transition.condition(self._context):
                    selected = transition
                    break
            except Exception as e:
                self._logger.warning(f"Condition check failed: {e}")
        
        if not selected:
            return Err(CoreException(
                f"No valid transition for trigger '{trigger_name}' (conditions not met)"
            ))
        
        # Execute transition
        return await self._execute_transition(selected)
    
    async def _execute_transition(
        self,
        transition: Transition,
    ) -> Result[str, Exception]:
        """Execute a transition."""
        from_state = self._states.get(transition.from_state)
        to_state = self._states.get(transition.to_state)
        
        if not from_state or not to_state:
            return Err(CoreException("Invalid state in transition"))
        
        try:
            # Exit current state
            if from_state.on_exit:
                if callable(from_state.on_exit):
                    result = from_state.on_exit(self._context)
                    if hasattr(result, '__await__'):
                        await result
            
            # Execute transition action
            if transition.action:
                result = transition.action(self._context)
                if hasattr(result, '__await__'):
                    await result
            
            # Update state
            self._current_state = to_state.id
            self._transition_count += 1
            
            # Record history
            self._history.append(TransitionEvent(
                transition_id=transition.id,
                from_state=transition.from_state,
                to_state=transition.to_state,
                trigger=transition.trigger,
                context=self._context.copy(),
            ))
            
            # Enter new state
            if to_state.on_enter:
                if callable(to_state.on_enter):
                    result = to_state.on_enter(self._context)
                    if hasattr(result, '__await__'):
                        await result
            
            # Emit event
            await self._emit_event("state_changed", {
                "from_state": transition.from_state,
                "to_state": transition.to_state,
                "trigger": transition.trigger,
            })
            
            return Ok(to_state.id)
            
        except Exception as e:
            return Err(CoreException(f"Transition failed: {e}", cause=e))
    
    async def _execute(
        self,
        input: str,
        context: ExecutionContext,
    ) -> Result[str, Exception]:
        """Execute via BaseModule interface - trigger by name."""
        return await self.trigger(input)
