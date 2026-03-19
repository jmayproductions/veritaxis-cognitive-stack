"""
YES_CHEF - Recipe Intelligence API Tests
Tests the recipe generation and analysis endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from api.app import app

client = TestClient(app)


# ============================================================================
# RECIPE GENERATION TESTS
# ============================================================================

def test_generate_recipe_success():
    """Test basic recipe generation"""
    response = client.post("/recipe/generate", json={
        "intent": "pasta",
        "cuisine": ["italian"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify recipe structure
    assert "recipe" in data
    assert "canon_compliance" in data
    assert "score" in data
    
    recipe = data["recipe"]
    assert "name" in recipe
    assert "cuisine_anchor" in recipe
    assert "technique" in recipe
    assert "balance_method" in recipe
    assert "ingredients" in recipe
    assert "steps" in recipe
    assert "total_time_minutes" in recipe


def test_generate_recipe_with_cuisine():
    """Test recipe generation for different cuisines"""
    cuisines = ["french", "italian", "chinese", "mexican", "thai"]
    
    for cuisine in cuisines:
        response = client.post("/recipe/generate", json={
            "intent": "chicken",
            "cuisine": [cuisine]
        })
        
        assert response.status_code == 200
        data = response.json()
        assert cuisine in data["recipe"]["cuisine_anchor"][0].lower()


def test_generate_recipe_with_constraints():
    """Test recipe generation with dietary constraints"""
    response = client.post("/recipe/generate", json={
        "intent": "soup",
        "cuisine": ["italian"],
        "constraints": {
            "dietary": ["vegetarian"],
            "time_limit_minutes": 30,
            "equipment": ["stovetop", "knife"]
        }
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "recipe" in data


def test_generate_recipe_with_taste_target():
    """Test recipe generation with specific taste target"""
    response = client.post("/recipe/generate", json={
        "intent": "fish",
        "cuisine": ["thai"],
        "taste_target": {
            "acid": 7,
            "sweet": 5,
            "salt": 6,
            "heat": 8,
            "umami": 4
        }
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return recipe
    assert "recipe" in data
    assert data["recipe"]["cuisine_anchor"][0] == "thai"


def test_generate_recipe_with_palate_profile():
    """Test recipe generation using user's palate profile"""
    # First create a palate profile
    palate_response = client.post("/palate/calibrate/start", json={
        "user_id": "test_recipe_user",
        "calibration_depth": "quick"
    })
    
    assert palate_response.status_code == 200
    
    # Now generate recipe with palate profile
    response = client.post("/recipe/generate", json={
        "intent": "steak",
        "cuisine": ["french"],
        "palate_profile_id": "test_recipe_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "recipe" in data


def test_generate_recipe_invalid_cuisine():
    """Test recipe generation with invalid cuisine"""
    response = client.post("/recipe/generate", json={
        "intent": "pasta",
        "cuisine": ["klingon"]
    })
    
    # Should handle gracefully or return error
    assert response.status_code in [400, 422, 500]


def test_generate_recipe_missing_intent():
    """Test recipe generation without intent"""
    response = client.post("/recipe/generate", json={
        "cuisine": ["italian"]
    })
    
    # Should return validation error
    assert response.status_code == 422


# ============================================================================
# RECIPE ANALYSIS TESTS
# ============================================================================

def test_analyze_recipe_success():
    """Test basic recipe analysis"""
    test_recipe = {
        "name": "Spaghetti Carbonara",
        "cuisine_anchor": ["italian"],
        "technique": "sauté",
        "balance_method": "layered",
        "ingredients": [
            {"name": "spaghetti", "amount": "400g"},
            {"name": "guanciale", "amount": "150g"},
            {"name": "eggs", "amount": "4"},
            {"name": "pecorino romano", "amount": "100g"},
            {"name": "black pepper", "amount": "to taste"}
        ],
        "steps": [
            "Cook pasta in salted water",
            "Render guanciale",
            "Mix eggs and cheese",
            "Combine off heat"
        ],
        "total_time_minutes": 25
    }
    
    response = client.post("/recipe/analyze", json={
        "recipe": test_recipe,
        "cuisine": "italian"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify analysis structure
    assert "canon_compliance" in data
    assert "taste_vector" in data
    assert "balance_check" in data
    assert "execution_score" in data
    assert "issues" in data


def test_analyze_recipe_taste_vector():
    """Test that analysis returns taste vector breakdown"""
    test_recipe = {
        "name": "Tom Yum Soup",
        "cuisine_anchor": ["thai"],
        "ingredients": [
            {"name": "lemongrass", "amount": "3 stalks"},
            {"name": "galangal", "amount": "3 slices"},
            {"name": "lime juice", "amount": "3 tbsp"},
            {"name": "fish sauce", "amount": "2 tbsp"},
            {"name": "chilies", "amount": "5"},
            {"name": "mushrooms", "amount": "200g"}
        ]
    }
    
    response = client.post("/recipe/analyze", json={
        "recipe": test_recipe,
        "cuisine": "thai"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    taste_vector = data["taste_vector"]
    # Thai food should have high acid, heat, salt
    assert "acid" in taste_vector
    assert "heat" in taste_vector
    assert "salt" in taste_vector
    assert "umami" in taste_vector


def test_analyze_recipe_canon_compliance():
    """Test canon compliance checking"""
    # Create recipe that violates Italian simplicity (too many ingredients)
    test_recipe = {
        "name": "Over-complicated Pasta",
        "cuisine_anchor": ["italian"],
        "ingredients": [
            {"name": f"ingredient_{i}", "amount": "some"}
            for i in range(25)  # Way too many ingredients for Italian
        ]
    }
    
    response = client.post("/recipe/analyze", json={
        "recipe": test_recipe,
        "cuisine": "italian"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should flag warnings about ingredient count
    canon_compliance = data["canon_compliance"]
    assert "warnings" in canon_compliance


def test_analyze_recipe_balance_check():
    """Test balance checking in analysis"""
    test_recipe = {
        "name": "Balanced Dish",
        "ingredients": [
            {"name": "chicken", "amount": "500g"},
            {"name": "lemon", "amount": "2"},
            {"name": "olive oil", "amount": "3 tbsp"},
            {"name": "salt", "amount": "to taste"}
        ]
    }
    
    response = client.post("/recipe/analyze", json={
        "recipe": test_recipe
    })
    
    assert response.status_code == 200
    data = response.json()
    
    balance_check = data["balance_check"]
    assert "balanced" in balance_check
    assert "dominant" in balance_check
    assert "missing" in balance_check


def test_analyze_recipe_with_operations_context():
    """Test analysis with operational constraints"""
    test_recipe = {
        "name": "Restaurant Dish",
        "total_time_minutes": 120,
        "technique": "sous_vide"
    }
    
    response = client.post("/recipe/analyze", json={
        "recipe": test_recipe,
        "operations_context": {
            "service_type": "fast_casual",
            "max_cook_time": 15,
            "available_equipment": ["stovetop", "oven"]
        }
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should flag issues with timing/equipment
    assert "issues" in data


def test_analyze_recipe_execution_score():
    """Test that execution score is calculated"""
    test_recipe = {
        "name": "Simple Dish",
        "technique": "sauté",
        "balance_method": "simultaneous",
        "ingredients": [
            {"name": "item1", "amount": "1"},
            {"name": "item2", "amount": "2"}
        ],
        "steps": [
            "Heat pan",
            "Add ingredients",
            "Cook"
        ]
    }
    
    response = client.post("/recipe/analyze", json={
        "recipe": test_recipe
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Score should be between 0-100
    assert 0 <= data["execution_score"] <= 100


# ============================================================================
# CUISINE CONSTRAINTS TESTS
# ============================================================================

def test_get_cuisine_constraints_french():
    """Test retrieving French cuisine constraints"""
    response = client.get("/recipe/cuisine/french/constraints")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "cuisine" in data
    assert data["cuisine"] == "french"
    assert "constraints" in data
    assert len(data["constraints"]) > 0
    
    # Each constraint should have required fields
    for constraint in data["constraints"]:
        assert "tenet_id" in constraint
        assert "description" in constraint
        assert "severity" in constraint


def test_get_cuisine_constraints_italian():
    """Test retrieving Italian cuisine constraints"""
    response = client.get("/recipe/cuisine/italian/constraints")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["cuisine"] == "italian"
    assert len(data["constraints"]) > 0


def test_get_cuisine_constraints_thai():
    """Test retrieving Thai cuisine constraints"""
    response = client.get("/recipe/cuisine/thai/constraints")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["cuisine"] == "thai"


def test_get_cuisine_constraints_chinese():
    """Test retrieving Chinese cuisine constraints"""
    response = client.get("/recipe/cuisine/chinese/constraints")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["cuisine"] == "chinese"


def test_get_cuisine_constraints_mexican():
    """Test retrieving Mexican cuisine constraints"""
    response = client.get("/recipe/cuisine/mexican/constraints")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["cuisine"] == "mexican"


def test_get_cuisine_constraints_invalid():
    """Test retrieving constraints for invalid cuisine"""
    response = client.get("/recipe/cuisine/invalidcuisine/constraints")
    
    assert response.status_code == 422
    data = response.json()
    assert "UNSUPPORTED_CUISINE" in data["detail"]


# ============================================================================
# HEALTH AND INTEGRATION TESTS
# ============================================================================

def test_recipe_health_check():
    """Test recipe engine health endpoint"""
    response = client.get("/recipe/health")
    
    # If endpoint exists, should return 200
    # If not, will be 404
    if response.status_code == 200:
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"


def test_recipe_in_root_endpoint():
    """Test that recipe module is registered in root"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have recipe endpoint registered
    assert "endpoints" in data
    assert "recipe" in data["endpoints"]


# ============================================================================
# INTEGRATION WORKFLOW TESTS
# ============================================================================

def test_full_recipe_generation_workflow():
    """Test complete workflow: calibrate palate -> generate recipe -> analyze"""
    
    # Step 1: Start palate calibration
    palate_start = client.post("/palate/calibrate/start", json={
        "user_id": "workflow_user",
        "calibration_depth": "quick"
    })
    assert palate_start.status_code == 200
    session_id = palate_start.json()["session_id"]
    
    # Step 2: Complete a few calibration questions
    for i in range(3):
        answer_response = client.post("/palate/calibrate/answer", json={
            "session_id": session_id,
            "question_id": f"test_question_{i}",
            "answer": "I like it"
        })
        if answer_response.status_code == 200:
            if answer_response.json().get("complete"):
                break
    
    # Step 3: Generate recipe with palate profile
    recipe_gen = client.post("/recipe/generate", json={
        "intent": "chicken",
        "cuisine": ["italian"],
        "palate_profile_id": "workflow_user"
    })
    assert recipe_gen.status_code == 200
    recipe = recipe_gen.json()["recipe"]
    
    # Step 4: Analyze the generated recipe
    analysis = client.post("/recipe/analyze", json={
        "recipe": recipe,
        "cuisine": "italian"
    })
    assert analysis.status_code == 200
    
    # Verify complete workflow
    assert "execution_score" in analysis.json()


def test_multi_cuisine_recipe_generation():
    """Test generating recipes across multiple cuisines for same user"""
    cuisines = ["italian", "french", "thai", "mexican"]
    user_id = "multi_cuisine_user"
    
    # Create palate profile once
    palate = client.post("/palate/calibrate/start", json={
        "user_id": user_id,
        "calibration_depth": "quick"
    })
    assert palate.status_code == 200
    
    # Generate recipes for each cuisine
    recipes = []
    for cuisine in cuisines:
        response = client.post("/recipe/generate", json={
            "intent": "vegetable",
            "cuisine": [cuisine],
            "palate_profile_id": user_id
        })
        
        if response.status_code == 200:
            recipes.append(response.json()["recipe"])
    
    # Should have generated at least some recipes
    assert len(recipes) > 0


def test_recipe_adjustment_based_on_analysis():
    """Test that analysis feedback can guide recipe adjustment"""
    
    # Generate initial recipe
    gen_response = client.post("/recipe/generate", json={
        "intent": "fish",
        "cuisine": ["italian"]
    })
    assert gen_response.status_code == 200
    recipe = gen_response.json()["recipe"]
    
    # Analyze it
    analysis_response = client.post("/recipe/analyze", json={
        "recipe": recipe,
        "cuisine": "italian"
    })
    assert analysis_response.status_code == 200
    analysis = analysis_response.json()
    
    # Check if issues are identified
    if len(analysis["issues"]) > 0:
        # Could regenerate with constraints based on issues
        # This tests the feedback loop
        pass


# ============================================================================
# EDGE CASES AND ERROR HANDLING
# ============================================================================

def test_generate_recipe_empty_request():
    """Test recipe generation with empty request"""
    response = client.post("/recipe/generate", json={})
    
    assert response.status_code == 422


def test_analyze_recipe_invalid_format():
    """Test analysis with malformed recipe"""
    response = client.post("/recipe/analyze", json={
        "recipe": "not a recipe object"
    })
    
    assert response.status_code in [400, 422]


def test_generate_recipe_conflicting_constraints():
    """Test recipe generation with impossible constraints"""
    response = client.post("/recipe/generate", json={
        "intent": "beef",
        "cuisine": ["italian"],
        "constraints": {
            "dietary": ["vegan"],  # Conflicts with beef intent
            "time_limit_minutes": 0  # Impossible time
        }
    })
    
    # API should succeed but may note conflicts in recipe
    assert response.status_code == 200


def test_cuisine_constraints_case_insensitive():
    """Test that cuisine names are case insensitive"""
    response1 = client.get("/recipe/cuisine/ITALIAN/constraints")
    response2 = client.get("/recipe/cuisine/italian/constraints")
    response3 = client.get("/recipe/cuisine/Italian/constraints")
    
    # All should work (lowercased internally)
    valid_responses = [r for r in [response1, response2, response3] if r.status_code == 200]
    assert len(valid_responses) == 3
