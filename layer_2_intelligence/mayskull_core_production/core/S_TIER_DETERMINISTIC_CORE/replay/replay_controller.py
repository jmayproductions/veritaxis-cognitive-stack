# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Replay Controller
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class ReplayState(str, Enum):
    """Replay session states."""
    IDLE = "idle"
    LOADING = "loading"
    PLAYING = "playing"
    PAUSED = "paused"
    STEPPING = "stepping"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class ReplayStep:
    """Single step in replay."""
    step_id: str
    step_number: int
    operation: str
    component: str
    input_hash: str
    output_hash: str
    replayed: bool = False
    match: bool = True


@dataclass
class ReplaySession:
    """Active replay session."""
    session_id: str
    execution_id: str
    created_at: datetime
    state: ReplayState = ReplayState.IDLE
    current_step: int = 0
    total_steps: int = 0
    steps: List[ReplayStep] = field(default_factory=list)


class ReplayController:
    """
    Controls replay execution.
    
    Provides:
    - Step-by-step replay
    - Play/pause/resume
    - Breakpoints
    - Speed control
    """
    
    def __init__(self):
        self._sessions: Dict[str, ReplaySession] = {}
        self._active_session: Optional[str] = None
        self._breakpoints: Dict[str, List[int]] = {}  # session_id -> [step_numbers]
        self._step_hooks: List[Callable] = []
        self._speed_multiplier = 1.0
    
    def create_session(
        self,
        execution_id: str,
        trace_data: List[Dict[str, Any]],
    ) -> ReplaySession:
        """Create a new replay session."""
        session_id = str(uuid.uuid4())
        
        steps = []
        for i, entry in enumerate(trace_data):
            step = ReplayStep(
                step_id=str(uuid.uuid4()),
                step_number=i + 1,
                operation=entry.get("operation", ""),
                component=entry.get("component", ""),
                input_hash=entry.get("input_hash", ""),
                output_hash=entry.get("output_hash", ""),
            )
            steps.append(step)
        
        session = ReplaySession(
            session_id=session_id,
            execution_id=execution_id,
            created_at=datetime.now(),
            total_steps=len(steps),
            steps=steps,
        )
        
        self._sessions[session_id] = session
        self._breakpoints[session_id] = []
        
        return session
    
    def load_session(self, session_id: str) -> bool:
        """Load a session for replay."""
        if session_id in self._sessions:
            self._sessions[session_id].state = ReplayState.LOADING
            self._active_session = session_id
            self._sessions[session_id].state = ReplayState.PAUSED
            return True
        return False
    
    async def play(self, session_id: Optional[str] = None) -> bool:
        """Start or resume replay."""
        sid = session_id or self._active_session
        if not sid or sid not in self._sessions:
            return False
        
        session = self._sessions[sid]
        session.state = ReplayState.PLAYING
        
        while session.current_step < session.total_steps:
            if session.state != ReplayState.PLAYING:
                break
            
            # Check breakpoints
            if session.current_step in self._breakpoints.get(sid, []):
                session.state = ReplayState.PAUSED
                break
            
            await self.step(sid)
        
        if session.current_step >= session.total_steps:
            session.state = ReplayState.COMPLETED
        
        return True
    
    def pause(self, session_id: Optional[str] = None) -> bool:
        """Pause replay."""
        sid = session_id or self._active_session
        if sid and sid in self._sessions:
            self._sessions[sid].state = ReplayState.PAUSED
            return True
        return False
    
    async def step(self, session_id: Optional[str] = None) -> Optional[ReplayStep]:
        """Execute a single replay step."""
        sid = session_id or self._active_session
        if not sid or sid not in self._sessions:
            return None
        
        session = self._sessions[sid]
        
        if session.current_step >= session.total_steps:
            return None
        
        step = session.steps[session.current_step]
        step.replayed = True
        
        # Call hooks
        for hook in self._step_hooks:
            try:
                result = hook(step)
                if hasattr(result, '__await__'):
                    await result
            except Exception:
                pass
        
        session.current_step += 1
        
        return step
    
    async def step_back(self, session_id: Optional[str] = None) -> Optional[ReplayStep]:
        """Step back one step."""
        sid = session_id or self._active_session
        if not sid or sid not in self._sessions:
            return None
        
        session = self._sessions[sid]
        
        if session.current_step <= 0:
            return None
        
        session.current_step -= 1
        return session.steps[session.current_step]
    
    def goto_step(self, step_number: int, session_id: Optional[str] = None) -> bool:
        """Jump to a specific step."""
        sid = session_id or self._active_session
        if not sid or sid not in self._sessions:
            return False
        
        session = self._sessions[sid]
        if 0 <= step_number <= session.total_steps:
            session.current_step = step_number
            return True
        return False
    
    def add_breakpoint(self, step_number: int, session_id: Optional[str] = None) -> bool:
        """Add a breakpoint."""
        sid = session_id or self._active_session
        if sid and sid in self._breakpoints:
            if step_number not in self._breakpoints[sid]:
                self._breakpoints[sid].append(step_number)
            return True
        return False
    
    def remove_breakpoint(self, step_number: int, session_id: Optional[str] = None) -> bool:
        """Remove a breakpoint."""
        sid = session_id or self._active_session
        if sid and sid in self._breakpoints:
            if step_number in self._breakpoints[sid]:
                self._breakpoints[sid].remove(step_number)
            return True
        return False
    
    def add_step_hook(self, hook: Callable) -> None:
        """Add a step hook."""
        self._step_hooks.append(hook)
    
    def set_speed(self, multiplier: float) -> None:
        """Set replay speed multiplier."""
        self._speed_multiplier = max(0.1, min(10.0, multiplier))
    
    def get_session(self, session_id: str) -> Optional[ReplaySession]:
        """Get a session by ID."""
        return self._sessions.get(session_id)
    
    def get_active_session(self) -> Optional[ReplaySession]:
        """Get the active session."""
        if self._active_session:
            return self._sessions.get(self._active_session)
        return None
    
    def reset(self, session_id: Optional[str] = None) -> bool:
        """Reset session to beginning."""
        sid = session_id or self._active_session
        if sid and sid in self._sessions:
            session = self._sessions[sid]
            session.current_step = 0
            session.state = ReplayState.IDLE
            for step in session.steps:
                step.replayed = False
            return True
        return False
    
    def close_session(self, session_id: str) -> bool:
        """Close a session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            if session_id in self._breakpoints:
                del self._breakpoints[session_id]
            if self._active_session == session_id:
                self._active_session = None
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get controller statistics."""
        return {
            "total_sessions": len(self._sessions),
            "active_session": self._active_session,
            "speed_multiplier": self._speed_multiplier,
        }
