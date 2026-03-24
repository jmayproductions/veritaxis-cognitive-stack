"""
PDF RAG Integration for Veritaxis LLM Stack
===========================================

Integrates the 2.8M PDF embeddings system with existing Veritaxis LLM infrastructure:
- Unified Orchestration (workflow coordination)
- Unified Model Router (provider selection)
- Intent Router (plugin routing)
- RAG Retrieval Module (existing semantic cache + PII detection)

This adapter bridges the new PDF ingestion system (3,753 PDFs, 2.8M embeddings)
with the existing RAG retrieval engine, preserving semantic cache and PII features.

Architecture Flow:
Query â†’ Intent Router â†’ PDF RAG Search â†’ Existing RAG Module â†’ LLM Gateway â†’ Response
"""

import sqlite3
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from datetime import datetime

try:
    import numpy as np
    from sentence_transformers import SentenceTransformer
except ImportError:
    np = None
    SentenceTransformer = None

from core.base_module import BaseModule

logger = logging.getLogger(__name__)


@dataclass
class PDFDocument:
    """Retrieved PDF document with metadata"""
    chunk_id: str
    text: str
    score: float
    pdf_file: str
    metadata: Dict[str, Any]


class PDFRAGAdapter:
    """
    Adapter that bridges the new PDF embedding system to the existing RAG retrieval module.
    
    This preserves the existing RAGRetrievalModule interface while using the new
    SQLite+NumPy backend (2.8M embeddings from 3,753 PDFs).
    
    Features:
    - Compatible with existing semantic_cache integration
    - Compatible with existing PII detection
    - Fast in-memory search (393ms for 2.8M vectors)
    - Lazy loading (only loads on first query)
    """
    
    def __init__(
        self,
        db_path: str = "embeddings.db",
        embeddings_dir: str = "embeddings_storage",
        model_name: str = "all-mpnet-base-v2",
        auto_load: bool = False
    ):
        self.db_path = Path(db_path)
        self.embeddings_dir = Path(embeddings_dir)
        self.model_name = model_name
        
        # Lazy-loaded components
        self.model = None
        self.all_embeddings = None
        self.all_metadata = None
        self.is_loaded = False
        
        # Stats
        self.total_queries = 0
        self.total_load_time_s = 0.0
        self.avg_query_time_ms = 0.0
        
        if auto_load:
            self.initialize()
    
    def initialize(self) -> Dict[str, Any]:
        """
        Load model and embeddings into memory (lazy initialization).
        Called automatically on first query.
        
        Returns:
            Dict with loading stats
        """
        if self.is_loaded:
            return {"status": "already_loaded"}
        
        start_time = datetime.now()
        logger.info("ðŸ”¥ Loading PDF RAG system...")
        
        # Load SentenceTransformer model
        if SentenceTransformer is None:
            raise ImportError("sentence-transformers required: pip install sentence-transformers")
        
        self.model = SentenceTransformer(self.model_name)
        logger.info(f"âœ… Model loaded: {self.model_name}")
        
        # Load all embeddings into memory
        self.all_embeddings, self.all_metadata = self._load_all_embeddings()
        
        load_time = (datetime.now() - start_time).total_seconds()
        self.total_load_time_s = load_time
        self.is_loaded = True
        
        stats = {
            "status": "loaded",
            "total_embeddings": len(self.all_embeddings),
            "total_files": len(set(m['pdf_file'] for m in self.all_metadata)),
            "load_time_seconds": load_time,
            "memory_gb": self.all_embeddings.nbytes / (1024**3) if hasattr(self.all_embeddings, 'nbytes') else 0
        }
        
        logger.info(f"âœ… PDF RAG ready: {stats['total_embeddings']:,} embeddings from {stats['total_files']} PDFs")
        return stats
    
    def _load_all_embeddings(self) -> tuple:
        """Load all embeddings from .npy files into a single matrix"""
        if np is None:
            raise ImportError("numpy required: pip install numpy")
        
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        
        # Get all PDF files with chunks
        cursor = conn.execute("""
            SELECT DISTINCT pdf_file 
            FROM embeddings 
            ORDER BY pdf_file
        """)
        pdf_files = [row['pdf_file'] for row in cursor.fetchall()]
        
        all_embeddings = []
        all_metadata = []
        
        for idx, pdf_file in enumerate(pdf_files):
            npy_path = self.embeddings_dir / f"{pdf_file}.npy"
            
            if not npy_path.exists():
                logger.warning(f"Missing embeddings for {pdf_file}")
                continue
            
            # Load embeddings for this PDF
            pdf_embeddings = np.load(str(npy_path))
            
            # Load metadata for all chunks
            cursor = conn.execute("""
                SELECT chunk_id, chunk_index, chunk_text, page_number, total_chunks
                FROM embeddings
                WHERE pdf_file = ?
                ORDER BY chunk_index
            """, (pdf_file,))
            
            chunks_metadata = cursor.fetchall()
            
            # Build metadata list
            for chunk_meta in chunks_metadata:
                all_metadata.append({
                    'chunk_id': chunk_meta['chunk_id'],
                    'pdf_file': pdf_file,
                    'chunk_index': chunk_meta['chunk_index'],
                    'chunk_text': chunk_meta['chunk_text'],
                    'page_number': chunk_meta['page_number'],
                    'total_chunks': chunk_meta['total_chunks']
                })
            
            all_embeddings.append(pdf_embeddings)
            
            if (idx + 1) % 500 == 0:
                logger.info(f"   Loaded {idx + 1:,}/{len(pdf_files):,} files")
        
        conn.close()
        
        # Concatenate all embeddings into single matrix
        embeddings_matrix = np.vstack(all_embeddings)
        
        return embeddings_matrix, all_metadata
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.0,
        metadata_filters: Optional[Dict[str, Any]] = None
    ) -> List[PDFDocument]:
        """
        Search PDF embeddings using semantic similarity.
        
        Args:
            query: User's search query
            top_k: Number of results to return
            similarity_threshold: Minimum similarity score (0-1)
            metadata_filters: Optional filters (not yet implemented)
        
        Returns:
            List of PDFDocument objects sorted by relevance
        """
        # Lazy load on first query
        if not self.is_loaded:
            self.initialize()
        
        query_start = datetime.now()
        
        # Encode query
        query_embedding = self.model.encode(query, convert_to_numpy=True)
        
        # Compute similarities (dot product for normalized vectors)
        similarities = np.dot(self.all_embeddings, query_embedding)
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Filter by threshold
        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            if score < similarity_threshold:
                break
            
            metadata = self.all_metadata[idx]
            results.append(PDFDocument(
                chunk_id=metadata['chunk_id'],
                text=metadata['chunk_text'],
                score=score,
                pdf_file=metadata['pdf_file'],
                metadata={
                    'chunk_index': metadata['chunk_index'],
                    'page_number': metadata['page_number'],
                    'total_chunks': metadata['total_chunks']
                }
            ))
        
        # Update stats
        query_time_ms = (datetime.now() - query_start).total_seconds() * 1000
        self.total_queries += 1
        self.avg_query_time_ms = (
            (self.avg_query_time_ms * (self.total_queries - 1) + query_time_ms) 
            / self.total_queries
        )
        
        logger.debug(f"ðŸ” Search complete: {len(results)} results in {query_time_ms:.1f}ms")
        
        return results
    
    def get_vector_store_format(self, query_results: List[PDFDocument]) -> List[Dict[str, Any]]:
        """
        Convert PDFDocument results to the format expected by RAGRetrievalModule.
        
        This allows seamless integration with the existing RAG module that expects
        vector_store format with chunk_id, text, score, metadata.
        """
        return [
            {
                "chunk_id": doc.chunk_id,
                "text": doc.text,
                "score": doc.score,
                "metadata": {
                    "source": doc.pdf_file,
                    "chunk_index": doc.metadata['chunk_index'],
                    "page_number": doc.metadata['page_number'],
                    "total_chunks": doc.metadata['total_chunks']
                }
            }
            for doc in query_results
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        return {
            "is_loaded": self.is_loaded,
            "total_embeddings": len(self.all_embeddings) if self.is_loaded else 0,
            "total_queries": self.total_queries,
            "avg_query_time_ms": round(self.avg_query_time_ms, 2),
            "load_time_seconds": round(self.total_load_time_s, 2),
            "model_name": self.model_name,
            "db_path": str(self.db_path),
            "embeddings_dir": str(self.embeddings_dir)
        }


class PDFRAGModule(BaseModule):
    """
    BaseModule wrapper for PDF RAG system.
    
    Integrates with Veritaxis module architecture while providing
    compatibility with existing RAGRetrievalModule.
    
    Usage in workflows:
    
    ```python
    from core.intelligence.llm_logic.pdf_rag_integration import PDFRAGModule
    
    # Initialize
    pdf_rag = PDFRAGModule()
    
    # Search PDFs
    result = pdf_rag.execute({
        "user_query": "How to use Python for OSINT?",
        "top_k": 5
    })
    
    # Use with existing RAG module
    from core.intelligence.llm_logic.rag_retrieval import RAGRetrievalModule
    rag = RAGRetrievalModule()
    
    # Pass results to existing RAG for prompt synthesis + PII detection
    final_result = rag.execute(
        user_query=result['user_query'],
        vector_store=result['vector_store'],  # Compatible format!
        prompt_template="Context: {context}\n\nQuestion: {question}"
    )
    ```
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="pdf_rag",
            version="1.0.0",
            category="llm_logic"
        )
        self.description = "PDF RAG search across 2.8M embeddings from 3,753 PDFs"
        self.required_inputs = ["user_query"]
        self.dependencies = []
        self.tags = ["rag", "pdf", "embeddings", "search", "semantic"]
        
        config = config or {}
        
        # Initialize adapter
        self.adapter = PDFRAGAdapter(
            db_path=config.get("db_path", "embeddings.db"),
            embeddings_dir=config.get("embeddings_dir", "embeddings_storage"),
            model_name=config.get("model_name", "all-mpnet-base-v2"),
            auto_load=config.get("auto_load", False)
        )
    
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Execute PDF RAG search.
        
        Args:
            inputs: Dict with user_query, top_k, similarity_threshold
            config: Optional runtime configuration
        
        Returns:
            Dict with search results in both native and vector_store formats
        """
        try:
            user_query = inputs.get("user_query", "")
            top_k = inputs.get("top_k", 5)
            similarity_threshold = inputs.get("similarity_threshold", 0.0)
            metadata_filters = inputs.get("metadata_filters")
            
            if not user_query:
                return self.format_output(
                    {"error": "user_query is required"},
                    status="error"
                )
            
            # Search PDFs
            results = self.adapter.search(
                query=user_query,
                top_k=top_k,
                similarity_threshold=similarity_threshold,
                metadata_filters=metadata_filters
            )
            
            # Convert to vector_store format for RAGRetrievalModule compatibility
            vector_store = self.adapter.get_vector_store_format(results)
            
            output = {
                "user_query": user_query,
                "retrieved_count": len(results),
                "vector_store": vector_store,  # Compatible with RAGRetrievalModule!
                "documents": [
                    {
                        "chunk_id": doc.chunk_id,
                        "text": doc.text,
                        "score": doc.score,
                        "source": doc.pdf_file,
                        "metadata": doc.metadata
                    }
                    for doc in results
                ],
                "stats": self.adapter.get_stats()
            }
            
            self.log_execution(inputs, output, success=True)
            return self.format_output(output)
            
        except Exception as e:
            logger.exception("PDF RAG search failed")
            error_output = {
                "error": str(e),
                "step": "pdf_rag_search"
            }
            self.log_execution(inputs, error_output, success=False)
            return self.format_output(error_output, status="error")
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return output schema for module discovery"""
        return {
            "type": "object",
            "properties": {
                "user_query": {"type": "string"},
                "retrieved_count": {"type": "integer"},
                "vector_store": {
                    "type": "array",
                    "description": "Compatible with RAGRetrievalModule format"
                },
                "documents": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "chunk_id": {"type": "string"},
                            "text": {"type": "string"},
                            "score": {"type": "number"},
                            "source": {"type": "string"},
                            "metadata": {"type": "object"}
                        }
                    }
                },
                "stats": {"type": "object"}
            }
        }


# Global singleton for easy access
_pdf_rag_instance: Optional[PDFRAGModule] = None


def get_pdf_rag(config: Optional[Dict[str, Any]] = None) -> PDFRAGModule:
    """Get or create PDF RAG module singleton"""
    global _pdf_rag_instance
    if _pdf_rag_instance is None:
        _pdf_rag_instance = PDFRAGModule(config)
    return _pdf_rag_instance


# Convenience function for quick integration
def search_pdfs(
    query: str,
    top_k: int = 5,
    threshold: float = 0.0
) -> Dict[str, Any]:
    """
    Quick search function for PDF RAG.
    
    Example:
        from core.intelligence.llm_logic.pdf_rag_integration import search_pdfs
        
        results = search_pdfs("Python for OSINT", top_k=3)
        for doc in results['documents']:
            print(f"{doc['source']}: {doc['score']:.3f}")
    """
    rag = get_pdf_rag()
    return rag.execute({
        "user_query": query,
        "top_k": top_k,
        "similarity_threshold": threshold
    })

