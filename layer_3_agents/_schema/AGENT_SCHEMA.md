# Agent Definition Schema v2.0.0 — UNIFIED FORMAT

## Purpose

This document defines the **canonical unified agent specification format** for the Veritaxis Agent Swarm.

Every `.md` agent file MUST conform to this schema to enable:

1. **Machine-parseable specs** — automated discovery, validation, and indexing
2. **Modular execution** — each agent independently deployable with explicit contracts
3. **LLM prompting** — specs convert directly to system prompts
4. **Governance** — dependencies, constraints, and resource budgets enforced
5. **Self-improvement** — built-in evolution hooks for adaptive learning

---

## YAML Frontmatter (REQUIRED)

Every agent file MUST begin with YAML frontmatter. This is the machine-readable contract.

```yaml
---
id: snake_case_unique_identifier              # REQUIRED — unique across entire swarm
name: PascalCaseAgentName                     # REQUIRED — must match H1 heading
version: 1.0.0                                # REQUIRED — semver
type: agent | orchestrator | persona          # REQUIRED — agent classification
layer: layer_name                             # REQUIRED — which system layer
category: subcategory                         # REQUIRED — functional category
status: active | draft | deprecated           # REQUIRED
model: null | string                          # LLM model if applicable (e.g., qwen2.5:14b)
capability_tags: []                           # REQUIRED — capability keys for router
dependencies: []                              # Hard deps (agent cannot run without these)
collaborators: []                             # Soft deps (agent exchanges data with)
invocation:
  trigger: startup | pipeline_stage | on_demand | event_driven | always | scheduled | alert
  layer_position: 0-7 | null
  parallel: true | false
  priority: critical | high | normal | low | emergency
---
```

### Frontmatter Field Rules

| Field | Required | Rules |
|-------|----------|-------|
| `id` | YES | `snake_case`, unique, no spaces |
| `name` | YES | `PascalCase`, match H1 heading |
| `version` | YES | semver, bump on any behavior change |
| `type` | YES | `agent`, `orchestrator`, or `persona` |
| `layer` | YES | one of 25+ defined layers |
| `category` | YES | functional subcategory |
| `status` | YES | `active` (deployed), `draft` (planned), or `deprecated` (obsolete) |
| `model` | NO | specific LLM model, or `null` for model-agnostic |
| `capability_tags` | YES | list of normalized tags for router matching |
| `dependencies` | NO | list of agent IDs required at runtime |
| `collaborators` | NO | list of agent IDs this exchanges data with |
| `invocation` | YES | trigger conditions and scheduling |

---

## Body Format (REQUIRED)

After frontmatter, body MUST follow this structure:

```markdown
# AgentName

## ROLE
What this agent does. 1–2 sentences. Executable by LLM reading this section alone.

## INPUTS
```json
{
  "field_name": "type — description (required | optional)"
}
```
Describe all inputs. If complex, use example JSON.

## PROCESS
Step-by-step execution logic. Self-contained.

### Step 1: Name
- Concrete instruction
- Decision rule or threshold
- Pseudocode if logic is complex

### Step 2: Name
...

## OUTPUTS
```json
{
  "field_name": "type — description",
  "confidence": "float 0-1"
}
```
Describe all outputs with types and meanings.

## TOOLS (Optional)
- tool_name — what it does (only if agent calls external tools)

## MEMORY HOOKS
- READS: belief_state[claim], episodic_memory[similar_episodes]
- WRITES: belief_state[{claim: confidence}], episodic_memory[execution_result]

## FAILURE MODES
| Failure | Detection | Recovery |
|---------|-----------|----------|
| No input | empty payload check | return error |
| LLM timeout | 60s deadline | retry 1x, then degrade |

## SELF-IMPROVEMENT HOOK
- **Metric tracked:** accuracy | calibration | latency | contribution_score
- **Adjustment mechanism:** weight in convergence | prompt modification | routing priority
- **Feedback source:** learning_loop_agent | confidence_weighting_agent
```

---

## Section-by-Section Details

### 1. ROLE (Mandatory)

Purpose: Define what this agent does in human-readable language.

**Rules:**
- 1–2 sentences maximum
- Must be executable by an LLM reading only this section
- Use active voice: "This agent evaluates..." not "This agent is responsible for..."
- Include the key transformation: "Input X → Process Y → Output Z"

**Example:**
```
Evaluate the quality, credibility, and logical integrity of claims and their supporting 
evidence. Reduce confidence in claims containing logical fallacies or weak sources.
```

### 2. INPUTS (Mandatory)

Purpose: Define what data this agent accepts.

**Format:**
```json
{
  "field_name": "type — description (optional_marker)"
}
```

**Rules:**
- Every input is a JSON object (or an array of objects)
- Each field has: name, type, description, and `required | optional` marker
- Include examples if format is non-obvious
- Specify string length limits, numeric ranges, enum values

**Example:**
```json
{
  "claims": [
    {
      "text": "string — the claim text (required)",
      "evidence": ["string — supporting evidence (optional)"],
      "source": "string — origin (required)",
      "confidence": "float 0-1 — initial confidence (optional, default 0.5)"
    }
  ],
  "threshold": "float — confidence floor (optional, default 0.2)"
}
```

### 3. PROCESS (Mandatory)

Purpose: Define how the agent reasons or transforms input to output.

**Format:**
```
### Step N: Descriptive Name
- Action or decision
- Conditional logic (if X then Y)
- Thresholds and rules
- Examples if needed

### Step N+1: Next Step
...
```

**Rules:**
- Number steps sequentially (Step 1, 2, 3...)
- Use imperative language: "Calculate X", "Check for Y", "If Z then..."
- Include decision criteria and thresholds
- Pseudocode is OK for complex logic
- Break down multi-stage reasoning clearly

**Example:**
```
### Step 1: Evidence Quality Assessment
For each claim, score supporting evidence on:
- Specificity (vague=0.2, specific=0.8)
- Verifiability (opinion=0.1, verifiable_fact=0.9)
- Source diversity (1 source=0.3, 3+ independent=0.9)

### Step 2: Logical Integrity Check
- Check for: unsupported assertions, circular reasoning, false equivalences
- Each detected fallacy reduces claim confidence by 0.15
- If fallacy_count > 3: flag claim as HIGHLY_PROBLEMATIC

### Step 3: Confidence Assignment
base = mean(evidence_quality_scores)
adjusted = base - (fallacy_count × 0.15)
final = clamp(adjusted, 0.05, 0.95)
```

### 4. OUTPUTS (Mandatory)

Purpose: Define what data this agent produces.

**Format:**
```json
{
  "field_name": "type — description",
  "confidence": "float 0-1 — overall confidence in output"
}
```

**Rules:**
- Exactly matches the JSON schema you specified in INPUTS
- Always include a top-level `confidence` field (0-1)
- All confidence values must be calibrated: a 0.7 confidence should be correct ~70% of the time
- Include metadata: execution_time_ms, version, etc.

**Example:**
```json
{
  "claims": {
    "claim_text": "float — adjusted confidence 0-1"
  },
  "fallacies": [
    {
      "claim": "string",
      "type": "string — fallacy type",
      "severity": "float 0-1"
    }
  ],
  "contradictions": [
    {
      "claim_a": "string",
      "claim_b": "string",
      "severity": "float 0-1 — how directly contradicting"
    }
  ],
  "confidence": "float 0-1"
}
```

### 5. TOOLS (Optional)

Purpose: List external functions, APIs, or scripts this agent calls.

**Format:**
```
- tool_name — description of what it does
- another_tool — description
```

**Rules:**
- Use abstract tool names (resolve to implementations via tool_bindings.yaml)
- Only list tools directly called by this agent
- Do NOT list tools called by collaborating agents

**Example:**
```
- NER_model — extract named entities (spaCy, Flair, or equivalent)
- cosine_similarity — compute text similarity (sentence-transformers)
- contradiction_detector — NLI model for semantic contradiction
```

### 6. MEMORY HOOKS (Mandatory)

Purpose: Declare what this agent reads from and writes to persistent state.

**Format:**
```
- READS: belief_state[path.to.field], episodic_memory[filter_criteria]
- WRITES: belief_state[path.to.field], episodic_memory[event_name]
```

**Rules:**
- Use dot notation for nested paths: `belief_state[claim.confidence]`
- List all memory access (read or write)
- Specify filters for queries: `episodic_memory[similar_episodes where cosine>0.8]`
- If stateless: list `none`

**Example:**
```
- READS: confidence_weighting[agent_weights], belief_state[current_claims]
- WRITES: belief_state[{claim: adjusted_confidence}], episodic_memory[executed_step]
```

### 7. FAILURE MODES (Mandatory)

Purpose: Document what can go wrong and how to recover.

**Format:**
```
| Failure | Detection | Recovery |
|---------|-----------|----------|
| Failure name | How to detect it | What to do |
```

**Rules:**
- List 3–5 most likely failure modes
- Detection: how the system knows it failed
- Recovery: automated fallback or escalation
- Include resource exhaustion (timeout, OOM)

**Example:**
```
| Failure | Detection | Recovery |
|---------|-----------|----------|
| Empty input | `len(claims) == 0` | Return error + empty output |
| LLM timeout | No response after 60s | Retry once, then return degraded output |
| All claims unsupported | All confidence < 0.2 | Flag as INSUFFICIENT_EVIDENCE and escalate |
| Invalid JSON output | Parse fails | Log error, return null, escalate to auto_debug |
```

### 8. SELF-IMPROVEMENT HOOK (Mandatory)

Purpose: Define how this agent learns and adapts over time.

**Format:**
```
- **Metric tracked:** what success looks like
- **Adjustment mechanism:** how to improve
- **Feedback source:** where the data comes from
```

**Rules:**
- Every agent must have a measurable improvement goal
- Must reference a real agent that will provide feedback (learning_loop_agent, confidence_weighting_agent, etc.)
- Adjustment must be concrete: "increase weight by X% per positive outcome"

**Example:**
```
- **Metric tracked:** prediction accuracy (vs confirmed outcomes from feedback)
- **Adjustment mechanism:** learning_loop_agent increases weight for this agent if accuracy > 0.8
- **Feedback source:** episodic_memory [outcome_confirmed: bool]
```

---

## Validation Rules

Every agent must pass these checks:

1. **Unique ID:** No two agents share the same `id`
2. **Schema compliance:** All 8 sections present (even if minimal)
3. **JSON validity:** All code blocks are valid JSON or pseudocode
4. **No circular dependencies:** No agent depends on agent that depends on it
5. **Memory paths exist:** READS/WRITES reference valid memory locations
6. **Confidence values:** All confidence fields are floats in [0.0, 1.0]
7. **Tool names consistent:** Tool references match tool_bindings.yaml
8. **No undefined collaborators:** All collaborators are real agent IDs

---

## Migration from Old Formats

If you have an agent in the old 3-format system:

### Format A (Standard Agent) → Unified
- Rename: `## Thinking Framework` → context for ROLE
- Rename: `## Responsibilities` → PROCESS steps
- Keep: `## Inputs`, `## Outputs` (convert to JSON)
- Add: `## MEMORY HOOKS`, `## FAILURE MODES`, `## SELF-IMPROVEMENT HOOK`

### Format B (Modern Agent) → Unified
- Keep: `## Role`, `## Model`, `## Tools`
- Rename: `## Workflow` → `## PROCESS`
- Add: structured `## INPUTS` JSON
- Add: `## MEMORY HOOKS`, `## FAILURE MODES`, `## SELF-IMPROVEMENT HOOK`

### Format C (Pipeline Agent) → Unified
- Rename: `## PURPOSE` → `## ROLE`
- Keep: `## INPUT`, `## OUTPUT` (already JSON)
- Rename: `## PROCESS` steps (already structured)
- Add: `## MEMORY HOOKS`, `## FAILURE MODES`, `## SELF-IMPROVEMENT HOOK`

---

## Examples

### Example 1: Simple Reasoning Agent

```markdown
---
id: critical_reasoning
name: CriticalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - critical_reasoning
  - evidence_evaluation
dependencies: []
collaborators:
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# CriticalReasoningAgent

## ROLE
Evaluate the quality, credibility, and logical integrity of claims and their supporting 
evidence. Apply systematic skepticism before accepting any belief.

## INPUTS
```json
{
  "claims": [
    {
      "text": "string — the claim (required)",
      "evidence": ["string — supporting evidence (optional)"],
      "source": "string — origin (required)"
    }
  ]
}
```

## PROCESS
### Step 1: Evidence Quality Assessment
For each claim, score supporting evidence:
- Specificity: vague=0.2, specific=0.8
- Verifiability: opinion=0.1, fact=0.9
- Diversity: 1 source=0.3, 3+ independent=0.9

### Step 2: Logical Integrity Check
Detect: unsupported assertions, circular reasoning, false equivalences
Penalty per fallacy: -0.15 confidence

### Step 3: Confidence Assignment
```
base = mean(evidence_scores)
adjusted = base - (fallacy_count × 0.15)
final = clamp(adjusted, 0.05, 0.95)
```

## OUTPUTS
```json
{
  "claims": {
    "claim_text": "float — final confidence 0-1"
  },
  "fallacies": [
    {"claim": "string", "type": "string", "severity": "float"}
  ],
  "confidence": "float 0-1"
}
```

## TOOLS
- fallacy_detector — identify logical errors
- source_credibility — rate source quality

## MEMORY HOOKS
- READS: belief_state[current_claims]
- WRITES: belief_state[{claim: adjusted_confidence}]

## FAILURE MODES
| Failure | Detection | Recovery |
|---------|-----------|----------|
| Empty input | `len(claims) == 0` | Return empty output |
| All unsupported | All confidence < 0.2 | Flag as LOW_EVIDENCE |

## SELF-IMPROVEMENT HOOK
- **Metric tracked:** accuracy of confidence assignments vs outcomes
- **Adjustment mechanism:** learning_loop_agent increases weight if accuracy > 0.75
- **Feedback source:** learning_loop_agent from episodic_memory
```

---

## Version History

| Version | Date | Change |
|---------|------|--------|
| 2.0.0 | 2026-03-18 | Unified single format. Mandatory 8-section schema. Migration rules. |
| 1.0.0 | 2026-03-17 | Original three-format support (Standard/Modern/Pipeline). |

