"""
Tests for Chef Intelligence and Investor Pitch API Endpoints
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from api.app import app

client = TestClient(app)


class TestChefIntelligenceAPI:
    """Test chef intelligence endpoints"""
    
    def test_health(self):
        """Health check should work"""
        response = client.get("/chef/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "operational"
    
    def test_validate_fundamentals(self):
        """Should validate kitchen fundamentals"""
        request = {
            "mise": {
                "ingredients_measured": True,
                "ingredients_positioned": True,
                "tools_ready": True,
                "workspace_clear": True
            },
            "heat": {
                "pan_preheated": True,
                "heat_matches_food": True,
                "moisture_content_considered": True
            },
            "seasoning": {
                "phases": ["initial", "mid_cook", "finish"],
                "tasted_repeatedly": True
            }
        }
        
        response = client.post("/chef/fundamentals/validate", json=request)
        if response.status_code != 200:
            print(f"Error: {response.json()}")
        assert response.status_code == 200
        data = response.json()
        assert "fundamentals_solid" in data
        assert "critical_issues" in data
        assert "warnings" in data
    
    def test_fundamentals_with_issues(self):
        """Should identify fundamental issues"""
        request = {
            "mise": {
                "ingredients_measured": False,
                "ingredients_positioned": False,
                "tools_ready": False,
                "workspace_clear": False
            },
            "heat": {
                "pan_preheated": False,
                "heat_matches_food": False,
                "moisture_content_considered": False
            },
            "seasoning": {
                "phases": ["initial"],
                "tasted_repeatedly": False
            }
        }
        
        response = client.post("/chef/fundamentals/validate", json=request)
        assert response.status_code == 200
        data = response.json()
        assert data["fundamentals_solid"] == False
        assert len(data["critical_issues"]) > 0
    
    def test_evaluate_ingredient(self):
        """Should evaluate ingredient quality"""
        request = {
            "name": "Heirloom Tomato",
            "roles": ["acid", "sweetness", "aroma"],
            "freshness": "peak",
            "seasonal": True
        }
        
        response = client.post("/chef/ingredient/evaluate", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "usable" in data
        assert "quality_level" in data
        assert "seasonal_advantage" in data
    
    def test_validate_fat_usage(self):
        """Should validate fat for temperature"""
        request = {
            "fat_type": "butter",
            "cooking_temperature": "high"
        }
        
        response = client.post("/chef/fat/validate", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data
        assert "issues" in data
        assert "guidance" in data
    
    def test_plan_acid_strategy(self):
        """Should plan acid strategy"""
        request = {
            "richness_level": "heavy",
            "cooking_time": "long",
            "brightness_desired": True
        }
        
        response = client.post("/chef/acid/plan", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "source" in data
        assert "timing" in data
        assert "amount" in data
    
    def test_select_cooking_method(self):
        """Should select appropriate cooking method"""
        request = {
            "ingredient_moisture": "medium",
            "ingredient_structure": "tender",
            "desired_outcome": "caramelized"
        }
        
        response = client.post("/chef/cooking-method/select", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "recommended_method" in data
        assert "appropriate" in data
        assert "reasoning" in data
    
    def test_assess_palate(self):
        """Should assess palate proficiency"""
        request = {
            "can_taste_salt_levels": True,
            "can_taste_acid_levels": True,
            "can_taste_fat_levels": True,
            "can_taste_sweetness_levels": True,
            "can_detect_bitterness": True,
            "tastes_repeatedly": True
        }
        
        response = client.post("/chef/palate/assess", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "proficiency_score" in data
        assert "proficiency_level" in data
        assert "meets_minimum" in data
    
    def test_get_setup_checklist(self):
        """Should return kitchen setup checklist"""
        response = client.get("/chef/setup/checklist")
        assert response.status_code == 200
        data = response.json()
        assert "checklist" in data
        assert isinstance(data["checklist"], list)
        assert len(data["checklist"]) > 0


class TestInvestorPitchAPI:
    """Test investor pitch endpoints"""
    
    def test_health(self):
        """Health check should work"""
        response = client.get("/pitch/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "operational"
    
    def test_get_audiences(self):
        """Should return target audiences"""
        response = client.get("/pitch/audiences")
        assert response.status_code == 200
        data = response.json()
        assert "audiences" in data
        assert len(data["audiences"]) > 0
        assert any(a["value"] == "seed" for a in data["audiences"])
    
    def test_generate_pitch_minimal(self):
        """Should generate pitch with minimal inputs"""
        request = {
            "concept_name": "Test Concept",
            "cuisine_anchor": "Italian",
            "service_style": "Casual",
            "target_audience": "seed"
        }
        
        response = client.post("/pitch/generate", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "concept_name" in data
        assert "slides" in data
        assert len(data["slides"]) > 0
        assert "validation_passed" in data
    
    def test_generate_pitch_with_menu(self):
        """Should generate pitch with complete menu"""
        request = {
            "concept_name": "Fire & Herb Mediterranean",
            "cuisine_anchor": "greek",
            "service_style": "casual",
            "seat_count": 50,
            "avg_ticket": 32.0,
            "city": "Austin, TX",
            "target_audience": "seed",
            "menu": {
                "name": "Mediterranean Fire",
                "service_style": "casual",
                "cuisine_identity": "Greek-Turkish",
                "dishes": [
                    {
                        "name": "Charred Octopus",
                        "role": "signature",
                        "cuisine": "greek",
                        "acid": 8,
                        "fat": 4,
                        "heat": 2,
                        "umami": 7,
                        "technique": "grill",
                        "cost_level": "high",
                        "station": "grill",
                        "prep_time": 90,
                        "service_time": 120,
                        "canon_compliant": True
                    },
                    {
                        "name": "Lemon Chicken",
                        "role": "crowd",
                        "cuisine": "greek",
                        "acid": 7,
                        "fat": 5,
                        "heat": 1,
                        "umami": 6,
                        "technique": "roast",
                        "cost_level": "medium",
                        "station": "oven",
                        "prep_time": 60,
                        "service_time": 90,
                        "canon_compliant": True
                    },
                    {
                        "name": "Cucumber Salad",
                        "role": "reset",
                        "cuisine": "greek",
                        "acid": 9,
                        "fat": 2,
                        "heat": 0,
                        "umami": 1,
                        "technique": "knife_work",
                        "cost_level": "low",
                        "station": "cold",
                        "prep_time": 10,
                        "service_time": 30,
                        "canon_compliant": True
                    }
                ]
            }
        }
        
        response = client.post("/pitch/generate", json=request)
        assert response.status_code == 200
        data = response.json()
        assert data["concept_name"] == "Fire & Herb Mediterranean"
        assert len(data["slides"]) >= 5  # Should have full deck
        assert "one_pager" in data
    
    def test_pitch_slides_structure(self):
        """Slides should have proper structure"""
        request = {
            "concept_name": "Test Restaurant",
            "cuisine_anchor": "Italian",
            "service_style": "Casual",
            "target_audience": "angel"
        }
        
        response = client.post("/pitch/generate", json=request)
        assert response.status_code == 200
        data = response.json()
        
        for slide in data["slides"]:
            assert "slide_number" in slide
            assert "title" in slide
            assert "content" in slide
            assert isinstance(slide["content"], list)
    
    def test_validation_issues_reported(self):
        """Should report validation issues for weak concepts"""
        request = {
            "concept_name": "Weak Concept",
            "cuisine_anchor": "fusion",
            "service_style": "casual",
            "target_audience": "seed",
            "menu": {
                "name": "Weak Menu",
                "service_style": "casual",
                "dishes": [
                    {
                        "name": "Dish 1",
                        "role": "crowd",
                        "cuisine": "fusion",
                        "acid": 2,
                        "fat": 9,
                        "heat": 0,
                        "umami": 3,
                        "technique": "complex",
                        "cost_level": "high",
                        "station": "sauté",
                        "prep_time": 240,
                        "service_time": 300,
                        "canon_compliant": True
                    }
                ]
            }
        }
        
        response = client.post("/pitch/generate", json=request)
        assert response.status_code == 200
        data = response.json()
        # Weak menu might have validation issues
        assert "validation_issues" in data


class TestAPIIntegration:
    """Test cross-endpoint integration"""
    
    def test_chef_intelligence_and_pitch_integration(self):
        """Both new endpoints should be accessible"""
        chef_response = client.get("/chef/health")
        pitch_response = client.get("/pitch/health")
        
        assert chef_response.status_code == 200
        assert pitch_response.status_code == 200
    
    def test_root_includes_new_endpoints(self):
        """Root endpoint should list new routes"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "endpoints" in data
        assert "chef_intelligence" in data["endpoints"]
        assert "investor_pitch" in data["endpoints"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
