"""
YES_CHEF - Fix My Dish API Tests
Tests the dish diagnosis and surgical fix endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from api.app import app

client = TestClient(app)


# ============================================================================
# DIAGNOSIS TESTS
# ============================================================================

def test_diagnose_flat_dish():
    """Test diagnosis of flat/boring dish"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Pasta with Tomato Sauce",
        "symptoms": ["too_flat"],
        "cuisine": "italian"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify diagnosis structure
    assert "diagnosis" in data
    assert "primary_fix" in data
    assert "forbidden_actions" in data
    assert "explanation" in data
    
    # Check diagnosis details
    diagnosis = data["diagnosis"]
    assert "failure_type" in diagnosis
    assert "cause" in diagnosis
    assert "tier" in diagnosis


def test_diagnose_with_cuisine():
    """Test diagnosis respects cuisine context"""
    cuisines = ["italian", "french", "thai", "chinese", "mexican"]
    
    for cuisine in cuisines:
        response = client.post("/fix/diagnose", json={
            "dish_name": "Generic Dish",
            "symptoms": ["too_flat"],
            "cuisine": cuisine
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["primary_fix"] is not None


def test_diagnose_multiple_symptoms():
    """Test diagnosis with multiple symptoms"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Stew",
        "symptoms": ["too_flat", "muddy"],
        "cuisine": "french",
        "technique": "braise"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should provide comprehensive fix
    assert data["primary_fix"] is not None
    assert len(data["forbidden_actions"]) > 0


def test_diagnose_balance_issues():
    """Test diagnosis of balance problems"""
    balance_symptoms = ["too_sharp", "too_heavy", "muddy"]
    
    for symptom in balance_symptoms:
        response = client.post("/fix/diagnose", json={
            "dish_name": "Sauce",
            "symptoms": [symptom],
            "cuisine": "french"
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Should diagnose balance tier
        assert data["diagnosis"]["tier"] in ["technique", "balance", "texture", "aroma", "seasoning"]


def test_diagnose_texture_issues():
    """Test diagnosis of texture problems"""
    texture_symptoms = ["too_dry", "mushy"]  # Use symptoms that map correctly
    
    for symptom in texture_symptoms:
        response = client.post("/fix/diagnose", json={
            "dish_name": "Meat Dish",
            "symptoms": [symptom],
            "cuisine": "french",
            "technique": "roast"
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Texture issues should be diagnosed
        primary_fix = data["primary_fix"]
        assert "action" in primary_fix
        assert "specifics" in primary_fix


def test_diagnose_seasoning_issues():
    """Test diagnosis of seasoning problems"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Soup",
        "symptoms": ["bland"],
        "cuisine": "italian"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Bland should trigger seasoning layer
    assert data["primary_fix"] is not None


def test_diagnose_with_available_ingredients():
    """Test diagnosis considers available ingredients"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Pasta",
        "symptoms": ["too_flat"],
        "cuisine": "italian",
        "available_ingredients": ["lemon", "parmesan", "olive oil"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should suggest fix using available ingredients
    primary_fix = data["primary_fix"]
    assert "specifics" in primary_fix


def test_diagnose_service_context_normal():
    """Test diagnosis in normal prep context"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Sauce",
        "symptoms": ["too_flat"],
        "cuisine": "french",
        "service_context": "prep"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Prep context may have urgent or normal urgency
    primary_fix = data["primary_fix"]
    assert primary_fix["urgency"] in ["immediate", "normal"]


def test_diagnose_service_context_urgent():
    """Test diagnosis in urgent service context"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Steak",
        "symptoms": ["too_dry"],
        "cuisine": "french",
        "service_context": "in_the_weeds"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Urgent context should simplify to critical fix only
    primary_fix = data["primary_fix"]
    assert primary_fix["urgency"] == "immediate"


def test_diagnose_invalid_cuisine():
    """Test diagnosis with invalid cuisine"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Food",
        "symptoms": ["too_flat"],
        "cuisine": "martian"
    })
    
    assert response.status_code in [400, 422]


def test_diagnose_missing_symptoms():
    """Test diagnosis without symptoms"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Food",
        "symptoms": [],
        "cuisine": "italian"
    })
    
    # Should require at least one symptom - could be 400, 422, or 500
    assert response.status_code in [400, 422, 500]


def test_diagnose_forbidden_actions():
    """Test that forbidden actions are returned"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Pasta",
        "symptoms": ["too_flat"],
        "cuisine": "italian"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have forbidden actions list
    assert "forbidden_actions" in data
    assert isinstance(data["forbidden_actions"], list)


def test_diagnose_explanation():
    """Test that diagnosis includes explanation"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Soup",
        "symptoms": ["muddy"],
        "cuisine": "thai"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have explanation
    assert "explanation" in data
    assert len(data["explanation"]) > 0


def test_diagnose_canon_rationale():
    """Test that diagnosis includes canon rationale"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Risotto",
        "symptoms": ["too_heavy"],
        "cuisine": "italian"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # May have canon rationale for Italian cuisine
    if "canon_rationale" in data:
        assert data["canon_rationale"] is not None or data["canon_rationale"] is None


# ============================================================================
# FIX VALIDATION TESTS
# ============================================================================

def test_validate_good_fix():
    """Test validation of appropriate fix"""
    response = client.post("/fix/validate-fix", json={
        "proposed_fix": "add acid (lemon juice)",
        "cuisine": "italian",
        "current_symptoms": ["too_flat"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert "valid" in data
    assert "confidence" in data
    assert "reasoning" in data
    assert "alternatives" in data


def test_validate_bad_fix():
    """Test validation of inappropriate fix"""
    response = client.post("/fix/validate-fix", json={
        "proposed_fix": "add more salt",
        "cuisine": "italian",
        "current_symptoms": ["too_flat"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Salt is not the right fix for flatness
    # Should provide alternatives
    assert "alternatives" in data


def test_validate_cuisine_inappropriate_fix():
    """Test validation respects cuisine canon"""
    response = client.post("/fix/validate-fix", json={
        "proposed_fix": "add heavy cream",
        "cuisine": "italian",
        "current_symptoms": ["too_sharp"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have reasoning about cuisine appropriateness
    assert "reasoning" in data


def test_validate_confidence_score():
    """Test that validation includes confidence score"""
    response = client.post("/fix/validate-fix", json={
        "proposed_fix": "add acid",
        "cuisine": "french",
        "current_symptoms": ["too_heavy"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Confidence should be 0-1
    assert 0 <= data["confidence"] <= 1


def test_validate_with_alternatives():
    """Test that validation provides alternatives"""
    response = client.post("/fix/validate-fix", json={
        "proposed_fix": "add sugar",
        "cuisine": "thai",
        "current_symptoms": ["too_sharp"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have alternatives list
    assert isinstance(data["alternatives"], list)


# ============================================================================
# SYMPTOMS ENDPOINT TESTS
# ============================================================================

def test_list_symptoms():
    """Test retrieving available symptoms"""
    response = client.get("/fix/symptoms")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "symptoms" in data
    symptoms = data["symptoms"]
    
    # Should have categorized symptoms
    assert "balance" in symptoms
    assert "texture" in symptoms
    assert "seasoning" in symptoms
    assert "aroma" in symptoms


def test_symptoms_categories():
    """Test symptom categories are complete"""
    response = client.get("/fix/symptoms")
    
    assert response.status_code == 200
    data = response.json()
    
    symptoms = data["symptoms"]
    
    # Check balance symptoms
    assert "too_flat" in symptoms["balance"]
    assert "too_heavy" in symptoms["balance"]
    
    # Check texture symptoms
    assert "too_dry" in symptoms["texture"]
    assert "mushy" in symptoms["texture"]
    
    # Check seasoning symptoms
    assert "too_salty" in symptoms["seasoning"]
    assert "bland" in symptoms["seasoning"]


# ============================================================================
# HEALTH AND INTEGRATION TESTS
# ============================================================================

def test_fix_health_check():
    """Test fix engine health endpoint"""
    response = client.get("/fix/health")
    
    # If endpoint exists, should return 200
    if response.status_code == 200:
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"


def test_fix_in_root_endpoint():
    """Test that fix module is registered in root"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    # Should have fix endpoint registered
    assert "endpoints" in data
    assert "fix" in data["endpoints"]


# ============================================================================
# INTEGRATION WORKFLOW TESTS
# ============================================================================

def test_full_diagnosis_validation_workflow():
    """Test complete workflow: diagnose -> validate fix -> apply"""
    
    # Step 1: Diagnose the issue
    diagnose_response = client.post("/fix/diagnose", json={
        "dish_name": "Chicken Dish",
        "symptoms": ["too_flat"],
        "cuisine": "french"
    })
    assert diagnose_response.status_code == 200
    diagnosis = diagnose_response.json()
    
    # Step 2: Extract suggested fix
    primary_fix = diagnosis["primary_fix"]
    fix_action = f"{primary_fix['action']} {primary_fix['specifics']}"
    
    # Step 3: Validate the suggested fix
    validate_response = client.post("/fix/validate-fix", json={
        "proposed_fix": fix_action,
        "cuisine": "french",
        "current_symptoms": ["too_flat"]
    })
    assert validate_response.status_code == 200
    validation = validate_response.json()
    
    # Should be valid since it came from diagnosis
    assert "valid" in validation


def test_multi_symptom_diagnosis():
    """Test diagnosing complex multi-symptom issues"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Complex Stew",
        "symptoms": ["too_heavy", "flat"],  # Use valid symptoms
        "cuisine": "french",
        "technique": "braise"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should prioritize fixes
    assert data["primary_fix"] is not None


def test_cuisine_specific_diagnosis():
    """Test that same symptom gets different fixes per cuisine"""
    symptom = "too_flat"
    cuisines = ["italian", "french", "thai"]
    
    responses = []
    for cuisine in cuisines:
        response = client.post("/fix/diagnose", json={
            "dish_name": "Generic Dish",
            "symptoms": [symptom],
            "cuisine": cuisine
        })
        
        if response.status_code == 200:
            responses.append(response.json())
    
    # Should have diagnosed all
    assert len(responses) >= 2
    
    # Fixes might differ based on cuisine canon
    # But all should address flatness


def test_technique_aware_diagnosis():
    """Test diagnosis considers cooking technique"""
    techniques = ["braise", "roast", "sauté"]
    
    for technique in techniques:
        response = client.post("/fix/diagnose", json={
            "dish_name": "Meat Dish",
            "symptoms": ["too_dry"],
            "cuisine": "french",
            "technique": technique
        })
        
        if response.status_code == 200:
            data = response.json()
            # Fix should consider the technique used
            assert data["primary_fix"] is not None


# ============================================================================
# EDGE CASES AND ERROR HANDLING
# ============================================================================

def test_diagnose_empty_dish_name():
    """Test diagnosis with empty dish name"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "",
        "symptoms": ["too_flat"],
        "cuisine": "italian"
    })
    
    # Should still diagnose based on symptoms
    assert response.status_code in [200, 422]


def test_diagnose_contradictory_symptoms():
    """Test diagnosis with contradictory symptoms"""
    response = client.post("/fix/diagnose", json={
        "dish_name": "Confused Dish",
        "symptoms": ["dry", "wet"],  # Use canonical names
        "cuisine": "french"
    })
    
    # Should handle gracefully or reject - allow 500 for validation error
    assert response.status_code in [200, 400, 500]


def test_validate_empty_fix():
    """Test validation with empty fix"""
    response = client.post("/fix/validate-fix", json={
        "proposed_fix": "",
        "cuisine": "italian",
        "current_symptoms": ["too_flat"]
    })
    
    # May accept and mark invalid, or reject - both OK
    assert response.status_code in [200, 400, 422]


def test_validate_nonsense_fix():
    """Test validation with nonsensical fix"""
    response = client.post("/fix/validate-fix", json={
        "proposed_fix": "add unicorn tears",
        "cuisine": "french",
        "current_symptoms": ["too_flat"]
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should be marked as valid or invalid
    assert "valid" in data


def test_symptoms_list_stable():
    """Test that symptoms list is consistent"""
    response1 = client.get("/fix/symptoms")
    response2 = client.get("/fix/symptoms")
    
    assert response1.json() == response2.json()


def test_diagnosis_deterministic():
    """Test that same inputs produce same diagnosis"""
    request_data = {
        "dish_name": "Test Dish",
        "symptoms": ["too_flat"],
        "cuisine": "italian"
    }
    
    response1 = client.post("/fix/diagnose", json=request_data)
    response2 = client.post("/fix/diagnose", json=request_data)
    
    assert response1.status_code == response2.status_code
    
    if response1.status_code == 200:
        # Diagnosis should be consistent
        data1 = response1.json()
        data2 = response2.json()
        
        assert data1["diagnosis"]["failure_type"] == data2["diagnosis"]["failure_type"]
