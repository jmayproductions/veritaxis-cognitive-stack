"""
Interrupt Handling

Interrupt handling and concurrent input management.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import deque


class InterruptStrategy(Enum):
    """Interrupt handling strategies"""
    KEEP_NOTHING = "keep_nothing"
    KEEP_COMPLETED = "keep_completed"
    WAIT_FOR_NODE = "wait_for_node"
    QUEUE_INPUT = "queue_input"
    CANCEL_AND_RESTART = "cancel_and_restart"


class RecoveryAction(Enum):
    """Recovery actions after interrupt"""
    RESUME = "resume"
    RESTART = "restart"
    SKIP = "skip"
    FALLBACK = "fallback"


@dataclass
class InterruptEvent:
    """Interrupt event record"""
    event_id: str
    reason: str
    strategy: InterruptStrategy
    timestamp: datetime = field(default_factory=datetime.now)
    affected_tasks: List[str] = field(default_factory=list)
    partial_state: Optional[Dict[str, Any]] = None


@dataclass
class StateSnapshot:
    """Snapshot of execution state"""
    snapshot_id: str
    timestamp: datetime
    state_data: Dict[str, Any]
    completed_steps: List[str]
    pending_steps: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)


class StateRecovery:
    """
    State recovery after interrupts.
    
    Features:
    - Save partial state
    - Restore from snapshots
    - Resume execution
    """
    
    def __init__(self, max_snapshots: int = 10):
        self.max_snapshots = max_snapshots
        self.snapshots: Dict[str, StateSnapshot] = {}
        self.snapshot_order: deque = deque(maxlen=max_snapshots)
    
    def save_snapshot(
        self,
        snapshot_id: str,
        state: Dict[str, Any],
        completed: List[str],
        pending: List[str]
    ) -> StateSnapshot:
        """Save state snapshot"""
        snapshot = StateSnapshot(
            snapshot_id=snapshot_id,
            timestamp=datetime.now(),
            state_data=state.copy(),
            completed_steps=completed.copy(),
            pending_steps=pending.copy()
        )
        
        self.snapshots[snapshot_id] = snapshot
        self.snapshot_order.append(snapshot_id)
        
        # Cleanup old snapshots
        if len(self.snapshots) > self.max_snapshots:
            oldest = self.snapshot_order[0]
            if oldest in self.snapshots:
                del self.snapshots[oldest]
        
        return snapshot
    
    def restore_snapshot(self, snapshot_id: str) -> Optional[StateSnapshot]:
        """Restore from snapshot"""
        return self.snapshots.get(snapshot_id)
    
    def get_latest_snapshot(self) -> Optional[StateSnapshot]:
        """Get most recent snapshot"""
        if self.snapshot_order:
            latest_id = self.snapshot_order[-1]
            return self.snapshots.get(latest_id)
        return None
    
    def resume_from_snapshot(
        self,
        snapshot_id: str,
        recovery_action: RecoveryAction = RecoveryAction.RESUME
    ) -> Dict[str, Any]:
        """Resume execution from snapshot"""
        snapshot = self.restore_snapshot(snapshot_id)
        
        if not snapshot:
            return {'success': False, 'error': 'Snapshot not found'}
        
        if recovery_action == RecoveryAction.RESUME:
            # Resume from pending steps
            return {
                'success': True,
                'state': snapshot.state_data,
                'resume_from': snapshot.pending_steps[0] if snapshot.pending_steps else None,
                'pending_steps': snapshot.pending_steps
            }
        
        elif recovery_action == RecoveryAction.RESTART:
            # Restart all steps
            all_steps = snapshot.completed_steps + snapshot.pending_steps
            return {
                'success': True,
                'state': snapshot.state_data,
                'resume_from': all_steps[0] if all_steps else None,
                'pending_steps': all_steps
            }
        
        elif recovery_action == RecoveryAction.SKIP:
            # Skip current step, continue with rest
            remaining = snapshot.pending_steps[1:] if len(snapshot.pending_steps) > 1 else []
            return {
                'success': True,
                'state': snapshot.state_data,
                'resume_from': remaining[0] if remaining else None,
                'pending_steps': remaining
            }
        
        return {'success': False}


class ConcurrentInputManager:
    """
    Manage concurrent inputs during execution.
    
    Features:
    - Queue inputs
    - Interrupt current execution
    - Merge partial results
    """
    
    def __init__(
        self,
        strategy: InterruptStrategy = InterruptStrategy.QUEUE_INPUT,
        max_queue_size: int = 20
    ):
        self.strategy = strategy
        self.max_queue_size = max_queue_size
        self.input_queue: deque = deque(maxlen=max_queue_size)
        self.current_execution: Optional[Dict[str, Any]] = None
    
    def handle_new_input(
        self,
        input_data: Dict[str, Any],
        priority: int = 1
    ) -> Dict[str, Any]:
        """Handle new input during active execution"""
        if not self.current_execution:
            # No active execution, process immediately
            self.current_execution = {
                'input': input_data,
                'started_at': datetime.now(),
                'priority': priority
            }
            return {'status': 'processing', 'queued': False}
        
        # Active execution - apply strategy
        if self.strategy == InterruptStrategy.QUEUE_INPUT:
            return self._queue_input(input_data, priority)
        
        elif self.strategy == InterruptStrategy.CANCEL_AND_RESTART:
            return self._cancel_and_restart(input_data, priority)
        
        elif self.strategy == InterruptStrategy.WAIT_FOR_NODE:
            return self._wait_and_queue(input_data, priority)
        
        elif self.strategy == InterruptStrategy.KEEP_COMPLETED:
            return self._interrupt_keep_completed(input_data, priority)
        
        else:  # KEEP_NOTHING
            return self._interrupt_discard(input_data, priority)
    
    def _queue_input(
        self,
        input_data: Dict[str, Any],
        priority: int
    ) -> Dict[str, Any]:
        """Queue input for later processing"""
        self.input_queue.append({
            'input': input_data,
            'priority': priority,
            'queued_at': datetime.now()
        })
        
        return {
            'status': 'queued',
            'queue_position': len(self.input_queue),
            'queued': True
        }
    
    def _cancel_and_restart(
        self,
        input_data: Dict[str, Any],
        priority: int
    ) -> Dict[str, Any]:
        """Cancel current execution and start new"""
        # Discard current execution
        old_execution = self.current_execution
        
        # Start new execution
        self.current_execution = {
            'input': input_data,
            'started_at': datetime.now(),
            'priority': priority,
            'cancelled_previous': old_execution
        }
        
        return {
            'status': 'processing',
            'cancelled_previous': True,
            'queued': False
        }
    
    def _wait_and_queue(
        self,
        input_data: Dict[str, Any],
        priority: int
    ) -> Dict[str, Any]:
        """Wait for current node to finish, then queue"""
        # Same as queue for now
        return self._queue_input(input_data, priority)
    
    def _interrupt_keep_completed(
        self,
        input_data: Dict[str, Any],
        priority: int
    ) -> Dict[str, Any]:
        """Interrupt but keep completed steps"""
        # Mark current as interrupted
        if self.current_execution:
            self.current_execution['interrupted'] = True
            self.current_execution['interrupted_at'] = datetime.now()
        
        # Start new execution
        self.current_execution = {
            'input': input_data,
            'started_at': datetime.now(),
            'priority': priority
        }
        
        return {
            'status': 'processing',
            'interrupted_previous': True,
            'kept_completed_steps': True
        }
    
    def _interrupt_discard(
        self,
        input_data: Dict[str, Any],
        priority: int
    ) -> Dict[str, Any]:
        """Interrupt and discard all progress"""
        return self._cancel_and_restart(input_data, priority)
    
    def get_next_queued(self) -> Optional[Dict[str, Any]]:
        """Get next input from queue"""
        if self.input_queue:
            return self.input_queue.popleft()
        return None
    
    def complete_execution(self) -> None:
        """Mark current execution as complete"""
        self.current_execution = None
        
        # Process next from queue
        next_input = self.get_next_queued()
        if next_input:
            self.current_execution = {
                'input': next_input['input'],
                'started_at': datetime.now(),
                'priority': next_input['priority'],
                'from_queue': True
            }


class PartialStateManager:
    """
    Manage partial state updates during interrupts.
    
    Features:
    - Track partial updates
    - Validate state consistency
    - Merge partial results
    """
    
    def __init__(self):
        self.partial_states: Dict[str, Dict[str, Any]] = {}
    
    def save_partial_state(
        self,
        execution_id: str,
        partial_data: Dict[str, Any],
        completed_fields: List[str]
    ) -> None:
        """Save partial state from interrupted execution"""
        self.partial_states[execution_id] = {
            'data': partial_data,
            'completed_fields': completed_fields,
            'saved_at': datetime.now()
        }
    
    def get_partial_state(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get partial state"""
        return self.partial_states.get(execution_id)
    
    def merge_partial_states(
        self,
        base_state: Dict[str, Any],
        partial_state: Dict[str, Any],
        completed_fields: List[str]
    ) -> Dict[str, Any]:
        """Merge partial state into base state"""
        merged = base_state.copy()
        
        # Update only completed fields
        for field in completed_fields:
            if field in partial_state['data']:
                merged[field] = partial_state['data'][field]
        
        return merged
    
    def validate_state(
        self,
        state: Dict[str, Any],
        required_fields: List[str]
    ) -> bool:
        """Validate state has required fields"""
        return all(field in state for field in required_fields)


class InterruptHandler:
    """
    Comprehensive interrupt handling system.
    
    Features:
    - Multiple interrupt strategies
    - State recovery
    - Concurrent input management
    - Partial state handling
    """
    
    def __init__(
        self,
        strategy: InterruptStrategy = InterruptStrategy.QUEUE_INPUT,
        enable_recovery: bool = True
    ):
        self.strategy = strategy
        self.enable_recovery = enable_recovery
        
        self.input_manager = ConcurrentInputManager(strategy)
        
        if enable_recovery:
            self.recovery = StateRecovery()
            self.partial_manager = PartialStateManager()
        
        # Interrupt tracking
        self.interrupt_history: List[InterruptEvent] = []
    
    def handle_interrupt(
        self,
        reason: str,
        current_state: Optional[Dict[str, Any]] = None,
        affected_tasks: Optional[List[str]] = None
    ) -> InterruptEvent:
        """Handle interrupt event"""
        event = InterruptEvent(
            event_id=f"interrupt_{datetime.now().timestamp()}",
            reason=reason,
            strategy=self.strategy,
            affected_tasks=affected_tasks or [],
            partial_state=current_state
        )
        
        self.interrupt_history.append(event)
        
        # Save snapshot if recovery enabled
        if self.enable_recovery and current_state:
            self.recovery.save_snapshot(
                event.event_id,
                current_state,
                completed=[],  # Would track completed steps
                pending=affected_tasks or []
            )
        
        return event
    
    def handle_concurrent_input(
        self,
        input_data: Dict[str, Any],
        priority: int = 1
    ) -> Dict[str, Any]:
        """Handle concurrent input"""
        return self.input_manager.handle_new_input(input_data, priority)
    
    def recover_from_interrupt(
        self,
        event_id: str,
        recovery_action: RecoveryAction = RecoveryAction.RESUME
    ) -> Dict[str, Any]:
        """Recover from interrupt"""
        if not self.enable_recovery:
            return {'success': False, 'error': 'Recovery not enabled'}
        
        # Find interrupt event
        event = next((e for e in self.interrupt_history if e.event_id == event_id), None)
        
        if not event:
            return {'success': False, 'error': 'Interrupt event not found'}
        
        # Recover from snapshot
        return self.recovery.resume_from_snapshot(event_id, recovery_action)
    
    def get_interrupt_stats(self) -> Dict[str, Any]:
        """Get interrupt statistics"""
        if not self.interrupt_history:
            return {'total_interrupts': 0}
        
        reason_counts = {}
        for event in self.interrupt_history:
            reason_counts[event.reason] = reason_counts.get(event.reason, 0) + 1
        
        return {
            'total_interrupts': len(self.interrupt_history),
            'by_reason': reason_counts,
            'strategy': self.strategy.value,
            'recovery_enabled': self.enable_recovery
        }
