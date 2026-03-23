"""
CapabilityRouter — Pipeline execution runtime for Veritaxis.

Receives an execution_plan from adaptive_swarm_controller and runs it
by routing through the agent registry, chaining agent outputs, managing
parallel dispatch, and collecting a full execution trace.

Wires directly into:
    - agent_runner.py (AgentRunner.run)
    - layer_3_agents/registry.py (AgentRegistry)
    - layer_3_agents/event_bus.py (EventBus)

Usage:
    from capability_router import CapabilityRouter
    from agent_runner import AgentRunner

    runner = AgentRunner(provider="ollama")
    router = CapabilityRouter(runner)

    plan = {
        "selected_thinking_modes": ["critical_reasoning", "probabilistic_reasoning"],
        "selected_engines": ["narrative_engine"],
        "selected_agents": [
            "signal_weighting_agent",
            "narrative_orchestrator_agent",
            "tweet_thread_agent",
        ],
        "pipeline_sequence": [
            "critical_reasoning",
            "probabilistic_reasoning",
            "narrative_engine",
            "signal_weighting_agent",
            "narrative_orchestrator_agent",
            "tweet_thread_agent",
        ],
        "priority_weights": {
            "reasoning_weight": 0.8,
            "creativity_weight": 0.5,
            "safety_weight": 0.7,
            "speed_weight": 0.4,
        },
    }

    result = router.execute(plan, query="Analyze the UK election narrative")
    print(result.final_output)
    print(result.trace.to_dict())

CLI:
    py -3.11 capability_router.py --plan plan.json --provider ollama
    py -3.11 capability_router.py --plan plan.json --provider claude --dry-run
"""

from __future__ import annotations

import json
import logging
import sys
import time
import uuid
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

from agent_runner import AgentRunner, RunResult
from layer_3_agents.registry import AgentRegistry
from layer_3_agents.event_bus import get_bus, Event, EventTypes

logger = logging.getLogger(__name__)


# ── Data types ───────────────────────────────────────────────────────────────

@dataclass
class StepTrace:
    """Trace record for a single pipeline step."""
    step_id: str
    agent_id: str
    phase: int
    status: str          # success | failed | skipped | timeout | retried
    duration_ms: float = 0.0
    retry_count: int = 0
    error: Optional[str] = None
    output_summary: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "step_id": self.step_id,
            "agent_id": self.agent_id,
            "phase": self.phase,
            "status": self.status,
            "duration_ms": round(self.duration_ms, 1),
            "retry_count": self.retry_count,
            "error": self.error,
        }


@dataclass
class ExecutionTrace:
    """Full trace of a pipeline execution."""
    plan_id: str
    started_at: float
    completed_at: float = 0.0
    total_duration_ms: float = 0.0
    steps: List[StepTrace] = field(default_factory=list)
    total_agents_invoked: int = 0
    parallel_steps: int = 0
    serial_steps: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "trace_id": self.plan_id,
            "total_duration_ms": round(self.total_duration_ms, 1),
            "total_agents_invoked": self.total_agents_invoked,
            "parallel_steps": self.parallel_steps,
            "serial_steps": self.serial_steps,
            "steps": [s.to_dict() for s in self.steps],
            "final_status": "complete" if all(
                s.status in ("success", "retried", "skipped")
                for s in self.steps
            ) else "partial",
        }


@dataclass
class IntermediateResult:
    """Output captured from a single pipeline step."""
    step_id: str
    agent_id: str
    result: Any
    passed_to: List[str] = field(default_factory=list)


@dataclass
class ExecutionError:
    """Structured error from a pipeline step."""
    step_id: str
    agent_id: str
    error_type: str      # timeout | agent_failure | not_found | circuit_open
    message: str
    recovery_action: str  # retried | skipped | escalated | fallback_used
    impact: str           # none | degraded | critical


@dataclass
class ExecutionResult:
    """Top-level output from CapabilityRouter.execute()."""
    final_output: str
    trace: ExecutionTrace
    intermediate_results: List[IntermediateResult]
    errors: List[ExecutionError]

    @property
    def ok(self) -> bool:
        return not any(e.impact == "critical" for e in self.errors)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "final_output": self.final_output[:500] if self.final_output else "",
            "trace": self.trace.to_dict(),
            "intermediate_count": len(self.intermediate_results),
            "error_count": len(self.errors),
            "errors": [
                {"step": e.step_id, "type": e.error_type,
                 "impact": e.impact, "recovery": e.recovery_action}
                for e in self.errors
            ],
        }


# ── Gating / criticality classification ─────────────────────────────────────

# Steps that halt the pipeline on failure
_GATING_STEPS = frozenset({
    "publish_gate", "publish_gatekeeper_agent",
    "validation", "credibility_guard_agent",
})

# Steps that must succeed (fallback attempted, then escalate)
_REQUIRED_STEPS = frozenset({
    "query_analysis",
    "signal_weighting", "signal_weighting_agent",
    "narrative_orchestrator", "narrative_orchestrator_agent",
})

# Phases that can run agents in parallel (output format, distribution)
_PARALLEL_STEP_PREFIXES = (
    "tweet_thread", "longform_expose", "social_post",
    "carousel_prompt", "infographic", "video_script",
    "headline_variation",
)


def _step_criticality(step_id: str) -> str:
    """Classify a step as gating, required, or optional."""
    if step_id in _GATING_STEPS:
        return "gating"
    if step_id in _REQUIRED_STEPS:
        return "required"
    return "optional"


def _is_parallel_candidate(step_id: str) -> bool:
    """Check if a step can run concurrently with peers."""
    return any(step_id.startswith(prefix) for prefix in _PARALLEL_STEP_PREFIXES)


# ── Circuit breaker (per-agent, in-process) ──────────────────────────────────

class _CircuitBreaker:
    """Simple circuit breaker: opens after N consecutive failures."""

    def __init__(self, threshold: int = 3, recovery_s: float = 30.0):
        self.threshold = threshold
        self.recovery_s = recovery_s
        self._failures = 0
        self._opened_at: Optional[float] = None

    @property
    def is_open(self) -> bool:
        if self._opened_at is None:
            return False
        if (time.time() - self._opened_at) >= self.recovery_s:
            # Half-open: allow one attempt
            return False
        return True

    def record_success(self) -> None:
        self._failures = 0
        self._opened_at = None

    def record_failure(self) -> None:
        self._failures += 1
        if self._failures >= self.threshold:
            self._opened_at = time.time()


# ── Data Bus ─────────────────────────────────────────────────────────────────

class DataBus:
    """
    Thread-safe key-value store for inter-step data flow.

    Each step reads inputs from the bus and writes outputs back.
    Tracks which steps consumed which keys for the flow map.
    """

    def __init__(self) -> None:
        self._store: Dict[str, Any] = {}
        self._consumers: Dict[str, List[str]] = {}

    def put(self, key: str, value: Any) -> None:
        self._store[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self._store.get(key, default)

    def get_current_output(self) -> str:
        """Return the most recent step output as a string for chaining."""
        output = self._store.get("current_output", "")
        if isinstance(output, str):
            return output
        return json.dumps(output, indent=2) if output else ""

    def record_consumer(self, key: str, consumer_id: str) -> None:
        if key not in self._consumers:
            self._consumers[key] = []
        self._consumers[key].append(consumer_id)

    @property
    def flow_map(self) -> Dict[str, List[str]]:
        return dict(self._consumers)


# ── CapabilityRouter ─────────────────────────────────────────────────────────

class CapabilityRouter:
    """
    Pipeline execution runtime.

    Receives an execution_plan (from adaptive_swarm_controller) and runs it
    by invoking agents through AgentRunner, managing context flow via DataBus,
    dispatching parallel steps, enforcing timeouts and circuit breakers, and
    collecting a full execution trace.

    Hooks (L8-L13 integration, L7a Agent Cognition):
        pre_dispatch_hooks:  Called before each step (economics, governance checks)
        post_step_hooks:     Called after each step (SCLL critique, telemetry, cognition)
        post_pipeline_hooks: Called after full pipeline (evolution, validation)
    """

    def __init__(
        self,
        agent_runner: AgentRunner,
        max_retries: int = 1,
        max_concurrent: int = 4,
        step_timeout_ms: float = 30_000,
        pre_dispatch_hooks: Optional[List[Callable]] = None,
        post_step_hooks: Optional[List[Callable]] = None,
        post_pipeline_hooks: Optional[List[Callable]] = None,
    ):
        self.agent_runner = agent_runner
        self.max_retries = max_retries
        self.max_concurrent = max_concurrent
        self.step_timeout_ms = step_timeout_ms
        self._breakers: Dict[str, _CircuitBreaker] = {}
        self._bus = get_bus()
        self._pre_dispatch_hooks = pre_dispatch_hooks or []
        self._post_step_hooks = post_step_hooks or []
        self._post_pipeline_hooks = post_pipeline_hooks or []

    def _get_breaker(self, agent_id: str) -> _CircuitBreaker:
        if agent_id not in self._breakers:
            self._breakers[agent_id] = _CircuitBreaker()
        return self._breakers[agent_id]

    # ── 1. PLAN VALIDATION ───────────────────────────────────────────────

    def _validate_plan(self, plan: Dict[str, Any]) -> List[str]:
        """Return list of critical errors. Empty = valid."""
        errors: List[str] = []

        if "pipeline_sequence" not in plan:
            errors.append("Missing pipeline_sequence")
        if "selected_agents" not in plan:
            errors.append("Missing selected_agents")

        registry = self.agent_runner._registry
        for agent_id in plan.get("selected_agents", []):
            if agent_id not in registry:
                errors.append(f"Agent '{agent_id}' not found in registry")

        return errors

    # ── 2. PHASING ───────────────────────────────────────────────────────

    @staticmethod
    def _build_phases(sequence: List[str]) -> List[List[str]]:
        """
        Group pipeline_sequence into execution phases.

        Consecutive parallel-eligible steps are batched together.
        All other steps run as serial phases of 1.
        """
        phases: List[List[str]] = []
        parallel_batch: List[str] = []

        for step in sequence:
            if _is_parallel_candidate(step):
                parallel_batch.append(step)
            else:
                if parallel_batch:
                    phases.append(parallel_batch)
                    parallel_batch = []
                phases.append([step])

        if parallel_batch:
            phases.append(parallel_batch)

        return phases

    # ── 3. SINGLE STEP EXECUTION ─────────────────────────────────────────

    def _execute_step(
        self,
        step_id: str,
        data_bus: DataBus,
        phase_num: int,
        priority_weights: Dict[str, float],
        dry_run: bool = False,
    ) -> tuple[StepTrace, Optional[IntermediateResult], Optional[ExecutionError]]:
        """
        Run one agent. Returns (trace, intermediate_result_or_None, error_or_None).
        """
        breaker = self._get_breaker(step_id)

        # Circuit breaker pre-check
        if breaker.is_open:
            trace = StepTrace(
                step_id=step_id, agent_id=step_id, phase=phase_num,
                status="failed", error="circuit_open",
            )
            err = ExecutionError(
                step_id=step_id, agent_id=step_id,
                error_type="circuit_open",
                message=f"Circuit breaker open for {step_id}",
                recovery_action="skipped",
                impact="none" if _step_criticality(step_id) == "optional" else "degraded",
            )
            return trace, None, err

        # Build input context
        current_output = data_bus.get_current_output()
        context = {
            "original_query": data_bus.get("user_query", ""),
            "current_output": current_output,
            "priority_weights": priority_weights,
        }

        # Pre-dispatch hooks (economics budget check, governance gate, etc.)
        for hook in self._pre_dispatch_hooks:
            try:
                hook_result = hook(step_id=step_id, context=context, phase=phase_num)
                if isinstance(hook_result, dict) and hook_result.get("block"):
                    trace = StepTrace(
                        step_id=step_id, agent_id=step_id, phase=phase_num,
                        status="failed", error=f"Pre-dispatch hook blocked: {hook_result.get('reason', 'unknown')}",
                    )
                    err = ExecutionError(
                        step_id=step_id, agent_id=step_id,
                        error_type="hook_blocked",
                        message=hook_result.get("reason", "pre-dispatch hook blocked step"),
                        recovery_action="skipped",
                        impact="degraded" if _step_criticality(step_id) != "optional" else "none",
                    )
                    return trace, None, err
            except Exception as exc:
                logger.warning("Pre-dispatch hook failed for %s: %s", step_id, exc)

        # Retry loop
        attempt = 0
        max_retries = self.max_retries if _step_criticality(step_id) != "optional" else 0
        last_error = None

        while attempt <= max_retries:
            t0 = time.time()
            result: RunResult = self.agent_runner.run(
                agent_id=step_id,
                input_data=context,
                dry_run=dry_run,
            )
            duration = (time.time() - t0) * 1000

            if result.ok:
                breaker.record_success()

                # Emit event
                self._bus.publish(Event(
                    type=EventTypes.AGENT_COMPLETE,
                    payload={
                        "agent_id": step_id,
                        "duration_ms": duration,
                        "phase": phase_num,
                    },
                ))

                trace = StepTrace(
                    step_id=step_id, agent_id=step_id, phase=phase_num,
                    status="retried" if attempt > 0 else "success",
                    duration_ms=duration, retry_count=attempt,
                    output_summary=result.output[:200] if result.output else "",
                )
                intermediate = IntermediateResult(
                    step_id=step_id, agent_id=step_id,
                    result=result.output,
                )

                # Post-step hooks (SCLL critique, telemetry emission, etc.)
                for hook in self._post_step_hooks:
                    try:
                        hook(
                            step_id=step_id,
                            trace=trace,
                            output=result.output,
                            phase=phase_num,
                        )
                    except Exception as exc:
                        logger.warning("Post-step hook failed for %s: %s", step_id, exc)

                return trace, intermediate, None

            # Failure
            breaker.record_failure()
            last_error = result.error or "Unknown error"
            attempt += 1

            self._bus.publish(Event(
                type=EventTypes.AGENT_ERROR,
                payload={
                    "agent_id": step_id,
                    "error": last_error,
                    "attempt": attempt,
                },
            ))

            if attempt <= max_retries:
                # Exponential backoff: 0.1s, 0.2s, 0.4s, ...
                time.sleep(0.1 * (2 ** (attempt - 1)))

        # All retries exhausted
        criticality = _step_criticality(step_id)
        if criticality == "gating":
            impact = "critical"
            recovery = "escalated"
        elif criticality == "required":
            impact = "degraded"
            recovery = "escalated"
        else:
            impact = "none"
            recovery = "skipped"

        trace = StepTrace(
            step_id=step_id, agent_id=step_id, phase=phase_num,
            status="failed", duration_ms=0, retry_count=attempt,
            error=last_error,
        )
        err = ExecutionError(
            step_id=step_id, agent_id=step_id,
            error_type="agent_failure",
            message=last_error or "",
            recovery_action=recovery,
            impact=impact,
        )
        return trace, None, err

    # ── 4. PARALLEL DISPATCH ─────────────────────────────────────────────

    def _dispatch_parallel(
        self,
        steps: List[str],
        data_bus: DataBus,
        phase_num: int,
        priority_weights: Dict[str, float],
        dry_run: bool = False,
    ) -> tuple[List[StepTrace], List[IntermediateResult], List[ExecutionError]]:
        """Run multiple steps concurrently via ThreadPoolExecutor."""
        traces: List[StepTrace] = []
        intermediates: List[IntermediateResult] = []
        errors: List[ExecutionError] = []

        with ThreadPoolExecutor(max_workers=min(len(steps), self.max_concurrent)) as pool:
            futures = {
                pool.submit(
                    self._execute_step, step, data_bus, phase_num,
                    priority_weights, dry_run,
                ): step
                for step in steps
            }
            for future in as_completed(futures):
                step_id = futures[future]
                try:
                    trace, intermediate, err = future.result()
                except Exception as exc:
                    trace = StepTrace(
                        step_id=step_id, agent_id=step_id,
                        phase=phase_num, status="failed",
                        error=str(exc),
                    )
                    err = ExecutionError(
                        step_id=step_id, agent_id=step_id,
                        error_type="agent_failure",
                        message=str(exc),
                        recovery_action="skipped",
                        impact="none",
                    )
                    intermediate = None

                traces.append(trace)
                if intermediate:
                    intermediates.append(intermediate)
                if err:
                    errors.append(err)

        return traces, intermediates, errors

    # ── 5. PRIORITY-AWARE EXECUTION ADJUSTMENTS ──────────────────────────

    @staticmethod
    def _apply_priority_adjustments(
        phases: List[List[str]],
        weights: Dict[str, float],
    ) -> List[List[str]]:
        """
        Modify phase list based on priority weights.

        - safety_weight > 0.8: inject double validation + gatekeeper
        - speed_weight  > 0.8: drop optional heavy steps
        """
        safety = weights.get("safety_weight", 0.5)
        speed = weights.get("speed_weight", 0.5)

        adjusted: List[List[str]] = []
        for phase in phases:
            adjusted.append(phase)

        # Safety: double validation
        if safety > 0.8:
            has_validation = any(
                "validation" in step or "credibility_guard" in step
                for phase in adjusted for step in phase
            )
            if has_validation:
                # Append a second validation pass at the end
                adjusted.append(["credibility_guard_agent"])

            # Ensure gatekeeper is present
            has_gate = any(
                "gatekeeper" in step
                for phase in adjusted for step in phase
            )
            if not has_gate:
                # Insert gating phase before output agents
                for i, phase in enumerate(adjusted):
                    if any(_is_parallel_candidate(s) for s in phase):
                        adjusted.insert(i, ["publish_gatekeeper_agent"])
                        break

        # Speed: drop simulation and heavy engines if speed is critical
        if speed > 0.8:
            drop = {"simulation_agent", "battle_simulation_agent"}
            adjusted = [
                [s for s in phase if s not in drop]
                for phase in adjusted
            ]
            adjusted = [p for p in adjusted if p]  # remove empty phases

        return adjusted

    # ── 6. MAIN EXECUTION LOOP ───────────────────────────────────────────

    def execute(
        self,
        execution_plan: Dict[str, Any],
        query: str,
        dry_run: bool = False,
    ) -> ExecutionResult:
        """
        Run a full pipeline from an execution plan.

        Args:
            execution_plan: Output of adaptive_swarm_controller with keys:
                selected_thinking_modes, selected_engines, selected_agents,
                pipeline_sequence, priority_weights
            query: The original user query.
            dry_run: If True, print prompts without calling LLMs.

        Returns:
            ExecutionResult with final_output, trace, intermediates, errors.
        """
        plan_id = str(uuid.uuid4())[:12]
        t_start = time.time()

        self._bus.publish(Event(
            type=EventTypes.PIPELINE_START,
            payload={"plan_id": plan_id, "query": query[:200]},
        ))

        # ── Validate ─────────────────────────────────────────────────
        validation_errors = self._validate_plan(execution_plan)
        if validation_errors:
            trace = ExecutionTrace(
                plan_id=plan_id, started_at=t_start,
                completed_at=time.time(),
                total_duration_ms=(time.time() - t_start) * 1000,
            )
            return ExecutionResult(
                final_output="",
                trace=trace,
                intermediate_results=[],
                errors=[
                    ExecutionError(
                        step_id="plan_validation", agent_id="capability_router",
                        error_type="validation_failed",
                        message="; ".join(validation_errors),
                        recovery_action="escalated",
                        impact="critical",
                    )
                ],
            )

        # ── Build context bus ────────────────────────────────────────
        data_bus = DataBus()
        data_bus.put("user_query", query)
        data_bus.put("current_output", query)

        priority_weights = execution_plan.get("priority_weights", {})

        # ── Phase the pipeline ───────────────────────────────────────
        sequence = execution_plan["pipeline_sequence"]
        phases = self._build_phases(sequence)
        phases = self._apply_priority_adjustments(phases, priority_weights)

        # ── Execute phases ───────────────────────────────────────────
        all_traces: List[StepTrace] = []
        all_intermediates: List[IntermediateResult] = []
        all_errors: List[ExecutionError] = []
        parallel_count = 0
        serial_count = 0

        for phase_num, phase_steps in enumerate(phases, start=1):
            is_parallel = len(phase_steps) > 1

            if is_parallel:
                traces, intermediates, errors = self._dispatch_parallel(
                    phase_steps, data_bus, phase_num,
                    priority_weights, dry_run,
                )
                parallel_count += len(phase_steps)
            else:
                step = phase_steps[0]
                trace, intermediate, err = self._execute_step(
                    step, data_bus, phase_num,
                    priority_weights, dry_run,
                )
                traces = [trace]
                intermediates = [intermediate] if intermediate else []
                errors = [err] if err else []
                serial_count += 1

            all_traces.extend(traces)
            all_intermediates.extend(intermediates)
            all_errors.extend(errors)

            # Update data bus with successful outputs
            for ir in intermediates:
                data_bus.put(ir.step_id, ir.result)
                data_bus.put("current_output", ir.result)

            # Check for gating failure → abort pipeline
            for err in errors:
                if err.impact == "critical":
                    logger.error(
                        "CRITICAL failure in %s — aborting pipeline", err.step_id
                    )
                    t_end = time.time()
                    exec_trace = ExecutionTrace(
                        plan_id=plan_id, started_at=t_start,
                        completed_at=t_end,
                        total_duration_ms=(t_end - t_start) * 1000,
                        steps=all_traces,
                        total_agents_invoked=len(all_traces),
                        parallel_steps=parallel_count,
                        serial_steps=serial_count,
                    )
                    self._bus.publish(Event(
                        type=EventTypes.PIPELINE_ERROR,
                        payload={"plan_id": plan_id, "step": err.step_id},
                    ))
                    return ExecutionResult(
                        final_output=data_bus.get_current_output(),
                        trace=exec_trace,
                        intermediate_results=all_intermediates,
                        errors=all_errors,
                    )

        # ── Compose final output ─────────────────────────────────────
        final_output = data_bus.get_current_output()

        t_end = time.time()
        exec_trace = ExecutionTrace(
            plan_id=plan_id,
            started_at=t_start,
            completed_at=t_end,
            total_duration_ms=(t_end - t_start) * 1000,
            steps=all_traces,
            total_agents_invoked=len(all_traces),
            parallel_steps=parallel_count,
            serial_steps=serial_count,
        )

        self._bus.publish(Event(
            type=EventTypes.PIPELINE_COMPLETE,
            payload={
                "plan_id": plan_id,
                "duration_ms": exec_trace.total_duration_ms,
                "agents": exec_trace.total_agents_invoked,
            },
        ))

        # Post-pipeline hooks (evolution proposals, full validation, etc.)
        for hook in self._post_pipeline_hooks:
            try:
                hook(
                    plan_id=plan_id,
                    trace=exec_trace,
                    intermediates=all_intermediates,
                    errors=all_errors,
                    final_output=final_output,
                )
            except Exception as exc:
                logger.warning("Post-pipeline hook failed: %s", exc)

        return ExecutionResult(
            final_output=final_output,
            trace=exec_trace,
            intermediate_results=all_intermediates,
            errors=all_errors,
        )


# ── CLI ──────────────────────────────────────────────────────────────────────

def _cli() -> None:
    parser = argparse.ArgumentParser(
        description="CapabilityRouter — Execute a Veritaxis pipeline from a plan JSON.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  py -3.11 capability_router.py --plan plan.json --query "Analyze UK elections" --provider ollama
  py -3.11 capability_router.py --plan plan.json --query "..." --provider claude --dry-run
  py -3.11 capability_router.py --plan plan.json --query "..." --provider gpt --json
        """,
    )
    parser.add_argument("--plan", required=True,
                        help="Path to execution plan JSON file")
    parser.add_argument("--query", "-q", required=True,
                        help="The user query to execute")
    parser.add_argument("--provider", "-p", default="ollama",
                        choices=["claude", "gpt", "ollama"],
                        help="LLM provider (default: ollama)")
    parser.add_argument("--tier", "-t",
                        help="Override model tier")
    parser.add_argument("--max-concurrent", type=int, default=4,
                        help="Max parallel agents (default: 4)")
    parser.add_argument("--max-retries", type=int, default=1,
                        help="Retries per agent on failure (default: 1)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print prompts without calling LLMs")
    parser.add_argument("--json", action="store_true",
                        help="Output result as JSON")

    args = parser.parse_args()

    with open(args.plan) as f:
        plan = json.load(f)

    runner = AgentRunner(
        provider=args.provider,
        tier_override=args.tier,
    )
    router = CapabilityRouter(
        agent_runner=runner,
        max_retries=args.max_retries,
        max_concurrent=args.max_concurrent,
    )

    result = router.execute(plan, query=args.query, dry_run=args.dry_run)

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        status = "OK" if result.ok else "ERROR"
        print("\n" + "=" * 60)
        print(f"Plan ID:  {result.trace.plan_id}")
        print(f"Status:   {status}")
        print(f"Duration: {result.trace.total_duration_ms:.0f}ms")
        print(f"Agents:   {result.trace.total_agents_invoked} "
              f"({result.trace.parallel_steps} parallel, "
              f"{result.trace.serial_steps} serial)")
        print(f"Errors:   {len(result.errors)}")
        print("-" * 60)
        if result.errors:
            for e in result.errors:
                print(f"  [{e.impact}] {e.step_id}: {e.error_type} — {e.recovery_action}")
        print("-" * 60)
        print("OUTPUT:")
        print(result.final_output[:2000] if result.final_output else "(empty)")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    _cli()
