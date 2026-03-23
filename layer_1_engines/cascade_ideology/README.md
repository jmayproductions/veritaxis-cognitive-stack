# Cascade Ideology Models

**Layer 1 Engines** — Social influence cascade models for ideological belief propagation.

## Overview

This module implements network-based cascade models that simulate how ideological beliefs spread through social networks. Unlike linear political scales, these models capture the complex dynamics of influence, thresholds, and network topology.

## Systems

### 1. Linear Threshold Model (LTM)
**File**: `ltm_metrics.py`  
**Class**: `LTMBasedIdeologyMetrics`

**Core Algorithm**: Deterministic threshold-based activation
- Node `v` activates when weighted influence from active neighbors exceeds threshold `θ_v`
- Formula: `Σ(u∈N(v), u active) w(u,v) ≥ θ_v`
- **Use case**: Cumulative social pressure (e.g., belief adoption requiring multiple endorsements)

**Methods**:
- `run_ltm(graph, thresholds)` — Simulate LTM cascade (10 steps, NDlib)
- `coherence_score()` — 0.4×stability + 0.3×(1/entropy) + 0.3×balance
- `temporal_embedding_drift(dynamic_graphs)` — TGN + BERT embeddings, cosine drift
- `centrality_metrics()` — LTM centrality, PageRank, flow centrality
- `frame_salience(discourse_graph)` — Salient frames via cascade sizes + RWC
- `polarization_index(ideology_vectors)` — 0.5×(1/cut) + 0.5×distance

**Dependencies**: NetworkX, NDlib, torch_geometric_temporal, transformers, community

---

### 2. Independent Cascade Model (ICM)
**File**: `icm_metrics.py`  
**Class**: `ICMBasedIdeologyMetrics`

**Core Algorithm**: Probabilistic edge-based activation
- When node `u` activates, it attempts to activate neighbor `v` with probability `p_u,v`
- Independent attempts per edge (stochastic cascades)
- **Use case**: Viral, event-driven belief spread (e.g., viral X posts)

**Methods**:
- `run_icm(graph, probabilities)` — Simulate ICM cascade (10 steps, NDlib)
- `coherence_score()` — Cascade reach, cascade entropy, structural balance
- `temporal_embedding_drift(dynamic_graphs)` — TGN with ICM cascade features
- `centrality_metrics()` — ICM centrality, PageRank, flow centrality
- `frame_salience(discourse_graph)` — ICM cascades + flow + RWC
- `polarization_index(ideology_vectors)` — Cascade resistance + embedding distances

**Dependencies**: NetworkX, NDlib, torch_geometric_temporal, transformers, community

---

## Usage Example

```python
import networkx as nx
from layer_1_engines.cascade_ideology import LTMBasedIdeologyMetrics, ICMBasedIdeologyMetrics

# Build belief-actor network
G = nx.DiGraph()
G.add_edge('actor1', 'actor2', weight=0.7)  # Influence strength
G.add_edge('actor2', 'actor3', weight=0.5)

# LTM: Deterministic threshold model
ltm = LTMBasedIdeologyMetrics(belief_graph=G)
cascade_sizes, iterations = ltm.run_ltm(G, thresholds={'actor1': 0.3, 'actor2': 0.5, 'actor3': 0.4})
coherence = ltm.coherence_score()
centrality = ltm.centrality_metrics()

# ICM: Probabilistic cascade model
icm = ICMBasedIdeologyMetrics(belief_graph=G)
cascade_sizes, iterations = icm.run_icm(G, probabilities={('actor1', 'actor2'): 0.2})
polarization = icm.polarization_index(ideology_vectors)
```

## Installation

```bash
pip install networkx ndlib torch torch-geometric torch-geometric-temporal transformers python-louvain scipy numpy
```

## References

- **NDlib**: Epidemic Models Library ([ndlib.readthedocs.io](https://ndlib.readthedocs.io))
- **Linear Threshold Model**: Granovetter (1978), "Threshold Models of Collective Behavior"
- **Independent Cascade Model**: Kempe et al. (2003), "Maximizing the Spread of Influence"

## Integration

Part of the Veritaxis Cognitive Stack — ideology modeling replaces linear scales with network-driven cascade dynamics.

**Related Modules**:
- `layer_1_engines/entropy_ideology/` — Entropy-based complexity metrics
- `layer_2_intelligence/geo_pol/` — Geopolitical integration
- `layer_2_intelligence/psych_module/` — Psychological framing

---

**Version**: 1.0.0  
**Phase**: 25-B Group 4  
**Status**: Production-ready ✅
