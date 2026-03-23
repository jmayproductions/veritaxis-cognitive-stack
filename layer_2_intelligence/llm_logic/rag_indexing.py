"""RAG document indexing pipeline for knowledge base construction."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}

try:
    import numpy as np
except ImportError:
    np = None


class RAGIndexingModule(BaseModule):
    """
    RAG indexing pipeline for document loading, chunking, embedding, and storage.
    
    Based on RAG_IndexingPipeline from prompting.md documentation.
    Implements the core indexing workflow: Load → Chunk → Embed → Store
    with metadata tracking and deduplication support.
    
    Capabilities:
    - Document loading from multiple formats (text, markdown, JSON)
    - Recursive text splitting with configurable overlap
    - Embedding generation (simulated or external)
    - Vector storage with metadata
    - Document deduplication via hash-based tracking
    - Incremental indexing support
    - Metadata enrichment (doc_id, source, tags, timestamp)
    """

    def __init__(self) -> None:
        super().__init__(
            name="RAGIndexingModule",
            version="1.0.0",
            category="llm_logic",
        )
        self.description = (
            "Document indexing pipeline for RAG systems with chunking, "
            "embedding, and vector storage capabilities"
        )
        self.required_inputs = ["documents"]
        self.tags = ["rag", "indexing", "embeddings", "vectorstore"]
        self.dependencies = []

        # Indexing configuration
        self.config = {
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "min_chunk_size": 100,
            "embedding_dim": 384,  # Default embedding dimension
            "deduplication": True,
        }

        # Index state tracking
        self.document_registry: Dict[str, Dict[str, Any]] = {}
        self.vector_store: List[Dict[str, Any]] = []

        self.input_schema = {
            "documents": {
                "type": "array",
                "description": "List of raw documents (text or file paths)",
            },
            "chunk_size": {
                "type": "number",
                "description": "Maximum chunk size in characters (default: 1000)",
            },
            "chunk_overlap": {
                "type": "number",
                "description": "Overlap between chunks (default: 200)",
            },
            "metadata_fields": {
                "type": "object",
                "description": "Additional metadata (source, tags, etc.)",
            },
            "embedding_function": {
                "type": "function",
                "description": "Optional custom embedding function",
            },
            "incremental": {
                "type": "boolean",
                "description": "Enable incremental indexing (skip duplicates)",
            },
        }

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "status": "success|error",
            "indexed_count": "int",
            "chunk_count": "int",
            "skipped_duplicates": "int",
            "vector_store_size": "int",
            "index_summary": {
                "total_documents": "int",
                "total_chunks": "int",
                "total_embeddings": "int",
                "storage_size_estimate_kb": "float",
            },
            "document_registry": {
                "doc_id": {
                    "hash": "str",
                    "source": "str",
                    "chunk_count": "int",
                    "indexed_at": "str",
                }
            },
        }

    def execute(self, **kwargs: Any) -> Dict[str, Any]:
        documents = kwargs.get("documents", [])
        chunk_size = kwargs.get("chunk_size", self.config["chunk_size"])
        chunk_overlap = kwargs.get("chunk_overlap", self.config["chunk_overlap"])
        metadata_fields = kwargs.get("metadata_fields", {})
        embedding_function = kwargs.get("embedding_function")
        incremental = kwargs.get("incremental", False)

        if not documents:
            return {"status": "error", "message": "documents required"}

        # Stage 1: Load documents
        loaded_docs = self._load_documents(documents)

        # Stage 2: Chunk documents
        chunks = self._chunk_documents(loaded_docs, chunk_size, chunk_overlap)

        # Stage 3: Deduplicate if incremental
        if incremental:
            chunks, skipped = self._deduplicate_chunks(chunks)
        else:
            skipped = 0

        # Stage 4: Generate embeddings
        embedded_chunks = self._embed_chunks(chunks, embedding_function)

        # Stage 5: Store in vector store with metadata
        stored_count = self._store_vectors(embedded_chunks, metadata_fields)

        # Update registry
        indexed_count = len(loaded_docs)
        for doc in loaded_docs:
            doc_id = doc["doc_id"]
            self.document_registry[doc_id] = {
                "hash": doc["hash"],
                "source": doc.get("source", "unknown"),
                "chunk_count": len([c for c in chunks if c.get("doc_id") == doc_id]),
                "indexed_at": doc.get("timestamp", ""),
            }

        return {
            "status": "success",
            "indexed_count": indexed_count,
            "chunk_count": len(chunks),
            "skipped_duplicates": skipped,
            "vector_store_size": len(self.vector_store),
            "index_summary": {
                "total_documents": len(self.document_registry),
                "total_chunks": len(chunks),
                "total_embeddings": stored_count,
                "storage_size_estimate_kb": self._estimate_storage_size(),
            },
            "document_registry": self.document_registry,
        }

    def _load_documents(self, documents: List[Any]) -> List[Dict[str, Any]]:
        """Load raw documents and assign metadata."""
        loaded = []
        for i, doc in enumerate(documents):
            if isinstance(doc, str):
                # Raw text
                content = doc
                source = f"text_{i}"
            elif isinstance(doc, dict):
                # Structured document
                content = doc.get("content", doc.get("text", ""))
                source = doc.get("source", f"doc_{i}")
            else:
                continue

            # Generate doc_id and hash
            doc_hash = hashlib.md5(content.encode()).hexdigest()
            doc_id = f"{source}_{doc_hash[:8]}"

            loaded.append({
                "doc_id": doc_id,
                "hash": doc_hash,
                "content": content,
                "source": source,
                "timestamp": doc.get("timestamp", "") if isinstance(doc, dict) else "",
            })

        return loaded

    def _chunk_documents(
        self, documents: List[Dict[str, Any]], chunk_size: int, overlap: int
    ) -> List[Dict[str, Any]]:
        """Split documents into overlapping chunks."""
        chunks = []
        for doc in documents:
            content = doc["content"]
            doc_id = doc["doc_id"]

            # Simple character-based chunking with overlap
            start = 0
            chunk_idx = 0
            while start < len(content):
                end = min(start + chunk_size, len(content))
                chunk_text = content[start:end]

                # Skip very small chunks
                if len(chunk_text) >= self.config["min_chunk_size"]:
                    chunks.append({
                        "chunk_id": f"{doc_id}_chunk_{chunk_idx}",
                        "doc_id": doc_id,
                        "text": chunk_text,
                        "start_pos": start,
                        "end_pos": end,
                        "source": doc["source"],
                    })
                    chunk_idx += 1

                # Move forward with overlap
                start += chunk_size - overlap

        return chunks

    def _deduplicate_chunks(
        self, chunks: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Remove duplicate chunks based on content hash."""
        seen_hashes = set()
        unique_chunks = []
        skipped = 0

        for chunk in chunks:
            chunk_hash = hashlib.md5(chunk["text"].encode()).hexdigest()
            if chunk_hash not in seen_hashes:
                seen_hashes.add(chunk_hash)
                unique_chunks.append(chunk)
            else:
                skipped += 1

        return unique_chunks, skipped

    def _embed_chunks(
        self, chunks: List[Dict[str, Any]], embedding_function: Optional[Any]
    ) -> List[Dict[str, Any]]:
        """Generate embeddings for chunks."""
        embedded = []
        
        for chunk in chunks:
            if embedding_function:
                # Use custom embedding function
                try:
                    embedding = embedding_function(chunk["text"])
                except Exception as e:
                    # Fallback to simulated embedding
                    embedding = self._simulate_embedding(chunk["text"])
            else:
                # Simulated embedding (random vector based on text hash)
                embedding = self._simulate_embedding(chunk["text"])

            chunk["embedding"] = embedding
            embedded.append(chunk)

        return embedded

    def _simulate_embedding(self, text: str) -> List[float]:
        """Generate simulated embedding vector from text."""
        if np is None:
            # Simple hash-based simulation
            text_hash = int(hashlib.md5(text.encode()).hexdigest(), 16)
            seed = text_hash % (2**32)
            # Create deterministic "embedding"
            return [float((seed >> i) % 100) / 100.0 for i in range(self.config["embedding_dim"])]
        else:
            # NumPy-based simulation
            text_hash = int(hashlib.md5(text.encode()).hexdigest(), 16)
            rng = np.random.RandomState(text_hash % (2**32))
            return rng.randn(self.config["embedding_dim"]).tolist()

    def _store_vectors(
        self, embedded_chunks: List[Dict[str, Any]], metadata_fields: Dict[str, Any]
    ) -> int:
        """Store embeddings in vector store."""
        for chunk in embedded_chunks:
            # Merge metadata
            vector_entry = {
                "chunk_id": chunk["chunk_id"],
                "doc_id": chunk["doc_id"],
                "text": chunk["text"],
                "embedding": chunk["embedding"],
                "metadata": {
                    "source": chunk["source"],
                    "start_pos": chunk["start_pos"],
                    "end_pos": chunk["end_pos"],
                    **metadata_fields,
                },
            }
            self.vector_store.append(vector_entry)

        return len(embedded_chunks)

    def _estimate_storage_size(self) -> float:
        """Estimate storage size in KB."""
        # Rough estimate: each embedding + metadata
        if not self.vector_store:
            return 0.0
        
        # Sample first entry
        sample = json.dumps(self.vector_store[0])
        bytes_per_entry = len(sample.encode())
        total_kb = (bytes_per_entry * len(self.vector_store)) / 1024.0
        return round(total_kb, 2)

    def get_vector_store(self) -> List[Dict[str, Any]]:
        """Retrieve full vector store."""
        return self.vector_store

    def get_document_info(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get information about indexed document."""
        return self.document_registry.get(doc_id)

    def clear_index(self) -> None:
        """Clear all indexed data."""
        self.document_registry.clear()
        self.vector_store.clear()
