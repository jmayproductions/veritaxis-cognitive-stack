"""
Provider Capability Matching

Maps provider capabilities to modality requirements.
Enables intelligent provider selection based on modality needs.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Set
from enum import Enum

from .modal_classifier import ContentType, ModalityFeatures


class ProviderCapability(Enum):
    """Capabilities supported by LLM providers."""
    # Text capabilities
    TEXT_GENERATION = "text_generation"
    TEXT_COMPLETION = "text_completion"
    TEXT_EMBEDDING = "text_embedding"
    
    # Vision capabilities
    IMAGE_UNDERSTANDING = "image_understanding"
    IMAGE_GENERATION = "image_generation"
    VIDEO_UNDERSTANDING = "video_understanding"
    
    # Audio capabilities
    AUDIO_TRANSCRIPTION = "audio_transcription"
    AUDIO_GENERATION = "audio_generation"
    SPEECH_TO_TEXT = "speech_to_text"
    TEXT_TO_SPEECH = "text_to_speech"
    
    # Advanced capabilities
    FUNCTION_CALLING = "function_calling"
    JSON_MODE = "json_mode"
    STREAMING = "streaming"
    EMBEDDINGS = "embeddings"


@dataclass
class ProviderProfile:
    """Profile of a provider's capabilities."""
    provider_id: str
    name: str
    capabilities: Set[ProviderCapability]
    supported_modalities: Set[ContentType]
    max_tokens: int
    supports_streaming: bool
    supports_function_calling: bool
    cost_per_1k_tokens: float
    metadata: Dict[str, any]
    
    def supports(self, capability: ProviderCapability) -> bool:
        """Check if provider supports a capability."""
        return capability in self.capabilities
    
    def supports_modality(self, modality: ContentType) -> bool:
        """Check if provider supports a modality."""
        return modality in self.supported_modalities
    
    def supports_all(self, capabilities: Set[ProviderCapability]) -> bool:
        """Check if provider supports all given capabilities."""
        return capabilities.issubset(self.capabilities)


@dataclass
class CapabilityRequirement:
    """Requirements for handling a request."""
    required_capabilities: Set[ProviderCapability]
    required_modalities: Set[ContentType]
    optional_capabilities: Set[ProviderCapability]
    min_max_tokens: int
    prefer_streaming: bool
    prefer_function_calling: bool
    
    def is_satisfied_by(self, profile: ProviderProfile) -> bool:
        """Check if provider satisfies all requirements."""
        # Check required capabilities
        if not profile.supports_all(self.required_capabilities):
            return False
        
        # Check required modalities
        if not all(profile.supports_modality(m) for m in self.required_modalities):
            return False
        
        # Check max tokens
        if profile.max_tokens < self.min_max_tokens:
            return False
        
        return True
    
    def score_match(self, profile: ProviderProfile) -> float:
        """
        Score how well provider matches requirements.
        
        Returns:
            Score from 0.0 to 1.0, where 1.0 is perfect match
        """
        if not self.is_satisfied_by(profile):
            return 0.0
        
        score = 0.0
        weight_total = 0.0
        
        # Required capabilities (weight: 0.4)
        if self.required_capabilities:
            score += 0.4
            weight_total += 0.4
        
        # Required modalities (weight: 0.4)
        if self.required_modalities:
            score += 0.4
            weight_total += 0.4
        
        # Optional capabilities (weight: 0.1)
        if self.optional_capabilities:
            optional_support = sum(
                1 for cap in self.optional_capabilities
                if profile.supports(cap)
            )
            optional_ratio = optional_support / len(self.optional_capabilities)
            score += 0.1 * optional_ratio
            weight_total += 0.1
        
        # Preferences (weight: 0.1)
        preference_score = 0.0
        if self.prefer_streaming and profile.supports_streaming:
            preference_score += 0.5
        if self.prefer_function_calling and profile.supports_function_calling:
            preference_score += 0.5
        score += 0.1 * preference_score
        weight_total += 0.1
        
        return score / weight_total if weight_total > 0 else 0.0


class CapabilityMatcher:
    """
    Matches provider capabilities to request requirements.
    
    Maintains a registry of provider capabilities and matches them
    against modality requirements to select optimal providers.
    
    Example:
        matcher = CapabilityMatcher()
        
        # Register providers
        matcher.register_provider(ProviderProfile(
            provider_id="gpt-4-vision",
            name="GPT-4 Vision",
            capabilities={
                ProviderCapability.TEXT_GENERATION,
                ProviderCapability.IMAGE_UNDERSTANDING
            },
            supported_modalities={ContentType.TEXT, ContentType.IMAGE},
            max_tokens=4096,
            supports_streaming=True,
            supports_function_calling=True,
            cost_per_1k_tokens=0.03,
            metadata={}
        ))
        
        # Match requirements
        req = CapabilityRequirement(
            required_capabilities={ProviderCapability.IMAGE_UNDERSTANDING},
            required_modalities={ContentType.IMAGE},
            optional_capabilities=set(),
            min_max_tokens=2000,
            prefer_streaming=True,
            prefer_function_calling=False
        )
        
        matches = matcher.find_matching_providers(req)
        best = matcher.get_best_match(req)
    """
    
    def __init__(self):
        """Initialize capability matcher."""
        self._providers: Dict[str, ProviderProfile] = {}
        self._load_default_providers()
    
    def register_provider(self, profile: ProviderProfile):
        """
        Register a provider profile.
        
        Args:
            profile: Provider profile to register
        """
        self._providers[profile.provider_id] = profile
    
    def unregister_provider(self, provider_id: str):
        """
        Unregister a provider.
        
        Args:
            provider_id: ID of provider to unregister
        """
        self._providers.pop(provider_id, None)
    
    def get_provider(self, provider_id: str) -> Optional[ProviderProfile]:
        """
        Get provider profile by ID.
        
        Args:
            provider_id: Provider ID
        
        Returns:
            Provider profile or None if not found
        """
        return self._providers.get(provider_id)
    
    def list_providers(
        self,
        capability: Optional[ProviderCapability] = None,
        modality: Optional[ContentType] = None
    ) -> List[ProviderProfile]:
        """
        List all registered providers with optional filters.
        
        Args:
            capability: Filter by capability
            modality: Filter by modality support
        
        Returns:
            List of matching provider profiles
        """
        providers = list(self._providers.values())
        
        if capability:
            providers = [p for p in providers if p.supports(capability)]
        
        if modality:
            providers = [p for p in providers if p.supports_modality(modality)]
        
        return providers
    
    def find_matching_providers(
        self,
        requirement: CapabilityRequirement,
        min_score: float = 0.5
    ) -> List[tuple[ProviderProfile, float]]:
        """
        Find providers matching requirements.
        
        Args:
            requirement: Capability requirements
            min_score: Minimum match score (0.0 to 1.0)
        
        Returns:
            List of (provider, score) tuples, sorted by score descending
        """
        matches = []
        
        for profile in self._providers.values():
            score = requirement.score_match(profile)
            if score >= min_score:
                matches.append((profile, score))
        
        # Sort by score descending
        matches.sort(key=lambda x: x[1], reverse=True)
        
        return matches
    
    def get_best_match(
        self,
        requirement: CapabilityRequirement
    ) -> Optional[ProviderProfile]:
        """
        Get best matching provider.
        
        Args:
            requirement: Capability requirements
        
        Returns:
            Best matching provider or None if no match
        """
        matches = self.find_matching_providers(requirement, min_score=0.0)
        if not matches:
            return None
        
        return matches[0][0]
    
    def create_requirement_from_modalities(
        self,
        modalities: Set[ContentType],
        features: Set[ModalityFeatures],
        min_tokens: int = 2000,
        prefer_streaming: bool = False
    ) -> CapabilityRequirement:
        """
        Create capability requirement from modality info.
        
        Args:
            modalities: Required modalities
            features: Detected features
            min_tokens: Minimum required max tokens
            prefer_streaming: Whether to prefer streaming
        
        Returns:
            Capability requirement
        """
        required_capabilities = {ProviderCapability.TEXT_GENERATION}
        optional_capabilities = set()
        
        # Map modalities to capabilities
        if ContentType.IMAGE in modalities:
            required_capabilities.add(ProviderCapability.IMAGE_UNDERSTANDING)
        
        if ContentType.VIDEO in modalities:
            required_capabilities.add(ProviderCapability.VIDEO_UNDERSTANDING)
        
        if ContentType.AUDIO in modalities:
            if ModalityFeatures.SPEECH in features:
                required_capabilities.add(ProviderCapability.AUDIO_TRANSCRIPTION)
            else:
                required_capabilities.add(ProviderCapability.AUDIO_TRANSCRIPTION)
        
        # Add optional capabilities
        optional_capabilities.add(ProviderCapability.FUNCTION_CALLING)
        optional_capabilities.add(ProviderCapability.STREAMING)
        
        return CapabilityRequirement(
            required_capabilities=required_capabilities,
            required_modalities=modalities,
            optional_capabilities=optional_capabilities,
            min_max_tokens=min_tokens,
            prefer_streaming=prefer_streaming,
            prefer_function_calling=False
        )
    
    def _load_default_providers(self):
        """Load default provider profiles."""
        # OpenAI GPT-4 Vision
        self.register_provider(ProviderProfile(
            provider_id="gpt-4-vision-preview",
            name="GPT-4 Vision Preview",
            capabilities={
                ProviderCapability.TEXT_GENERATION,
                ProviderCapability.IMAGE_UNDERSTANDING,
                ProviderCapability.FUNCTION_CALLING,
                ProviderCapability.JSON_MODE,
                ProviderCapability.STREAMING
            },
            supported_modalities={ContentType.TEXT, ContentType.IMAGE},
            max_tokens=4096,
            supports_streaming=True,
            supports_function_calling=True,
            cost_per_1k_tokens=0.03,
            metadata={"provider": "openai", "version": "gpt-4-vision-preview"}
        ))
        
        # OpenAI GPT-4 Turbo
        self.register_provider(ProviderProfile(
            provider_id="gpt-4-turbo",
            name="GPT-4 Turbo",
            capabilities={
                ProviderCapability.TEXT_GENERATION,
                ProviderCapability.IMAGE_UNDERSTANDING,
                ProviderCapability.FUNCTION_CALLING,
                ProviderCapability.JSON_MODE,
                ProviderCapability.STREAMING
            },
            supported_modalities={ContentType.TEXT, ContentType.IMAGE},
            max_tokens=4096,
            supports_streaming=True,
            supports_function_calling=True,
            cost_per_1k_tokens=0.01,
            metadata={"provider": "openai", "version": "gpt-4-turbo"}
        ))
        
        # OpenAI GPT-3.5 Turbo (text only)
        self.register_provider(ProviderProfile(
            provider_id="gpt-3.5-turbo",
            name="GPT-3.5 Turbo",
            capabilities={
                ProviderCapability.TEXT_GENERATION,
                ProviderCapability.FUNCTION_CALLING,
                ProviderCapability.JSON_MODE,
                ProviderCapability.STREAMING
            },
            supported_modalities={ContentType.TEXT},
            max_tokens=4096,
            supports_streaming=True,
            supports_function_calling=True,
            cost_per_1k_tokens=0.0015,
            metadata={"provider": "openai", "version": "gpt-3.5-turbo"}
        ))
        
        # Claude 3 Opus (vision)
        self.register_provider(ProviderProfile(
            provider_id="claude-3-opus",
            name="Claude 3 Opus",
            capabilities={
                ProviderCapability.TEXT_GENERATION,
                ProviderCapability.IMAGE_UNDERSTANDING,
                ProviderCapability.FUNCTION_CALLING,
                ProviderCapability.STREAMING
            },
            supported_modalities={ContentType.TEXT, ContentType.IMAGE},
            max_tokens=4096,
            supports_streaming=True,
            supports_function_calling=True,
            cost_per_1k_tokens=0.015,
            metadata={"provider": "anthropic", "version": "claude-3-opus"}
        ))
        
        # Claude 3 Sonnet (vision)
        self.register_provider(ProviderProfile(
            provider_id="claude-3-sonnet",
            name="Claude 3 Sonnet",
            capabilities={
                ProviderCapability.TEXT_GENERATION,
                ProviderCapability.IMAGE_UNDERSTANDING,
                ProviderCapability.FUNCTION_CALLING,
                ProviderCapability.STREAMING
            },
            supported_modalities={ContentType.TEXT, ContentType.IMAGE},
            max_tokens=4096,
            supports_streaming=True,
            supports_function_calling=True,
            cost_per_1k_tokens=0.003,
            metadata={"provider": "anthropic", "version": "claude-3-sonnet"}
        ))
        
        # Gemini Pro Vision
        self.register_provider(ProviderProfile(
            provider_id="gemini-pro-vision",
            name="Gemini Pro Vision",
            capabilities={
                ProviderCapability.TEXT_GENERATION,
                ProviderCapability.IMAGE_UNDERSTANDING,
                ProviderCapability.VIDEO_UNDERSTANDING,
                ProviderCapability.FUNCTION_CALLING,
                ProviderCapability.STREAMING
            },
            supported_modalities={ContentType.TEXT, ContentType.IMAGE, ContentType.VIDEO},
            max_tokens=2048,
            supports_streaming=True,
            supports_function_calling=True,
            cost_per_1k_tokens=0.00025,
            metadata={"provider": "google", "version": "gemini-pro-vision"}
        ))
        
        # Whisper (audio transcription)
        self.register_provider(ProviderProfile(
            provider_id="whisper-1",
            name="Whisper",
            capabilities={
                ProviderCapability.AUDIO_TRANSCRIPTION,
                ProviderCapability.SPEECH_TO_TEXT
            },
            supported_modalities={ContentType.AUDIO},
            max_tokens=0,  # Not applicable
            supports_streaming=False,
            supports_function_calling=False,
            cost_per_1k_tokens=0.006,
            metadata={"provider": "openai", "version": "whisper-1"}
        ))
