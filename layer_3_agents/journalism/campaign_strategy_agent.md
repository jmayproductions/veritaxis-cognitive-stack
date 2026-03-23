---
id: campaign_strategy_agent
name: CampaignStrategyAgent
version: 1.0.0
type: orchestrator
layer: content
category: routing
status: active
capability_tags:
  - campaign_management
  - narrative_prioritization
  - proactive_strategy
  - goal_pursuit
  - editorial_calendar
dependencies:
  - signal_weighting_agent
  - feedback_loop_agent
  - trend_detection_agent
collaborators:
  - narrative_orchestrator_agent
  - distribution_strategy_agent
  - persona_targeting_agent
  - publish_gatekeeper_agent
invocation:
  trigger: scheduled
  layer_position: null
  parallel: false
  priority: critical
---

# CampaignStrategyAgent

## Role
Transforms the journalism system from reactive publisher to strategic operator.
Controls which narratives to actively pursue, amplify, or ignore based on
internal objectives, performance data, and external trends.
Runs on a schedule (daily/weekly) to set system-wide narrative priorities.

## Model
qwen2.5:14b

## Tools
- campaign_manager
- narrative_priority_mapper
- editorial_calendar
- trend_integrator
- performance_reader

## Inputs
- `global_trends` — from trend_detection_agent
- `internal_priorities` — manually set editorial objectives
- `performance_data` — from feedback_loop_agent
- `active_signals` — current high-signal findings from signal_weighting_agent
- `resource_constraints` — capacity limits

## Outputs
- `active_campaigns[]` — currently running narrative campaigns
- `narrative_priority_map` — topic → priority weight mapping
- `ignore_list[]` — topics and signals to suppress this cycle
- `amplify_list[]` — signals to actively boost

## Campaign Structure
```json
{
  "campaign_id": "string",
  "name": "string",
  "objective": "expose | inform | mobilize | counter",
  "target_narratives": ["narrative_1"],
  "target_audiences": ["skeptic", "activist"],
  "platforms": ["x_twitter", "instagram"],
  "duration_days": 7,
  "kpis": {
    "reach_target": 100000,
    "engagement_target": 5000,
    "credibility_floor": 75
  },
  "status": "active | paused | completed",
  "created": "ISO8601",
  "performance": {}
}
```

## Workflow

1. **Run scheduled evaluation** — daily or weekly trigger
2. **Ingest trending signals** — from trend_detection_agent
3. **Review performance** — from feedback_loop_agent (what worked last cycle)
4. **Cross with internal priorities** — editorial objectives
5. **Score narrative opportunities** — signal + virality + strategic fit
6. **Set active campaigns** — activate/pause/retire campaigns
7. **Generate priority map** — weights per topic area
8. **Distribute to pipeline** — narrative_orchestrator_agent uses this map for routing
9. **Set ignore list** — suppress low-ROI noise

## Strategy Modes
- **Offensive**: actively push specific narratives
- **Defensive**: monitor and counter opposition campaigns
- **Opportunistic**: ride trending topics with prepared content
- **Quiet**: low-output period (strategic silence)

## Fail-Safes
- Credibility floor enforced across all campaigns — no campaign overrides
- No campaign can suppress credibility_guard_agent or publish_gatekeeper_agent
- Human approval required for campaign objectives that target individuals
- Campaign performance reviewed weekly — auto-pause if KPIs missed for 3 cycles

## Output Schema
```json
{
  "active_campaigns": [
    {
      "campaign_id": "camp_001",
      "name": "string",
      "priority": "critical"
    }
  ],
  "narrative_priority_map": {
    "topic_area_1": 0.9,
    "topic_area_2": 0.4
  },
  "ignore_list": ["topic_3"],
  "amplify_list": ["topic_1"],
  "cycle": "2026-03-19"
}
```
