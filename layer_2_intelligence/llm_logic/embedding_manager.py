"""
Embedding Manager Module
=======================

Vector embedding management for LLM chain mesh operations.
Handles embedding creation, storage, similarity search, and vector operations.
"""

from typing import Any, Dict, List, Optional, Union, Tuple
import numpy as np

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            def __init__(self, name=None, version=None, category=None):
                self.name = name
                self.version = version
                self.category = category

class EmbeddingManagerModule(BaseModule):
    """Vector embedding management and similarity operations"""
    
    def __init__(self):
        super().__init__(
            name="embedding_manager",
            version="1.0.0",
            category="llm_logic"
        )
        self.description = "Vector embedding management for similarity search and clustering"
        self.required_inputs = ["operation"]
        self.dependencies = ["numpy"]
        self.tags = ["embeddings", "vectors", "similarity", "clustering", "llm"]
        
        # Embedding storage
        self.embeddings_store = {}
        self.metadata_store = {}
        
        # Supported operations
        self.operations = {
            "create_embedding": self._operation_create_embedding,
            "store_embedding": self._operation_store_embedding,
            "similarity_search": self._operation_similarity_search,
            "cluster_embeddings": self._operation_cluster_embeddings,
            "get_embedding": self._operation_get_embedding,
            "delete_embedding": self._operation_delete_embedding,
            "list_embeddings": self._operation_list_embeddings,
            "calculate_similarity": self._operation_calculate_similarity,
            "find_nearest": self._operation_find_nearest,
            "embedding_statistics": self._operation_embedding_statistics
        }
        
        # Similarity metrics
        self.similarity_metrics = {
            "cosine": self._cosine_similarity,
            "euclidean": self._euclidean_distance,
            "manhattan": self._manhattan_distance,
            "dot_product": self._dot_product_similarity
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute embedding operation"""
        try:
            operation = inputs["operation"]
            config = config or {}
            
            if operation not in self.operations:
                raise ValueError(f"Operation '{operation}' not supported. Available: {list(self.operations.keys())}")
            
            # Execute the requested operation
            operation_func = self.operations[operation]
            result = operation_func(inputs, config)
            
            output = {
                "operation": operation,
                "result": result,
                "embedding_store_size": len(self.embeddings_store),
                "operation_metadata": self._get_operation_metadata(operation, inputs, result)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "operation": inputs.get("operation", "unknown")}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _operation_create_embedding(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Create embedding from text or data"""
        text = inputs.get("text", "")
        data = inputs.get("data")
        embedding_type = config.get("type", "simple_hash")
        
        if embedding_type == "simple_hash":
            # Simple hash-based embedding for demonstration
            embedding = self._create_simple_hash_embedding(text or str(data))
        elif embedding_type == "random":
            # Random embedding for testing
            dimension = config.get("dimension", 256)
            embedding = np.random.randn(dimension).astype(np.float32)
        elif embedding_type == "frequency_based":
            # Frequency-based embedding
            embedding = self._create_frequency_embedding(text)
        else:
            raise ValueError(f"Unknown embedding type: {embedding_type}")
        
        # Normalize if requested
        if config.get("normalize", True):
            embedding = embedding / np.linalg.norm(embedding)
        
        return {
            "embedding": embedding.tolist(),
            "dimension": len(embedding),
            "embedding_type": embedding_type,
            "normalized": config.get("normalize", True),
            "source_text": text[:100] if text else str(data)[:100]
        }
    
    def _operation_store_embedding(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Store embedding with metadata"""
        embedding_id = inputs.get("id") or config.get("id")
        embedding = inputs.get("embedding")
        metadata = inputs.get("metadata", {})
        
        if not embedding_id:
            raise ValueError("Embedding ID is required for storage")
        if embedding is None:
            raise ValueError("Embedding data is required")
        
        # Convert to numpy array if needed
        if isinstance(embedding, list):
            embedding = np.array(embedding)
        
        # Store embedding and metadata
        self.embeddings_store[embedding_id] = embedding
        self.metadata_store[embedding_id] = {
            "id": embedding_id,
            "dimension": len(embedding),
            "created_at": "runtime",
            "metadata": metadata
        }
        
        return {
            "id": embedding_id,
            "stored": True,
            "dimension": len(embedding),
            "store_size": len(self.embeddings_store)
        }
    
    def _operation_similarity_search(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Search for similar embeddings"""
        query_embedding = inputs.get("query_embedding")
        query_text = inputs.get("query_text")
        top_k = config.get("top_k", 5)
        metric = config.get("metric", "cosine")
        threshold = config.get("threshold", 0.0)
        
        # Create query embedding if text provided
        if query_text and not query_embedding:
            embed_result = self._operation_create_embedding(
                {"text": query_text}, 
                config.get("embedding_config", {})
            )
            query_embedding = np.array(embed_result["embedding"])
        elif isinstance(query_embedding, list):
            query_embedding = np.array(query_embedding)
        
        if query_embedding is None:
            raise ValueError("Query embedding or text is required")
        
        # Calculate similarities
        similarities = []
        similarity_func = self.similarity_metrics.get(metric, self._cosine_similarity)
        
        for embed_id, stored_embedding in self.embeddings_store.items():
            similarity = similarity_func(query_embedding, stored_embedding)
            
            if similarity >= threshold:
                similarities.append({
                    "id": embed_id,
                    "similarity": float(similarity),
                    "metadata": self.metadata_store.get(embed_id, {})
                })
        
        # Sort by similarity (descending for cosine, ascending for distance metrics)
        reverse_sort = metric in ["cosine", "dot_product"]
        similarities.sort(key=lambda x: x["similarity"], reverse=reverse_sort)
        
        # Return top k results
        top_results = similarities[:top_k]
        
        return {
            "query_dimension": len(query_embedding),
            "total_candidates": len(self.embeddings_store),
            "results_found": len(similarities),
            "top_results": top_results,
            "metric_used": metric,
            "threshold": threshold
        }
    
    def _operation_cluster_embeddings(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Cluster stored embeddings"""
        n_clusters = config.get("n_clusters", 3)
        method = config.get("method", "kmeans_simple")
        embedding_ids = inputs.get("embedding_ids", list(self.embeddings_store.keys()))
        
        if not embedding_ids:
            raise ValueError("No embeddings available for clustering")
        
        # Get embeddings for clustering
        embeddings = []
        valid_ids = []
        
        for embed_id in embedding_ids:
            if embed_id in self.embeddings_store:
                embeddings.append(self.embeddings_store[embed_id])
                valid_ids.append(embed_id)
        
        if not embeddings:
            raise ValueError("No valid embeddings found for clustering")
        
        embeddings_array = np.array(embeddings)
        
        # Simple clustering implementation
        if method == "kmeans_simple":
            clusters = self._simple_kmeans(embeddings_array, n_clusters)
        else:
            raise ValueError(f"Unknown clustering method: {method}")
        
        # Organize results
        cluster_results = {}
        for i, cluster_id in enumerate(clusters):
            if cluster_id not in cluster_results:
                cluster_results[cluster_id] = []
            cluster_results[cluster_id].append({
                "id": valid_ids[i],
                "embedding": embeddings[i].tolist(),
                "metadata": self.metadata_store.get(valid_ids[i], {})
            })
        
        return {
            "n_clusters": n_clusters,
            "method": method,
            "embeddings_clustered": len(valid_ids),
            "clusters": cluster_results,
            "cluster_sizes": {str(k): len(v) for k, v in cluster_results.items()}
        }
    
    def _operation_get_embedding(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Get stored embedding by ID"""
        embedding_id = inputs.get("id")
        
        if not embedding_id:
            raise ValueError("Embedding ID is required")
        
        if embedding_id not in self.embeddings_store:
            raise ValueError(f"Embedding '{embedding_id}' not found")
        
        embedding = self.embeddings_store[embedding_id]
        metadata = self.metadata_store.get(embedding_id, {})
        
        return {
            "id": embedding_id,
            "embedding": embedding.tolist(),
            "dimension": len(embedding),
            "metadata": metadata
        }
    
    def _operation_delete_embedding(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Delete stored embedding"""
        embedding_id = inputs.get("id")
        
        if not embedding_id:
            raise ValueError("Embedding ID is required")
        
        deleted = False
        if embedding_id in self.embeddings_store:
            del self.embeddings_store[embedding_id]
            deleted = True
        
        if embedding_id in self.metadata_store:
            del self.metadata_store[embedding_id]
        
        return {
            "id": embedding_id,
            "deleted": deleted,
            "remaining_embeddings": len(self.embeddings_store)
        }
    
    def _operation_list_embeddings(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """List all stored embeddings"""
        include_embeddings = config.get("include_embeddings", False)
        limit = config.get("limit", None)
        
        embeddings_list = []
        embedding_ids = list(self.embeddings_store.keys())
        
        if limit:
            embedding_ids = embedding_ids[:limit]
        
        for embed_id in embedding_ids:
            embedding_info = {
                "id": embed_id,
                "dimension": len(self.embeddings_store[embed_id]),
                "metadata": self.metadata_store.get(embed_id, {})
            }
            
            if include_embeddings:
                embedding_info["embedding"] = self.embeddings_store[embed_id].tolist()
            
            embeddings_list.append(embedding_info)
        
        return {
            "total_embeddings": len(self.embeddings_store),
            "embeddings_returned": len(embeddings_list),
            "embeddings": embeddings_list
        }
    
    def _operation_calculate_similarity(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Calculate similarity between two embeddings"""
        embedding1 = inputs.get("embedding1")
        embedding2 = inputs.get("embedding2")
        id1 = inputs.get("id1")
        id2 = inputs.get("id2")
        metric = config.get("metric", "cosine")
        
        # Get embeddings from IDs if provided
        if id1 and id1 in self.embeddings_store:
            embedding1 = self.embeddings_store[id1]
        if id2 and id2 in self.embeddings_store:
            embedding2 = self.embeddings_store[id2]
        
        # Convert to numpy arrays
        if isinstance(embedding1, list):
            embedding1 = np.array(embedding1)
        if isinstance(embedding2, list):
            embedding2 = np.array(embedding2)
        
        if embedding1 is None or embedding2 is None:
            raise ValueError("Two embeddings are required")
        
        if len(embedding1) != len(embedding2):
            raise ValueError("Embeddings must have the same dimension")
        
        # Calculate similarity
        similarity_func = self.similarity_metrics.get(metric, self._cosine_similarity)
        similarity = similarity_func(embedding1, embedding2)
        
        return {
            "similarity": float(similarity),
            "metric": metric,
            "dimension": len(embedding1),
            "embedding1_id": id1,
            "embedding2_id": id2
        }
    
    def _operation_find_nearest(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Find nearest neighbor to given embedding"""
        # This is similar to similarity search but returns only the closest match
        config["top_k"] = 1
        search_result = self._operation_similarity_search(inputs, config)
        
        nearest = search_result["top_results"][0] if search_result["top_results"] else None
        
        return {
            "nearest_neighbor": nearest,
            "total_candidates": search_result["total_candidates"],
            "metric_used": search_result["metric_used"]
        }
    
    def _operation_embedding_statistics(self, inputs: Dict[str, Any], config: Dict) -> Dict[str, Any]:
        """Calculate statistics about stored embeddings"""
        if not self.embeddings_store:
            return {"error": "No embeddings stored"}
        
        embeddings = list(self.embeddings_store.values())
        dimensions = [len(emb) for emb in embeddings]
        
        # Convert to numpy for calculations
        embeddings_array = np.array([emb for emb in embeddings if len(emb) == dimensions[0]])
        
        statistics = {
            "total_embeddings": len(self.embeddings_store),
            "dimensions": {
                "min": min(dimensions),
                "max": max(dimensions),
                "most_common": max(set(dimensions), key=dimensions.count)
            },
            "storage_info": {
                "total_memory_estimate": sum(emb.nbytes for emb in embeddings),
                "avg_embedding_size": np.mean([emb.nbytes for emb in embeddings])
            }
        }
        
        if len(embeddings_array) > 0:
            statistics["numerical_stats"] = {
                "mean_values": np.mean(embeddings_array, axis=0)[:5].tolist(),  # First 5 dimensions
                "std_values": np.std(embeddings_array, axis=0)[:5].tolist(),
                "min_values": np.min(embeddings_array, axis=0)[:5].tolist(),
                "max_values": np.max(embeddings_array, axis=0)[:5].tolist()
            }
        
        return statistics
    
    # Embedding creation methods
    def _create_simple_hash_embedding(self, text: str, dimension: int = 256) -> np.ndarray:
        """Create simple hash-based embedding"""
        # Simple character-based hash embedding
        embedding = np.zeros(dimension)
        
        for i, char in enumerate(text[:dimension]):
            embedding[i % dimension] += ord(char) / 255.0
        
        # Add some randomness based on text length and content
        text_hash = hash(text) % dimension
        embedding[text_hash] += len(text) / 1000.0
        
        return embedding.astype(np.float32)
    
    def _create_frequency_embedding(self, text: str, dimension: int = 256) -> np.ndarray:
        """Create frequency-based embedding"""
        words = text.lower().split()
        word_freq = {}
        
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Create embedding based on word frequencies
        embedding = np.zeros(dimension)
        
        for word, freq in word_freq.items():
            word_hash = hash(word) % dimension
            embedding[word_hash] += freq / len(words)
        
        return embedding.astype(np.float32)
    
    # Similarity calculation methods
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _euclidean_distance(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate Euclidean distance (lower is more similar)"""
        return float(np.linalg.norm(vec1 - vec2))
    
    def _manhattan_distance(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate Manhattan distance (lower is more similar)"""
        return float(np.sum(np.abs(vec1 - vec2)))
    
    def _dot_product_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate dot product similarity"""
        return float(np.dot(vec1, vec2))
    
    # Clustering methods
    def _simple_kmeans(self, embeddings: np.ndarray, n_clusters: int, max_iters: int = 100) -> List[int]:
        """Simple k-means clustering implementation"""
        n_samples, n_features = embeddings.shape
        
        # Initialize centroids randomly
        centroids = embeddings[np.random.choice(n_samples, n_clusters, replace=False)]
        
        for _ in range(max_iters):
            # Assign points to nearest centroid
            distances = np.sqrt(((embeddings - centroids[:, np.newaxis])**2).sum(axis=2))
            labels = np.argmin(distances, axis=0)
            
            # Update centroids
            new_centroids = np.array([embeddings[labels == i].mean(axis=0) for i in range(n_clusters)])
            
            # Check for convergence
            if np.allclose(centroids, new_centroids):
                break
            
            centroids = new_centroids
        
        return labels.tolist()
    
    def _get_operation_metadata(self, operation: str, inputs: Dict, result: Any) -> Dict[str, Any]:
        """Generate metadata about the operation"""
        metadata = {
            "operation": operation,
            "input_keys": list(inputs.keys()),
            "result_type": type(result).__name__
        }
        
        if operation == "similarity_search":
            metadata["search_performance"] = {
                "candidates_searched": result.get("total_candidates", 0),
                "results_returned": len(result.get("top_results", []))
            }
        elif operation == "cluster_embeddings":
            metadata["clustering_performance"] = {
                "embeddings_clustered": result.get("embeddings_clustered", 0),
                "clusters_created": len(result.get("clusters", {}))
            }
        
        return metadata
    
    def clear_store(self) -> Dict[str, Any]:
        """Clear all stored embeddings"""
        cleared_count = len(self.embeddings_store)
        self.embeddings_store.clear()
        self.metadata_store.clear()
        
        return {
            "cleared": True,
            "embeddings_removed": cleared_count
        }
    
    def export_embeddings(self, format: str = "dict") -> Dict[str, Any]:
        """Export all embeddings"""
        if format == "dict":
            return {
                "embeddings": {k: v.tolist() for k, v in self.embeddings_store.items()},
                "metadata": self.metadata_store
            }
        else:
            raise ValueError(f"Unknown export format: {format}")
    
    def import_embeddings(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Import embeddings from external data"""
        imported_count = 0
        
        embeddings_data = data.get("embeddings", {})
        metadata_data = data.get("metadata", {})
        
        for embed_id, embedding in embeddings_data.items():
            self.embeddings_store[embed_id] = np.array(embedding)
            if embed_id in metadata_data:
                self.metadata_store[embed_id] = metadata_data[embed_id]
            imported_count += 1
        
        return {
            "imported": True,
            "embeddings_imported": imported_count,
            "total_embeddings": len(self.embeddings_store)
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define expected output structure"""
        return {
            "type": "object",
            "properties": {
                "operation": {"type": "string"},
                "result": {"type": "object"},
                "embedding_store_size": {"type": "integer"},
                "operation_metadata": {"type": "object"}
            },
            "required": ["operation", "result", "embedding_store_size"]
        }