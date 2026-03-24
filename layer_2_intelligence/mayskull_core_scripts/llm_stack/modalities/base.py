"""
Modality Base Classes
======================

Abstract interfaces for modality processors.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union
from enum import Enum
from pathlib import Path


class Modality(Enum):
    """Supported modalities."""
    TEXT = "text"
    AUDIO = "audio"
    VISION = "vision"
    VIDEO = "video"  # Future


@dataclass
class ModalityInput:
    """
    Unified input for any modality.
    
    Examples:
        # Text
        ModalityInput(modality=Modality.TEXT, text="Hello world")
        
        # Audio file
        ModalityInput(modality=Modality.AUDIO, file_path="/path/to/audio.wav")
        
        # Audio bytes
        ModalityInput(modality=Modality.AUDIO, raw_bytes=audio_bytes, sample_rate=16000)
        
        # Image URL
        ModalityInput(modality=Modality.VISION, url="https://example.com/image.jpg")
        
        # Image file
        ModalityInput(modality=Modality.VISION, file_path="/path/to/image.png")
    """
    modality: Modality
    
    # Text input
    text: Optional[str] = None
    
    # File-based input
    file_path: Optional[str] = None
    url: Optional[str] = None
    
    # Raw bytes input
    raw_bytes: Optional[bytes] = None
    
    # Audio-specific
    sample_rate: int = 16000
    channels: int = 1
    
    # Vision-specific
    image_format: str = "auto"  # auto, png, jpeg, webp
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_text(cls, text: str) -> "ModalityInput":
        """Create text input."""
        return cls(modality=Modality.TEXT, text=text)
    
    @classmethod
    def from_audio_file(cls, path: str, sample_rate: int = 16000) -> "ModalityInput":
        """Create audio input from file."""
        return cls(modality=Modality.AUDIO, file_path=path, sample_rate=sample_rate)
    
    @classmethod
    def from_audio_bytes(
        cls,
        data: bytes,
        sample_rate: int = 16000,
        channels: int = 1
    ) -> "ModalityInput":
        """Create audio input from raw bytes."""
        return cls(
            modality=Modality.AUDIO,
            raw_bytes=data,
            sample_rate=sample_rate,
            channels=channels
        )
    
    @classmethod
    def from_image_file(cls, path: str) -> "ModalityInput":
        """Create vision input from image file."""
        return cls(modality=Modality.VISION, file_path=path)
    
    @classmethod
    def from_image_url(cls, url: str) -> "ModalityInput":
        """Create vision input from URL."""
        return cls(modality=Modality.VISION, url=url)
    
    @classmethod
    def from_image_bytes(cls, data: bytes, format: str = "auto") -> "ModalityInput":
        """Create vision input from raw bytes."""
        return cls(modality=Modality.VISION, raw_bytes=data, image_format=format)


@dataclass
class ModalityOutput:
    """
    Output from modality processing.
    
    Contains:
    - Processed data (embeddings, transcription, description)
    - Metadata about the processing
    - Original modality reference
    """
    modality: Modality
    
    # Primary output
    text: Optional[str] = None  # Transcription, description, or processed text
    embedding: Optional[List[float]] = None
    
    # Audio-specific outputs
    audio_duration_seconds: float = 0
    audio_language: Optional[str] = None
    audio_segments: Optional[List[Dict[str, Any]]] = None  # Word-level timestamps
    
    # Vision-specific outputs
    image_description: Optional[str] = None
    detected_objects: Optional[List[Dict[str, Any]]] = None
    ocr_text: Optional[str] = None
    
    # Processing metadata
    model_used: Optional[str] = None
    processing_time_ms: float = 0
    confidence: float = 0
    
    # Raw model output
    raw_output: Optional[Any] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseModalityProcessor(ABC):
    """
    Abstract base class for modality processors.
    
    Each modality (text, audio, vision) implements this interface.
    """
    
    @property
    @abstractmethod
    def modality(self) -> Modality:
        """The modality this processor handles."""
        pass
    
    @abstractmethod
    def process(self, input: ModalityInput, **kwargs) -> ModalityOutput:
        """
        Process input and return output.
        
        This is the main entry point for each modality.
        """
        pass
    
    @abstractmethod
    def embed(self, input: ModalityInput) -> List[float]:
        """
        Generate embedding for the input.
        
        Returns a vector representation of the input.
        """
        pass
    
    @abstractmethod
    def to_text(self, input: ModalityInput) -> str:
        """
        Convert input to text representation.
        
        - Audio: Transcription
        - Vision: Description
        - Text: Return as-is
        """
        pass
    
    def is_available(self) -> bool:
        """Check if processor dependencies are available."""
        return True
    
    def warmup(self):
        """Warm up the processor (load models, etc.)."""
        pass
