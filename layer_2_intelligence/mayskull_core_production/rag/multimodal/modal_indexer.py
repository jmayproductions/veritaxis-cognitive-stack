"""
Multimodal Document Indexer

Indexes documents by modality with specialized indices for each content type.
Enables efficient retrieval across image, audio, video, and text content.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set
from enum import Enum
import hashlib
from datetime import datetime

from mayskull.cognition.multimodal import ContentType, ModalityInfo


class IndexType(Enum):
    """Types of indices."""
    VECTOR = "vector"           # Embedding-based
    KEYWORD = "keyword"         # Text-based
    VISUAL = "visual"           # Visual features
    TEMPORAL = "temporal"       # Time-based
    METADATA = "metadata"       # Structured metadata


@dataclass
class DocumentMetadata:
    """Metadata for indexed document."""
    doc_id: str
    title: Optional[str]
    content_type: ContentType
    source: str
    created_at: datetime
    size_bytes: int
    checksum: str
    tags: Set[str]
    custom: Dict[str, Any]


@dataclass
class IndexEntry:
    """Entry in multimodal index."""
    doc_id: str
    content_type: ContentType
    embedding: List[float]
    metadata: DocumentMetadata
    index_types: Set[IndexType]
    feature_vectors: Dict[str, List[float]]
    keywords: Set[str]
    timestamp: datetime


@dataclass
class IndexStats:
    """Statistics about indices."""
    total_documents: int
    by_content_type: Dict[ContentType, int]
    by_index_type: Dict[IndexType, int]
    total_size_bytes: int
    index_size_mb: float
    last_updated: datetime


class MultimodalIndexer:
    """
    Multimodal document indexer.
    
    Indexes documents by modality with specialized indices:
    - Vector indices for embeddings
    - Keyword indices for text
    - Visual indices for images/video
    - Temporal indices for audio/video
    - Metadata indices for structured data
    
    Example:
        indexer = MultimodalIndexer()
        
        # Index text document
        indexer.index_document(
            content=text_bytes,
            content_type=ContentType.TEXT,
            embedding=text_embedding,
            metadata={"title": "Report", "author": "John"}
        )
        
        # Index image
        indexer.index_document(
            content=image_bytes,
            content_type=ContentType.IMAGE,
            embedding=image_embedding,
            metadata={"scene": "outdoor", "objects": ["tree", "sky"]}
        )
        
        # Get statistics
        stats = indexer.get_statistics()
        print(f"Total docs: {stats.total_documents}")
    """
    
    def __init__(self, embedding_dim: int = 768):
        """
        Initialize multimodal indexer.
        
        Args:
            embedding_dim: Dimension of embeddings
        """
        self.embedding_dim = embedding_dim
        self._indices: Dict[str, IndexEntry] = {}
        self._vector_index: Dict[ContentType, List[str]] = {
            ct: [] for ct in ContentType
        }
        self._keyword_index: Dict[str, Set[str]] = {}
        self._metadata_index: Dict[str, Set[str]] = {}
        self._created_at = datetime.now()
    
    def index_document(
        self,
        content: bytes,
        content_type: ContentType,
        embedding: List[float],
        metadata: Optional[Dict[str, Any]] = None,
        title: Optional[str] = None,
        tags: Optional[Set[str]] = None,
        keywords: Optional[Set[str]] = None,
        feature_vectors: Optional[Dict[str, List[float]]] = None
    ) -> str:
        """
        Index a document.
        
        Args:
            content: Document content bytes
            content_type: Content type
            embedding: Document embedding vector
            metadata: Optional metadata
            title: Optional title
            tags: Optional tags
            keywords: Optional keywords for text search
            feature_vectors: Optional additional feature vectors
        
        Returns:
            Document ID
        """
        # Generate document ID
        doc_id = self._generate_doc_id(content)
        
        # Create document metadata
        doc_metadata = DocumentMetadata(
            doc_id=doc_id,
            title=title,
            content_type=content_type,
            source="user_upload",
            created_at=datetime.now(),
            size_bytes=len(content),
            checksum=hashlib.sha256(content).hexdigest(),
            tags=tags or set(),
            custom=metadata or {}
        )
        
        # Determine index types
        index_types = self._determine_index_types(content_type)
        
        # Create index entry
        entry = IndexEntry(
            doc_id=doc_id,
            content_type=content_type,
            embedding=embedding,
            metadata=doc_metadata,
            index_types=index_types,
            feature_vectors=feature_vectors or {},
            keywords=keywords or set(),
            timestamp=datetime.now()
        )
        
        # Store in main index
        self._indices[doc_id] = entry
        
        # Update specialized indices
        self._update_vector_index(doc_id, content_type)
        self._update_keyword_index(doc_id, keywords or set())
        self._update_metadata_index(doc_id, doc_metadata)
        
        return doc_id
    
    def index_batch(
        self,
        documents: List[tuple[bytes, ContentType, List[float], Optional[Dict[str, Any]]]]
    ) -> List[str]:
        """
        Index multiple documents.
        
        Args:
            documents: List of (content, content_type, embedding, metadata) tuples
        
        Returns:
            List of document IDs
        """
        doc_ids = []
        for content, content_type, embedding, metadata in documents:
            doc_id = self.index_document(content, content_type, embedding, metadata)
            doc_ids.append(doc_id)
        return doc_ids
    
    def get_document(self, doc_id: str) -> Optional[IndexEntry]:
        """
        Get document by ID.
        
        Args:
            doc_id: Document ID
        
        Returns:
            Index entry or None
        """
        return self._indices.get(doc_id)
    
    def search_by_content_type(
        self,
        content_type: ContentType,
        limit: int = 10
    ) -> List[IndexEntry]:
        """
        Get documents by content type.
        
        Args:
            content_type: Content type to filter
            limit: Maximum results
        
        Returns:
            List of index entries
        """
        doc_ids = self._vector_index.get(content_type, [])
        return [self._indices[doc_id] for doc_id in doc_ids[:limit]]
    
    def search_by_keywords(
        self,
        keywords: Set[str],
        require_all: bool = False
    ) -> List[IndexEntry]:
        """
        Search by keywords.
        
        Args:
            keywords: Keywords to search
            require_all: Whether all keywords must match
        
        Returns:
            List of matching entries
        """
        if not keywords:
            return []
        
        # Find documents matching keywords
        matching_docs = None
        for keyword in keywords:
            docs = self._keyword_index.get(keyword.lower(), set())
            if matching_docs is None:
                matching_docs = docs.copy()
            elif require_all:
                matching_docs &= docs
            else:
                matching_docs |= docs
        
        if not matching_docs:
            return []
        
        return [self._indices[doc_id] for doc_id in matching_docs if doc_id in self._indices]
    
    def search_by_metadata(
        self,
        key: str,
        value: Any
    ) -> List[IndexEntry]:
        """
        Search by metadata field.
        
        Args:
            key: Metadata key
            value: Metadata value
        
        Returns:
            List of matching entries
        """
        meta_key = f"{key}:{value}"
        doc_ids = self._metadata_index.get(meta_key, set())
        return [self._indices[doc_id] for doc_id in doc_ids if doc_id in self._indices]
    
    def search_by_tags(self, tags: Set[str]) -> List[IndexEntry]:
        """
        Search by tags.
        
        Args:
            tags: Tags to search
        
        Returns:
            List of matching entries
        """
        matching_docs = set()
        for doc_id, entry in self._indices.items():
            if entry.metadata.tags & tags:
                matching_docs.add(doc_id)
        
        return [self._indices[doc_id] for doc_id in matching_docs]
    
    def delete_document(self, doc_id: str) -> bool:
        """
        Delete document from index.
        
        Args:
            doc_id: Document ID
        
        Returns:
            True if deleted, False if not found
        """
        if doc_id not in self._indices:
            return False
        
        entry = self._indices[doc_id]
        
        # Remove from vector index
        content_type = entry.content_type
        if doc_id in self._vector_index[content_type]:
            self._vector_index[content_type].remove(doc_id)
        
        # Remove from keyword index
        for keyword in entry.keywords:
            if keyword in self._keyword_index:
                self._keyword_index[keyword].discard(doc_id)
        
        # Remove from metadata index
        for key, value in entry.metadata.custom.items():
            meta_key = f"{key}:{value}"
            if meta_key in self._metadata_index:
                self._metadata_index[meta_key].discard(doc_id)
        
        # Remove from main index
        del self._indices[doc_id]
        
        return True
    
    def update_metadata(
        self,
        doc_id: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """
        Update document metadata.
        
        Args:
            doc_id: Document ID
            metadata: New metadata
        
        Returns:
            True if updated, False if not found
        """
        if doc_id not in self._indices:
            return False
        
        entry = self._indices[doc_id]
        entry.metadata.custom.update(metadata)
        
        # Update metadata index
        self._update_metadata_index(doc_id, entry.metadata)
        
        return True
    
    def get_statistics(self) -> IndexStats:
        """
        Get index statistics.
        
        Returns:
            Index statistics
        """
        by_content_type = {}
        total_size = 0
        
        for entry in self._indices.values():
            ct = entry.content_type
            by_content_type[ct] = by_content_type.get(ct, 0) + 1
            total_size += entry.metadata.size_bytes
        
        by_index_type = {}
        for entry in self._indices.values():
            for idx_type in entry.index_types:
                by_index_type[idx_type] = by_index_type.get(idx_type, 0) + 1
        
        # Estimate index size (embeddings + overhead)
        index_size_mb = (
            len(self._indices) * self.embedding_dim * 4 +  # Embeddings (float32)
            len(self._keyword_index) * 100 +  # Keyword index
            len(self._metadata_index) * 100  # Metadata index
        ) / (1024 * 1024)
        
        return IndexStats(
            total_documents=len(self._indices),
            by_content_type=by_content_type,
            by_index_type=by_index_type,
            total_size_bytes=total_size,
            index_size_mb=index_size_mb,
            last_updated=datetime.now()
        )
    
    def clear(self):
        """Clear all indices."""
        self._indices.clear()
        for ct in ContentType:
            self._vector_index[ct].clear()
        self._keyword_index.clear()
        self._metadata_index.clear()
    
    def _generate_doc_id(self, content: bytes) -> str:
        """Generate unique document ID."""
        return hashlib.sha256(content).hexdigest()[:16]
    
    def _determine_index_types(self, content_type: ContentType) -> Set[IndexType]:
        """Determine which index types to use."""
        index_types = {IndexType.VECTOR, IndexType.METADATA}
        
        if content_type == ContentType.TEXT:
            index_types.add(IndexType.KEYWORD)
        elif content_type in {ContentType.IMAGE, ContentType.VIDEO}:
            index_types.add(IndexType.VISUAL)
        elif content_type in {ContentType.AUDIO, ContentType.VIDEO}:
            index_types.add(IndexType.TEMPORAL)
        
        return index_types
    
    def _update_vector_index(self, doc_id: str, content_type: ContentType):
        """Update vector index."""
        if doc_id not in self._vector_index[content_type]:
            self._vector_index[content_type].append(doc_id)
    
    def _update_keyword_index(self, doc_id: str, keywords: Set[str]):
        """Update keyword index."""
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower not in self._keyword_index:
                self._keyword_index[keyword_lower] = set()
            self._keyword_index[keyword_lower].add(doc_id)
    
    def _update_metadata_index(self, doc_id: str, metadata: DocumentMetadata):
        """Update metadata index."""
        for key, value in metadata.custom.items():
            meta_key = f"{key}:{value}"
            if meta_key not in self._metadata_index:
                self._metadata_index[meta_key] = set()
            self._metadata_index[meta_key].add(doc_id)
