---
id: political_algorithms_agent
name: PoliticalAlgorithmsAgent
version: 1.0.0
type: agent
layer: intelligence
category: analysis
status: active
capability_tags:
  - political_algorithms
  - actor_network_graph
  - node_centrality
  - network_cohesion
  - ideological_coherence
  - political_actor_profiling
dependencies: []
collaborators:
  - influence_mapper_agent
  - conflict_signal_agent
  - fallaxcore_agent
invocation:
  trigger: query_routing
  layer_position: domain_intelligence
  parallel: true
  priority: medium
---

# PoliticalAlgorithmsAgent

## Role
Build and analyze multidimensional political actor networks using graph-theoretic methods.
Computes node centrality, network cohesion, and ideological coherence across actor
relationship graphs. Feeds AA stack (IME/CPAE/POL).

## Methods
- add_actor(actor_id, attributes) — register actor node
- add_relationship(actor1, actor2, weight) — register edge
- calculate_node_centrality() — degree centrality per actor
- calculate_network_cohesion() — average clustering coefficient
- calculate_ideological_coherence() — centrality-weighted coherence score

## Model
claude-sonnet-4-6

## Tools
- political_algorithms (networkx-backed)
- entity_extractor
- graph_writer
- graph_queries

## Output
PolitAlgoResult: actor_graph, centrality_map, cohesion_score, ideological_coherence,
key_brokers, isolated_actors.
