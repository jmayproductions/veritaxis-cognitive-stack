"""
Model Router - Intelligent Routing for LLM Requests.

Routes requests to optimal model/provider based on:
- Task requirements (speed, quality, cost)
- Model capabilities and specializations
- Current load and availability
- Budget constraints

Extracted from: llm_logic/intent_router.py, llm_logic/conditional_routing.py
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable

logger = logging.getLogger(__name__)


class RoutingStrategy(Enum):
    """Routing strategy options."""
    
    COST_OPTIMIZED = "cost_optimized"      # Minimize cost
    QUALITY_FIRST = "quality_first"         # Maximize quality
    SPEED_FIRST = "speed_first"             # Minimize latency
    BALANCED = "balanced"                   # Balance all factors
    CAPABILITY_MATCH = "capability_match"   # Match task to model capabilities


@dataclass
class ModelProfile:
    """Profile of a model's capabilities and characteristics."""
    
    provider: str
    model: str
    
    # Capabilities
    max_tokens: int = 4096
    supports_vision: bool = False
    supports_function_calling: bool = False
    supports_json_mode: bool = False
    
    # Performance characteristics
    avg_latency_ms: float = 1000
    quality_score: float = 0.8  # 0-1 scale
    
    # Cost (per 1M tokens)
    input_cost_per_m: float = 1.0
    output_cost_per_m: float = 2.0
    
    # Specializations
    specializations: List[str] = field(default_factory=list)
    # e.g., ["code", "math", "creative", "analysis", "multilingual"]


@dataclass
class RouteDecision:
    """Result of routing decision."""
    
    provider: str
    model: str
    score: float
    reasoning: str
    alternatives: List[Dict[str, Any]] = field(default_factory=list)


class ModelRouter:
    """
    Intelligent router for LLM requests.
    
    Routes requests to the optimal model/provider combination
    based on task requirements, model capabilities, and constraints.
    
    Example:
        router = ModelRouter(strategy=RoutingStrategy.BALANCED)
        
        decision = await router.route(request)
        print(f"Routed to {decision.provider}/{decision.model}")
        print(f"Reasoning: {decision.reasoning}")
    """
    
    # Default model profiles
    DEFAULT_PROFILES: Dict[str, ModelProfile] = {
        "gpt-4o": ModelProfile(
            provider="openai",
            model="gpt-4o",
            max_tokens=128000,
            supports_vision=True,
            supports_function_calling=True,
            supports_json_mode=True,
            avg_latency_ms=800,
            quality_score=0.95,
            input_cost_per_m=2.50,
            output_cost_per_m=10.00,
            specializations=["analysis", "code", "creative", "math"],
        ),
        "gpt-4o-mini": ModelProfile(
            provider="openai",
            model="gpt-4o-mini",
            max_tokens=128000,
            supports_vision=True,
            supports_function_calling=True,
            supports_json_mode=True,
            avg_latency_ms=400,
            quality_score=0.85,
            input_cost_per_m=0.15,
            output_cost_per_m=0.60,
            specializations=["general", "code"],
        ),
        "claude-3-5-sonnet-20241022": ModelProfile(
            provider="anthropic",
            model="claude-3-5-sonnet-20241022",
            max_tokens=200000,
            supports_vision=True,
            supports_function_calling=True,
            supports_json_mode=True,
            avg_latency_ms=900,
            quality_score=0.96,
            input_cost_per_m=3.00,
            output_cost_per_m=15.00,
            specializations=["analysis", "code", "creative", "safety"],
        ),
        "claude-3-haiku-20240307": ModelProfile(
            provider="anthropic",
            model="claude-3-haiku-20240307",
            max_tokens=200000,
            supports_vision=True,
            supports_function_calling=True,
            supports_json_mode=False,
            avg_latency_ms=300,
            quality_score=0.80,
            input_cost_per_m=0.25,
            output_cost_per_m=1.25,
            specializations=["general", "speed"],
        ),
        "gemini-1.5-pro": ModelProfile(
            provider="google",
            model="gemini-1.5-pro",
            max_tokens=2000000,
            supports_vision=True,
            supports_function_calling=True,
            supports_json_mode=True,
            avg_latency_ms=1000,
            quality_score=0.92,
            input_cost_per_m=1.25,
            output_cost_per_m=5.00,
            specializations=["long_context", "multimodal", "analysis"],
        ),
        "gemini-1.5-flash": ModelProfile(
            provider="google",
            model="gemini-1.5-flash",
            max_tokens=1000000,
            supports_vision=True,
            supports_function_calling=True,
            supports_json_mode=True,
            avg_latency_ms=400,
            quality_score=0.85,
            input_cost_per_m=0.075,
            output_cost_per_m=0.30,
            specializations=["speed", "long_context", "general"],
        ),
    }
    
    def __init__(
        self,
        strategy: RoutingStrategy = RoutingStrategy.BALANCED,
        model_profiles: Optional[Dict[str, ModelProfile]] = None,
        custom_scorer: Optional[Callable] = None,
    ):
        self.strategy = strategy
        self.profiles = model_profiles or self.DEFAULT_PROFILES.copy()
        self.custom_scorer = custom_scorer
        
        # Strategy weights
        self._weights = self._get_strategy_weights(strategy)
    
    def _get_strategy_weights(self, strategy: RoutingStrategy) -> Dict[str, float]:
        """Get scoring weights for strategy."""
        weights = {
            RoutingStrategy.COST_OPTIMIZED: {
                "cost": 0.7,
                "quality": 0.2,
                "speed": 0.1,
            },
            RoutingStrategy.QUALITY_FIRST: {
                "cost": 0.1,
                "quality": 0.7,
                "speed": 0.2,
            },
            RoutingStrategy.SPEED_FIRST: {
                "cost": 0.2,
                "quality": 0.2,
                "speed": 0.6,
            },
            RoutingStrategy.BALANCED: {
                "cost": 0.33,
                "quality": 0.34,
                "speed": 0.33,
            },
            RoutingStrategy.CAPABILITY_MATCH: {
                "cost": 0.2,
                "quality": 0.3,
                "speed": 0.2,
                "capability": 0.3,
            },
        }
        return weights.get(strategy, weights[RoutingStrategy.BALANCED])
    
    async def route(self, request: Any) -> RouteDecision:
        """
        Route request to optimal model/provider.
        
        Args:
            request: GatewayRequest with task details and requirements
        
        Returns:
            RouteDecision with selected model and reasoning
        """
        # Extract task hints
        task_type = getattr(request, "task_type", None)
        quality_req = getattr(request, "quality_requirement", "standard")
        priority = getattr(request, "priority", "normal")
        
        # Score each model
        scored_models = []
        for model_key, profile in self.profiles.items():
            score, reasons = self._score_model(
                profile=profile,
                task_type=task_type,
                quality_req=quality_req,
                priority=priority,
                request=request,
            )
            scored_models.append({
                "provider": profile.provider,
                "model": profile.model,
                "score": score,
                "reasons": reasons,
            })
        
        # Sort by score
        scored_models.sort(key=lambda x: x["score"], reverse=True)
        
        if not scored_models:
            # Fallback to default
            return RouteDecision(
                provider="openai",
                model="gpt-4o-mini",
                score=0.5,
                reasoning="No models available, using default",
            )
        
        best = scored_models[0]
        alternatives = scored_models[1:4]  # Top 3 alternatives
        
        return RouteDecision(
            provider=best["provider"],
            model=best["model"],
            score=best["score"],
            reasoning="; ".join(best["reasons"]),
            alternatives=[
                {"provider": a["provider"], "model": a["model"], "score": a["score"]}
                for a in alternatives
            ],
        )
    
    def _score_model(
        self,
        profile: ModelProfile,
        task_type: Optional[str],
        quality_req: str,
        priority: str,
        request: Any,
    ) -> tuple[float, List[str]]:
        """Score a model for the given request."""
        scores = []
        reasons = []
        
        # Cost score (inverse - lower cost = higher score)
        avg_cost = (profile.input_cost_per_m + profile.output_cost_per_m) / 2
        max_cost = 15.0  # Reference max cost
        cost_score = 1.0 - (avg_cost / max_cost)
        scores.append(("cost", cost_score))
        
        # Quality score
        quality_score = profile.quality_score
        if quality_req == "high":
            quality_score *= 1.2  # Boost high-quality models
        elif quality_req == "fast":
            quality_score *= 0.8  # De-emphasize quality for fast requests
        quality_score = min(1.0, quality_score)
        scores.append(("quality", quality_score))
        
        # Speed score (inverse latency)
        max_latency = 2000  # Reference max latency
        speed_score = 1.0 - (profile.avg_latency_ms / max_latency)
        speed_score = max(0.0, speed_score)
        
        # Boost for high priority
        if priority in ("high", "critical"):
            speed_score *= 1.2
        speed_score = min(1.0, speed_score)
        scores.append(("speed", speed_score))
        
        # Capability match
        if task_type and self.strategy == RoutingStrategy.CAPABILITY_MATCH:
            if task_type in profile.specializations:
                capability_score = 1.0
                reasons.append(f"Specialized for {task_type}")
            else:
                capability_score = 0.5
            scores.append(("capability", capability_score))
        
        # Custom scoring
        if self.custom_scorer:
            custom_score = self.custom_scorer(profile, request)
            scores.append(("custom", custom_score))
        
        # Calculate weighted score
        total_score = 0.0
        for score_type, score in scores:
            weight = self._weights.get(score_type, 0.0)
            total_score += score * weight
        
        # Add reasoning
        if cost_score > 0.8:
            reasons.append("Cost-effective")
        if quality_score > 0.9:
            reasons.append("High quality")
        if speed_score > 0.8:
            reasons.append("Fast response")
        
        return total_score, reasons
    
    def add_model_profile(self, key: str, profile: ModelProfile) -> None:
        """Add or update a model profile."""
        self.profiles[key] = profile
    
    def set_strategy(self, strategy: RoutingStrategy) -> None:
        """Change routing strategy."""
        self.strategy = strategy
        self._weights = self._get_strategy_weights(strategy)


class IntentRouter:
    """
    Route requests based on detected intent.
    
    Analyzes the user's message to determine the type of task
    and routes to the most appropriate model.
    """
    
    # Intent patterns
    INTENT_PATTERNS = {
        "code": ["code", "function", "program", "debug", "implement", "script"],
        "math": ["calculate", "equation", "solve", "mathematical", "compute"],
        "creative": ["write", "story", "poem", "creative", "imagine", "generate"],
        "analysis": ["analyze", "explain", "summarize", "compare", "evaluate"],
        "translation": ["translate", "convert to", "in spanish", "in french"],
        "classification": ["classify", "categorize", "which type", "identify"],
    }
    
    # Intent to specialization mapping
    INTENT_SPECIALIZATIONS = {
        "code": ["code"],
        "math": ["math", "analysis"],
        "creative": ["creative"],
        "analysis": ["analysis"],
        "translation": ["multilingual"],
        "classification": ["general"],
    }
    
    def __init__(self, model_router: Optional[ModelRouter] = None):
        self.model_router = model_router or ModelRouter(
            strategy=RoutingStrategy.CAPABILITY_MATCH
        )
    
    def detect_intent(self, message: str) -> str:
        """Detect the primary intent from message content."""
        message_lower = message.lower()
        
        intent_scores = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            score = sum(1 for p in patterns if p in message_lower)
            if score > 0:
                intent_scores[intent] = score
        
        if not intent_scores:
            return "general"
        
        return max(intent_scores, key=intent_scores.get)
    
    async def route_by_intent(self, message: str) -> RouteDecision:
        """Route based on detected intent."""
        intent = self.detect_intent(message)
        
        # Create a mock request with task type
        class MockRequest:
            task_type = intent
            quality_requirement = "standard"
            priority = "normal"
        
        decision = await self.model_router.route(MockRequest())
        
        return RouteDecision(
            provider=decision.provider,
            model=decision.model,
            score=decision.score,
            reasoning=f"Intent: {intent}; {decision.reasoning}",
            alternatives=decision.alternatives,
        )


__all__ = [
    "ModelRouter",
    "IntentRouter",
    "RoutingStrategy",
    "RouteDecision",
    "ModelProfile",
]
