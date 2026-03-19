"""
YES_CHEF RAG Engine - S-Tier Recipe & Cooking Intelligence
Retrieval-Augmented Generation system for culinary knowledge

Features:
- Vector embeddings for recipes, techniques, and cooking knowledge
- Semantic search across culinary domain
- Multi-strategy retrieval (semantic, keyword, hybrid)
- Knowledge graph for recipe relationships
- Context-aware augmentation
- Real-time knowledge updates
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple, Set
from pathlib import Path
import pickle
from enum import Enum
import numpy as np
from datetime import datetime
import json
import hashlib


class KnowledgeType(Enum):
    """Types of culinary knowledge in the RAG system"""
    RECIPE = "recipe"
    TECHNIQUE = "technique"
    INGREDIENT = "ingredient"
    PAIRING = "pairing"
    SUBSTITUTION = "substitution"
    TIMING = "timing"
    TEMPERATURE = "temperature"
    EQUIPMENT = "equipment"
    CUISINE_RULE = "cuisine_rule"
    FLAVOR_PROFILE = "flavor_profile"


class RetrievalStrategy(Enum):
    """Strategy for retrieving knowledge"""
    SEMANTIC = "semantic"  # Vector similarity
    KEYWORD = "keyword"  # Exact/fuzzy text match
    HYBRID = "hybrid"  # Combined semantic + keyword
    GRAPH = "graph"  # Knowledge graph traversal
    CONTEXTUAL = "contextual"  # Based on current cooking context


@dataclass
class KnowledgeDocument:
    """A single piece of culinary knowledge"""
    doc_id: str
    knowledge_type: KnowledgeType
    title: str
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[np.ndarray] = None
    tags: List[str] = field(default_factory=list)
    cuisine: Optional[str] = None
    difficulty: Optional[int] = None  # 1-10
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    relevance_score: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'doc_id': self.doc_id,
            'knowledge_type': self.knowledge_type.value,
            'title': self.title,
            'content': self.content,
            'metadata': self.metadata,
            'tags': self.tags,
            'cuisine': self.cuisine,
            'difficulty': self.difficulty,
            'relevance_score': self.relevance_score
        }


@dataclass
class RecipeKnowledge(KnowledgeDocument):
    """Specialized recipe knowledge"""
    ingredients: List[str] = field(default_factory=list)
    techniques: List[str] = field(default_factory=list)
    cooking_time: Optional[int] = None  # minutes
    prep_time: Optional[int] = None  # minutes
    servings: Optional[int] = None
    skill_level: Optional[str] = None
    taste_profile: Optional[Dict[str, float]] = None
    
    def __post_init__(self):
        if not hasattr(self, 'knowledge_type') or self.knowledge_type != KnowledgeType.RECIPE:
            self.knowledge_type = KnowledgeType.RECIPE


@dataclass
class TechniqueKnowledge(KnowledgeDocument):
    """Specialized cooking technique knowledge"""
    technique_name: str = ""
    required_equipment: List[str] = field(default_factory=list)
    temperature_range: Optional[Tuple[int, int]] = None
    timing_critical: bool = False
    skill_requirement: Optional[int] = None  # 1-10
    common_mistakes: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not hasattr(self, 'knowledge_type') or self.knowledge_type != KnowledgeType.TECHNIQUE:
            self.knowledge_type = KnowledgeType.TECHNIQUE


@dataclass
class RAGQuery:
    """Query for RAG retrieval"""
    query_text: str
    strategy: RetrievalStrategy = RetrievalStrategy.HYBRID
    knowledge_types: List[KnowledgeType] = field(default_factory=list)
    cuisine_filter: Optional[str] = None
    max_results: int = 10
    min_relevance: float = 0.05  # Lowered for simple embedding engine
    context: Optional[Dict[str, Any]] = None
    
    def get_hash(self) -> str:
        """Get unique hash for caching"""
        query_str = f"{self.query_text}_{self.strategy.value}_{self.max_results}"
        return hashlib.md5(query_str.encode()).hexdigest()


@dataclass
class RAGResult:
    """Result from RAG retrieval"""
    query: RAGQuery
    documents: List[KnowledgeDocument]
    total_found: int
    retrieval_time_ms: float
    strategy_used: RetrievalStrategy
    augmented_context: Optional[str] = None
    
    def get_top_k(self, k: int) -> List[KnowledgeDocument]:
        """Get top k documents"""
        return sorted(self.documents, key=lambda d: d.relevance_score, reverse=True)[:k]
    
    def get_by_type(self, knowledge_type: KnowledgeType) -> List[KnowledgeDocument]:
        """Filter documents by type"""
        return [d for d in self.documents if d.knowledge_type == knowledge_type]


class SimpleEmbeddingEngine:
    """
    Simple embedding engine for demonstration.
    In production, use sentence-transformers, OpenAI embeddings, or similar.
    """
    
    def __init__(self, embedding_dim: int = 384):
        self.embedding_dim = embedding_dim
        self._vocab: Dict[str, int] = {}
        self._next_id = 0
    
    def embed(self, text: str) -> np.ndarray:
        """
        Create simple TF-IDF style embedding.
        Replace with real embeddings in production.
        """
        # Tokenize
        tokens = text.lower().split()
        
        # Build vocab
        for token in tokens:
            if token not in self._vocab:
                self._vocab[token] = self._next_id
                self._next_id += 1
        
        # Create sparse vector
        embedding = np.zeros(self.embedding_dim)
        for token in tokens:
            idx = self._vocab[token] % self.embedding_dim
            embedding[idx] += 1.0
        
        # Normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        
        return embedding
    
    def similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """Cosine similarity between embeddings"""
        return float(np.dot(emb1, emb2))


class VectorStore:
    """
    In-memory vector store for culinary knowledge.
    In production, use Pinecone, Weaviate, Qdrant, or ChromaDB.
    """
    
    def __init__(self, embedding_engine: SimpleEmbeddingEngine):
        self.embedding_engine = embedding_engine
        self.documents: Dict[str, KnowledgeDocument] = {}
        self.embeddings: Dict[str, np.ndarray] = {}
        self.index_by_type: Dict[KnowledgeType, Set[str]] = {}
        self.index_by_cuisine: Dict[str, Set[str]] = {}
        self.persist_path = Path("data/vector_store.pkl")
        self.persist_path.parent.mkdir(parents=True, exist_ok=True)
        self._load_from_disk()  # Load existing data on init
        
    def add_document(self, doc: KnowledgeDocument) -> None:
        """Add document to vector store"""
        # Generate embedding
        text_for_embedding = f"{doc.title} {doc.content}"
        doc.embedding = self.embedding_engine.embed(text_for_embedding)
        
        # Store
        self.documents[doc.doc_id] = doc
        self.embeddings[doc.doc_id] = doc.embedding
        
        # Index by type
        if doc.knowledge_type not in self.index_by_type:
            self.index_by_type[doc.knowledge_type] = set()
        self.index_by_type[doc.knowledge_type].add(doc.doc_id)
        
        # Index by cuisine
        if doc.cuisine:
            if doc.cuisine not in self.index_by_cuisine:
                self.index_by_cuisine[doc.cuisine] = set()
            self.index_by_cuisine[doc.cuisine].add(doc.doc_id)
        
        # Persist to disk after each addition
        self._save_to_disk()
    
    def _save_to_disk(self):
        """Save vector store to disk"""
        try:
            # Save documents only (embeddings will be recomputed on load)
            data = {
                'documents': self.documents,
                'index_by_type': {k.value: list(v) for k, v in self.index_by_type.items()},  # Save enum values as strings
                'index_by_cuisine': {k: list(v) for k, v in self.index_by_cuisine.items()},
            }
            with open(self.persist_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            print(f"Error saving vector store: {e}")
    
    def _load_from_disk(self):
        """Load vector store from disk"""
        if self.persist_path.exists():
            try:
                with open(self.persist_path, 'rb') as f:
                    data = pickle.load(f)
                    self.documents = data.get('documents', {})
                    
                    # Recompute embeddings for loaded documents
                    self.embeddings = {}
                    for doc_id, doc in self.documents.items():
                        text_for_embedding = f"{doc.title} {doc.content}"
                        doc.embedding = self.embedding_engine.embed(text_for_embedding)
                        self.embeddings[doc_id] = doc.embedding
                    
                    # Reload indexes - convert string values back to enums
                    raw_type_index = data.get('index_by_type', {})
                    self.index_by_type = {}
                    for k_str, v in raw_type_index.items():
                        try:
                            enum_key = KnowledgeType(k_str)  # Convert value string to enum
                        except (ValueError, KeyError):
                            print(f"Warning: Unknown knowledge type '{k_str}'")
                            continue
                        self.index_by_type[enum_key] = set(v) if isinstance(v, list) else v
                    
                    self.index_by_cuisine = data.get('index_by_cuisine', {})
                    if self.documents:
                        print(f"Loaded {len(self.documents)} documents and recomputed embeddings")
            except Exception as e:
                print(f"Error loading vector store: {e}")
                import traceback
                traceback.print_exc()
    
    def search(self, query_embedding: np.ndarray, 
               top_k: int = 10,
               filter_type: Optional[KnowledgeType] = None,
               filter_cuisine: Optional[str] = None) -> List[Tuple[str, float]]:
        """Search for similar documents"""
        # Filter candidates
        candidate_ids = set(self.documents.keys())
        
        if filter_type:
            candidate_ids &= self.index_by_type.get(filter_type, set())
        
        if filter_cuisine:
            candidate_ids &= self.index_by_cuisine.get(filter_cuisine, set())
        
        # Calculate similarities
        similarities = []
        for doc_id in candidate_ids:
            doc_emb = self.embeddings[doc_id]
            sim = self.embedding_engine.similarity(query_embedding, doc_emb)
            similarities.append((doc_id, sim))
        
        # Sort and return top k
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def get_document(self, doc_id: str) -> Optional[KnowledgeDocument]:
        """Get document by ID"""
        return self.documents.get(doc_id)


class KnowledgeGraph:
    """
    Simple knowledge graph for recipe relationships.
    Tracks: recipe → ingredients, techniques, substitutions, pairings
    """
    
    def __init__(self):
        self.graph: Dict[str, Dict[str, List[str]]] = {}
    
    def add_relation(self, source: str, relation: str, target: str) -> None:
        """Add relationship between entities"""
        if source not in self.graph:
            self.graph[source] = {}
        if relation not in self.graph[source]:
            self.graph[source][relation] = []
        if target not in self.graph[source][relation]:
            self.graph[source][relation].append(target)
    
    def get_related(self, entity: str, relation: str, max_depth: int = 2) -> List[str]:
        """Get related entities via relationship"""
        if entity not in self.graph:
            return []
        
        visited = set()
        queue = [(entity, 0)]
        results = []
        
        while queue:
            current, depth = queue.pop(0)
            if current in visited or depth > max_depth:
                continue
            
            visited.add(current)
            
            if current in self.graph and relation in self.graph[current]:
                for target in self.graph[current][relation]:
                    if target not in visited:
                        results.append(target)
                        if depth < max_depth:
                            queue.append((target, depth + 1))
        
        return results


class RAGEngine:
    """
    Main RAG Engine for YES_CHEF.
    Handles retrieval, augmentation, and knowledge management.
    """
    
    def __init__(self, embedding_dim: int = 384):
        self.embedding_engine = SimpleEmbeddingEngine(embedding_dim)
        self.vector_store = VectorStore(self.embedding_engine)
        self.knowledge_graph = KnowledgeGraph()
        self.query_cache: Dict[str, RAGResult] = {}
        
    def index_recipe(self, recipe_data: Dict[str, Any]) -> str:
        """Index a recipe into the RAG system"""
        doc_id = recipe_data.get('id', f"recipe_{hashlib.md5(recipe_data['name'].encode()).hexdigest()[:8]}")
        
        recipe = RecipeKnowledge(
            knowledge_type=KnowledgeType.RECIPE,
            doc_id=doc_id,
            title=recipe_data['name'],
            content=recipe_data.get('description', ''),
            metadata=recipe_data.get('metadata', {}),
            ingredients=recipe_data.get('ingredients', []),
            techniques=recipe_data.get('techniques', []),
            cooking_time=recipe_data.get('cooking_time'),
            prep_time=recipe_data.get('prep_time'),
            servings=recipe_data.get('servings'),
            cuisine=recipe_data.get('cuisine'),
            tags=recipe_data.get('tags', [])
        )
        
        self.vector_store.add_document(recipe)
        
        # Build knowledge graph
        for ingredient in recipe.ingredients:
            self.knowledge_graph.add_relation(doc_id, 'uses_ingredient', ingredient)
        
        for technique in recipe.techniques:
            self.knowledge_graph.add_relation(doc_id, 'uses_technique', technique)
        
        return doc_id
    
    def index_technique(self, technique_data: Dict[str, Any]) -> str:
        """Index a cooking technique"""
        doc_id = technique_data.get('id', f"tech_{hashlib.md5(technique_data['name'].encode()).hexdigest()[:8]}")
        
        technique = TechniqueKnowledge(
            knowledge_type=KnowledgeType.TECHNIQUE,
            doc_id=doc_id,
            title=technique_data['name'],
            content=technique_data.get('description', ''),
            metadata=technique_data.get('metadata', {}),
            technique_name=technique_data['name'],
            required_equipment=technique_data.get('equipment', []),
            temperature_range=technique_data.get('temp_range'),
            timing_critical=technique_data.get('timing_critical', False),
            tags=technique_data.get('tags', [])
        )
        
        self.vector_store.add_document(technique)
        return doc_id
    
    def retrieve(self, query: RAGQuery) -> RAGResult:
        """
        Retrieve relevant knowledge based on query.
        Supports multiple retrieval strategies.
        """
        start_time = datetime.now()
        
        # Check cache
        cache_key = query.get_hash()
        if cache_key in self.query_cache:
            cached = self.query_cache[cache_key]
            cached.retrieval_time_ms = 0.0  # Cache hit
            return cached
        
        # Embed query
        query_embedding = self.embedding_engine.embed(query.query_text)
        
        # Execute retrieval based on strategy
        if query.strategy == RetrievalStrategy.SEMANTIC:
            results = self._semantic_retrieval(query, query_embedding)
        elif query.strategy == RetrievalStrategy.KEYWORD:
            results = self._keyword_retrieval(query)
        elif query.strategy == RetrievalStrategy.HYBRID:
            results = self._hybrid_retrieval(query, query_embedding)
        elif query.strategy == RetrievalStrategy.GRAPH:
            results = self._graph_retrieval(query)
        else:
            results = self._contextual_retrieval(query, query_embedding)
        
        # Build result
        end_time = datetime.now()
        retrieval_time = (end_time - start_time).total_seconds() * 1000
        
        rag_result = RAGResult(
            query=query,
            documents=results,
            total_found=len(results),
            retrieval_time_ms=retrieval_time,
            strategy_used=query.strategy
        )
        
        # Cache
        self.query_cache[cache_key] = rag_result
        
        return rag_result
    
    def _semantic_retrieval(self, query: RAGQuery, query_embedding: np.ndarray) -> List[KnowledgeDocument]:
        """Semantic vector search"""
        filter_type = query.knowledge_types[0] if query.knowledge_types else None
        
        similar_docs = self.vector_store.search(
            query_embedding,
            top_k=query.max_results,
            filter_type=filter_type,
            filter_cuisine=query.cuisine_filter
        )
        
        documents = []
        for doc_id, score in similar_docs:
            if score >= query.min_relevance:
                doc = self.vector_store.get_document(doc_id)
                if doc:
                    doc.relevance_score = score
                    documents.append(doc)
        
        return documents
    
    def _keyword_retrieval(self, query: RAGQuery) -> List[KnowledgeDocument]:
        """Simple keyword matching"""
        keywords = set(query.query_text.lower().split())
        documents = []
        
        for doc in self.vector_store.documents.values():
            # Check type filter
            if query.knowledge_types and doc.knowledge_type not in query.knowledge_types:
                continue
            
            # Check cuisine filter
            if query.cuisine_filter and doc.cuisine != query.cuisine_filter:
                continue
            
            # Calculate keyword overlap
            doc_text = f"{doc.title} {doc.content}".lower()
            doc_words = set(doc_text.split())
            overlap = len(keywords & doc_words)
            
            if overlap > 0:
                doc.relevance_score = overlap / len(keywords)
                if doc.relevance_score >= query.min_relevance:
                    documents.append(doc)
        
        # Sort by relevance
        documents.sort(key=lambda d: d.relevance_score, reverse=True)
        return documents[:query.max_results]
    
    def _hybrid_retrieval(self, query: RAGQuery, query_embedding: np.ndarray) -> List[KnowledgeDocument]:
        """Combine semantic and keyword search"""
        # Get semantic results
        semantic_docs = self._semantic_retrieval(query, query_embedding)
        
        # Get keyword results
        keyword_docs = self._keyword_retrieval(query)
        
        # Merge and re-rank
        doc_scores: Dict[str, float] = {}
        
        for doc in semantic_docs:
            doc_scores[doc.doc_id] = doc.relevance_score * 0.7  # 70% weight to semantic
        
        for doc in keyword_docs:
            if doc.doc_id in doc_scores:
                doc_scores[doc.doc_id] += doc.relevance_score * 0.3  # 30% weight to keyword
            else:
                doc_scores[doc.doc_id] = doc.relevance_score * 0.3
        
        # Build final list
        documents = []
        for doc_id, score in sorted(doc_scores.items(), key=lambda x: x[1], reverse=True):
            doc = self.vector_store.get_document(doc_id)
            if doc and score >= query.min_relevance:
                doc.relevance_score = score
                documents.append(doc)
        
        return documents[:query.max_results]
    
    def _graph_retrieval(self, query: RAGQuery) -> List[KnowledgeDocument]:
        """Retrieve using knowledge graph traversal"""
        # Extract entities from query (simplified)
        entities = query.query_text.lower().split()
        
        related_ids = set()
        for entity in entities:
            # Find related recipes/techniques
            related = self.knowledge_graph.get_related(entity, 'uses_ingredient')
            related_ids.update(related)
            
            related = self.knowledge_graph.get_related(entity, 'uses_technique')
            related_ids.update(related)
        
        # Get documents
        documents = []
        for doc_id in related_ids:
            doc = self.vector_store.get_document(doc_id)
            if doc:
                doc.relevance_score = 0.8  # Fixed score for graph matches
                documents.append(doc)
        
        return documents[:query.max_results]
    
    def _contextual_retrieval(self, query: RAGQuery, query_embedding: np.ndarray) -> List[KnowledgeDocument]:
        """Context-aware retrieval based on cooking context"""
        # Use hybrid as base
        documents = self._hybrid_retrieval(query, query_embedding)
        
        # Boost based on context
        if query.context:
            for doc in documents:
                # Boost if cuisine matches
                if 'cuisine' in query.context and doc.cuisine == query.context['cuisine']:
                    doc.relevance_score *= 1.2
                
                # Boost if skill level matches
                if 'skill_level' in query.context and doc.difficulty:
                    skill_diff = abs(doc.difficulty - query.context.get('skill_level', 5))
                    if skill_diff <= 2:
                        doc.relevance_score *= 1.1
        
        # Re-sort
        documents.sort(key=lambda d: d.relevance_score, reverse=True)
        return documents[:query.max_results]
    
    def augment_context(self, query: str, retrieved_docs: List[KnowledgeDocument]) -> str:
        """
        Create augmented context string from retrieved documents.
        This is what gets passed to the LLM for generation.
        """
        context_parts = [f"Query: {query}\n\nRelevant Culinary Knowledge:\n"]
        
        for i, doc in enumerate(retrieved_docs[:5], 1):  # Top 5 for context
            context_parts.append(f"\n{i}. {doc.title} (Relevance: {doc.relevance_score:.2f})")
            context_parts.append(f"   Type: {doc.knowledge_type.value}")
            if doc.cuisine:
                context_parts.append(f"   Cuisine: {doc.cuisine}")
            context_parts.append(f"   {doc.content}")
            
            # Add specific details based on type
            if isinstance(doc, RecipeKnowledge):
                if doc.ingredients:
                    context_parts.append(f"   Ingredients: {', '.join(doc.ingredients[:5])}")
                if doc.techniques:
                    context_parts.append(f"   Techniques: {', '.join(doc.techniques)}")
            elif isinstance(doc, TechniqueKnowledge):
                if doc.required_equipment:
                    context_parts.append(f"   Equipment: {', '.join(doc.required_equipment)}")
        
        return "\n".join(context_parts)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get RAG system statistics"""
        return {
            'total_documents': len(self.vector_store.documents),
            'by_type': {
                k.value: len(v) for k, v in self.vector_store.index_by_type.items()
            },
            'by_cuisine': {
                k: len(v) for k, v in self.vector_store.index_by_cuisine.items()
            },
            'cache_size': len(self.query_cache),
            'graph_nodes': len(self.knowledge_graph.graph)
        }
