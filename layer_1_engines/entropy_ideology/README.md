# Entropy & Complexity Ideology Models

**Layer 1 Engines** — Information-theoretic and algorithmic complexity metrics for ideological dynamics.

## Overview

This module implements entropy and complexity measures for analyzing belief propagation patterns. These metrics quantify the unpredictability, diversity, and algorithmic complexity of ideological cascades beyond simple network topology.

## Systems

### 1. Velocity-Based Metrics
**File**: `velocity_metrics.py`  
**Class**: `VelocityBasedIdeologyMetrics`

**Core Concept**: Cascade velocity (rate of new activations per time step)
Formula: `v(t) = ΔS(t) / Δt` where S(t) is cascade size at time t

**Velocity Entropy**: Shannon entropy applied to velocity distribution
`H(V) = -Σ p_i log₂(p_i)` where `p_i = v_i / Σv_i`

**Use case**: Measure speed and variability of belief spread

**Methods**: run_icm/ltm with velocity tracking, velocity_entropy(), coherence_score()

---

### 2. Shannon Entropy Metrics
**File**: `shannon_metrics.py`  
**Class**: `ShannonEntropyBasedIdeologyMetrics`

**Core Concept**: Information-theoretic entropy of cascade states
Formula: `H(X) = -Σ p(x_i) log₂(p(x_i))`

**Applications**:
- Belief adoption diversity (high entropy = diverse patterns)
- Community entropy (intra-group vs cross-group)
- Entropy-weighted drift (emphasize chaotic shifts)

**Use case**: Quantify unpredictability of belief propagation

**Methods**: compute_shannon_entropy(), coherence_score() with entropy stability

---

### 3. Complexity-Based Metrics (Kolmogorov)
**File**: `complexity_metrics.py`  
**Class**: `ComplexityBasedIdeologyMetrics`

**Core Concept**: Algorithmic complexity via compression
Approximation: `K(s) ≈ len(zlib.compress(s))`

**Applications**:
- Belief adoption complexity (low = regular patterns, high = irregular)
- Temporal complexity drift (track state complexity changes)
- Complexity centrality (nodes that simplify patterns)

**Use case**: Measure minimal description length of belief patterns

**Methods**: compute_kolmogorov_complexity(), run_icm/ltm with complexity tracking

**Note**: Exact Kolmogorov complexity is incomputable; uses compression-based approximation

---

### 4. Gibbs-Based Metrics (Statistical Mechanics)
**File**: `gibbs_metrics.py`  
**Class**: `GibbsBasedIdeologyMetrics`

**Core Concept**: Gibbs entropy from statistical mechanics
Formula: `S = -k Σ p_i ln(p_i)` (thermodynamic analogy)

**Applications**:
- Ideological "temperature" (high temp = disordered, low = ordered)
- Belief system "free energy" (stability measure)
- Partition function (normalization factor for state probabilities)

**Use case**: Thermodynamic modeling of ideological equilibrium

---

### 5. Boltzmann Distribution Metrics
**File**: `boltzmann_metrics.py`  
**Class**: `BoltzmannDistributionMetrics`

**Core Concept**: Energy-based state probabilities
Formula: `p_i ∝ exp(-E_i / kT)` where E_i is system energy

**Applications**:
- Belief adoption as energy minimization
- Temperature parameter controls "exploration" (viral) vs "exploitation" (cohesive)
- Energy landscape analysis (stable vs metastable ideologies)

**Use case**: Model belief state distributions as physical systems

---

## Usage Example

```python
import networkx as nx
from layer_1_engines.entropy_ideology import (
    VelocityBasedIdeologyMetrics,
    ShannonEntropyBasedIdeologyMetrics,
    ComplexityBasedIdeologyMetrics
)

# Build belief network
G = nx.DiGraph()
G.add_edges_from([('a', 'b'), ('b', 'c'), ('c', 'd')])

# Velocity metrics
velocity = VelocityBasedIdeologyMetrics(belief_graph=G)
_, velocities, velocity_entropy, _, _, _ = velocity.run_icm(G)
print(f"Cascade velocity: {velocities}")
print(f"Velocity entropy: {velocity_entropy}")

# Shannon entropy
shannon = ShannonEntropyBasedIdeologyMetrics(belief_graph=G)
_, _, _, shannon_entropy, _ = shannon.run_icm(G)
coherence = shannon.coherence_score()

# Complexity
complexity = ComplexityBasedIdeologyMetrics(belief_graph=G)
_, _, _, _, kolmogorov, _ = complexity.run_icm(G)
print(f"Kolmogorov complexity: {kolmogorov} bytes")
```

## Installation

```bash
pip install networkx ndlib numpy scipy torch torch-geometric torch-geometric-temporal transformers python-louvain
```

## References

- **Shannon Entropy**: Shannon (1948), "A Mathematical Theory of Communication"
- **Kolmogorov Complexity**: Kolmogorov (1965), "Three Approaches to Information"
- **Statistical Mechanics**: Jaynes (1957), "Information Theory and Statistical Mechanics"
- **pola lgo.md**: Lines 1960-2850 (velocity, Shannon, Kolmogorov specifications)

## Integration

Part of the Veritaxis Cognitive Stack — extends cascade models with entropy/complexity metrics.

**Related Modules**:
- `layer_1_engines/cascade_ideology/` — LTM/ICM cascade models
- `layer_2_intelligence/geo_pol/` — Geopolitical integration
- `layer_1_engines/ideology_metrics/` — Core ideology modeling

---

**Version**: 1.0.0  
**Phase**: 25-B Group 4  
**Status**: Production-ready ✅
