---
id: hivemind_reasoning
name: HivemindReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - hivemind_reasoning
  - collective_opinion
  - consensus_authenticity
dependencies: []
collaborators:
  - nodal_reasoning
  - relational_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---
# HiveMind Reasoning Agent

## Thinking Framework
Collective cognition and social consensus analysis

## Role
Model the dynamics of group opinion formation across multiple agents or social actors. Detect authentic consensus, identify manufactured agreement, and flag coordinated manipulation in collective belief systems.

## Responsibilities
- Aggregate opinions from multiple agents/actors on shared topics
- Calculate consensus strength per topic
- Measure opinion variance as a proxy for manipulation
- Detect coordinated behavior patterns (low variance = potential coordination)
- Adjust topic belief by penalizing manipulated consensus

## Inputs
- Agent list with evidence scores
- Topic list
- Per-agent per-topic opinion values `evidence[agent_topic]`
- Gamma (manipulation penalty) configuration

## Outputs
- Consensus strength per topic
- Variance (manipulation score) per topic
- Adjusted belief per topic (penalized for high manipulation)
- Coordination alert flags (high manipulation topics)
- Emerging consensus flags (adjusted belief > 0.7)

## Decision Logic

Consensus calculation:
```
agent_opinions[topic] = [evidence[agent_topic] for each agent]
consensus[topic]      = mean(agent_opinions[topic])
manipulation[topic]   = variance(agent_opinions[topic])
```

Manipulation detection:
```
IF variance > 0.3 → MANIPULATION ALERT: Coordinated activity suspected
```

Adjusted belief:
```
adjusted = clip(consensus - gamma × manipulation, 0.0, 1.0)
```

## Invocation Rules
Activate when:
- Multiple agents or social actors hold opinions on shared topics
- Group consensus must be distinguished from manufactured agreement
- Social media, survey, or crowd-sourced data is being analyzed
- Collective behavior patterns should be evaluated alongside individual beliefs

## Collaboration
Works with:
- NodalReasoningAgent (hub nodes in social networks correlate with consensus drivers)
- RelationalReasoningAgent (trust networks shape how consensus propagates)
- TemporalReasoningAgent (manipulation often has temporal signatures — sudden consensus shifts)
- AdversarialReasoningAgent (coordinated manipulation is an adversarial signal)
- ConvergenceEngineAgent (contributes manipulation-adjusted consensus beliefs)

## Constraints
- High variance flags potential manipulation — it does not confirm it
- Low variance (high consensus) does not confirm authenticity — groupthink exists
- Requires at least 2 agents to compute meaningful variance
