"""
Tests for Palate Calibration API
Taste profiling and cuisine-aware preference interpretation
"""
import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.app import app

client = TestClient(app)


# ============================================================
# CALIBRATION START TESTS
# ============================================================

def test_start_calibration_success():
    """Test successful calibration session start"""
    response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_001",
        "calibration_depth": "standard"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "session_id" in data
    assert "total_questions" in data
    assert "current_question" in data
    assert "question" in data
    assert data["total_questions"] > 0
    assert data["current_question"] == 1


def test_start_calibration_quick_mode():
    """Test quick calibration mode"""
    response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_002",
        "calibration_depth": "quick"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Quick mode should have fewer questions
    assert data["total_questions"] <= 10


def test_start_calibration_comprehensive_mode():
    """Test comprehensive calibration mode"""
    response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_003",
        "calibration_depth": "comprehensive"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Comprehensive mode should have more questions than quick mode
    assert data["total_questions"] >= 10


def test_start_calibration_with_cuisine_context():
    """Test calibration with cuisine context"""
    response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_004",
        "calibration_depth": "standard",
        "cuisine_context": ["italian", "thai", "mexican"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "session_id" in data
    assert "question" in data


def test_start_calibration_invalid_depth():
    """Test invalid calibration depth"""
    response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_005",
        "calibration_depth": "invalid_depth"
    })
    
    # Should either accept with default or return 400
    assert response.status_code in [200, 400]


def test_start_calibration_missing_user_id():
    """Test calibration without user_id"""
    response = client.post("/palate/calibrate/start", json={
        "calibration_depth": "standard"
    })
    
    assert response.status_code == 422  # Validation error


# ============================================================
# CALIBRATION ANSWER TESTS
# ============================================================

def test_submit_answer_success():
    """Test successful answer submission"""
    # First start calibration
    start_response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_010",
        "calibration_depth": "standard"
    })
    
    session_data = start_response.json()
    session_id = session_data["session_id"]
    question_id = session_data["question"]["question_id"]
    
    # Submit answer
    answer_response = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": question_id,
        "answer": "Lemon vinaigrette"
    })
    
    assert answer_response.status_code == 200
    data = answer_response.json()
    
    assert "session_id" in data
    assert "progress" in data
    assert "complete" in data
    assert 0 <= data["progress"] <= 100


def test_submit_answer_progress_tracking():
    """Test that progress increases with each answer"""
    # Start calibration
    start_response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_011",
        "calibration_depth": "quick"
    })
    
    session_data = start_response.json()
    session_id = session_data["session_id"]
    
    # Submit first answer
    first_question_id = session_data["question"]["question_id"]
    first_answer = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": first_question_id,
        "answer": "8"
    })
    
    first_progress = first_answer.json()["progress"]
    
    # If there's a next question, submit it
    if not first_answer.json()["complete"] and first_answer.json().get("next_question"):
        second_question_id = first_answer.json()["next_question"]["question_id"]
        second_answer = client.post("/palate/calibrate/answer", json={
            "session_id": session_id,
            "question_id": second_question_id,
            "answer": "6"
        })
        
        second_progress = second_answer.json()["progress"]
        assert second_progress > first_progress


def test_submit_answer_completion():
    """Test calibration completion detection"""
    # Start quick calibration
    start_response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_012",
        "calibration_depth": "quick"
    })
    
    session_data = start_response.json()
    session_id = session_data["session_id"]
    total_questions = session_data["total_questions"]
    
    # Answer all questions
    current_question = session_data["question"]
    for i in range(total_questions):
        answer_response = client.post("/palate/calibrate/answer", json={
            "session_id": session_id,
            "question_id": current_question["question_id"],
            "answer": "5"  # Neutral answer
        })
        
        data = answer_response.json()
        
        if data["complete"]:
            assert data["progress"] == 100
            assert data.get("next_question") is None
            break
        else:
            current_question = data["next_question"]


def test_submit_answer_invalid_session():
    """Test answer submission with invalid session"""
    response = client.post("/palate/calibrate/answer", json={
        "session_id": "invalid_session_id",
        "question_id": "acid_01",
        "answer": "Test answer"
    })
    
    # Should return 400 or 404 for invalid session
    assert response.status_code in [400, 404]


def test_submit_answer_scale_response():
    """Test submitting scale (0-10) responses"""
    start_response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_013",
        "calibration_depth": "standard"
    })
    
    session_data = start_response.json()
    session_id = session_data["session_id"]
    question_id = session_data["question"]["question_id"]
    
    # Submit numeric scale response
    response = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": question_id,
        "answer": "7"
    })
    
    assert response.status_code == 200


def test_submit_answer_choice_response():
    """Test submitting forced choice responses"""
    start_response = client.post("/palate/calibrate/start", json={
        "user_id": "test_user_014",
        "calibration_depth": "standard"
    })
    
    session_data = start_response.json()
    session_id = session_data["session_id"]
    question_id = session_data["question"]["question_id"]
    
    # Submit text choice response
    response = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": question_id,
        "answer": "Cream-based dressing"
    })
    
    assert response.status_code == 200


# ============================================================
# PALATE PROFILE TESTS
# ============================================================

def test_get_palate_profile_structure():
    """Test palate profile endpoint structure"""
    # For now, this returns mock data until profiles are stored
    response = client.get("/palate/profile/test_user_100")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "taste_vector" in data
    assert "cuisine_affinities" in data
    assert "balance_tolerance" in data
    assert "completeness" in data


def test_get_palate_profile_taste_vector():
    """Test taste vector completeness"""
    response = client.get("/palate/profile/test_user_101")
    
    assert response.status_code == 200
    data = response.json()
    
    taste_vector = data["taste_vector"]
    
    # Check all taste axes present
    required_axes = ["acid", "sweet", "salt", "heat", "umami", "fat", "bitter"]
    for axis in required_axes:
        assert axis in taste_vector
        assert "preference" in taste_vector[axis]
        assert "tolerance" in taste_vector[axis]
        assert isinstance(taste_vector[axis]["tolerance"], list)
        assert len(taste_vector[axis]["tolerance"]) == 2


def test_get_palate_profile_cuisine_affinities():
    """Test cuisine affinity scores"""
    response = client.get("/palate/profile/test_user_102")
    
    assert response.status_code == 200
    data = response.json()
    
    affinities = data["cuisine_affinities"]
    
    # Check affinities are in valid range
    for cuisine, score in affinities.items():
        assert 0 <= score <= 1
        assert isinstance(cuisine, str)


def test_get_palate_profile_balance_tolerance():
    """Test balance tolerance classification"""
    response = client.get("/palate/profile/test_user_103")
    
    assert response.status_code == 200
    data = response.json()
    
    balance = data["balance_tolerance"]
    assert balance in ["tight", "moderate", "chaotic"]


def test_get_palate_profile_completeness():
    """Test profile completeness score"""
    response = client.get("/palate/profile/test_user_104")
    
    assert response.status_code == 200
    data = response.json()
    
    completeness = data["completeness"]
    assert 0 <= completeness <= 1


# ============================================================
# HEALTH CHECK TESTS
# ============================================================

def test_palate_health_check():
    """Test palate API health check"""
    response = client.get("/palate/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"


def test_palate_in_root_endpoint():
    """Test palate routes appear in root endpoint"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "endpoints" in data
    assert "/palate/*" in data["endpoints"].values()


# ============================================================
# INTEGRATION TESTS
# ============================================================

def test_full_calibration_workflow():
    """Test complete calibration workflow"""
    user_id = "integration_test_user_001"
    
    # Step 1: Start calibration
    start_response = client.post("/palate/calibrate/start", json={
        "user_id": user_id,
        "calibration_depth": "quick"
    })
    
    assert start_response.status_code == 200
    session_data = start_response.json()
    session_id = session_data["session_id"]
    total_questions = session_data["total_questions"]
    
    # Step 2: Answer all questions
    current_question = session_data["question"]
    answers_submitted = 0
    
    for i in range(total_questions):
        # Vary answers for realism
        answer_value = str(5 + (i % 3))  # Varies between 5-7
        
        answer_response = client.post("/palate/calibrate/answer", json={
            "session_id": session_id,
            "question_id": current_question["question_id"],
            "answer": answer_value
        })
        
        assert answer_response.status_code == 200
        data = answer_response.json()
        answers_submitted += 1
        
        if data["complete"]:
            break
        
        if data.get("next_question"):
            current_question = data["next_question"]
        else:
            break
    
    # Step 3: Retrieve profile
    profile_response = client.get(f"/palate/profile/{user_id}")
    assert profile_response.status_code == 200
    
    profile_data = profile_response.json()
    assert "taste_vector" in profile_data
    assert answers_submitted > 0


def test_multiple_user_calibration_isolation():
    """Test that multiple users can calibrate simultaneously"""
    user1_response = client.post("/palate/calibrate/start", json={
        "user_id": "multi_user_test_001",
        "calibration_depth": "quick"
    })
    
    user2_response = client.post("/palate/calibrate/start", json={
        "user_id": "multi_user_test_002",
        "calibration_depth": "quick"
    })
    
    assert user1_response.status_code == 200
    assert user2_response.status_code == 200
    
    session1 = user1_response.json()["session_id"]
    session2 = user2_response.json()["session_id"]
    
    # Sessions should be different
    assert session1 != session2


def test_calibration_consistency():
    """Test that same answers produce consistent profiles"""
    # Start two calibrations for same user
    start1 = client.post("/palate/calibrate/start", json={
        "user_id": "consistency_test_user",
        "calibration_depth": "quick"
    })
    
    start2 = client.post("/palate/calibrate/start", json={
        "user_id": "consistency_test_user",
        "calibration_depth": "quick"
    })
    
    session1 = start1.json()["session_id"]
    session2 = start2.json()["session_id"]
    
    # Answer first question identically
    q1_id = start1.json()["question"]["question_id"]
    q2_id = start2.json()["question"]["question_id"]
    
    # If same question, same answer should produce same progress
    if q1_id == q2_id:
        answer1 = client.post("/palate/calibrate/answer", json={
            "session_id": session1,
            "question_id": q1_id,
            "answer": "7"
        })
        
        answer2 = client.post("/palate/calibrate/answer", json={
            "session_id": session2,
            "question_id": q2_id,
            "answer": "7"
        })
        
        assert answer1.json()["progress"] == answer2.json()["progress"]


def test_calibration_error_recovery():
    """Test graceful handling of interrupted calibration"""
    # Start calibration
    start = client.post("/palate/calibrate/start", json={
        "user_id": "error_recovery_test",
        "calibration_depth": "quick"
    })
    
    session_id = start.json()["session_id"]
    question_id = start.json()["question"]["question_id"]
    
    # Submit valid answer
    valid_response = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": question_id,
        "answer": "5"
    })
    
    assert valid_response.status_code == 200
    
    # Try submitting wrong question_id for session
    invalid_response = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": "nonexistent_question",
        "answer": "5"
    })
    
    # Should handle gracefully (either 400 or continue with warning)
    assert invalid_response.status_code in [200, 400, 404]


# ============================================================
# EDGE CASE TESTS
# ============================================================

def test_extreme_preference_values():
    """Test handling of extreme preference values"""
    start = client.post("/palate/calibrate/start", json={
        "user_id": "extreme_test_user",
        "calibration_depth": "quick"
    })
    
    session_id = start.json()["session_id"]
    question_id = start.json()["question"]["question_id"]
    
    # Submit extreme value
    response = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": question_id,
        "answer": "10"  # Maximum
    })
    
    assert response.status_code == 200


def test_minimum_preference_values():
    """Test handling of minimum preference values"""
    start = client.post("/palate/calibrate/start", json={
        "user_id": "minimum_test_user",
        "calibration_depth": "quick"
    })
    
    session_id = start.json()["session_id"]
    question_id = start.json()["question"]["question_id"]
    
    # Submit minimum value
    response = client.post("/palate/calibrate/answer", json={
        "session_id": session_id,
        "question_id": question_id,
        "answer": "0"  # Minimum
    })
    
    assert response.status_code == 200


def test_special_character_user_id():
    """Test handling of user IDs with special characters"""
    response = client.post("/palate/calibrate/start", json={
        "user_id": "user+email@example.com",
        "calibration_depth": "quick"
    })
    
    # Should either accept or reject gracefully
    assert response.status_code in [200, 400]


def test_empty_cuisine_context():
    """Test calibration with empty cuisine context"""
    response = client.post("/palate/calibrate/start", json={
        "user_id": "empty_cuisine_test",
        "calibration_depth": "standard",
        "cuisine_context": []
    })
    
    assert response.status_code == 200


def test_long_user_id():
    """Test handling of very long user IDs"""
    long_id = "x" * 500
    response = client.post("/palate/calibrate/start", json={
        "user_id": long_id,
        "calibration_depth": "quick"
    })
    
    # Should either accept or reject based on validation rules
    assert response.status_code in [200, 400, 422]
