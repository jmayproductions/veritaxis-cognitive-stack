"""
Audio-Multimodal Integration

Connects the existing audio module to multimodal RAG for unified search
across audio transcriptions, text, PDFs, and images.
"""

import asyncio
from typing import Union, Dict, Any, Optional, List
from pathlib import Path

from modules.audio.core import transcribe_audio, TranscriptionResult
from modules.multimodal.multimodal_rag import MultimodalRAG
from security.tenant_context import TenantContext, requires_tenant


class AudioMultimodalAdapter:
    """
    Adapter to integrate audio module with multimodal RAG
    
    Features:
    - Transcribe audio files
    - Index transcriptions in multimodal RAG
    - Search across audio, text, images, and PDFs
    - Preserve speaker information and timestamps
    """
    
    def __init__(self, multimodal_rag: Optional[MultimodalRAG] = None):
        """
        Initialize audio-multimodal adapter
        
        Args:
            multimodal_rag: Existing MultimodalRAG instance (creates new if None)
        """
        self.mm_rag = multimodal_rag or MultimodalRAG()
    
    @requires_tenant
    async def process_and_index_audio(
        self,
        audio_path: Union[str, Path],
        provider: str = "whisper",
        metadata: Optional[Dict[str, Any]] = None,
        collection: str = "default",
        include_timestamps: bool = True
    ) -> Dict[str, Any]:
        """
        Transcribe audio and index in multimodal RAG
        
        Args:
            audio_path: Path to audio file
            provider: Audio provider (whisper, azure, elevenlabs)
            metadata: Optional metadata
            collection: RAG collection name
            include_timestamps: Include word-level timestamps
            
        Returns:
            Dictionary with transcription and indexing results
        """
        tenant = TenantContext.require()
        
        # Transcribe audio using existing audio module
        transcription = transcribe_audio(
            str(audio_path),
            provider=provider
        )
        
        # Prepare metadata
        audio_metadata = {
            "source": str(audio_path),
            "language": transcription.language,
            "duration": transcription.duration,
            "confidence": transcription.confidence,
            "provider": provider,
            **(metadata or {})
        }
        
        # Add timestamp information if available
        if include_timestamps and transcription.segments:
            audio_metadata["segments"] = transcription.segments
        if include_timestamps and transcription.words:
            audio_metadata["words"] = transcription.words
        
        # Index in multimodal RAG
        audio_id = await self.mm_rag.ingest_audio_transcription(
            audio_path=audio_path,
            transcription=transcription.text,
            metadata=audio_metadata,
            collection=collection
        )
        
        return {
            "audio_id": audio_id,
            "transcription": transcription.text,
            "language": transcription.language,
            "duration": transcription.duration,
            "word_count": len(transcription.text.split()),
            "indexed": True
        }
    
    @requires_tenant
    async def batch_process_audio(
        self,
        audio_paths: List[Union[str, Path]],
        provider: str = "whisper",
        collection: str = "default"
    ) -> List[Dict[str, Any]]:
        """
        Process multiple audio files in batch
        
        Args:
            audio_paths: List of audio file paths
            provider: Audio provider
            collection: RAG collection name
            
        Returns:
            List of processing results
        """
        results = []
        
        for audio_path in audio_paths:
            try:
                result = await self.process_and_index_audio(
                    audio_path=audio_path,
                    provider=provider,
                    collection=collection
                )
                results.append({
                    "path": str(audio_path),
                    "status": "success",
                    **result
                })
            except Exception as e:
                results.append({
                    "path": str(audio_path),
                    "status": "error",
                    "error": str(e)
                })
        
        return results
    
    @requires_tenant
    async def search_audio_content(
        self,
        query: str,
        collection: str = "default",
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search audio transcriptions
        
        Args:
            query: Search query
            collection: RAG collection name
            top_k: Number of results
            
        Returns:
            List of matching audio transcriptions
        """
        # Search only audio modality
        results = await self.mm_rag.search_multimodal(
            query=query,
            collection=collection,
            modality="audio",
            top_k=top_k
        )
        
        return results
    
    @requires_tenant
    async def search_across_all_media(
        self,
        query: str,
        collection: str = "default",
        top_k: int = 10
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Search across audio, text, images, and PDFs
        
        Args:
            query: Search query
            collection: RAG collection name
            top_k: Number of results per modality
            
        Returns:
            Dictionary mapping modality to results
        """
        # Search all modalities
        all_results = await self.mm_rag.search_multimodal(
            query=query,
            collection=collection,
            modality="auto",
            top_k=top_k * 4  # Get more results to split by modality
        )
        
        # Group by modality
        by_modality = {
            "audio": [],
            "text": [],
            "pdf": [],
            "image": []
        }
        
        for result in all_results:
            modality = result.get("modality", "text")
            
            # Map modality variations
            if modality.startswith("pdf_"):
                modality = "pdf"
            
            if modality in by_modality:
                by_modality[modality].append(result)
        
        # Limit each modality to top_k
        for modality in by_modality:
            by_modality[modality] = by_modality[modality][:top_k]
        
        return by_modality


# Convenience functions
async def transcribe_and_index(
    audio_path: Union[str, Path],
    tenant_id: str,
    provider: str = "whisper",
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to transcribe and index audio
    
    Args:
        audio_path: Path to audio file
        tenant_id: Tenant ID
        provider: Audio provider
        **kwargs: Additional arguments for processing
        
    Returns:
        Processing result
    """
    from security.tenant_context import TenantIdentity
    
    tenant = TenantIdentity(tenant_id=tenant_id)
    adapter = AudioMultimodalAdapter()
    
    with TenantContext.activate(tenant):
        return await adapter.process_and_index_audio(
            audio_path=audio_path,
            provider=provider,
            **kwargs
        )


async def search_audio(
    query: str,
    tenant_id: str,
    **kwargs
) -> List[Dict[str, Any]]:
    """
    Convenience function to search audio content
    
    Args:
        query: Search query
        tenant_id: Tenant ID
        **kwargs: Additional search arguments
        
    Returns:
        Search results
    """
    from security.tenant_context import TenantIdentity
    
    tenant = TenantIdentity(tenant_id=tenant_id)
    adapter = AudioMultimodalAdapter()
    
    with TenantContext.activate(tenant):
        return await adapter.search_audio_content(query=query, **kwargs)
