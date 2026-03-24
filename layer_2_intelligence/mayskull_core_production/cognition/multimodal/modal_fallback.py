"""
Multimodal Fallback

Graceful degradation and modality conversion when optimal providers unavailable.
Converts unsupported modalities to text descriptions for text-only models.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from enum import Enum
import base64
import logging

from .modal_classifier import (
    ClassificationResult,
    ContentType,
    ModalityInfo,
    ModalityFeatures
)


logger = logging.getLogger(__name__)


class ConversionStrategy(Enum):
    """Strategies for modality conversion."""
    DESCRIBE = "describe"           # Convert to text description
    EXTRACT_TEXT = "extract_text"   # Extract text from content (OCR, transcription)
    SUMMARIZE = "summarize"         # Summarize content as text
    METADATA = "metadata"           # Use metadata as text description
    DROP = "drop"                   # Drop unsupported modality


@dataclass
class ConversionResult:
    """Result of modality conversion."""
    original_modality: ModalityInfo
    converted_content: str
    strategy: ConversionStrategy
    quality_score: float
    information_loss: float
    metadata: Dict[str, Any]
    
    @property
    def is_acceptable(self) -> bool:
        """Check if conversion quality is acceptable."""
        return self.quality_score >= 0.5 and self.information_loss <= 0.7


@dataclass
class FallbackPlan:
    """Plan for handling unsupported modalities."""
    conversions: List[ConversionResult]
    final_content: str
    original_classification: ClassificationResult
    estimated_quality: float
    warnings: List[str]
    
    @property
    def has_information_loss(self) -> bool:
        """Check if plan involves information loss."""
        return any(c.information_loss > 0 for c in self.conversions)
    
    @property
    def is_acceptable(self) -> bool:
        """Check if fallback plan is acceptable."""
        return self.estimated_quality >= 0.5


class ModalFallback:
    """
    Graceful degradation for unsupported modalities.
    
    When optimal providers are unavailable, converts multimodal content
    to text representations that text-only models can process.
    
    Example:
        fallback = ModalFallback()
        
        # Convert image to text description
        plan = fallback.create_plan(
            classification=classification,
            supported_modalities={ContentType.TEXT}
        )
        
        if plan.is_acceptable:
            converted = fallback.execute_plan(plan)
            print(converted)  # "Image showing: [description]"
        
        # Convert audio to transcription
        plan = fallback.create_plan(
            classification=audio_classification,
            supported_modalities={ContentType.TEXT}
        )
        converted = fallback.execute_plan(plan)
    """
    
    def __init__(self):
        """Initialize fallback handler."""
        self._conversion_stats: Dict[str, int] = {}
    
    def create_plan(
        self,
        classification: ClassificationResult,
        supported_modalities: set[ContentType],
        preferred_strategy: ConversionStrategy = ConversionStrategy.DESCRIBE
    ) -> FallbackPlan:
        """
        Create fallback plan for unsupported modalities.
        
        Args:
            classification: Classification of original content
            supported_modalities: Modalities supported by target provider
            preferred_strategy: Preferred conversion strategy
        
        Returns:
            Fallback plan with conversions
        """
        conversions = []
        warnings = []
        
        # Process each modality
        for modality_info in classification.all_modalities:
            if modality_info.content_type not in supported_modalities:
                # Need to convert this modality
                conversion = self._plan_conversion(
                    modality_info,
                    preferred_strategy
                )
                conversions.append(conversion)
                
                if not conversion.is_acceptable:
                    warnings.append(
                        f"Low quality conversion for {modality_info.content_type.value}: "
                        f"quality={conversion.quality_score:.2f}, "
                        f"loss={conversion.information_loss:.2f}"
                    )
        
        # Estimate overall quality
        if conversions:
            avg_quality = sum(c.quality_score for c in conversions) / len(conversions)
            estimated_quality = avg_quality * 0.8  # Penalty for conversion
        else:
            estimated_quality = 1.0  # No conversions needed
        
        # Generate final content (will be completed in execute_plan)
        final_content = ""
        
        return FallbackPlan(
            conversions=conversions,
            final_content=final_content,
            original_classification=classification,
            estimated_quality=estimated_quality,
            warnings=warnings
        )
    
    def execute_plan(
        self,
        plan: FallbackPlan,
        content_map: Optional[Dict[ContentType, Any]] = None
    ) -> str:
        """
        Execute fallback plan and convert content.
        
        Args:
            plan: Fallback plan to execute
            content_map: Optional map of modality to actual content
        
        Returns:
            Converted text content
        """
        if not plan.conversions:
            # No conversions needed - extract text from original
            return self._extract_text_from_classification(plan.original_classification)
        
        parts = []
        
        # Add original text content if present
        for modality_info in plan.original_classification.all_modalities:
            if modality_info.content_type == ContentType.TEXT:
                text_content = content_map.get(ContentType.TEXT) if content_map else None
                if text_content:
                    parts.append(str(text_content))
        
        # Execute conversions
        for conversion in plan.conversions:
            try:
                content = content_map.get(conversion.original_modality.content_type) if content_map else None
                converted = self._execute_conversion(conversion, content)
                parts.append(converted)
                
                # Track stats
                strategy_key = f"{conversion.original_modality.content_type.value}_{conversion.strategy.value}"
                self._conversion_stats[strategy_key] = \
                    self._conversion_stats.get(strategy_key, 0) + 1
                
            except Exception as e:
                logger.error(f"Conversion failed: {e}")
                parts.append(
                    f"[{conversion.original_modality.content_type.value} content - conversion failed]"
                )
        
        # Combine parts
        final_content = "\n\n".join(parts)
        
        logger.info(
            f"Executed fallback plan: {len(plan.conversions)} conversion(s), "
            f"quality={plan.estimated_quality:.2f}"
        )
        
        return final_content
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get conversion statistics.
        
        Returns:
            Statistics dictionary
        """
        total_conversions = sum(self._conversion_stats.values())
        
        return {
            "total_conversions": total_conversions,
            "conversion_types": dict(self._conversion_stats),
            "conversion_distribution": {
                conv_type: count / total_conversions if total_conversions > 0 else 0
                for conv_type, count in self._conversion_stats.items()
            }
        }
    
    def _plan_conversion(
        self,
        modality_info: ModalityInfo,
        preferred_strategy: ConversionStrategy
    ) -> ConversionResult:
        """Plan conversion for a single modality."""
        content_type = modality_info.content_type
        
        # Determine best strategy
        if content_type == ContentType.IMAGE:
            strategy = ConversionStrategy.DESCRIBE
            quality = 0.6  # Images lose significant information in text
            loss = 0.7
        
        elif content_type == ContentType.AUDIO:
            if ModalityFeatures.SPEECH in modality_info.features:
                strategy = ConversionStrategy.EXTRACT_TEXT
                quality = 0.8  # Speech-to-text is high quality
                loss = 0.3
            else:
                strategy = ConversionStrategy.DESCRIBE
                quality = 0.4  # Non-speech audio hard to describe
                loss = 0.8
        
        elif content_type == ContentType.VIDEO:
            strategy = ConversionStrategy.SUMMARIZE
            quality = 0.5  # Videos lose temporal information
            loss = 0.8
        
        elif content_type == ContentType.DOCUMENT:
            strategy = ConversionStrategy.EXTRACT_TEXT
            quality = 0.9  # Documents convert well to text
            loss = 0.2
        
        else:
            strategy = ConversionStrategy.METADATA
            quality = 0.3
            loss = 0.9
        
        # Override with preferred strategy if applicable
        if preferred_strategy in self._get_applicable_strategies(content_type):
            strategy = preferred_strategy
        
        return ConversionResult(
            original_modality=modality_info,
            converted_content="",  # Will be filled in execute
            strategy=strategy,
            quality_score=quality,
            information_loss=loss,
            metadata={
                "content_type": content_type.value,
                "features": [f.value for f in modality_info.features]
            }
        )
    
    def _execute_conversion(
        self,
        conversion: ConversionResult,
        content: Optional[Any]
    ) -> str:
        """Execute a single conversion."""
        modality = conversion.original_modality
        content_type = modality.content_type
        strategy = conversion.strategy
        
        if strategy == ConversionStrategy.DESCRIBE:
            return self._generate_description(content_type, modality, content)
        
        elif strategy == ConversionStrategy.EXTRACT_TEXT:
            return self._extract_text(content_type, modality, content)
        
        elif strategy == ConversionStrategy.SUMMARIZE:
            return self._generate_summary(content_type, modality, content)
        
        elif strategy == ConversionStrategy.METADATA:
            return self._format_metadata(content_type, modality)
        
        elif strategy == ConversionStrategy.DROP:
            return f"[{content_type.value} content omitted]"
        
        else:
            return f"[{content_type.value} content - no conversion available]"
    
    def _generate_description(
        self,
        content_type: ContentType,
        modality: ModalityInfo,
        content: Optional[Any]
    ) -> str:
        """Generate text description of content."""
        if content_type == ContentType.IMAGE:
            features = modality.features
            desc_parts = ["Image"]
            
            if ModalityFeatures.STATIC_IMAGE in features:
                desc_parts.append("(static)")
            elif ModalityFeatures.ANIMATED_IMAGE in features:
                desc_parts.append("(animated)")
            
            # Add metadata if available
            if modality.metadata:
                if "width" in modality.metadata and "height" in modality.metadata:
                    desc_parts.append(
                        f"{modality.metadata['width']}x{modality.metadata['height']}"
                    )
            
            return " ".join(desc_parts) + " [content cannot be described without vision model]"
        
        elif content_type == ContentType.AUDIO:
            duration = modality.metadata.get("duration", "unknown duration")
            return f"Audio content ({duration}) [cannot be processed without audio model]"
        
        elif content_type == ContentType.VIDEO:
            duration = modality.metadata.get("duration", "unknown duration")
            return f"Video content ({duration}) [cannot be processed without video model]"
        
        else:
            return f"[{content_type.value} content - description unavailable]"
    
    def _extract_text(
        self,
        content_type: ContentType,
        modality: ModalityInfo,
        content: Optional[Any]
    ) -> str:
        """Extract text from content."""
        if content_type == ContentType.AUDIO:
            # In real implementation, would use speech-to-text
            return "[Audio transcription would be performed here]"
        
        elif content_type == ContentType.DOCUMENT:
            # In real implementation, would use OCR/document parsing
            return "[Document text extraction would be performed here]"
        
        else:
            return f"[Text extraction not supported for {content_type.value}]"
    
    def _generate_summary(
        self,
        content_type: ContentType,
        modality: ModalityInfo,
        content: Optional[Any]
    ) -> str:
        """Generate summary of content."""
        if content_type == ContentType.VIDEO:
            metadata = modality.metadata
            parts = ["Video summary:"]
            
            if "duration" in metadata:
                parts.append(f"Duration: {metadata['duration']}")
            if "resolution" in metadata:
                parts.append(f"Resolution: {metadata['resolution']}")
            
            return " ".join(parts) + " [detailed analysis requires video model]"
        
        else:
            return f"[Summary generation not supported for {content_type.value}]"
    
    def _format_metadata(
        self,
        content_type: ContentType,
        modality: ModalityInfo
    ) -> str:
        """Format metadata as text."""
        lines = [f"{content_type.value.upper()} METADATA:"]
        
        if modality.mime_type:
            lines.append(f"Type: {modality.mime_type}")
        
        if modality.metadata:
            for key, value in modality.metadata.items():
                lines.append(f"{key}: {value}")
        
        return "\n".join(lines)
    
    def _extract_text_from_classification(
        self,
        classification: ClassificationResult
    ) -> str:
        """Extract text content from classification."""
        # Get raw content
        raw = classification.raw_content
        
        if isinstance(raw, str):
            return raw
        elif isinstance(raw, list):
            # Extract text items
            text_parts = [item for item in raw if isinstance(item, str)]
            return "\n".join(text_parts) if text_parts else "[no text content]"
        else:
            return str(raw)
    
    def _get_applicable_strategies(
        self,
        content_type: ContentType
    ) -> set[ConversionStrategy]:
        """Get applicable conversion strategies for content type."""
        strategies = {ConversionStrategy.METADATA, ConversionStrategy.DROP}
        
        if content_type == ContentType.IMAGE:
            strategies.add(ConversionStrategy.DESCRIBE)
        
        elif content_type == ContentType.AUDIO:
            strategies.update({
                ConversionStrategy.DESCRIBE,
                ConversionStrategy.EXTRACT_TEXT
            })
        
        elif content_type == ContentType.VIDEO:
            strategies.update({
                ConversionStrategy.DESCRIBE,
                ConversionStrategy.SUMMARIZE
            })
        
        elif content_type == ContentType.DOCUMENT:
            strategies.update({
                ConversionStrategy.EXTRACT_TEXT,
                ConversionStrategy.SUMMARIZE
            })
        
        return strategies
