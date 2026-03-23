# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Document Indexer
# ═══════════════════════════════════════════════════════════════════════════════
# Document processing and indexing for RAG.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreException,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class DocumentType(Enum):
    """Types of documents."""
    TEXT = auto()
    MARKDOWN = auto()
    HTML = auto()
    PDF = auto()
    CODE = auto()
    JSON = auto()
    CSV = auto()


@dataclass
class Document:
    """A document to be indexed."""
    id: str
    content: str
    doc_type: DocumentType = DocumentType.TEXT
    title: Optional[str] = None
    source: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    @classmethod
    def create(
        cls,
        content: str,
        doc_type: DocumentType = DocumentType.TEXT,
        **kwargs,
    ) -> Document:
        """Factory method to create a document."""
        return cls(
            id=str(uuid.uuid4()),
            content=content,
            doc_type=doc_type,
            **kwargs,
        )
    
    @property
    def content_hash(self) -> str:
        """Get hash of content for deduplication."""
        return hashlib.sha256(self.content.encode()).hexdigest()[:16]


@dataclass
class Chunk:
    """A chunk from a document."""
    id: str
    document_id: str
    content: str
    index: int
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    token_count: int = 0
    
    @classmethod
    def create(
        cls,
        document_id: str,
        content: str,
        index: int,
        **kwargs,
    ) -> Chunk:
        """Factory method to create a chunk."""
        return cls(
            id=f"{document_id}_{index}",
            document_id=document_id,
            content=content,
            index=index,
            **kwargs,
        )


@dataclass
class ChunkingConfig:
    """Configuration for chunking."""
    chunk_size: int = 512  # tokens
    chunk_overlap: int = 64  # tokens
    min_chunk_size: int = 50
    separator_pattern: str = r'\n\n|\n(?=[A-Z])|(?<=[.!?])\s+'
    respect_sentence_boundaries: bool = True
    include_metadata: bool = True


# ═══════════════════════════════════════════════════════════════════════════════
# DOCUMENT INDEXER
# ═══════════════════════════════════════════════════════════════════════════════

class DocumentIndexer(BaseModule[Document, List[Chunk]]):
    """
    Document processor and indexer.
    
    Features:
    - Multiple chunking strategies
    - Document type handling
    - Metadata extraction
    - Embedding generation
    
    Example:
        indexer = DocumentIndexer()
        
        doc = Document.create(
            content="Long document text...",
            title="My Document",
        )
        
        async with indexer.lifecycle() as idx:
            chunks = await idx.process(doc)
    """
    
    MODULE_NAME: ClassVar[str] = "DocumentIndexer"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"rag", "indexing"}
    
    def __init__(
        self,
        config: Optional[ChunkingConfig] = None,
        embedder: Optional[Callable[[str], Any]] = None,
        **kwargs,
    ):
        """
        Initialize the indexer.
        
        Args:
            config: Chunking configuration
            embedder: Function to generate embeddings
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._config = config or ChunkingConfig()
        self._embedder = embedder
        self._documents: Dict[str, Document] = {}
        self._chunks: Dict[str, Chunk] = {}
    
    def set_embedder(self, embedder: Callable[[str], Any]) -> None:
        """Set the embedding function."""
        self._embedder = embedder
    
    async def process(
        self,
        document: Document,
        generate_embeddings: bool = True,
    ) -> Result[List[Chunk], Exception]:
        """
        Process a document into chunks.
        
        Args:
            document: Document to process
            generate_embeddings: Whether to generate embeddings
            
        Returns:
            Result containing chunks or error
        """
        try:
            # Store document
            self._documents[document.id] = document
            
            # Preprocess based on type
            content = self._preprocess(document)
            
            # Split into chunks
            raw_chunks = self._split_content(content)
            
            # Create chunk objects
            chunks = []
            for i, chunk_content in enumerate(raw_chunks):
                chunk = Chunk.create(
                    document_id=document.id,
                    content=chunk_content,
                    index=i,
                    metadata={
                        "document_title": document.title,
                        "document_source": document.source,
                        "chunk_index": i,
                        "total_chunks": len(raw_chunks),
                    } if self._config.include_metadata else {},
                    token_count=self._estimate_tokens(chunk_content),
                )
                
                # Generate embedding
                if generate_embeddings and self._embedder:
                    import asyncio
                    
                    result = self._embedder(chunk_content)
                    if asyncio.iscoroutine(result):
                        chunk.embedding = await result
                    else:
                        chunk.embedding = result
                
                chunks.append(chunk)
                self._chunks[chunk.id] = chunk
            
            await self._emit_event("document_indexed", {
                "document_id": document.id,
                "chunk_count": len(chunks),
            })
            
            return Ok(chunks)
            
        except Exception as e:
            return Err(CoreException(f"Failed to process document: {e}", cause=e))
    
    def _preprocess(self, document: Document) -> str:
        """Preprocess document based on type."""
        content = document.content
        
        if document.doc_type == DocumentType.HTML:
            # Strip HTML tags
            content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL)
            content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL)
            content = re.sub(r'<[^>]+>', ' ', content)
            content = re.sub(r'\s+', ' ', content)
            
        elif document.doc_type == DocumentType.MARKDOWN:
            # Keep markdown but normalize whitespace
            content = re.sub(r'\n{3,}', '\n\n', content)
            
        elif document.doc_type == DocumentType.CODE:
            # Preserve code structure
            pass
        
        return content.strip()
    
    def _split_content(self, content: str) -> List[str]:
        """Split content into chunks."""
        if len(content) < self._config.min_chunk_size:
            return [content]
        
        chunks = []
        
        if self._config.respect_sentence_boundaries:
            # Split by sentences/paragraphs
            segments = re.split(self._config.separator_pattern, content)
            segments = [s.strip() for s in segments if s.strip()]
        else:
            # Just use fixed-size windows
            words = content.split()
            segments = []
            for i in range(0, len(words), self._config.chunk_size):
                segments.append(' '.join(words[i:i + self._config.chunk_size]))
        
        # Combine segments into chunks of appropriate size
        current_chunk = []
        current_size = 0
        
        for segment in segments:
            segment_tokens = self._estimate_tokens(segment)
            
            if current_size + segment_tokens > self._config.chunk_size:
                if current_chunk:
                    chunks.append(' '.join(current_chunk))
                    
                    # Handle overlap
                    if self._config.chunk_overlap > 0:
                        overlap_text = ' '.join(current_chunk)
                        overlap_words = overlap_text.split()[-self._config.chunk_overlap:]
                        current_chunk = overlap_words
                        current_size = len(overlap_words)
                    else:
                        current_chunk = []
                        current_size = 0
            
            current_chunk.append(segment)
            current_size += segment_tokens
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count (rough approximation)."""
        # Rough estimate: ~4 characters per token
        return len(text) // 4
    
    def get_document(self, document_id: str) -> Optional[Document]:
        """Get a document by ID."""
        return self._documents.get(document_id)
    
    def get_chunks(self, document_id: str) -> List[Chunk]:
        """Get all chunks for a document."""
        return [
            chunk for chunk in self._chunks.values()
            if chunk.document_id == document_id
        ]
    
    def get_all_chunks(self) -> List[Chunk]:
        """Get all chunks."""
        return list(self._chunks.values())
    
    async def _execute(
        self,
        input: Document,
        context: ExecutionContext,
    ) -> Result[List[Chunk], Exception]:
        """Execute via BaseModule interface."""
        return await self.process(input)
