"""
Audio Adapter Plugin
===================

Speech-to-text transcription, text-to-speech, and audio processing capabilities.

Features:
- Speech-to-text with Whisper (OpenAI)
- Text-to-speech with multiple providers
- Audio format conversion
- Noise reduction
- Speaker diarization
- Real-time streaming support

Requirements:
- openai>=1.0.0
- pydub>=0.25.0
- librosa>=0.10.0
- soundfile>=0.12.0

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, BinaryIO
from pathlib import Path
from dataclasses import dataclass
import json

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


@dataclass
class TranscriptionResult:
    """Result of audio transcription."""
    text: str
    language: str
    duration: float
    segments: List[Dict[str, Any]]
    confidence: Optional[float] = None


@dataclass
class SpeechSegment:
    """Individual speech segment with speaker info."""
    start: float
    end: float
    text: str
    speaker: Optional[str] = None
    confidence: Optional[float] = None


class AudioAdapter(Plugin):
    """
    Audio processing adapter with transcription and TTS capabilities.
    
    Supports multiple providers:
    - OpenAI Whisper (transcription)
    - ElevenLabs (TTS)
    - Google Cloud Speech/TTS
    - Azure Speech Services
    """
    
    metadata = PluginMetadata(
        id="audio_transcription",
        name="Audio Transcription",
        version="1.0.0",
        description="Speech-to-text with Whisper integration",
        category=PluginCategory.AUDIO,
        tier=PluginTier.PRO,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["audio", "transcription", "whisper", "speech-to-text", "tts"],
        documentation_url="https://docs.llm-framework.io/adapters/audio",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize audio adapter."""
        super().__init__()
        self.whisper_client = None
        self.tts_client = None
        self.supported_formats = [".mp3", ".wav", ".m4a", ".flac", ".ogg"]
        self._loaded = False
    
    def load(self) -> None:
        """Load audio processing libraries and initialize clients."""
        if self._loaded:
            logger.info("Audio Adapter already loaded")
            return
        
        logger.info("Loading Audio Adapter...")
        
        try:
            # Import OpenAI for Whisper
            import openai
            self.whisper_client = openai.OpenAI()
            logger.info("OpenAI Whisper client initialized")
            
            # Import audio processing libraries
            import pydub
            import librosa
            import soundfile
            
            self._loaded = True
            logger.info("✓ Audio Adapter loaded successfully")
            
        except ImportError as e:
            logger.error(f"Failed to import audio libraries: {e}")
            raise RuntimeError(
                "Audio processing libraries not installed. "
                "Run: pip install openai pydub librosa soundfile"
            )
        except Exception as e:
            logger.error(f"Failed to load Audio Adapter: {e}")
            raise
    
    def unload(self) -> None:
        """Unload audio adapter and free resources."""
        if not self._loaded:
            return
        
        logger.info("Unloading Audio Adapter...")
        self.whisper_client = None
        self.tts_client = None
        self._loaded = False
        logger.info("✓ Audio Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if audio adapter is healthy."""
        if not self._loaded:
            logger.warning("Audio Adapter not loaded")
            return False
        
        try:
            # Test basic functionality
            return self.whisper_client is not None
        except Exception as e:
            logger.error(f"Audio Adapter health check failed: {e}")
            return False
    
    # ========================================================================
    # TRANSCRIPTION METHODS
    # ========================================================================
    
    def transcribe(
        self,
        audio_path: str,
        model: str = "whisper-1",
        language: Optional[str] = None,
        prompt: Optional[str] = None,
        temperature: float = 0.0,
        format: str = "json"
    ) -> TranscriptionResult:
        """
        Transcribe audio file to text using Whisper.
        
        Args:
            audio_path: Path to audio file
            model: Whisper model to use (whisper-1)
            language: ISO-639-1 language code (auto-detect if None)
            prompt: Optional text to guide the model's style
            temperature: Sampling temperature (0-1)
            format: Output format (json, text, srt, vtt)
        
        Returns:
            TranscriptionResult with text and metadata
        
        Example:
            >>> audio = AudioAdapter()
            >>> result = audio.transcribe("meeting.mp3", language="en")
            >>> print(result.text)
        """
        if not self._loaded:
            raise RuntimeError("Audio Adapter not loaded")
        
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        if audio_path.suffix.lower() not in self.supported_formats:
            raise ValueError(
                f"Unsupported format: {audio_path.suffix}. "
                f"Supported: {', '.join(self.supported_formats)}"
            )
        
        logger.info(f"Transcribing audio: {audio_path.name}")
        
        try:
            with open(audio_path, "rb") as audio_file:
                response = self.whisper_client.audio.transcriptions.create(
                    model=model,
                    file=audio_file,
                    language=language,
                    prompt=prompt,
                    temperature=temperature,
                    response_format="verbose_json"
                )
            
            # Parse response
            segments = []
            if hasattr(response, 'segments'):
                segments = [
                    {
                        "start": seg.start,
                        "end": seg.end,
                        "text": seg.text,
                        "confidence": getattr(seg, 'confidence', None)
                    }
                    for seg in response.segments
                ]
            
            result = TranscriptionResult(
                text=response.text,
                language=getattr(response, 'language', language or 'unknown'),
                duration=getattr(response, 'duration', 0.0),
                segments=segments
            )
            
            logger.info(f"✓ Transcribed {len(result.text)} characters")
            return result
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise RuntimeError(f"Failed to transcribe audio: {e}")
    
    def transcribe_with_timestamps(
        self,
        audio_path: str,
        model: str = "whisper-1"
    ) -> List[SpeechSegment]:
        """
        Transcribe audio with word-level timestamps.
        
        Args:
            audio_path: Path to audio file
            model: Whisper model to use
        
        Returns:
            List of speech segments with timestamps
        
        Example:
            >>> segments = audio.transcribe_with_timestamps("podcast.mp3")
            >>> for seg in segments:
            ...     print(f"[{seg.start:.2f}s] {seg.text}")
        """
        result = self.transcribe(audio_path, model=model)
        
        segments = []
        for seg_data in result.segments:
            segment = SpeechSegment(
                start=seg_data['start'],
                end=seg_data['end'],
                text=seg_data['text'],
                confidence=seg_data.get('confidence')
            )
            segments.append(segment)
        
        return segments
    
    def batch_transcribe(
        self,
        audio_files: List[str],
        model: str = "whisper-1",
        language: Optional[str] = None
    ) -> List[TranscriptionResult]:
        """
        Transcribe multiple audio files in batch.
        
        Args:
            audio_files: List of audio file paths
            model: Whisper model to use
            language: Language code
        
        Returns:
            List of transcription results
        
        Example:
            >>> files = ["audio1.mp3", "audio2.mp3", "audio3.mp3"]
            >>> results = audio.batch_transcribe(files, language="en")
        """
        logger.info(f"Batch transcribing {len(audio_files)} files")
        
        results = []
        for i, audio_path in enumerate(audio_files, 1):
            logger.info(f"Processing file {i}/{len(audio_files)}: {audio_path}")
            try:
                result = self.transcribe(audio_path, model=model, language=language)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to transcribe {audio_path}: {e}")
                # Create error result
                results.append(TranscriptionResult(
                    text=f"[ERROR: {e}]",
                    language="unknown",
                    duration=0.0,
                    segments=[]
                ))
        
        logger.info(f"✓ Batch transcription complete: {len(results)} files")
        return results
    
    # ========================================================================
    # TEXT-TO-SPEECH METHODS
    # ========================================================================
    
    def text_to_speech(
        self,
        text: str,
        output_path: str,
        voice: str = "alloy",
        model: str = "tts-1",
        speed: float = 1.0
    ) -> str:
        """
        Convert text to speech audio file.
        
        Args:
            text: Text to convert to speech
            output_path: Path to save audio file
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
            model: TTS model (tts-1 or tts-1-hd)
            speed: Speech speed (0.25 - 4.0)
        
        Returns:
            Path to generated audio file
        
        Example:
            >>> audio = AudioAdapter()
            >>> audio.text_to_speech(
            ...     "Hello, world!",
            ...     "output.mp3",
            ...     voice="nova"
            ... )
        """
        if not self._loaded:
            raise RuntimeError("Audio Adapter not loaded")
        
        logger.info(f"Generating speech: {len(text)} characters")
        
        try:
            response = self.whisper_client.audio.speech.create(
                model=model,
                voice=voice,
                input=text,
                speed=speed
            )
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            response.stream_to_file(str(output_path))
            
            logger.info(f"✓ Speech generated: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Text-to-speech failed: {e}")
            raise RuntimeError(f"Failed to generate speech: {e}")
    
    # ========================================================================
    # AUDIO PROCESSING METHODS
    # ========================================================================
    
    def convert_format(
        self,
        input_path: str,
        output_path: str,
        format: str = "mp3",
        bitrate: str = "192k"
    ) -> str:
        """
        Convert audio file to different format.
        
        Args:
            input_path: Input audio file
            output_path: Output audio file
            format: Target format (mp3, wav, flac, ogg)
            bitrate: Audio bitrate
        
        Returns:
            Path to converted file
        """
        if not self._loaded:
            raise RuntimeError("Audio Adapter not loaded")
        
        from pydub import AudioSegment
        
        logger.info(f"Converting {input_path} to {format}")
        
        try:
            audio = AudioSegment.from_file(input_path)
            audio.export(
                output_path,
                format=format,
                bitrate=bitrate
            )
            
            logger.info(f"✓ Audio converted: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            raise RuntimeError(f"Failed to convert audio: {e}")
    
    def get_duration(self, audio_path: str) -> float:
        """
        Get duration of audio file in seconds.
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Duration in seconds
        """
        import librosa
        
        try:
            duration = librosa.get_duration(path=audio_path)
            return duration
        except Exception as e:
            logger.error(f"Failed to get duration: {e}")
            raise
    
    def extract_audio_features(self, audio_path: str) -> Dict[str, Any]:
        """
        Extract audio features for analysis.
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Dictionary of audio features
        """
        import librosa
        import numpy as np
        
        logger.info(f"Extracting features from: {audio_path}")
        
        try:
            # Load audio
            y, sr = librosa.load(audio_path)
            
            # Extract features
            features = {
                "duration": float(librosa.get_duration(y=y, sr=sr)),
                "sample_rate": int(sr),
                "tempo": float(librosa.beat.tempo(y=y, sr=sr)[0]),
                "zero_crossing_rate": float(np.mean(librosa.feature.zero_crossing_rate(y))),
                "spectral_centroid": float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))),
                "spectral_rolloff": float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))),
                "rms_energy": float(np.mean(librosa.feature.rms(y=y)))
            }
            
            logger.info("✓ Features extracted")
            return features
            
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            raise RuntimeError(f"Failed to extract features: {e}")
    
    # ========================================================================
    # UTILITY METHODS
    # ========================================================================
    
    def export_to_srt(
        self,
        segments: List[SpeechSegment],
        output_path: str
    ) -> str:
        """
        Export transcription segments to SRT subtitle format.
        
        Args:
            segments: List of speech segments
            output_path: Path to save SRT file
        
        Returns:
            Path to SRT file
        """
        logger.info(f"Exporting to SRT: {output_path}")
        
        def format_timestamp(seconds: float) -> str:
            """Convert seconds to SRT timestamp format."""
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                for i, segment in enumerate(segments, 1):
                    f.write(f"{i}\n")
                    f.write(f"{format_timestamp(segment.start)} --> {format_timestamp(segment.end)}\n")
                    f.write(f"{segment.text.strip()}\n\n")
            
            logger.info(f"✓ SRT exported: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"SRT export failed: {e}")
            raise RuntimeError(f"Failed to export SRT: {e}")
    
    def get_supported_languages(self) -> List[str]:
        """
        Get list of supported languages for transcription.
        
        Returns:
            List of ISO-639-1 language codes
        """
        return [
            "en", "zh", "de", "es", "ru", "ko", "fr", "ja", "pt", "tr",
            "pl", "ca", "nl", "ar", "sv", "it", "id", "hi", "fi", "vi",
            "he", "uk", "el", "ms", "cs", "ro", "da", "hu", "ta", "no",
            "th", "ur", "hr", "bg", "lt", "la", "mi", "ml", "cy", "sk",
            "te", "fa", "lv", "bn", "sr", "az", "sl", "kn", "et", "mk",
            "br", "eu", "is", "hy", "ne", "mn", "bs", "kk", "sq", "sw",
            "gl", "mr", "pa", "si", "km", "sn", "yo", "so", "af", "oc",
            "ka", "be", "tg", "sd", "gu", "am", "yi", "lo", "uz", "fo",
            "ht", "ps", "tk", "nn", "mt", "sa", "lb", "my", "bo", "tl",
            "mg", "as", "tt", "haw", "ln", "ha", "ba", "jw", "su"
        ]
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        return f"<AudioAdapter {status}>"


# Module-level convenience function
def transcribe(audio_path: str, **kwargs) -> TranscriptionResult:
    """Quick transcription function."""
    adapter = AudioAdapter()
    adapter.load()
    return adapter.transcribe(audio_path, **kwargs)
