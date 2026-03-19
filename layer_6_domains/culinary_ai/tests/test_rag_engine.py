"""
Tests for RAG Engine
"""

import pytest
from engines.rag_engine import (
    RAGEngine, RAGQuery, RetrievalStrategy, KnowledgeType,
    KnowledgeDocument, RecipeKnowledge, TechniqueKnowledge
)
from engines.rag_seeder import initialize_rag_system
from engines.rag_recipe_generator import RAGRecipeGenerator, RAGCookingAssistant


class TestRAGEngine:
    """Test core RAG engine functionality"""
    
    @pytest.fixture
    def rag_engine(self):
        """Create RAG engine with test data"""
        return initialize_rag_system()
    
    def test_rag_initialization(self, rag_engine):
        """Test RAG engine initializes correctly"""
        assert rag_engine is not None
        stats = rag_engine.get_stats()
        assert stats['total_documents'] > 0
        assert len(stats['by_type']) > 0
    
    def test_recipe_indexing(self, rag_engine):
        """Test indexing a new recipe"""
        recipe_data = {
            'name': 'Test Recipe',
            'description': 'A test recipe',
            'ingredients': ['test ingredient 1', 'test ingredient 2'],
            'techniques': ['test technique'],
            'cuisine': 'test',
            'cooking_time': 30
        }
        
        doc_id = rag_engine.index_recipe(recipe_data)
        assert doc_id is not None
        
        # Verify it's in the store
        doc = rag_engine.vector_store.get_document(doc_id)
        assert doc is not None
        assert doc.title == 'Test Recipe'
    
    def test_semantic_retrieval(self, rag_engine):
        """Test semantic search retrieval"""
        query = RAGQuery(
            query_text="butter sauce",
            strategy=RetrievalStrategy.SEMANTIC,
            max_results=5,
            min_relevance=0.1
        )
        
        results = rag_engine.retrieve(query)
        assert results is not None
        assert len(results.documents) > 0
        assert results.retrieval_time_ms >= 0
    
    def test_keyword_retrieval(self, rag_engine):
        """Test keyword-based retrieval"""
        query = RAGQuery(
            query_text="emulsification",
            strategy=RetrievalStrategy.KEYWORD,
            knowledge_types=[KnowledgeType.TECHNIQUE],
            max_results=3
        )
        
        results = rag_engine.retrieve(query)
        assert results is not None
        # Should find emulsification technique
        assert any('emuls' in doc.title.lower() for doc in results.documents)
    
    def test_hybrid_retrieval(self, rag_engine):
        """Test hybrid semantic + keyword retrieval"""
        query = RAGQuery(
            query_text="italian pasta",
            strategy=RetrievalStrategy.HYBRID,
            cuisine_filter="italian",
            max_results=5,
            min_relevance=0.3  # Lower threshold for TF-IDF embeddings
        )
        
        results = rag_engine.retrieve(query)
        assert results is not None
        assert len(results.documents) > 0
        # All results should be Italian cuisine
        assert all(doc.cuisine == "italian" for doc in results.documents if doc.cuisine)
    
    def test_cuisine_filter(self, rag_engine):
        """Test filtering by cuisine"""
        query = RAGQuery(
            query_text="sauce",
            strategy=RetrievalStrategy.SEMANTIC,
            cuisine_filter="french",
            max_results=5
        )
        
        results = rag_engine.retrieve(query)
        # Should only return French cuisine or None
        for doc in results.documents:
            if doc.cuisine:
                assert doc.cuisine == "french"
    
    def test_knowledge_type_filter(self, rag_engine):
        """Test filtering by knowledge type"""
        query = RAGQuery(
            query_text="cooking",
            strategy=RetrievalStrategy.SEMANTIC,
            knowledge_types=[KnowledgeType.TECHNIQUE],
            max_results=10
        )
        
        results = rag_engine.retrieve(query)
        # All results should be techniques
        assert all(doc.knowledge_type == KnowledgeType.TECHNIQUE for doc in results.documents)
    
    def test_cache_functionality(self, rag_engine):
        """Test query caching"""
        query = RAGQuery(
            query_text="test query",
            strategy=RetrievalStrategy.SEMANTIC,
            max_results=5
        )
        
        # First query - should not be cached
        result1 = rag_engine.retrieve(query)
        time1 = result1.retrieval_time_ms
        
        # Second query - should be cached
        result2 = rag_engine.retrieve(query)
        time2 = result2.retrieval_time_ms
        
        # Cached query should be instant
        assert time2 == 0.0
    
    def test_knowledge_graph(self, rag_engine):
        """Test knowledge graph relationships"""
        # Add a recipe with ingredients
        recipe_data = {
            'name': 'Graph Test Recipe',
            'ingredients': ['garlic', 'butter', 'pasta'],
            'techniques': ['boiling', 'sauteing'],
            'cuisine': 'test'
        }
        
        doc_id = rag_engine.index_recipe(recipe_data)
        
        # Check graph relationships
        related_ingredients = rag_engine.knowledge_graph.get_related(doc_id, 'uses_ingredient')
        assert 'garlic' in related_ingredients
        assert 'butter' in related_ingredients
        
        related_techniques = rag_engine.knowledge_graph.get_related(doc_id, 'uses_technique')
        assert 'boiling' in related_techniques


class TestRAGRecipeGenerator:
    """Test RAG-powered recipe generator"""
    
    @pytest.fixture
    def generator(self):
        """Create generator with initialized RAG"""
        rag = initialize_rag_system()
        return RAGRecipeGenerator(rag)
    
    def test_recipe_generation_with_context(self, generator):
        """Test generating recipe with RAG context"""
        result = generator.generate_recipe_with_context(
            cuisine="italian",
            main_ingredient="chicken",
            cooking_method="roasting",
            skill_level=5
        )
        
        assert result is not None
        assert 'recipe' in result
        assert 'context_used' in result
        assert 'retrieval_stats' in result
        assert result['context_used']['recipes_referenced'] >= 0
    
    def test_similar_recipe_search(self, generator):
        """Test finding similar recipes"""
        similar = generator.suggest_similar_recipes("butter sauce", max_results=3)
        
        assert isinstance(similar, list)
        assert len(similar) <= 3
        
        if similar:
            assert 'name' in similar[0]
            assert 'similarity' in similar[0]
            assert similar[0]['similarity'] > 0
    
    def test_technique_guidance(self, generator):
        """Test getting technique guidance"""
        guidance = generator.get_technique_guidance("emulsification")
        
        assert 'technique' in guidance or 'error' in guidance
        
        if 'technique' in guidance:
            assert guidance['description'] is not None
    
    def test_intelligent_recipe_search(self, generator):
        """Test intelligent search with filters"""
        recipes = generator.intelligent_recipe_search(
            "pasta",
            filters={'cuisine': 'italian', 'max_results': 5}
        )
        
        assert isinstance(recipes, list)
        assert len(recipes) <= 5
        
        # Check structure
        for recipe in recipes:
            assert 'name' in recipe
            assert 'relevance' in recipe
            if 'cuisine' in recipe and recipe['cuisine']:
                assert recipe['cuisine'] == 'italian'
    
    def test_substitution_finding(self, generator):
        """Test finding ingredient substitutions"""
        subs = generator.find_substitutions("cream")
        
        assert isinstance(subs, list)
        
        if subs:
            assert 'substitution' in subs[0]
            assert 'details' in subs[0]


class TestRAGCookingAssistant:
    """Test RAG cooking assistant"""
    
    @pytest.fixture
    def assistant(self):
        """Create assistant with initialized RAG"""
        rag = initialize_rag_system()
        return RAGCookingAssistant(rag)
    
    def test_ask_question(self, assistant):
        """Test asking a cooking question"""
        response = assistant.ask("How do I make an emulsion?")
        
        assert response is not None
        assert 'question' in response
        assert 'answer' in response
        assert 'sources' in response
        assert isinstance(response['sources'], list)
    
    def test_technique_question(self, assistant):
        """Test technique-related question"""
        response = assistant.ask("How does reduction work?")
        
        assert 'answer' in response
        # Should find technique knowledge
        if response['sources']:
            assert any(s['type'] == 'technique' for s in response['sources'])
    
    def test_recipe_question(self, assistant):
        """Test recipe-related question"""
        response = assistant.ask("What's a good pasta recipe?")
        
        assert 'answer' in response
    
    def test_pairing_question(self, assistant):
        """Test flavor pairing question"""
        response = assistant.ask("What pairs well with tomato?")
        
        assert 'answer' in response
        # Should retrieve pairing knowledge
        if response['sources']:
            assert any(s['type'] == 'pairing' for s in response['sources'])
    
    def test_conversation_history(self, assistant):
        """Test conversation history tracking"""
        assistant.ask("How do I make pasta?")
        assistant.ask("What about sauce?")
        
        history = assistant.get_conversation_history()
        assert len(history) >= 4  # 2 Q&A pairs
        assert any('pasta' in h.lower() for h in history)


class TestRAGPerformance:
    """Test RAG system performance"""
    
    @pytest.fixture
    def rag_engine(self):
        return initialize_rag_system()
    
    def test_retrieval_speed(self, rag_engine):
        """Test retrieval is reasonably fast"""
        query = RAGQuery(
            query_text="butter sauce emulsion",
            strategy=RetrievalStrategy.HYBRID,
            max_results=10
        )
        
        results = rag_engine.retrieve(query)
        
        # Should be under 100ms for in-memory search
        assert results.retrieval_time_ms < 100
    
    def test_large_result_set(self, rag_engine):
        """Test handling large result sets"""
        query = RAGQuery(
            query_text="cooking",
            strategy=RetrievalStrategy.SEMANTIC,
            max_results=50,
            min_relevance=0.0
        )
        
        results = rag_engine.retrieve(query)
        assert len(results.documents) <= 50
    
    def test_relevance_filtering(self, rag_engine):
        """Test relevance threshold filtering"""
        query = RAGQuery(
            query_text="test",
            strategy=RetrievalStrategy.SEMANTIC,
            max_results=100,
            min_relevance=0.8  # High threshold
        )
        
        results = rag_engine.retrieve(query)
        
        # All results should meet threshold
        for doc in results.documents:
            assert doc.relevance_score >= 0.8


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, '-v'])
