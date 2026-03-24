"""
Debug Instrumentation - Interactive debugging for LLM systems.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set, Callable
from datetime import datetime
import logging


class BreakpointType(Enum):
    """Types of debug breakpoints."""
    PROMPT_INSPECTION = "prompt_inspection"
    RESPONSE_INSPECTION = "response_inspection"
    REASONING_STEP = "reasoning_step"
    TOOL_CALL = "tool_call"
    SAFETY_CHECK = "safety_check"
    CACHE_OPERATION = "cache_operation"
    ERROR_CONDITION = "error_condition"


class InspectionLevel(Enum):
    """Levels of inspection detail."""
    SUMMARY = "summary"
    DETAILED = "detailed"
    FULL = "full"
    WITH_CONTEXT = "with_context"


@dataclass
class Breakpoint:
    """Debug breakpoint configuration."""
    breakpoint_id: str
    breakpoint_type: BreakpointType
    condition: Optional[Callable[[Dict[str, Any]], bool]]
    enabled: bool = True
    hit_count: int = 0
    
    def should_trigger(self, context: Dict[str, Any]) -> bool:
        """Check if breakpoint should trigger."""
        if not self.enabled:
            return False
        
        if self.condition is None:
            return True
        
        try:
            return self.condition(context)
        except Exception:
            return False


@dataclass
class InspectionSnapshot:
    """Snapshot of system state at breakpoint."""
    snapshot_id: str
    timestamp: datetime
    breakpoint_id: str
    breakpoint_type: BreakpointType
    context: Dict[str, Any]
    variables: Dict[str, Any]
    stack_trace: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'snapshot_id': self.snapshot_id,
            'timestamp': self.timestamp.isoformat(),
            'breakpoint_id': self.breakpoint_id,
            'breakpoint_type': self.breakpoint_type.value,
            'context': self.context,
            'variables': self.variables
        }


@dataclass
class DebugSession:
    """Debug session tracking."""
    session_id: str
    start_time: datetime
    end_time: Optional[datetime]
    breakpoints: List[Breakpoint]
    snapshots: List[InspectionSnapshot]
    is_active: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'session_id': self.session_id,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'breakpoint_count': len(self.breakpoints),
            'snapshot_count': len(self.snapshots),
            'is_active': self.is_active
        }


class DebugInstrumentation:
    """
    Interactive debugging instrumentation for LLM systems.
    
    Features:
    - Conditional breakpoints
    - State inspection at breakpoints
    - Variable watching
    - Step-through debugging
    - Prompt/response inspection
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Debug state
        self.enabled = self.config.get('enabled', True)
        self.inspection_level = InspectionLevel(
            self.config.get('inspection_level', 'detailed')
        )
        
        # Breakpoints
        self.breakpoints: Dict[str, Breakpoint] = {}
        
        # Sessions
        self.active_session: Optional[DebugSession] = None
        self.sessions: List[DebugSession] = []
        
        # Snapshots
        self.snapshots: List[InspectionSnapshot] = []
        
        # Statistics
        self.stats = {
            'total_sessions': 0,
            'total_breakpoint_hits': 0,
            'total_snapshots': 0,
            'by_breakpoint_type': {t: 0 for t in BreakpointType}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def start_session(self, session_id: Optional[str] = None) -> DebugSession:
        """Start a new debug session."""
        if session_id is None:
            session_id = f"debug_session_{self.stats['total_sessions'] + 1}"
        
        session = DebugSession(
            session_id=session_id,
            start_time=datetime.now(),
            end_time=None,
            breakpoints=[],
            snapshots=[],
            is_active=True
        )
        
        self.active_session = session
        self.sessions.append(session)
        self.stats['total_sessions'] += 1
        
        self.logger.info(f"Debug session started: {session_id}")
        
        return session
    
    def end_session(self):
        """End the active debug session."""
        if self.active_session:
            self.active_session.end_time = datetime.now()
            self.active_session.is_active = False
            
            self.logger.info(f"Debug session ended: {self.active_session.session_id}")
            self.active_session = None
    
    def add_breakpoint(
        self,
        breakpoint_type: BreakpointType,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None,
        enabled: bool = True
    ) -> str:
        """Add a breakpoint."""
        breakpoint_id = f"bp_{len(self.breakpoints) + 1}"
        
        breakpoint = Breakpoint(
            breakpoint_id=breakpoint_id,
            breakpoint_type=breakpoint_type,
            condition=condition,
            enabled=enabled,
            hit_count=0
        )
        
        self.breakpoints[breakpoint_id] = breakpoint
        
        if self.active_session:
            self.active_session.breakpoints.append(breakpoint)
        
        self.logger.info(f"Breakpoint added: {breakpoint_id} ({breakpoint_type.value})")
        
        return breakpoint_id
    
    def remove_breakpoint(self, breakpoint_id: str):
        """Remove a breakpoint."""
        if breakpoint_id in self.breakpoints:
            del self.breakpoints[breakpoint_id]
            self.logger.info(f"Breakpoint removed: {breakpoint_id}")
    
    def enable_breakpoint(self, breakpoint_id: str):
        """Enable a breakpoint."""
        if breakpoint_id in self.breakpoints:
            self.breakpoints[breakpoint_id].enabled = True
    
    def disable_breakpoint(self, breakpoint_id: str):
        """Disable a breakpoint."""
        if breakpoint_id in self.breakpoints:
            self.breakpoints[breakpoint_id].enabled = False
    
    def check_breakpoints(
        self,
        breakpoint_type: BreakpointType,
        context: Dict[str, Any]
    ) -> Optional[InspectionSnapshot]:
        """Check if any breakpoints should trigger."""
        if not self.enabled:
            return None
        
        for bp in self.breakpoints.values():
            if bp.breakpoint_type == breakpoint_type and bp.should_trigger(context):
                return self._trigger_breakpoint(bp, context)
        
        return None
    
    def inspect_prompt(self, prompt: str, context: Dict[str, Any]) -> InspectionSnapshot:
        """Inspect a prompt at breakpoint."""
        inspection_context = {
            'prompt': prompt,
            'prompt_length': len(prompt),
            'context': context
        }
        
        return self._create_snapshot(
            BreakpointType.PROMPT_INSPECTION,
            inspection_context,
            {}
        )
    
    def inspect_response(self, response: str, context: Dict[str, Any]) -> InspectionSnapshot:
        """Inspect a response at breakpoint."""
        inspection_context = {
            'response': response,
            'response_length': len(response),
            'context': context
        }
        
        return self._create_snapshot(
            BreakpointType.RESPONSE_INSPECTION,
            inspection_context,
            {}
        )
    
    def inspect_reasoning_step(
        self,
        step_number: int,
        thought: str,
        context: Dict[str, Any]
    ) -> InspectionSnapshot:
        """Inspect a reasoning step."""
        inspection_context = {
            'step_number': step_number,
            'thought': thought,
            'context': context
        }
        
        return self._create_snapshot(
            BreakpointType.REASONING_STEP,
            inspection_context,
            {}
        )
    
    def inspect_tool_call(
        self,
        tool_name: str,
        args: Dict[str, Any],
        result: Any,
        context: Dict[str, Any]
    ) -> InspectionSnapshot:
        """Inspect a tool call."""
        inspection_context = {
            'tool_name': tool_name,
            'args': args,
            'result': result,
            'context': context
        }
        
        return self._create_snapshot(
            BreakpointType.TOOL_CALL,
            inspection_context,
            {}
        )
    
    def get_snapshot(self, snapshot_id: str) -> Optional[InspectionSnapshot]:
        """Get a specific snapshot."""
        return next((s for s in self.snapshots if s.snapshot_id == snapshot_id), None)
    
    def query_snapshots(
        self,
        breakpoint_type: Optional[BreakpointType] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[InspectionSnapshot]:
        """Query snapshots with filters."""
        filtered = self.snapshots
        
        if breakpoint_type:
            filtered = [s for s in filtered if s.breakpoint_type == breakpoint_type]
        
        if start_time:
            filtered = [s for s in filtered if s.timestamp >= start_time]
        
        if end_time:
            filtered = [s for s in filtered if s.timestamp <= end_time]
        
        return filtered[:limit]
    
    def _trigger_breakpoint(
        self,
        breakpoint: Breakpoint,
        context: Dict[str, Any]
    ) -> InspectionSnapshot:
        """Trigger a breakpoint and create snapshot."""
        breakpoint.hit_count += 1
        
        self.stats['total_breakpoint_hits'] += 1
        self.stats['by_breakpoint_type'][breakpoint.breakpoint_type] += 1
        
        self.logger.info(
            f"Breakpoint hit: {breakpoint.breakpoint_id} "
            f"({breakpoint.breakpoint_type.value}) - Hit count: {breakpoint.hit_count}"
        )
        
        return self._create_snapshot(
            breakpoint.breakpoint_type,
            context,
            {},
            breakpoint.breakpoint_id
        )
    
    def _create_snapshot(
        self,
        breakpoint_type: BreakpointType,
        context: Dict[str, Any],
        variables: Dict[str, Any],
        breakpoint_id: Optional[str] = None
    ) -> InspectionSnapshot:
        """Create inspection snapshot."""
        snapshot_id = f"snapshot_{self.stats['total_snapshots'] + 1}"
        
        snapshot = InspectionSnapshot(
            snapshot_id=snapshot_id,
            timestamp=datetime.now(),
            breakpoint_id=breakpoint_id or "manual",
            breakpoint_type=breakpoint_type,
            context=self._filter_context(context),
            variables=variables,
            stack_trace=[]  # Would capture actual stack in production
        )
        
        self.snapshots.append(snapshot)
        
        if self.active_session:
            self.active_session.snapshots.append(snapshot)
        
        self.stats['total_snapshots'] += 1
        
        return snapshot
    
    def _filter_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Filter context based on inspection level."""
        if self.inspection_level == InspectionLevel.SUMMARY:
            # Only include basic info
            return {k: str(v)[:100] for k, v in context.items() if k in ['prompt', 'response']}
        
        elif self.inspection_level == InspectionLevel.DETAILED:
            # Include most fields
            return {k: v for k, v in context.items() if k != 'full_history'}
        
        else:  # FULL or WITH_CONTEXT
            return context.copy()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get debugging statistics."""
        return {
            'total_sessions': self.stats['total_sessions'],
            'active_session': self.active_session.session_id if self.active_session else None,
            'total_breakpoint_hits': self.stats['total_breakpoint_hits'],
            'total_snapshots': self.stats['total_snapshots'],
            'active_breakpoints': sum(1 for bp in self.breakpoints.values() if bp.enabled),
            'breakpoint_type_distribution': self.stats['by_breakpoint_type']
        }
