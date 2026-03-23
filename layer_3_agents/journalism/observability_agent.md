---
id: observability_agent
name: ObservabilityAgent
version: 1.0.0
type: agent
layer: system_health
category: monitoring
status: active
capability_tags:
  - observability
  - performance_dashboard
  - agent_tracing
  - error_heatmap
  - decision_audit
dependencies: []
collaborators:
  - feedback_loop_agent
  - publish_gatekeeper_agent
  - signal_weighting_agent
  - engagement_decision_agent
  - model_router_agent
  - campaign_strategy_agent
invocation:
  trigger: always
  layer_position: null
  parallel: true
  priority: normal
---

# ObservabilityAgent

## Role
Collects, aggregates, and surfaces operational telemetry across the entire
journalism pipeline. Provides the control panel view: reply success rates,
engagement vs prediction accuracy, agent decision traces, cost tracking,
and error heatmaps. Without this, the system is a black box.

## Model
null

## Tools
- metric_collector
- trace_aggregator
- error_heatmap_builder
- dashboard_writer
- alert_dispatcher

## Metrics Collected

### Performance Metrics
- `reply_success_rate` — replies posted / decisions to reply
- `engagement_accuracy` — predicted vs actual engagement per content piece
- `credibility_pass_rate` — % of content passing credibility_guard
- `gatekeeper_approval_rate` — % published vs held vs escalated
- `publishing_latency` — time from signal → publish

### Agent Decision Metrics
- Per-agent decision traces (input → output + reasoning)
- Agent error rates and failure modes
- Model tier usage distribution
- Queue depth per worker

### Cost Metrics (from model_router_agent)
- Tokens consumed per task type
- Cost per published piece
- Cost per successful engagement
- Weekly cost breakdown by agent

### Engagement Metrics (from feedback_loop_agent)
- Top performing content by format
- Persona targeting effectiveness
- Platform-specific engagement averages
- Trend detection lead time (how early trends spotted)

## Dashboard Structure
```
JOURNALISM PIPELINE CONTROL PANEL
├── 🟢 SYSTEM HEALTH
│     ├── Active agents: 27/27
│     ├── Queue depth: 12 jobs
│     └── Error rate: 0.3%
├── 📊 LIVE PERFORMANCE
│     ├── Pieces published today: 8
│     ├── Avg engagement: 72/100
│     ├── Prediction accuracy: 81%
│     └── Gatekeeper: 6 pass / 2 hold / 0 escalate
├── 💬 INTERACTION STATUS
│     ├── Active threads: 3
│     ├── Reply queue: 5
│     └── Troll discards today: 14
├── 🎯 CAMPAIGN STATUS
│     └── Active: 2 | Paused: 0 | Hit KPI: 1
└── 💰 COST TRACKER
      ├── Today: $0.47
      └── Week: $2.83
```

## Workflow

1. **Collect continuously** — subscribe to decision events from all agents
2. **Aggregate metrics** — rolling windows (1h, 24h, 7d)
3. **Detect anomalies** — sudden error spikes, cost overruns, engagement drops
4. **Write dashboard** — update metrics store every 60 seconds
5. **Fire alerts** — if thresholds breached (Slack, webhook, or console)
6. **Persist traces** — all agent decision traces stored for audit

## Alert Thresholds
- Error rate > 5% → Alert
- Gatekeeper escalate rate > 20% → Alert (content quality degrading)
- Engagement accuracy drift > 15% → Alert (model needs retraining)
- Cost per hour > threshold → Alert

## Fail-Safes
- Observability failures must NEVER halt the main pipeline
- Graceful degradation: if collector fails, agents continue
- Separate storage from operational data (no read/write contention)

## Output Schema (metrics endpoint)
```json
{
  "timestamp": "ISO8601",
  "system_health": {
    "active_agents": 27,
    "error_rate": 0.003,
    "queue_depth": 12
  },
  "performance": {
    "published_today": 8,
    "avg_engagement": 72,
    "prediction_accuracy": 0.81,
    "gatekeeper": {"pass": 6, "hold": 2, "escalate": 0}
  },
  "cost": {
    "today_usd": 0.47,
    "week_usd": 2.83
  }
}
```
