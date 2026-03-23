# Veritaxis Cognitive Stack

> Drop-in cognitive OS — 164 agent specs, 32 thinking paradigms, 197 intelligence modules, 8 layers.
> **v2.2** | 36,000+ files across layer_2_intelligence | 315+ tests passing.
> Model-agnostic: sits on top of any LLM or inference engine.

---

## Quick Start

### Fastest: drop into any system prompt

```
Paste STACK.md as your system prompt. Done.
```

Any LLM (Claude, GPT-4o, Gemini, Llama, Mistral, Qwen) reading STACK.md immediately operates
as the Veritaxis cognitive stack — 8-stage pipeline, 12 thinking modes, routing table, output schema.

### Claude Code: one line

Add to `CLAUDE.md` in your project:
```markdown
See [STACK.md](STACK.md) for cognitive stack bootstrap.
```

### Load domain modules on demand

```
# Include any of these in your LLM context to activate that domain:
layer_3_agents/psychology/cognitive_bias.md    ← one specialist agent
layer_2_intelligence/geo_pol/README.md         ← geopolitical engine
thinking_cards/critical.md                     ← just the critical thinking mode
```

### Python

```python
from bootstrap import CognitiveStack

stack = CognitiveStack()
qt = stack.load("quantum_thinking")         # Layer 0
geo = stack.load("geo_pol")                 # Layer 2
core = stack.load("mayskull_core")          # Layer 4
```

### CLI

```bash
py -3.11 bootstrap.py status       # Overview of all 28 modules
py -3.11 bootstrap.py list         # Flat list with layer numbers
py -3.11 bootstrap.py layers       # Grouped by layer
py -3.11 bootstrap.py agents       # 36 agent categories
py -3.11 bootstrap.py info -m geo_pol
```

---

## Repository Structure

```
thinking_types/
├── README.md                  ← THIS FILE
├── BOOT.md                    ← Master AI entry point
├── MODULE_REGISTRY.md         ← Full catalog of all 28 modules
├── STRUCTURE.md               ← Annotated directory tree
├── QUICKSTART.md              ← 5-minute setup guide
├── bootstrap.py               ← Python unified loader
│
├── layer_0_thinking/          ← 32 thinking paradigm classes
├── layer_1_engines/           ← 6 decision & reasoning engines
├── layer_2_intelligence/      ← 7 domain intelligence engines
├── layer_3_agents/            ← 155 agent specs, 36 categories
├── layer_4_core/              ← MaySkull AI OS (33 modules, 1072 tests)
├── layer_5_platforms/         ← IDE, frameworks, gamedev, audio
├── layer_6_domains/           ← Domain apps (culinary, memoir, design...)
│
├── _assets/                   ← Shared config, styles, token files
└── _boot/                     ← Runner scripts
    └── bootstrap_runner.py
```

---

## Layer Map

| Layer | Directory | Purpose | Count |
|---|---|---|---|
| 0 | `layer_0_thinking/` | Cognitive foundation — 32 thinking paradigm classes | 4 engines |
| 1 | `layer_1_engines/` | Decision, conflict, reasoning, RAG | 6 engines |
| 2 | `layer_2_intelligence/` | Geo-pol, psych, narrative, physics, OSINT | 7 engines |
| 3 | `layer_3_agents/` | 155 agent specs across 36 categories | 155 agents |
| 4 | `layer_4_core/` | MaySkull production AI OS | 33 modules |
| 5 | `layer_5_platforms/` | IDE, frameworks, gamedev, audio | 4 platforms |
| 6 | `layer_6_domains/` | Domain-specific applications | 5 apps |

---

## Document Map

| File | What it is | When to use |
|---|---|---|
| `STACK.md` | **Drop-in bootstrap** — the whole system in one file | Paste as system prompt |
| `CLAUDE.md` | Claude Code integration | Claude Code projects |
| `BOOT.md` | Legacy deep-load sequence | Full layer-by-layer activation |
| `MODULE_REGISTRY.md` | Module catalog with YAML specs | Reference / discovery |
| `MODULE_CARD_TEMPLATE.md` | Template for new modules | Adding new capabilities |
| `thinking_cards/` | 13 thinking mode cards (all STACK.md modes) | Load one mode at a time |
| `agent_runner.py` | **Execute any agent spec against a live LLM** | Run agents via Claude/GPT/Ollama |
| `layer_3_agents/registry.py` | Python agent registry | Programmatic agent access |
| `layer_3_agents/event_bus.py` | Python event system | Event-driven pipelines |
| `pipeline.py` | Python 8-layer orchestrator | Automated execution |

---

## Project Status

**Version 0.9—March 2026**

This is a **specification library** with production-ready implementations in:
- Layer 0: Thinking paradigms (32 classes, well-documented)
- Layer 1: Conflict resolver (63/63 tests passing)
- Layer 1: Memory systems (8 types implemented)
- Layer 4: MaySkull Core (1,072 tests passing)

See [Audit Report](docs/reports/AGENT_AUDIT_REPORT.md) for detailed status on all layers.

### Known Gaps

See [Architecture Refinements](docs/reports/ARCHITECTURE_REFINEMENTS.md) for full gap analysis:
1. **AgentRegistry**: Agent specs are defined but not yet callable in Python
2. **Tool Execution**: 26 tools defined but no execution harness
3. **Event Bus**: 40+ agents define event-driven invocation with no bus
4. **ThinkingModule Interface**: 32 paradigms need unified interface for routing

### How to Contribute

1. Report bugs: issues include detailed reproduction steps
2. Add a new thinking paradigm: use `thinking_cards/` template
3. Extend an intelligence engine: edit in `layer_2_intelligence/`
4. Document findings: add to `docs/reports/`

## Running Agents

```bash
# List all 164 agents
py -3.11 agent_runner.py --list

# Run a single agent (dry-run — no API call)
py -3.11 agent_runner.py --agent critical_reasoning --input "Evaluate: X causes Y" --dry-run

# Run against Claude API (requires ANTHROPIC_API_KEY)
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --provider claude

# Run against OpenAI (requires OPENAI_API_KEY)
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --provider gpt

# Run locally via Ollama
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --provider ollama

# Chain agents: output of each becomes input of next
py -3.11 agent_runner.py --chain "capability_router,critical_reasoning" --input "..."

# JSON output
py -3.11 agent_runner.py --agent critical_reasoning --input "..." --json
```

## Import Issues Fixed (2026-03-18)

| Module | Fix applied |
|---|---|
| `decision_os` | Relative imports — `from decisionos.` → `from .` |
| `conflict_resolution` | Relative imports — 21 absolute imports fixed + `conftest.py` added |
| `assumption_translator` | Dataclass field ordering — required fields before optional |
| `psych_module` | `CognitiveBias` enum added to `cognitive/biases.py` |
| `layer_0_thinking` | Created `core/base.py` — `ThinkingModule` base class + `.think()` interface |
