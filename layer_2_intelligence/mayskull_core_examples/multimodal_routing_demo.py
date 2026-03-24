"""
Multimodal Integration - Quick Start Demo

Simplified integration example using existing MaySkull components.
"""

from mayskull.cognition.multimodal import (
    ModalRouter,
    ModalityClassifier,
    CapabilityMatcher,
    ModalFallback,
    ContentType,
    RoutingStrategy,
    RoutingConfig,
    CapabilityRequirement,
    ProviderCapability
)


def demo_multimodal_routing():
    """Demonstrate multimodal routing capabilities."""
    print("=" * 60)
    print("MULTIMODAL ROUTING DEMO")
    print("=" * 60)
    
    # Create components
    classifier = ModalityClassifier()
    router = ModalRouter()
    fallback = ModalFallback()
    
    # Example 1: Text-only content
    print("\n1. Text-only request:")
    decision = router.route("Explain quantum physics")
    print(f"   Selected provider: {decision.selected_provider.name}")
    print(f"   Match score: {decision.match_score:.2f}")
    print(f"   Reasoning: {decision.reasoning}")
    
    # Example 2: Image content (simulated)
    print("\n2. Image request:")
    image_bytes = b"\x89PNG\r\n\x1a\n" + b"fake_image" * 100
    classification = classifier.classify(image_bytes, "image/png")
    print(f"   Primary modality: {classification.primary_modality.content_type.value}")
    print(f"   Requires vision: {classification.requires_vision}")
    print(f"   Is multimodal: {classification.is_multimodal}")
    
    # Example 3: Routing with cost constraint
    print("\n3. Cost-optimized routing:")
    decision = router.route(
        content="Summarize this text",
        config=RoutingConfig(
            strategy=RoutingStrategy.LOWEST_COST,
            max_cost_per_1k=0.01
        )
    )
    print(f"   Selected provider: {decision.selected_provider.name}")
    print(f"   Match score: {decision.match_score:.2f}")
    
    # Example 4: Fallback handling
    print("\n4. Fallback plan:")
    plan = fallback.create_plan(
        classification=classification,
        supported_modalities={ContentType.TEXT}
    )
    print(f"   Conversions needed: {len(plan.conversions)}")
    print(f"   Acceptable: {plan.is_acceptable}")
    print(f"   Estimated quality: {plan.estimated_quality:.2f}")
    print(f"   Has information loss: {plan.has_information_loss}")
    
    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)


def demo_capability_matching():
    """Demonstrate provider capability matching."""
    print("\n" + "=" * 60)
    print("CAPABILITY MATCHING DEMO")
    print("=" * 60)
    
    matcher = CapabilityMatcher()
    
    # Example 1: Image understanding
    print("\n1. Find providers for image understanding:")
    requirement = CapabilityRequirement(
        required_capabilities={ProviderCapability.IMAGE_UNDERSTANDING},
        required_modalities={ContentType.IMAGE},
        optional_capabilities=set(),
        min_max_tokens=1000,
        prefer_streaming=False,
        prefer_function_calling=False
    )
    matches = matcher.find_matching_providers(requirement)
    print(f"   Found {len(matches)} providers")
    for provider, score in matches[:3]:
        print(f"   - {provider.name} (score: {score:.2f})")
    
    # Example 2: Multi-modal capability
    print("\n2. Find providers supporting text + image:")
    requirement = CapabilityRequirement(
        required_capabilities={ProviderCapability.TEXT_GENERATION, ProviderCapability.IMAGE_UNDERSTANDING},
        required_modalities={ContentType.TEXT, ContentType.IMAGE},
        optional_capabilities=set(),
        min_max_tokens=1000,
        prefer_streaming=False,
        prefer_function_calling=False
    )
    matches = matcher.find_matching_providers(requirement)
    print(f"   Found {len(matches)} multi-modal providers")
    for provider, score in matches[:2]:
        print(f"   - {provider.name} (score: {score:.2f})")
    
    # Example 3: Check specific provider
    print("\n3. Check GPT-4 Vision capabilities:")
    gpt4v = matcher.get_provider("gpt-4-vision-preview")
    if gpt4v:
        print(f"   Name: {gpt4v.name}")
        print(f"   Capabilities: {len(gpt4v.capabilities)} capabilities")
        print(f"   Max tokens: {gpt4v.max_tokens} tokens")
        print(f"   Cost per 1K: ${gpt4v.cost_per_1k_tokens:.4f}")
        print(f"   Streaming: {gpt4v.supports_streaming}")
    
    print("\n" + "=" * 60)


def demo_classification():
    """Demonstrate content classification."""
    print("\n" + "=" * 60)
    print("CONTENT CLASSIFICATION DEMO")
    print("=" * 60)
    
    classifier = ModalityClassifier()
    
    # Test different content types
    test_cases = [
        ("Hello world", "text/plain", "Plain text"),
        (b"\x89PNG\r\n\x1a\n" + b"data" * 50, "image/png", "PNG image"),
        (b"RIFF" + b"audio" * 50, "audio/wav", "WAV audio"),
        (b"video" + b"data" * 50, "video/mp4", "MP4 video"),
    ]
    
    for content, mime, description in test_cases:
        print(f"\n{description}:")
        result = classifier.classify(content, mime)
        print(f"   Primary: {result.primary_modality.content_type.value}")
        print(f"   Requires vision: {result.requires_vision}")
        print(f"   Features: {len(result.primary_modality.features)}")


def run_all_demos():
    """Run all demonstration examples."""
    print("\n" + "#" * 60)
    print("# MULTIMODAL SYSTEM DEMOS")
    print("# Using existing MaySkull Phase 3.3 components")
    print("#" * 60)
    
    try:
        demo_multimodal_routing()
        demo_capability_matching()
        demo_classification()
        
        print("\n" + "#" * 60)
        print("# ALL DEMOS COMPLETED")
        print("#" * 60 + "\n")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_demos()
