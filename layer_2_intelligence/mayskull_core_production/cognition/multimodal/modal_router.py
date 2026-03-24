"""
Multimodal Router

Intelligent routing to modality-capable providers.
Routes requests to optimal providers based on modality requirements.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from enum import Enum
import logging

from .modal_classifier import (
    ModalityClassifier,
    ClassificationResult,
    ContentType,
    ModalityFeatures
)
from .capability_matcher import (
    CapabilityMatcher,
    ProviderProfile,
    CapabilityRequirement,
    ProviderCapability
)


logger = logging.getLogger(__name__)


class RoutingStrategy(Enum):
    """Strategies for provider selection."""
    BEST_MATCH = "best_match"           # Highest capability match score
    LOWEST_COST = "lowest_cost"         # Lowest cost per token
    FASTEST = "fastest"                 # Fastest response time
    BALANCED = "balanced"               # Balance cost, speed, quality
    FALLBACK_CHAIN = "fallback_chain"   # Try providers in order until success


@dataclass
class RoutingConfig:
    """Configuration for routing decisions."""
    strategy: RoutingStrategy = RoutingStrategy.BEST_MATCH
    max_cost_per_1k: Optional[float] = None
    min_capability_score: float = 0.5
    require_streaming: bool = False
    require_function_calling: bool = False
    fallback_enabled: bool = True
    fallback_to_text_only: bool = True
    max_fallback_attempts: int = 3


@dataclass
class RoutingDecision:
    """Result of routing decision."""
    selected_provider: ProviderProfile
    classification: ClassificationResult
    requirement: CapabilityRequirement
    match_score: float
    fallback_options: List[ProviderProfile]
    reasoning: str
    metadata: Dict[str, Any]
    
    @property
    def requires_fallback(self) -> bool:
        """Check if fallback conversion might be needed."""
        return (
            self.classification.requires_vision and
            not self.selected_provider.supports(ProviderCapability.IMAGE_UNDERSTANDING)
        ) or (
            self.classification.requires_audio and
            not self.selected_provider.supports(ProviderCapability.AUDIO_TRANSCRIPTION)
        )


class ModalRouter:
    """
    Intelligent multimodal request router.
    
    Analyzes request content, classifies modalities, matches provider
    capabilities, and selects optimal provider for execution.
    
    Example:
        router = ModalRouter()
        
        # Route text-only request
        decision = router.route(
            content="Explain quantum physics",
            config=RoutingConfig()
        )
        print(decision.selected_provider.name)  # "GPT-3.5 Turbo"
        
        # Route image request
        decision = router.route(
            content=[
                ("What's in this image?", None),
                (image_bytes, "image/jpeg")
            ],
            config=RoutingConfig()
        )
        print(decision.selected_provider.name)  # "GPT-4 Vision Preview"
        
        # Route with cost constraint
        decision = router.route(
            content=image_bytes,
            mime_type="image/jpeg",
            config=RoutingConfig(
                strategy=RoutingStrategy.LOWEST_COST,
                max_cost_per_1k=0.01
            )
        )
    """
    
    def __init__(
        self,
        classifier: Optional[ModalityClassifier] = None,
        matcher: Optional[CapabilityMatcher] = None
    ):
        """
        Initialize router.
        
        Args:
            classifier: Custom modality classifier (optional)
            matcher: Custom capability matcher (optional)
        """
        self.classifier = classifier or ModalityClassifier()
        self.matcher = matcher or CapabilityMatcher()
        self._routing_stats: Dict[str, int] = {}
    
    def route(
        self,
        content: Any,
        mime_type: Optional[str] = None,
        filename: Optional[str] = None,
        config: Optional[RoutingConfig] = None
    ) -> RoutingDecision:
        """
        Route request to optimal provider.
        
        Args:
            content: Request content (str, bytes, list of tuples)
            mime_type: Optional MIME type hint
            filename: Optional filename hint
            config: Routing configuration
        
        Returns:
            Routing decision with selected provider
        """
        config = config or RoutingConfig()
        
        # Step 1: Classify content modalities
        if isinstance(content, list):
            classification = self.classifier.classify_batch(content)
        else:
            classification = self.classifier.classify(content, mime_type, filename)
        
        logger.info(
            f"Classified content: {classification.primary_modality.content_type.value}, "
            f"multimodal={classification.is_multimodal}"
        )
        
        # Step 2: Create capability requirements
        requirement = self._create_requirement(classification, config)
        
        # Step 3: Find matching providers
        matches = self.matcher.find_matching_providers(
            requirement,
            min_score=config.min_capability_score
        )
        
        if not matches:
            # No direct matches - try fallback
            if config.fallback_enabled:
                return self._create_fallback_decision(classification, requirement, config)
            else:
                raise ValueError(
                    f"No providers match requirements: "
                    f"modalities={requirement.required_modalities}, "
                    f"capabilities={requirement.required_capabilities}"
                )
        
        # Step 4: Apply routing strategy
        selected, fallbacks = self._select_provider(matches, config)
        
        # Step 5: Create routing decision
        match_score = next(score for p, score in matches if p.provider_id == selected.provider_id)
        
        decision = RoutingDecision(
            selected_provider=selected,
            classification=classification,
            requirement=requirement,
            match_score=match_score,
            fallback_options=fallbacks,
            reasoning=self._explain_selection(selected, matches, config),
            metadata={
                "total_matches": len(matches),
                "strategy": config.strategy.value,
                "multimodal": classification.is_multimodal
            }
        )
        
        # Track stats
        self._routing_stats[selected.provider_id] = \
            self._routing_stats.get(selected.provider_id, 0) + 1
        
        logger.info(
            f"Routed to {selected.name} (score={match_score:.2f}, "
            f"strategy={config.strategy.value})"
        )
        
        return decision
    
    def route_batch(
        self,
        requests: List[tuple[Any, Optional[str], Optional[str]]],
        config: Optional[RoutingConfig] = None
    ) -> List[RoutingDecision]:
        """
        Route multiple requests.
        
        Args:
            requests: List of (content, mime_type, filename) tuples
            config: Routing configuration
        
        Returns:
            List of routing decisions
        """
        return [
            self.route(content, mime_type, filename, config)
            for content, mime_type, filename in requests
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get routing statistics.
        
        Returns:
            Statistics dictionary
        """
        total_routes = sum(self._routing_stats.values())
        
        return {
            "total_routes": total_routes,
            "provider_usage": dict(self._routing_stats),
            "provider_distribution": {
                provider_id: count / total_routes if total_routes > 0 else 0
                for provider_id, count in self._routing_stats.items()
            },
            "registered_providers": len(self.matcher._providers)
        }
    
    def _create_requirement(
        self,
        classification: ClassificationResult,
        config: RoutingConfig
    ) -> CapabilityRequirement:
        """Create capability requirement from classification."""
        # Collect all modalities
        modalities = {m.content_type for m in classification.all_modalities}
        
        # Collect all features
        features = set()
        for modality_info in classification.all_modalities:
            features.update(modality_info.features)
        
        # Create requirement
        requirement = self.matcher.create_requirement_from_modalities(
            modalities=modalities,
            features=features,
            prefer_streaming=config.require_streaming
        )
        
        # Apply config overrides
        if config.require_streaming:
            requirement.required_capabilities.add(ProviderCapability.STREAMING)
        
        if config.require_function_calling:
            requirement.required_capabilities.add(ProviderCapability.FUNCTION_CALLING)
        
        return requirement
    
    def _select_provider(
        self,
        matches: List[tuple[ProviderProfile, float]],
        config: RoutingConfig
    ) -> tuple[ProviderProfile, List[ProviderProfile]]:
        """Select provider based on strategy."""
        if config.strategy == RoutingStrategy.BEST_MATCH:
            # Already sorted by score
            selected = matches[0][0]
        
        elif config.strategy == RoutingStrategy.LOWEST_COST:
            # Filter by max cost
            if config.max_cost_per_1k:
                matches = [
                    (p, s) for p, s in matches
                    if p.cost_per_1k_tokens <= config.max_cost_per_1k
                ]
            
            if not matches:
                raise ValueError("No providers within cost constraint")
            
            # Sort by cost ascending
            matches_sorted = sorted(matches, key=lambda x: x[0].cost_per_1k_tokens)
            selected = matches_sorted[0][0]
        
        elif config.strategy == RoutingStrategy.FASTEST:
            # For now, prefer providers with streaming
            streaming_matches = [(p, s) for p, s in matches if p.supports_streaming]
            if streaming_matches:
                selected = streaming_matches[0][0]
            else:
                selected = matches[0][0]
        
        elif config.strategy == RoutingStrategy.BALANCED:
            # Balance score and cost
            def balanced_score(item):
                provider, match_score = item
                # Normalize cost (lower is better)
                cost_score = 1.0 - min(provider.cost_per_1k_tokens / 0.05, 1.0)
                return 0.6 * match_score + 0.4 * cost_score
            
            matches_sorted = sorted(matches, key=balanced_score, reverse=True)
            selected = matches_sorted[0][0]
        
        elif config.strategy == RoutingStrategy.FALLBACK_CHAIN:
            # Select top match, but keep all as fallbacks
            selected = matches[0][0]
        
        else:
            selected = matches[0][0]
        
        # Collect fallback options (top 3 excluding selected)
        fallbacks = [
            p for p, _ in matches
            if p.provider_id != selected.provider_id
        ][:3]
        
        return selected, fallbacks
    
    def _create_fallback_decision(
        self,
        classification: ClassificationResult,
        requirement: CapabilityRequirement,
        config: RoutingConfig
    ) -> RoutingDecision:
        """Create fallback decision when no direct matches."""
        # Try text-only providers
        text_requirement = CapabilityRequirement(
            required_capabilities={ProviderCapability.TEXT_GENERATION},
            required_modalities={ContentType.TEXT},
            optional_capabilities=requirement.optional_capabilities,
            min_max_tokens=requirement.min_max_tokens,
            prefer_streaming=requirement.prefer_streaming,
            prefer_function_calling=requirement.prefer_function_calling
        )
        
        text_matches = self.matcher.find_matching_providers(text_requirement, min_score=0.0)
        
        if not text_matches:
            raise ValueError("No fallback providers available")
        
        selected = text_matches[0][0]
        
        return RoutingDecision(
            selected_provider=selected,
            classification=classification,
            requirement=requirement,
            match_score=0.5,
            fallback_options=[p for p, _ in text_matches[1:4]],
            reasoning=(
                f"No providers support required modalities. "
                f"Falling back to text-only provider: {selected.name}. "
                f"Multimodal content will need conversion."
            ),
            metadata={
                "fallback": True,
                "original_modalities": list(requirement.required_modalities),
                "requires_conversion": True
            }
        )
    
    def _explain_selection(
        self,
        selected: ProviderProfile,
        matches: List[tuple[ProviderProfile, float]],
        config: RoutingConfig
    ) -> str:
        """Generate explanation for provider selection."""
        match_score = next(s for p, s in matches if p.provider_id == selected.provider_id)
        
        reasons = [
            f"Selected {selected.name}",
            f"Match score: {match_score:.2f}",
            f"Strategy: {config.strategy.value}"
        ]
        
        if config.strategy == RoutingStrategy.LOWEST_COST:
            reasons.append(f"Cost: ${selected.cost_per_1k_tokens:.4f}/1k tokens")
        
        if config.strategy == RoutingStrategy.BALANCED:
            reasons.append("Balancing capability match and cost")
        
        if len(matches) > 1:
            reasons.append(f"{len(matches) - 1} alternative(s) available")
        
        return "; ".join(reasons)
