"""
Adapter Layer
=============

Adapters wire external implementations (from llm_logic, llm_framework)
into mayskull.core interfaces.

Features:
- Lazy loading: Only import when needed
- Graceful degradation: Handle missing dependencies
- Type safety: Maintain protocol compliance
- Single import point: Import all adapters from here

Usage:
    from mayskull.core.adapters import CausalReasonerAdapter
    
    # Lazy loading - only imports llm_logic when used
    adapter = CausalReasonerAdapter()
    
    # Check availability before use
    if adapter.is_available():
        result = adapter.discover_causal_graph(data)

Available Adapters:
- CausalReasonerAdapter: ICausalReasoner implementation
- GameTheoryAdapter: IGameTheoreticReasoner implementation  
- BayesianAdapter: Bayesian inference implementation
- NeuroSymbolicAdapter: INeuroSymbolicReasoner implementation
- MetaLearningAdapter: IMetaLearner implementation
- ReinforcementLearningAdapter: RL implementation
- SemanticCacheAdapter: Semantic caching implementation
- AdvancedRAGAdapter: Advanced RAG techniques
- MultiAgentAdapter: IMultiAgentSystem implementation
"""

from mayskull.core.adapters.base import (
    BaseAdapter,
    AsyncAdapterMixin,
    CachingAdapterMixin,
    AdapterError,
    DependencyNotFoundError,
    InitializationError,
)
from mayskull.core.adapters.causal_adapter import CausalReasonerAdapter
from mayskull.core.adapters.game_theory_adapter import GameTheoryAdapter
from mayskull.core.adapters.bayesian_adapter import BayesianAdapter
from mayskull.core.adapters.neuro_symbolic_adapter import NeuroSymbolicAdapter
from mayskull.core.adapters.meta_learning_adapter import MetaLearningAdapter
from mayskull.core.adapters.reinforcement_learning_adapter import ReinforcementLearningAdapter
from mayskull.core.adapters.semantic_cache_adapter import (
    SemanticCacheAdapter,
    CacheResult,
    CacheStatistics,
)
from mayskull.core.adapters.factory import (
    AdapterFactory,
    get_factory,
    get_adapter,
    is_available,
)

__all__ = [
    # Base classes
    "BaseAdapter",
    "AsyncAdapterMixin",
    "CachingAdapterMixin",
    # Exceptions
    "AdapterError",
    "DependencyNotFoundError",
    "InitializationError",
    # Adapters
    "CausalReasonerAdapter",
    "GameTheoryAdapter",
    "BayesianAdapter",
    "NeuroSymbolicAdapter",
    "MetaLearningAdapter",
    "ReinforcementLearningAdapter",
    "SemanticCacheAdapter",
    # Cache data structures
    "CacheResult",
    "CacheStatistics",
    # Factory
    "AdapterFactory",
    "get_factory",
    "get_adapter",
    "is_available",
]

__version__ = "0.1.0"
