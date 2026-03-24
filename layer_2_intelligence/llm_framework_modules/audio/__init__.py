"""
Audio Processing Module for LLM Framework.

Provides speech-to-text, text-to-speech, and audio processing capabilities.
"""

from .core import (
    AudioProcessor,
    WhisperProcessor,
    ElevenLabsProcessor,
    AzureSpeechProcessor,
    AudioProcessorFactory,
    TranscriptionResult,
    SynthesisResult,
    AudioFormat,
    transcribe_audio,
    synthesize_speech,
)

__all__ = [
    "AudioProcessor",
    "WhisperProcessor",
    "ElevenLabsProcessor",
    "AzureSpeechProcessor",
    "AudioProcessorFactory",
    "TranscriptionResult",
    "SynthesisResult",
    "AudioFormat",
    "transcribe_audio",
    "synthesize_speech",
]

__version__ = "6.1.0"
