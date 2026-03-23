"""
Consciousness Layer Manager (CLM v1.0)

Domain: Autonomous Goal-Oriented Intelligence

Maintains long-term objectives, initiates tasks, tracks mission progress,
and coordinates all systems (AME → ASC → AEE → MIO) toward strategic outcomes.

Usage:
    from layer_1_engines.consciousness_layer_manager import ConsciousnessLayerManager

    clm = ConsciousnessLayerManager(mode="advisory")
    result = clm.run("Make Culinarius profitable as a SaaS")
    print(clm.report(result))

    # Semi-autonomous: auto-executes research, asks for approval on builds
    clm = ConsciousnessLayerManager(mode="semi_autonomous")
    result = clm.run(["Build pricing model", "Build onboarding", "Launch marketing"])

    # Mark a task complete after user action
    clm.complete_task(result.task_queue[0].task_id, result={"output": "done"})
"""
from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Callable, Dict, List, Optional

from .models import (
    AutonomyMode, CLMResult, FailSafeEvent, Goal,
    GoalStatus, Task, TaskStatus,
)
from .core import (
    CLMMemory, ExecutionLoop, GapAnalyzer, GoalParser,
    PrioritizationEngine, ProgressTracker, StateTracker,
    SystemTriggerRouter, TaskGenerator,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)


class ConsciousnessLayerManager:
    """
    8-stage Autonomous Goal-Execution System.

    Stages:
        1. Goal Parser          — decompose mission into structured goals
        2. State Tracker        — snapshot current state of all goals/tasks
        3. Gap Analyzer         — identify what's missing for each goal
        4. Task Generator       — create actionable tasks from gaps
        5. Prioritization Engine— rank tasks by impact / urgency / effort
        6. System Trigger Router— assign tasks to AME / ASC / AEE / MIO
        7. Execution Loop       — autonomous or advisory execution cycle
        8. Progress Tracker     — measure completion + velocity + blockers

    Autonomy modes:
        advisory        — plan only; no execution
        semi_autonomous — auto-run research/test; require approval for build/deploy
        autonomous      — full loop with runaway + resource + drift fail-safes
    """

    def __init__(
        self,
        mode: str = "advisory",
        memory_path: Optional[str] = None,
        executor: Optional[Callable[[Task, Dict], Dict]] = None,
        max_loop_iterations: int = 50,
    ) -> None:
        self._mode            = AutonomyMode(mode)
        self._executor        = executor       # pluggable real-system executor
        self._max_iterations  = max_loop_iterations

        # Persistent state (evolves across calls)
        self._mission_id:  str        = ""
        self._goals:       List[Goal] = []
        self._all_tasks:   List[Task] = []

        self.parser      = GoalParser()
        self.tracker     = StateTracker()
        self.analyzer    = GapAnalyzer()
        self.generator   = TaskGenerator()
        self.prioritizer = PrioritizationEngine()
        self.router      = SystemTriggerRouter()
        self.loop        = ExecutionLoop()
        self.progress    = ProgressTracker()
        self.memory      = CLMMemory(persist_path=memory_path)

    # ── Main entry point ───────────────────────────────────────────────────────

    def run(
        self,
        mission_objectives: Any,
        active_projects:    Optional[List[str]]      = None,
        system_registry:    Optional[Dict[str, Any]] = None,
        environment_signals:Optional[Dict[str, Any]] = None,
        context:            Optional[Dict[str, Any]] = None,
    ) -> CLMResult:
        """
        Run the full 8-stage CLM pipeline.

        Args:
            mission_objectives: str | list[str] | dict — the mission to pursue
            active_projects:    list of project names currently active
            system_registry:    dict of system_id → spec (for routing context)
            environment_signals:optional external data feeds
            context:            additional context (user_id, domain, etc.)

        Returns:
            CLMResult with goals, task_queue, prioritized_actions, progress_report
        """
        t0     = time.perf_counter()
        run_id = str(uuid.uuid4())[:8]
        ctx    = {**(context or {}), "environment": environment_signals or {}}

        logger.info(
            "CLM [%s]: running mode=%s mission=%s",
            run_id, self._mode.value,
            str(mission_objectives)[:60],
        )

        # ── Stage 1: Goal Parser ───────────────────────────────────────────────
        new_goals = self.parser.parse(mission_objectives, ctx)
        # Merge with existing goals (keep state, avoid duplicates)
        self._merge_goals(new_goals)
        if not self._mission_id:
            self._mission_id = run_id

        # ── Stage 2: State Tracker ─────────────────────────────────────────────
        state = self.tracker.track(self._goals, self._all_tasks)

        # ── Stage 3: Gap Analyzer ──────────────────────────────────────────────
        gaps = self.analyzer.analyze(self._goals, self._all_tasks, state)

        # ── Stage 4: Task Generator ────────────────────────────────────────────
        new_tasks = self.generator.generate(gaps, self._goals, self._all_tasks)
        self._all_tasks.extend(new_tasks)

        # ── Stage 5: Prioritization Engine ────────────────────────────────────
        self._all_tasks = self.prioritizer.prioritize(self._all_tasks)

        # ── Stage 6: System Trigger Router ────────────────────────────────────
        pending = [t for t in self._all_tasks if t.status == TaskStatus.PENDING]
        triggers = self.router.route(pending, ctx)

        # ── Stage 7: Execution Loop ────────────────────────────────────────────
        completed_before = sum(1 for t in self._all_tasks if t.status == TaskStatus.COMPLETED)

        self._all_tasks, failsafe_events = self.loop.run(
            goals=self._goals,
            prioritized_tasks=self._all_tasks,
            mode=self._mode,
            executor=self._executor,
            context=ctx,
            max_iterations=self._max_iterations,
        )

        completed_after  = sum(1 for t in self._all_tasks if t.status == TaskStatus.COMPLETED)
        run_completed    = completed_after - completed_before

        # ── Stage 8: Progress Tracker ──────────────────────────────────────────
        # Re-track state (tasks may have changed status during loop)
        self.tracker.track(self._goals, self._all_tasks)
        progress = self.progress.track(
            self._mission_id, self._goals, self._all_tasks, run_completed
        )

        # Update memory
        self.memory.save_mission(
            self._mission_id,
            [{"goal_id": g.goal_id, "description": g.description,
              "status": g.status.value, "completion_pct": g.completion_pct}
             for g in self._goals],
            ctx,
        )
        for t in self._all_tasks:
            if t.status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
                self.memory.record_task(
                    t.task_id, t.status.value, t.goal_id,
                    result=t.result,
                )
                self.memory.record_strategy(
                    t.task_type.value, t.assigned_system,
                    success=(t.status == TaskStatus.COMPLETED),
                )
        self.memory.save()

        duration_ms = int((time.perf_counter() - t0) * 1_000)
        stats = {
            "run_id":           run_id,
            "mission_id":       self._mission_id,
            "mode":             self._mode.value,
            "duration_ms":      duration_ms,
            "goals":            len(self._goals),
            "tasks_total":      len(self._all_tasks),
            "tasks_completed":  completed_after,
            "failsafe_events":  len(failsafe_events),
            "overall_pct":      progress.overall_completion,
        }

        logger.info(
            "CLM [%s]: done in %dms — goals=%d completion=%.0f%% failsafes=%d",
            run_id, duration_ms,
            len(self._goals),
            progress.overall_completion * 100,
            len(failsafe_events),
        )

        return CLMResult(
            run_id=run_id,
            mission_id=self._mission_id,
            mode=self._mode,
            goals=list(self._goals),
            gaps=gaps,
            task_queue=list(self._all_tasks),
            prioritized_actions=[t for t in self._all_tasks if t.status == TaskStatus.PENDING],
            system_triggers=triggers,
            progress_report=progress,
            failsafe_events=failsafe_events,
            stats=stats,
        )

    # ── Task lifecycle management ──────────────────────────────────────────────

    def complete_task(self, task_id: str, result: Dict[str, Any] = None) -> bool:
        """Mark a task as completed (call this after human/external execution)."""
        for t in self._all_tasks:
            if t.task_id == task_id:
                t.status       = TaskStatus.COMPLETED
                t.result       = result or {"status": "done"}
                t.completed_at = time.time()
                return True
        return False

    def fail_task(self, task_id: str, reason: str = "") -> bool:
        """Mark a task as failed."""
        for t in self._all_tasks:
            if t.task_id == task_id:
                t.status = TaskStatus.FAILED
                t.result = {"error": reason}
                return True
        return False

    def approve_task(self, task_id: str) -> bool:
        """Approve a blocked task (semi-autonomous mode) for execution."""
        for t in self._all_tasks:
            if t.task_id == task_id and t.requires_approval:
                t.requires_approval = False
                t.status            = TaskStatus.PENDING
                return True
        return False

    # ── Registry helpers ───────────────────────────────────────────────────────

    def attach_executor(self, executor: Callable[[Task, Dict], Dict]) -> None:
        """Plug in a real multi-system executor (replaces dry-run stub)."""
        self._executor = executor

    def reset(self) -> None:
        """Clear all state — start a fresh mission."""
        self._mission_id = ""
        self._goals      = []
        self._all_tasks  = []

    # ── Internal helpers ───────────────────────────────────────────────────────

    def _merge_goals(self, new_goals: List[Goal]) -> None:
        """Merge new goals into self._goals, deduplicating by description."""
        existing_descs = {g.description.strip().lower() for g in self._goals}
        for g in new_goals:
            if g.description.strip().lower() not in existing_descs:
                self._goals.append(g)
                existing_descs.add(g.description.strip().lower())

    # ── Reporting ──────────────────────────────────────────────────────────────

    def report(self, result: CLMResult) -> str:
        """Render a human-readable mission report."""
        p = result.progress_report
        lines = [
            f"CLM MISSION REPORT — run_id={result.run_id}",
            f"Mission:  {result.mission_id}",
            f"Mode:     {result.mode.value}",
            f"Overall:  {p.overall_completion * 100:.1f}% complete",
            "",
            "GOALS:",
        ]
        for g in result.goals:
            bar  = "█" * int(g.completion_pct * 10) + "░" * (10 - int(g.completion_pct * 10))
            pfx  = "  └─" if g.parent_id else "  ►"
            lines.append(
                f"{pfx} [{bar}] {g.completion_pct*100:5.1f}%  {g.description[:55]}"
            )

        if result.gaps:
            lines += ["", f"GAPS IDENTIFIED ({len(result.gaps)}):"]
            for gap in result.gaps[:5]:
                lines.append(
                    f"  ({'BLOCKING' if gap.blocking else 'gap':8s}) "
                    f"sev={gap.severity:.2f}  {gap.description[:60]}"
                )

        lines += ["", f"TASK QUEUE ({len(result.task_queue)} tasks):"]
        for t in result.task_queue[:8]:
            sym = {"completed": "✓", "failed": "✗", "pending": "○",
                   "in_progress": "→", "skipped": "–", "blocked": "⊘"}.get(t.status.value, "?")
            lines.append(
                f"  {sym} [{t.task_type.value:8s}] [{t.assigned_system:4s}] "
                f"pri={t.priority_score:.2f}  {t.description[:45]}"
            )
        if len(result.task_queue) > 8:
            lines.append(f"  ... and {len(result.task_queue) - 8} more tasks")

        if result.failsafe_events:
            lines += ["", f"FAIL-SAFE EVENTS ({len(result.failsafe_events)}):"]
            for e in result.failsafe_events:
                lines.append(f"  [{e.trigger}] {e.action}: {e.description[:70]}")

        lines += [
            "",
            f"Velocity: {p.velocity:.0f} tasks/run  |  "
            f"Completed: {p.completed_tasks}  |  Failed: {p.failed_tasks}  |  "
            f"Pending: {p.pending_tasks}",
            f"Duration: {result.stats['duration_ms']}ms",
        ]
        return "\n".join(lines)


__all__ = [
    "ConsciousnessLayerManager",
    "AutonomyMode",
    "CLMResult",
    "Goal",
    "Task",
]


def get_clm_agent() -> Dict[str, Any]:
    return {
        "id":      "consciousness_layer_manager",
        "name":    "Consciousness Layer Manager",
        "version": __version__,
        "capabilities": [
            "goal_parsing", "state_awareness", "gap_analysis",
            "task_generation", "prioritization", "system_routing",
            "autonomous_execution", "progress_tracking",
            "drift_guard", "runaway_prevention",
        ],
        "engine": ConsciousnessLayerManager,
    }
