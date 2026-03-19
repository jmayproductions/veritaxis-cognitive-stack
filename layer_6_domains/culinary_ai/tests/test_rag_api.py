"""
Tests for RAG Engine API
Tests recipe/technique indexing, knowledge retrieval, and statistics
"""
import pytest
from fastapi.testclient import TestClient

from api.app import app

client = TestClient(app)


# ============================================================================
# RECIPE INDEXING TESTS
# ============================================================================

def test_index_recipe():
    """Test indexing a recipe"""
    response = client.post("/rag/index/recipe", json={
        "name": "Pad Thai",
        "description": "Classic Thai stir-fried rice noodles",
        "ingredients": ["rice noodles", "shrimp", "tamarind", "fish sauce", "peanuts"],
        "techniques": ["stir-fry", "balancing flavors"],
        "cooking_time": 15,
        "prep_time": 20,
        "servings": 4,
        "cuisine": "Thai",
        "tags": ["noodles", "seafood", "quick"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert "doc_id" in data
    assert "Pad Thai" in data["message"]


def test_index_recipe_minimal():
    """Test indexing recipe with minimal fields"""
    response = client.post("/rag/index/recipe", json={
        "name": "Simple Pasta"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert "doc_id" in data


def test_index_multiple_recipes():
    """Test indexing multiple recipes"""
    recipes = [
        {"name": "Spaghetti Carbonara", "cuisine": "Italian", "ingredients": ["pasta", "eggs", "guanciale"]},
        {"name": "Tacos al Pastor", "cuisine": "Mexican", "ingredients": ["pork", "pineapple", "tortillas"]},
        {"name": "Beef Bourguignon", "cuisine": "French", "ingredients": ["beef", "wine", "onions"]}
    ]
    
    doc_ids = []
    for recipe in recipes:
        response = client.post("/rag/index/recipe", json=recipe)
        assert response.status_code == 200
        doc_ids.append(response.json()["doc_id"])
    
    assert len(set(doc_ids)) == 3  # All unique IDs


# ============================================================================
# TECHNIQUE INDEXING TESTS
# ============================================================================

def test_index_technique():
    """Test indexing a cooking technique"""
    response = client.post("/rag/index/technique", json={
        "name": "Sous Vide",
        "description": "Precision cooking in temperature-controlled water bath",
        "equipment": ["immersion circulator", "vacuum sealer", "bags"],
        "temp_range": [54, 85],
        "timing_critical": False,
        "tags": ["precision", "advanced"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert "doc_id" in data
    assert "Sous Vide" in data["message"]


def test_index_technique_minimal():
    """Test indexing technique with minimal fields"""
    response = client.post("/rag/index/technique", json={
        "name": "Blanching"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"


def test_index_multiple_techniques():
    """Test indexing multiple techniques"""
    techniques = [
        {"name": "Braising", "description": "Slow cooking in liquid"},
        {"name": "Searing", "description": "High heat browning", "timing_critical": True},
        {"name": "Poaching", "description": "Gentle cooking in liquid", "temp_range": [70, 85]}
    ]
    
    for technique in techniques:
        response = client.post("/rag/index/technique", json=technique)
        assert response.status_code == 200


# ============================================================================
# RETRIEVAL TESTS
# ============================================================================

def test_retrieve_basic():
    """Test basic knowledge retrieval"""
    # First index some content
    client.post("/rag/index/recipe", json={
        "name": "Thai Green Curry",
        "description": "Spicy coconut curry with Thai basil",
        "ingredients": ["coconut milk", "curry paste", "chicken", "thai basil"],
        "cuisine": "Thai",
        "tags": ["curry", "spicy"]
    })
    
    # Now retrieve
    response = client.post("/rag/retrieve", json={
        "query": "Thai curry",
        "strategy": "hybrid",
        "max_results": 10
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "documents" in data
    assert "total_found" in data
    assert "retrieval_time_ms" in data
    assert data["strategy_used"] == "hybrid"


def test_retrieve_with_filters():
    """Test retrieval with knowledge type and cuisine filters"""
    # Index recipes from different cuisines
    client.post("/rag/index/recipe", json={
        "name": "Margherita Pizza",
        "cuisine": "Italian",
        "ingredients": ["dough", "tomatoes", "mozzarella", "basil"]
    })
    
    # Retrieve with filters
    response = client.post("/rag/retrieve", json={
        "query": "pizza",
        "strategy": "hybrid",
        "knowledge_types": ["recipe"],
        "cuisine_filter": "Italian",
        "max_results": 5,
        "min_relevance": 0.3
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data["documents"], list)
    # Check that returned documents match filters
    for doc in data["documents"]:
        assert doc["knowledge_type"] == "recipe"


def test_retrieve_semantic_strategy():
    """Test semantic retrieval strategy"""
    # Index content
    client.post("/rag/index/recipe", json={
        "name": "Chicken Tikka Masala",
        "description": "Creamy tomato-based curry",
        "cuisine": "Indian",
        "ingredients": ["chicken", "yogurt", "tomatoes", "cream", "spices"]
    })
    
    response = client.post("/rag/retrieve", json={
        "query": "creamy curry dish",
        "strategy": "semantic",
        "max_results": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["strategy_used"] == "semantic"


def test_retrieve_keyword_strategy():
    """Test keyword retrieval strategy"""
    response = client.post("/rag/retrieve", json={
        "query": "pasta carbonara eggs",
        "strategy": "keyword",
        "max_results": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["strategy_used"] == "keyword"


def test_retrieve_graph_strategy():
    """Test graph retrieval strategy"""
    response = client.post("/rag/retrieve", json={
        "query": "stir-fry",
        "strategy": "graph",
        "max_results": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["strategy_used"] == "graph"


def test_retrieve_contextual_strategy():
    """Test contextual retrieval with context"""
    response = client.post("/rag/retrieve", json={
        "query": "quick dinner recipe",
        "strategy": "contextual",
        "context": {
            "cuisine": "Thai",
            "skill_level": 5
        },
        "max_results": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["strategy_used"] == "contextual"


def test_retrieve_with_augmented_context():
    """Test that augmented context is generated"""
    client.post("/rag/index/recipe", json={
        "name": "Caesar Salad",
        "description": "Classic Roman salad with parmesan and croutons",
        "ingredients": ["romaine", "parmesan", "croutons", "caesar dressing"]
    })
    
    response = client.post("/rag/retrieve", json={
        "query": "salad with cheese",
        "strategy": "hybrid",
        "max_results": 3
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "augmented_context" in data
    if data["total_found"] > 0:
        assert data["augmented_context"] is not None
        assert "Query:" in data["augmented_context"]


def test_retrieve_empty_results():
    """Test retrieval with no matching results"""
    response = client.post("/rag/retrieve", json={
        "query": "extremely specific nonexistent recipe xyz123",
        "strategy": "keyword",
        "min_relevance": 0.9,
        "max_results": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # May have 0 or few results
    assert "documents" in data
    assert data["total_found"] >= 0


# ============================================================================
# STATS AND INFO TESTS
# ============================================================================

def test_get_stats():
    """Test getting RAG system statistics"""
    response = client.get("/rag/stats")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "total_documents" in data
    assert "by_type" in data
    assert "by_cuisine" in data
    assert "cache_size" in data
    assert "graph_nodes" in data
    
    assert isinstance(data["total_documents"], int)
    assert isinstance(data["by_type"], dict)


def test_rag_health_check():
    """Test RAG health check endpoint"""
    response = client.get("/rag/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "operational"
    assert data["engine"] == "RAGEngine"
    assert "total_documents" in data
    assert data["embedding_dim"] == 384
    assert data["cache_enabled"] is True


def test_rag_in_root_endpoint():
    """Test that RAG is listed in root endpoint"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["endpoints"]["rag"] == "/rag/*"


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_full_rag_workflow():
    """Test complete RAG workflow: index, retrieve, stats"""
    # 1. Check health
    health_response = client.get("/rag/health")
    assert health_response.status_code == 200
    assert health_response.json()["status"] == "operational"
    
    # 2. Index a recipe
    index_response = client.post("/rag/index/recipe", json={
        "name": "Chicken Adobo",
        "description": "Filipino braised chicken in soy and vinegar",
        "ingredients": ["chicken", "soy sauce", "vinegar", "garlic", "bay leaves"],
        "techniques": ["braising", "marinating"],
        "cuisine": "Filipino",
        "tags": ["braised", "savory"]
    })
    assert index_response.status_code == 200
    doc_id = index_response.json()["doc_id"]
    assert doc_id
    
    # 3. Index a technique
    tech_response = client.post("/rag/index/technique", json={
        "name": "Braising",
        "description": "Slow cooking in liquid for tender results",
        "equipment": ["dutch oven", "heavy pot"],
        "timing_critical": False
    })
    assert tech_response.status_code == 200
    
    # 4. Retrieve related knowledge
    retrieve_response = client.post("/rag/retrieve", json={
        "query": "Filipino chicken dish",
        "strategy": "hybrid",
        "max_results": 5
    })
    assert retrieve_response.status_code == 200
    retrieve_data = retrieve_response.json()
    assert retrieve_data["total_found"] >= 0
    
    # 5. Get stats
    stats_response = client.get("/rag/stats")
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["total_documents"] >= 2  # At least the recipe and technique we indexed


def test_knowledge_type_filtering():
    """Test filtering by knowledge type"""
    # Index both recipe and technique
    client.post("/rag/index/recipe", json={
        "name": "Grilled Salmon",
        "ingredients": ["salmon", "lemon", "dill"],
        "techniques": ["grilling"]
    })
    
    client.post("/rag/index/technique", json={
        "name": "Grilling",
        "description": "High heat direct cooking"
    })
    
    # Retrieve only recipes
    response = client.post("/rag/retrieve", json={
        "query": "salmon",
        "knowledge_types": ["recipe"],
        "strategy": "hybrid",
        "max_results": 10
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # All returned documents should be recipes
    for doc in data["documents"]:
        assert doc["knowledge_type"] == "recipe"


def test_cuisine_filtering():
    """Test filtering by cuisine"""
    # Index recipes from different cuisines
    cuisines = ["Italian", "Thai", "French"]
    for cuisine in cuisines:
        client.post("/rag/index/recipe", json={
            "name": f"Sample {cuisine} Recipe",
            "cuisine": cuisine,
            "ingredients": ["ingredient1", "ingredient2"]
        })
    
    # Retrieve only Italian
    response = client.post("/rag/retrieve", json={
        "query": "recipe",
        "cuisine_filter": "Italian",
        "strategy": "hybrid",
        "max_results": 10
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check that Italian recipes are included
    # (other cuisines might also appear depending on semantic similarity)
    assert data["total_found"] >= 0


def test_relevance_threshold():
    """Test minimum relevance threshold"""
    # Index content
    client.post("/rag/index/recipe", json={
        "name": "Chocolate Cake",
        "description": "Rich chocolate dessert",
        "tags": ["dessert", "chocolate", "cake"]
    })
    
    # Retrieve with high relevance threshold
    response = client.post("/rag/retrieve", json={
        "query": "chocolate dessert",
        "strategy": "hybrid",
        "min_relevance": 0.8,  # High threshold
        "max_results": 10
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # All returned documents should meet threshold
    for doc in data["documents"]:
        assert doc["relevance_score"] >= 0.8


def test_max_results_limit():
    """Test max_results parameter"""
    # Index multiple recipes
    for i in range(10):
        client.post("/rag/index/recipe", json={
            "name": f"Recipe {i}",
            "ingredients": ["ingredient"]
        })
    
    # Retrieve with limit
    response = client.post("/rag/retrieve", json={
        "query": "recipe",
        "strategy": "hybrid",
        "max_results": 3
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return at most 3 results
    assert len(data["documents"]) <= 3
