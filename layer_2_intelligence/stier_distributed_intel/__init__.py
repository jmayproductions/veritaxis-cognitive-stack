# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════════════
# Federated Cognition · Mesh Intelligence · Sovereign AI Network Layer
# ═══════════════════════════════════════════════════════════════════════════════

"""
S_TIER_DISTRIBUTED_INTELLIGENCE

Not distributed compute. Distributed intelligence.
Not microservices. Cognitive nodes.
Not clustering. Federation.

This is the network layer for sovereign AI infrastructure.
"""

__version__ = "1.0.0"
__codename__ = "COGNITIVE_MESH"

__all__ = ["__version__", "__codename__"]

try:
    from .core import (
        NetworkEngine,
        FederationEngine,
        MeshEngine,
        RoutingEngine,
        DiscoveryEngine,
        SynchronizationEngine,
        CoordinationEngine,
        ResilienceEngine,
    )
    __all__.extend([
        "NetworkEngine", "FederationEngine", "MeshEngine", "RoutingEngine",
        "DiscoveryEngine", "SynchronizationEngine", "CoordinationEngine", "ResilienceEngine",
    ])
except ImportError:
    pass
