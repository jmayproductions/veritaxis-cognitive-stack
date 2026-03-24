"""
Multimodal Entry Points
========================

First-class modality handling for text, audio, and vision.
Each modality has its own processor with unified interface.
"""

from .base import BaseModalityProcessor, ModalityInput, ModalityOutput, Modality
from .text import TextProcessor
from .audio import AudioProcessor
from .vision import VisionProcessor
from .router import ModalityRouter, process_multimodal

__all__ = [
    # Base
    "BaseModalityProcessor",
    "ModalityInput",
    "ModalityOutput",
    "Modality",
    # Processors
    "TextProcessor",
    "AudioProcessor",
    "VisionProcessor",
    # Router
    "ModalityRouter",
    "process_multimodal",
]
