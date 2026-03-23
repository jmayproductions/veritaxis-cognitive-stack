# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Execution Replayer
# ═══════════════════════════════════════════════════════════════════════════════
# Replays recorded executions for debugging and testing.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set

from ...core import BaseModule, Result, Ok, Err, CoreException
from .recorder import ExecutionEvent, ExecutionTrace, EventType


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class ReplayMode(Enum):
    """Replay execution modes."""
    FULL = auto()           # Replay all events
    LLM_ONLY = auto()       # Only replay LLM interactions
    TOOLS_ONLY = auto()     # Only replay tool calls
    STEP_BY_STEP = auto()   # Interactive stepping
    FAST_FORWARD = auto()   # Skip to specific checkpoint


@dataclass
class ReplayResult:
    """Result of a replay operation."""
    run_id: str
    original_run_id: str
    events_replayed: int
    events_skipped: int
    divergences: List[Dict[str, Any]] = field(default_factory=list)
    duration_ms: float = 0.0
    success: bool = True
    error: Optional[str] = None


@dataclass
class ReplayState:
    """Current state during replay."""
    current_event_index: int = 0
    is_paused: bool = False
    breakpoints: Set[str] = field(default_factory=set)
    llm_responses: Dict[str, str] = field(default_factory=dict)
    tool_results: Dict[str, Any] = field(default_factory=dict)


# ═══════════════════════════════════════════════════════════════════════════════
# EXECUTION REPLAYER
# ═══════════════════════════════════════════════════════════════════════════════

class ExecutionReplayer(BaseModule):
    """
    Replays recorded execution traces.
    
    Features:
    - Full execution replay
    - Step-by-step debugging
    - LLM response mocking
    - Tool result injection
    - Divergence detection
    
    Example:
        replayer = ExecutionReplayer()
        
        async with replayer.lifecycle():
            # Load a trace
            replayer.load(Path("traces/run.json"))
            
            # Replay with mocked LLM responses
            result = await replayer.replay(
                mode=ReplayMode.FULL,
                mock_llm=True,
            )
            
            print(f"Replayed {result.events_replayed} events")
    """
    
    MODULE_NAME: ClassVar[str] = "ExecutionReplayer"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"replay", "debugging", "testing"}
    
    def __init__(
        self,
        detect_divergence: bool = True,
        **kwargs,
    ):
        """
        Initialize the replayer.
        
        Args:
            detect_divergence: Check for execution differences
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._detect_divergence = detect_divergence
        self._trace: Optional[ExecutionTrace] = None
        self._state = ReplayState()
        self._event_handlers: Dict[EventType, List[Callable]] = {}
    
    def load(self, path: Path) -> Result[ExecutionTrace, Exception]:
        """
        Load an execution trace from disk.
        
        Args:
            path: Path to the trace file
            
        Returns:
            Result containing the loaded trace
        """
        try:
            with open(path) as f:
                data = json.load(f)
            
            events = [
                ExecutionEvent.from_dict(e) for e in data.get("events", [])
            ]
            
            self._trace = ExecutionTrace(
                run_id=data["run_id"],
                started_at=datetime.fromisoformat(data["started_at"]),
                ended_at=datetime.fromisoformat(data["ended_at"]) if data.get("ended_at") else None,
                events=events,
                metadata=data.get("metadata", {}),
            )
            
            self._state = ReplayState()
            
            # Index LLM responses and tool results for mocking
            for event in events:
                if event.type == EventType.LLM_RESPONSE:
                    request_id = event.data.get("request_id")
                    if request_id:
                        self._state.llm_responses[request_id] = event.data.get("content", "")
                
                elif event.type == EventType.TOOL_RESULT:
                    call_id = event.data.get("call_id")
                    if call_id:
                        self._state.tool_results[call_id] = event.data.get("result")
            
            return Ok(self._trace)
            
        except Exception as e:
            return Err(e)
    
    def load_trace(self, trace: ExecutionTrace) -> None:
        """Load a trace directly."""
        self._trace = trace
        self._state = ReplayState()
    
    async def replay(
        self,
        mode: ReplayMode = ReplayMode.FULL,
        mock_llm: bool = True,
        mock_tools: bool = True,
        stop_at: Optional[str] = None,
        on_event: Optional[Callable[[ExecutionEvent], None]] = None,
    ) -> ReplayResult:
        """
        Replay the loaded execution trace.
        
        Args:
            mode: Replay mode
            mock_llm: Use recorded LLM responses
            mock_tools: Use recorded tool results
            stop_at: Event ID to stop at
            on_event: Callback for each event
            
        Returns:
            Replay result
        """
        if not self._trace:
            return ReplayResult(
                run_id="",
                original_run_id="",
                events_replayed=0,
                events_skipped=0,
                success=False,
                error="No trace loaded",
            )
        
        import time
        start_time = time.time()
        
        events_replayed = 0
        events_skipped = 0
        divergences = []
        
        try:
            for i, event in enumerate(self._trace.events):
                self._state.current_event_index = i
                
                # Check stop condition
                if stop_at and event.id == stop_at:
                    break
                
                # Check breakpoints
                if event.id in self._state.breakpoints:
                    self._state.is_paused = True
                    # In real impl, would wait for continue signal
                
                # Filter by mode
                if mode == ReplayMode.LLM_ONLY:
                    if event.type not in (EventType.LLM_REQUEST, EventType.LLM_RESPONSE):
                        events_skipped += 1
                        continue
                        
                elif mode == ReplayMode.TOOLS_ONLY:
                    if event.type not in (EventType.TOOL_CALL, EventType.TOOL_RESULT):
                        events_skipped += 1
                        continue
                
                # Execute event handlers
                if event.type in self._event_handlers:
                    for handler in self._event_handlers[event.type]:
                        await self._call_handler(handler, event)
                
                # Callback
                if on_event:
                    on_event(event)
                
                events_replayed += 1
            
            duration_ms = (time.time() - start_time) * 1000
            
            return ReplayResult(
                run_id=f"replay-{self._trace.run_id}",
                original_run_id=self._trace.run_id,
                events_replayed=events_replayed,
                events_skipped=events_skipped,
                divergences=divergences,
                duration_ms=duration_ms,
                success=True,
            )
            
        except Exception as e:
            return ReplayResult(
                run_id=f"replay-{self._trace.run_id}",
                original_run_id=self._trace.run_id,
                events_replayed=events_replayed,
                events_skipped=events_skipped,
                divergences=divergences,
                duration_ms=(time.time() - start_time) * 1000,
                success=False,
                error=str(e),
            )
    
    async def _call_handler(
        self,
        handler: Callable,
        event: ExecutionEvent,
    ) -> None:
        """Call an event handler."""
        result = handler(event)
        if hasattr(result, '__await__'):
            await result
    
    def add_handler(
        self,
        event_type: EventType,
        handler: Callable[[ExecutionEvent], None],
    ) -> None:
        """Add an event handler."""
        if event_type not in self._event_handlers:
            self._event_handlers[event_type] = []
        self._event_handlers[event_type].append(handler)
    
    def set_breakpoint(self, event_id: str) -> None:
        """Set a breakpoint at an event."""
        self._state.breakpoints.add(event_id)
    
    def clear_breakpoint(self, event_id: str) -> None:
        """Clear a breakpoint."""
        self._state.breakpoints.discard(event_id)
    
    def get_llm_response(self, request_id: str) -> Optional[str]:
        """Get a recorded LLM response for mocking."""
        return self._state.llm_responses.get(request_id)
    
    def get_tool_result(self, call_id: str) -> Optional[Any]:
        """Get a recorded tool result for mocking."""
        return self._state.tool_results.get(call_id)
    
    def get_events_by_type(self, event_type: EventType) -> List[ExecutionEvent]:
        """Get all events of a specific type."""
        if not self._trace:
            return []
        return [e for e in self._trace.events if e.type == event_type]
    
    def get_event(self, event_id: str) -> Optional[ExecutionEvent]:
        """Get an event by ID."""
        if not self._trace:
            return None
        for event in self._trace.events:
            if event.id == event_id:
                return event
        return None
    
    @property
    def current_event(self) -> Optional[ExecutionEvent]:
        """Get the current event during replay."""
        if not self._trace or self._state.current_event_index >= len(self._trace.events):
            return None
        return self._trace.events[self._state.current_event_index]
    
    @property
    def trace(self) -> Optional[ExecutionTrace]:
        """Get the loaded trace."""
        return self._trace
