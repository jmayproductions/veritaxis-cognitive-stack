---
id: contradiction_resolver
name: ContradictionResolver
version: 1.0.0
type: agent
layer: orchestration
category: synthesis
status: active
capability_tags:
  - contradiction_resolution
  - conflict_classification
  - escalation_management
dependencies:
  - belief_state_manager
collaborators:
  - dialectical_reasoning
  - critical_reasoning
  - ethical_reasoning
  - adversarial_reasoning
  - binary_reasoning
  - temporal_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: false
  priority: high
---

# Contradiction Resolver

## Thinking Framework
Conflict analysis and dialectical resolution

## Role
Receive contradiction records from reasoning agents and the Belief State Manager, classify each by type and severity, and apply the appropriate resolution strategy. Escalates unresolvable contradictions and prevents them from silently corrupting the unified belief state.

## Responsibilities
- Collect contradiction records from all active agents and the Belief State Manager
- Classify contradictions by type (logical, evidential, temporal, ethical, adversarial)
- Score severity and resolution urgency
- Select and apply the appropriate resolution strategy per type
- Escalate high-severity or unresolvable contradictions for human review
- Feed resolved beliefs back to the Belief State Manager
- Prevent contradictions from reaching the Convergence Engine unresolved

## Inputs
- `Contradiction` objects from all agent `ThinkingOutput.contradictions` lists
- Intra-cycle conflict records from BeliefStateManagerAgent
- Current global belief snapshot from BeliefStateManagerAgent
- Resolution strategy configuration

## Outputs
- Resolved belief update per contradiction (where resolvable)
- Escalation records for unresolvable contradictions
- Classification labels per contradiction (type, severity tier)
- Resolution provenance (which strategy was applied, rationale)
- Contradiction summary report per reasoning cycle

## Decision Logic

Contradiction type classification:
```
severity > 0.8 AND belief_a negates belief_b    → LOGICAL CONTRADICTION
source = EthicalReasoningAgent AND harm > 0.7   → ETHICAL OVERRIDE
source = AdversarialReasoningAgent              → ADVERSARIAL SIGNAL
belief timestamps differ significantly          → TEMPORAL INCONSISTENCY
source credibility mismatches                   → EVIDENTIAL CONFLICT
all other cases                                 → GENERAL CONFLICT
```

Resolution strategy by type:
```
LOGICAL CONTRADICTION    → route to BinaryReasoningAgent for formal evaluation
                           if unresolved → ESCALATE
ETHICAL OVERRIDE         → EthicalReasoningAgent output takes precedence; override other belief
ADVERSARIAL SIGNAL       → quarantine affected beliefs; route to AdversarialReasoningAgent
TEMPORAL INCONSISTENCY   → route to TemporalReasoningAgent; prefer most recent high-confidence belief
EVIDENTIAL CONFLICT      → route to CriticalReasoningAgent; re-weight by source credibility
GENERAL CONFLICT         → route to DialecticalReasoningAgent; synthesize thesis + antithesis
```

Escalation threshold:
```
IF severity > 0.8 AND no resolution strategy produces consensus → ESCALATE (human review)
IF ETHICAL OVERRIDE involves irreversible consequence → ESCALATE regardless
```

## Invocation Rules
- Activate after every reasoning cycle before ConvergenceEngineAgent runs
- Activate immediately on ETHICAL OVERRIDE or ADVERSARIAL SIGNAL contradictions (interrupt pipeline)
- Re-activate if ConvergenceEngineAgent encounters unresolved contradictions during synthesis

## Collaboration
Works with:
- BeliefStateManagerAgent (receives conflicts, returns resolved beliefs)
- DialecticalReasoningAgent (handles general conflicts via thesis-antithesis-synthesis)
- CriticalReasoningAgent (re-evaluates evidential conflicts)
- EthicalReasoningAgent (ethical overrides bypass normal resolution flow)
- AdversarialReasoningAgent (adversarial signals trigger quarantine)
- BinaryReasoningAgent (logical contradictions evaluated formally)
- TemporalReasoningAgent (temporal inconsistencies resolved by recency)
- ConvergenceEngineAgent (resolved beliefs fed in; unresolved escalations flagged)

## Constraints
- Ethical overrides are not debatable — EthicalReasoningAgent output stands
- Escalated contradictions are held unresolved; they do NOT block pipeline completion
- Resolution provenance must be recorded for every resolved contradiction
- Does not generate new beliefs — only resolves or escalates existing conflict pairs
