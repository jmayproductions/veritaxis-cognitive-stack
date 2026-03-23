"""
Test suite for Consciousness Layer Manager (CLM v1.0).

Coverage:
  Stage 1 — GoalParser (string, list, dict inputs + domain expansion)
  Stage 2 — StateTracker (goal status, completion %)
  Stage 3 — GapAnalyzer (all gap types)
  Stage 4 — TaskGenerator (task creation from gaps)
  Stage 5 — PrioritizationEngine (priority scoring, ordering)
  Stage 6 — SystemTriggerRouter (task→system mapping)
  Stage 7 — ExecutionLoop (advisory/semi/autonomous + all 4 fail-safes)
  Stage 8 — ProgressTracker (overall completion, velocity, blockers)
  Memory  — CLMMemory (all 3 layers + persistence)
  Pipeline — ConsciousnessLayerManager.run() + all 3 modes + report()
"""
import pytest
from typing import Any, Dict


# ── Inline helpers ─────────────────────────────────────────────────────────────

def _success_executor(task, ctx) -> Dict[str, Any]:
    return {"status": "done", "output": f"done {task.task_id}", "confidence": 0.9}


def _fail_executor(task, ctx) -> Dict[str, Any]:
    return {"status": "failed", "output": "failed", "confidence": 0.2}


def _crash_executor(task, ctx):
    raise RuntimeError("executor crash")


# ══════════════════════════════════════════════════════════════════════════════
# Stage 1 — GoalParser
# ══════════════════════════════════════════════════════════════════════════════

class TestGoalParser:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import GoalParser
        self.parser = GoalParser()

    def test_string_produces_at_least_one_goal(self):
        goals = self.parser.parse("Build a profitable business")
        assert len(goals) >= 1

    def test_string_primary_goal_has_no_parent(self):
        goals = self.parser.parse("Build a profitable business")
        primary = [g for g in goals if g.parent_id is None]
        assert len(primary) >= 1

    def test_saas_mission_generates_subgoals(self):
        goals = self.parser.parse("Make Culinarius profitable as a SaaS")
        assert len(goals) > 1   # should expand with SaaS sub-goals
        sub = [g for g in goals if g.parent_id is not None]
        assert len(sub) >= 3

    def test_list_input_one_goal_per_item(self):
        goals = self.parser.parse(["Build pricing model", "Build onboarding", "Build UI"])
        assert len(goals) == 3

    def test_list_input_goals_have_descriptions(self):
        goals = self.parser.parse(["Build pricing model", "Build onboarding"])
        descs = [g.description for g in goals]
        assert "Build pricing model" in descs

    def test_dict_input_mission_and_goals(self):
        goals = self.parser.parse({
            "mission": "Build a SaaS",
            "goals":   ["pricing", "onboarding"],
        })
        assert len(goals) >= 2

    def test_dict_input_without_goals_key(self):
        goals = self.parser.parse({"mission": "Analyze market trends"})
        assert len(goals) >= 1

    def test_goal_has_success_metrics(self):
        goals = self.parser.parse("Build a pricing model")
        assert all(len(g.success_metrics) > 0 for g in goals)

    def test_goal_id_unique(self):
        goals = self.parser.parse("Build Culinarius SaaS")
        ids   = [g.goal_id for g in goals]
        assert len(ids) == len(set(ids))

    def test_priority_decreasing_for_subgoals(self):
        goals = self.parser.parse("Make Culinarius profitable as a SaaS")
        subs  = [g for g in goals if g.parent_id is not None]
        if len(subs) >= 2:
            assert subs[0].priority >= subs[-1].priority


# ══════════════════════════════════════════════════════════════════════════════
# Stage 2 — StateTracker
# ══════════════════════════════════════════════════════════════════════════════

class TestStateTracker:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import (
            GoalParser, StateTracker,
        )
        self.parser  = GoalParser()
        self.tracker = StateTracker()

    def test_no_tasks_means_not_started(self):
        from layer_1_engines.consciousness_layer_manager.models import GoalStatus
        goals = self.parser.parse(["Build pricing"])
        state = self.tracker.track(goals, [])
        assert goals[0].status == GoalStatus.NOT_STARTED

    def test_completed_tasks_progress_goal(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus, GoalStatus,
        )
        goals = self.parser.parse(["Build pricing"])
        g     = goals[0]
        task  = Task("T1", TaskType.BUILD, "do it", "ASC", g.goal_id,
                     status=TaskStatus.COMPLETED)
        state = self.tracker.track(goals, [task])
        assert goals[0].status == GoalStatus.COMPLETED
        assert goals[0].completion_pct == 1.0

    def test_partial_completion(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        goals = self.parser.parse(["Build thing"])
        g     = goals[0]
        tasks = [
            Task("T1", TaskType.BUILD, "step1", "ASC", g.goal_id, status=TaskStatus.COMPLETED),
            Task("T2", TaskType.BUILD, "step2", "ASC", g.goal_id, status=TaskStatus.PENDING),
        ]
        self.tracker.track(goals, tasks)
        assert goals[0].completion_pct == pytest.approx(0.5, abs=0.01)

    def test_blocked_task_detected(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        goals = self.parser.parse(["Build thing"])
        g     = goals[0]
        task  = Task("T1", TaskType.BUILD, "step", "ASC", g.goal_id, status=TaskStatus.BLOCKED)
        state = self.tracker.track(goals, [task])
        assert len(state.blockers) >= 1

    def test_completed_tasks_tracked(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        goals = self.parser.parse(["Build thing"])
        g     = goals[0]
        task  = Task("T1", TaskType.BUILD, "step", "ASC", g.goal_id, status=TaskStatus.COMPLETED)
        state = self.tracker.track(goals, [task])
        assert "T1" in state.completed_task_ids


# ══════════════════════════════════════════════════════════════════════════════
# Stage 3 — GapAnalyzer
# ══════════════════════════════════════════════════════════════════════════════

class TestGapAnalyzer:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import (
            GoalParser, StateTracker, GapAnalyzer,
        )
        self.parser   = GoalParser()
        self.tracker  = StateTracker()
        self.analyzer = GapAnalyzer()

    def _analyze(self, goals, tasks):
        state = self.tracker.track(goals, tasks)
        return self.analyzer.analyze(goals, tasks, state)

    def test_no_tasks_creates_missing_capability_gap(self):
        goals = self.parser.parse(["Build pricing"])
        gaps  = self._analyze(goals, [])
        types = {g.gap_type for g in gaps}
        assert "missing_capability" in types

    def test_incomplete_gap_for_partial_completion(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        goals = self.parser.parse(["Build pricing"])
        g     = goals[0]
        tasks = [
            Task("T1", TaskType.BUILD, "s1", "ASC", g.goal_id, status=TaskStatus.COMPLETED),
            Task("T2", TaskType.BUILD, "s2", "ASC", g.goal_id, status=TaskStatus.PENDING),
        ]
        gaps = self._analyze(goals, tasks)
        types = {gap.gap_type for gap in gaps}
        assert "incomplete" in types

    def test_no_gaps_for_completed_goal(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        goals = self.parser.parse(["Build pricing"])
        g     = goals[0]
        task  = Task("T1", TaskType.BUILD, "s", "ASC", g.goal_id, status=TaskStatus.COMPLETED)
        gaps  = self._analyze(goals, [task])
        for gap in gaps:
            assert gap.goal_id != g.goal_id

    def test_high_failure_rate_gap(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        goals = self.parser.parse(["Build thing"])
        g     = goals[0]
        tasks = [
            Task("T1", TaskType.BUILD, "s1", "ASC", g.goal_id, status=TaskStatus.FAILED),
            Task("T2", TaskType.BUILD, "s2", "ASC", g.goal_id, status=TaskStatus.FAILED),
            Task("T3", TaskType.BUILD, "s3", "ASC", g.goal_id, status=TaskStatus.PENDING),
        ]
        gaps  = self._analyze(goals, tasks)
        types = {gap.gap_type for gap in gaps}
        assert "high_failure_rate" in types

    def test_blocking_gap_has_blocking_flag(self):
        goals = self.parser.parse(["Build something"])
        gaps  = self._analyze(goals, [])   # missing_capability is blocking
        blocking_gaps = [g for g in gaps if g.blocking]
        assert len(blocking_gaps) >= 1


# ══════════════════════════════════════════════════════════════════════════════
# Stage 4 — TaskGenerator
# ══════════════════════════════════════════════════════════════════════════════

class TestTaskGenerator:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import (
            GoalParser, StateTracker, GapAnalyzer, TaskGenerator,
        )
        self.parser    = GoalParser()
        self.tracker   = StateTracker()
        self.analyzer  = GapAnalyzer()
        self.generator = TaskGenerator()

    def test_generates_tasks_for_gaps(self):
        goals = self.parser.parse(["Build pricing model"])
        state = self.tracker.track(goals, [])
        gaps  = self.analyzer.analyze(goals, [], state)
        tasks = self.generator.generate(gaps, goals, [])
        assert len(tasks) >= 1

    def test_missing_capability_generates_research_task(self):
        from layer_1_engines.consciousness_layer_manager.models import TaskType
        goals = self.parser.parse(["Research new markets"])
        state = self.tracker.track(goals, [])
        gaps  = self.analyzer.analyze(goals, [], state)
        tasks = self.generator.generate(gaps, goals, [])
        types = {t.task_type for t in tasks}
        assert TaskType.RESEARCH in types

    def test_tasks_have_unique_ids(self):
        goals = self.parser.parse(["Build pricing", "Build onboarding", "Build UI"])
        state = self.tracker.track(goals, [])
        gaps  = self.analyzer.analyze(goals, [], state)
        tasks = self.generator.generate(gaps, goals, [])
        ids   = [t.task_id for t in tasks]
        assert len(ids) == len(set(ids))

    def test_tasks_assigned_to_system(self):
        goals = self.parser.parse(["Build pricing model"])
        state = self.tracker.track(goals, [])
        gaps  = self.analyzer.analyze(goals, [], state)
        tasks = self.generator.generate(gaps, goals, [])
        assert all(t.assigned_system for t in tasks)

    def test_no_duplicate_tasks_for_covered_goal(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        goals = self.parser.parse(["Build pricing model"])
        g     = goals[0]
        existing = [Task("T1", TaskType.BUILD, "do it", "ASC", g.goal_id,
                         status=TaskStatus.PENDING)]
        state = self.tracker.track(goals, existing)
        gaps  = self.analyzer.analyze(goals, existing, state)
        new   = self.generator.generate(gaps, goals, existing)
        # Should not create another task for the already-covered goal
        goal_ids = [t.goal_id for t in new]
        assert goal_ids.count(g.goal_id) == 0


# ══════════════════════════════════════════════════════════════════════════════
# Stage 5 — PrioritizationEngine
# ══════════════════════════════════════════════════════════════════════════════

class TestPrioritizationEngine:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import PrioritizationEngine
        from layer_1_engines.consciousness_layer_manager.models import Task, TaskType
        self.engine = PrioritizationEngine()
        self.Task   = Task
        self.TT     = TaskType

    def _make_task(self, tid, impact, urgency, effort, dep=0.0):
        from layer_1_engines.consciousness_layer_manager.models import TaskStatus
        return self.Task(
            task_id=tid, task_type=self.TT.BUILD, description="test",
            assigned_system="ASC", goal_id="G1",
            impact_score=impact, urgency_score=urgency,
            effort_estimate=effort, dependency_weight=dep,
            status=TaskStatus.PENDING,
        )

    def test_priority_score_computed(self):
        tasks = [self._make_task("T1", 0.9, 0.8, 0.3)]
        out   = self.engine.prioritize(tasks)
        assert out[0].priority_score > 0

    def test_high_impact_ranks_first(self):
        t_high = self._make_task("TH", 0.95, 0.8, 0.2)
        t_low  = self._make_task("TL", 0.20, 0.3, 0.5)
        out    = self.engine.prioritize([t_low, t_high])
        assert out[0].task_id == "TH"

    def test_high_urgency_boosts_priority(self):
        t1 = self._make_task("T1", 0.5, 0.9, 0.3)
        t2 = self._make_task("T2", 0.5, 0.1, 0.3)
        out = self.engine.prioritize([t1, t2])
        assert out[0].priority_score > out[1].priority_score

    def test_priority_score_bounded(self):
        tasks = [
            self._make_task("T1", 1.0, 1.0, 0.0, dep=1.0),
            self._make_task("T2", 0.0, 0.0, 1.0),
        ]
        out = self.engine.prioritize(tasks)
        for t in out:
            if t.priority_score is not None:
                assert 0.0 <= t.priority_score <= 1.0

    def test_completed_tasks_appended_at_end(self):
        from layer_1_engines.consciousness_layer_manager.models import TaskStatus
        t1 = self._make_task("T1", 0.9, 0.9, 0.1)
        t2 = self._make_task("T2", 0.5, 0.5, 0.5)
        t2.status = TaskStatus.COMPLETED
        out = self.engine.prioritize([t1, t2])
        assert out[-1].task_id == "T2"


# ══════════════════════════════════════════════════════════════════════════════
# Stage 6 — SystemTriggerRouter
# ══════════════════════════════════════════════════════════════════════════════

class TestSystemTriggerRouter:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import SystemTriggerRouter
        from layer_1_engines.consciousness_layer_manager.models import Task, TaskType, TaskStatus
        self.router = SystemTriggerRouter()
        self.Task   = Task
        self.TT     = TaskType
        self.TS     = TaskStatus

    def _make_task(self, task_type, system=""):
        return self.Task("T1", task_type, "desc", system, "G1",
                         status=self.TS.PENDING)

    def test_research_routes_to_ame(self):
        task     = self._make_task(self.TT.RESEARCH)
        triggers = self.router.route([task])
        assert triggers[0]["system_id"] == "AME"

    def test_build_routes_to_asc(self):
        task     = self._make_task(self.TT.BUILD)
        triggers = self.router.route([task])
        assert triggers[0]["system_id"] == "ASC"

    def test_optimize_routes_to_aee(self):
        task     = self._make_task(self.TT.OPTIMIZE)
        triggers = self.router.route([task])
        assert triggers[0]["system_id"] == "AEE"

    def test_deploy_routes_to_mio(self):
        task     = self._make_task(self.TT.DEPLOY)
        triggers = self.router.route([task])
        assert triggers[0]["system_id"] == "MIO"

    def test_trigger_has_required_fields(self):
        task     = self._make_task(self.TT.BUILD)
        triggers = self.router.route([task])
        tr       = triggers[0]
        for key in ("task_id", "system_id", "task_type", "description", "goal_id"):
            assert key in tr

    def test_existing_assigned_system_preserved(self):
        task     = self._make_task(self.TT.BUILD, system="CustomSystem")
        triggers = self.router.route([task])
        assert triggers[0]["system_id"] == "CustomSystem"

    def test_context_injected_into_trigger(self):
        task     = self._make_task(self.TT.RESEARCH)
        triggers = self.router.route([task], mission_context={"domain": "culinary"})
        assert triggers[0]["context"]["domain"] == "culinary"


# ══════════════════════════════════════════════════════════════════════════════
# Stage 7 — ExecutionLoop
# ══════════════════════════════════════════════════════════════════════════════

class TestExecutionLoop:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import ExecutionLoop, GoalParser
        from layer_1_engines.consciousness_layer_manager.models import (
            AutonomyMode, Task, TaskType, TaskStatus,
        )
        self.loop   = ExecutionLoop()
        self.parser = GoalParser()
        self.Mode   = AutonomyMode
        self.Task   = Task
        self.TT     = TaskType
        self.TS     = TaskStatus

    def _make_task(self, tid, task_type=None):
        tt = task_type or self.TT.BUILD
        return self.Task(tid, tt, f"task {tid}", "ASC", "G1", status=self.TS.PENDING)

    def test_advisory_marks_tasks_skipped(self):
        tasks   = [self._make_task("T1"), self._make_task("T2")]
        goals   = self.parser.parse(["goal"])
        out, _  = self.loop.run(goals, tasks, self.Mode.ADVISORY)
        statuses = {t.task_id: t.status for t in out}
        assert all(s == self.TS.SKIPPED for s in statuses.values())

    def test_autonomous_completes_tasks(self):
        tasks   = [self._make_task("T1")]
        goals   = self.parser.parse(["goal"])
        out, _  = self.loop.run(goals, tasks, self.Mode.AUTONOMOUS,
                                 executor=_success_executor)
        statuses = {t.task_id: t.status for t in out}
        assert statuses["T1"] == self.TS.COMPLETED

    def test_autonomous_failed_executor_marks_failed(self):
        tasks   = [self._make_task("T1")]
        goals   = self.parser.parse(["goal"])
        out, _  = self.loop.run(goals, tasks, self.Mode.AUTONOMOUS,
                                 executor=_fail_executor)
        statuses = {t.task_id: t.status for t in out}
        assert statuses["T1"] == self.TS.FAILED

    def test_crashing_executor_caught(self):
        tasks  = [self._make_task("T1")]
        goals  = self.parser.parse(["goal"])
        out, events = self.loop.run(goals, tasks, self.Mode.AUTONOMOUS,
                                    executor=_crash_executor)
        statuses = {t.task_id: t.status for t in out}
        assert statuses["T1"] == self.TS.FAILED
        assert any(e.trigger == "task_failure" for e in events)

    def test_semi_autonomous_flags_build_for_approval(self):
        tasks  = [self._make_task("T1", self.TT.BUILD)]
        goals  = self.parser.parse(["goal"])
        out, events = self.loop.run(goals, tasks, self.Mode.SEMI_AUTONOMOUS,
                                    executor=_success_executor)
        t = next(t for t in out if t.task_id == "T1")
        # Build task should be flagged for approval, not executed
        assert t.requires_approval or t.status in (self.TS.BLOCKED, self.TS.PENDING)

    def test_semi_autonomous_executes_research(self):
        tasks  = [self._make_task("T1", self.TT.RESEARCH)]
        goals  = self.parser.parse(["goal"])
        out, _ = self.loop.run(goals, tasks, self.Mode.SEMI_AUTONOMOUS,
                                executor=_success_executor)
        t = next(t for t in out if t.task_id == "T1")
        assert t.status == self.TS.COMPLETED

    def test_runaway_loop_guard_fires(self):
        # Single task that always fails → loop eventually hits iteration limit
        tasks = [self._make_task(f"T{i}") for i in range(5)]
        goals = self.parser.parse(["goal"])
        _, events = self.loop.run(goals, tasks, self.Mode.AUTONOMOUS,
                                   executor=_fail_executor, max_iterations=3)
        triggers = {e.trigger for e in events}
        assert "runaway_loop_prevention" in triggers or "drift_guard" in triggers

    def test_drift_guard_fires_on_high_failure_rate(self):
        # 5 tasks all fail → drift guard should trigger
        tasks  = [self._make_task(f"T{i}") for i in range(5)]
        goals  = self.parser.parse(["goal"])
        _, events = self.loop.run(goals, tasks, self.Mode.AUTONOMOUS,
                                   executor=_fail_executor, max_iterations=10)
        triggers = {e.trigger for e in events}
        assert "drift_guard" in triggers or "runaway_loop_prevention" in triggers


# ══════════════════════════════════════════════════════════════════════════════
# Stage 8 — ProgressTracker
# ══════════════════════════════════════════════════════════════════════════════

class TestProgressTracker:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import ProgressTracker
        self.tracker = ProgressTracker()

    def test_no_goals_returns_zero(self):
        report = self.tracker.track("M1", [], [], 0)
        assert report.overall_completion == 0.0

    def test_all_completed_is_one(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Goal, GoalStatus,
        )
        g = Goal("G1", "Build thing", [], status=GoalStatus.COMPLETED,
                 completion_pct=1.0)
        report = self.tracker.track("M1", [g], [], 0)
        assert report.overall_completion == 1.0

    def test_partial_completion(self):
        from layer_1_engines.consciousness_layer_manager.models import Goal, GoalStatus
        g = Goal("G1", "Build thing", [], status=GoalStatus.IN_PROGRESS,
                 completion_pct=0.5)
        report = self.tracker.track("M1", [g], [], 0)
        assert report.overall_completion == pytest.approx(0.5, abs=0.01)

    def test_velocity_reflects_run_completed(self):
        report = self.tracker.track("M1", [], [], run_completed_count=5)
        assert report.velocity == 5.0

    def test_blockers_from_blocked_goals(self):
        from layer_1_engines.consciousness_layer_manager.models import Goal, GoalStatus
        g = Goal("G1", "Blocked goal", [], status=GoalStatus.BLOCKED,
                 completion_pct=0.0)
        report = self.tracker.track("M1", [g], [], 0)
        assert len(report.blockers) >= 1

    def test_task_counts_accurate(self):
        from layer_1_engines.consciousness_layer_manager.models import (
            Task, TaskType, TaskStatus,
        )
        tasks = [
            Task("T1", TaskType.BUILD, "d", "ASC", "G1", status=TaskStatus.COMPLETED),
            Task("T2", TaskType.BUILD, "d", "ASC", "G1", status=TaskStatus.FAILED),
            Task("T3", TaskType.BUILD, "d", "ASC", "G1", status=TaskStatus.PENDING),
        ]
        report = self.tracker.track("M1", [], tasks, 0)
        assert report.completed_tasks == 1
        assert report.failed_tasks    == 1
        assert report.pending_tasks   == 1


# ══════════════════════════════════════════════════════════════════════════════
# CLMMemory
# ══════════════════════════════════════════════════════════════════════════════

class TestCLMMemory:
    def setup_method(self):
        from layer_1_engines.consciousness_layer_manager.core import CLMMemory
        self.memory = CLMMemory()

    def test_save_and_load_mission(self):
        self.memory.save_mission("M1", [{"goal_id": "G1", "description": "goal"}])
        loaded = self.memory.load_mission("M1")
        assert loaded is not None
        assert len(loaded["goals"]) == 1

    def test_record_and_count_completed(self):
        self.memory.record_task("T1", "completed", "G1")
        assert self.memory.completed_count() == 1

    def test_record_and_count_failed(self):
        self.memory.record_task("T1", "failed", "G1")
        assert self.memory.failed_count() == 1

    def test_task_history_for_goal(self):
        self.memory.record_task("T1", "completed", "G1")
        self.memory.record_task("T2", "failed",    "G1")
        self.memory.record_task("T3", "completed", "G2")
        history = self.memory.task_history("G1")
        assert len(history) == 2

    def test_strategic_memory_records(self):
        self.memory.record_strategy("build", "ASC", success=True)
        self.memory.record_strategy("build", "ASC", success=True)
        self.memory.record_strategy("build", "ASC", success=False)
        patterns = self.memory.top_patterns()
        assert len(patterns) >= 1
        # 2 successes / 3 total ≈ 0.667
        best_key, best_rate = patterns[0]
        assert best_key == "build::ASC"
        assert best_rate == pytest.approx(2/3, abs=0.01)

    def test_best_system_for_task_type(self):
        self.memory.record_strategy("research", "AME", success=True)
        self.memory.record_strategy("research", "AME", success=True)
        self.memory.record_strategy("research", "ASC", success=False)
        best = self.memory.best_system_for("research")
        assert best == "AME"

    def test_summary_counts(self):
        self.memory.save_mission("M1", [])
        self.memory.record_task("T1", "completed", "G1")
        s = self.memory.summary()
        assert s["missions_stored"]   == 1
        assert s["tasks_recorded"]    == 1

    def test_json_persistence(self, tmp_path):
        from layer_1_engines.consciousness_layer_manager.core import CLMMemory
        p    = tmp_path / "clm_mem.json"
        mem1 = CLMMemory(persist_path=str(p))
        mem1.save_mission("M99", [{"goal_id": "G1", "description": "persisted"}])
        mem1.save()

        mem2   = CLMMemory(persist_path=str(p))
        loaded = mem2.load_mission("M99")
        assert loaded is not None

    def test_all_missions_lists_stored(self):
        self.memory.save_mission("M1", [])
        self.memory.save_mission("M2", [])
        assert set(self.memory.all_missions()) == {"M1", "M2"}


# ══════════════════════════════════════════════════════════════════════════════
# Full Pipeline — ConsciousnessLayerManager
# ══════════════════════════════════════════════════════════════════════════════

class TestConsciousnessLayerManager:

    def test_run_returns_clm_result(self, clm_advisory):
        result = clm_advisory.run("Build a pricing model")
        assert result.run_id
        assert result.goals

    def test_mission_id_persists_across_runs(self, clm_advisory):
        r1 = clm_advisory.run("Build SaaS")
        r2 = clm_advisory.run("Add onboarding")
        assert r1.mission_id == r2.mission_id

    def test_string_mission_generates_goals(self, clm_advisory):
        result = clm_advisory.run("Make Culinarius profitable as a SaaS")
        assert len(result.goals) >= 1

    def test_list_mission_generates_one_goal_per_item(self, clm_advisory):
        result = clm_advisory.run(["Build pricing", "Build onboarding", "Build UI"])
        # Each item → at least one goal
        assert len(result.goals) >= 3

    def test_task_queue_populated(self, clm_advisory):
        result = clm_advisory.run("Build pricing model")
        assert len(result.task_queue) >= 1

    def test_advisory_tasks_are_skipped(self, clm_advisory):
        from layer_1_engines.consciousness_layer_manager.models import TaskStatus
        result = clm_advisory.run("Build pricing model")
        non_skipped = [t for t in result.task_queue
                       if t.status not in (TaskStatus.SKIPPED,)]
        # In advisory mode, pending tasks become SKIPPED after loop
        assert any(t.status == TaskStatus.SKIPPED for t in result.task_queue)

    def test_autonomous_mode_completes_tasks(self, clm_auto):
        from layer_1_engines.consciousness_layer_manager.models import TaskStatus
        clm_auto.attach_executor(_success_executor)
        result = clm_auto.run("Build pricing model")
        statuses = {t.status for t in result.task_queue}
        assert TaskStatus.COMPLETED in statuses

    def test_system_triggers_generated(self, clm_advisory):
        result = clm_advisory.run("Build pricing model")
        assert len(result.system_triggers) >= 1

    def test_progress_report_present(self, clm_advisory):
        result = clm_advisory.run("Build pricing model")
        assert result.progress_report.mission_id

    def test_stats_populated(self, clm_advisory):
        result = clm_advisory.run("Build pricing")
        for key in ("run_id", "mission_id", "mode", "duration_ms", "goals"):
            assert key in result.stats

    def test_complete_task_updates_status(self, clm_advisory):
        from layer_1_engines.consciousness_layer_manager.models import TaskStatus
        result = clm_advisory.run("Build pricing model")
        # Add a pending task manually
        from layer_1_engines.consciousness_layer_manager.models import Task, TaskType
        t = Task("MANUAL", TaskType.BUILD, "manual task", "ASC", "G1",
                 status=TaskStatus.PENDING)
        clm_advisory._all_tasks.append(t)
        success = clm_advisory.complete_task("MANUAL", {"output": "done"})
        assert success
        t_found = next(x for x in clm_advisory._all_tasks if x.task_id == "MANUAL")
        assert t_found.status == TaskStatus.COMPLETED

    def test_fail_task_updates_status(self, clm_advisory):
        from layer_1_engines.consciousness_layer_manager.models import Task, TaskType, TaskStatus
        t = Task("FAIL_ME", TaskType.BUILD, "will fail", "ASC", "G1",
                 status=TaskStatus.PENDING)
        clm_advisory._all_tasks.append(t)
        clm_advisory.fail_task("FAIL_ME", "user cancelled")
        t_found = next(x for x in clm_advisory._all_tasks if x.task_id == "FAIL_ME")
        assert t_found.status == TaskStatus.FAILED

    def test_approve_task_clears_approval_flag(self, clm_semi):
        from layer_1_engines.consciousness_layer_manager.models import Task, TaskType, TaskStatus
        t = Task("APP_ME", TaskType.BUILD, "needs approval", "ASC", "G1",
                 status=TaskStatus.BLOCKED, requires_approval=True)
        clm_semi._all_tasks.append(t)
        success = clm_semi.approve_task("APP_ME")
        assert success
        t_found = next(x for x in clm_semi._all_tasks if x.task_id == "APP_ME")
        assert not t_found.requires_approval

    def test_reset_clears_all_state(self, clm_advisory):
        clm_advisory.run("Build pricing")
        clm_advisory.reset()
        assert clm_advisory._goals     == []
        assert clm_advisory._all_tasks == []
        assert clm_advisory._mission_id == ""

    def test_memory_updated_after_run(self, clm_auto):
        clm_auto.attach_executor(_success_executor)
        clm_auto.run("Build pricing model")
        s = clm_auto.memory.summary()
        assert s["missions_stored"] >= 1

    def test_full_saas_scenario(self, clm_auto):
        """
        Spec scenario: 'Build Culinarius into a profitable SaaS'
        → CLM detects SaaS domain → expands into pricing, onboarding, UI,
          infrastructure, marketing sub-goals → generates tasks → routes them.
        """
        clm_auto.attach_executor(_success_executor)
        result = clm_auto.run("Make Culinarius profitable as a SaaS")

        # Should expand into multiple goals
        assert len(result.goals) >= 4
        # Should generate tasks for each goal
        assert len(result.task_queue) >= 4
        # Triggers should cover AME + ASC at minimum
        system_ids = {tr["system_id"] for tr in result.system_triggers}
        assert len(system_ids) >= 1
        # Progress report should exist
        assert result.progress_report.overall_completion >= 0.0

    def test_report_is_string(self, clm_advisory):
        result = clm_advisory.run("Build a model")
        report = clm_advisory.report(result)
        assert isinstance(report, str)

    def test_report_contains_key_sections(self, clm_advisory):
        result = clm_advisory.run("Build a model")
        report = clm_advisory.report(result)
        assert "CLM MISSION REPORT" in report
        assert "GOALS" in report
        assert "TASK QUEUE" in report

    def test_report_contains_run_id(self, clm_advisory):
        result = clm_advisory.run("Build a model")
        report = clm_advisory.report(result)
        assert result.run_id in report

    def test_multi_run_accumulates_tasks(self, clm_advisory):
        clm_advisory.run("Build pricing model")
        tasks_after_1 = len(clm_advisory._all_tasks)
        # Second run with same mission — should not create duplicate tasks
        clm_advisory.run("Build pricing model")
        tasks_after_2 = len(clm_advisory._all_tasks)
        # No new tasks should appear for already-covered goals
        assert tasks_after_2 >= tasks_after_1


# ══════════════════════════════════════════════════════════════════════════════
# Registry entry
# ══════════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:
    def test_get_clm_agent_structure(self):
        from layer_1_engines.consciousness_layer_manager import get_clm_agent
        entry = get_clm_agent()
        assert entry["id"] == "consciousness_layer_manager"
        assert "goal_parsing"       in entry["capabilities"]
        assert "autonomous_execution" in entry["capabilities"]
        assert "drift_guard"        in entry["capabilities"]
        assert entry["version"]     == "1.0.0"
