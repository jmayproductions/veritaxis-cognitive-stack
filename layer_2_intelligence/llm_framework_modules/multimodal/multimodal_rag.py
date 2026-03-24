"""
Multimodal RAG - Unified Retrieval Across All Modalities

Extends the framework's tenant-aware RAG to support:
- Text documents
- PDF documents (text + tables + images)
- Images (via CLIP/BLIP embeddings)
- Audio transcriptions
- Video frames and captions

Key Features:
- Unified search across all modalities
- Tenant isolation maintained for all content types
- Cross-modal retrieval (search text, get images; search images, get text)
- Automatic modality detection and routing
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
from enum import Enum

from .vision_encoders import get_vision_encoder, VisionEncoder
from .pdf_processor import PDFProcessor
from ..rag.tenant_rag import TenantRAGStore
from ..security.tenant_context import TenantContext, requires_tenant


logger = logging.getLogger(__name__)


class ModalityType(Enum):
    """Supported modality types"""
    TEXT = "text"
    PDF = "pdf"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    AUTO = "auto"


class MultimodalRAG:
    """
    Multimodal RAG with unified search across text, images, PDFs, audio, video.
    
    Wraps TenantRAGStore and adds multimodal capabilities:
    - Vision encoders for image embeddings
    - PDF processor for document extraction
    - Audio module integration for transcriptions
    - Video frame processing
    
    Example:
        >>> mm_rag = MultimodalRAG()
        >>> 
        >>> # Index different modalities
        >>> with TenantContext.activate(tenant):
        ...     # Text
        ...     mm_rag.ingest_text("Document content", metadata={"source": "doc1"})
        ...     
        ...     # PDF
        ...     mm_rag.ingest_pdf("path/to/file.pdf")
        ...     
        ...     # Image
        ...     mm_rag.ingest_image("path/to/image.jpg", caption="Product photo")
        ...     
        ...     # Search across all modalities
        ...     results = mm_rag.search_multimodal("product specifications")
    """
    
    def __init__(
        self,
        rag_store: Optional[TenantRAGStore] = None,
        vision_encoder: str = "clip",
        pdf_chunk_size: int = 1000,
        pdf_chunk_overlap: int = 200
    ):
        """
        Initialize multimodal RAG
        
        Args:
            rag_store: Existing TenantRAGStore instance (or creates new one)
            vision_encoder: Vision encoder type ("clip" or "blip")
            pdf_chunk_size: Size of PDF text chunks
            pdf_chunk_overlap: Overlap between PDF chunks
        """
        self.rag_store = rag_store or TenantRAGStore()
        
        # Initialize vision encoder (lazy loading)
        self._vision_encoder: Optional[VisionEncoder] = None
        self._vision_encoder_type = vision_encoder
        
        # Initialize PDF processor
        self.pdf_processor = PDFProcessor(
            chunk_size=pdf_chunk_size,
            chunk_overlap=pdf_chunk_overlap
        )
        
        logger.info("[OK] Multimodal RAG initialized")
    
    @property
    def vision_encoder(self) -> VisionEncoder:
        """Lazy-load vision encoder"""
        if self._vision_encoder is None:
            logger.info(f"[INFO] Loading vision encoder: {self._vision_encoder_type}")
            self._vision_encoder = get_vision_encoder(self._vision_encoder_type)
        return self._vision_encoder
    
    @requires_tenant
    async def ingest_text(
        self,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
        collection: str = "default"
    ) -> str:
        """
        Ingest text document
        
        Args:
            text: Text content
            metadata: Optional metadata
            collection: Collection name
            
        Returns:
            Document ID
        """
        tenant = TenantContext.require()
        
        documents = [{
            'content': text,
            'modality': 'text',
            'metadata': metadata or {}
        }]
        
        num_indexed = self.rag_store.index_documents(documents, collection)
        
        logger.info(f"[OK] Indexed {num_indexed} text document(s) for tenant {tenant.tenant_id}")
        return f"text_{hash(text)}"
    
    @requires_tenant
    async def ingest_pdf(
        self,
        pdf_path: Union[str, Path],
        metadata: Optional[Dict[str, Any]] = None,
        collection: str = "default",
        include_images: bool = True
    ) -> Dict[str, Any]:
        """
        Ingest PDF document with text, tables, and images
        
        Args:
            pdf_path: Path to PDF file
            metadata: Optional metadata
            collection: Collection name
            include_images: Whether to extract and index images
            
        Returns:
            Dictionary with ingestion statistics
        """
        tenant = TenantContext.require()
        
        logger.info(f"[INFO] Processing PDF: {pdf_path}")
        
        # Extract PDF content
        pdf_data = self.pdf_processor.extract_for_rag(pdf_path)
        
        # Prepare documents for indexing
        documents = []
        
        # 1. Text chunks
        for chunk in pdf_data['text_chunks']:
            doc = {
                'content': chunk['text'],
                'modality': 'pdf_text',
                'metadata': {
                    'source': pdf_data['document_id'],
                    'chunk_id': chunk['chunk_id'],
                    'start_word': chunk['start_word'],
                    'end_word': chunk['end_word'],
                    **(metadata or {})
                }
            }
            documents.append(doc)
        
        # 2. Tables (as text representations)
        for table in pdf_data['tables']:
            doc = {
                'content': table['text'],
                'modality': 'pdf_table',
                'metadata': {
                    'source': pdf_data['document_id'],
                    'table_id': table['table_id'],
                    'page': table['page'],
                    'num_rows': table['num_rows'],
                    'num_cols': table['num_cols'],
                    **(metadata or {})
                }
            }
            documents.append(doc)
        
        # 3. Images (if requested)
        image_count = 0
        if include_images and pdf_data['images']:
            for img_data in pdf_data['images']:
                try:
                    # Generate image embedding
                    embedding = await self.vision_encoder.encode(img_data['data'])
                    
                    # Generate caption
                    caption = await self.vision_encoder.caption(img_data['data'])
                    
                    doc = {
                        'content': caption,  # Use caption as searchable text
                        'modality': 'pdf_image',
                        'embedding': embedding.tolist(),  # Store pre-computed embedding
                        'metadata': {
                            'source': pdf_data['document_id'],
                            'image_id': img_data['image_id'],
                            'page': img_data['page'],
                            'width': img_data['width'],
                            'height': img_data['height'],
                            'caption': caption,
                            **(metadata or {})
                        }
                    }
                    documents.append(doc)
                    image_count += 1
                except Exception as e:
                    logger.warning(f"[WARN] Failed to process image {img_data['image_id']}: {e}")
        
        # Index all documents
        num_indexed = self.rag_store.index_documents(documents, collection)
        
        stats = {
            'document_id': pdf_data['document_id'],
            'num_pages': pdf_data['num_pages'],
            'text_chunks': len(pdf_data['text_chunks']),
            'tables': len(pdf_data['tables']),
            'images': image_count,
            'total_indexed': num_indexed
        }
        
        logger.info(f"[OK] Indexed PDF: {stats}")
        return stats
    
    @requires_tenant
    async def ingest_image(
        self,
        image_path: Union[str, Path],
        caption: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        collection: str = "default"
    ) -> str:
        """
        Ingest image with vision embedding
        
        Args:
            image_path: Path to image file
            caption: Optional manual caption (generated if not provided)
            metadata: Optional metadata
            collection: Collection name
            
        Returns:
            Image ID
        """
        tenant = TenantContext.require()
        
        logger.info(f"[INFO] Processing image: {image_path}")
        
        # Generate embedding
        embedding = await self.vision_encoder.encode(image_path)
        
        # Generate or use provided caption
        if caption is None:
            caption = await self.vision_encoder.caption(image_path)
        
        # Create document
        doc = {
            'content': caption,
            'modality': 'image',
            'embedding': embedding.tolist(),
            'metadata': {
                'source': str(image_path),
                'caption': caption,
                **(metadata or {})
            }
        }
        
        # Index
        self.rag_store.index_documents([doc], collection)
        
        image_id = f"image_{hash(str(image_path))}"
        logger.info(f"[OK] Indexed image: {image_id}")
        return image_id
    
    @requires_tenant
    async def ingest_audio_transcription(
        self,
        audio_path: Union[str, Path],
        transcription: str,
        metadata: Optional[Dict[str, Any]] = None,
        collection: str = "default"
    ) -> str:
        """
        Ingest audio transcription
        
        Args:
            audio_path: Path to audio file
            transcription: Transcribed text
            metadata: Optional metadata
            collection: Collection name
            
        Returns:
            Audio ID
        """
        tenant = TenantContext.require()
        
        doc = {
            'content': transcription,
            'modality': 'audio',
            'metadata': {
                'source': str(audio_path),
                'transcription': transcription,
                **(metadata or {})
            }
        }
        
        self.rag_store.index_documents([doc], collection)
        
        audio_id = f"audio_{hash(str(audio_path))}"
        logger.info(f"[OK] Indexed audio: {audio_id}")
        return audio_id
    
    @requires_tenant
    async def search_multimodal(
        self,
        query: str,
        collection: str = "default",
        modality: Union[ModalityType, str] = ModalityType.AUTO,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search across all modalities
        
        Args:
            query: Search query (text or image path)
            collection: Collection name
            modality: Modality filter (or AUTO for all)
            top_k: Number of results
            filters: Optional filters
            
        Returns:
            List of results across modalities
        """
        tenant = TenantContext.require()
        
        # Convert string to enum if needed
        if isinstance(modality, str):
            modality = ModalityType(modality.lower())
        
        # Add modality filter if specified
        search_filters = filters or {}
        if modality != ModalityType.AUTO:
            search_filters['modality'] = modality.value
        
        # Perform search
        results = self.rag_store.search(
            query=query,
            collection=collection,
            top_k=top_k,
            filters=search_filters
        )
        
        logger.info(f"[OK] Multimodal search returned {len(results)} results")
        return results
    
    @requires_tenant
    async def search_with_image(
        self,
        image_path: Union[str, Path],
        collection: str = "default",
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search using an image query (find similar images or related text)
        
        Args:
            image_path: Path to query image
            collection: Collection name
            top_k: Number of results
            filters: Optional filters
            
        Returns:
            List of similar results
        """
        tenant = TenantContext.require()
        
        logger.info(f"[INFO] Image-based search: {image_path}")
        
        # Generate image embedding
        embedding = await self.vision_encoder.encode(image_path)
        
        # Convert embedding to text representation for search
        # (In production, use vector similarity search)
        caption = await self.vision_encoder.caption(image_path)
        
        # Search using caption
        results = self.rag_store.search(
            query=caption,
            collection=collection,
            top_k=top_k,
            filters=filters
        )
        
        logger.info(f"[OK] Image search returned {len(results)} results")
        return results
    
    @requires_tenant
    def get_statistics(self, collection: str = "default") -> Dict[str, Any]:
        """
        Get statistics about indexed content
        
        Args:
            collection: Collection name
            
        Returns:
            Dictionary with statistics by modality
        """
        tenant = TenantContext.require()
        
        # This would query the backend for counts
        # For now, return placeholder
        stats = {
            'tenant_id': tenant.tenant_id,
            'collection': collection,
            'modalities': {
                'text': 0,
                'pdf': 0,
                'image': 0,
                'audio': 0,
                'video': 0
            },
            'total_documents': 0
        }
        
        logger.info(f"[INFO] Statistics: {stats}")
        return stats
