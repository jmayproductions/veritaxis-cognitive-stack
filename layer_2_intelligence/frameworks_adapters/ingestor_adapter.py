"""
Universal Ingestor Integration Adapter

Wires Universal Ingestor for document processing and ingestion
into S_TIER_LLM_CORE workflows. Handles PDFs, images, videos, and code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol, Union
import asyncio
import logging

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class ContentType(str, Enum):
    """Supported content types."""
    PDF = "pdf"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    TEXT = "text"
    CODE = "code"
    STRUCTURED = "structured"  # JSON, CSV, etc.
    UNKNOWN = "unknown"


@dataclass
class IngestedDocument:
    """Result of document ingestion."""
    doc_id: str
    source_path: str
    content_type: ContentType
    extracted_text: str
    metadata: Dict[str, Any]
    chunks: List["DocumentChunk"] = field(default_factory=list)
    embeddings: Optional[List[List[float]]] = None
    tables: List[Dict[str, Any]] = field(default_factory=list)
    images: List[Dict[str, Any]] = field(default_factory=list)
    processing_time_ms: float = 0.0
    
    @property
    def word_count(self) -> int:
        return len(self.extracted_text.split())
    
    @property
    def has_tables(self) -> bool:
        return len(self.tables) > 0


@dataclass
class DocumentChunk:
    """A chunk of an ingested document."""
    chunk_id: str
    doc_id: str
    content: str
    start_offset: int
    end_offset: int
    page_number: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IngestorConfig:
    """Configuration for ingestion."""
    # Processing mode
    mode: str = "balanced"  # fast, balanced, full
    
    # Chunking
    chunk_size: int = 512
    chunk_overlap: int = 50
    
    # OCR
    enable_ocr: bool = True
    ocr_language: str = "eng"
    
    # Table extraction
    extract_tables: bool = True
    
    # Image handling
    extract_images: bool = True
    process_image_text: bool = True
    
    # Video handling
    extract_keyframes: bool = True
    max_frames: int = 100
    
    # Output
    generate_embeddings: bool = True
    embedding_model: str = "default"


@dataclass
class BatchResult:
    """Result of batch ingestion."""
    total_files: int
    successful: int
    failed: int
    documents: List[IngestedDocument]
    errors: Dict[str, str]
    total_time_ms: float


# ═══════════════════════════════════════════════════════════════════════════════
# PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════

class IngestorProtocol(Protocol):
    """Protocol for ingestion backends."""
    async def ingest(self, path: str, config: Dict[str, Any]) -> Dict[str, Any]: ...


class EmbedderProtocol(Protocol):
    """Protocol for embedding generation."""
    async def embed(self, texts: List[str]) -> List[List[float]]: ...


class StorageProtocol(Protocol):
    """Protocol for document storage."""
    async def store(self, doc_id: str, data: Dict[str, Any]) -> bool: ...
    async def retrieve(self, doc_id: str) -> Optional[Dict[str, Any]]: ...


# ═══════════════════════════════════════════════════════════════════════════════
# INGESTOR ADAPTER
# ═══════════════════════════════════════════════════════════════════════════════

class IngestorAdapter:
    """
    Adapts Universal Ingestor for S_TIER_LLM_CORE integration.
    
    Features:
    - Multi-format ingestion (PDF, images, video, code)
    - Automatic chunking
    - Optional embedding generation
    - Table/image extraction
    - Batch processing
    
    Example:
        adapter = IngestorAdapter()
        doc = await adapter.ingest("path/to/document.pdf")
        chunks = doc.chunks
    """
    
    def __init__(
        self,
        backend: Optional[IngestorProtocol] = None,
        embedder: Optional[EmbedderProtocol] = None,
        storage: Optional[StorageProtocol] = None,
        config: Optional[IngestorConfig] = None,
    ):
        self._backend = backend
        self._embedder = embedder
        self._storage = storage
        self._config = config or IngestorConfig()
        self._processed: Dict[str, IngestedDocument] = {}
    
    def _detect_content_type(self, path: str) -> ContentType:
        """Detect content type from file extension."""
        ext = Path(path).suffix.lower()
        
        type_map = {
            ".pdf": ContentType.PDF,
            ".png": ContentType.IMAGE,
            ".jpg": ContentType.IMAGE,
            ".jpeg": ContentType.IMAGE,
            ".webp": ContentType.IMAGE,
            ".gif": ContentType.IMAGE,
            ".bmp": ContentType.IMAGE,
            ".mp4": ContentType.VIDEO,
            ".webm": ContentType.VIDEO,
            ".avi": ContentType.VIDEO,
            ".mov": ContentType.VIDEO,
            ".mp3": ContentType.AUDIO,
            ".wav": ContentType.AUDIO,
            ".txt": ContentType.TEXT,
            ".md": ContentType.TEXT,
            ".py": ContentType.CODE,
            ".js": ContentType.CODE,
            ".ts": ContentType.CODE,
            ".java": ContentType.CODE,
            ".cpp": ContentType.CODE,
            ".c": ContentType.CODE,
            ".json": ContentType.STRUCTURED,
            ".csv": ContentType.STRUCTURED,
            ".xml": ContentType.STRUCTURED,
            ".yaml": ContentType.STRUCTURED,
            ".yml": ContentType.STRUCTURED,
        }
        
        return type_map.get(ext, ContentType.UNKNOWN)
    
    def _chunk_text(self, text: str, doc_id: str) -> List[DocumentChunk]:
        """Split text into overlapping chunks."""
        chunks = []
        words = text.split()
        
        chunk_size = self._config.chunk_size
        overlap = self._config.chunk_overlap
        
        i = 0
        chunk_idx = 0
        
        while i < len(words):
            chunk_words = words[i:i + chunk_size]
            chunk_text = " ".join(chunk_words)
            
            # Calculate offsets (approximate)
            start_offset = len(" ".join(words[:i]))
            end_offset = start_offset + len(chunk_text)
            
            chunks.append(DocumentChunk(
                chunk_id=f"{doc_id}_chunk_{chunk_idx}",
                doc_id=doc_id,
                content=chunk_text,
                start_offset=start_offset,
                end_offset=end_offset,
            ))
            
            i += chunk_size - overlap
            chunk_idx += 1
        
        return chunks
    
    async def ingest(
        self,
        source: Union[str, Path],
        config: Optional[IngestorConfig] = None,
    ) -> IngestedDocument:
        """
        Ingest a document from a file path.
        
        Args:
            source: Path to the file
            config: Optional override config
            
        Returns:
            IngestedDocument with extracted content
        """
        import time
        import uuid
        
        start = time.perf_counter()
        cfg = config or self._config
        path = str(source)
        
        # Generate doc ID
        doc_id = f"doc_{uuid.uuid4().hex[:12]}"
        content_type = self._detect_content_type(path)
        
        # Extract text based on content type
        extracted_text = ""
        metadata: Dict[str, Any] = {
            "source": path,
            "content_type": content_type.value,
        }
        tables: List[Dict[str, Any]] = []
        images: List[Dict[str, Any]] = []
        
        if self._backend:
            # Use backend for extraction
            try:
                result = await self._backend.ingest(path, {
                    "mode": cfg.mode,
                    "ocr": cfg.enable_ocr,
                    "extract_tables": cfg.extract_tables,
                })
                extracted_text = result.get("text", "")
                metadata.update(result.get("metadata", {}))
                tables = result.get("tables", [])
                images = result.get("images", [])
            except Exception as e:
                logger.error(f"Backend extraction failed: {e}")
        else:
            # Fallback: basic file reading
            if content_type in (ContentType.TEXT, ContentType.CODE):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        extracted_text = f.read()
                except Exception as e:
                    logger.error(f"File read failed: {e}")
        
        # Chunk the text
        chunks = self._chunk_text(extracted_text, doc_id)
        
        # Generate embeddings if enabled
        embeddings = None
        if cfg.generate_embeddings and self._embedder and chunks:
            try:
                chunk_texts = [c.content for c in chunks]
                embeddings = await self._embedder.embed(chunk_texts)
            except Exception as e:
                logger.warning(f"Embedding generation failed: {e}")
        
        processing_time = (time.perf_counter() - start) * 1000
        
        doc = IngestedDocument(
            doc_id=doc_id,
            source_path=path,
            content_type=content_type,
            extracted_text=extracted_text,
            metadata=metadata,
            chunks=chunks,
            embeddings=embeddings,
            tables=tables,
            images=images,
            processing_time_ms=processing_time,
        )
        
        # Store if storage available
        if self._storage:
            await self._storage.store(doc_id, doc.__dict__)
        
        self._processed[doc_id] = doc
        return doc
    
    async def ingest_batch(
        self,
        sources: List[Union[str, Path]],
        config: Optional[IngestorConfig] = None,
        max_concurrency: int = 4,
    ) -> BatchResult:
        """
        Ingest multiple documents in parallel.
        
        Args:
            sources: List of file paths
            config: Optional override config
            max_concurrency: Max parallel ingestions
            
        Returns:
            BatchResult with all processed documents
        """
        import time
        
        start = time.perf_counter()
        
        semaphore = asyncio.Semaphore(max_concurrency)
        documents: List[IngestedDocument] = []
        errors: Dict[str, str] = {}
        
        async def ingest_one(source: Union[str, Path]) -> Optional[IngestedDocument]:
            async with semaphore:
                try:
                    return await self.ingest(source, config)
                except Exception as e:
                    errors[str(source)] = str(e)
                    return None
        
        tasks = [ingest_one(s) for s in sources]
        results = await asyncio.gather(*tasks)
        
        documents = [r for r in results if r is not None]
        
        total_time = (time.perf_counter() - start) * 1000
        
        return BatchResult(
            total_files=len(sources),
            successful=len(documents),
            failed=len(errors),
            documents=documents,
            errors=errors,
            total_time_ms=total_time,
        )
    
    async def ingest_directory(
        self,
        directory: Union[str, Path],
        patterns: Optional[List[str]] = None,
        recursive: bool = True,
        config: Optional[IngestorConfig] = None,
    ) -> BatchResult:
        """
        Ingest all matching files from a directory.
        
        Args:
            directory: Directory path
            patterns: Glob patterns to match (default: all supported)
            recursive: Search subdirectories
            config: Optional override config
            
        Returns:
            BatchResult with all processed documents
        """
        import glob
        
        dir_path = Path(directory)
        if not dir_path.is_dir():
            return BatchResult(
                total_files=0,
                successful=0,
                failed=0,
                documents=[],
                errors={"directory": f"Not a directory: {directory}"},
                total_time_ms=0.0,
            )
        
        # Default patterns
        if not patterns:
            patterns = [
                "**/*.pdf", "**/*.txt", "**/*.md",
                "**/*.png", "**/*.jpg", "**/*.jpeg",
                "**/*.py", "**/*.js", "**/*.ts",
                "**/*.json", "**/*.csv",
            ]
        
        # Collect files
        files: List[str] = []
        for pattern in patterns:
            search_pattern = str(dir_path / pattern)
            if recursive:
                files.extend(glob.glob(search_pattern, recursive=True))
            else:
                files.extend(glob.glob(search_pattern))
        
        # Deduplicate
        files = list(set(files))
        
        return await self.ingest_batch(files, config)
    
    def get_document(self, doc_id: str) -> Optional[IngestedDocument]:
        """Retrieve a previously ingested document."""
        return self._processed.get(doc_id)
    
    def list_documents(self) -> List[str]:
        """List all ingested document IDs."""
        return list(self._processed.keys())
    
    def clear(self) -> None:
        """Clear all cached documents."""
        self._processed.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# PIPELINE INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════════

class IngestorPipeline:
    """
    Pipeline that combines ingestion with RAG indexing.
    
    Ingest → Chunk → Embed → Index
    """
    
    def __init__(
        self,
        ingestor: IngestorAdapter,
        rag_indexer: Optional[Any] = None,
    ):
        self._ingestor = ingestor
        self._indexer = rag_indexer
    
    async def process_and_index(
        self,
        source: Union[str, Path],
    ) -> IngestedDocument:
        """
        Ingest a document and add it to the RAG index.
        
        Args:
            source: Path to the document
            
        Returns:
            IngestedDocument (also indexed)
        """
        doc = await self._ingestor.ingest(source)
        
        if self._indexer and doc.chunks:
            for chunk in doc.chunks:
                await self._indexer.add(
                    content=chunk.content,
                    metadata={
                        "doc_id": doc.doc_id,
                        "chunk_id": chunk.chunk_id,
                        "source": doc.source_path,
                    },
                )
        
        return doc


# ═══════════════════════════════════════════════════════════════════════════════
# FACTORY
# ═══════════════════════════════════════════════════════════════════════════════

def create_ingestor(
    mode: str = "balanced",
    enable_ocr: bool = True,
    generate_embeddings: bool = True,
    embedder: Optional[EmbedderProtocol] = None,
) -> IngestorAdapter:
    """
    Factory for creating configured IngestorAdapter.
    
    Args:
        mode: Processing mode (fast, balanced, full)
        enable_ocr: Enable OCR for images/PDFs
        generate_embeddings: Generate embeddings for chunks
        embedder: Optional embedder implementation
        
    Returns:
        Configured IngestorAdapter
    """
    config = IngestorConfig(
        mode=mode,
        enable_ocr=enable_ocr,
        generate_embeddings=generate_embeddings,
    )
    return IngestorAdapter(
        embedder=embedder,
        config=config,
    )


__all__ = [
    "IngestorAdapter",
    "IngestorConfig",
    "IngestorPipeline",
    "IngestedDocument",
    "DocumentChunk",
    "ContentType",
    "BatchResult",
    "create_ingestor",
]
