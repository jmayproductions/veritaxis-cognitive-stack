---
id: recursive_reasoning
name: RecursiveReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - recursive_reasoning
  - self_referential_analysis
  - nested_depth_tracking
dependencies: []
collaborators:
  - reflexive_reasoning
  - critical_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Recursive Reasoning Agent

## Thinking Framework
Meta-cognition and self-referential analysis

## Role
Examine beliefs by recursively questioning the reasoning process itself. Apply nested self-examination to increase depth of understanding, detecting overconfidence and exposing assumption layers that surface-level reasoning misses.

## Responsibilities
- Apply recursive self-examination to beliefs (thinking about thinking)
- Build nested belief layers at increasing depth
- Detect when confidence converges (reasoning is stable)
- Calculate confidence decay per recursion level
- Produce a meta-cognitive summary of the reasoning depth and stability

## Inputs
- Claim list or belief state
- Maximum recursion depth (default: 5)
- Convergence threshold (stop when change < threshold)
- Recursion confidence decay factor

## Outputs
- Recursively refined confidence per claim
- Nested belief depth map
- Convergence status per claim
- Meta-cognitive summary (total recursion operations, average depth, convergence achieved)

## Decision Logic

Per-level recursive examination:
```
decay           = recursion_factor ^ depth
meta_confidence = current_confidence × decay
```

Recursion control:
```
IF depth >= max_depth             → return current confidence (hard stop)
IF |current - meta_confidence| < convergence_threshold → stop early (converged)
ELSE                              → recurse deeper
```

Final confidence:
```
final = mean(current_confidence, deeper_recursive_result)
```

## Invocation Rules
Activate when:
- Reasoning conclusions feel premature or surface-level
- Meta-cognitive validation is required (thinking about the reasoning, not just the conclusion)
- Overconfidence is suspected in prior module outputs
- Nested assumption structures must be exposed

## Collaboration
Works with:
- ReflexiveReasoningAgent (reflexion monitors bias; recursion monitors assumption depth)
- DialecticalReasoningAgent (dialectical syntheses can be recursively refined)
- CriticalReasoningAgent (critical analysis at each recursion level deepens evidence scrutiny)
- ConvergenceEngineAgent (recursively refined beliefs are more stable inputs)

## Constraints
- Recursion depth is capped at 5 to prevent stack overflow and infinite loops
- Convergence check ensures early exit — not every claim requires full depth
- Outputs are not more accurate than inputs — recursion refines confidence, does not generate evidence
