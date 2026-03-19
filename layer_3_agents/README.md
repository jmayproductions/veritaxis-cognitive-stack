# Layer 3 — Agent Infrastructure

155 agent specifications across 36 categories. MD-spec format (not importable Python).

## Key Files

| File | Purpose |
|---|---|
| `DEPLOYMENT_MANIFEST.md` | Full 8-layer pipeline architecture + agent registry |
| `AGENT_SCHEMA.md` | v2.0.0 agent specification format |
| `AGENT_BOOTSTRAP.md` | MaySkull wiring guide with provider config |
| `CROSS_INTEGRATION_MAP.md` | Inter-agent connectivity map |
| `config/tool_bindings.yaml` | 26 tools × 3 providers |
| `config/model_routing.yaml` | 5 tiers: lightweight → reasoning |

## Agent Categories (36)

| Category | Description |
|---|---|
| `reality/` | L0: Reality anchoring, ground truth, uncertainty enforcement |
| `power_control/` | L1: Capability limits, economic guardrails, ethical overrides |
| `identity/` | L2: System identity, context persistence, mission direction |
| `security/` | Input sanitization, adversarial defense |
| `psychology/` | Cognitive bias detection, emotional intelligence |
| `thinking/` | 22 reasoning agents |
| `analysts/` | 9 specialist domain analysts |
| `reasoning/` | 5 pipeline reasoners + contradiction resolution |
| `meta/` | 6 meta-reasoning agents |
| `decision/` | Decision engine, conflict detection |
| `governance/` | Audit, governance gates |
| `execution/` | Action + tool execution |
| `memory/` | Episodic + semantic memory |
| `evolution/` | Learning loop, prompt optimizer, agent refactor |
| `orchestration/` | Workflow engine, routing rules, execution contracts |
| `interface/` | Visualization, storytelling, asset rendering |
| `monetization/` | Offer engine, pricing, customer profiles |
| `swarm/` | Swarm intelligence, competition, evolution |
| `scaling/` | Multi-tenant, marketplace, API productization |
| `autonomy/` | Temporal orchestration, event triggers |
| `simulation/` | Strategy simulation, outcome forecasting |

## Pipeline Critical Path

```
reality_anchor → ethical_override → input_sanitizer → evidence_ingestion
→ planner → capability_router → reasoning → convergence → decision_engine
→ audit → governance_gate → action_execution → memory → swarm
→ scaling → autonomy → simulation
```

## Usage

```python
from bootstrap import CognitiveStack
stack = CognitiveStack()
cats = stack.list_agent_categories()    # lists all 36 dirs
path = stack.agent_spec_path("planner") # returns Path to planner.md
```
