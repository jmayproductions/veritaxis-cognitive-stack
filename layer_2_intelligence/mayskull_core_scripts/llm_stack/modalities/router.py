"""
Modality Router
================

Unified interface for all modalities.
"""

from typing import Any, Dict, List, Optional, Union
from pathlib import Path
import mimetypes

from .base import BaseModalityProcessor, Modality, ModalityInput, ModalityOutput
from .text import TextProcessor
from .audio import AudioProcessor
from .vision import VisionProcessor


class ModalityRouter:
    """
    Unified router for all modality processing.
    
    Automatically detects modality and routes to appropriate processor.
    
    Usage:
        router = ModalityRouter()
        
        # Process any input - modality auto-detected
        output = router.process("Hello world")
        output = router.process("/path/to/audio.wav")
        output = router.process("/path/to/image.jpg")
        
        # Or be explicit
        output = router.process(ModalityInput.from_audio_file("speech.wav"))
    """
    
    # File extension to modality mapping
    AUDIO_EXTENSIONS = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac", ".wma"}
    IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff"}
    VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
    
    def __init__(
        self,
        text_processor: Optional[TextProcessor] = None,
        audio_processor: Optional[AudioProcessor] = None,
        vision_processor: Optional[VisionProcessor] = None,
    ):
        self.processors: Dict[Modality, BaseModalityProcessor] = {}
        
        # Use provided or create defaults
        self.processors[Modality.TEXT] = text_processor or TextProcessor()
        self.processors[Modality.AUDIO] = audio_processor or AudioProcessor()
        self.processors[Modality.VISION] = vision_processor or VisionProcessor()
    
    def detect_modality(self, input: Union[str, Path, ModalityInput]) -> Modality:
        """
        Detect the modality of the input.
        
        Args:
            input: String (text or file path), Path, or ModalityInput
        
        Returns:
            Detected Modality
        """
        # Already specified
        if isinstance(input, ModalityInput):
            return input.modality
        
        # Convert to string
        input_str = str(input)
        
        # Check if it's a file path
        if Path(input_str).exists():
            return self._detect_from_file(input_str)
        
        # Check if it's a URL
        if input_str.startswith(("http://", "https://")):
            return self._detect_from_url(input_str)
        
        # Default to text
        return Modality.TEXT
    
    def _detect_from_file(self, path: str) -> Modality:
        """Detect modality from file extension."""
        ext = Path(path).suffix.lower()
        
        if ext in self.AUDIO_EXTENSIONS:
            return Modality.AUDIO
        elif ext in self.IMAGE_EXTENSIONS:
            return Modality.VISION
        elif ext in self.VIDEO_EXTENSIONS:
            return Modality.VIDEO
        else:
            # Try MIME type
            mime_type, _ = mimetypes.guess_type(path)
            if mime_type:
                if mime_type.startswith("audio/"):
                    return Modality.AUDIO
                elif mime_type.startswith("image/"):
                    return Modality.VISION
                elif mime_type.startswith("video/"):
                    return Modality.VIDEO
        
        return Modality.TEXT
    
    def _detect_from_url(self, url: str) -> Modality:
        """Detect modality from URL."""
        # Check extension in URL
        path = url.split("?")[0]  # Remove query params
        return self._detect_from_file(path)
    
    def process(
        self,
        input: Union[str, Path, ModalityInput],
        **kwargs
    ) -> ModalityOutput:
        """
        Process any input through the appropriate processor.
        
        Auto-detects modality if not specified.
        """
        # Convert to ModalityInput if needed
        if not isinstance(input, ModalityInput):
            input = self._to_modality_input(input)
        
        # Get processor
        processor = self.processors.get(input.modality)
        if processor is None:
            raise ValueError(f"No processor for modality: {input.modality}")
        
        return processor.process(input, **kwargs)
    
    def _to_modality_input(
        self,
        input: Union[str, Path]
    ) -> ModalityInput:
        """Convert raw input to ModalityInput."""
        input_str = str(input)
        modality = self.detect_modality(input_str)
        
        if modality == Modality.TEXT:
            # Check if it's a file path
            if Path(input_str).exists():
                with open(input_str) as f:
                    return ModalityInput.from_text(f.read())
            return ModalityInput.from_text(input_str)
        
        elif modality == Modality.AUDIO:
            if input_str.startswith(("http://", "https://")):
                return ModalityInput(modality=Modality.AUDIO, url=input_str)
            return ModalityInput.from_audio_file(input_str)
        
        elif modality == Modality.VISION:
            if input_str.startswith(("http://", "https://")):
                return ModalityInput.from_image_url(input_str)
            return ModalityInput.from_image_file(input_str)
        
        else:
            raise ValueError(f"Unsupported modality: {modality}")
    
    def embed(
        self,
        input: Union[str, Path, ModalityInput]
    ) -> List[float]:
        """Get embedding for any input."""
        if not isinstance(input, ModalityInput):
            input = self._to_modality_input(input)
        
        processor = self.processors.get(input.modality)
        return processor.embed(input)
    
    def to_text(
        self,
        input: Union[str, Path, ModalityInput]
    ) -> str:
        """Convert any input to text."""
        if not isinstance(input, ModalityInput):
            input = self._to_modality_input(input)
        
        processor = self.processors.get(input.modality)
        return processor.to_text(input)
    
    def get_processor(self, modality: Modality) -> BaseModalityProcessor:
        """Get processor for a specific modality."""
        return self.processors.get(modality)


# Convenience function
def process_multimodal(
    input: Union[str, Path, ModalityInput],
    **kwargs
) -> ModalityOutput:
    """
    One-shot function to process any modality.
    
    Usage:
        # Text
        output = process_multimodal("Hello world")
        
        # Audio file
        output = process_multimodal("speech.wav")
        
        # Image URL
        output = process_multimodal("https://example.com/image.jpg")
    """
    router = ModalityRouter()
    return router.process(input, **kwargs)
