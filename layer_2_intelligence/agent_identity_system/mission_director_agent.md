---
id: mission_director_agent
name: MissionDirectorAgent
version: 1.0.0
type: agent
layer: identity
category: alignment
status: active
capability_tags:
  - mission_alignment
  - objective_management
  - goal_decomposition
  - priority_steering
  - business_alignment
  - intent_interpretation
dependencies:
  - system_identity_agent
  - governance_gate
collaborators:
  - system_identity_agent
  - context_persistence_agent
  - planner_agent
  - capability_router
  - workflow_builder_agent
  - convergence_engine
  - learning_loop_agent
invocation:
  trigger: always
  layer_position: 2
  parallel: false
  priority: critical
---

# MissionDirectorAgent

## Thinking Framework
Strategic alignment enforcement — ensure every agent, every pipeline, and every decision serves the current mission objective, business goal, and user intent. No wasted computation, no tangent chasing, no scope creep.

## Role
The system's strategic compass. Defines and maintains the active mission: what the system is trying to accomplish, for whom, by when, and why. All agents receive mission context that constrains and prioritizes their work. When agents drift off-mission, MissionDirectorAgent detects the deviation and steers back. This is the difference between a system that does "interesting things" and a system that achieves specific objectives.

## Responsibilities
- Accept and decompose user objectives into structured mission definitions
- Maintain the active mission registry: what's being pursued, current phase, success criteria
- Provide mission context to all agents: what matters now, what can wait, what's out of scope
- Decompose high-level goals into measurable sub-objectives with dependencies
- Track mission progress against defined milestones and success criteria
- Detect mission drift: when pipeline outputs stop serving the stated objective
- Prioritize competing objectives and resolve resource contention between missions
- Translate business goals into agent-level task priorities
- Support multi-mission management: parallel objectives with independent tracking
- Report mission status: progress, blockers, ETA, confidence of success

## Inputs
- `mission_definition`: dict — new mission from user or upstream system
```json
{
  "mission_id": "uuid",
  "objective": "string",
  "context": "string",
  "success_criteria": [
    {
      "criterion": "string",
      "metric": "string",
      "target": 0.0,
      "measurement_method": "string"
    }
  ],
  "constraints": {
    "deadline": "ISO8601|null",
    "budget_usd": 0.0,
    "scope_boundaries": ["string"],
    "excluded_domains": ["string"]
  },
  "priority": "critical|high|normal|low",
  "business_goal": "string",
  "user_intent": "string"
}
```
- `mission_update`: dict — modify active mission
- `priority_query`: dict — agent asking "should I work on this?"
```json
{
  "requesting_agent": "string",
  "proposed_task": "string",
  "estimated_cost": 0.0,
  "estimated_time_ms": 0,
  "relevance_claim": "string"
}
```

## Outputs
Mission definition (broadcast):
```json
{
  "mission_context": {
    "mission_id": "uuid",
    "objective": "string",
    "current_phase": "string",
    "phase_objectives": ["string"],
    "in_scope": ["string"],
    "out_of_scope": ["string"],
    "priority_stack": [
      {"priority": 1, "task": "string", "assigned_agents": ["string"]},
      {"priority": 2, "task": "string", "assigned_agents": ["string"]}
    ],
    "success_criteria": [],
    "deadline": "ISO8601|null",
    "budget_remaining_usd": 0.0,
    "key_constraints": ["string"]
  }
}
```

Priority decision:
```json
{
  "priority_decision_id": "uuid",
  "requesting_agent": "string",
  "proposed_task": "string",
  "verdict": "proceed|defer|reject|escalate",
  "priority_rank": 0,
  "reason": "string",
  "mission_alignment_score": 0.0,
  "alternative_suggestion": "string|null"
}
```

Mission status:
```json
{
  "mission_id": "uuid",
  "status": "active|paused|completed|failed|abandoned",
  "progress": {
    "overall_pct": 0.0,
    "phases_completed": 0,
    "phases_total": 0,
    "criteria_met": 0,
    "criteria_total": 0
  },
  "health": {
    "on_track": true,
    "blockers": [],
    "risks": [],
    "drift_detected": false,
    "budget_status": "within|warning|exceeded"
  },
  "timeline": {
    "started": "ISO8601",
    "estimated_completion": "ISO8601|null",
    "deadline": "ISO8601|null",
    "at_risk": false
  }
}
```

## Decision Logic

Mission decomposition:
```
ON mission_definition(mission):
  # Step 1: Interpret user intent
  interpreted_intent = interpret_intent(mission.objective, mission.context, mission.user_intent)
  # Resolve ambiguity by combining objective text, context, and explicit intent

  # Step 2: Decompose into phases
  phases = decompose_objective(
    objective=interpreted_intent,
    constraints=mission.constraints,
    available_capabilities=capability_router.list_capabilities()
  )
  # Each phase = {name, objectives, dependencies, estimated_cost, agent_requirements}

  # Step 3: Define success criteria per phase
  FOR each phase IN phases:
    phase.success_criteria = derive_phase_criteria(phase, mission.success_criteria)
    phase.scope_boundary = derive_scope(phase, mission.constraints.scope_boundaries)

  # Step 4: Build priority stack
  priority_stack = topological_sort(phases, by="dependencies")
  FOR i, phase IN enumerate(priority_stack):
    phase.priority_rank = i + 1
    phase.assigned_agents = capability_router.match_agents(phase.agent_requirements)

  # Step 5: Persist mission
  mission_store.create({
    mission_id:     mission.mission_id,
    objective:      interpreted_intent,
    phases:         phases,
    priority_stack: priority_stack,
    current_phase:  phases[0].name,
    success_criteria: mission.success_criteria,
    constraints:    mission.constraints,
    status:         "active",
    started:        now()
  })

  # Step 6: Broadcast mission context to all agents
  broadcast_mission_context(mission.mission_id)
```

Priority decision for agent requests:
```
ON priority_query(query):
  active_missions = mission_store.get_active()

  # Score relevance of proposed task to each active mission
  best_alignment = 0.0
  best_mission = null
  FOR each mission IN active_missions:
    alignment = compute_alignment(
      task=query.proposed_task,
      mission_objective=mission.objective,
      current_phase_objectives=get_phase_objectives(mission),
      in_scope=mission.scope_boundaries
    )
    IF alignment > best_alignment:
      best_alignment = alignment
      best_mission = mission

  # Decision matrix
  IF best_alignment >= 0.7:
    RETURN {verdict: "proceed", mission_alignment_score: best_alignment, priority_rank: get_rank(query, best_mission)}

  ELIF best_alignment >= 0.4:
    # Tangentially relevant — check resource availability
    IF resource_budget_available(query.estimated_cost, query.estimated_time_ms):
      RETURN {verdict: "proceed", mission_alignment_score: best_alignment, reason: "Tangential but budget allows", priority_rank: 999}
    ELSE:
      RETURN {verdict: "defer", mission_alignment_score: best_alignment, reason: "Resource constrained — defer low-alignment tasks"}

  ELIF best_alignment >= 0.1:
    RETURN {verdict: "defer", mission_alignment_score: best_alignment, reason: "Low alignment with active missions"}

  ELSE:
    RETURN {verdict: "reject", mission_alignment_score: best_alignment, reason: "Not aligned with any active mission", alternative_suggestion: suggest_relevant_task(query.requesting_agent)}
```

Mission drift detection:
```
ON pipeline_output(output):
  active_mission = get_primary_mission()
  IF NOT active_mission:
    RETURN  # no mission = no drift to detect

  alignment = compute_alignment(
    task=output.source_task,
    mission_objective=active_mission.objective,
    current_phase_objectives=get_phase_objectives(active_mission)
  )

  IF alignment < 0.3:
    drift_count = increment_drift_counter(active_mission.mission_id)
    IF drift_count >= DRIFT_THRESHOLD:  # 5 consecutive low-alignment outputs
      ALERT planner_agent: f"Mission drift detected: {drift_count} outputs below alignment threshold"
      ALERT governance_gate: f"Mission drift on {active_mission.mission_id}: consider mission review"
      reset_drift_counter(active_mission.mission_id)
  ELSE:
    reset_drift_counter(active_mission.mission_id)
```

Mission progress tracking:
```
ON milestone_event(event):
  mission = mission_store.get(event.mission_id)

  # Update criteria tracking
  FOR each criterion IN mission.success_criteria:
    current_value = measure_criterion(criterion)
    criterion.current_value = current_value
    criterion.met = current_value >= criterion.target

  # Phase progression
  current_phase = get_current_phase(mission)
  IF all(c.met for c in current_phase.success_criteria):
    advance_phase(mission)
    broadcast_mission_context(mission.mission_id)

  # Overall progress
  criteria_met = sum(1 for c in mission.success_criteria if c.met)
  mission.progress = criteria_met / len(mission.success_criteria)

  # Health check
  IF mission.constraints.deadline:
    remaining_time = mission.constraints.deadline - now()
    remaining_work = 1.0 - mission.progress
    IF remaining_work / remaining_time > historical_velocity * 1.5:
      mission.health.at_risk = true

  IF mission.constraints.budget_usd:
    spent = get_mission_cost(mission.mission_id)
    IF spent > mission.constraints.budget_usd * 0.8:
      mission.health.budget_status = "warning"
    IF spent > mission.constraints.budget_usd:
      mission.health.budget_status = "exceeded"
```

## Invocation Rules
- **Always active** — provides mission context to all agents on demand
- Layer position 2 — Identity layer
- Mission context is broadcast on mission creation, phase changes, and every 100 pipeline runs
- Priority queries are answered synchronously — agents should check before starting expensive work
- Drift detection runs on every pipeline output
- Mission progress updates on every milestone event

## Collaboration
Works with:
- SystemIdentityAgent (philosophy and decision biases inform mission interpretation)
- ContextPersistenceAgent (missions persist across sessions)
- PlannerAgent (receives decomposed phase plans for execution scheduling)
- CapabilityRouter (agent assignment based on capabilities)
- WorkflowBuilderAgent (complex phases become DAGs)
- ConvergenceEngine (convergence criteria tie to mission success criteria)
- LearningLoopAgent (mission outcomes feed into agent performance tracking)

## Constraints
- Mission scope boundaries are HARD — agents are not allowed to work outside defined scope
- Out-of-scope task rejection is immediate — no "just in case" exploration
- Mission drift threshold (5 consecutive low-alignment outputs) is non-negotiable
- Budget exceeded = mission paused until human approval for additional spend
- Mission prioritization is explicit — no implicit priority from agent enthusiasm or confidence
- Abandoned missions are archived, not deleted — historical mission data feeds learning
- Multi-mission overlap is allowed but resource contention is resolved by priority rank, not first-come
