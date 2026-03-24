"""
Multimodal Routing

Intelligent routing to modality-capable providers with automatic fallback.

This module provides:
- Automatic modality detection from content
- Provider capability matching
- Intelligent routing to optimal providers
- Graceful fallback for unsupported modalities

Example:
    from mayskull.cognition.multimodal import ModalRouter, RoutingConfig, RoutingStrategy
    
    # Initialize router
    router = ModalRouter()
    
    # Route text-only request
    decision = router.route("Explain quantum physics")
    print(decision.selected_provider.name)  # "GPT-3.5 Turbo"
    
    # Route image request
    with open("image.jpg", "rb") as f:
        image_bytes = f.read()
    
    decision = router.route(
        content=[("What's in this image?", None), (image_bytes, "image/jpeg")],
        config=RoutingConfig(strategy=RoutingStrategy.BEST_MATCH)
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
    
    # Handle unsupported modalities with fallback
    from mayskull.cognition.multimodal import ModalFallback
    
    fallback = ModalFallback()
    plan = fallback.create_plan(
        classification=decision.classification,
        supported_modalities={ContentType.TEXT}
    )
    
    if plan.is_acceptable:
        converted_text = fallback.execute_plan(plan)
        # Use converted_text with text-only model
"""

from .modal_classifier import (
    ModalityClassifier,
    ClassificationResult,
    ModalityInfo,
    ModalityFeatures,
    ContentType
)

from .capability_matcher import (
    CapabilityMatcher,
    ProviderProfile,
    ProviderCapability,
    CapabilityRequirement
)

from .modal_router import (
    ModalRouter,
    RoutingDecision,
    RoutingStrategy,
    RoutingConfig
)

from .modal_fallback import (
    ModalFallback,
    FallbackPlan,
    ConversionResult,
    ConversionStrategy
)

# Re-export from core submodule for convenience
from .core.image_processor import ImageProcessor

__all__ = [
    # Classifier
    "ModalityClassifier",
    "ClassificationResult",
    "ModalityInfo",
    "ModalityFeatures",
    "ContentType",
    
    # Capability Matching
    "CapabilityMatcher",
    "ProviderProfile",
    "ProviderCapability",
    "CapabilityRequirement",
    
    # Router
    "ModalRouter",
    "RoutingDecision",
    "RoutingStrategy",
    "RoutingConfig",
    
    # Fallback
    "ModalFallback",
    "FallbackPlan",
    "ConversionResult",
    "ConversionStrategy",
    
    # Core processors (re-exported from .core)
    "ImageProcessor",
]


# Version info
__version__ = "1.0.0"
__author__ = "MaySkull Core Team"
__description__ = "Intelligent multimodal routing for MaySkull"
