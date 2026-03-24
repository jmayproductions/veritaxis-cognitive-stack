# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Audio Memory Backend
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audio Memory Backend

Specialized memory storage for audio content with acoustic features.

Features:
- Audio embeddings via spectral features
- Speech transcription storage
- Speaker identification
- Acoustic scene classification
- Temporal audio segmentation
- Music and speech separation

Storage:
- Embeddings: MFCC-based or learned audio embeddings
- Transcriptions: Speech-to-text output
- Metadata: Duration, sample rate, format, language
- Features: Pitch, tempo, spectral characteristics
- Associations: Related audio clips, synchronized video

Example:
    audio_memory = AudioMemory(config=config)
    
    # Store audio with transcription
    memory_id = audio_memory.store_audio(
        audio_path="recordings/interview.wav",
        embedding=audio_embedding,
        transcription="Hello, how are you today?",
        speaker_id="speaker_001",
        language="en"
    )
    
    # Search by transcription
    results = audio_memory.find_by_text("how are you")
    
    # Search by acoustic similarity
    similar = audio_memory.find_similar_audio(query_embedding)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID, uuid4
from datetime import datetime
import numpy as np
import logging

from mayskull.multimodal.modality import ModalityType
from mayskull.multimodal.schemas import ModalEmbedding, ModalityMetadata
from .modal_memory_router import (
    ModalMemoryBackend,
    ModalMemoryEntry,
    ModalMemoryQuery,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# Audio-Specific Metadata
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class AudioFeatures:
    """Acoustic features extracted from audio."""
    
    # Basic properties
    duration_seconds: float
    sample_rate: int
    channels: int  # 1=mono, 2=stereo
    format: str  # wav, mp3, etc.
    file_size_bytes: Optional[int] = None
    
    # Spectral features
    mfcc_mean: Optional[np.ndarray] = None
    mfcc_std: Optional[np.ndarray] = None
    spectral_centroid: Optional[float] = None
    spectral_rolloff: Optional[float] = None
    zero_crossing_rate: Optional[float] = None
    rms_energy: Optional[float] = None
    
    # Pitch and rhythm
    pitch_mean: Optional[float] = None
    pitch_std: Optional[float] = None
    tempo_bpm: Optional[float] = None
    
    # Content classification
    is_speech: bool = False
    is_music: bool = False
    is_noise: bool = False
    audio_class: Optional[str] = None  # speech, music, ambient, noise
    
    # Speech-specific
    num_speakers: Optional[int] = None
    speech_rate_wpm: Optional[float] = None  # Words per minute
    
    # Silence detection
    silence_ratio: Optional[float] = None  # Proportion of silence
    num_pauses: Optional[int] = None


@dataclass
class AudioMemoryMetadata(ModalityMetadata):
    """Extended metadata for audio memories."""
    
    features: Optional[AudioFeatures] = None
    transcription: Optional[str] = None
    language: Optional[str] = None  # ISO 639-1 code (en, es, fr, etc.)
    
    # Speaker information
    speaker_id: Optional[str] = None
    speaker_name: Optional[str] = None
    num_speakers: int = 1
    
    # Context
    recording_date: Optional[datetime] = None
    recording_location: Optional[str] = None
    recording_device: Optional[str] = None
    
    # Content tags
    content_tags: List[str] = field(default_factory=list)  # interview, music, podcast
    emotions: List[str] = field(default_factory=list)  # happy, sad, angry, etc.


# ═══════════════════════════════════════════════════════════════════════════════
# Audio Memory Backend
# ═══════════════════════════════════════════════════════════════════════════════

class AudioMemory(ModalMemoryBackend):
    """
    Memory backend optimized for audio content.
    
    Supports speech recognition, acoustic analysis, and audio similarity search.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(modality=ModalityType.AUDIO)
        self.config = config or {}
        
        # Transcription index (for text-based audio search)
        self.transcription_index: Dict[str, Set[UUID]] = {}  # word → audio IDs
        
        # Speaker index
        self.speaker_index: Dict[str, List[UUID]] = {}
        
        # Audio classification index
        self.audio_class_index: Dict[str, Set[UUID]] = {}  # speech/music/noise
        
        # Language index
        self.language_index: Dict[str, Set[UUID]] = {}
        
        # Enable full-text search
        self.enable_transcription_search = self.config.get(
            "enable_transcription_search", True
        )
        
        logger.info("AudioMemory backend initialized")
    
    def store_audio(
        self,
        audio_reference: Any,
        embedding: ModalEmbedding,
        features: Optional[AudioFeatures] = None,
        transcription: Optional[str] = None,
        speaker_id: Optional[str] = None,
        language: Optional[str] = None,
        metadata: Optional[AudioMemoryMetadata] = None,
        **kwargs
    ) -> UUID:
        """
        Store audio with acoustic features and transcription.
        
        Args:
            audio_reference: File path, URL, or numpy array
            embedding: Audio embedding vector
            features: Extracted acoustic features
            transcription: Speech-to-text output
            speaker_id: Speaker identifier
            language: Language code (en, es, etc.)
            metadata: Extended audio metadata
            **kwargs: Additional ModalMemoryEntry fields
        
        Returns:
            UUID of stored audio memory
        """
        memory_id = uuid4()
        
        # Create metadata if not provided
        if not metadata:
            metadata = AudioMemoryMetadata(
                modality_type=ModalityType.AUDIO,
                format=kwargs.get("format", "wav"),
                size_bytes=kwargs.get("size_bytes", 0),
                features=features,
                transcription=transcription,
                language=language,
                speaker_id=speaker_id,
            )
        
        # Create memory entry
        entry = ModalMemoryEntry(
            memory_id=memory_id,
            modality=ModalityType.AUDIO,
            embedding=embedding,
            content_reference=audio_reference,
            metadata=metadata,
            stored_at=datetime.now(),
            accessed_at=datetime.now(),
            **kwargs
        )
        
        # Store in parent backend
        stored_id = super().store(entry)
        
        # Index features
        if features:
            self._index_features(memory_id, features)
        
        # Index transcription
        if transcription and self.enable_transcription_search:
            self._index_transcription(memory_id, transcription)
        
        # Index speaker
        if speaker_id:
            if speaker_id not in self.speaker_index:
                self.speaker_index[speaker_id] = []
            self.speaker_index[speaker_id].append(memory_id)
        
        # Index language
        if language:
            if language not in self.language_index:
                self.language_index[language] = set()
            self.language_index[language].add(memory_id)
        
        return stored_id
    
    def _index_features(self, memory_id: UUID, features: AudioFeatures) -> None:
        """Index acoustic features for filtering."""
        # Index audio class (speech, music, noise)
        if features.audio_class:
            audio_class = features.audio_class.lower()
            if audio_class not in self.audio_class_index:
                self.audio_class_index[audio_class] = set()
            self.audio_class_index[audio_class].add(memory_id)
    
    def _index_transcription(self, memory_id: UUID, transcription: str) -> None:
        """Index transcription words for text search."""
        # Simple word tokenization
        words = transcription.lower().split()
        
        for word in words:
            # Remove punctuation
            word = ''.join(c for c in word if c.isalnum())
            if not word:
                continue
            
            if word not in self.transcription_index:
                self.transcription_index[word] = set()
            self.transcription_index[word].add(memory_id)
    
    def find_by_text(
        self,
        query_text: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """
        Find audio clips by searching transcriptions.
        
        Args:
            query_text: Search query (words or phrase)
            top_k: Number of results
        
        Returns:
            List of matching audio memories
        """
        if not self.enable_transcription_search:
            logger.warning("Transcription search is disabled")
            return []
        
        # Tokenize query
        query_words = query_text.lower().split()
        query_words = [''.join(c for c in w if c.isalnum()) for w in query_words]
        query_words = [w for w in query_words if w]
        
        if not query_words:
            return []
        
        # Find matching audio IDs
        matching_ids: Dict[UUID, int] = {}  # ID → match count
        
        for word in query_words:
            if word in self.transcription_index:
                for audio_id in self.transcription_index[word]:
                    matching_ids[audio_id] = matching_ids.get(audio_id, 0) + 1
        
        # Sort by match count (more matching words = higher rank)
        sorted_ids = sorted(
            matching_ids.keys(),
            key=lambda aid: matching_ids[aid],
            reverse=True
        )
        
        # Get entries
        entries = [
            self.storage[aid] for aid in sorted_ids[:top_k]
            if aid in self.storage
        ]
        
        return entries
    
    def find_by_speaker(
        self,
        speaker_id: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """Find all audio clips from a specific speaker."""
        if speaker_id not in self.speaker_index:
            return []
        
        audio_ids = self.speaker_index[speaker_id]
        entries = [self.storage[aid] for aid in audio_ids if aid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_by_language(
        self,
        language: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """Find audio clips in a specific language."""
        if language not in self.language_index:
            return []
        
        audio_ids = self.language_index[language]
        entries = [self.storage[aid] for aid in audio_ids if aid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_by_class(
        self,
        audio_class: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """
        Find audio by classification (speech, music, ambient, noise).
        
        Args:
            audio_class: Audio type (speech/music/ambient/noise)
            top_k: Number of results
        
        Returns:
            List of matching audio memories
        """
        audio_class_lower = audio_class.lower()
        
        if audio_class_lower not in self.audio_class_index:
            return []
        
        audio_ids = self.audio_class_index[audio_class_lower]
        entries = [self.storage[aid] for aid in audio_ids if aid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_similar_audio(
        self,
        query_embedding: ModalEmbedding,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[ModalMemoryEntry, float]]:
        """
        Find acoustically similar audio using embeddings.
        
        Args:
            query_embedding: Query audio embedding
            top_k: Number of results
            filters: Optional filters (language, speaker, class)
        
        Returns:
            List of (entry, similarity_score) tuples
        """
        # Build query object
        query = ModalMemoryQuery(
            query_embedding=query_embedding,
            target_modalities=[ModalityType.AUDIO],
            top_k=top_k,
            similarity_threshold=0.0
        )
        
        # Get base results
        results = super().retrieve(query)
        
        # Apply audio-specific filters
        if filters:
            filtered_results = []
            for entry, score in results:
                if not isinstance(entry.metadata, AudioMemoryMetadata):
                    continue
                
                metadata = entry.metadata
                
                # Filter by language
                if "language" in filters:
                    if metadata.language != filters["language"]:
                        continue
                
                # Filter by speaker
                if "speaker_id" in filters:
                    if metadata.speaker_id != filters["speaker_id"]:
                        continue
                
                # Filter by audio class
                if "audio_class" in filters:
                    features = metadata.features
                    if not features or features.audio_class != filters["audio_class"]:
                        continue
                
                # Filter by duration
                if "min_duration" in filters:
                    features = metadata.features
                    if not features or features.duration_seconds < filters["min_duration"]:
                        continue
                
                if "max_duration" in filters:
                    features = metadata.features
                    if not features or features.duration_seconds > filters["max_duration"]:
                        continue
                
                filtered_results.append((entry, score))
            
            return filtered_results
        
        return results
    
    def get_transcription(self, memory_id: UUID) -> Optional[str]:
        """Get transcription for an audio memory."""
        entry = self.storage.get(memory_id)
        if not entry:
            return None
        
        if isinstance(entry.metadata, AudioMemoryMetadata):
            return entry.metadata.transcription
        
        return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audio memory statistics."""
        stats = {
            "total_audio": len(self.storage),
            "indexed_words": len(self.transcription_index),
            "speakers": len(self.speaker_index),
            "languages": len(self.language_index),
            "audio_classes": len(self.audio_class_index),
        }
        
        # Count audio with transcriptions
        audio_with_transcription = sum(
            1 for entry in self.storage.values()
            if isinstance(entry.metadata, AudioMemoryMetadata)
            and entry.metadata.transcription is not None
        )
        stats["audio_with_transcription"] = audio_with_transcription
        
        # Average duration
        durations = []
        for entry in self.storage.values():
            if isinstance(entry.metadata, AudioMemoryMetadata):
                features = entry.metadata.features
                if features:
                    durations.append(features.duration_seconds)
        
        if durations:
            stats["avg_duration_seconds"] = np.mean(durations)
            stats["total_duration_seconds"] = np.sum(durations)
        else:
            stats["avg_duration_seconds"] = 0.0
            stats["total_duration_seconds"] = 0.0
        
        return stats
