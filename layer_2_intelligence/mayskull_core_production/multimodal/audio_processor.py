"""
MaySkull Audio Processor

Audio processing with Whisper transcription and audio embeddings.
"""

from typing import Any, Optional, Dict, List
from uuid import UUID
import logging
import time
import io

import numpy as np

from .modal_processor import ModalProcessor
from .modality import ModalityType, ModalityCapability
from .schemas import (
    ProcessedModal,
    ModalEmbedding,
    ModalityMetadata,
    ModalityConfig
)

logger = logging.getLogger(__name__)


class AudioProcessor(ModalProcessor):
    """
    Audio processor with Whisper transcription and audio analysis.
    
    Capabilities:
    - Audio transcription (Whisper)
    - Audio embeddings
    - Format conversion
    - Feature extraction (MFCC, spectral features)
    - Duration analysis
    """
    
    def __init__(
        self,
        config: Optional[ModalityConfig] = None,
        modality_type: ModalityType = ModalityType.AUDIO
    ):
        super().__init__(config, modality_type)
        
        self._capabilities = {
            ModalityCapability.INGEST,
            ModalityCapability.VALIDATE,
            ModalityCapability.NORMALIZE,
            ModalityCapability.EMBED,
            ModalityCapability.EXTRACT_FEATURES,
            ModalityCapability.TRANSCRIBE,
            ModalityCapability.COMPRESS,
            ModalityCapability.SEGMENT,
        }
        
        # Model placeholders
        self._whisper_model = None
        self._audio_model = None
        
        # Supported formats
        self.supported_formats = {
            'wav', 'mp3', 'ogg', 'flac', 'm4a', 'aac'
        }
    
    def initialize(self) -> bool:
        """Initialize Whisper and audio processing models"""
        if self._initialized:
            return True
        
        try:
            # Try to import librosa for audio processing
            try:
                import librosa
                logger.info("librosa available for audio processing")
            except ImportError:
                logger.warning("librosa not installed, limited audio capabilities")
            
            # Try to import Whisper for transcription
            try:
                import whisper
                
                model_name = self.config.audio_model.replace("whisper-", "")
                logger.info(f"Loading Whisper model: {model_name}")
                
                self._whisper_model = whisper.load_model(model_name)
                logger.info("Whisper model loaded successfully")
                
            except ImportError:
                logger.warning("whisper not installed, transcription unavailable")
            except Exception as e:
                logger.error(f"Failed to load Whisper: {e}")
            
            self._initialized = True
            logger.info("Audio processor initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize audio processor: {e}")
            return False
    
    def can_process(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata] = None
    ) -> bool:
        """Check if data can be processed as audio"""
        # Check if numpy array (audio samples)
        if isinstance(data, np.ndarray):
            return True
        
        # Check if bytes
        if isinstance(data, bytes):
            return True
        
        # Check if file path
        if isinstance(data, str):
            ext = data.lower().split('.')[-1]
            return ext in self.supported_formats
        
        # Check metadata
        if metadata:
            return metadata.modality_type == ModalityType.AUDIO
        
        return False
    
    def process(
        self,
        data: Any,
        input_id: UUID,
        metadata: Optional[ModalityMetadata] = None
    ) -> ProcessedModal:
        """Process audio and extract features"""
        start_time = time.time()
        
        result = ProcessedModal(
            input_id=input_id,
            modality_type=ModalityType.AUDIO,
            processor_name="AudioProcessor",
            processor_version="1.0",
            gpu_used=False
        )
        
        try:
            # Validate input
            is_valid, error_msg = self.validate_input(data, metadata)
            if not is_valid:
                result.errors.append(f"Validation failed: {error_msg}")
                return result
            
            # Load audio
            audio, sample_rate = self._load_audio(data)
            if audio is None:
                result.errors.append("Failed to load audio")
                return result
            
            # Extract features
            result.features = self.extract_features(audio, sample_rate)
            
            # Generate embedding
            embedding = self.embed(audio)
            if embedding:
                result.embedding = embedding
            else:
                result.warnings.append("Failed to generate embedding")
            
            # Transcribe audio (if available)
            try:
                text = self._transcribe(audio, sample_rate)
                if text:
                    result.extracted_text = text
            except Exception as e:
                result.warnings.append(f"Transcription failed: {e}")
            
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
            result.errors.append(str(e))
        
        result.processing_time_ms = (time.time() - start_time) * 1000
        return result
    
    def embed(self, data: Any) -> Optional[ModalEmbedding]:
        """Generate audio embedding"""
        if not self._initialized:
            if not self.initialize():
                return None
        
        try:
            # Load audio
            audio, sample_rate = self._load_audio(data)
            if audio is None:
                return None
            
            # Generate spectral features as embedding
            try:
                import librosa
                
                # MFCC features
                mfcc = librosa.feature.mfcc(
                    y=audio,
                    sr=sample_rate,
                    n_mfcc=40
                )
                
                # Average over time
                embedding_vector = np.mean(mfcc, axis=1)
                
                # Pad to standard dimension if needed
                target_dim = 512
                if len(embedding_vector) < target_dim:
                    embedding_vector = np.pad(
                        embedding_vector,
                        (0, target_dim - len(embedding_vector)),
                        mode='constant'
                    )
                elif len(embedding_vector) > target_dim:
                    embedding_vector = embedding_vector[:target_dim]
                
                return ModalEmbedding(
                    modality_type=ModalityType.AUDIO,
                    vector=embedding_vector,
                    dimension=len(embedding_vector),
                    model_name="librosa-mfcc",
                    model_version="1.0",
                    normalized=False
                ).normalize()
                
            except ImportError:
                # Dummy embedding
                logger.warning("Using dummy audio embedding (librosa not available)")
                embedding_vector = np.random.randn(512) * 0.1
                
                return ModalEmbedding(
                    modality_type=ModalityType.AUDIO,
                    vector=embedding_vector,
                    dimension=len(embedding_vector),
                    model_name="dummy",
                    model_version="1.0",
                    normalized=False
                )
            
        except Exception as e:
            logger.error(f"Failed to generate audio embedding: {e}")
            return None
    
    def extract_features(self, audio: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """Extract audio features"""
        try:
            duration = len(audio) / sample_rate
            
            features = {
                'duration_seconds': duration,
                'sample_rate': sample_rate,
                'num_samples': len(audio),
                'mean_amplitude': float(np.mean(np.abs(audio))),
                'max_amplitude': float(np.max(np.abs(audio))),
            }
            
            # Additional features if librosa available
            try:
                import librosa
                
                # Zero crossing rate
                zcr = librosa.feature.zero_crossing_rate(audio)[0]
                features['zero_crossing_rate'] = float(np.mean(zcr))
                
                # Spectral centroid
                spectral_centroids = librosa.feature.spectral_centroid(
                    y=audio,
                    sr=sample_rate
                )[0]
                features['spectral_centroid'] = float(np.mean(spectral_centroids))
                
                # RMS energy
                rms = librosa.feature.rms(y=audio)[0]
                features['rms_energy'] = float(np.mean(rms))
                
            except ImportError:
                pass
            
            return features
            
        except Exception as e:
            logger.error(f"Failed to extract audio features: {e}")
            return {}
    
    def _load_audio(self, data: Any) -> tuple[Optional[np.ndarray], int]:
        """Load audio from various input types"""
        target_sr = self.config.audio_sample_rate
        
        # Handle numpy array directly (no librosa needed)
        if isinstance(data, np.ndarray):
            return data, target_sr
        
        # For file paths and bytes, need librosa
        try:
            import librosa
            
            if isinstance(data, str):
                # File path
                audio, sr = librosa.load(data, sr=target_sr)
                return audio, sr
            
            elif isinstance(data, bytes):
                # Audio bytes
                audio, sr = librosa.load(io.BytesIO(data), sr=target_sr)
                return audio, sr
            
            else:
                logger.error(f"Unsupported audio data type: {type(data)}")
                return None, 0
                
        except ImportError:
            logger.error("librosa not installed, cannot load audio from files/bytes")
            return None, 0
        except Exception as e:
            logger.error(f"Failed to load audio: {e}")
            return None, 0
    
    def _transcribe(self, audio: np.ndarray, sample_rate: int) -> Optional[str]:
        """Transcribe audio using Whisper"""
        if not self._whisper_model:
            return None
        
        try:
            # Resample if needed
            if sample_rate != 16000:
                try:
                    import librosa
                    audio = librosa.resample(
                        audio,
                        orig_sr=sample_rate,
                        target_sr=16000
                    )
                except:
                    pass
            
            # Transcribe
            result = self._whisper_model.transcribe(audio)
            return result.get('text', '').strip()
            
        except Exception as e:
            logger.error(f"Whisper transcription failed: {e}")
            return None
    
    def cleanup(self):
        """Cleanup audio models and resources"""
        self._whisper_model = None
        self._audio_model = None
        super().cleanup()
