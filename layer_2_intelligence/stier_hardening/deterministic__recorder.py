# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Execution Recorder
# ═══════════════════════════════════════════════════════════════════════════════
# Records execution events for replay and debugging.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Set

from ...core import BaseModule, Result, Ok, Err, CoreException


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class EventType(Enum):
    """Types of execution events."""
    RUN_START = auto()
    RUN_END = auto()
    STAGE_START = auto()
    STAGE_END = auto()
    INPUT_RECEIVED = auto()
    OUTPUT_PRODUCED = auto()
    LLM_REQUEST = auto()
    LLM_RESPONSE = auto()
    TOOL_CALL = auto()
    TOOL_RESULT = auto()
    MEMORY_READ = auto()
    MEMORY_WRITE = auto()
    STATE_CHANGE = auto()
    ERROR = auto()
    CHECKPOINT = auto()


@dataclass
class ExecutionEvent:
    """A recorded execution event."""
    id: str
    type: EventType
    timestamp: datetime
    run_id: str
    stage_id: Optional[str] = None
    data: Dict[str, Any] = field(default_factory=dict)
    parent_id: Optional[str] = None
    sequence_number: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "type": self.type.name,
            "timestamp": self.timestamp.isoformat(),
            "run_id": self.run_id,
            "stage_id": self.stage_id,
            "data": self.data,
            "parent_id": self.parent_id,
            "sequence_number": self.sequence_number,
        }
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'ExecutionEvent':
        """Create from dictionary."""
        return cls(
            id=d["id"],
            type=EventType[d["type"]],
            timestamp=datetime.fromisoformat(d["timestamp"]),
            run_id=d["run_id"],
            stage_id=d.get("stage_id"),
            data=d.get("data", {}),
            parent_id=d.get("parent_id"),
            sequence_number=d.get("sequence_number", 0),
        )


@dataclass
class ExecutionTrace:
    """A complete execution trace."""
    run_id: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    events: List[ExecutionEvent] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "run_id": self.run_id,
            "started_at": self.started_at.isoformat(),
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "events": [e.to_dict() for e in self.events],
            "metadata": self.metadata,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# EXECUTION RECORDER
# ═══════════════════════════════════════════════════════════════════════════════

class ExecutionRecorder(BaseModule):
    """
    Records execution events for replay and debugging.
    
    Features:
    - Event capture with timestamps
    - LLM request/response recording
    - Tool call recording
    - State change tracking
    - Serialization to disk
    
    Example:
        recorder = ExecutionRecorder()
        
        async with recorder.lifecycle():
            run_id = recorder.start_run()
            
            recorder.record(EventType.INPUT_RECEIVED, {"prompt": "Hello"})
            recorder.record(EventType.LLM_REQUEST, {"model": "gpt-4"})
            recorder.record(EventType.LLM_RESPONSE, {"content": "Hi!"})
            
            recorder.end_run()
            
            # Save for replay
            recorder.save(Path("traces/run.json"))
    """
    
    MODULE_NAME: ClassVar[str] = "ExecutionRecorder"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"recording", "tracing", "replay"}
    
    def __init__(
        self,
        auto_checkpoint: bool = False,
        checkpoint_interval: int = 100,
        **kwargs,
    ):
        """
        Initialize the recorder.
        
        Args:
            auto_checkpoint: Automatically create checkpoints
            checkpoint_interval: Events between auto-checkpoints
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._auto_checkpoint = auto_checkpoint
        self._checkpoint_interval = checkpoint_interval
        
        self._current_trace: Optional[ExecutionTrace] = None
        self._sequence_counter = 0
        self._event_stack: List[str] = []  # For parent tracking
    
    @property
    def current_run_id(self) -> Optional[str]:
        """Get current run ID."""
        return self._current_trace.run_id if self._current_trace else None
    
    @property
    def event_count(self) -> int:
        """Get number of recorded events."""
        return len(self._current_trace.events) if self._current_trace else 0
    
    def start_run(
        self,
        run_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Start a new execution run.
        
        Args:
            run_id: Optional run ID (generated if not provided)
            metadata: Optional run metadata
            
        Returns:
            The run ID
        """
        run_id = run_id or f"run-{uuid.uuid4().hex[:16]}"
        
        self._current_trace = ExecutionTrace(
            run_id=run_id,
            started_at=datetime.utcnow(),
            metadata=metadata or {},
        )
        self._sequence_counter = 0
        self._event_stack = []
        
        # Record start event
        self.record(EventType.RUN_START, {"run_id": run_id})
        
        return run_id
    
    def end_run(self) -> Optional[ExecutionTrace]:
        """
        End the current execution run.
        
        Returns:
            The completed execution trace
        """
        if not self._current_trace:
            return None
        
        self.record(EventType.RUN_END, {})
        
        self._current_trace.ended_at = datetime.utcnow()
        trace = self._current_trace
        self._current_trace = None
        
        return trace
    
    def record(
        self,
        event_type: EventType,
        data: Dict[str, Any],
        stage_id: Optional[str] = None,
    ) -> ExecutionEvent:
        """
        Record an execution event.
        
        Args:
            event_type: Type of event
            data: Event data
            stage_id: Optional stage identifier
            
        Returns:
            The recorded event
        """
        if not self._current_trace:
            raise CoreException("No active run. Call start_run() first.")
        
        self._sequence_counter += 1
        
        event = ExecutionEvent(
            id=f"evt-{uuid.uuid4().hex[:12]}",
            type=event_type,
            timestamp=datetime.utcnow(),
            run_id=self._current_trace.run_id,
            stage_id=stage_id,
            data=data,
            parent_id=self._event_stack[-1] if self._event_stack else None,
            sequence_number=self._sequence_counter,
        )
        
        self._current_trace.events.append(event)
        
        # Auto-checkpoint
        if (
            self._auto_checkpoint and
            self._sequence_counter % self._checkpoint_interval == 0
        ):
            self.record(EventType.CHECKPOINT, {"sequence": self._sequence_counter})
        
        return event
    
    def start_stage(self, stage_id: str, data: Optional[Dict[str, Any]] = None) -> str:
        """Start a stage and track for nesting."""
        event = self.record(
            EventType.STAGE_START,
            {"stage_id": stage_id, **(data or {})},
            stage_id=stage_id,
        )
        self._event_stack.append(event.id)
        return event.id
    
    def end_stage(self, stage_id: str, data: Optional[Dict[str, Any]] = None) -> None:
        """End a stage."""
        self.record(
            EventType.STAGE_END,
            {"stage_id": stage_id, **(data or {})},
            stage_id=stage_id,
        )
        if self._event_stack:
            self._event_stack.pop()
    
    def record_llm_request(
        self,
        model: str,
        messages: List[Dict[str, Any]],
        **kwargs,
    ) -> str:
        """Record an LLM request."""
        event = self.record(EventType.LLM_REQUEST, {
            "model": model,
            "messages": messages,
            **kwargs,
        })
        return event.id
    
    def record_llm_response(
        self,
        request_id: str,
        content: str,
        usage: Optional[Dict[str, int]] = None,
        **kwargs,
    ) -> str:
        """Record an LLM response."""
        event = self.record(EventType.LLM_RESPONSE, {
            "request_id": request_id,
            "content": content,
            "usage": usage,
            **kwargs,
        })
        return event.id
    
    def record_tool_call(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
    ) -> str:
        """Record a tool call."""
        event = self.record(EventType.TOOL_CALL, {
            "tool": tool_name,
            "arguments": arguments,
        })
        return event.id
    
    def record_tool_result(
        self,
        call_id: str,
        result: Any,
        success: bool = True,
    ) -> str:
        """Record a tool result."""
        event = self.record(EventType.TOOL_RESULT, {
            "call_id": call_id,
            "result": result,
            "success": success,
        })
        return event.id
    
    def checkpoint(self, state: Dict[str, Any]) -> str:
        """Create a checkpoint with current state."""
        event = self.record(EventType.CHECKPOINT, {
            "state": state,
            "event_count": self._sequence_counter,
        })
        return event.id
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PERSISTENCE
    # ═══════════════════════════════════════════════════════════════════════════
    
    def save(self, path: Path) -> Result[bool, Exception]:
        """
        Save the current trace to disk.
        
        Args:
            path: File path to save to
            
        Returns:
            Result indicating success
        """
        if not self._current_trace:
            return Err(CoreException("No trace to save"))
        
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(path, 'w') as f:
                json.dump(self._current_trace.to_dict(), f, indent=2)
            
            return Ok(True)
            
        except Exception as e:
            return Err(e)
    
    def get_trace(self) -> Optional[ExecutionTrace]:
        """Get the current execution trace."""
        return self._current_trace
    
    def get_events(
        self,
        event_type: Optional[EventType] = None,
        stage_id: Optional[str] = None,
    ) -> List[ExecutionEvent]:
        """Get filtered events from current trace."""
        if not self._current_trace:
            return []
        
        events = self._current_trace.events
        
        if event_type:
            events = [e for e in events if e.type == event_type]
        
        if stage_id:
            events = [e for e in events if e.stage_id == stage_id]
        
        return events
