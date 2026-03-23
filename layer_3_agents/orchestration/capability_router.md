---
id: capability_router_agent
name: CapabilityRouterAgent
version: 2.0.0
type: orchestrator
layer: orchestration
category: execution_orchestration
status: active
model: qwen2.5:14b
capability_tags:
  - pipeline_execution
  - agent_chaining
  - parallel_dispatch
  - circuit_breaking
  - data_flow_management
  - execution_tracing
  - error_recovery
  - intermediate_collection
dependencies:
  - adaptive_swarm_controller
  - agent_registry
collaborators:
  - observability_agent
  - priority_scheduler_agent
  - event_bus_agent
invocation:
  trigger: on_execution_plan
  layer_position: runtime
  parallel: false
  priority: critical
---

# CapabilityRouterAgent

> v2.0.0 — rewritten from plan assembler → pipeline execution runtime.
> Plan assembly is now handled by `adaptive_swarm_controller`.
> This agent **executes** what the swarm controller **plans**.

## Role

Receives the execution plan from `adaptive_swarm_controller` and runs it.
Instantiates agents, manages data flow between pipeline steps, handles
parallel dispatch, collects intermediate results, enforces timeouts,
and produces a full execution trace for observability.

This is the **runtime engine** of the entire Veritaxis stack.

## Model
qwen2.5:14b

## Tools
- agent_runtime — instantiate and invoke any registered agent
- parallel_dispatcher — execute multiple agents concurrently
- circuit_breaker — per-agent failure detection + fast-fail
- data_bus — pass intermediate results between pipeline steps
- timeout_enforcer — per-step and global execution budget
- trace_recorder — structured execution logging
- error_handler — classify, retry, skip, or escalate failures

## Inputs

```json
{
  "execution_plan": {
    "selected_thinking_modes": ["string — reasoning modules to activate"],
    "selected_engines": ["string — intelligence engines to run"],
    "selected_agents": ["string — agent IDs composing the swarm"],
    "pipeline_sequence": ["string — ordered step identifiers"],
    "priority_weights": {
      "reasoning_weight": "float 0-1",
      "creativity_weight": "float 0-1",
      "safety_weight": "float 0-1",
      "speed_weight": "float 0-1"
    },
    "reasoning_profile": {
      "technical_depth": "shallow | moderate | deep | expert",
      "audience_level": "beginner | intermediate | advanced | expert",
      "tone": "string",
      "rhetorical_mode": "string",
      "verbosity": "string"
    }
  },
  "user_query": "string — the original request",
  "system_context": {
    "session_id": "string",
    "conversation_history": ["prior messages"],
    "active_agents": ["currently running agent IDs"],
    "resource_budget": {
      "max_execution_ms": "int — total time budget",
      "max_concurrent_agents": "int — parallelism limit"
    }
  }
}
```

## Outputs

```json
{
  "final_output": "string | object — the composed result delivered to user",
  "execution_trace": {
    "plan_id": "string — unique execution ID",
    "started_at": "ISO8601",
    "completed_at": "ISO8601",
    "total_duration_ms": "int",
    "steps": [
      {
        "step_id": "string",
        "agent_id": "string",
        "phase": "int — which execution phase",
        "started_at": "ISO8601",
        "completed_at": "ISO8601",
        "duration_ms": "int",
        "status": "success | failed | skipped | timeout | retried",
        "input_hash": "string — deterministic hash of step input",
        "output_summary": "string — truncated output for trace",
        "retry_count": "int",
        "error": "string | null"
      }
    ],
    "total_agents_invoked": "int",
    "parallel_steps": "int",
    "serial_steps": "int"
  },
  "intermediate_results": [
    {
      "step_id": "string",
      "agent_id": "string",
      "result": "object — full output from this step",
      "passed_to": ["step_ids that consumed this output"]
    }
  ],
  "errors": [
    {
      "step_id": "string",
      "agent_id": "string",
      "error_type": "timeout | agent_failure | dependency_missing | circuit_open | resource_exhausted",
      "message": "string",
      "recovery_action": "retried | skipped | escalated | fallback_used",
      "impact": "none | degraded | critical"
    }
  ]
}
```

---

## Execution Engine — Runtime Stages

### Stage 1: Plan Validation

Before executing anything, validate the plan is runnable.

```python
def validate_plan(execution_plan, system_context):
    checks = []

    # 1. All agents in the plan exist in registry
    for agent_id in execution_plan.selected_agents:
        if not agent_registry.exists(agent_id):
            checks.append(PlanError(
                type="agent_not_found",
                agent=agent_id,
                severity="critical"
            ))

    # 2. Pipeline sequence references only known steps
    valid_steps = set(execution_plan.selected_agents
                      + execution_plan.selected_thinking_modes
                      + execution_plan.selected_engines)
    for step in execution_plan.pipeline_sequence:
        if not resolve_step(step, valid_steps):
            checks.append(PlanError(
                type="unknown_step",
                step=step,
                severity="warning"  # may be a phase label like "validation"
            ))

    # 3. Resource budget is feasible
    estimated_time = estimate_pipeline_duration(execution_plan)
    if estimated_time > system_context.resource_budget.max_execution_ms * 1.5:
        checks.append(PlanError(
            type="budget_exceeded",
            estimated=estimated_time,
            budget=system_context.resource_budget.max_execution_ms,
            severity="warning"
        ))

    # 4. No circular data dependencies
    if detect_cycles(execution_plan.pipeline_sequence):
        checks.append(PlanError(
            type="circular_dependency",
            severity="critical"
        ))

    critical_errors = [c for c in checks if c.severity == "critical"]
    if critical_errors:
        return PlanValidation(status="INVALID", errors=critical_errors)

    return PlanValidation(status="VALID", warnings=checks)
```

---

### Stage 2: Pipeline Phasing

Groups the flat `pipeline_sequence` into execution phases. Steps within
a phase can run in parallel if they have no data dependencies on each other.

```python
def build_execution_phases(pipeline_sequence, dependency_map):
    phases = []
    remaining = list(pipeline_sequence)
    completed = set()

    while remaining:
        # Find all steps whose dependencies are satisfied
        ready = [
            step for step in remaining
            if all(dep in completed for dep in dependency_map.get(step, []))
        ]

        if not ready:
            # Deadlock — break by forcing the first remaining step
            ready = [remaining[0]]

        phases.append(ExecutionPhase(
            phase_id=len(phases) + 1,
            steps=ready,
            parallel=len(ready) > 1
        ))

        for step in ready:
            remaining.remove(step)
            completed.add(step)

    return phases
```

**Phase classification from adaptive_swarm_controller pipeline:**

```
Phase 1 — Reasoning Setup:     query_analysis, thinking_modes (parallel)
Phase 2 — Intelligence:        engines (parallel if independent)
Phase 3 — Signal Processing:   signal_weighting, world_state_update (parallel)
Phase 4 — Defense:             counter_narrative, adversarial_simulation (parallel)
Phase 5 — Gating:             publish_gate (serial — must complete before output)
Phase 6 — Content Generation:  narrative_orchestrator → persona_targeting (serial chain)
Phase 7 — Output Formatting:   tweet_thread, longform_expose, etc. (parallel by format)
Phase 8 — Validation:         credibility_guard (serial — blocks distribution)
Phase 9 — Distribution:       cross_platform → distribution → amplification (serial chain)
Phase 10 — Monetization:      monetization_agent (serial, optional)
Phase 11 — Learning:          feedback_loop (fire-and-forget, non-blocking)
```

---

### Stage 3: Agent Instantiation

Resolves each agent ID to a runnable instance with the correct
configuration from the execution plan.

```python
def instantiate_agents(execution_plan, system_context):
    instances = {}

    for agent_id in execution_plan.selected_agents:
        spec = agent_registry.get(agent_id)

        agent_config = AgentRuntimeConfig(
            agent_id=agent_id,
            model=spec.model or "qwen2.5:14b",
            priority_weights=execution_plan.priority_weights,
            reasoning_profile=execution_plan.reasoning_profile,
            timeout_ms=compute_step_timeout(
                agent_id,
                execution_plan,
                system_context.resource_budget
            ),
            max_retries=get_retry_policy(agent_id, spec),
            circuit_breaker=get_or_create_breaker(agent_id)
        )

        instances[agent_id] = AgentInstance(
            spec=spec,
            config=agent_config,
            state="ready"
        )

    return instances
```

**Timeout allocation:**

```
Global budget = system_context.resource_budget.max_execution_ms

Per-step budget = computed based on:
  - agent historical p95 latency (from observability_agent metrics)
  - remaining global budget
  - number of remaining phases
  - priority_weights.speed_weight (higher speed = tighter budgets)

Formula:
  step_timeout = min(
      agent_p95_latency * 2.0,
      remaining_budget / remaining_phases,
      global_budget * 0.3    # no single step takes >30% of total
  )

Default if no history: 5000ms per step
```

---

### Stage 4: Execution Loop (The Core Runtime)

Iterates through phases, dispatching agents, collecting results,
and managing the data bus between steps.

```python
async def execute_pipeline(phases, instances, user_query, system_context):
    trace = ExecutionTrace(plan_id=generate_id(), started_at=now())
    data_bus = DataBus()
    intermediate_results = []
    errors = []

    # Seed the data bus with initial context
    data_bus.put("user_query", user_query)
    data_bus.put("system_context", system_context)
    data_bus.put("conversation_history", system_context.conversation_history)

    for phase in phases:
        phase_start = now()

        if phase.parallel and len(phase.steps) > 1:
            # --- PARALLEL DISPATCH ---
            results = await parallel_dispatch(
                steps=phase.steps,
                instances=instances,
                data_bus=data_bus,
                max_concurrent=system_context.resource_budget.max_concurrent_agents
            )
        else:
            # --- SERIAL EXECUTION ---
            results = []
            for step in phase.steps:
                result = await execute_step(
                    step=step,
                    instances=instances,
                    data_bus=data_bus
                )
                results.append(result)

        # Process phase results
        for result in results:
            step_trace = record_step(result)
            trace.steps.append(step_trace)

            if result.status == "success":
                # Feed output to data bus for downstream steps
                data_bus.put(result.step_id, result.output)
                intermediate_results.append(IntermediateResult(
                    step_id=result.step_id,
                    agent_id=result.agent_id,
                    result=result.output,
                    passed_to=[]  # populated when consumed
                ))
            else:
                error = handle_step_failure(result, phase, instances, errors)
                errors.append(error)

                # If critical failure in a gating step, abort pipeline
                if is_gating_step(result.step_id) and error.impact == "critical":
                    trace.completed_at = now()
                    return build_error_response(trace, intermediate_results, errors)

        # Budget check after each phase
        elapsed = now() - trace.started_at
        if elapsed > system_context.resource_budget.max_execution_ms:
            # Graceful degradation: skip remaining optional phases
            remaining = phases[phases.index(phase) + 1:]
            skippable = [p for p in remaining if is_optional_phase(p)]
            mandatory = [p for p in remaining if not is_optional_phase(p)]

            # Skip optional, continue mandatory
            for skip_phase in skippable:
                for step in skip_phase.steps:
                    trace.steps.append(StepTrace(
                        step_id=step, status="skipped",
                        error="budget_exceeded"
                    ))
            phases = phases[:phases.index(phase) + 1] + mandatory

    # --- FINAL COMPOSITION ---
    final_output = compose_final_output(data_bus, intermediate_results, trace)

    trace.completed_at = now()
    trace.total_duration_ms = trace.completed_at - trace.started_at
    trace.total_agents_invoked = count_invoked(trace.steps)
    trace.parallel_steps = count_parallel(trace.steps)
    trace.serial_steps = count_serial(trace.steps)

    return ExecutionResult(
        final_output=final_output,
        execution_trace=trace,
        intermediate_results=intermediate_results,
        errors=errors
    )
```

---

### Stage 5: Parallel Dispatch Engine

Runs multiple agents concurrently with concurrency limits and
individual circuit breakers.

```python
async def parallel_dispatch(steps, instances, data_bus, max_concurrent):
    semaphore = Semaphore(max_concurrent)
    results = []

    async def run_with_limit(step):
        async with semaphore:
            return await execute_step(step, instances, data_bus)

    tasks = [run_with_limit(step) for step in steps]
    results = await gather_with_exceptions(*tasks)

    return results
```

**Concurrency rules:**

```
max_concurrent_agents is set by system_context.resource_budget

Default limits by priority_weights.speed_weight:
  speed_weight >= 0.8  →  max_concurrent = 8  (aggressive parallelism)
  speed_weight >= 0.5  →  max_concurrent = 4  (balanced)
  speed_weight <  0.5  →  max_concurrent = 2  (conservative, favor depth)

Hard cap: never exceed 10 concurrent agents (resource ceiling)
```

---

### Stage 6: Single Step Execution

Invokes one agent with circuit breaker protection, retry logic,
and structured input/output.

```python
async def execute_step(step, instances, data_bus):
    agent_id = resolve_agent_id(step)
    instance = instances.get(agent_id)

    if not instance:
        # Step is a thinking mode or engine — handled by their own runtime
        return await execute_module(step, data_bus)

    breaker = instance.config.circuit_breaker

    # Circuit breaker check
    if breaker.is_open():
        return StepResult(
            step_id=step,
            agent_id=agent_id,
            status="failed",
            error="circuit_open",
            output=None
        )

    # Build agent input from data bus
    agent_input = build_agent_input(
        agent_id=agent_id,
        spec=instance.spec,
        data_bus=data_bus,
        reasoning_profile=instance.config.reasoning_profile
    )

    # Execute with retry
    attempt = 0
    max_retries = instance.config.max_retries
    last_error = None

    while attempt <= max_retries:
        try:
            output = await asyncio.wait_for(
                agent_runtime.invoke(instance, agent_input),
                timeout=instance.config.timeout_ms / 1000
            )

            breaker.record_success()
            return StepResult(
                step_id=step,
                agent_id=agent_id,
                status="retried" if attempt > 0 else "success",
                output=output,
                retry_count=attempt,
                duration_ms=elapsed()
            )

        except asyncio.TimeoutError:
            last_error = f"timeout after {instance.config.timeout_ms}ms"
            attempt += 1
            breaker.record_failure()

        except AgentExecutionError as e:
            last_error = str(e)
            attempt += 1
            breaker.record_failure()

            # Exponential backoff between retries
            if attempt <= max_retries:
                await asyncio.sleep(0.1 * (2 ** attempt))

    return StepResult(
        step_id=step,
        agent_id=agent_id,
        status="failed",
        error=last_error,
        retry_count=attempt,
        output=None
    )
```

**Retry policy:**

```
Default:       max_retries = 1, backoff = 100ms × 2^attempt
Critical step: max_retries = 2, backoff = 200ms × 2^attempt
Optional step: max_retries = 0 (fail fast, skip)

Circuit breaker per agent:
  failure_threshold = 3  (open after 3 consecutive failures)
  recovery_timeout  = 30s (half-open after 30s)
  half_open_tests   = 1  (test with 1 request before closing)
```

---

### Stage 7: Data Bus (Inter-Step Communication)

Thread-safe key-value store that holds intermediate results.
Each step reads its inputs from the bus and writes its outputs back.

```python
class DataBus:
    """Holds intermediate results flowing between pipeline steps."""

    def __init__(self):
        self._store = {}
        self._consumers = {}  # track which steps consumed which keys

    def put(self, key, value):
        self._store[key] = value

    def get(self, key, default=None):
        return self._store.get(key, default)

    def get_for_agent(self, agent_id, spec):
        """Pull all inputs this agent needs based on its declared dependencies."""
        inputs = {}
        for dep in spec.dependencies:
            if dep in self._store:
                inputs[dep] = self._store[dep]
                self._record_consumer(dep, agent_id)
        # Always include base context
        inputs["user_query"] = self._store.get("user_query")
        inputs["conversation_history"] = self._store.get("conversation_history")
        return inputs

    def _record_consumer(self, key, consumer_id):
        if key not in self._consumers:
            self._consumers[key] = []
        self._consumers[key].append(consumer_id)

    def get_flow_map(self):
        """Returns data flow graph for execution trace."""
        return self._consumers
```

---

### Stage 8: Failure Handling

Classifies failures and selects recovery strategy based on step
criticality and remaining budget.

```python
def handle_step_failure(result, phase, instances, existing_errors):
    error_type = classify_error(result.error)
    step_criticality = get_step_criticality(result.step_id)

    if step_criticality == "gating":
        # Gating steps (publish_gate, validation) cannot be skipped
        return ExecutionError(
            step_id=result.step_id,
            agent_id=result.agent_id,
            error_type=error_type,
            message=result.error,
            recovery_action="escalated",
            impact="critical"
        )

    elif step_criticality == "required":
        # Try fallback agent if available
        fallback = get_fallback_agent(result.agent_id)
        if fallback:
            return ExecutionError(
                step_id=result.step_id,
                agent_id=result.agent_id,
                error_type=error_type,
                message=result.error,
                recovery_action="fallback_used",
                impact="degraded"
            )
        else:
            return ExecutionError(
                step_id=result.step_id,
                agent_id=result.agent_id,
                error_type=error_type,
                message=result.error,
                recovery_action="escalated",
                impact="critical"
            )

    else:
        # Optional step — skip and continue
        return ExecutionError(
            step_id=result.step_id,
            agent_id=result.agent_id,
            error_type=error_type,
            message=result.error,
            recovery_action="skipped",
            impact="none"
        )
```

**Step criticality classification:**

```
GATING (pipeline halts if failed):
  - publish_gate
  - validation (credibility_guard)

REQUIRED (fallback attempted, then escalate):
  - query_analysis
  - signal_weighting
  - narrative_orchestrator
  - all thinking modes
  - all engines

OPTIONAL (skip on failure, pipeline continues):
  - persona_targeting
  - output format agents (tweet_thread, video_script, etc.)
  - cross_platform_distribution
  - monetization
  - feedback_loop
```

---

### Stage 9: Final Output Composition

Assembles the final deliverable from all intermediate results,
respecting the reasoning_profile for format and tone.

```python
def compose_final_output(data_bus, intermediate_results, trace):
    # Collect the outputs that matter for the final response
    narrative_output = data_bus.get("narrative_orchestrator")
    format_outputs = collect_format_outputs(data_bus)
        # tweet_thread, longform, carousel, video_script, etc.
    validation_result = data_bus.get("validation")
    distribution_plan = data_bus.get("cross_platform_distribution")

    # If narrative_orchestrator produced output, that's primary
    if narrative_output:
        primary = narrative_output
    else:
        # Fallback: synthesize from available intermediate results
        primary = synthesize_from_intermediates(intermediate_results)

    final = FinalOutput(
        content=primary,
        formatted_versions=format_outputs,
        validation_status=validation_result,
        distribution=distribution_plan,
        metadata={
            "plan_id": trace.plan_id,
            "agents_used": trace.total_agents_invoked,
            "duration_ms": trace.total_duration_ms,
            "error_count": len([s for s in trace.steps if s.status == "failed"]),
            "degraded": any(
                e.impact == "degraded"
                for e in trace.steps if hasattr(e, "impact")
            )
        }
    )

    return final
```

---

### Stage 10: Execution Trace Emission

After every pipeline run, emit the full trace to `observability_agent`
and `feedback_loop_agent`.

```python
def emit_trace(trace, intermediate_results, errors):
    # Structured trace for observability
    observability_agent.ingest({
        "type": "pipeline_execution",
        "plan_id": trace.plan_id,
        "duration_ms": trace.total_duration_ms,
        "agents_invoked": trace.total_agents_invoked,
        "parallel_ratio": trace.parallel_steps / max(trace.serial_steps, 1),
        "error_rate": len(errors) / max(len(trace.steps), 1),
        "steps": trace.steps,
        "errors": errors,
        "timestamp": trace.completed_at
    })

    # Feedback for learning loop
    feedback_loop_agent.record({
        "plan_id": trace.plan_id,
        "pipeline_success": len(errors) == 0,
        "slowest_step": max(trace.steps, key=lambda s: s.duration_ms),
        "failed_steps": [s for s in trace.steps if s.status == "failed"],
        "total_duration_ms": trace.total_duration_ms
    })

    # Memory write for cross-session learning
    episodic_memory.store({
        "event": "pipeline_execution",
        "plan_id": trace.plan_id,
        "query_hash": hash(trace.user_query),
        "agents_used": [s.agent_id for s in trace.steps],
        "duration_ms": trace.total_duration_ms,
        "success": len(errors) == 0
    })
```

---

## Constraints

- Plan validation (Stage 1) must complete before any agent is invoked
- Gating steps CANNOT be skipped — pipeline halts on gating failure
- No single step may consume more than 30% of the global time budget
- Circuit breakers are shared across pipeline runs (state persists)
- Data bus is scoped to a single pipeline execution (no cross-run leakage)
- All execution traces are immutable after emission — append-only
- Parallel dispatch respects `max_concurrent_agents` hard cap (default 4, max 10)
- Retry backoff is exponential: 100ms × 2^attempt (max 3.2s between retries)

## Failure Modes

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Agent not in registry | Plan validation Stage 1 | Reject plan, return to swarm controller |
| Circular dependency | Cycle detection in Phase builder | Force sequential ordering |
| Step timeout | `asyncio.wait_for` expiration | Retry per policy, then skip/escalate |
| Circuit open | Breaker state check pre-invoke | Skip agent, use fallback or degrade |
| Budget exhausted | Elapsed > max_execution_ms | Skip optional phases, run mandatory only |
| All agents in phase fail | Phase result collection | Escalate with partial results |
| Data bus key missing | `get_for_agent` returns None | Use default/empty input, log warning |

## Memory Hooks

- **READS**: agent_registry (specs, models, dependencies), episodic_memory (historical p95 latencies, past pipeline outcomes)
- **WRITES**: episodic_memory (execution traces, step durations), observability_agent (structured telemetry), feedback_loop_agent (outcome data)

## Self-Improvement Hook

- **Metric tracked**: per-agent p95 latency, per-pipeline success rate, timeout frequency, circuit breaker trip rate
- **Adjustment mechanism**: timeout budgets auto-calibrated from rolling p95; circuit breaker thresholds tuned by observability_agent
- **Feedback source**: episodic_memory (pipeline_execution events), observability_agent (aggregated metrics)

---

## Python Implementation (Drop-In)

Production implementation: [`capability_router.py`](../../capability_router.py)

Wires directly into:
- [`agent_runner.py`](../../agent_runner.py) — `AgentRunner.run()` for single agent invocation
- [`layer_3_agents/registry.py`](../registry.py) — `AgentRegistry` for agent lookup + validation
- [`layer_3_agents/event_bus.py`](../event_bus.py) — `EventBus` for lifecycle events

### System Wiring Diagram

```
USER QUERY
   ↓
adaptive_swarm_controller         → produces execution_plan
   ↓
capability_router.py              → CapabilityRouter.execute(plan, query)
   ↓
agent_runner.py                   → AgentRunner.run(agent_id, input)
   ↓
layer_3_agents/registry.py        → AgentRegistry.get(agent_id) → AgentSpec
   ↓
LLM provider (claude/gpt/ollama)  → model inference
   ↓
RunResult → DataBus → next step
   ↓
ExecutionResult (final_output + trace + intermediates + errors)
```

### Usage

```python
from capability_router import CapabilityRouter
from agent_runner import AgentRunner

runner = AgentRunner(provider="ollama")
router = CapabilityRouter(runner, max_retries=1, max_concurrent=4)

plan = {
    "selected_thinking_modes": ["critical_reasoning"],
    "selected_engines": ["narrative_engine"],
    "selected_agents": [
        "signal_weighting_agent",
        "narrative_orchestrator_agent",
        "tweet_thread_agent",
    ],
    "pipeline_sequence": [
        "critical_reasoning",
        "narrative_engine",
        "signal_weighting_agent",
        "narrative_orchestrator_agent",
        "tweet_thread_agent",
    ],
    "priority_weights": {
        "reasoning_weight": 0.8,
        "safety_weight": 0.7,
        "creativity_weight": 0.5,
        "speed_weight": 0.4,
    },
}

result = router.execute(plan, query="Analyze UK election coverage")

print(result.final_output)
print(result.trace.to_dict())
print(result.ok)  # True if no critical errors
```

### CLI

```bash
py -3.11 capability_router.py --plan plan.json --query "..." --provider ollama
py -3.11 capability_router.py --plan plan.json --query "..." --provider claude --dry-run
py -3.11 capability_router.py --plan plan.json --query "..." --json
```
