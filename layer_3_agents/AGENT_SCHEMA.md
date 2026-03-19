# Agent Definition Schema v1.0.0

## Purpose

This document defines the **canonical agent specification format** for the Veritaxis Agent Swarm.
Every `.md` agent file in this directory tree MUST conform to this schema to enable:

1. **Machine-parseable registry** — automated discovery and indexing
2. **Modular deployment** — each agent independently deployable with explicit contracts
3. **Dependency resolution** — programmatic graph construction
4. **Health monitoring** — version tracking and status management

---

## YAML Frontmatter (REQUIRED)

Every agent file MUST begin with a YAML frontmatter block. This is the machine-readable contract.

```yaml
---
id: snake_case_unique_identifier        # REQUIRED — unique across entire swarm
name: PascalCaseAgentName               # REQUIRED — display name
version: 1.0.0                          # REQUIRED — semver
type: agent | orchestrator | persona    # REQUIRED — agent classification
layer: psychology | reasoning | decision | extraction | orchestration | meta | investigation | scoring | validation | graph | osint | geopolitics | content
category: analysis | synthesis | routing | monitoring | security | ingestion | persistence | generation
status: active | draft | deprecated | experimental
model: string | null                    # LLM model if applicable (e.g., qwen2.5:14b)
capability_tags:                        # REQUIRED — capability keys for router matching
  - tag_1
  - tag_2
dependencies:                           # Agent IDs this agent requires at runtime
  - agent_id_1
  - agent_id_2
collaborators:                          # Agent IDs this agent exchanges data with
  - agent_id_1
invocation:                             # When/how this agent activates
  trigger: startup | pipeline_stage | on_demand | event_driven | always
  layer_position: 1 | 2 | 3            # Pipeline layer (1=psychology, 2=reasoning, 3=decision)
  parallel: true | false                # Can run in parallel with peers
  priority: critical | high | normal | low
---
```

### Frontmatter Field Rules

| Field | Required | Default | Notes |
|-------|----------|---------|-------|
| `id` | YES | — | Must be unique. Use `snake_case`. No spaces. |
| `name` | YES | — | PascalCase. Must match H1 heading in body. |
| `version` | YES | `1.0.0` | Semver. Bump on any behavioral change. |
| `type` | YES | `agent` | `orchestrator` if it sequences other agents. `persona` for UI-facing agents. |
| `layer` | YES | — | Which system layer this agent belongs to. |
| `category` | YES | — | Functional category within the layer. |
| `status` | YES | `active` | `deprecated` agents remain in registry but are excluded from routing. |
| `model` | NO | `null` | Only for agents that directly invoke an LLM. |
| `capability_tags` | YES | — | List of normalized capability keys. Used by CapabilityRouter. |
| `dependencies` | NO | `[]` | Hard dependencies — agent cannot function without these. |
| `collaborators` | NO | `[]` | Soft dependencies — agent exchanges data but can function without. |
| `invocation` | YES | — | Activation rules for the Planner. |

---

## Body Format

After frontmatter, the body uses one of three recognized formats. The Registry parser handles all three.

### Format A: Standard Agent (thinking/, psychology/, meta/, infrastructure)

```markdown
# Agent Name

## Thinking Framework
<framework description>

## Role
<role description>

## Responsibilities
- <bullet list>

## Inputs
- <bullet list or schema>

## Outputs
- <bullet list or schema>

## Decision Logic
<pseudocode or logic description>

## Invocation Rules
<when/how to activate>

## Collaboration
Works with:
- AgentName (reason)

## Constraints
- <bullet list>
```

### Format B: Modern Agent (analysts/, investigators/, orchestrators/, personas/)

```markdown
# AgentName

## Role
<role description>

## Model
<model identifier>

## Tools
- tool_name

## Policies
- policy_file.md

## Workflow
1. Step description

## Constraints
- <bullet list>

## Output Schema
```json
{ ... }
```
```

### Format C: Pipeline Agent (extraction/, orchestration/, scoring/, validation/)

```markdown
# AGENT: Name

## PURPOSE
<purpose description>

## INPUT
```json
{ ... }
```

## PROCESS
### Step N: Description
<process details>

## OUTPUT
```json
{ ... }
```
```

---

## Registry Extraction Mapping

The Registry normalizes all three formats to a unified internal schema:

| Unified Field | Format A Section | Format B Section | Format C Section |
|---------------|-----------------|-----------------|-----------------|
| `agent_name` | H1 heading | H1 heading | H1 heading (strip "AGENT: " prefix) |
| `framework` | `## Thinking Framework` | Frontmatter `capability_tags[0]` | Frontmatter `capability_tags[0]` |
| `role` | `## Role` | `## Role` | `## PURPOSE` |
| `responsibilities` | `## Responsibilities` | `## Workflow` (step list) | `## PROCESS` (step list) |
| `inputs` | `## Inputs` | `## Tools` + frontmatter | `## INPUT` |
| `outputs` | `## Outputs` | `## Output Schema` | `## OUTPUT` |
| `collaborators` | `## Collaboration` | Frontmatter `collaborators` | Frontmatter `collaborators` |
| `constraints` | `## Constraints` | `## Constraints` | Inferred from `## PROCESS` |
| `invocation` | `## Invocation Rules` | Frontmatter `invocation` | Frontmatter `invocation` |

---

## Capability Tag Taxonomy

Standardized capability tags for router matching:

### Psychology Layer
`cognitive_bias_detection`, `emotional_analysis`, `manipulation_detection`, `identity_profiling`, `behavioral_analysis`, `misinformation_detection`, `social_influence_analysis`, `psychological_warfare_analysis`

### Reasoning Layer
`abductive_reasoning`, `adversarial_reasoning`, `analogical_reasoning`, `binary_reasoning`, `causal_reasoning`, `critical_reasoning`, `dialectical_reasoning`, `ethical_reasoning`, `hivemind_reasoning`, `interdisciplinary_reasoning`, `lateral_reasoning`, `modular_reasoning`, `nodal_reasoning`, `probabilistic_reasoning`, `quantum_reasoning`, `recursive_reasoning`, `reflexive_reasoning`, `relational_reasoning`, `spectrum_reasoning`, `systems_reasoning`, `temporal_reasoning`, `tributary_reasoning`

### Decision Layer
`adversarial_defense`, `conflict_detection`, `decision_execution`, `audit_trail`, `governance_gate`

### Meta Layer
`constraint_reasoning`, `decision_theory`, `deductive_reasoning`, `inductive_reasoning`, `optimization_reasoning`, `scenario_simulation`

### Analysis Layer
`arc_reasoning`, `bias_analysis`, `cultural_context`, `entity_mapping`, `ethics_audit`, `fallacy_detection`, `narrative_analysis`, `shared_reality`, `source_credibility`

### Extraction Layer
`data_ingestion`, `document_embedding`, `entity_extraction`, `event_extraction`, `osint_collection`, `relation_extraction`, `temporal_parsing`

### Scoring Layer
`anomaly_detection`, `credibility_scoring`, `ethics_scoring`, `geopolitical_scoring`, `narrative_alerting`

### Orchestration Layer
`analysis_storage`, `content_generation`, `enhanced_rag`, `pipeline_orchestration`, `intelligence_pipeline`, `unified_orchestration`, `tool_registry`, `webhook_dispatch`

### Graph Layer
`event_graph`, `feed_scheduling`, `graph_query`, `graph_write`, `ingest_routing`, `stream_monitoring`

### Investigation Layer
`cybercrime_investigation`, `fire_investigation`, `forensic_investigation`, `homicide_investigation`, `intelligence_analysis`, `osint_investigation`

### Validation Layer
`entity_resolution`, `event_deduplication`, `input_sanitization`, `safety_enforcement`

### Geopolitics Layer
`conflict_signal`, `geopolitical_analysis`, `influence_mapping`

### OSINT Layer
`social_network_analysis`, `web_intelligence`

---

## Version History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-17 | Initial schema definition. Three-format support. YAML frontmatter requirement. |
