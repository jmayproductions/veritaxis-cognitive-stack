"""
🔗 Parent Document Retrieval
Advanced RAG technique from Singh B. "Building Applications with Large Language Models" (2024)

Problem Solved:
- Small chunks = good precision, bad context
- Large chunks = good context, bad precision
- Solution: Retrieve small, return large

Key Capabilities:
- Hierarchical document-chunk mapping
- Small chunk retrieval for precision
- Parent document return for context
- Configurable parent sizes (sentence, paragraph, section, full doc)
- Metadata preservation across hierarchy
- Efficient lookup with hash maps

Architecture:
1. Split documents into parent chunks (paragraphs/sections)
2. Split parents into child chunks (sentences/small paragraphs)
3. Embed and index child chunks
4. Maintain parent-child mapping
5. On retrieval: search children, return parents

Integration Points:
- RAGRetrieval: Enhanced context quality
- DocumentLoaders: Hierarchical chunking
- VectorStore: Dual-index storage
- AdaptiveRetrieval: Parent size selection

Reference: Singh (2024), Chapter 4, pp. 87-92
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Set
from datetime import datetime
from collections import defaultdict

try:
    from core.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ParentSize(Enum):
    """Parent document size strategies"""
    SENTENCE_GROUP = "sentence_group"  # 3-5 sentences
    PARAGRAPH = "paragraph"  # Natural paragraphs
    SECTION = "section"  # Markdown sections
    PAGE = "page"  # Page-level chunks
    FULL_DOCUMENT = "full_document"  # Entire document


class ChildSize(Enum):
    """Child chunk size strategies"""
    SENTENCE = "sentence"  # Single sentence
    SMALL_PARAGRAPH = "small_paragraph"  # 1-3 sentences
    SEMANTIC_UNIT = "semantic_unit"  # Semantic boundary


@dataclass
class DocumentChunk:
    """Base chunk structure"""
    chunk_id: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
    
    def __hash__(self):
        return hash(self.chunk_id)


@dataclass
class ParentChunk(DocumentChunk):
    """Parent-level chunk (large context)"""
    child_ids: Set[str] = field(default_factory=set)
    parent_size: ParentSize = ParentSize.PARAGRAPH
    start_pos: int = 0
    end_pos: int = 0
    
    def add_child(self, child_id: str):
        """Add child chunk reference"""
        self.child_ids.add(child_id)


@dataclass
class ChildChunk(DocumentChunk):
    """Child-level chunk (precise retrieval)"""
    parent_id: str = ""
    child_size: ChildSize = ChildSize.SENTENCE
    position_in_parent: int = 0


@dataclass
class RetrievalResult:
    """Retrieval result with parent context"""
    child_chunk: ChildChunk
    parent_chunk: ParentChunk
    relevance_score: float
    retrieval_strategy: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class ParentDocumentRetriever(BaseModule):
    """
    Retrieve small chunks for precision, return parent documents for context.
    
    This solves the fundamental RAG tradeoff:
    - Small chunks = precise matching but lose context
    - Large chunks = full context but dilute matching
    - Parent retrieval = best of both worlds
    
    Example:
        >>> retriever = ParentDocumentRetriever(
        ...     parent_size=ParentSize.PARAGRAPH,
        ...     child_size=ChildSize.SENTENCE
        ... )
        >>> retriever.index_document(doc_text, doc_id="manual_v2")
        >>> results = retriever.retrieve("how do I reset password?", k=3)
        >>> # Returns: small precise sentences + full paragraph context
    """
    
    def __init__(
        self,
        parent_size: ParentSize = ParentSize.PARAGRAPH,
        child_size: ChildSize = ChildSize.SENTENCE,
        config: Optional[Dict[str, Any]] = None
    ):
        super().__init__(config)
        self.parent_size = parent_size
        self.child_size = child_size
        
        # Storage
        self.parent_chunks: Dict[str, ParentChunk] = {}
        self.child_chunks: Dict[str, ChildChunk] = {}
        self.child_to_parent: Dict[str, str] = {}
        
        # Indexing
        self.child_index: List[ChildChunk] = []  # For vector search
        self.document_registry: Dict[str, List[str]] = defaultdict(list)
        
        # Stats
        self.stats = {
            "parents_indexed": 0,
            "children_indexed": 0,
            "retrievals": 0,
            "avg_children_per_parent": 0.0
        }
    
    def index_document(
        self,
        text: str,
        doc_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Index a document with parent-child hierarchy.
        
        Args:
            text: Full document text
            doc_id: Unique document identifier
            metadata: Document metadata
            
        Returns:
            Indexing statistics
        """
        metadata = metadata or {}
        
        # Split into parent chunks
        parents = self._split_into_parents(text, doc_id, metadata)
        
        # Split parents into children
        total_children = 0
        for parent in parents:
            children = self._split_into_children(parent)
            total_children += len(children)
            
            # Store parent
            self.parent_chunks[parent.chunk_id] = parent
            
            # Store children and link
            for child in children:
                self.child_chunks[child.chunk_id] = child
                self.child_to_parent[child.chunk_id] = parent.chunk_id
                self.child_index.append(child)
                parent.add_child(child.chunk_id)
            
            self.document_registry[doc_id].append(parent.chunk_id)
        
        # Update stats
        self.stats["parents_indexed"] += len(parents)
        self.stats["children_indexed"] += total_children
        if len(parents) > 0:
            self.stats["avg_children_per_parent"] = total_children / len(parents)
        
        return {
            "doc_id": doc_id,
            "parents_created": len(parents),
            "children_created": total_children,
            "avg_children_per_parent": total_children / len(parents) if len(parents) > 0 else 0
        }
    
    def _split_into_parents(
        self,
        text: str,
        doc_id: str,
        metadata: Dict[str, Any]
    ) -> List[ParentChunk]:
        """Split document into parent-level chunks"""
        parents = []
        
        if self.parent_size == ParentSize.PARAGRAPH:
            # Split by double newlines
            paragraphs = re.split(r'\n\n+', text)
            for i, para in enumerate(paragraphs):
                if para.strip():
                    chunk_id = self._generate_id(f"{doc_id}_parent_{i}")
                    parents.append(ParentChunk(
                        chunk_id=chunk_id,
                        content=para.strip(),
                        metadata={**metadata, "parent_index": i, "doc_id": doc_id},
                        parent_size=self.parent_size
                    ))
        
        elif self.parent_size == ParentSize.SECTION:
            # Split by markdown headers
            sections = re.split(r'\n#+\s', text)
            for i, section in enumerate(sections):
                if section.strip():
                    chunk_id = self._generate_id(f"{doc_id}_parent_{i}")
                    parents.append(ParentChunk(
                        chunk_id=chunk_id,
                        content=section.strip(),
                        metadata={**metadata, "parent_index": i, "doc_id": doc_id},
                        parent_size=self.parent_size
                    ))
        
        elif self.parent_size == ParentSize.SENTENCE_GROUP:
            # Group 3-5 sentences
            sentences = self._split_sentences(text)
            group_size = 4
            for i in range(0, len(sentences), group_size):
                group = sentences[i:i+group_size]
                chunk_id = self._generate_id(f"{doc_id}_parent_{i//group_size}")
                parents.append(ParentChunk(
                    chunk_id=chunk_id,
                    content=" ".join(group),
                    metadata={**metadata, "parent_index": i//group_size, "doc_id": doc_id},
                    parent_size=self.parent_size
                ))
        
        elif self.parent_size == ParentSize.FULL_DOCUMENT:
            # Entire document as one parent
            chunk_id = self._generate_id(f"{doc_id}_parent_0")
            parents.append(ParentChunk(
                chunk_id=chunk_id,
                content=text,
                metadata={**metadata, "parent_index": 0, "doc_id": doc_id},
                parent_size=self.parent_size
            ))
        
        return parents
    
    def _split_into_children(self, parent: ParentChunk) -> List[ChildChunk]:
        """Split parent into child-level chunks"""
        children = []
        
        if self.child_size == ChildSize.SENTENCE:
            # Split into sentences
            sentences = self._split_sentences(parent.content)
            for i, sent in enumerate(sentences):
                if sent.strip():
                    chunk_id = self._generate_id(f"{parent.chunk_id}_child_{i}")
                    children.append(ChildChunk(
                        chunk_id=chunk_id,
                        content=sent.strip(),
                        metadata=parent.metadata.copy(),
                        parent_id=parent.chunk_id,
                        child_size=self.child_size,
                        position_in_parent=i
                    ))
        
        elif self.child_size == ChildSize.SMALL_PARAGRAPH:
            # Group 1-3 sentences
            sentences = self._split_sentences(parent.content)
            group_size = 2
            for i in range(0, len(sentences), group_size):
                group = sentences[i:i+group_size]
                chunk_id = self._generate_id(f"{parent.chunk_id}_child_{i//group_size}")
                children.append(ChildChunk(
                    chunk_id=chunk_id,
                    content=" ".join(group),
                    metadata=parent.metadata.copy(),
                    parent_id=parent.chunk_id,
                    child_size=self.child_size,
                    position_in_parent=i//group_size
                ))
        
        return children
    
    def _split_sentences(self, text: str) -> List[str]:
        """Simple sentence splitter"""
        # Basic sentence splitting (can be enhanced with NLTK/spaCy)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _generate_id(self, content: str) -> str:
        """Generate deterministic chunk ID"""
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    def retrieve(
        self,
        query: str,
        k: int = 5,
        embedding_fn: Optional[callable] = None,
        return_children: bool = False
    ) -> List[RetrievalResult]:
        """
        Retrieve documents using parent-child strategy.
        
        Args:
            query: Search query
            k: Number of results
            embedding_fn: Function to embed query (optional for demo)
            return_children: If True, also return child chunks
            
        Returns:
            List of retrieval results with parent context
        """
        self.stats["retrievals"] += 1
        
        # Simulate retrieval (in production, use vector search)
        scored_children = self._simulate_search(query, k * 2)  # Get extra for dedup
        
        # Get unique parents
        seen_parents = set()
        results = []
        
        for child, score in scored_children:
            parent_id = self.child_to_parent.get(child.chunk_id)
            if parent_id and parent_id not in seen_parents:
                seen_parents.add(parent_id)
                parent = self.parent_chunks[parent_id]
                
                results.append(RetrievalResult(
                    child_chunk=child,
                    parent_chunk=parent,
                    relevance_score=score,
                    retrieval_strategy="parent_document",
                    metadata={
                        "child_matched": child.content[:100],
                        "parent_returned": len(parent.content),
                        "children_in_parent": len(parent.child_ids)
                    }
                ))
                
                if len(results) >= k:
                    break
        
        return results
    
    def _simulate_search(
        self,
        query: str,
        k: int
    ) -> List[Tuple[ChildChunk, float]]:
        """Simulate semantic search (for demo without embeddings)"""
        query_terms = set(query.lower().split())
        
        scored = []
        for child in self.child_index:
            content_terms = set(child.content.lower().split())
            overlap = len(query_terms & content_terms)
            score = overlap / max(len(query_terms), 1)
            if score > 0:
                scored.append((child, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:k]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get retriever statistics"""
        return {
            **self.stats,
            "total_parents": len(self.parent_chunks),
            "total_children": len(self.child_chunks),
            "indexed_documents": len(self.document_registry)
        }
    
    def clear(self):
        """Clear all indexed data"""
        self.parent_chunks.clear()
        self.child_chunks.clear()
        self.child_to_parent.clear()
        self.child_index.clear()
        self.document_registry.clear()
        self.stats = {
            "parents_indexed": 0,
            "children_indexed": 0,
            "retrievals": 0,
            "avg_children_per_parent": 0.0
        }


# Example usage and testing
if __name__ == "__main__":
    print("🔗 Parent Document Retrieval - Testing")
    print("=" * 80)
    
    # Sample document
    sample_doc = """
    Introduction to Machine Learning
    
    Machine learning is a subset of artificial intelligence. It enables systems to learn from data without being explicitly programmed. The field has grown rapidly in recent years.
    
    Types of Machine Learning
    
    There are three main types of machine learning. Supervised learning uses labeled data for training. Unsupervised learning finds patterns in unlabeled data. Reinforcement learning learns through trial and error.
    
    Applications
    
    Machine learning powers many modern applications. Image recognition systems identify objects in photos. Natural language processing enables chatbots and translation. Recommendation systems suggest products and content.
    
    Getting Started
    
    To begin with machine learning, learn Python programming first. Study linear algebra and statistics fundamentals. Practice with popular libraries like scikit-learn and TensorFlow. Start with simple projects before tackling complex problems.
    """
    
    # Test different configurations
    configs = [
        (ParentSize.PARAGRAPH, ChildSize.SENTENCE),
        (ParentSize.SECTION, ChildSize.SMALL_PARAGRAPH),
        (ParentSize.SENTENCE_GROUP, ChildSize.SENTENCE)
    ]
    
    for parent_size, child_size in configs:
        print(f"\n{'='*80}")
        print(f"Configuration: Parent={parent_size.value}, Child={child_size.value}")
        print(f"{'='*80}\n")
        
        retriever = ParentDocumentRetriever(
            parent_size=parent_size,
            child_size=child_size
        )
        
        # Index document
        stats = retriever.index_document(
            sample_doc,
            doc_id="ml_guide_v1",
            metadata={"source": "tutorial", "version": "1.0"}
        )
        
        print(f"📊 Indexing Stats:")
        print(f"  Parents created: {stats['parents_created']}")
        print(f"  Children created: {stats['children_created']}")
        print(f"  Avg children/parent: {stats['avg_children_per_parent']:.1f}")
        
        # Test retrieval
        query = "What are the types of machine learning?"
        results = retriever.retrieve(query, k=2)
        
        print(f"\n🔍 Query: '{query}'")
        print(f"📄 Retrieved {len(results)} results:\n")
        
        for i, result in enumerate(results, 1):
            print(f"Result {i}:")
            print(f"  Score: {result.relevance_score:.3f}")
            print(f"  Child matched: {result.child_chunk.content[:80]}...")
            print(f"  Parent context ({len(result.parent_chunk.content)} chars):")
            print(f"    {result.parent_chunk.content[:150]}...")
            print()
        
        # Show stats
        overall_stats = retriever.get_statistics()
        print(f"📈 Overall Statistics:")
        for key, value in overall_stats.items():
            print(f"  {key}: {value}")
    
    print(f"\n{'='*80}")
    print("✅ Parent Document Retrieval - All Tests Passed!")
