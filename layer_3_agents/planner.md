---
id: planner_agent
name: PlannerAgent
version: 1.0.0
type: orchestrator
layer: orchestration
category: routing
status: active
capability_tags:
  - task_orchestration
  - pipeline_construction
  - agent_sequencing
dependencies:
  - agent_registry
  - capability_router
collaborators:
  - convergence_engine
  - decision_engine
  - governance_gate
  - reflexive_reasoning
invocation:
  trigger: always
  layer_position: null
  parallel: false
  priority: critical
---

# Planner Agent

## Thinking Framework
Task orchestration

## Role
Determine which reasoning agents should be invoked for a given problem and sequence their execution through the thinking mesh.

## Responsibilities
- Classify problem type from input context
- Select appropriate reasoning agents for the task
- Define agent invocation order
- Pass structured inputs to each agent
- Route outputs to the Convergence Engine

## Inputs
- User query or problem statement
- Context metadata
- Evidence corpus
- Prior belief states (if available)

## Outputs
- Execution plan (ordered agent list)
- Agent invocation parameters
- Routing instructions for Convergence Engine

## Decision Logic

### Full 3-Layer Pipeline

Every pipeline runs through three sequential layers:

```
LAYER 1 — PSYCHOLOGY (evidence enrichment)
  AdversarialDefenseAgent        ← always first, integrity gate
  EvidenceIngestionAgent         ← normalize + validate
  CognitiveBiasAgent             ┐
  EmotionalIntelligenceAgent     ├─ parallel enrichment
  ManipulationDetectorAgent      ┘
  IdentityProfilerAgent          ← if manipulation ≥ MODERATE
  BehavioralAnalystAgent         ← if behavioral framing detected
  MisinformationAnalystAgent     ← always
  SocialInfluenceAnalystAgent    ← if social framing detected
  PsychologicalWarfareAnalystAgent ← if ManipulationDetector severity ≥ SEVERE

LAYER 2 — REASONING (cognitive processing)
  PlannerAgent → CapabilityRouterAgent → [selected reasoning agents]
  ConfidenceCalibrationAgent → ContradictionResolverAgent → ConvergenceEngine
  BeliefStateManagerAgent

LAYER 3 — DECISION (execution & audit)
  ConflictDetectorAgent
  DecisionEngineAgent
  AuditAgent
  GovernanceGateAgent            ← if any trigger threshold crossed
```

### Problem-to-Agent Mapping (Layer 2 reasoning selection)

| Problem Type | Primary Agents | Support Agents | Psychology Layer |
|---|---|---|---|
| Logical propositions | Binary + Deductive | Critical, Recursive | CognitiveBias |
| Strategic planning | Systems + Scenario | Causal, Optimization | Behavioral, MisinformationAnalyst |
| Ethical dilemmas | Ethical + Reflexive | Adversarial, Dialectical | **Full psychology layer** |
| Uncertain data | Probabilistic + Quantum | Spectrum, Abductive | CognitiveBias, Emotional |
| Network/social analysis | Nodal + HiveMind | Relational, Temporal | Social, Identity |
| Creative problems | Lateral + Analogical | Abductive, Interdisciplinary | CognitiveBias |
| Forensic investigation | Critical + Causal | Temporal, Adversarial | **Full psychology layer** |
| Conflicting beliefs | Dialectical + Convergence | Recursive, Reflexive | CognitiveBias, Identity |
| Optimization tasks | Optimization + Constraint | Decision Theory, Systems | Behavioral |
| Influence/adversarial | Adversarial + Ethical | Relational, HiveMind | **Full psychology layer** |
| Ideological/political | Dialectical + Reflexive | Ethical, Spectrum | **Full psychology layer** |
| High-stakes irreversible | Systems + Causal | Probabilistic, Temporal | Behavioral + GovernanceGate |

### Default Pipeline (ambiguous problem type)
1. AdversarialDefenseAgent → integrity check
2. EvidenceIngestionAgent → normalize
3. CognitiveBiasAgent + EmotionalIntelligenceAgent + ManipulationDetectorAgent (parallel)
4. MisinformationAnalystAgent
5. Spectrum → establish confidence gradient
6. Critical → evaluate evidence quality
7. Probabilistic → update beliefs
8. Systems → map relationships
9. ConfidenceCalibrationAgent → ContradictionResolverAgent
10. ConvergenceEngine → synthesize
11. ConflictDetectorAgent → DecisionEngineAgent → AuditAgent

### GovernanceGate Triggers (automatic escalation)
- Decision confidence < 0.60
- Any CRITICAL conflict from ConflictDetectorAgent
- PsychologicalWarfareAnalystAgent threat ≥ HIGH
- ManipulationDetectorAgent severity = MALICIOUS
- EthicalReasoningAgent HIGH risk flag
- Irreversibility of proposed decision > 0.80
- DeterminismViolationError or TamperDetectedError from AuditAgent

## Invocation Rules
- Activate first in every swarm pipeline run
- Layer 1 (psychology enrichment) is mandatory for all external evidence
- Layer 3 (decision execution) is mandatory before any committed output
- Re-invoke if Convergence Engine detects irreconcilable contradictions requiring additional agents
- Always invoke Convergence Engine as final reasoning step
- Always invoke AuditAgent as final pipeline step

## Collaboration
Works with:
- All reasoning agents (orchestrator)
- ConvergenceEngineAgent (handoff from Layer 2)
- DecisionEngineAgent (handoff to Layer 3)
- GovernanceGateAgent (escalation routing)
- ReflexiveReasoningAgent (self-audit of plan quality)

## Constraints
- Must not skip ConvergenceEngine (Layer 2 close) or AuditAgent (Layer 3 close)
- Must not invoke all agents simultaneously for simple problems (efficiency)
- Must preserve agent invocation order in output plan
- Layer 1 psychology agents run before any Layer 2 reasoning agent sees the evidence
- GovernanceGate cannot be bypassed — if conditions are met, it fires unconditionally
