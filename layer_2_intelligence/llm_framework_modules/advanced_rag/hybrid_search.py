"""
Hybrid search engine combining dense (vector) and sparse (BM25) retrieval.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum
import math


class FusionMethod(Enum):
    """Methods for combining dense and sparse results."""
    WEIGHTED_SUM = "weighted_sum"  # Simple weighted combination
    RRF = "rrf"  # Reciprocal Rank Fusion
    MAX_SCORE = "max_score"  # Take maximum score
    NORMALIZED_SUM = "normalized_sum"  # Normalize then sum


@dataclass
class SearchResult:
    """Single search result."""
    chunk: str
    score: float
    metadata: Dict[str, Any]
    source: str  # "dense", "sparse", or "hybrid"
    rank: int = 0


class DenseRetriever:
    """
    Dense retrieval using vector embeddings.
    Supports multiple vector stores (ChromaDB, FAISS, MongoDB).
    """
    
    def __init__(self, vector_stores: Optional[Dict[str, Any]] = None):
        self.vector_stores = vector_stores or {}
        self._embedding_model = None
    
    @property
    def embedding_model(self):
        """Lazy load embedding model."""
        if self._embedding_model is None:
            # Placeholder - integrate with your existing embeddings
            self._embedding_model = self._create_embedding_model()
        return self._embedding_model
    
    def _create_embedding_model(self):
        """Create embedding model (placeholder for integration)."""
        # TODO: Integrate with your existing embedding infrastructure
        # Could use sentence-transformers, OpenAI, etc.
        return None
    
    def search(
        self,
        query: str,
        top_k: int = 10,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Vector similarity search.
        
        Args:
            query: Search query
            top_k: Number of results
            filter_metadata: Metadata filters
            
        Returns:
            List of results with chunks, scores, metadata
        """
        # Placeholder implementation - integrate with your vector stores
        results = []
        
        # Example: ChromaDB search
        if "chromadb" in self.vector_stores:
            chroma_results = self._search_chromadb(query, top_k, filter_metadata)
            results.extend(chroma_results)
        
        # Example: FAISS search
        if "faiss" in self.vector_stores:
            faiss_results = self._search_faiss(query, top_k, filter_metadata)
            results.extend(faiss_results)
        
        # Sort by score and limit
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
    
    def _search_chromadb(self, query: str, top_k: int, filters: Optional[Dict]) -> List[Dict]:
        """Search ChromaDB (placeholder)."""
        # TODO: Integrate with your existing ChromaDB setup
        return []
    
    def _search_faiss(self, query: str, top_k: int, filters: Optional[Dict]) -> List[Dict]:
        """Search FAISS (placeholder)."""
        # TODO: Integrate with your existing FAISS setup
        return []


class SparseRetriever:
    """
    Sparse retrieval using BM25 algorithm.
    Keyword-based search with TF-IDF weighting.
    """
    
    def __init__(self, corpus: Optional[List[str]] = None):
        self.corpus = corpus or []
        self._bm25 = None
        self._tokenizer = None
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization."""
        # Basic tokenization - could be enhanced
        return text.lower().split()
    
    def _build_bm25(self):
        """Build BM25 index."""
        if not self.corpus:
            return
        
        # Tokenize corpus
        tokenized_corpus = [self._tokenize(doc) for doc in self.corpus]
        
        # Calculate document frequencies
        doc_freqs = {}
        for doc in tokenized_corpus:
            for term in set(doc):
                doc_freqs[term] = doc_freqs.get(term, 0) + 1
        
        self._bm25 = {
            "tokenized_corpus": tokenized_corpus,
            "doc_freqs": doc_freqs,
            "avg_doc_len": sum(len(doc) for doc in tokenized_corpus) / len(tokenized_corpus),
            "num_docs": len(tokenized_corpus)
        }
    
    def _bm25_score(
        self,
        query_terms: List[str],
        doc_idx: int,
        k1: float = 1.5,
        b: float = 0.75
    ) -> float:
        """
        Calculate BM25 score.
        
        Args:
            query_terms: Tokenized query
            doc_idx: Document index
            k1: Term frequency saturation parameter
            b: Length normalization parameter
            
        Returns:
            BM25 score
        """
        if self._bm25 is None:
            self._build_bm25()
        
        if not self._bm25:
            return 0.0
        
        doc = self._bm25["tokenized_corpus"][doc_idx]
        doc_len = len(doc)
        avg_len = self._bm25["avg_doc_len"]
        num_docs = self._bm25["num_docs"]
        
        score = 0.0
        
        for term in query_terms:
            if term not in self._bm25["doc_freqs"]:
                continue
            
            # Term frequency in document
            tf = doc.count(term)
            
            # Document frequency
            df = self._bm25["doc_freqs"][term]
            
            # IDF component
            idf = math.log((num_docs - df + 0.5) / (df + 0.5) + 1.0)
            
            # BM25 formula
            numerator = tf * (k1 + 1)
            denominator = tf + k1 * (1 - b + b * (doc_len / avg_len))
            
            score += idf * (numerator / denominator)
        
        return score
    
    def search(
        self,
        query: str,
        top_k: int = 10,
        k1: float = 1.5,
        b: float = 0.75
    ) -> List[Dict[str, Any]]:
        """
        BM25 search.
        
        Args:
            query: Search query
            top_k: Number of results
            k1: BM25 k1 parameter
            b: BM25 b parameter
            
        Returns:
            List of results with chunks, scores, metadata
        """
        if not self.corpus:
            return []
        
        query_terms = self._tokenize(query)
        
        # Score all documents
        scores = [
            (i, self._bm25_score(query_terms, i, k1, b))
            for i in range(len(self.corpus))
        ]
        
        # Sort by score
        scores.sort(key=lambda x: x[1], reverse=True)
        
        # Format results
        results = []
        for rank, (idx, score) in enumerate(scores[:top_k]):
            results.append({
                "chunk": self.corpus[idx],
                "score": score,
                "metadata": {"index": idx, "rank": rank},
                "source": "sparse"
            })
        
        return results
    
    def add_documents(self, documents: List[str]):
        """Add documents to corpus."""
        self.corpus.extend(documents)
        self._bm25 = None  # Invalidate index


class HybridSearchEngine:
    """
    Combines dense and sparse retrieval with various fusion methods.
    """
    
    def __init__(
        self,
        vector_stores: Optional[Dict[str, Any]] = None,
        corpus: Optional[List[str]] = None,
        dense_weight: float = 0.7,
        sparse_weight: float = 0.3,
        fusion_method: FusionMethod = FusionMethod.WEIGHTED_SUM
    ):
        self.dense_retriever = DenseRetriever(vector_stores)
        self.sparse_retriever = SparseRetriever(corpus)
        self.dense_weight = dense_weight
        self.sparse_weight = sparse_weight
        self.fusion_method = fusion_method
    
    def dense_search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Pure dense (vector) search."""
        results = self.dense_retriever.search(query, top_k)
        
        # Add source marker
        for r in results:
            r["source"] = "dense"
        
        return results
    
    def sparse_search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Pure sparse (BM25) search."""
        return self.sparse_retriever.search(query, top_k)
    
    def hybrid_search(
        self,
        query: str,
        top_k: int = 10,
        dense_weight: Optional[float] = None,
        sparse_weight: Optional[float] = None,
        fusion_method: Optional[FusionMethod] = None
    ) -> List[Dict[str, Any]]:
        """
        Hybrid search combining dense and sparse results.
        
        Args:
            query: Search query
            top_k: Number of final results
            dense_weight: Weight for dense results (overrides default)
            sparse_weight: Weight for sparse results (overrides default)
            fusion_method: Fusion strategy (overrides default)
            
        Returns:
            Fused results
        """
        dw = dense_weight if dense_weight is not None else self.dense_weight
        sw = sparse_weight if sparse_weight is not None else self.sparse_weight
        method = fusion_method or self.fusion_method
        
        # Get results from both retrievers (over-retrieve)
        dense_results = self.dense_search(query, top_k * 2)
        sparse_results = self.sparse_search(query, top_k * 2)
        
        # Fuse results
        fused = self._fuse_results(
            dense_results,
            sparse_results,
            dw,
            sw,
            method
        )
        
        # Sort and limit
        fused.sort(key=lambda x: x["score"], reverse=True)
        
        # Mark as hybrid
        for r in fused[:top_k]:
            r["source"] = "hybrid"
        
        return fused[:top_k]
    
    def _fuse_results(
        self,
        dense_results: List[Dict],
        sparse_results: List[Dict],
        dense_weight: float,
        sparse_weight: float,
        method: FusionMethod
    ) -> List[Dict[str, Any]]:
        """Fuse dense and sparse results."""
        if method == FusionMethod.WEIGHTED_SUM:
            return self._weighted_sum_fusion(dense_results, sparse_results, dense_weight, sparse_weight)
        elif method == FusionMethod.RRF:
            return self._rrf_fusion(dense_results, sparse_results)
        elif method == FusionMethod.NORMALIZED_SUM:
            return self._normalized_sum_fusion(dense_results, sparse_results, dense_weight, sparse_weight)
        else:
            # Default to weighted sum
            return self._weighted_sum_fusion(dense_results, sparse_results, dense_weight, sparse_weight)
    
    def _weighted_sum_fusion(
        self,
        dense_results: List[Dict],
        sparse_results: List[Dict],
        dense_weight: float,
        sparse_weight: float
    ) -> List[Dict]:
        """Simple weighted combination of scores."""
        # Build lookup by chunk
        combined = {}
        
        for r in dense_results:
            key = r["chunk"]
            combined[key] = {
                "chunk": r["chunk"],
                "score": r["score"] * dense_weight,
                "metadata": r.get("metadata", {}),
                "dense_score": r["score"],
                "sparse_score": 0.0
            }
        
        for r in sparse_results:
            key = r["chunk"]
            if key in combined:
                combined[key]["score"] += r["score"] * sparse_weight
                combined[key]["sparse_score"] = r["score"]
            else:
                combined[key] = {
                    "chunk": r["chunk"],
                    "score": r["score"] * sparse_weight,
                    "metadata": r.get("metadata", {}),
                    "dense_score": 0.0,
                    "sparse_score": r["score"]
                }
        
        return list(combined.values())
    
    def _rrf_fusion(
        self,
        dense_results: List[Dict],
        sparse_results: List[Dict],
        k: int = 60
    ) -> List[Dict]:
        """Reciprocal Rank Fusion."""
        combined = {}
        
        # Process dense results
        for rank, r in enumerate(dense_results, start=1):
            key = r["chunk"]
            rrf_score = 1.0 / (k + rank)
            combined[key] = {
                "chunk": r["chunk"],
                "score": rrf_score,
                "metadata": r.get("metadata", {}),
                "dense_rank": rank,
                "sparse_rank": None
            }
        
        # Process sparse results
        for rank, r in enumerate(sparse_results, start=1):
            key = r["chunk"]
            rrf_score = 1.0 / (k + rank)
            if key in combined:
                combined[key]["score"] += rrf_score
                combined[key]["sparse_rank"] = rank
            else:
                combined[key] = {
                    "chunk": r["chunk"],
                    "score": rrf_score,
                    "metadata": r.get("metadata", {}),
                    "dense_rank": None,
                    "sparse_rank": rank
                }
        
        return list(combined.values())
    
    def _normalized_sum_fusion(
        self,
        dense_results: List[Dict],
        sparse_results: List[Dict],
        dense_weight: float,
        sparse_weight: float
    ) -> List[Dict]:
        """Normalize scores before combining."""
        # Normalize dense scores
        if dense_results:
            max_dense = max(r["score"] for r in dense_results)
            min_dense = min(r["score"] for r in dense_results)
            range_dense = max_dense - min_dense if max_dense != min_dense else 1.0
        else:
            min_dense, range_dense = 0.0, 1.0
        
        # Normalize sparse scores
        if sparse_results:
            max_sparse = max(r["score"] for r in sparse_results)
            min_sparse = min(r["score"] for r in sparse_results)
            range_sparse = max_sparse - min_sparse if max_sparse != min_sparse else 1.0
        else:
            min_sparse, range_sparse = 0.0, 1.0
        
        # Combine
        combined = {}
        
        for r in dense_results:
            key = r["chunk"]
            norm_score = (r["score"] - min_dense) / range_dense
            combined[key] = {
                "chunk": r["chunk"],
                "score": norm_score * dense_weight,
                "metadata": r.get("metadata", {}),
                "dense_score": r["score"],
                "sparse_score": 0.0
            }
        
        for r in sparse_results:
            key = r["chunk"]
            norm_score = (r["score"] - min_sparse) / range_sparse
            if key in combined:
                combined[key]["score"] += norm_score * sparse_weight
                combined[key]["sparse_score"] = r["score"]
            else:
                combined[key] = {
                    "chunk": r["chunk"],
                    "score": norm_score * sparse_weight,
                    "metadata": r.get("metadata", {}),
                    "dense_score": 0.0,
                    "sparse_score": r["score"]
                }
        
        return list(combined.values())
    
    def fuse_results(
        self,
        dense_results: List[Dict],
        sparse_results: List[Dict],
        method: str = "weighted"
    ) -> List[Dict[str, Any]]:
        """
        Fuse results from dense and sparse retrievers.
        
        Args:
            dense_results: Results from dense retrieval
            sparse_results: Results from sparse retrieval
            method: Fusion method ('weighted', 'rrf', 'normalized')
            
        Returns:
            Fused results
        """
        if method == "weighted":
            return self._weighted_sum_fusion(dense_results, sparse_results, self.dense_weight, self.sparse_weight)
        elif method == "rrf":
            return self._rrf_fusion(dense_results, sparse_results)
        elif method == "normalized":
            return self._normalized_sum_fusion(dense_results, sparse_results, self.dense_weight, self.sparse_weight)
        else:
            return self._weighted_sum_fusion(dense_results, sparse_results, self.dense_weight, self.sparse_weight)
    
    def add_documents_to_sparse(self, documents: List[str]):
        """Add documents to sparse retriever."""
        self.sparse_retriever.add_documents(documents)
    
    def _rrf_fusion(
        self,
        dense_results: List[Dict],
        sparse_results: List[Dict],
        k: int = 60
    ) -> List[Dict]:
        """
        Reciprocal Rank Fusion.
        
        Score = sum(1 / (k + rank)) for each result list
        """
        combined = {}
        
        # Add dense results
        for rank, r in enumerate(dense_results):
            key = r["chunk"]
            rrf_score = 1.0 / (k + rank + 1)
            combined[key] = {
                "chunk": r["chunk"],
                "score": rrf_score,
                "metadata": r.get("metadata", {}),
                "sources": ["dense"]
            }
        
        # Add sparse results
        for rank, r in enumerate(sparse_results):
            key = r["chunk"]
            rrf_score = 1.0 / (k + rank + 1)
            
            if key in combined:
                combined[key]["score"] += rrf_score
                combined[key]["sources"].append("sparse")
            else:
                combined[key] = {
                    "chunk": r["chunk"],
                    "score": rrf_score,
                    "metadata": r.get("metadata", {}),
                    "sources": ["sparse"]
                }
        
        return list(combined.values())
    
    def _normalized_sum_fusion(
        self,
        dense_results: List[Dict],
        sparse_results: List[Dict],
        dense_weight: float,
        sparse_weight: float
    ) -> List[Dict]:
        """Normalize scores before weighted combination."""
        # Normalize dense scores
        if dense_results:
            max_dense = max(r["score"] for r in dense_results)
            if max_dense > 0:
                for r in dense_results:
                    r["score"] = r["score"] / max_dense
        
        # Normalize sparse scores
        if sparse_results:
            max_sparse = max(r["score"] for r in sparse_results)
            if max_sparse > 0:
                for r in sparse_results:
                    r["score"] = r["score"] / max_sparse
        
        # Now do weighted sum
        return self._weighted_sum_fusion(dense_results, sparse_results, dense_weight, sparse_weight)
