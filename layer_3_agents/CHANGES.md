# Veritaxis MD-First Conversion — Change Manifest
# Status: READY FOR BUILD
# Date: 2026-03-18
# Phase: SYSTEM REFORMATION

---

## EXECUTIVE SUMMARY

Convert 155 agent specs from 3 formats into **single unified MD format** with 8 mandatory sections. Implement 5 bootstrap core agents + 10 support agents to create a working MVP. Add evolution agents and orchestration specs.

**Total Changes: 47 files** (create + modify)

---

## PHASE 1: SCHEMA & FORMAT MIGRATION

### 1.1 Update Core Schema Files

| File | Change | Priority |
|------|--------|----------|
| `AGENT_SCHEMA.md` | Rewrite to define single unified format with 8 sections (ROLE, INPUTS, PROCESS, OUTPUTS, TOOLS, MEMORY HOOKS, FAILURE MODES, SELF-IMPROVEMENT HOOK) | CRITICAL |
| `AGENT_BOOTSTRAP.md` | Update spec_loader.py pseudocode to parse new schema | HIGH |
| `DEPLOYMENT_MANIFEST.md` | Mark aspirational agents (monetization, scaling_partial, autonomy_partial, simulation_partial) as `status: draft` | HIGH |

### 1.2 Migrate All Existing Agents

**Action:** Add to ALL 155 agents:
- `## MEMORY HOOKS` section (what they read/write)
- `## FAILURE MODES` section (failure table)
- `## SELF-IMPROVEMENT HOOK` section (metric + feedback loop)

**Scope:** 155 files
**Tool:** Multi-replace or batch edit script
**Priority:** MEDIUM (can be parallelized)

---

## PHASE 2: CREATE BOOTSTRAP CORE (5 AGENTS)

These 5 agents form the minimum viable pipeline. All MUST have full MD spec in unified format.

| Agent | File | Status | Dependencies |
|-------|------|--------|--------------|
| **PlannerAgent** | `orchestration/planner.md` | WRITE NEW | registry, capability_router |
| **ConvergenceEngineAgent** | `orchestration/convergence_engine.md` | UPDATE | confidence_weighting |
| **CriticalReasoningAgent** | `reasoning/thinking/critical_reasoning.md` | UPDATE | none |
| **EvidenceIngestionAgent** | `extraction/evidence_ingestion.md` | EXISTS - UPDATE | none |
| **DecisionEngineAgent** | `decision/decision_engine.md` | EXISTS - UPDATE | convergence_engine |

**All 5 must conform to unified schema with full MEMORY HOOKS, FAILURE MODES, SELF-IMPROVEMENT HOOK.**

---

## PHASE 3: CREATE SUPPORT LAYER (10 AGENTS)

These maintain memory, learning, and safety.

| Agent | File | Action | Status |
|-------|------|--------|--------|
| `episodic_memory_agent` | `memory/episodic_memory_agent.md` | UPDATE to unified format | EXISTS |
| `learning_loop_agent` | `memory/learning_loop_agent.md` | UPDATE to unified format | EXISTS |
| `input_sanitizer` | `validation/input_sanitizer.md` | UPDATE to unified format | EXISTS |
| `audit_agent` | `decision/audit_agent.md` | UPDATE to unified format | EXISTS |
| `registry` | `orchestration/registry.md` | UPDATE to unified format | EXISTS |
| `confidence_weighting_agent` | `swarm/confidence_weighting_agent.md` | UPDATE to unified format | EXISTS |
| `contradiction_resolver` | `orchestration/contradiction_resolver.md` | UPDATE to unified format | EXISTS |
| `belief_state_manager` | `orchestration/belief_state_manager.md` | UPDATE to unified format | EXISTS |
| `confidence_calibration` | `orchestration/confidence_calibration.md` | UPDATE to unified format | EXISTS |
| `swarm_evaluator` | `orchestration/swarm_evaluator.md` | UPDATE to unified format | EXISTS |

---

## PHASE 4: CREATE EVOLUTION LAYER (3 NEW AGENTS)

These enable self-improvement.

| Agent | File | Details | Priority |
|-------|------|---------|----------|
| `prompt_optimizer_agent` | `swarm/prompt_optimizer_agent.md` | Mutate prompts, replay test, promote winners | HIGH |
| `agent_refactor_agent` | `swarm/agent_refactor_agent.md` | Detect redundancy, propose merges/splits | MEDIUM |
| `failure_analysis_agent` | `swarm/failure_analysis_agent.md` | Classify root causes, extract patterns | HIGH |

**All NEW — must have full unified spec.**

---

## PHASE 5: ORCHESTRATION SPECS (3 NEW FILES)

| File | Purpose | Scope |
|------|---------|-------|
| `_schema/workflow_engine.md` | DAG executor spec (not an agent, a tool spec) | HOW TO RUN AGENTS |
| `_schema/routing_rules.md` | Capability matching + layer sequencing | HOW TO SELECT AGENTS |
| `_schema/execution_contract.md` | Inter-agent message format + audit protocol | HOW AGENTS TALK |

---

## PHASE 6: RUNTIME INTEGRATION (2 NEW FILES)

| File | Purpose | Scope |
|------|---------|-------|
| `_runtime/tool_bindings.yaml` | Map abstract tools (NER, embedding, clustering) to implementations | PORTABILITY |
| `_runtime/model_routing.yaml` | Tier (fast/standard/premium) → provider → model mapping | RUNTIME CONFIG |

---

## PHASE 7: BOOTSTRAP RUNNER (2 NEW FILES)

| File | Purpose | Scope |
|------|---------|-------|
| `_runtime/runner.py` | Load specs → build DAG → call LLM → return result | EXECUTABLE SYSTEM |
| `QUICKSTART.md` | 5-minute setup guide for Claude/GPT/Ollama | USER ONBOARDING |

---

## PHASE 8: DIRECTORY RESTRUCTURE (1 MOVE)

| Old | New | Reason |
|-----|-----|--------|
| `osint/` (2 agents) | `geopolitics/` (absorb into existing 3) | Consolidation |

**Agents affected:**
- `social_network_agent` → `geopolitics/`
- `web_intelligence_agent` → `geopolitics/`

---

## PHASE 9: DUPLICATE RESOLUTION (2 MERGES)

| Pair | Action | Canonical | Deprecated |
|------|--------|-----------|-----------|
| `content_generator_agent` vs `orchestration_content_generator` | MERGE | `content/content_generator_agent.md` | `orchestration/content_generator_agent.md` → DELETE, re-route imports |
| `god_tier_orchestrator` vs `orchestration_god_tier` | MERGE | `orchestration/god_tier_orchestrator.md` | `god_tier_orchestrator.md` (rename to alias) |

---

## PHASE 10: STATUS UPDATES (MARK AS DRAFT)

Mark these as `status: draft` (not implemented, aspirational):

| Agent | Reason |
|-------|--------|
| `offer_engine_agent` | No revenue infrastructure |
| `pricing_strategy_agent` | No revenue infrastructure |
| `customer_profile_agent` | No revenue infrastructure |
| `growth_loop_agent` | No revenue infrastructure |
| `agent_marketplace_agent` | No marketplace exists |
| `api_productization_agent` | No API gateway built |
| `plugin_broker_agent` | No plugin system |
| `autonomy_supervisor_agent` | No autonomy defaults defined (draft until completed) |
| `temporal_orchestrator_agent` | No actual scheduler integration (draft until completed) |
| `multi_tenant_orchestrator` | No multi-tenant infrastructure (draft until completed) |

---

## IMPLEMENTATION ORDER

### STEP 1: Schema & Config (Day 1)
1. Update `AGENT_SCHEMA.md` (2h)
2. Create `tool_bindings.yaml` (1h)
3. Create `model_routing.yaml` (1h)

### STEP 2: Bootstrap Core (Day 1-2)
4. Write/update 5 core agents (8h)
5. Validate each with schema checker (2h)

### STEP 3: Support & Evolution (Day 2-3)
6. Update 10 support agents (6h)
7. Write 3 evolution agents (6h)

### STEP 4: Orchestration & Runtime (Day 3)
8. Write orchestration specs (3 files, 4h)
9. Write `runner.py` (2h)
10. Write `QUICKSTART.md` (1h)

### STEP 5: Cleanup (Day 4)
11. Merge/resolve duplicates (1h)
12. Mark aspirational as draft (1h)
13. Reorganize osint→geopolitics (1h)
14. Final validation (2h)

**Total: 4 days, 1 developer**

---

## FILE INVENTORY

### EXISTING FILES TO UPDATE (18)
- `AGENT_SCHEMA.md`
- `AGENT_BOOTSTRAP.md`
- `DEPLOYMENT_MANIFEST.md`
- 15 existing core + support agents (add 3 sections each)

### EXISTING FILES TO MIGRATE (5)
- `evidence_ingestion.md`
- `decision_engine.md`
- `convergence_engine.md`
- `critical_reasoning.md`
- `planner.md` (or rewrite)

### NEW FILES TO CREATE (20)
- 3 evolution agents
- 3 orchestration specs
- 2 runtime configs
- 1 runner script
- 1 quickstart guide
- 3 placeholder stubs for directory intro files
- 7 others (detailed below)

### FILES TO DELETE (2)
- `osint/` directory contents (2 agents, move not delete)
- Duplicate `orchestration_content_generator.md`

### FILES TO RENAME (1)
- `god_tier_orchestrator.md` → `god_tier_orchestrator.alias.md` (mark as alias to canonical)

---

## VALIDATION CHECKLIST

- [ ] All agent specs validate against unified schema
- [ ] All 5 core agents have working MEMORY HOOKS
- [ ] All 5 core agents have FAILURE MODES table
- [ ] All 5 core agents have SELF-IMPROVEMENT HOOK
- [ ] runner.py can load and execute core pipeline
- [ ] tool_bindings.yaml resolves all referenced tools
- [ ] model_routing.yaml covers all agent model references
- [ ] No broken dependency references
- [ ] No circular dependencies in critical path
- [ ] QUICKSTART.md is testable (user can run it in <5 min)
- [ ] All aspirational agents marked `status: draft`
- [ ] All duplicates resolved
- [ ] No broken markdown syntax

---

## ROLLBACK PLAN

If build fails at any phase:

1. All original files backed up in Git
2. Each phase is independent — can rollback to last good commit
3. If schema change breaks existing agents: revert AGENT_SCHEMA.md, keep agents as-is
4. If runner fails: use original bootstrap code as fallback

---

## SUCCESS CRITERIA

✅ System is **executable**: `runner.py` can load core 5 agents and produce a result
✅ System is **portable**: can run on Claude, GPT, Ollama with same spec set
✅ System is **evolvable**: learning_loop_agent can adjust weights based on outcomes
✅ Documentation is **complete**: QUICKSTART.md + AGENT_SCHEMA.md cover all use cases
✅ Code is **clean**: no mixed formats, no dead code, no warnings

---

**BUILD STATUS: READY**
**ESTIMATED COMPLETION: 4 days**
**RISK LEVEL: MEDIUM (schema changes affect all agents)**

