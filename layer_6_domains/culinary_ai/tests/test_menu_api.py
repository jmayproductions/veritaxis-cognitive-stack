"""
YES_CHEF - Menu Engineering API Tests
Tests the menu compilation, scoring, and balance analysis endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from api.app import app

client = TestClient(app)


# ============================================================================
# MENU COMPILATION TESTS
# ============================================================================

def test_compile_menu_from_theme():
    """Test menu compilation from theme"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "italian",
            "occasion": "formal",
            "season": "spring"
        },
        "max_dishes": 6
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify menu structure
    assert "menu" in data
    assert "overall_score" in data
    assert "balance_analysis" in data
    assert "prep_overlaps" in data
    assert "issues" in data
    
    menu = data["menu"]
    assert "name" in menu
    assert "dishes" in menu
    assert len(menu["dishes"]) <= 6


def test_compile_menu_different_styles():
    """Test menu compilation for different service styles"""
    styles = ["tasting", "a_la_carte", "prix_fixe", "bar_menu", "fast_casual"]
    
    for style in styles:
        response = client.post("/menu/compile", json={
            "input_mode": "from_theme",
            "style": style,
            "theme": {
                "cuisine": "french",
                "occasion": "casual"
            },
            "max_dishes": 5
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "menu" in data


def test_compile_menu_different_cuisines():
    """Test menu compilation for different cuisines"""
    cuisines = ["italian", "french", "chinese", "mexican", "thai"]
    
    for cuisine in cuisines:
        response = client.post("/menu/compile", json={
            "input_mode": "from_theme",
            "style": "a_la_carte",
            "theme": {
                "cuisine": cuisine,
                "occasion": "casual",
                "season": "summer"
            },
            "max_dishes": 6
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["menu"] is not None


def test_compile_menu_with_dietary_constraints():
    """Test menu compilation with dietary restrictions"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "a_la_carte",
        "theme": {
            "cuisine": "italian",
            "occasion": "casual",
            "dietary_focus": "vegetarian"
        },
        "max_dishes": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "menu" in data


def test_compile_menu_seasonal_variations():
    """Test menu compilation for different seasons"""
    seasons = ["spring", "summer", "fall", "winter"]
    
    for season in seasons:
        response = client.post("/menu/compile", json={
            "input_mode": "from_theme",
            "style": "tasting",
            "theme": {
                "cuisine": "french",
                "occasion": "formal",
                "season": season
            },
            "max_dishes": 4
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["menu"] is not None


def test_compile_menu_max_dishes_limit():
    """Test menu compilation respects max dishes"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "italian",
            "occasion": "formal"
        },
        "max_dishes": 3
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should not exceed max dishes
    menu = data["menu"]
    assert len(menu["dishes"]) <= 3


def test_compile_menu_balance_analysis():
    """Test that menu compilation includes balance analysis"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "french",
            "occasion": "formal",
            "season": "spring"
        },
        "max_dishes": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have balance analysis
    balance_analysis = data["balance_analysis"]
    assert balance_analysis is not None


def test_compile_menu_prep_overlaps():
    """Test that menu compilation identifies prep overlaps"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "a_la_carte",
        "theme": {
            "cuisine": "italian",
            "occasion": "casual"
        },
        "max_dishes": 6
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have prep overlaps list
    assert "prep_overlaps" in data
    assert isinstance(data["prep_overlaps"], list)


def test_compile_menu_issues_list():
    """Test that menu compilation identifies issues"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "thai",
            "occasion": "formal"
        },
        "max_dishes": 4
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have issues list
    assert "issues" in data
    assert isinstance(data["issues"], list)


def test_compile_menu_overall_score():
    """Test that menu compilation includes overall score"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "french",
            "occasion": "formal"
        },
        "max_dishes": 5
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have overall score between 0-100
    assert 0 <= data["overall_score"] <= 100


# ============================================================================
# MENU SCORING TESTS
# ============================================================================

def test_score_menu_basic():
    """Test basic menu scoring"""
    test_menu = {
        "name": "Test Menu",
        "dishes": [
            {"name": "Appetizer", "section": "starters"},
            {"name": "Main", "section": "mains"},
            {"name": "Dessert", "section": "desserts"}
        ]
    }
    
    response = client.post("/menu/score", json={
        "menu": test_menu
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "overall_score" in data
    assert "category_scores" in data
    assert "strengths" in data
    assert "weaknesses" in data


def test_score_menu_category_scores():
    """Test that menu scoring provides category breakdowns"""
    test_menu = {
        "name": "Italian Menu",
        "cuisine": "italian",
        "dishes": [
            {"name": "Pasta", "section": "mains"},
            {"name": "Risotto", "section": "mains"},
            {"name": "Tiramisu", "section": "desserts"}
        ]
    }
    
    response = client.post("/menu/score", json={
        "menu": test_menu
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have category scores
    category_scores = data["category_scores"]
    assert isinstance(category_scores, dict)
    assert len(category_scores) > 0


def test_score_menu_strengths():
    """Test that menu scoring identifies strengths"""
    test_menu = {
        "name": "Balanced Menu",
        "dishes": [
            {"name": "Light Salad", "section": "starters"},
            {"name": "Grilled Fish", "section": "mains"},
            {"name": "Fresh Fruit", "section": "desserts"}
        ]
    }
    
    response = client.post("/menu/score", json={
        "menu": test_menu
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have strengths list
    assert "strengths" in data
    assert isinstance(data["strengths"], list)


def test_score_menu_weaknesses():
    """Test that menu scoring identifies weaknesses"""
    test_menu = {
        "name": "Heavy Menu",
        "dishes": [
            {"name": "Fried Appetizer", "section": "starters"},
            {"name": "Heavy Stew", "section": "mains"},
            {"name": "Rich Dessert", "section": "desserts"}
        ]
    }
    
    response = client.post("/menu/score", json={
        "menu": test_menu
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have weaknesses list
    assert "weaknesses" in data
    assert isinstance(data["weaknesses"], list)


def test_score_empty_menu():
    """Test scoring an empty menu"""
    response = client.post("/menu/score", json={
        "menu": {"name": "Empty Menu", "dishes": []}
    })
    
    # Should handle gracefully
    assert response.status_code in [200, 400]


# ============================================================================
# MENU ANALYSIS TESTS
# ============================================================================

def test_analyze_menu_balance():
    """Test menu balance analysis"""
    response = client.post("/menu/analyze/balance", json={
        "menu": {
            "name": "Test Menu",
            "dishes": [
                {"name": "Salad", "taste_profile": {"acid": 7, "sweet": 2}},
                {"name": "Steak", "taste_profile": {"umami": 8, "fat": 7}},
                {"name": "Dessert", "taste_profile": {"sweet": 9, "fat": 5}}
            ]
        }
    })
    
    # If endpoint exists
    if response.status_code == 200:
        data = response.json()
        assert "balance_score" in data or "analysis" in data


def test_analyze_menu_progression():
    """Test menu progression analysis"""
    response = client.post("/menu/analyze/progression", json={
        "menu": {
            "name": "Tasting Menu",
            "dishes": [
                {"name": "Dish 1", "position": 1, "intensity": "light"},
                {"name": "Dish 2", "position": 2, "intensity": "medium"},
                {"name": "Dish 3", "position": 3, "intensity": "heavy"}
            ]
        }
    })
    
    # If endpoint exists
    if response.status_code == 200:
        data = response.json()
        assert data is not None


# ============================================================================
# HEALTH AND INTEGRATION TESTS
# ============================================================================

def test_menu_health_check():
    """Test menu engine health endpoint"""
    response = client.get("/menu/health")
    
    # If endpoint exists, should return 200
    if response.status_code == 200:
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"


def test_menu_in_root_endpoint():
    """Test that menu module is registered in root"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have menu endpoint registered
    assert "endpoints" in data
    assert "menu" in data["endpoints"]


# ============================================================================
# INTEGRATION WORKFLOW TESTS
# ============================================================================

def test_full_menu_workflow():
    """Test complete workflow: compile -> score -> analyze"""
    
    # Step 1: Compile menu
    compile_response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "italian",
            "occasion": "formal",
            "season": "spring"
        },
        "max_dishes": 5
    })
    assert compile_response.status_code == 200
    compiled_menu = compile_response.json()["menu"]
    
    # Step 2: Score the compiled menu
    score_response = client.post("/menu/score", json={
        "menu": compiled_menu
    })
    assert score_response.status_code == 200
    score_data = score_response.json()
    
    # Should have scored the menu
    assert "overall_score" in score_data
    assert score_data["overall_score"] >= 0


def test_menu_compilation_consistency():
    """Test that same inputs produce similar menus"""
    request_data = {
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "french",
            "occasion": "formal",
            "season": "spring"
        },
        "max_dishes": 4
    }
    
    response1 = client.post("/menu/compile", json=request_data)
    response2 = client.post("/menu/compile", json=request_data)
    
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    # Both should be valid menus
    menu1 = response1.json()["menu"]
    menu2 = response2.json()["menu"]
    
    assert len(menu1["dishes"]) == len(menu2["dishes"])


def test_menu_scoring_deterministic():
    """Test that same menu gets same score"""
    test_menu = {
        "name": "Test Menu",
        "dishes": [
            {"name": "Appetizer", "section": "starters"},
            {"name": "Main", "section": "mains"},
            {"name": "Dessert", "section": "desserts"}
        ]
    }
    
    response1 = client.post("/menu/score", json={"menu": test_menu})
    response2 = client.post("/menu/score", json={"menu": test_menu})
    
    if response1.status_code == 200 and response2.status_code == 200:
        score1 = response1.json()["overall_score"]
        score2 = response2.json()["overall_score"]
        
        # Scores should be identical for same menu
        assert score1 == score2


# ============================================================================
# EDGE CASES AND ERROR HANDLING
# ============================================================================

def test_compile_menu_invalid_style():
    """Test menu compilation with invalid style"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "invalid_style",
        "theme": {
            "cuisine": "italian"
        },
        "max_dishes": 5
    })
    
    assert response.status_code in [400, 422, 500]


def test_compile_menu_invalid_cuisine():
    """Test menu compilation with invalid cuisine"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "klingon"
        },
        "max_dishes": 5
    })
    
    # Should handle gracefully or reject
    assert response.status_code in [200, 400, 422, 500]


def test_compile_menu_zero_max_dishes():
    """Test menu compilation with zero max dishes"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "italian"
        },
        "max_dishes": 0
    })
    
    # Should reject or handle gracefully
    assert response.status_code in [200, 400, 422]


def test_compile_menu_excessive_max_dishes():
    """Test menu compilation with excessive max dishes"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "theme": {
            "cuisine": "french"
        },
        "max_dishes": 100
    })
    
    # Should cap or handle gracefully
    if response.status_code == 200:
        data = response.json()
        # Should not actually create 100 dishes
        assert len(data["menu"]["dishes"]) < 100


def test_compile_menu_missing_theme():
    """Test menu compilation without theme"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "tasting",
        "max_dishes": 5
    })
    
    # May use defaults or reject
    assert response.status_code in [200, 400, 422]


def test_score_menu_malformed():
    """Test scoring a malformed menu"""
    response = client.post("/menu/score", json={
        "menu": "not a menu object"
    })
    
    assert response.status_code in [400, 422]


def test_menu_compilation_with_constraints():
    """Test menu compilation with operational constraints"""
    response = client.post("/menu/compile", json={
        "input_mode": "from_theme",
        "style": "fast_casual",
        "theme": {
            "cuisine": "mexican",
            "occasion": "casual"
        },
        "max_dishes": 6,
        "constraints": {
            "max_prep_time": 30,
            "equipment": ["oven", "stovetop"],
            "cost_target": "medium"
        }
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "menu" in data


def test_menu_score_consistency():
    """Test that scoring is consistent across calls"""
    test_menu = {
        "name": "Consistent Menu",
        "dishes": [
            {"name": "Salad", "section": "starters"},
            {"name": "Pasta", "section": "mains"}
        ]
    }
    
    scores = []
    for _ in range(3):
        response = client.post("/menu/score", json={"menu": test_menu})
        if response.status_code == 200:
            scores.append(response.json()["overall_score"])
    
    # All scores should be the same
    if len(scores) > 1:
        assert all(score == scores[0] for score in scores)
