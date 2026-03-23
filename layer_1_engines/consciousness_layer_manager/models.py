"""
CLM Data Models — shared dataclasses for the Consciousness Layer Manager.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class AutonomyMode(str, Enum):
    ADVISORY        = "advisory"        # suggest only, no execution
    SEMI_AUTONOMOUS = "semi_autonomous"  # execute low-risk; ask for approval on major
    AUTONOMOUS      = "autonomous"       # full execution loop, minimal intervention


class TaskType(str, Enum):
    BUILD    = "build"
    RESEARCH = "research"
    OPTIMIZE = "optimize"
    TEST     = "test"
    DEPLOY   = "deploy"


class TaskStatus(str, Enum):
    PENDING     = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED   = "completed"
    FAILED      = "failed"
    BLOCKED     = "blocked"
    SKIPPED     = "skipped"     # advisory mode — not executed


class GoalStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    BLOCKED     = "blocked"
    COMPLETED   = "completed"


@dataclass
class Goal:
    goal_id:         str
    description:     str
    success_metrics: List[str]
    parent_id:       Optional[str]  = None   # None = primary goal
    status:          GoalStatus     = GoalStatus.NOT_STARTED
    completion_pct:  float          = 0.0
    priority:        float          = 1.0
    assigned_tasks:  List[str]      = field(default_factory=list)  # task_ids


@dataclass
class GapItem:
    goal_id:     str
    description: str
    severity:    float   # 0.0 – 1.0
    blocking:    bool    = False
    gap_type:    str     = "missing_capability"  # missing_capability / incomplete / blocked


@dataclass
class Task:
    task_id:          str
    task_type:        TaskType
    description:      str
    assigned_system:  str
    goal_id:          str
    status:           TaskStatus = TaskStatus.PENDING
    impact_score:     float      = 0.5
    urgency_score:    float      = 0.5
    effort_estimate:  float      = 0.5   # normalised 0-1
    dependency_weight:float      = 0.0   # boost if this unblocks other tasks
    priority_score:   float      = 0.0   # computed by PrioritizationEngine
    requires_approval:bool       = False
    created_at:       float      = field(default_factory=time.time)
    completed_at:     Optional[float] = None
    result:           Optional[Dict[str, Any]] = None


@dataclass
class FailSafeEvent:
    trigger:     str
    action:      str
    description: str
    timestamp:   float = field(default_factory=time.time)


@dataclass
class ProgressReport:
    mission_id:          str
    overall_completion:  float            # 0.0 – 1.0
    goal_progress:       Dict[str, float] # goal_id → completion_pct
    velocity:            float            # tasks completed per "session"
    active_tasks:        int
    pending_tasks:       int
    completed_tasks:     int
    failed_tasks:        int
    blockers:            List[str]
    timestamp:           float = field(default_factory=time.time)


@dataclass
class CLMResult:
    run_id:              str
    mission_id:          str
    mode:                AutonomyMode
    goals:               List[Goal]
    gaps:                List[GapItem]
    task_queue:          List[Task]
    prioritized_actions: List[Task]
    system_triggers:     List[Dict[str, Any]]
    progress_report:     ProgressReport
    failsafe_events:     List[FailSafeEvent]
    stats:               Dict[str, Any]
