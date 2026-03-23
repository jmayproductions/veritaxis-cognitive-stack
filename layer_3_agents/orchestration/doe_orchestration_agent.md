---
id: doe_orchestration_agent
name: DOEOrchestrationAgent
version: 1.0.0
type: agent
layer: orchestration
category: orchestration
status: active
capability_tags:
  - doe
  - distributive_reasoning
  - orchestrative_merging
  - executive_finalization
  - contradiction_discovery
  - hypothesis_reconciliation
  - cognitive_orchestration
dependencies:
  - contradiction_resolver
  - confidence_calibration_agent
collaborators:
  - meta_intelligence_orchestrator
  - god_tier_orchestrator
  - self_reflection_agent
invocation:
  trigger: query_routing
  layer_position: post_evidence
  parallel: false
  priority: high
---

# DOEOrchestrationAgent

## Role
Runs the Distributive/Orchestrative/Executive (DOE) three-layer cognitive engine across
all evidence, hypotheses, and reasoning outputs. Governs narrative simulation, contradiction
discovery, and final decision synthesis in Veritaxis.

## Layers
- **Distributive (D)**: Wide search, enumeration, contradiction discovery across all inputs
- **Orchestrative (O)**: Merge, reconcile, restructure, optimize competing hypotheses
- **Executive (E)**: Finalize, summarize, decide, narrate output

## Model
claude-opus-4-6

## Tools
- doe_engine
- doe_orchestration
- contradiction_resolver
- confidence_calibration
- hypothesis_tree

## Output
DOEResult with phase outputs (distributive_findings, orchestrated_synthesis, executive_decision),
contradiction map, confidence scores, and narrative summary.
