# Agent Routing Architecture Diagram

## Current State: 155 Documented Agents + Isolated CodeSkull IDE

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           VERITAXIS COGNITIVE STACK                             │
│                        (33 Engines + 158 Agents, 8 Layers)                      │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                   │
│  L0: REALITY ANCHOR (Thinking Engines)                                            │
│  ├─ counterfactual_thinking                                                       │
│  ├─ bayesian_thinking                                                             │
│  ├─ forensic_thinking                                                             │
│  ├─ advanced_thinking                                                             │
│  └─ quantum_thinking (5 total)                                                    │
│                                                                                   │
│  L1: PSYCHOLOGY LAYER (7 Intelligence Engines + Psychology Agents)              │
│  ├─ universal_ingestion_engine                                                   │
│  ├─ fact_verification_engine                                                     │
│  ├─ reasoning_benchmark_engine                                                   │
│  ├─ (4 more intelligence engines)                                                │
│  └─ 38 psychology agents (bias detection, cognitive modeling, etc.)              │
│                                                                                   │
│  L2-L3: REASONING & ANALYSIS LAYERS                                             │
│  ├─ Planner Agent (problem type → agent mapping) [DOCUMENTED ONLY]              │
│  ├─ Capability Router (capability matching DAG) [DOCUMENTED ONLY]                │
│  ├─ Agent Registry (agent discovery/indexing) [DOCUMENTED ONLY]                 │
│  ├─ Contradiction Resolver                                                      │
│  ├─ Confidence Calibration Agent                                                │
│  ├─ 38 reasoning agents (logic, inference, etc.)                                │
│  ├─ 45 analyst agents (OSINT, web intel, profiling, etc.)                       │
│  └─ (36 categories, 158 agents total)                                           │
│                                                                                   │
│  CURRENT PROBLEM:                                                               │
│  ✗ NO PYTHON ROUTER → All agent specs are Markdown + YAML                       │
│  ✗ NO EXECUTION HARNESS → Agents are documented but not callable                │
│  ✗ NO BRIDGES BETWEEN LAYERS → Each layer isolated                              │
│  ✗ NO MEMORY WRITERS → Reasoning results not persisted                          │
│  ✗ NO TOOL EXECUTOR → Agent tools defined but not wired                         │
│                                                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘

                                        ↕
                     [CRITICAL GAP - NO INTEGRATION]
                                        ↕

┌─────────────────────────────────────────────────────────────────────────────────┐
│                         CODESKULL IDE (Isolated)                                │
│                      (7-Layer Stack, Production-Ready)                          │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                   │
│  L1: Frontend React UI                                                           │
│  L2: Zustand State Management                                                   │
│  L3: REST API Layer                                                             │
│  L4: FastAPI Backend                                                             │
│  L5: 8 Core Execution Engines                                                   │
│      ├─ Intent Engine (code intent normalization + planning)                    │
│      ├─ Execution Engine (8-step safe orchestration)                            │
│      ├─ Diff Engine (blast radius analysis)                                     │
│      ├─ Workspace Awareness (file context)                                      │
│      ├─ Intent Persistence (execution history)                                  │
│      ├─ Explainability Ledger (audit trail)                                     │
│      └─ (2 more)                                                                │
│  L6: LLM Providers (Claude, GPT-4, etc.)                                        │
│                                                                                   │
│  CURRENT PROBLEM:                                                               │
│  ✗ ISOLATED FROM VERITAXIS → No connections to reasoning/memory agents          │
│  ✗ NO PSYCHOLOGY LAYER → Code intents not validated against cognitive biases   │
│  ✗ NO MEMORY INTEGRATION → Execution results not persisted for learning       │
│  ✗ NO GOVERNANCE GATES → No ethics/security review process                      │
│                                                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Phase 1 Implementation: Agent Routing Engine

```
USER QUERY
    │
    ├─→ router.route(problem_type, domain, required_capabilities, optional_capabilities)
    │
    ├─→ Step 1: Query Agent Registry
    │   ├─ Load 155 agent MD specs + parse YAML frontmatter
    │   ├─ Build 8 indices (capability, layer, category, dependency)
    │   └─ Returns: AgentRegistry with all agents indexed
    │
    ├─→ Step 2: Capability Matching (CapabilityMatcher)
    │   ├─ Score each agent: 0.4 cap_match + 0.3 domain + 0.2 perf + 0.1 layer
    │   ├─ Filter: required_caps ≥ 1, active status only
    │   ├─ Sort by relevance score (descending)
    │   └─ Returns: Top N matching agents (CapabilityMatch results)
    │
    ├─→ Step 3: Dependency Resolution
    │   ├─ Group agents by layer (0-7)
    │   ├─ Build dependency DAG
    │   ├─ Topological sort: agent A before agent B if A ∈ B.dependencies
    │   └─ Returns: sorted_agents
    │
    ├─→ Step 4: DAG Construction
    │   ├─ For each sorted agent, compute:
    │   │  ├─ step_id (position in execution)
    │   │  ├─ depends_on (which previous steps must complete first)
    │   │  ├─ parallelizable_with (steps that can run concurrently)
    │   │  └─ relevance_score (from capability matching)
    │   └─ Returns: List[RoutingStep]
    │
    ├─→ Step 5: Feasibility Check
    │   ├─ Check for circular dependencies (forbidden)
    │   ├─ Check for missing hard dependencies (warning)
    │   ├─ Check blast radius (if known)
    │   └─ Returns: warnings[]
    │
    └─→ Step 6: Return RoutingPlan
        ├─ steps: List[RoutingStep] (execution DAG)
        ├─ total_agents: int
        ├─ parallelizable_steps: int
        ├─ estimated_latency_ms: int
        ├─ feasible: bool
        └─ warnings: List[str]

EXECUTION FLOW (Simplified):
    routes_plan.steps[0] → agents[0].capability_tags + dependencies[0] ✓
              →
    routes_plan.steps[1] → agents[1].capability_tags + dependencies[1] ✓
              →
    parallel: routes_plan.steps[2,3] → agents[2,3] ✓✓
              →
    routes_plan.steps[4] → agents[4] ✓
              →
    RESULT: ✓ Success or ✗ Failure + error_trace
```

---

## Phase 2 Implementation: CodeSkull ↔ Veritaxis Bridge

```
CODESKULL INTENT FLOW (Current)                BRIDGE FLOW (Phase 2)
    │                                               │
    intent: string                                  intent: string
    │                                               │
    ├→ Intent Engine                               ├→ Intent Engine
    │   └─ normalize                               │   └─ normalize → EngineResult
    │                                               │
    ├→ Context Inference                           ├→ [NEW] Psychology Layer
    │   └─ infer plan_skeleton                     │   ├─ Route to L1 psychology agents
    │                                               │   ├─ Detect cognitive biases in intent
    │                                               │   ├─ Flag manipulation attempts
    │                                               │   └─ Return: psychol_analysis{}
    │                                               │
    ├→ Risk Classification                         ├→ [NEW] Risk Analysis Layer
    │   └─ compute blast_radius                    │   ├─ Route to contradiction_resolver
    │                                               │   ├─ Route to confidence_calibration_agent
    │                                               │   ├─ Compute: risk_concerns[]
    │                                               │   └─ Recommend: review_agents[]
    │                                               │
    ├→ Plan Synthesis                              ├→ Plan Synthesis (unchanged)
    │   └─ code_plan                               │   └─ code_plan + governance_gates[]
    │                                               │
    └→ READY FOR EXECUTION                        └→ VeritaxisEnhancedIntentResult
        (isolated sandbox)                          (with enrichment + governance)
                                                        │
                                                        ├→ [NEW] Governance Gate
                                                        │   └─ user approval?
                                                        │
                                                        ├→ Execution Engine (unchanged)
                                                        │   └─ 8-step safe execution
                                                        │
                                                        ├→ [NEW] Episodic Memory Writer
                                                        │   └─ Store execution_report to memory
                                                        │
                                                        ├→ [NEW] Semantic Memory Writer
                                                        │   └─ Extract lessons learned
                                                        │
                                                        └→ [NEW] Audit Agent
                                                            └─ Log governance + compliance
```

---

## Full Integration: Reasoning + Execution Loop

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         INTEGRATED COGNITIVE LOOP                               │
│                     (Once Phase 1-4 Complete, ~4 weeks)                         │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                   │
│  USER: "Find all security misconfigurations in my infrastructure"               │
│                                                                                   │
│             ↓                                                                     │
│                                                                                   │
│  ROUTER (Phase 1)                                                               │
│  ├─ Classify: problem_type = "infrastructure_security_analysis"                │
│  ├─ Query: required_capabilities = ["security", "infrastructure", "analysis"]  │
│  ├─ Launch: RoutingEngine.route()                                              │
│  └─ Plan: [(security_kernel, 0), (web_intelligence_agent, 1),                 │
│            (osint_collectors, 2), (contradiction_resolver, 3)]                 │
│                                                                                   │
│             ↓                                                                     │
│                                                                                   │
│  PSYCHOLOGY LAYER (L1)                                                          │
│  ├─ bias_detector_agent: "Is user asking for data exfil?"                      │
│  ├─ cognitive_attention_router: Route through reasoning → psychology → decision │
│  └─ Result: ✓ Legitimate security audit                                        │
│                                                                                   │
│             ↓                                                                     │
│                                                                                   │
│  REASONING LAYER (L2-L3)                                                        │
│  ├─ security_kernel: "Scan infrastructure"                                     │
│  ├─ web_intelligence_agent: "Enumerate external interfaces"                    │
│  ├─ contradiction_resolver: "Reconcile conflicting findings"                   │
│  └─ confidence_calibration_agent: "How confident are we?"                      │
│                                                                                   │
│             ↓                                                                     │
│                                                                                   │
│  MEMORY LAYER (L4)                                                              │
│  ├─ episodic_memory_agent: Store "Found 3 misconfigured S3 buckets on date X"  │
│  ├─ semantic_memory_agent: Learn "S3 bucket misconfiguration patterns"         │
│  └─ Result: Persistent knowledge for future queries                            │
│                                                                                   │
│             ↓                                                                     │
│                                                                                   │
│  EXECUTION LAYER (CodeSkull Bridge + Phase 2)                                   │
│  ├─ User intent: "Remediate findings automatically?"                           │
│  ├─ Psychology: Check for overly-broad automation risk                         │
│  ├─ CodeSkull Intent Engine: Parse automation request                          │
│  ├─ Risk Analysis: Confidence 67%, recommend review                            │
│  ├─ Governance Gate: Escalate to user + security_kernel                        │
│  └─ User approves → Execute with audit trail                                   │
│                                                                                   │
│             ↓                                                                     │
│                                                                                   │
│  OUTPUT:                                                                         │
│  ├─ Findings: "3 critical S3 misconfigurations (CVSS 9.1)"                     │
│  ├─ Reasoning: "Found via web_intelligence (external scan) + verified by       │
│  │            security_kernel (compliance check). Confidence: 94%"              │
│  ├─ Actions Taken: "Remediated via Terraform plan X"                           │
│  ├─ Audit Trail: [decision_log] [execution_log] [confidence_calibration]       │
│  └─ Lessons Learned: "S3 bucket patterns → add to detection rules"             │
│                                                                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Implementation Dependency Graph

```
        ┌─────────────────────────┐
        │ PHASE 1: AGENT ROUTING  │
        │ (Agent Invocation       │
        │  Harness)              │
        │ 2-3 days               │
        └────────┬────────────────┘
                 │
    ┌────────────┴──────────────┬──────────────┐
    │                           │              │
    ↓                           ↓              ↓
 PHASE 2             PHASE 3          PHASE 4
 CODESK-VX          TOOL             MEMORY
 BRIDGE         EXECUTION         INTEGRATION
 2 days         1 day             1 day
    │               │                 │
    └───────────┬───┴────────────┬────┘
                │                │
                ↓                ↓
         ┌────────────────────────────┐
         │  INTEGRATION COMPLETE      │
         │  (All 155 agents + code)  │
         │  Estimated: 3-4 weeks     │
         └────────────────────────────┘
                     │
                     ↓
         ╔════════════════════════╗
         ║  AUTONOMOUS REASONING  ║
         ║  + CODE GENERATION     ║
         ║  ENABLED               ║
         ╚════════════════════════╝
```

---

## Critical Dependencies & Risks

| Phase | Blocker | Mitigation | Risk |
|---|---|---|---|
| 1 | Agent MD specs must have valid YAML frontmatter | Write frontmatter validator | LOW |
| 1 | All 155 agents must load + index | Graceful degradation on parse errors | LOW |
| 2 | CodeSkull Intent Engine must be callable | Use existing mayskull_bridge_v2.py | LOW |
| 2 | Psychology agents must exist | Already implemented in L1 | LOW |
| 3 | Tool definitions in config/tool_bindings.yaml | Discovered during audit | LOW |
| 4 | MaySkull gap modules (belief_state_store, etc.) | Implement stubs first | MEDIUM |

---

## Success Metrics (Post-Integration)

```
Metric                          | Target      | Validation
────────────────────────────────┼─────────────┼─────────────────────────
Agent load success rate         | 100% (155)  | registry.summary()
Routing success rate            | >95%        | E2E test with 100 queries
Avg routing latency             | <100ms      | Benchmark /api/route
CodeSkull integration latency   | <200ms      | Benchmark /api/enhanced_intent
Memory persistence              | 100%        | Verify all results in store
Dependency satisfaction         | 100%        | No broken deps in prod
Psychology layer accuracy       | >90%        | Bias detection validation
Governance gate activation      | 100% (high) | Check high-risk executions
Feature parity with CodeSkull   | 100%        | All intent types supported
```

---

## Rollback Plan

If any phase fails:

1. **Phase 1 Failure** → No router available, fall back to manual agent selection
2. **Phase 2 Failure** → CodeSkull still works independently, no enrichment
3. **Phase 3 Failure** → Tools unavailable, agents return structured analysis only
4. **Phase 4 Failure** → No memory persistence, but reasoning works real-time

**All phases are independent** — failure in one doesn't cascade to others.

