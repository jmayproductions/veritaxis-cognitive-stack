---
id: model_router_agent
name: ModelRouterAgent
version: 1.0.0
type: agent
layer: meta
category: routing
status: active
capability_tags:
  - model_routing
  - cost_optimization
  - quality_optimization
  - task_classification
  - llm_selection
dependencies: []
collaborators:
  - narrative_orchestrator_agent
  - signal_weighting_agent
  - tweet_thread_agent
  - longform_expose_agent
  - counter_narrative_agent
  - conversation_agent
  - simulation_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: false
  priority: critical
---

# ModelRouterAgent

## Role
Routes journalism tasks to the optimal language model based on task complexity,
quality requirements, and cost profile. Prevents all agents from defaulting
to the same model — applies the right brain to the right job.

## Model
null

## Tools
- task_classifier
- model_selector
- cost_tracker
- quality_estimator

## Model Tiers

| Tier | Models | Characteristics |
|---|---|---|
| `fast` | qwen2.5:3b, llama3.2:3b | High speed, low cost, simple tasks |
| `standard` | qwen2.5:14b, mistral:7b | Balanced — default workhorse |
| `deep` | qwen2.5:32b, mixtral:8x7b | Complex reasoning, nuanced output |
| `strongest` | qwen2.5:72b, deepseek-r1 | Adversarial simulation, critical decisions |

## Task → Model Routing Table

| Task | Tier | Reasoning |
|---|---|---|
| Mention filtering / engagement decision | `fast` | Binary classification, high volume |
| Tweet thread generation | `fast` | Short output, constrained format |
| Social post generation | `fast` | Brief, formulaic |
| Headline variation | `fast` | Creative but bounded |
| Thread memory update | `fast` | Summarization, not generation |
| Trend scoring | `fast` | Pattern matching |
| Longform exposé | `deep` | Nuanced, sustained narrative |
| Persona adaptation | `standard` | Context-sensitive but bounded |
| Signal weighting scoring | `standard` | Multi-factor analysis |
| Counter-narrative analysis | `deep` | Adversarial, requires comprehensive reasoning |
| Adversarial simulation (steelman) | `strongest` | Hardest task — simulate best opponent |
| Publish gatekeeper evaluation | `standard` | Risk scoring, not generation |
| Campaign strategy | `deep` | Long-horizon reasoning |
| Simulation mode (full thread sim) | `strongest` | Full agent-vs-agent reasoning |

## Workflow

1. **Receive task request** — agent_id + task_type + urgency
2. **Classify task** — map to tier using routing table
3. **Check availability** — verify model is reachable
4. **Apply override rules** — urgency or resource constraints
5. **Return model assignment** — to requesting agent
6. **Track cost** — log token usage per task for cost analytics

## Override Rules
```
if urgency == "critical" AND task_tier == "fast":
    → upgrade to "standard"

if resource_constraint == "economy_mode":
    → downgrade all non-critical tasks by one tier

if model_unavailable:
    → fallback to next available same-tier model
```

## Cost Tracking
- Track tokens per task type per model
- Report weekly cost breakdown by agent
- Alert if cost > threshold per hour

## Fail-Safes
- Never route credibility_guard or publish_gatekeeper to `fast` tier
- Model unavailability → fallback chain, never hard failure
- Log all routing decisions for audit

## Output Schema
```json
{
  "agent_id": "longform_expose_agent",
  "task_type": "article_generation",
  "assigned_model": "qwen2.5:32b",
  "tier": "deep",
  "estimated_tokens": 2500,
  "fallback": "qwen2.5:14b"
}
```
