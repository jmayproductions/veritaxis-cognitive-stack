# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Model Router
# ═══════════════════════════════════════════════════════════════════════════════

"""
Model router.

Routes requests to appropriate AI models.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ModelCapability(Enum):
    """Model capabilities."""
    REASONING = "reasoning"
    CODE_GENERATION = "code_generation"
    ANALYSIS = "analysis"
    EMBEDDING = "embedding"
    VISION = "vision"
    MULTIMODAL = "multimodal"


class ModelTier(Enum):
    """Model tiers."""
    FRONTIER = "frontier"
    STANDARD = "standard"
    FAST = "fast"
    EDGE = "edge"


@dataclass
class ModelEndpoint:
    """Model endpoint."""
    id: str
    name: str
    tier: ModelTier
    capabilities: List[ModelCapability]
    endpoint: str
    max_tokens: int = 4096
    latency_ms: float = 0.0
    cost_per_token: float = 0.0
    available: bool = True


@dataclass
class ModelRoute:
    """Model routing decision."""
    id: str
    request_type: str
    selected_model: str
    fallback_models: List[str]
    reason: str
    created_at: datetime = field(default_factory=datetime.now)


class ModelRouter:
    """
    Model router.
    
    Routes requests to appropriate AI models.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._models: Dict[str, ModelEndpoint] = {}
        self._routes: Dict[str, ModelRoute] = {}
        
        # Routing preferences
        self._prefer_fast = False
        self._prefer_cheap = False
        self._max_latency_ms = 5000
        
        # Statistics
        self._stats = {
            "routes_created": 0,
            "model_switches": 0,
        }
    
    def register_model(
        self,
        model_id: str,
        name: str,
        tier: ModelTier,
        capabilities: List[ModelCapability],
        endpoint: str,
        max_tokens: int = 4096,
        latency_ms: float = 100.0,
        cost_per_token: float = 0.001,
    ) -> ModelEndpoint:
        """Register model endpoint."""
        model = ModelEndpoint(
            id=model_id,
            name=name,
            tier=tier,
            capabilities=capabilities,
            endpoint=endpoint,
            max_tokens=max_tokens,
            latency_ms=latency_ms,
            cost_per_token=cost_per_token,
        )
        
        self._models[model_id] = model
        
        return model
    
    def route(
        self,
        request_type: str,
        required_capability: Optional[ModelCapability] = None,
        min_tier: Optional[ModelTier] = None,
        max_latency_ms: Optional[float] = None,
    ) -> ModelRoute:
        """Route request to best model."""
        candidates = self._find_candidates(
            required_capability,
            min_tier,
            max_latency_ms or self._max_latency_ms,
        )
        
        if not candidates:
            # No suitable model - use any available
            candidates = [m for m in self._models.values() if m.available]
        
        # Score and sort candidates
        scored = [(self._score_model(m), m) for m in candidates]
        scored.sort(key=lambda x: x[0], reverse=True)
        
        if not scored:
            # Create route with no model
            route = ModelRoute(
                id=f"mroute-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                request_type=request_type,
                selected_model="",
                fallback_models=[],
                reason="no_models_available",
            )
        else:
            selected = scored[0][1]
            fallbacks = [m.id for _, m in scored[1:4]]  # Top 3 fallbacks
            
            route = ModelRoute(
                id=f"mroute-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                request_type=request_type,
                selected_model=selected.id,
                fallback_models=fallbacks,
                reason=f"best_match_tier_{selected.tier.value}",
            )
        
        self._routes[route.id] = route
        self._stats["routes_created"] += 1
        
        return route
    
    def _find_candidates(
        self,
        required_capability: Optional[ModelCapability],
        min_tier: Optional[ModelTier],
        max_latency_ms: float,
    ) -> List[ModelEndpoint]:
        """Find candidate models."""
        candidates = []
        
        tier_order = [ModelTier.FRONTIER, ModelTier.STANDARD, ModelTier.FAST, ModelTier.EDGE]
        
        for model in self._models.values():
            if not model.available:
                continue
            
            if model.latency_ms > max_latency_ms:
                continue
            
            if required_capability and required_capability not in model.capabilities:
                continue
            
            if min_tier:
                model_tier_idx = tier_order.index(model.tier)
                min_tier_idx = tier_order.index(min_tier)
                if model_tier_idx > min_tier_idx:
                    continue
            
            candidates.append(model)
        
        return candidates
    
    def _score_model(
        self,
        model: ModelEndpoint,
    ) -> float:
        """Score model for routing."""
        tier_scores = {
            ModelTier.FRONTIER: 4.0,
            ModelTier.STANDARD: 3.0,
            ModelTier.FAST: 2.0,
            ModelTier.EDGE: 1.0,
        }
        
        score = tier_scores.get(model.tier, 1.0)
        
        # Adjust for preferences
        if self._prefer_fast:
            score += (5000 - model.latency_ms) / 1000
        
        if self._prefer_cheap:
            score += (1 - model.cost_per_token) * 10
        
        return score
    
    def fallback(
        self,
        route_id: str,
    ) -> Optional[str]:
        """Get next fallback model."""
        if route_id not in self._routes:
            return None
        
        route = self._routes[route_id]
        
        if not route.fallback_models:
            return None
        
        # Pop first fallback
        next_model = route.fallback_models.pop(0)
        route.selected_model = next_model
        
        self._stats["model_switches"] += 1
        
        return next_model
    
    def set_available(
        self,
        model_id: str,
        available: bool,
    ) -> Dict[str, Any]:
        """Set model availability."""
        if model_id not in self._models:
            return {"updated": False, "reason": "not_found"}
        
        self._models[model_id].available = available
        
        return {"updated": True, "model_id": model_id, "available": available}
    
    def update_latency(
        self,
        model_id: str,
        latency_ms: float,
    ) -> Dict[str, Any]:
        """Update model latency."""
        if model_id not in self._models:
            return {"updated": False, "reason": "not_found"}
        
        self._models[model_id].latency_ms = latency_ms
        
        return {"updated": True, "model_id": model_id}
    
    def get_model(
        self,
        model_id: str,
    ) -> Optional[ModelEndpoint]:
        """Get model by ID."""
        return self._models.get(model_id)
    
    def list_models(
        self,
        capability: Optional[ModelCapability] = None,
        tier: Optional[ModelTier] = None,
    ) -> List[ModelEndpoint]:
        """List models with filters."""
        models = list(self._models.values())
        
        if capability:
            models = [m for m in models if capability in m.capabilities]
        
        if tier:
            models = [m for m in models if m.tier == tier]
        
        return models
    
    def set_preferences(
        self,
        prefer_fast: bool = False,
        prefer_cheap: bool = False,
    ) -> None:
        """Set routing preferences."""
        self._prefer_fast = prefer_fast
        self._prefer_cheap = prefer_cheap
    
    def get_stats(self) -> Dict[str, Any]:
        """Get router statistics."""
        return {
            "node_id": self._node_id,
            "registered_models": len(self._models),
            "available_models": len([m for m in self._models.values() if m.available]),
            **self._stats,
        }
