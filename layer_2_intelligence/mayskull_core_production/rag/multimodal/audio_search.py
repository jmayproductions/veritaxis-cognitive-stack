"""
Audio Content Search

Search audio content by transcription, speaker, sentiment, and audio features.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum

from mayskull.cognition.multimodal import ContentType
from mayskull.rag.multimodal.modal_indexer import MultimodalIndexer
from mayskull.rag.multimodal.modal_retriever import ModalRetriever, RetrievalConfig, RetrievalResult, RetrievalMode


class AudioQueryType(Enum):
    """Types of audio queries."""
    TRANSCRIPTION = "transcription"
    SPEAKER = "speaker"
    SENTIMENT = "sentiment"
    AUDIO_TYPE = "audio_type"
    DURATION = "duration"


@dataclass
class AudioSearchResult(RetrievalResult):
    """Audio search result with additional info."""
    transcription_match: float
    speaker_match: float
    sentiment_match: float
    audio_features_match: float
    duration_seconds: float


class AudioSearch:
    """
    Audio content search.
    
    Search audio files by:
    - Transcription content (find speech)
    - Speaker characteristics
    - Sentiment/emotion
    - Audio type (music, speech, etc.)
    - Duration and quality
    
    Example:
        audio_search = AudioSearch(indexer, retriever)
        
        # Search by transcription
        results = audio_search.search_by_transcription(
            text_embedding=text_embedding,
            query_text="machine learning discussion",
            top_k=5
        )
        
        # Search by speaker
        results = audio_search.search_by_speaker(
            speaker_id="speaker_123",
            top_k=10
        )
        
        # Search by sentiment
        results = audio_search.search_by_sentiment(
            sentiment="positive",
            min_score=0.7,
            top_k=5
        )
    """
    
    def __init__(
        self,
        indexer: MultimodalIndexer,
        retriever: ModalRetriever
    ):
        """
        Initialize audio search.
        
        Args:
            indexer: Multimodal indexer
            retriever: Modal retriever
        """
        self.indexer = indexer
        self.retriever = retriever
        self._search_stats = {
            "total_searches": 0,
            "by_query_type": {},
            "avg_results": 0
        }
    
    def search_by_transcription(
        self,
        text_embedding: List[float],
        query_text: str,
        top_k: int = 10,
        enable_fuzzy: bool = True
    ) -> List[AudioSearchResult]:
        """
        Search audio by transcription content.
        
        Args:
            text_embedding: Query text embedding
            query_text: Query text
            top_k: Number of results
            enable_fuzzy: Enable fuzzy keyword matching
        
        Returns:
            List of audio search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["transcription"] = \
            self._search_stats["by_query_type"].get("transcription", 0) + 1
        
        # Extract keywords
        keywords = [word.lower() for word in query_text.split() if len(word) > 3]
        
        # Cross-modal retrieval
        config = RetrievalConfig(top_k=top_k)
        results = self.retriever.retrieve(
            query_embedding=text_embedding,
            query_type=ContentType.TEXT,
            query_keywords=keywords,
            target_types=[ContentType.AUDIO],
            config=config
        )
        
        # Enhance with transcription analysis
        audio_results = []
        for result in results:
            entry = self.indexer.get_document(result.doc_id)
            if not entry:
                continue
            
            # Get transcription match
            transcription = entry.metadata.custom.get("transcription", "")
            transcription_match = self._compute_text_match(query_text, transcription)
            
            # Get audio metadata
            duration = entry.metadata.custom.get("duration_seconds", 0.0)
            
            audio_results.append(AudioSearchResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                similarity_score=result.similarity_score,
                rank=result.rank,
                metadata=result.metadata,
                matched_keywords=result.matched_keywords,
                retrieval_mode=result.retrieval_mode,
                transcription_match=transcription_match,
                speaker_match=0.0,
                sentiment_match=0.0,
                audio_features_match=0.0,
                duration_seconds=duration
            ))
        
        self._search_stats["avg_results"] = len(audio_results)
        
        return audio_results
    
    def search_by_speaker(
        self,
        speaker_id: Optional[str] = None,
        speaker_gender: Optional[str] = None,
        speaker_age_range: Optional[str] = None,
        top_k: int = 10
    ) -> List[AudioSearchResult]:
        """
        Search audio by speaker characteristics.
        
        Args:
            speaker_id: Speaker ID to match
            speaker_gender: Speaker gender
            speaker_age_range: Speaker age range
            top_k: Number of results
        
        Returns:
            List of audio search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["speaker"] = \
            self._search_stats["by_query_type"].get("speaker", 0) + 1
        
        # Get all audio files
        all_audio = self.indexer.search_by_content_type(ContentType.AUDIO, limit=1000)
        
        # Filter by speaker criteria
        scored_results = []
        for entry in all_audio:
            speakers = entry.metadata.custom.get("speakers", [])
            
            match_score = 0.0
            for speaker in speakers:
                score = 0.0
                
                if speaker_id and speaker.get("speaker_id") == speaker_id:
                    score += 1.0
                
                if speaker_gender and speaker.get("gender", "").lower() == speaker_gender.lower():
                    score += 0.5
                
                if speaker_age_range and speaker.get("age_range") == speaker_age_range:
                    score += 0.5
                
                match_score = max(match_score, score)
            
            if match_score > 0:
                scored_results.append((entry, match_score))
        
        # Sort by score
        scored_results.sort(key=lambda x: x[1], reverse=True)
        scored_results = scored_results[:top_k]
        
        # Create audio results
        audio_results = []
        for rank, (entry, score) in enumerate(scored_results, 1):
            audio_results.append(AudioSearchResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=score,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=[],
                retrieval_mode=RetrievalMode.UNIMODAL,
                transcription_match=0.0,
                speaker_match=score,
                sentiment_match=0.0,
                audio_features_match=0.0,
                duration_seconds=entry.metadata.custom.get("duration_seconds", 0.0)
            ))
        
        return audio_results
    
    def search_by_sentiment(
        self,
        sentiment: str,
        min_score: float = 0.5,
        top_k: int = 10
    ) -> List[AudioSearchResult]:
        """
        Search audio by sentiment.
        
        Args:
            sentiment: Sentiment to search ("positive", "negative", "neutral")
            min_score: Minimum sentiment score
            top_k: Number of results
        
        Returns:
            List of audio search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["sentiment"] = \
            self._search_stats["by_query_type"].get("sentiment", 0) + 1
        
        # Get all audio files
        all_audio = self.indexer.search_by_content_type(ContentType.AUDIO, limit=1000)
        
        # Filter by sentiment
        scored_results = []
        for entry in all_audio:
            audio_sentiment = entry.metadata.custom.get("sentiment", {})
            overall = audio_sentiment.get("overall", "neutral")
            confidence = audio_sentiment.get("confidence", 0.0)
            
            if overall.lower() == sentiment.lower() and confidence >= min_score:
                scored_results.append((entry, confidence))
        
        # Sort by confidence
        scored_results.sort(key=lambda x: x[1], reverse=True)
        scored_results = scored_results[:top_k]
        
        # Create audio results
        audio_results = []
        for rank, (entry, score) in enumerate(scored_results, 1):
            audio_results.append(AudioSearchResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=score,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=[sentiment],
                retrieval_mode=RetrievalMode.UNIMODAL,
                transcription_match=0.0,
                speaker_match=0.0,
                sentiment_match=score,
                audio_features_match=0.0,
                duration_seconds=entry.metadata.custom.get("duration_seconds", 0.0)
            ))
        
        return audio_results
    
    def search_by_audio_type(
        self,
        audio_types: List[str],
        top_k: int = 10
    ) -> List[AudioSearchResult]:
        """
        Search by audio classification type.
        
        Args:
            audio_types: Audio types (e.g., "speech", "music", "ambient")
            top_k: Number of results
        
        Returns:
            List of audio search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["audio_type"] = \
            self._search_stats["by_query_type"].get("audio_type", 0) + 1
        
        # Get all audio files
        all_audio = self.indexer.search_by_content_type(ContentType.AUDIO, limit=1000)
        
        # Filter by audio type
        audio_type_set = set(t.lower() for t in audio_types)
        scored_results = []
        
        for entry in all_audio:
            classifications = entry.metadata.custom.get("classifications", [])
            
            best_score = 0.0
            for class_label, confidence in classifications:
                if class_label.lower() in audio_type_set:
                    best_score = max(best_score, confidence)
            
            if best_score > 0.3:
                scored_results.append((entry, best_score))
        
        # Sort by score
        scored_results.sort(key=lambda x: x[1], reverse=True)
        scored_results = scored_results[:top_k]
        
        # Create audio results
        audio_results = []
        for rank, (entry, score) in enumerate(scored_results, 1):
            audio_results.append(AudioSearchResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=score,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=list(audio_type_set),
                retrieval_mode=RetrievalMode.UNIMODAL,
                transcription_match=0.0,
                speaker_match=0.0,
                sentiment_match=0.0,
                audio_features_match=score,
                duration_seconds=entry.metadata.custom.get("duration_seconds", 0.0)
            ))
        
        return audio_results
    
    def search_by_duration(
        self,
        min_duration: Optional[float] = None,
        max_duration: Optional[float] = None,
        top_k: int = 10
    ) -> List[AudioSearchResult]:
        """
        Search audio by duration range.
        
        Args:
            min_duration: Minimum duration in seconds
            max_duration: Maximum duration in seconds
            top_k: Number of results
        
        Returns:
            List of audio search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["duration"] = \
            self._search_stats["by_query_type"].get("duration", 0) + 1
        
        # Get all audio files
        all_audio = self.indexer.search_by_content_type(ContentType.AUDIO, limit=1000)
        
        # Filter by duration
        filtered_results = []
        for entry in all_audio:
            duration = entry.metadata.custom.get("duration_seconds", 0.0)
            
            if min_duration is not None and duration < min_duration:
                continue
            if max_duration is not None and duration > max_duration:
                continue
            
            filtered_results.append(entry)
        
        # Take top-k (sorted by most recent)
        filtered_results = sorted(
            filtered_results,
            key=lambda e: e.timestamp,
            reverse=True
        )[:top_k]
        
        # Create audio results
        audio_results = []
        for rank, entry in enumerate(filtered_results, 1):
            audio_results.append(AudioSearchResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=1.0,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=[],
                retrieval_mode=RetrievalMode.UNIMODAL,
                transcription_match=0.0,
                speaker_match=0.0,
                sentiment_match=0.0,
                audio_features_match=0.0,
                duration_seconds=entry.metadata.custom.get("duration_seconds", 0.0)
            ))
        
        return audio_results
    
    def search_by_audio_example(
        self,
        example_embedding: List[float],
        top_k: int = 10
    ) -> List[AudioSearchResult]:
        """
        Find similar audio by example (query-by-example).
        
        Args:
            example_embedding: Example audio embedding
            top_k: Number of results
        
        Returns:
            List of audio search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["example"] = \
            self._search_stats["by_query_type"].get("example", 0) + 1
        
        # Retrieve similar audio
        config = RetrievalConfig(top_k=top_k)
        results = self.retriever.retrieve(
            query_embedding=example_embedding,
            query_type=ContentType.AUDIO,
            target_types=[ContentType.AUDIO],
            config=config
        )
        
        # Convert to audio results
        audio_results = []
        for result in results:
            entry = self.indexer.get_document(result.doc_id)
            if not entry:
                continue
            
            audio_results.append(AudioSearchResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                similarity_score=result.similarity_score,
                rank=result.rank,
                metadata=result.metadata,
                matched_keywords=result.matched_keywords,
                retrieval_mode=result.retrieval_mode,
                transcription_match=0.0,
                speaker_match=0.0,
                sentiment_match=0.0,
                audio_features_match=result.similarity_score,
                duration_seconds=entry.metadata.custom.get("duration_seconds", 0.0)
            ))
        
        return audio_results
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get search statistics.
        
        Returns:
            Statistics dictionary
        """
        return self._search_stats.copy()
    
    def _compute_text_match(self, query: str, text: str) -> float:
        """Compute text matching score."""
        if not query or not text:
            return 0.0
        
        query_words = set(query.lower().split())
        text_words = set(text.lower().split())
        
        if not query_words:
            return 0.0
        
        intersection = len(query_words & text_words)
        return intersection / len(query_words)
