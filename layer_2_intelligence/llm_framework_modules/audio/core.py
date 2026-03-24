"""
Audio Processing Module for LLM Framework.

Provides speech-to-text, text-to-speech, audio transcription,
and voice processing capabilities.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class AudioFormat(Enum):
    """Supported audio formats."""
    WAV = "wav"
    MP3 = "mp3"
    FLAC = "flac"
    OGG = "ogg"
    M4A = "m4a"


@dataclass
class TranscriptionResult:
    """Result of audio transcription."""
    text: str
    language: str
    duration: float
    confidence: Optional[float] = None
    segments: Optional[List[Dict[str, Any]]] = None
    words: Optional[List[Dict[str, Any]]] = None


@dataclass
class SynthesisResult:
    """Result of text-to-speech synthesis."""
    audio_bytes: bytes
    format: AudioFormat
    duration: float
    sample_rate: int


class AudioProcessor(ABC):
    """Abstract base class for audio processors."""
    
    @abstractmethod
    def transcribe(
        self,
        audio_path: Union[str, Path],
        language: Optional[str] = None,
        **kwargs
    ) -> TranscriptionResult:
        """
        Transcribe audio to text.
        
        Args:
            audio_path: Path to audio file
            language: Language code (e.g., "en", "es")
            **kwargs: Provider-specific arguments
            
        Returns:
            Transcription result
        """
        pass
    
    @abstractmethod
    def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        language: Optional[str] = None,
        **kwargs
    ) -> SynthesisResult:
        """
        Synthesize speech from text.
        
        Args:
            text: Text to synthesize
            voice: Voice ID or name
            language: Language code
            **kwargs: Provider-specific arguments
            
        Returns:
            Synthesis result
        """
        pass


class WhisperProcessor(AudioProcessor):
    """
    OpenAI Whisper speech-to-text processor.
    
    Example usage:
        processor = WhisperProcessor(api_key="...")
        result = processor.transcribe("audio.mp3")
        print(result.text)
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "whisper-1"):
        """
        Initialize Whisper processor.
        
        Args:
            api_key: OpenAI API key
            model: Whisper model to use
        """
        self.api_key = api_key
        self.model = model
        self._client = None
    
    def _get_client(self):
        """Lazy initialization of OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
                from llm_framework.security import get_api_key
                
                api_key = self.api_key or get_api_key("openai")
                self._client = OpenAI(api_key=api_key)
            except ImportError:
                raise ImportError("openai required. Install with: pip install openai")
        return self._client
    
    def transcribe(
        self,
        audio_path: Union[str, Path],
        language: Optional[str] = None,
        **kwargs
    ) -> TranscriptionResult:
        """Transcribe audio using Whisper."""
        client = self._get_client()
        
        with open(audio_path, "rb") as audio_file:
            response = client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language=language,
                response_format="verbose_json",
                **kwargs
            )
        
        return TranscriptionResult(
            text=response.text,
            language=response.language or language or "unknown",
            duration=response.duration,
            segments=response.segments if hasattr(response, 'segments') else None,
            words=response.words if hasattr(response, 'words') else None,
        )
    
    def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        language: Optional[str] = None,
        **kwargs
    ) -> SynthesisResult:
        """Synthesize speech using OpenAI TTS."""
        client = self._get_client()
        
        response = client.audio.speech.create(
            model="tts-1",
            voice=voice or "alloy",
            input=text,
            **kwargs
        )
        
        audio_bytes = response.content
        
        return SynthesisResult(
            audio_bytes=audio_bytes,
            format=AudioFormat.MP3,
            duration=0.0,  # OpenAI doesn't provide duration
            sample_rate=24000,  # Default for tts-1
        )


class ElevenLabsProcessor(AudioProcessor):
    """
    ElevenLabs text-to-speech processor.
    
    Example usage:
        processor = ElevenLabsProcessor(api_key="...")
        result = processor.synthesize("Hello world!", voice="adam")
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ElevenLabs processor.
        
        Args:
            api_key: ElevenLabs API key
        """
        self.api_key = api_key
        self._client = None
    
    def _get_client(self):
        """Lazy initialization of ElevenLabs client."""
        if self._client is None:
            try:
                from elevenlabs import ElevenLabs
                from llm_framework.security import get_secret
                
                api_key = self.api_key or get_secret("ELEVENLABS_API_KEY")
                self._client = ElevenLabs(api_key=api_key)
            except ImportError:
                raise ImportError("elevenlabs required. Install with: pip install elevenlabs")
        return self._client
    
    def transcribe(
        self,
        audio_path: Union[str, Path],
        language: Optional[str] = None,
        **kwargs
    ) -> TranscriptionResult:
        """ElevenLabs doesn't support transcription."""
        raise NotImplementedError("ElevenLabs does not support transcription")
    
    def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        language: Optional[str] = None,
        **kwargs
    ) -> SynthesisResult:
        """Synthesize speech using ElevenLabs."""
        client = self._get_client()
        
        audio = client.generate(
            text=text,
            voice=voice or "Rachel",
            model="eleven_multilingual_v2",
            **kwargs
        )
        
        # Convert generator to bytes
        audio_bytes = b"".join(audio)
        
        return SynthesisResult(
            audio_bytes=audio_bytes,
            format=AudioFormat.MP3,
            duration=0.0,
            sample_rate=44100,
        )


class AzureSpeechProcessor(AudioProcessor):
    """
    Azure Speech Services processor (both STT and TTS).
    
    Example usage:
        processor = AzureSpeechProcessor(
            subscription_key="...",
            region="eastus"
        )
        result = processor.transcribe("audio.wav")
    """
    
    def __init__(
        self,
        subscription_key: Optional[str] = None,
        region: str = "eastus"
    ):
        """
        Initialize Azure Speech processor.
        
        Args:
            subscription_key: Azure subscription key
            region: Azure region
        """
        self.subscription_key = subscription_key
        self.region = region
        self._speech_config = None
    
    def _get_speech_config(self):
        """Lazy initialization of Azure speech config."""
        if self._speech_config is None:
            try:
                import azure.cognitiveservices.speech as speechsdk
                from llm_framework.security import get_secret
                
                key = self.subscription_key or get_secret("AZURE_SPEECH_KEY")
                self._speech_config = speechsdk.SpeechConfig(
                    subscription=key,
                    region=self.region
                )
            except ImportError:
                raise ImportError(
                    "azure-cognitiveservices-speech required. "
                    "Install with: pip install azure-cognitiveservices-speech"
                )
        return self._speech_config
    
    def transcribe(
        self,
        audio_path: Union[str, Path],
        language: Optional[str] = None,
        **kwargs
    ) -> TranscriptionResult:
        """Transcribe audio using Azure Speech."""
        import azure.cognitiveservices.speech as speechsdk
        
        speech_config = self._get_speech_config()
        if language:
            speech_config.speech_recognition_language = language
        
        audio_config = speechsdk.audio.AudioConfig(filename=str(audio_path))
        speech_recognizer = speechsdk.SpeechRecognizer(
            speech_config=speech_config,
            audio_config=audio_config
        )
        
        result = speech_recognizer.recognize_once()
        
        if result.reason == speechsdk.ResultReason.RecognizedSpeech:
            return TranscriptionResult(
                text=result.text,
                language=language or "unknown",
                duration=0.0,  # Azure doesn't provide duration in simple API
                confidence=result.json.get('NBest', [{}])[0].get('Confidence'),
            )
        else:
            raise Exception(f"Transcription failed: {result.reason}")
    
    def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        language: Optional[str] = None,
        **kwargs
    ) -> SynthesisResult:
        """Synthesize speech using Azure Speech."""
        import azure.cognitiveservices.speech as speechsdk
        
        speech_config = self._get_speech_config()
        speech_config.speech_synthesis_voice_name = voice or "en-US-JennyNeural"
        
        synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
        result = synthesizer.speak_text_async(text).get()
        
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            return SynthesisResult(
                audio_bytes=result.audio_data,
                format=AudioFormat.WAV,
                duration=0.0,
                sample_rate=16000,
            )
        else:
            raise Exception(f"Synthesis failed: {result.reason}")


class AudioProcessorFactory:
    """Factory for creating audio processor instances."""
    
    @staticmethod
    def create(
        provider: str,
        **kwargs
    ) -> AudioProcessor:
        """
        Create an audio processor.
        
        Args:
            provider: Provider name ("whisper", "elevenlabs", "azure")
            **kwargs: Provider-specific arguments
            
        Returns:
            Audio processor instance
        """
        processors = {
            "whisper": WhisperProcessor,
            "openai": WhisperProcessor,  # Alias
            "elevenlabs": ElevenLabsProcessor,
            "azure": AzureSpeechProcessor,
        }
        
        processor_class = processors.get(provider.lower())
        if not processor_class:
            raise ValueError(f"Unknown audio provider: {provider}")
        
        return processor_class(**kwargs)


# Convenience functions

def transcribe_audio(
    audio_path: Union[str, Path],
    provider: str = "whisper",
    **kwargs
) -> TranscriptionResult:
    """
    Convenience function to transcribe audio.
    
    Args:
        audio_path: Path to audio file
        provider: Provider name
        **kwargs: Provider-specific arguments
        
    Returns:
        Transcription result
    """
    processor = AudioProcessorFactory.create(provider, **kwargs)
    return processor.transcribe(audio_path, **kwargs)


def synthesize_speech(
    text: str,
    provider: str = "openai",
    **kwargs
) -> SynthesisResult:
    """
    Convenience function to synthesize speech.
    
    Args:
        text: Text to synthesize
        provider: Provider name
        **kwargs: Provider-specific arguments
        
    Returns:
        Synthesis result
    """
    processor = AudioProcessorFactory.create(provider, **kwargs)
    return processor.synthesize(text, **kwargs)
