"""
YES_CHEF Bar Chef API Tests

Tests covering:
1. Cocktail design and structural analysis
2. Batch production formulas
3. Frozen machine specifications
4. Draft system calculations
5. Dilution profiles
6. Cocktail theory
"""

import pytest
from fastapi.testclient import TestClient
from api.app import app

client = TestClient(app)


# ============================================================================
# COCKTAIL DESIGN TESTS
# ============================================================================

def test_design_margarita():
    """Design a classic margarita"""
    response = client.post("/bar/design", json={
        "name": "Classic Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "method": "shaken",
        "acid_type": "fresh_citrus",
        "sweet_component": "agave_nectar"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check structure
    assert data["name"] == "Classic Margarita"
    assert "structure" in data
    assert data["structure"]["base_spirit"] == "tequila"
    assert data["structure"]["base_oz"] == 2.0
    
    # Check analysis
    assert "analysis" in data
    assert "final_abv" in data["analysis"]
    assert "dilution_needed" in data["analysis"]
    assert "balance_check" in data["analysis"]
    
    # Check method notes
    assert "method_notes" in data
    assert len(data["method_notes"]) > 0


def test_design_old_fashioned():
    """Design a stirred old fashioned"""
    response = client.post("/bar/design", json={
        "name": "Old Fashioned",
        "base_spirit": "bourbon",
        "base_abv": 45.0,
        "base_oz": 2.0,
        "acid_oz": 0.0,
        "sweet_oz": 0.25,
        "method": "stirred",
        "sweet_component": "simple_syrup"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["name"] == "Old Fashioned"
    # Stirred drinks should show longer dilution time
    assert any("stir" in note.lower() for note in data["method_notes"])


def test_design_invalid_method():
    """Test invalid cocktail method"""
    response = client.post("/bar/design", json={
        "name": "Bad Cocktail",
        "base_spirit": "vodka",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "method": "invalid_method"
    })
    
    assert response.status_code == 422  # Validation error


# ============================================================================
# BATCH PRODUCTION TESTS
# ============================================================================

def test_batch_margarita_100_servings():
    """Create batch formula for 100 margaritas"""
    response = client.post("/bar/batch", json={
        "cocktail_name": "Batch Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "servings": 100,
        "acid_type": "stable_acid"  # Required for batching
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check batch details
    assert data["cocktail_name"] == "Batch Margarita"
    assert data["servings"] == 100
    assert data["total_volume_oz"] > 0
    assert data["total_volume_ml"] > 0
    
    # Check ingredient amounts
    ingredients = data["ingredient_amounts"]
    assert "base_spirit_oz" in ingredients
    assert "acid_oz" in ingredients
    assert "sweet_oz" in ingredients
    assert "water_oz" in ingredients  # Pre-dilution
    
    # Base spirit should be 200 oz (2 oz × 100)
    assert ingredients["base_spirit_oz"] == pytest.approx(200.0, rel=0.1)
    
    # Check storage notes
    assert "storage_notes" in data
    assert len(data["storage_notes"]) > 0
    assert data["shelf_life_days"] > 0


def test_batch_rejects_fresh_citrus():
    """Batch production should reject fresh citrus"""
    response = client.post("/bar/batch", json={
        "cocktail_name": "Bad Batch",
        "base_spirit": "vodka",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "servings": 50,
        "acid_type": "fresh_citrus"  # Should fail
    })
    
    assert response.status_code == 400
    assert "fresh citrus cannot be batched" in response.json()["detail"].lower()


def test_batch_minimum_servings():
    """Test minimum servings validation"""
    response = client.post("/bar/batch", json={
        "cocktail_name": "Too Small",
        "base_spirit": "rum",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "servings": 5,  # Below minimum
        "acid_type": "stable_acid"
    })
    
    assert response.status_code == 422  # Validation error


# ============================================================================
# FROZEN MACHINE TESTS
# ============================================================================

def test_frozen_margarita_machine():
    """Calculate frozen margarita machine specs"""
    response = client.post("/bar/frozen-machine", json={
        "cocktail_name": "Frozen Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 1.5,  # More sugar for frozen - 2x standard
        "target_brix": 14.0
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check frozen machine specs
    assert data["cocktail_name"] == "Frozen Margarita"
    assert data["total_base_volume_oz"] > 0
    assert data["water_to_add_oz"] > 0
    
    # Check ABV is in safe range (5-15% for frozen machines)
    assert 5.0 <= data["final_abv"] <= 15.0
    
    # Check Brix target
    assert data["brix_target"] == 14.0
    
    # Check machine settings
    assert "machine_settings" in data
    assert "freeze_temp_f" in data["machine_settings"]
    assert "auger_speed" in data["machine_settings"]
    
    # Check validation
    assert "validation" in data
    assert data["validation"]["abv_safe"] is True
    assert data["validation"]["brix_safe"] is True


def test_frozen_machine_high_brix():
    """Test frozen machine with high Brix (edge of range)"""
    response = client.post("/bar/frozen-machine", json={
        "cocktail_name": "Sweet Frozen Daiquiri",
        "base_spirit": "rum",
        "base_abv": 40.0,
        "base_oz": 1.5,
        "acid_oz": 0.75,
        "sweet_oz": 1.0,  # Higher sugar
        "target_brix": 17.0  # High but acceptable
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should work but may have warnings
    assert data["brix_target"] == 17.0


# ============================================================================
# DRAFT SYSTEM TESTS
# ============================================================================

def test_draft_negroni_5_gallon():
    """Calculate draft Negroni for 5-gallon keg"""
    response = client.post("/bar/draft-system", json={
        "cocktail_name": "Draft Negroni",
        "base_spirit": "gin",
        "base_abv": 40.0,
        "base_oz": 1.5,
        "acid_oz": 0.0,  # Negroni has no citrus
        "sweet_oz": 1.5,  # Vermouth + Campari
        "keg_size_gallons": 5.0,
        "target_carbonation_volumes": 2.5
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check draft system specs
    assert data["cocktail_name"] == "Draft Negroni"
    assert data["keg_size_gallons"] == 5.0
    assert data["total_servings"] > 0
    
    # Check ingredient amounts in gallons
    ingredients = data["ingredient_amounts_gallons"]
    assert "base_spirit" in ingredients
    assert "sweet" in ingredients
    assert "water" in ingredients
    
    # Check carbonation specs
    carb_spec = data["carbonation_spec"]
    assert "co2_volumes" in carb_spec
    assert carb_spec["co2_volumes"] == 2.5
    assert "psi_required" in carb_spec
    
    # Check serving pressure
    assert data["serving_pressure_psi"] > 0
    
    # Check shelf life
    assert data["shelf_life_days"] > 0


def test_draft_system_15_gallon_keg():
    """Test draft system with larger keg"""
    response = client.post("/bar/draft-system", json={
        "cocktail_name": "Draft Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "keg_size_gallons": 15.5,  # Full-size keg
        "target_carbonation_volumes": 3.0
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["keg_size_gallons"] == 15.5
    # Should have significantly more servings than 5-gallon
    assert data["total_servings"] > 200


# ============================================================================
# SYSTEM INFO TESTS
# ============================================================================

def test_get_dilution_profiles():
    """Get standard dilution profiles"""
    response = client.get("/bar/dilution-profiles")
    
    assert response.status_code == 200
    data = response.json()
    
    # Check profiles exist
    assert "dilution_profiles" in data
    profiles = data["dilution_profiles"]
    
    # Check key methods
    assert "shaken" in profiles
    assert "stirred" in profiles
    assert "built" in profiles
    assert "frozen_machine" in profiles
    
    # Check shaken profile details
    shaken = profiles["shaken"]
    assert "target_percent" in shaken
    assert "ice_type" in shaken
    
    # Check notes
    assert "notes" in data
    assert len(data["notes"]) > 0


def test_get_cocktail_theory():
    """Get cocktail theory and principles"""
    response = client.get("/bar/cocktail-theory")
    
    assert response.status_code == 200
    data = response.json()
    
    # Check axioms
    assert "axioms" in data
    assert len(data["axioms"]) > 0
    assert "consistency_beats_creativity_under_volume" in data["axioms"]
    
    # Check failure modes
    assert "failure_modes" in data
    assert "too_sour" in data["failure_modes"]
    assert "watery" in data["failure_modes"]
    
    # Check structural pillars
    assert "structural_pillars" in data
    assert len(data["structural_pillars"]) == 5  # 5 pillars of cocktail structure
    
    # Check production principles
    assert "production_principles" in data
    assert len(data["production_principles"]) > 0


def test_health_check():
    """Test bar chef API health"""
    response = client.get("/bar/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "operational"
    assert data["engine"] == "BarChefEngine"
    assert "features" in data
    
    # Check key features
    features = data["features"]
    assert "cocktail_design" in features
    assert "batch_production" in features
    assert "frozen_machine_specs" in features
    assert "draft_system_specs" in features


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_margarita_full_workflow():
    """Test complete workflow: design → batch → frozen → draft"""
    
    # 1. Design single serving
    design_response = client.post("/bar/design", json={
        "name": "Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "method": "shaken",
        "acid_type": "fresh_citrus"
    })
    assert design_response.status_code == 200
    design_data = design_response.json()
    assert "final_abv" in design_data["analysis"]
    
    # 2. Create batch formula
    batch_response = client.post("/bar/batch", json={
        "cocktail_name": "Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "servings": 50,
        "acid_type": "stable_acid"
    })
    assert batch_response.status_code == 200
    batch_data = batch_response.json()
    assert batch_data["servings"] == 50
    
    # 3. Calculate frozen machine specs
    frozen_response = client.post("/bar/frozen-machine", json={
        "cocktail_name": "Frozen Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "target_brix": 14.0
    })
    assert frozen_response.status_code == 200
    frozen_data = frozen_response.json()
    assert frozen_data["validation"]["abv_safe"] is True
    
    # 4. Calculate draft system
    draft_response = client.post("/bar/draft-system", json={
        "cocktail_name": "Draft Margarita",
        "base_spirit": "tequila",
        "base_abv": 40.0,
        "base_oz": 2.0,
        "acid_oz": 1.0,
        "sweet_oz": 0.75,
        "keg_size_gallons": 5.0,
        "target_carbonation_volumes": 2.5
    })
    assert draft_response.status_code == 200
    draft_data = draft_response.json()
    assert draft_data["total_servings"] > 0


def test_api_root_includes_bar_chef():
    """Verify bar chef is exposed in API root"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "endpoints" in data
    assert "bar_chef" in data["endpoints"]
    assert data["endpoints"]["bar_chef"] == "/bar/*"
