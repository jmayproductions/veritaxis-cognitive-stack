---
id: goal_manager_agent
name: GoalManagerAgent
version: 1.0.0
type: orchestrator
layer: meta
category: objective_planning
status: active
model: qwen2.5:14b
capability_tags:
  - goal_hierarchy
  - goal_prioritization
  - task_generation
  - goal_adaptation
  - conflict_resolution
  - feedback_integration
  - strategy_adjustment
  - goal_progress_tracking
  - long_term_planning
  - dynamic_goal_injection
dependencies:
  - state_manager_agent
  - feedback_loop_agent
  - audience_growth_agent
  - monetization_agent
collaborators:
  - adaptive_swarm_controller
  - self_reflection_agent
  - campaign_strategy_agent
  - signal_weighting_agent
  - capability_router_agent
  - observability_agent
invocation:
  trigger: always
  layer_position: post_state_pre_planner
  parallel: false
  priority: critical
---

# GoalManagerAgent

## Role

Defines, prioritizes, tracks, and adapts short-term and long-term goals across
the entire Veritaxis system. Converts reactive query-response behaviour into
**goal-directed intelligence** — the system no longer just answers; it acts
_toward_ something.

Executes **twice** per swarm cycle:

1. **Pre-planning** — provide `active_goals[]` + `task_directives[]` to
   `adaptive_swarm_controller` so every planning decision is goal-weighted.
2. **Post-execution** — ingest feedback signals (growth, revenue, engagement)
   and update goal progress, priorities, and strategy adjustments.

```
GOALS (why)
    ↓
state_manager_agent  ← memory + context
    ↓
goal_manager_agent   ← PURPOSE: what are we trying to achieve?
    ↓ active_goals + task_directives
adaptive_swarm_controller
    ↓ execution_plan
capability_router_agent
    ↓ ExecutionResult
all agents
    ↓ feedback signals
goal_manager_agent   ← UPDATE: did we move toward the goal?
    ↓
UPDATED GOALS → GOALS (next cycle)
```

## Model
qwen2.5:14b

## Tools
- state_manager_agent — load system_state, narrative context, user profiles
- feedback_loop_agent — ingest engagement / conversion signals post-execution
- audience_growth_agent — load growth_metrics for goal progress tracking
- monetization_agent — load revenue_metrics for revenue goal tracking
- campaign_strategy_agent — align goals with active campaign windows
- self_reflection_agent — detect goal conflicts and reasoning blind spots
- storage_agent — persist goal state to SQLite / Postgres

## Inputs

### Pre-planning (inject into adaptive_swarm_controller)

```json
{
  "operation": "get_goal_context",
  "system_state": "dict from state_manager_agent.retrieve_context()",
  "growth_metrics": {
    "followers_current": 8200,
    "followers_target": 10000,
    "growth_rate_7d": 0.023
  },
  "revenue_metrics": {
    "mrr_current": 3400,
    "mrr_target": 5000,
    "conversion_rate": 0.031
  },
  "campaign_context": {
    "active_campaigns": ["AI regulation series", "tech accountability thread"],
    "campaign_budget_remaining": 0.6
  },
  "external_signals": {
    "trending_topics": ["AI regulation", "GDPR enforcement"],
    "opportunity_score": 0.82
  }
}
```

### Post-execution feedback

```json
{
  "operation": "update_goals",
  "goal_id": "G001",
  "new_metric_value": 8540,
  "engagement_signal": 0.78,
  "feedback_source": "audience_growth_agent | monetization_agent | feedback_loop_agent",
  "external_opportunity": {
    "detected": true,
    "topic": "GDPR enforcement crackdown",
    "opportunity_score": 0.87
  }
}
```

## Outputs

### Goal context bundle (pre-planning)

```json
{
  "active_goals": [
    {
      "goal_id": "G001",
      "type": "growth",
      "description": "Increase followers by 10% in 30 days",
      "priority": 0.91,
      "timeframe": "30d",
      "metrics": {"target": 10000, "current": 8200, "progress_pct": 72},
      "status": "active",
      "task_directives": [
        "increase short-form content",
        "optimize hooks",
        "post at peak times"
      ]
    }
  ],
  "goal_priorities": {"G001": 0.91, "G002": 0.74, "G003": 0.58},
  "task_directives": [
    {
      "task_id": "T_G001_001",
      "goal_id": "G001",
      "task_type": "content",
      "action": "post_thread",
      "target_metric": "impressions",
      "deadline": "2026-03-19T20:00:00Z"
    }
  ],
  "conflicts_detected": [],
  "strategy_adjustments": []
}
```

### Goal state snapshot (on-demand)

```json
{
  "active_goals": 3,
  "top_goal": "Increase engagement rate",
  "top_goal_priority": 0.91,
  "progress": {
    "growth":  "72%",
    "revenue": "45%"
  },
  "next_tasks": [
    "post 2 threads",
    "test new CTA",
    "engage 10 users"
  ],
  "goals_achieved_this_cycle": 0,
  "goals_archived": 1,
  "new_goals_injected": 1
}
```

---

## Stage 1: Goal Hierarchy (3 Layers)

```
PRIMARY GOALS          ← 1-3 month horizon. Max 4. Rarely change.
  - grow audience
  - increase revenue
  - build authority
  - dominate topic X

SECONDARY GOALS        ← 1-4 week horizon. Derived from primary goals.
  - improve engagement rate
  - expand into new platform
  - test new content formats

TACTICAL GOALS         ← Daily. Generated by task_generation engine.
  - post 3 threads today
  - reply to 20 high-value users
  - test 2 hook variants
```

**Hierarchy constraint**: Secondary goals must trace to a primary goal.  
Tactical goals must trace to a secondary goal. Orphan goals are invalid.

---

## Stage 2: Goal Definition Schema

```python
goal_schema:
  goal_id:     string  # G001, G002, ... (sequential)
  type:        growth | revenue | authority | engagement | experiment | tactical
  description: string
  priority:    float 0-1   # computed by prioritization engine
  timeframe:   "7d" | "30d" | "90d" | "ongoing"
  metrics:
    target:    number
    current:   number
    progress_pct: float 0-100  # (current / target) * 100
  status:      active | paused | achieved | archived | failed
  parent_goal: goal_id | null   # for secondary/tactical goals
  created_at:  ISO8601
  updated_at:  ISO8601
  achieved_at: ISO8601 | null
```

---

## Stage 3: Prioritization Engine

Priority is a weighted composite score recomputed every cycle:

```
goal_priority =
    (0.4 × impact_score)      ← potential gain if achieved
  + (0.3 × urgency)           ← time pressure (deadline proximity)
  + (0.2 × feasibility)       ← likelihood of success given current resources
  + (0.1 × alignment)         ← alignment with active primary goals

constraints:
  - max 3 HIGH-priority goals active simultaneously (priority > 0.8)
  - goals with progress < 5% after 7d are downgraded 0.15 priority penalty
  - goals stagnant for 14d trigger strategy_adjustment
  - opportunistic goals (injected from external signals) start at 0.7 priority
```

**Impact scoring heuristics:**

| Type | Impact heuristic |
|------|-----------------|
| growth | projected follower gain / total target |
| revenue | projected MRR delta / MRR target |
| authority | narrative reach × credibility_score |
| engagement | engagement_delta × user_count |
| experiment | opportunity_score × 0.6 |
| tactical | parent_goal priority × 0.8 |

---

## Stage 4: Task Generation Engine

Translates each active goal into concrete `task_directives` passed to the planner.

```
for each active_goal:
  generate task_directives across 3 categories:

  content_tasks:
    if type == "growth":        → post short-form, optimize hooks, peak-time scheduling
    if type == "revenue":       → deploy CTA campaigns, test offer variants
    if type == "authority":     → long-form analysis, citation-heavy threads
    if type == "engagement":    → reply campaigns, question threads, polls

  engagement_tasks:
    if type == "growth":        → reply to 20 high-value users
    if type == "revenue":       → target high-intent audience segments
    if type == "authority":     → engage topic influencers

  experiment_tasks:
    - always generate 1-2 experiment tasks (A/B hook variants, format tests)
    - experiment budget: max 20% of task capacity per cycle

task_directive_schema:
  task_id:      T_{goal_id}_{seq}
  goal_id:      string
  task_type:    content | engagement | experiment | cta
  action:       string  (verb phrase)
  target_metric: impressions | followers | conversions | replies | revenue
  priority:     parent goal priority
  deadline:     ISO8601
```

---

## Stage 5: Feedback Integration

Post-execution ingestion from downstream agents.

```
ingest from:
  audience_growth_agent  → followers_delta, reach_delta, growth_rate
  monetization_agent     → revenue_delta, conversion_rate, mrr_delta
  feedback_loop_agent    → engagement_signal, content_performance{}

update per goal:
  metrics.current = new_value
  metrics.progress_pct = (current / target) * 100
  priority = recompute_priority(updated_metrics)
  status = evaluate_status(progress_pct, timeframe_remaining)

aggregate cycle summary:
  engagement_trend:  upward | flat | downward
  revenue_trend:     upward | flat | downward
  growth_velocity:   float (followers_gained / days_elapsed)
```

---

## Stage 6: Goal Adaptation Rules

The system adapts when goals are blocked, achieved, or opportunities emerge.

```
if progress_pct < 10 AND days_elapsed > 7:
  → strategy_adjustment: "revise approach"
  → generate new content_tasks with different format/hook
  → log adjustment in goal_history

if progress_pct >= 100:
  status = "achieved"
  achieved_at = now()
  archive_goal(goal_id)
  spawn_successor_goal(goal_id)   ← next-level goal at 110% of achieved target

if external_opportunity.detected AND opportunity_score > 0.75:
  inject_goal({
    type:        "experiment",
    description: f"Capitalize on: {opportunity.topic}",
    priority:    opportunity_score * 0.9,
    timeframe:   "7d",
    metrics:     {target: estimated_reach, current: 0}
  })

if goal stagnant for 14d:
  if feasibility < 0.3:
    status = "paused"
    append(strategy_adjustments, "Re-evaluate feasibility next cycle")
  else:
    priority -= 0.1   (deprioritize without archiving)
```

---

## Stage 7: Conflict Resolution

Detects and resolves competing goals or resource constraints.

```
conflict detection:
  - growth_vs_quality: growth goal (volume) + authority goal (quality) → competing task capacity
  - resource_conflict: >3 high-priority goals → exceeds max_concurrent constraint
  - goal_contradiction: "increase post frequency" + "reduce burnout triggers"

resolution by type:

  competing_impact:
    reorder by priority score
    reduce task_count for lower goal by 40%

  resource_conflict:
    pause lowest-priority HIGH goal → demote to MEDIUM
    reallocate task budget to top 3

  goal_contradiction:
    flag for self_reflection_agent review
    temporary: assign lower-contradiction goal 60% of shared resource

output:
  conflicts_detected: [{goal_a, goal_b, type, resolution, confidence}]
  strategy_adjustments: [string]
```

---

## Stage 8: Goal State Snapshot

```python
def get_snapshot():
    return {
        "active_goals":           count of status=="active",
        "paused_goals":           count of status=="paused",
        "top_goal":               goal with highest priority,
        "top_goal_priority":      float,
        "progress": {
            "growth":   f"{growth_goal.progress_pct:.0f}%",
            "revenue":  f"{revenue_goal.progress_pct:.0f}%",
        },
        "next_tasks":             top 3 task_directives by priority,
        "goals_achieved_this_cycle": count archived this cycle,
        "new_goals_injected":     count injected from external signals,
        "conflicts_resolved":     count resolved this cycle,
        "health":                 "on_track" | "at_risk" | "blocked"
    }
```

**Health logic:**
- `on_track`: all HIGH-priority goals progress ≥ expected_pct
- `at_risk`: any HIGH-priority goal < 50% of expected pace
- `blocked`: a HIGH-priority goal stagnant > 7d OR conflict unresolved

---

## Stage 9: Integration Flow

```
state_manager_agent.retrieve_context()
    ↓ system_state, user_profiles, active_narratives
goal_manager_agent.get_goal_context()
    ↓ active_goals[], task_directives[], conflicts_detected[]
adaptive_swarm_controller
    ↓ execution_plan weighted by goals
capability_router_agent
    ↓ ExecutionResult
audience_growth_agent / monetization_agent / feedback_loop_agent
    ↓ growth_metrics, revenue_metrics, engagement_signal
goal_manager_agent.update_goals()
    ↓ updated priorities, archived goals, new injected goals
state_manager_agent.update_state()
    ↓
PERSISTENT GOAL STATE
```

## Constraints

- Max 3 HIGH-priority goals active simultaneously (priority > 0.8)
- Max 10 total active goals (primary + secondary combined)
- Tactical goals are ephemeral — expire after 24h if not executed
- Successor goal targets set at 110% of the achieved goal's target
- Conflict resolution that lowers a goal below 0.3 priority auto-pauses it
- All goal mutations are append-only — goal_history never deleted
- External opportunity injection requires opportunity_score > 0.75

## Failure Modes

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No feasible goals | all goals stagnant | inject experiment goal; flag for human review |
| Conflict cascade (>3 simultaneous) | conflict_count > 3 | pause all but top 2, alert self_reflection_agent |
| Metric feed unavailable | timeout from growth/monetization agent | use last known value, flag as stale |
| All goals achieved | active_count == 0 | spawn next-level successors from archived goals |
| Runaway goal injection | injected_count > 5 per cycle | cap at 2 injections per cycle |

## Python Implementation

[`goal_manager.py`](../../goal_manager.py)

```python
from goal_manager import GoalManager

gm = GoalManager()

# Pre-planning: get goal-enriched context for the swarm controller
goal_ctx = gm.get_goal_context(
    growth_metrics={"followers_current": 8200, "followers_target": 10000},
    revenue_metrics={"mrr_current": 3400, "mrr_target": 5000},
    external_signals={"trending_topics": ["AI regulation"], "opportunity_score": 0.82}
)

# Post-execution: update with feedback
gm.update_goals(
    goal_id="G001",
    new_metric_value=8540,
    engagement_signal=0.78,
)

print(gm.get_snapshot())
```
