"""
Tests for Education Mode API
Tests learner creation, technique assessment, learning paths, and mastery tracking
"""
import pytest
from fastapi.testclient import TestClient

from api.app import app

client = TestClient(app)


# ============================================================================
# LEARNER CREATION TESTS
# ============================================================================

def test_create_learner():
    """Test creating a new learner"""
    response = client.post("/education/learner/create", json={
        "name": "Alice",
        "starting_level": "beginner"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["name"] == "Alice"
    assert data["current_level"] == "beginner"
    assert data["sessions_logged"] == 0
    assert isinstance(data["technique_mastery"], dict)


def test_create_intermediate_learner():
    """Test creating learner at intermediate level"""
    response = client.post("/education/learner/create", json={
        "name": "Bob",
        "starting_level": "intermediate"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["name"] == "Bob"
    assert data["current_level"] == "intermediate"


def test_get_learner():
    """Test retrieving learner profile"""
    # Create learner first
    client.post("/education/learner/create", json={
        "name": "Charlie",
        "starting_level": "beginner"
    })
    
    # Retrieve profile
    response = client.get("/education/learner/Charlie")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["name"] == "Charlie"
    assert data["current_level"] == "beginner"


def test_get_nonexistent_learner():
    """Test retrieving non-existent learner"""
    response = client.get("/education/learner/NonExistent")
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# ============================================================================
# TECHNIQUE ASSESSMENT TESTS
# ============================================================================

def test_assess_technique_success():
    """Test successful technique assessment"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Diana",
        "starting_level": "beginner"
    })
    
    # Assess technique
    response = client.post("/education/assess", json={
        "learner_name": "Diana",
        "technique_name": "knife_grip",
        "success": True,
        "notes": "Good pinch grip"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["learner_name"] == "Diana"
    assert data["technique_name"] == "knife_grip"
    assert data["success"] is True
    assert data["new_mastery"] > data["previous_mastery"]


def test_assess_technique_failure():
    """Test failed technique assessment"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Eve",
        "starting_level": "beginner"
    })
    
    # Assess failure
    response = client.post("/education/assess", json={
        "learner_name": "Eve",
        "technique_name": "knife_grip",
        "success": False,
        "notes": "Holding handle only"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] is False
    # Mastery doesn't decrease on failure
    assert data["new_mastery"] == data["previous_mastery"]


def test_assess_nonexistent_learner():
    """Test assessing technique for non-existent learner"""
    response = client.post("/education/assess", json={
        "learner_name": "Ghost",
        "technique_name": "knife_grip",
        "success": True
    })
    
    assert response.status_code == 404


def test_assess_nonexistent_technique():
    """Test assessing non-existent technique"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Frank",
        "starting_level": "beginner"
    })
    
    response = client.post("/education/assess", json={
        "learner_name": "Frank",
        "technique_name": "nonexistent_technique",
        "success": True
    })
    
    assert response.status_code == 404


def test_mastery_progression():
    """Test mastery level progression through multiple assessments"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Grace",
        "starting_level": "beginner"
    })
    
    # Track mastery progression
    mastery_levels = []
    
    for i in range(5):
        response = client.post("/education/assess", json={
            "learner_name": "Grace",
            "technique_name": "knife_grip",
            "success": True
        })
        mastery_levels.append(response.json()["new_mastery"])
    
    # Mastery should increase (or stay at max)
    for i in range(len(mastery_levels) - 1):
        assert mastery_levels[i+1] >= mastery_levels[i]


# ============================================================================
# LEARNING PATH TESTS
# ============================================================================

def test_get_learning_path():
    """Test generating learning path"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Henry",
        "starting_level": "beginner"
    })
    
    response = client.get("/education/path/Henry")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "current_technique" in data
    assert "next_techniques" in data
    assert "prerequisites_needed" in data
    assert "estimated_sessions" in data
    assert "rationale" in data
    
    assert isinstance(data["next_techniques"], list)
    assert isinstance(data["estimated_sessions"], int)
    assert data["estimated_sessions"] > 0


def test_learning_path_nonexistent_learner():
    """Test learning path for non-existent learner"""
    response = client.get("/education/path/NonExistent")
    
    assert response.status_code == 404


def test_learning_path_updates_with_progress():
    """Test that learning path adapts to progress"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Iris",
        "starting_level": "beginner"
    })
    
    # Get initial path
    response1 = client.get("/education/path/Iris")
    path1 = response1.json()
    
    # Practice a technique
    for _ in range(3):
        client.post("/education/assess", json={
            "learner_name": "Iris",
            "technique_name": path1["current_technique"],
            "success": True
        })
    
    # Get updated path
    response2 = client.get("/education/path/Iris")
    path2 = response2.json()
    
    # Path may change or sessions may decrease
    assert path2["estimated_sessions"] <= path1["estimated_sessions"]


# ============================================================================
# TECHNIQUE TESTS
# ============================================================================

def test_get_technique():
    """Test getting technique details"""
    response = client.get("/education/technique/knife_grip")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["name"] == "Proper Knife Grip"
    assert "category" in data
    assert "required_level" in data
    assert "description" in data
    assert len(data["key_principles"]) > 0
    assert len(data["common_mistakes"]) > 0
    assert len(data["success_indicators"]) > 0
    assert isinstance(data["prerequisites"], list)
    assert isinstance(data["practice_exercises"], list)


def test_get_nonexistent_technique():
    """Test getting non-existent technique"""
    response = client.get("/education/technique/nonexistent")
    
    assert response.status_code == 404


def test_get_all_techniques():
    """Test listing all techniques"""
    response = client.get("/education/techniques")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "total_techniques" in data
    assert "by_category" in data
    assert "by_level" in data
    assert "techniques" in data
    
    assert data["total_techniques"] > 0
    assert len(data["techniques"]) == data["total_techniques"]
    assert isinstance(data["by_category"], dict)
    assert isinstance(data["by_level"], dict)


def test_technique_has_valid_category():
    """Test that techniques have valid categories"""
    response = client.get("/education/techniques")
    techniques = response.json()["techniques"]
    
    # Get first technique
    tech_response = client.get(f"/education/technique/{techniques[0]}")
    tech = tech_response.json()
    
    valid_categories = [
        "heat_control", "knife_skills", "seasoning", "sauce_work",
        "protein_cooking", "vegetable_prep", "flavor_building", "plating"
    ]
    
    assert tech["category"] in valid_categories


def test_technique_has_valid_level():
    """Test that techniques have valid skill levels"""
    response = client.get("/education/techniques")
    techniques = response.json()["techniques"]
    
    # Get first technique
    tech_response = client.get(f"/education/technique/{techniques[0]}")
    tech = tech_response.json()
    
    valid_levels = ["beginner", "intermediate", "advanced", "expert"]
    
    assert tech["required_level"] in valid_levels


# ============================================================================
# INFO AND HEALTH TESTS
# ============================================================================

def test_education_health_check():
    """Test education engine health check"""
    response = client.get("/education/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "operational"
    assert data["engine"] == "EducationEngine"
    assert data["total_techniques"] > 0
    assert "active_learners" in data
    assert data["categories"] > 0


def test_education_in_root_endpoint():
    """Test that education is listed in root endpoint"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["endpoints"]["education"] == "/education/*"


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_full_learning_workflow():
    """Test complete learning workflow from creation to mastery"""
    # 1. Create learner
    create_response = client.post("/education/learner/create", json={
        "name": "Julia",
        "starting_level": "beginner"
    })
    assert create_response.status_code == 200
    
    # 2. Get learning path
    path_response = client.get("/education/path/Julia")
    assert path_response.status_code == 200
    path = path_response.json()
    current_tech = path["current_technique"]
    
    # 3. Get technique lesson
    lesson_response = client.get(f"/education/technique/{current_tech}")
    assert lesson_response.status_code == 200
    lesson = lesson_response.json()
    assert len(lesson["key_principles"]) > 0
    
    # 4. Practice technique
    assess_response = client.post("/education/assess", json={
        "learner_name": "Julia",
        "technique_name": current_tech,
        "success": True,
        "notes": "Following key principles"
    })
    assert assess_response.status_code == 200
    assert assess_response.json()["new_mastery"] > 0
    
    # 5. Check updated profile
    profile_response = client.get("/education/learner/Julia")
    assert profile_response.status_code == 200
    profile = profile_response.json()
    assert profile["sessions_logged"] > 0
    assert current_tech in profile["technique_mastery"]


def test_learner_progress_tracking():
    """Test that learner progress is tracked correctly"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Kevin",
        "starting_level": "beginner"
    })
    
    # Get initial profile
    profile1 = client.get("/education/learner/Kevin").json()
    initial_sessions = profile1["sessions_logged"]
    
    # Assess multiple techniques
    client.post("/education/assess", json={
        "learner_name": "Kevin",
        "technique_name": "knife_grip",
        "success": True
    })
    
    client.post("/education/assess", json={
        "learner_name": "Kevin",
        "technique_name": "pan_heat_control",
        "success": True
    })
    
    # Check updated profile
    profile2 = client.get("/education/learner/Kevin").json()
    
    assert profile2["sessions_logged"] > initial_sessions
    assert len(profile2["technique_mastery"]) >= 2


def test_prerequisite_system():
    """Test that prerequisites are tracked in learning paths"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Laura",
        "starting_level": "intermediate"
    })
    
    # Get learning path
    path = client.get("/education/path/Laura").json()
    
    # If there are prerequisites needed, they should be listed
    assert isinstance(path["prerequisites_needed"], list)


def test_multiple_learners():
    """Test managing multiple learners simultaneously"""
    learners = ["Mike", "Nancy", "Oscar"]
    
    # Create multiple learners
    for name in learners:
        response = client.post("/education/learner/create", json={
            "name": name,
            "starting_level": "beginner"
        })
        assert response.status_code == 200
    
    # Each should have independent profiles
    for name in learners:
        response = client.get(f"/education/learner/{name}")
        assert response.status_code == 200
        assert response.json()["name"] == name


def test_technique_categories_comprehensive():
    """Test that all techniques belong to valid categories"""
    techniques_response = client.get("/education/techniques")
    assert techniques_response.status_code == 200
    
    by_category = techniques_response.json()["by_category"]
    
    # Should have techniques in multiple categories
    assert len(by_category) >= 3
    
    # All counts should be positive
    for count in by_category.values():
        assert count > 0


def test_session_logging():
    """Test that sessions are properly logged"""
    # Create learner
    client.post("/education/learner/create", json={
        "name": "Paula",
        "starting_level": "beginner"
    })
    
    # Initial sessions should be 0
    profile = client.get("/education/learner/Paula").json()
    assert profile["sessions_logged"] == 0
    
    # Assess techniques
    for i in range(5):
        client.post("/education/assess", json={
            "learner_name": "Paula",
            "technique_name": "knife_grip",
            "success": True
        })
    
    # Sessions should increment
    profile = client.get("/education/learner/Paula").json()
    assert profile["sessions_logged"] == 5
