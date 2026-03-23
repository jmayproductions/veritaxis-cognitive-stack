"""
ASA Escalation Module - Multi-level escalation management

Implements L1/L2/L3 escalation logic with task reassignment,
notification routing, and escalation tracking.
"""

from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
from collections import defaultdict, deque
import json

from .core import (
    EscalationLevel,
    ASADecision,
    QAAgentOutput
)


class EscalationStatus(Enum):
    """Status of escalated items"""
    PENDING = "pending"  # Awaiting review
    IN_REVIEW = "in_review"  # Currently being reviewed
    RESOLVED = "resolved"  # Resolved/approved
    REJECTED = "rejected"  # Rejected/denied
    TIMEOUT = "timeout"  # Timed out without resolution


class NotificationPriority(Enum):
    """Notification priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class EscalationTask:
    """Task requiring escalation"""
    task_id: str
    decision: ASADecision
    escalation_level: EscalationLevel
    status: EscalationStatus
    assigned_to: Optional[str] = None  # User ID or agent ID
    created_at: datetime = field(default_factory=datetime.now)
    due_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolution: Optional[str] = None
    notification_sent: bool = False
    reassignment_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EscalationNotification:
    """Notification for escalated task"""
    notification_id: str
    task: EscalationTask
    priority: NotificationPriority
    target: str  # User ID, email, or notification channel
    message: str
    sent_at: datetime
    acknowledged: bool = False
    acknowledged_at: Optional[datetime] = None


class EscalationManager:
    """
    Manages multi-level escalation workflow
    
    Implements:
    - L1: Internal re-check by alternate QA agent
    - L2: Inspector override requested
    - L3: Human supervisor final call
    
    Features:
    - Automatic task routing based on escalation level
    - SLA tracking with timeout handling
    - Reassignment logic for unresolved tasks
    - Notification management with priority
    - Escalation metrics and reporting
    """
    
    def __init__(
        self,
        l1_timeout_minutes: int = 15,
        l2_timeout_minutes: int = 60,
        l3_timeout_minutes: int = 240,
        max_reassignments: int = 3
    ):
        self.l1_timeout = timedelta(minutes=l1_timeout_minutes)
        self.l2_timeout = timedelta(minutes=l2_timeout_minutes)
        self.l3_timeout = timedelta(minutes=l3_timeout_minutes)
        self.max_reassignments = max_reassignments
        
        # Storage
        self._tasks: Dict[str, EscalationTask] = {}
        self._notifications: List[EscalationNotification] = []
        self._task_queue = defaultdict(deque)  # level -> queue
        
        # Assignments
        self._agent_availability: Dict[str, bool] = {}  # agent_id -> available
        self._inspector_assignments: Dict[str, Set[str]] = defaultdict(set)  # inspector -> tasks
        self._supervisor_assignments: Dict[str, Set[str]] = defaultdict(set)  # supervisor -> tasks
        
        # Statistics
        self._stats = defaultdict(int)
    
    def create_escalation(
        self,
        decision: ASADecision,
        assigned_to: Optional[str] = None
    ) -> EscalationTask:
        """
        Create escalation task from ASA decision
        
        Args:
            decision: ASA decision requiring escalation
            assigned_to: Optional initial assignment
        
        Returns:
            Created escalation task
        """
        if not decision.escalation_level:
            raise ValueError("Decision does not require escalation")
        
        # Determine timeout based on level
        timeout_delta = self._get_timeout_for_level(decision.escalation_level)
        due_at = datetime.now() + timeout_delta
        
        # Create task
        task = EscalationTask(
            task_id=f"esc_{decision.decision_id}",
            decision=decision,
            escalation_level=decision.escalation_level,
            status=EscalationStatus.PENDING,
            assigned_to=assigned_to,
            due_at=due_at
        )
        
        # Store task
        self._tasks[task.task_id] = task
        
        # Add to appropriate queue
        self._task_queue[decision.escalation_level].append(task.task_id)
        
        # Track assignment
        if assigned_to:
            self._track_assignment(task, assigned_to)
        
        # Update stats
        self._stats[f'created_{decision.escalation_level.value}'] += 1
        self._stats['total_escalations'] += 1
        
        return task
    
    def assign_task(
        self,
        task_id: str,
        assigned_to: str,
        notify: bool = True
    ) -> EscalationTask:
        """
        Assign escalation task to user/agent
        
        Args:
            task_id: Task identifier
            assigned_to: User/agent to assign to
            notify: Whether to send notification
        
        Returns:
            Updated task
        """
        task = self._tasks.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Update assignment
        old_assigned = task.assigned_to
        task.assigned_to = assigned_to
        task.status = EscalationStatus.IN_REVIEW
        
        # Track assignment
        if old_assigned:
            self._untrack_assignment(task, old_assigned)
        self._track_assignment(task, assigned_to)
        
        # Send notification if requested
        if notify:
            self._send_notification(task, assigned_to)
        
        self._stats['assignments'] += 1
        
        return task
    
    def resolve_task(
        self,
        task_id: str,
        resolution: str,
        approved: bool = True
    ) -> EscalationTask:
        """
        Resolve escalation task
        
        Args:
            task_id: Task identifier
            resolution: Resolution description
            approved: Whether task was approved
        
        Returns:
            Resolved task
        """
        task = self._tasks.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Update task
        task.status = EscalationStatus.RESOLVED if approved else EscalationStatus.REJECTED
        task.resolution = resolution
        task.resolved_at = datetime.now()
        
        # Untrack assignment
        if task.assigned_to:
            self._untrack_assignment(task, task.assigned_to)
        
        # Update stats
        self._stats[f'resolved_{task.escalation_level.value}'] += 1
        self._stats['total_resolved'] += 1
        
        # Calculate resolution time
        resolution_time = (task.resolved_at - task.created_at).total_seconds()
        self._stats[f'avg_resolution_time_{task.escalation_level.value}'] = (
            self._stats.get(f'avg_resolution_time_{task.escalation_level.value}', 0) * 0.9 +
            resolution_time * 0.1
        )
        
        return task
    
    def reassign_task(
        self,
        task_id: str,
        new_assigned_to: str,
        reason: str
    ) -> EscalationTask:
        """
        Reassign task to different user/agent
        
        Args:
            task_id: Task identifier
            new_assigned_to: New assignee
            reason: Reassignment reason
        
        Returns:
            Reassigned task
        """
        task = self._tasks.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Check reassignment limit
        if task.reassignment_count >= self.max_reassignments:
            # Escalate to next level
            return self._escalate_to_next_level(task, f"Max reassignments exceeded: {reason}")
        
        # Update task
        task.reassignment_count += 1
        task.metadata[f'reassignment_{task.reassignment_count}'] = {
            'from': task.assigned_to,
            'to': new_assigned_to,
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        }
        
        # Reassign
        return self.assign_task(task_id, new_assigned_to, notify=True)
    
    def check_timeouts(self) -> List[EscalationTask]:
        """
        Check for timed out tasks and handle them
        
        Returns:
            List of timed out tasks
        """
        timed_out = []
        now = datetime.now()
        
        for task in self._tasks.values():
            if task.status in (EscalationStatus.RESOLVED, EscalationStatus.REJECTED, EscalationStatus.TIMEOUT):
                continue
            
            if task.due_at and now > task.due_at:
                # Mark as timed out
                task.status = EscalationStatus.TIMEOUT
                task.resolved_at = now
                
                # Escalate to next level
                escalated_task = self._escalate_to_next_level(
                    task,
                    f"Timed out after {task.due_at - task.created_at}"
                )
                
                timed_out.append(task)
                self._stats['timeouts'] += 1
        
        return timed_out
    
    def get_pending_tasks(
        self,
        escalation_level: Optional[EscalationLevel] = None,
        assigned_to: Optional[str] = None
    ) -> List[EscalationTask]:
        """
        Get pending tasks with optional filters
        
        Args:
            escalation_level: Filter by escalation level
            assigned_to: Filter by assignee
        
        Returns:
            List of matching pending tasks
        """
        tasks = []
        
        for task in self._tasks.values():
            if task.status not in (EscalationStatus.PENDING, EscalationStatus.IN_REVIEW):
                continue
            
            if escalation_level and task.escalation_level != escalation_level:
                continue
            
            if assigned_to and task.assigned_to != assigned_to:
                continue
            
            tasks.append(task)
        
        # Sort by due date
        tasks.sort(key=lambda t: t.due_at or datetime.max)
        
        return tasks
    
    def get_task_statistics(self) -> Dict[str, Any]:
        """
        Get escalation statistics
        
        Returns:
            Statistics dictionary
        """
        return {
            'total_escalations': self._stats.get('total_escalations', 0),
            'total_resolved': self._stats.get('total_resolved', 0),
            'total_timeouts': self._stats.get('timeouts', 0),
            'pending_count': len(self.get_pending_tasks()),
            'l1_created': self._stats.get('created_l1_recheck', 0),
            'l2_created': self._stats.get('created_l2_inspector', 0),
            'l3_created': self._stats.get('created_l3_supervisor', 0),
            'l1_resolved': self._stats.get('resolved_l1_recheck', 0),
            'l2_resolved': self._stats.get('resolved_l2_inspector', 0),
            'l3_resolved': self._stats.get('resolved_l3_supervisor', 0),
            'avg_l1_resolution_time': self._stats.get('avg_resolution_time_l1_recheck', 0),
            'avg_l2_resolution_time': self._stats.get('avg_resolution_time_l2_inspector', 0),
            'avg_l3_resolution_time': self._stats.get('avg_resolution_time_l3_supervisor', 0),
        }
    
    def _get_timeout_for_level(self, level: EscalationLevel) -> timedelta:
        """Get timeout duration for escalation level"""
        if level == EscalationLevel.L1_RECHECK:
            return self.l1_timeout
        elif level == EscalationLevel.L2_INSPECTOR:
            return self.l2_timeout
        elif level == EscalationLevel.L3_SUPERVISOR:
            return self.l3_timeout
        return timedelta(hours=24)  # Default
    
    def _track_assignment(self, task: EscalationTask, assigned_to: str):
        """Track assignment in appropriate collection"""
        if task.escalation_level == EscalationLevel.L2_INSPECTOR:
            self._inspector_assignments[assigned_to].add(task.task_id)
        elif task.escalation_level == EscalationLevel.L3_SUPERVISOR:
            self._supervisor_assignments[assigned_to].add(task.task_id)
    
    def _untrack_assignment(self, task: EscalationTask, assigned_to: str):
        """Remove assignment from tracking"""
        if task.escalation_level == EscalationLevel.L2_INSPECTOR:
            self._inspector_assignments[assigned_to].discard(task.task_id)
        elif task.escalation_level == EscalationLevel.L3_SUPERVISOR:
            self._supervisor_assignments[assigned_to].discard(task.task_id)
    
    def _send_notification(self, task: EscalationTask, target: str):
        """Send notification for task"""
        # Determine priority
        priority = self._determine_notification_priority(task)
        
        # Generate message
        message = self._generate_notification_message(task)
        
        # Create notification
        notification = EscalationNotification(
            notification_id=f"notif_{task.task_id}_{len(self._notifications)}",
            task=task,
            priority=priority,
            target=target,
            message=message,
            sent_at=datetime.now()
        )
        
        self._notifications.append(notification)
        task.notification_sent = True
        
        self._stats['notifications_sent'] += 1
    
    def _determine_notification_priority(self, task: EscalationTask) -> NotificationPriority:
        """Determine notification priority based on task"""
        severity = task.decision.qa_output.severity_score
        level = task.escalation_level
        
        if severity == 'critical' or level == EscalationLevel.L3_SUPERVISOR:
            return NotificationPriority.CRITICAL
        elif severity == 'moderate' or level == EscalationLevel.L2_INSPECTOR:
            return NotificationPriority.HIGH
        else:
            return NotificationPriority.MEDIUM
    
    def _generate_notification_message(self, task: EscalationTask) -> str:
        """Generate notification message"""
        qa_output = task.decision.qa_output
        level_name = {
            EscalationLevel.L1_RECHECK: "L1 Re-check",
            EscalationLevel.L2_INSPECTOR: "L2 Inspector Review",
            EscalationLevel.L3_SUPERVISOR: "L3 Supervisor Decision"
        }[task.escalation_level]
        
        message = (
            f"{level_name} Required\n"
            f"Asset: {qa_output.asset_id}\n"
            f"Defect: {qa_output.defect_classification} ({qa_output.severity_score})\n"
            f"Confidence: {qa_output.confidence:.2%}\n"
            f"Due: {task.due_at.strftime('%Y-%m-%d %H:%M')}\n"
            f"Rationale: {task.decision.rationale[:200]}"
        )
        
        return message
    
    def _escalate_to_next_level(
        self,
        task: EscalationTask,
        reason: str
    ) -> Optional[EscalationTask]:
        """
        Escalate task to next level
        
        Args:
            task: Task to escalate
            reason: Escalation reason
        
        Returns:
            New escalated task, or None if already at max level
        """
        current_level = task.escalation_level
        
        # Determine next level
        if current_level == EscalationLevel.L1_RECHECK:
            next_level = EscalationLevel.L2_INSPECTOR
        elif current_level == EscalationLevel.L2_INSPECTOR:
            next_level = EscalationLevel.L3_SUPERVISOR
        else:
            # Already at max level
            return None
        
        # Create new decision with escalated level
        new_decision = ASADecision(
            decision_id=f"{task.decision.decision_id}_escalated",
            qa_output=task.decision.qa_output,
            route=task.decision.route,
            escalation_level=next_level,
            approval_status=False,
            rationale=f"Escalated from {current_level.value}: {reason}",
            rule_path=task.decision.rule_path + [f"escalated_from_{current_level.value}"],
            model_version=task.decision.model_version,
            timestamp=datetime.now(),
            requires_human=True
        )
        
        # Create new task at higher level
        return self.create_escalation(new_decision)
