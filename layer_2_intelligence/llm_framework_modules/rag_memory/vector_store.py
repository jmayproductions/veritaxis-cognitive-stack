"""
Module 106: RAG Memory Stack - Vector Store

FAISS-based vector storage for semantic similarity search.
Hybrid storage with JSON metadata for structured queries.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np

from core.intelligence.llm_logic.rag_memory.core import MemoryEntry, MemoryLayer


@dataclass
class VectorStoreConfig:
    """Vector store configuration"""
    dimension: int = 768  # Embedding dimension
    index_type: str = "IndexFlatL2"  # FAISS index type
    nprobe: int = 10  # Search probes
    use_gpu: bool = False


class FAISSVectorStore:
    """
    FAISS vector store for memory embeddings
    
    Features:
    - L2 distance-based similarity search
    - GPU acceleration support
    - Persistent index storage
    - Metadata filtering
    - Batch operations
    
    Note: Requires `faiss-cpu` or `faiss-gpu` package in production.
    This implementation uses numpy for demonstration.
    """
    
    def __init__(
        self,
        storage_path: Path,
        config: Optional[VectorStoreConfig] = None
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.config = config or VectorStoreConfig()
        
        # Simulated FAISS index (production would use actual FAISS)
        self._vectors: Dict[str, np.ndarray] = {}
        self._metadata: Dict[str, Dict[str, Any]] = {}
        
        # Load existing index
        self._load_index()
    
    def add(
        self,
        memory_id: str,
        embedding: List[float],
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Add vector to index
        
        Args:
            memory_id: Unique memory identifier
            embedding: Vector embedding
            metadata: Associated metadata
        """
        if not embedding:
            return
        
        # Convert to numpy array
        vector = np.array(embedding, dtype=np.float32)
        
        # Validate dimension
        if len(vector) != self.config.dimension:
            raise ValueError(
                f"Embedding dimension {len(vector)} != expected {self.config.dimension}"
            )
        
        self._vectors[memory_id] = vector
        self._metadata[memory_id] = metadata or {}
    
    def add_batch(
        self,
        memories: List[MemoryEntry]
    ):
        """Add multiple memories in batch"""
        for memory in memories:
            if memory.embedding:
                self.add(
                    memory.memory_id,
                    memory.embedding,
                    {
                        "layer": memory.layer.value,
                        "importance": memory.importance.value,
                        "created_at": memory.created_at.isoformat()
                    }
                )
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        layer_filter: Optional[MemoryLayer] = None,
        distance_threshold: Optional[float] = None
    ) -> List[Tuple[str, float]]:
        """
        Search for similar vectors
        
        Args:
            query_embedding: Query vector
            top_k: Number of results
            layer_filter: Filter by memory layer
            distance_threshold: Max distance threshold
        
        Returns:
            List of (memory_id, distance) tuples
        """
        if not query_embedding:
            return []
        
        query_vector = np.array(query_embedding, dtype=np.float32)
        
        # Filter by layer if specified
        if layer_filter:
            candidates = {
                mid: vec for mid, vec in self._vectors.items()
                if self._metadata.get(mid, {}).get("layer") == layer_filter.value
            }
        else:
            candidates = self._vectors
        
        if not candidates:
            return []
        
        # Calculate L2 distances (simulated FAISS search)
        distances = []
        for memory_id, vector in candidates.items():
            distance = np.linalg.norm(query_vector - vector)
            
            # Apply distance threshold
            if distance_threshold and distance > distance_threshold:
                continue
            
            distances.append((memory_id, float(distance)))
        
        # Sort by distance (ascending)
        distances.sort(key=lambda x: x[1])
        
        return distances[:top_k]
    
    def remove(self, memory_id: str):
        """Remove vector from index"""
        if memory_id in self._vectors:
            del self._vectors[memory_id]
        if memory_id in self._metadata:
            del self._metadata[memory_id]
    
    def update_metadata(self, memory_id: str, metadata: Dict[str, Any]):
        """Update metadata for memory"""
        if memory_id in self._metadata:
            self._metadata[memory_id].update(metadata)
    
    def get_metadata(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata for memory"""
        return self._metadata.get(memory_id)
    
    def _load_index(self):
        """Load index from disk"""
        index_file = self.storage_path / "faiss_index.json"
        
        if index_file.exists():
            try:
                with open(index_file, 'r') as f:
                    data = json.load(f)
                
                # Load vectors
                for mid, vec_list in data.get("vectors", {}).items():
                    self._vectors[mid] = np.array(vec_list, dtype=np.float32)
                
                # Load metadata
                self._metadata = data.get("metadata", {})
                
                print(f"Loaded {len(self._vectors)} vectors from {index_file}")
            except Exception as e:
                print(f"Failed to load index: {e}")
    
    def save_index(self):
        """Save index to disk"""
        index_file = self.storage_path / "faiss_index.json"
        
        try:
            data = {
                "config": {
                    "dimension": self.config.dimension,
                    "index_type": self.config.index_type
                },
                "vectors": {
                    mid: vec.tolist()
                    for mid, vec in self._vectors.items()
                },
                "metadata": self._metadata
            }
            
            with open(index_file, 'w') as f:
                json.dump(data, f)
            
            print(f"Saved {len(self._vectors)} vectors to {index_file}")
        except Exception as e:
            print(f"Failed to save index: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get index statistics"""
        return {
            "total_vectors": len(self._vectors),
            "dimension": self.config.dimension,
            "index_type": self.config.index_type,
            "metadata_entries": len(self._metadata)
        }


class HybridMemoryStore:
    """
    Hybrid vector + structured storage
    
    Combines FAISS vector search with JSON metadata queries.
    Enables both semantic and structured retrieval.
    """
    
    def __init__(self, storage_path: Path):
        self.storage_path = Path(storage_path)
        
        # Vector store for semantic search
        self.vector_store = FAISSVectorStore(
            storage_path / "vectors",
            VectorStoreConfig(dimension=768)
        )
        
        # Structured store for metadata queries
        self.metadata_file = storage_path / "structured_metadata.json"
        self._structured_data: Dict[str, Dict[str, Any]] = {}
        
        self._load_structured_data()
    
    def add_memory(self, memory: MemoryEntry):
        """Add memory to both stores"""
        # Add to vector store
        if memory.embedding:
            self.vector_store.add(
                memory.memory_id,
                memory.embedding,
                {
                    "layer": memory.layer.value,
                    "importance": memory.importance.value,
                    "created_at": memory.created_at.isoformat()
                }
            )
        
        # Add to structured store
        self._structured_data[memory.memory_id] = {
            "content": memory.content,
            "layer": memory.layer.value,
            "importance": memory.importance.value,
            "status": memory.status.value,
            "created_at": memory.created_at.isoformat(),
            "expires_at": memory.expires_at.isoformat() if memory.expires_at else None,
            "metadata": memory.metadata
        }
    
    def semantic_search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        layer_filter: Optional[MemoryLayer] = None
    ) -> List[Tuple[str, float]]:
        """Semantic similarity search using vectors"""
        return self.vector_store.search(
            query_embedding,
            top_k=top_k,
            layer_filter=layer_filter
        )
    
    def structured_query(
        self,
        filters: Dict[str, Any],
        limit: int = 10
    ) -> List[str]:
        """
        Structured metadata query
        
        Args:
            filters: Field filters (e.g., {"layer": "short_term", "importance": "high"})
            limit: Max results
        
        Returns:
            List of matching memory IDs
        """
        results = []
        
        for memory_id, data in self._structured_data.items():
            # Check all filters
            match = all(
                data.get(key) == value
                for key, value in filters.items()
            )
            
            if match:
                results.append(memory_id)
            
            if len(results) >= limit:
                break
        
        return results
    
    def hybrid_search(
        self,
        query_embedding: List[float],
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """
        Hybrid search: semantic + structured
        
        1. Filter by structured criteria
        2. Rank by semantic similarity
        """
        # Get semantic results
        semantic_results = self.vector_store.search(query_embedding, top_k=top_k * 2)
        
        # Apply structured filters if provided
        if filters:
            filtered = []
            for memory_id, distance in semantic_results:
                data = self._structured_data.get(memory_id, {})
                
                match = all(
                    data.get(key) == value
                    for key, value in filters.items()
                )
                
                if match:
                    filtered.append((memory_id, distance))
            
            return filtered[:top_k]
        
        return semantic_results[:top_k]
    
    def _load_structured_data(self):
        """Load structured metadata from disk"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    self._structured_data = json.load(f)
                print(f"Loaded {len(self._structured_data)} structured entries")
            except Exception as e:
                print(f"Failed to load structured data: {e}")
    
    def save(self):
        """Save both stores to disk"""
        # Save vector store
        self.vector_store.save_index()
        
        # Save structured data
        try:
            with open(self.metadata_file, 'w') as f:
                json.dump(self._structured_data, f, indent=2)
            print(f"Saved {len(self._structured_data)} structured entries")
        except Exception as e:
            print(f"Failed to save structured data: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get combined statistics"""
        vector_stats = self.vector_store.get_statistics()
        
        return {
            **vector_stats,
            "structured_entries": len(self._structured_data)
        }
