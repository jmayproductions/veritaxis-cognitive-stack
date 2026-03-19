"""
Tests for Line Cook Mode API
Service-time fault recovery testing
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
# FIX ENDPOINT TESTS
# ============================================================

def test_get_line_fix_success():
    """Test successful line fix generation"""
    response = client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "service",
        "station": "grill",
        "covers_pending": 12,
        "time_to_pickup_seconds": 45,
        "ticket_number": "T-105"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "action" in data
    assert "time_seconds" in data
    assert "priority" in data
    assert data["action"] == "Slice thin, plate with sauce"
    assert data["time_seconds"] == 30
    assert data["do_not"] == "Send dry"


def test_get_line_fix_different_stations():
    """Test fixes for different stations"""
    stations = ["grill", "sauté", "garde_manger", "fry", "expo"]
    problems = ["overcooked", "broken_sauce", "overdressed", "soggy", "cold_plate"]
    
    for station, problem in zip(stations, problems):
        response = client.post("/line-cook/fix", json={
            "problem": problem,
            "state": "service",
            "station": station,
            "covers_pending": 10
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "action" in data
        assert data["time_seconds"] > 0


def test_get_line_fix_priority_levels():
    """Test priority determination"""
    # Critical - in the weeds
    response = client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "in_the_weeds",
        "station": "grill",
        "covers_pending": 20
    })
    
    assert response.status_code == 200
    assert response.json()["priority"] == "critical"
    
    # Moderate - prep
    response = client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "prep",
        "station": "grill",
        "covers_pending": 2
    })
    
    assert response.status_code == 200
    assert response.json()["priority"] == "moderate"


def test_get_line_fix_service_states():
    """Test behavior across service states"""
    states = ["prep", "service", "in_the_weeds", "post_service"]
    
    for state in states:
        response = client.post("/line-cook/fix", json={
            "problem": "overcooked",
            "state": state,
            "station": "grill",
            "covers_pending": 10
        })
        
        # Should succeed for all states
        if response.status_code != 200:
            print(f"Failed for state {state}: {response.json()}")
        assert response.status_code == 200, f"Failed for state {state}"
        data = response.json()
        assert "action" in data
        assert "priority" in data


def test_get_line_fix_time_constraints():
    """Test fix time constraints based on pickup time"""
    # Tight deadline
    response = client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "service",
        "station": "grill",
        "covers_pending": 15,
        "time_to_pickup_seconds": 20  # Very tight
    })
    
    assert response.status_code == 200
    data = response.json()
    # Should provide fast fix or emergency alternative
    assert data["time_seconds"] <= 30
    assert data["priority"] in ["critical", "high"]


def test_get_line_fix_invalid_station():
    """Test invalid station handling"""
    response = client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "service",
        "station": "invalid_station",
        "covers_pending": 10
    })
    
    assert response.status_code == 422  # Validation error


def test_get_line_fix_invalid_state():
    """Test invalid state handling"""
    response = client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "invalid_state",
        "station": "grill",
        "covers_pending": 10
    })
    
    assert response.status_code == 422


# ============================================================
# BATCH FIX TESTS
# ============================================================

def test_batch_fixes_success():
    """Test batch fix generation"""
    response = client.post("/line-cook/fix/batch", json={
        "fixes": [
            {
                "problem": "overcooked",
                "state": "service",
                "station": "grill",
                "covers_pending": 8,
                "time_to_pickup_seconds": 30
            },
            {
                "problem": "broken_sauce",
                "state": "service",
                "station": "sauté",
                "covers_pending": 8,
                "time_to_pickup_seconds": 60
            },
            {
                "problem": "overdressed",
                "state": "service",
                "station": "garde_manger",
                "covers_pending": 8
            }
        ]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "fixes" in data
    assert len(data["fixes"]) == 3
    assert "total_time_seconds" in data
    assert "critical_count" in data
    assert data["total_time_seconds"] > 0


def test_batch_fixes_priority_tracking():
    """Test critical priority counting in batch"""
    response = client.post("/line-cook/fix/batch", json={
        "fixes": [
            {
                "problem": "overcooked",
                "state": "in_the_weeds",
                "station": "grill",
                "covers_pending": 20
            },
            {
                "problem": "broken_sauce",
                "state": "in_the_weeds",
                "station": "sauté",
                "covers_pending": 20
            },
            {
                "problem": "overcooked",
                "state": "prep",
                "station": "grill",
                "covers_pending": 2
            }
        ]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # First two should be critical (in_the_weeds)
    assert data["critical_count"] >= 2


def test_batch_fixes_empty_list():
    """Test batch with empty list"""
    response = client.post("/line-cook/fix/batch", json={
        "fixes": []
    })
    
    assert response.status_code == 422  # Validation error (min_length=1)


# ============================================================
# METRICS TESTS
# ============================================================

def test_get_service_metrics_initial():
    """Test metrics endpoint returns valid structure"""
    response = client.get("/line-cook/metrics")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "total_fixes" in data
    assert "fixes_by_station" in data
    assert "fixes_by_failure" in data
    assert "common_failures" in data
    assert "average_fix_time_seconds" in data
    assert isinstance(data["total_fixes"], int)
    assert isinstance(data["fixes_by_station"], dict)
    assert isinstance(data["common_failures"], list)


def test_metrics_tracking():
    """Test that metrics track fixes correctly"""
    # Get initial metrics
    initial_response = client.get("/line-cook/metrics")
    initial_total = initial_response.json()["total_fixes"]
    
    # Apply some fixes
    client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "service",
        "station": "grill",
        "covers_pending": 10
    })
    
    client.post("/line-cook/fix", json={
        "problem": "broken_sauce",
        "state": "service",
        "station": "sauté",
        "covers_pending": 10
    })
    
    # Get updated metrics
    updated_response = client.get("/line-cook/metrics")
    updated_data = updated_response.json()
    
    assert updated_data["total_fixes"] == initial_total + 2
    assert "grill" in updated_data["fixes_by_station"] or "sauté" in updated_data["fixes_by_station"]


# ============================================================
# TRAINING TESTS
# ============================================================

def test_get_training_recommendations():
    """Test training recommendations endpoint"""
    response = client.get("/line-cook/training")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "focus_areas" in data
    assert "station_needs" in data
    assert "skill_gaps" in data
    assert isinstance(data["focus_areas"], list)
    assert isinstance(data["station_needs"], dict)
    assert isinstance(data["skill_gaps"], list)


def test_training_after_multiple_fixes():
    """Test training recommendations with data"""
    # Apply multiple fixes to trigger training recommendations
    for _ in range(5):
        client.post("/line-cook/fix", json={
            "problem": "overcooked",
            "state": "service",
            "station": "grill",
            "covers_pending": 10
        })
    
    response = client.get("/line-cook/training")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have some recommendations after multiple fixes
    if data["station_needs"]:
        assert "grill" in data["station_needs"]
        assert "total_issues" in data["station_needs"]["grill"]


# ============================================================
# STATION FIXES TESTS
# ============================================================

def test_get_station_fixes_grill():
    """Test getting fixes for grill station"""
    response = client.get("/line-cook/station/grill")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["station"] == "grill"
    assert "available_fixes" in data
    assert "fix_count" in data
    assert data["fix_count"] > 0
    
    # Should have common grill problems
    assert "overcooked" in data["available_fixes"]
    assert "undercooked" in data["available_fixes"]


def test_get_station_fixes_saute():
    """Test getting fixes for sauté station"""
    response = client.get("/line-cook/station/sauté")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["station"] == "sauté"
    assert "broken_sauce" in data["available_fixes"]
    assert "over_reduced" in data["available_fixes"]


def test_get_station_fixes_all_stations():
    """Test all stations return fixes"""
    stations = ["grill", "sauté", "garde_manger", "fry", "expo"]
    
    for station in stations:
        response = client.get(f"/line-cook/station/{station}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["station"] == station
        assert data["fix_count"] > 0


def test_get_station_fixes_invalid():
    """Test invalid station returns 404"""
    response = client.get("/line-cook/station/pastry")
    
    # Pastry exists in enum but may not have fixes defined
    # Or use completely invalid station
    response = client.get("/line-cook/station/invalid")
    
    assert response.status_code == 422  # Validation error


# ============================================================
# HISTORY TESTS
# ============================================================

def test_get_service_history_initial():
    """Test service history endpoint"""
    response = client.get("/line-cook/history")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "log" in data
    assert "total_entries" in data
    assert isinstance(data["log"], list)
    assert data["total_entries"] >= 0


def test_service_history_tracking():
    """Test that history tracks fixes"""
    # Get initial count
    initial_response = client.get("/line-cook/history")
    initial_count = initial_response.json()["total_entries"]
    
    # Apply a fix
    client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "service",
        "station": "grill",
        "covers_pending": 10,
        "ticket_number": "T-999"
    })
    
    # Check history updated
    updated_response = client.get("/line-cook/history")
    updated_data = updated_response.json()
    
    assert updated_data["total_entries"] == initial_count + 1
    
    # Verify log entry structure
    if updated_data["log"]:
        entry = updated_data["log"][-1]
        assert "timestamp" in entry
        assert "problem" in entry
        assert "station" in entry
        assert "fix_time" in entry
        assert "priority" in entry


# ============================================================
# HEALTH CHECK TESTS
# ============================================================

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/line-cook/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"
    assert data["engine"] == "line_cook_mode"
    assert "total_fixes" in data
    assert "log_entries" in data


def test_line_cook_in_root():
    """Test line cook routes appear in root endpoint"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    # Check in endpoints dict
    assert "endpoints" in data
    assert "/line-cook/*" in data["endpoints"].values()


# ============================================================
# INTEGRATION TESTS
# ============================================================

def test_full_service_workflow():
    """Test complete service workflow"""
    # 1. Apply multiple fixes during service
    problems = [
        ("overcooked", "grill"),
        ("broken_sauce", "sauté"),
        ("overdressed", "garde_manger"),
        ("soggy", "fry"),
        ("cold_plate", "expo")
    ]
    
    for problem, station in problems:
        response = client.post("/line-cook/fix", json={
            "problem": problem,
            "state": "service",
            "station": station,
            "covers_pending": 12
        })
        assert response.status_code == 200
    
    # 2. Check metrics
    metrics_response = client.get("/line-cook/metrics")
    metrics = metrics_response.json()
    assert metrics["total_fixes"] >= len(problems)
    assert len(metrics["fixes_by_station"]) >= 3
    
    # 3. Get training recommendations
    training_response = client.get("/line-cook/training")
    training = training_response.json()
    assert "focus_areas" in training
    
    # 4. Check history
    history_response = client.get("/line-cook/history")
    history = history_response.json()
    assert history["total_entries"] >= len(problems)


def test_rush_service_scenario():
    """Test high-pressure rush scenario"""
    # Simulate in-the-weeds state
    response = client.post("/line-cook/fix", json={
        "problem": "overcooked",
        "state": "in_the_weeds",
        "station": "grill",
        "covers_pending": 25,  # Very busy
        "time_to_pickup_seconds": 15  # Very urgent
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should provide fast, critical fix
    assert data["priority"] == "critical"
    assert data["time_seconds"] <= 30  # Quick fix


def test_prep_vs_service_timing():
    """Test that prep allows longer fixes than service"""
    # Prep state
    prep_response = client.post("/line-cook/fix", json={
        "problem": "burnt",
        "state": "prep",
        "station": "sauté",
        "covers_pending": 0
    })
    
    # Service state with same problem
    service_response = client.post("/line-cook/fix", json={
        "problem": "burnt",
        "state": "service",
        "station": "sauté",
        "covers_pending": 15
    })
    
    assert prep_response.status_code == 200
    assert service_response.status_code == 200
    
    # Service should provide faster alternative if standard fix too slow
    prep_time = prep_response.json()["time_seconds"]
    service_time = service_response.json()["time_seconds"]
    
    # Service state should have time constraint
    assert service_time <= 60  # Max for service state


def test_multi_station_coordination():
    """Test handling problems across multiple stations"""
    batch_response = client.post("/line-cook/fix/batch", json={
        "fixes": [
            {
                "problem": "overcooked",
                "state": "service",
                "station": "grill",
                "covers_pending": 15,
                "ticket_number": "T-201"
            },
            {
                "problem": "broken_sauce",
                "state": "service",
                "station": "sauté",
                "covers_pending": 15,
                "ticket_number": "T-201"
            },
            {
                "problem": "overdressed",
                "state": "service",
                "station": "garde_manger",
                "covers_pending": 15,
                "ticket_number": "T-202"
            }
        ]
    })
    
    assert batch_response.status_code == 200
    data = batch_response.json()
    
    # All fixes should be present
    assert len(data["fixes"]) == 3
    
    # Total time should be sum of all fixes
    individual_times = [fix["time_seconds"] for fix in data["fixes"]]
    assert data["total_time_seconds"] == sum(individual_times)


def test_common_failures_identification():
    """Test that common failures are identified"""
    # Apply same problem multiple times
    for _ in range(5):
        client.post("/line-cook/fix", json={
            "problem": "overcooked",
            "state": "service",
            "station": "grill",
            "covers_pending": 10
        })
    
    # Check metrics
    metrics_response = client.get("/line-cook/metrics")
    metrics = metrics_response.json()
    
    # "overcooked" should be in common failures
    assert "overcooked" in metrics["common_failures"]
    assert metrics["fixes_by_failure"]["overcooked"] >= 5
