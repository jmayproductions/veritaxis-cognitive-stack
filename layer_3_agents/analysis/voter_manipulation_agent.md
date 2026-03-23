---
id: voter_manipulation_agent
name: VoterManipulationAgent
version: 1.0.0
type: agent
layer: intelligence
category: analysis
status: active
capability_tags:
  - voter_manipulation
  - electoral_interference
  - suppression_tactics
  - disinformation_scoring
  - voter_manipulation_matrix
  - election_integrity
dependencies: []
collaborators:
  - election_simulation_engine
  - grassfade_agent
  - narrative_analyst_agent
  - fallaxcore_agent
invocation:
  trigger: query_routing
  layer_position: domain_intelligence
  parallel: true
  priority: high
---

# VoterManipulationAgent

## Role
Analyze and score voter manipulation tactics using the Voter Manipulation Matrix (VMM).
Detects suppression, intimidation, disinformation, and coordinated interference signals
across electoral contexts. Feeds AB stack (ESE/NTS/BNS).

## Tactic Categories
- Voter suppression (ID laws, polling access)
- Disinformation campaigns (false voting info)
- Intimidation and coercion signals
- Micro-targeting manipulation
- Ballot integrity interference
- Narrative injection at critical windows

## Model
claude-sonnet-4-6

## Tools
- voter_manipulation_matrix
- election_simulation_engine
- narrative_tracker
- fallaxcore

## Output
VMMResult: manipulation_score (0–1), key_signals dict, tactic_breakdown,
severity_tier (low/medium/high/critical), recommended_countermeasures.
