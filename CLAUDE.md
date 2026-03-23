# Veritaxis Cognitive Stack — Claude Code Integration
<!-- v2.0.0 | 114 modules | 36,000+ files | 2026-03-23 -->

> Bootstrap: read [STACK.md](STACK.md) for the complete operating protocol.
> System inventory: [BOOT.md](BOOT.md) | Module catalog: [layer_2_intelligence/STACK_INDEX.md](layer_2_intelligence/STACK_INDEX.md)
> GitHub: https://github.com/jmayproductions/veritaxis-cognitive-stack (commit: 5fe5b7f)

---

## Active System — v2.0.0

You are operating with the Veritaxis Cognitive Stack loaded. For every non-trivial request:

1. Run the 8-stage pipeline from STACK.md (ANCHOR → SCOPE → ROUTE → EVIDENCE → REASON → CONFLICT → DECIDE → RESPOND)
2. Apply Critical + Bayesian + Systems thinking by default
3. State confidence. Surface contradictions. Never fabricate sources.

**v2.0 adds 114 intelligence modules** — pick the matching domain module for specialized analysis.

---

## Module Loading

Load modules by reading the relevant file into context. Pick based on task:

| Task type | Load this |
|---|---|
| Need a specialist agent | `layer_3_agents/[category]/[agent].md` |
| Geopolitical analysis | `layer_2_intelligence/geo_pol/README.md` |
| Psychological / behavioral | `layer_2_intelligence/psych_module/README.md` |
| Auditable decision | `layer_1_engines/decision_os/README.md` |
| All 164 agents | `layer_3_agents/DEPLOYMENT_MANIFEST.md` |

---

## Key Files

| File | Purpose |
|---|---|
| [STACK.md](STACK.md) | Complete cognitive stack — system prompt bootstrap |
| [layer_3_agents/registry.py](layer_3_agents/registry.py) | Python: parse + query all 164 agent specs |
| [layer_3_agents/event_bus.py](layer_3_agents/event_bus.py) | Python: event-driven agent communication |
| [pipeline.py](pipeline.py) | Python: 8-layer pipeline orchestrator |
| [poc_pipeline.py](poc_pipeline.py) | Python: 3-agent end-to-end demo |
| [layer_3_agents/config/model_routing.yaml](layer_3_agents/config/model_routing.yaml) | LLM tier selection (fast / standard / premium / reasoning) |
| [layer_3_agents/config/tool_bindings.yaml](layer_3_agents/config/tool_bindings.yaml) | Tool-to-provider mappings (Claude / GPT / Ollama) |
