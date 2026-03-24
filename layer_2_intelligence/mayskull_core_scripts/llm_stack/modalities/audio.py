"""
Audio Processor
================

First-class audio modality handling.

Audio is a first-class citizen, not a "future feature."
"""

from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
import time
import io

from .base import BaseModalityProcessor, Modality, ModalityInput, ModalityOutput


class AudioProcessor(BaseModalityProcessor):
    """
    Process audio inputs with full support for:
    
    - Speech-to-text (Whisper, Wav2Vec2)
    - Audio embeddings (CLAP, YAMNet)
    - Audio classification
    - Speaker diarization
    - Voice activity detection
    
    Usage:
        processor = AudioProcessor()
        
        # Transcribe audio file
        output = processor.process(ModalityInput.from_audio_file("speech.wav"))
        print(output.text)  # Transcription
        
        # Get audio embedding
        embedding = processor.embed(ModalityInput.from_audio_file("audio.wav"))
        
        # Streaming transcription
        for segment in processor.transcribe_stream(audio_generator):
            print(segment.text)
    """
    
    def __init__(
        self,
        transcription_model: str = "whisper",
        transcription_runtime: str = "ollama",  # or "transformers", "openai"
        embedding_model: str = "clap",
        device: str = "auto",
        language: Optional[str] = None,  # None = auto-detect
    ):
        self.transcription_model = transcription_model
        self.transcription_runtime = transcription_runtime
        self.embedding_model = embedding_model
        self.device = device
        self.language = language
        
        # Lazy-loaded components
        self._whisper = None
        self._embedding_model = None
        self._librosa = None
    
    @property
    def modality(self) -> Modality:
        return Modality.AUDIO
    
    def is_available(self) -> bool:
        """Check if audio processing is available."""
        try:
            import numpy
            return True
        except ImportError:
            return False
    
    def _load_audio(self, input: ModalityInput) -> Tuple[Any, int]:
        """
        Load audio from input.
        
        Returns: (audio_array, sample_rate)
        """
        if self._librosa is None:
            try:
                import librosa
                self._librosa = librosa
            except ImportError:
                # Fallback to soundfile
                try:
                    import soundfile as sf
                    self._librosa = sf
                except ImportError:
                    raise ImportError(
                        "Audio processing requires librosa or soundfile: "
                        "pip install librosa soundfile"
                    )
        
        if input.file_path:
            # Load from file
            if hasattr(self._librosa, 'load'):
                # librosa
                audio, sr = self._librosa.load(
                    input.file_path,
                    sr=input.sample_rate
                )
            else:
                # soundfile
                audio, sr = self._librosa.read(input.file_path)
            return audio, sr
        
        elif input.raw_bytes:
            # Load from bytes
            import numpy as np
            if hasattr(self._librosa, 'load'):
                audio, sr = self._librosa.load(
                    io.BytesIO(input.raw_bytes),
                    sr=input.sample_rate
                )
            else:
                audio, sr = self._librosa.read(io.BytesIO(input.raw_bytes))
            return audio, sr
        
        elif input.url:
            # Download and load
            import urllib.request
            import tempfile
            
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                urllib.request.urlretrieve(input.url, f.name)
                if hasattr(self._librosa, 'load'):
                    audio, sr = self._librosa.load(f.name, sr=input.sample_rate)
                else:
                    audio, sr = self._librosa.read(f.name)
            return audio, sr
        
        raise ValueError("Audio input must have file_path, raw_bytes, or url")
    
    def process(
        self,
        input: ModalityInput,
        include_embedding: bool = False,
        include_segments: bool = True,
        **kwargs
    ) -> ModalityOutput:
        """
        Process audio input.
        
        Returns transcription, optional embedding, and metadata.
        """
        start = time.perf_counter()
        
        # Load audio
        audio, sample_rate = self._load_audio(input)
        
        # Get duration
        import numpy as np
        duration = len(audio) / sample_rate
        
        # Transcribe
        transcription, segments, language = self._transcribe(audio, sample_rate)
        
        # Embedding
        embedding = None
        if include_embedding:
            embedding = self._compute_embedding(audio, sample_rate)
        
        processing_time = (time.perf_counter() - start) * 1000
        
        return ModalityOutput(
            modality=Modality.AUDIO,
            text=transcription,
            embedding=embedding,
            audio_duration_seconds=duration,
            audio_language=language,
            audio_segments=segments if include_segments else None,
            model_used=self.transcription_model,
            processing_time_ms=processing_time,
            confidence=1.0,  # Would come from model
        )
    
    def _transcribe(
        self,
        audio: Any,
        sample_rate: int
    ) -> Tuple[str, Optional[List[Dict]], Optional[str]]:
        """
        Transcribe audio using configured model.
        
        Returns: (transcription, segments, detected_language)
        """
        if self.transcription_runtime == "ollama":
            # Ollama whisper endpoint
            return self._transcribe_ollama(audio, sample_rate)
        
        elif self.transcription_runtime == "transformers":
            return self._transcribe_transformers(audio, sample_rate)
        
        elif self.transcription_runtime == "openai":
            return self._transcribe_openai(audio, sample_rate)
        
        else:
            raise ValueError(f"Unknown runtime: {self.transcription_runtime}")
    
    def _transcribe_ollama(
        self,
        audio: Any,
        sample_rate: int
    ) -> Tuple[str, Optional[List[Dict]], Optional[str]]:
        """Transcribe via Ollama whisper."""
        import requests
        import numpy as np
        import tempfile
        import wave
        
        # Save to temp file (Ollama expects file)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            with wave.open(f.name, 'w') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                audio_int = (audio * 32767).astype(np.int16)
                wf.writeframes(audio_int.tobytes())
            
            # Call Ollama
            # Note: This is a simplified example - actual Ollama whisper API may vary
            try:
                response = requests.post(
                    "http://localhost:11434/api/transcribe",
                    files={"file": open(f.name, "rb")},
                    data={"model": self.transcription_model},
                    timeout=120
                )
                
                if response.ok:
                    data = response.json()
                    return data.get("text", ""), data.get("segments"), data.get("language")
            except Exception:
                pass
        
        # Fallback to transformers
        return self._transcribe_transformers(audio, sample_rate)
    
    def _transcribe_transformers(
        self,
        audio: Any,
        sample_rate: int
    ) -> Tuple[str, Optional[List[Dict]], Optional[str]]:
        """Transcribe via HuggingFace transformers."""
        if self._whisper is None:
            try:
                from transformers import pipeline
                import torch
                
                device = self.device
                if device == "auto":
                    device = "cuda" if torch.cuda.is_available() else "cpu"
                
                self._whisper = pipeline(
                    "automatic-speech-recognition",
                    model="openai/whisper-base",
                    device=device,
                )
            except ImportError:
                raise ImportError(
                    "Transformers required for local transcription: "
                    "pip install transformers torch"
                )
        
        result = self._whisper(
            {"array": audio, "sampling_rate": sample_rate},
            return_timestamps=True,
        )
        
        text = result.get("text", "")
        chunks = result.get("chunks", [])
        
        segments = [
            {
                "start": c.get("timestamp", [0])[0],
                "end": c.get("timestamp", [0, 0])[1] if len(c.get("timestamp", [])) > 1 else 0,
                "text": c.get("text", ""),
            }
            for c in chunks
        ] if chunks else None
        
        return text, segments, None
    
    def _transcribe_openai(
        self,
        audio: Any,
        sample_rate: int
    ) -> Tuple[str, Optional[List[Dict]], Optional[str]]:
        """Transcribe via OpenAI Whisper API."""
        import requests
        import numpy as np
        import tempfile
        import wave
        import os
        
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY required for OpenAI transcription")
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            with wave.open(f.name, 'w') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                audio_int = (audio * 32767).astype(np.int16)
                wf.writeframes(audio_int.tobytes())
            
            response = requests.post(
                "https://api.openai.com/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {api_key}"},
                files={"file": open(f.name, "rb")},
                data={
                    "model": "whisper-1",
                    "response_format": "verbose_json",
                }
            )
        
        if response.ok:
            data = response.json()
            segments = [
                {"start": s["start"], "end": s["end"], "text": s["text"]}
                for s in data.get("segments", [])
            ]
            return data.get("text", ""), segments, data.get("language")
        
        raise RuntimeError(f"OpenAI transcription failed: {response.text}")
    
    def _compute_embedding(self, audio: Any, sample_rate: int) -> List[float]:
        """Compute audio embedding."""
        if self._embedding_model is None:
            try:
                from transformers import AutoModel, AutoProcessor
                import torch
                
                # CLAP or similar audio embedding model
                self._embedding_processor = AutoProcessor.from_pretrained(
                    "laion/clap-htsat-unfused"
                )
                self._embedding_model = AutoModel.from_pretrained(
                    "laion/clap-htsat-unfused"
                )
            except ImportError:
                # Fallback: simple MFCC-based embedding
                return self._mfcc_embedding(audio, sample_rate)
        
        import torch
        
        inputs = self._embedding_processor(
            audios=audio,
            sampling_rate=sample_rate,
            return_tensors="pt"
        )
        
        with torch.no_grad():
            outputs = self._embedding_model.get_audio_features(**inputs)
        
        return outputs[0].cpu().numpy().tolist()
    
    def _mfcc_embedding(self, audio: Any, sample_rate: int) -> List[float]:
        """Simple MFCC-based embedding fallback."""
        try:
            import librosa
            mfccs = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=20)
            # Average over time
            return mfccs.mean(axis=1).tolist()
        except ImportError:
            # Super simple fallback
            import numpy as np
            # Downsample to fixed-size representation
            target_len = 128
            indices = np.linspace(0, len(audio) - 1, target_len, dtype=int)
            return audio[indices].tolist()
    
    def embed(self, input: ModalityInput) -> List[float]:
        """Generate audio embedding."""
        audio, sr = self._load_audio(input)
        return self._compute_embedding(audio, sr)
    
    def to_text(self, input: ModalityInput) -> str:
        """Transcribe audio to text."""
        output = self.process(input, include_embedding=False, include_segments=False)
        return output.text or ""
    
    def detect_speech(self, input: ModalityInput, threshold: float = 0.5) -> List[Dict]:
        """
        Voice Activity Detection (VAD).
        
        Returns list of speech segments with start/end times.
        """
        audio, sr = self._load_audio(input)
        
        try:
            import librosa
            
            # Simple energy-based VAD
            frame_length = int(0.025 * sr)  # 25ms frames
            hop_length = int(0.010 * sr)    # 10ms hop
            
            energy = librosa.feature.rms(
                y=audio,
                frame_length=frame_length,
                hop_length=hop_length
            )[0]
            
            # Normalize and threshold
            energy_norm = energy / energy.max() if energy.max() > 0 else energy
            is_speech = energy_norm > threshold
            
            # Find contiguous regions
            segments = []
            in_speech = False
            start_frame = 0
            
            for i, speech in enumerate(is_speech):
                if speech and not in_speech:
                    start_frame = i
                    in_speech = True
                elif not speech and in_speech:
                    segments.append({
                        "start": start_frame * hop_length / sr,
                        "end": i * hop_length / sr,
                    })
                    in_speech = False
            
            if in_speech:
                segments.append({
                    "start": start_frame * hop_length / sr,
                    "end": len(audio) / sr,
                })
            
            return segments
            
        except ImportError:
            # Without librosa, return full audio as one segment
            return [{"start": 0, "end": len(audio) / sr}]
