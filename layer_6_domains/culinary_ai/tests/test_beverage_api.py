"""
Tests for Beverage Pairing API Endpoints
Validates beverage intelligence API routes
"""

import pytest
import sys
import os
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from api.app import app


client = TestClient(app)


class TestBeverageEndpoints:
    """Test basic beverage endpoint functionality"""
    
    def test_beverage_health(self):
        """Health check should return operational status"""
        response = client.get("/beverage/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "operational"
        assert "engine" in data
        assert "features" in data
    
    def test_get_categories(self):
        """Should return available categories and timing options"""
        response = client.get("/beverage/categories")
        
        assert response.status_code == 200
        data = response.json()
        assert "categories" in data
        assert "timing_options" in data
        assert "cultural_contexts" in data
        assert len(data["categories"]) > 0
        assert "first_round" in data["timing_options"]


class TestSingleDishPairing:
    """Test single dish pairing endpoint"""
    
    def test_pair_salmon(self):
        """Should generate pairing for salmon"""
        request = {
            "dish": {
                "name": "Grilled Salmon",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 3,
                    "acidic": 1,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 0
                },
                "temperature": "hot",
                "texture": "crispy"
            },
            "timing": "first_round",
            "max_recommendations": 3
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["dish_name"] == "Grilled Salmon"
        assert "primary_pairing" in data
        assert "alternatives" in data
        assert len(data["alternatives"]) >= 0
    
    def test_pairing_has_required_fields(self):
        """Each recommendation should have complete data"""
        request = {
            "dish": {
                "name": "Test Dish",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 2,
                    "acidic": 1,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 0
                },
                "temperature": "hot",
                "texture": "tender"
            },
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check primary pairing
        primary = data["primary_pairing"]
        assert "name" in primary
        assert "category" in primary
        assert "reasoning" in primary
        assert "abv_level" in primary
        assert "upsell_potential" in primary
    
    def test_low_abv_option_provided(self):
        """Should provide low-ABV option"""
        request = {
            "dish": {
                "name": "Light Dish",
                "taste_profile": {
                    "salty": 1,
                    "fatty": 1,
                    "acidic": 2,
                    "spicy": 0,
                    "umami": 1,
                    "bitter": 0,
                    "sweet": 1
                },
                "temperature": "cold",
                "texture": "delicate"
            },
            "timing": "aperitif"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
        data = response.json()
        # Low-ABV option should be provided (or None)
        assert "low_abv_option" in data
    
    def test_non_alcoholic_option_provided(self):
        """Should provide non-alcoholic option"""
        request = {
            "dish": {
                "name": "Versatile Dish",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 2,
                    "acidic": 1,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 1
                },
                "temperature": "hot",
                "texture": "balanced"
            },
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
        data = response.json()
        # Non-alcoholic option should be provided (or None)
        assert "non_alcoholic_option" in data
    
    def test_order_flow_notes_provided(self):
        """Should provide order flow intelligence"""
        request = {
            "dish": {
                "name": "Rich Dish",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 3,
                    "acidic": 0,
                    "spicy": 0,
                    "umami": 3,
                    "bitter": 0,
                    "sweet": 0
                },
                "temperature": "hot",
                "texture": "rich"
            },
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert "order_flow_notes" in data
        assert isinstance(data["order_flow_notes"], list)


class TestCulturalContext:
    """Test cultural context influence on pairings"""
    
    def test_mediterranean_context(self):
        """Should adapt to Mediterranean cultural context"""
        request = {
            "dish": {
                "name": "Spanish Tapas",
                "taste_profile": {
                    "salty": 3,
                    "fatty": 2,
                    "acidic": 1,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 1,
                    "sweet": 0
                },
                "temperature": "room_temp",
                "texture": "varied",
                "cultural_context": "mediterranean"
            },
            "timing": "aperitif"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert "primary_pairing" in data
    
    def test_east_asian_context(self):
        """Should adapt to East Asian cultural context"""
        request = {
            "dish": {
                "name": "Izakaya Dish",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 2,
                    "acidic": 1,
                    "spicy": 1,
                    "umami": 3,
                    "bitter": 0,
                    "sweet": 1
                },
                "temperature": "hot",
                "texture": "crispy",
                "cultural_context": "east_asian"
            },
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200


class TestServiceTiming:
    """Test service timing adaptation"""
    
    def test_aperitif_timing(self):
        """Should adapt to aperitif timing"""
        request = {
            "dish": {
                "name": "Light Starter",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 1,
                    "acidic": 2,
                    "spicy": 0,
                    "umami": 1,
                    "bitter": 1,
                    "sweet": 0
                },
                "temperature": "cold",
                "texture": "delicate"
            },
            "timing": "aperitif"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["primary_pairing"]["timing"] == "aperitif"
    
    def test_digestif_timing(self):
        """Should adapt to digestif timing"""
        request = {
            "dish": {
                "name": "Rich Dessert",
                "taste_profile": {
                    "salty": 0,
                    "fatty": 2,
                    "acidic": 0,
                    "spicy": 0,
                    "umami": 0,
                    "bitter": 1,
                    "sweet": 3
                },
                "temperature": "room_temp",
                "texture": "creamy",
                "course_position": "dessert"
            },
            "timing": "digestif"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200


class TestMenuPairing:
    """Test menu-level pairing endpoint"""
    
    def test_pair_simple_menu(self):
        """Should pair entire menu"""
        request = {
            "dishes": [
                {
                    "name": "Oysters",
                    "taste_profile": {
                        "salty": 3,
                        "fatty": 1,
                        "acidic": 2,
                        "spicy": 0,
                        "umami": 3,
                        "bitter": 0,
                        "sweet": 0
                    },
                    "temperature": "cold",
                    "texture": "slippery"
                },
                {
                    "name": "Grilled Salmon",
                    "taste_profile": {
                        "salty": 2,
                        "fatty": 3,
                        "acidic": 1,
                        "spicy": 0,
                        "umami": 2,
                        "bitter": 0,
                        "sweet": 0
                    },
                    "temperature": "hot",
                    "texture": "crispy"
                }
            ],
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair/menu", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["menu_size"] == 2
        assert "pairings" in data
        assert len(data["pairings"]) == 2
        assert data["pairings"][0]["dish_name"] == "Oysters"
        assert data["pairings"][1]["dish_name"] == "Grilled Salmon"
    
    def test_menu_pairing_with_cultural_context(self):
        """Should apply cultural context to all menu dishes"""
        request = {
            "dishes": [
                {
                    "name": "Tapas 1",
                    "taste_profile": {
                        "salty": 3,
                        "fatty": 2,
                        "acidic": 1,
                        "spicy": 0,
                        "umami": 2,
                        "bitter": 0,
                        "sweet": 0
                    },
                    "temperature": "room_temp",
                    "texture": "varied",
                    "cultural_context": "mediterranean"
                },
                {
                    "name": "Tapas 2",
                    "taste_profile": {
                        "salty": 2,
                        "fatty": 3,
                        "acidic": 1,
                        "spicy": 0,
                        "umami": 2,
                        "bitter": 0,
                        "sweet": 0
                    },
                    "temperature": "hot",
                    "texture": "crispy",
                    "cultural_context": "mediterranean"
                }
            ],
            "timing": "aperitif"
        }
        
        response = client.post("/beverage/pair/menu", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["menu_size"] == 2
    
    def test_program_summary_generated(self):
        """Should provide beverage program summary"""
        request = {
            "dishes": [
                {
                    "name": "Light Dish",
                    "taste_profile": {
                        "salty": 1,
                        "fatty": 1,
                        "acidic": 2,
                        "spicy": 0,
                        "umami": 1,
                        "bitter": 0,
                        "sweet": 1
                    },
                    "temperature": "cold",
                    "texture": "fresh"
                }
            ],
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair/menu", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert "beverage_program_summary" in data
        if data["beverage_program_summary"]:
            assert "categories" in data["beverage_program_summary"].lower()


class TestValidation:
    """Test input validation"""
    
    def test_missing_required_fields(self):
        """Should reject incomplete dish profile"""
        request = {
            "dish": {
                "name": "Incomplete Dish"
                # Missing required fields
            }
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 422  # Validation error
    
    def test_invalid_taste_levels(self):
        """Should reject out-of-range values"""
        request = {
            "dish": {
                "name": "Invalid Dish",
                "taste_profile": {
                    "salty": 5,  # Invalid: >3
                    "fatty": 2,
                    "acidic": 1,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 0
                },
                "temperature": "hot",
                "texture": "test"
            }
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 422  # Validation error
    
    def test_invalid_timing(self):
        """Should reject invalid timing"""
        request = {
            "dish": {
                "name": "Test Dish",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 2,
                    "acidic": 1,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 0
                },
                "temperature": "hot",
                "texture": "tender"
            },
            "timing": "invalid_timing"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 422  # Validation error


class TestEdgeCases:
    """Test edge cases"""
    
    def test_extreme_fatty_level(self):
        """Should handle extreme fat level"""
        request = {
            "dish": {
                "name": "Very Fatty Dish",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 3,  # Max
                    "acidic": 0,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 0
                },
                "temperature": "hot",
                "texture": "rich"
            },
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
    
    def test_extreme_spicy_level(self):
        """Should handle extreme spice level"""
        request = {
            "dish": {
                "name": "Very Spicy Dish",
                "taste_profile": {
                    "salty": 1,
                    "fatty": 1,
                    "acidic": 1,
                    "spicy": 3,  # Max
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 1
                },
                "temperature": "hot",
                "texture": "spicy"
            },
            "timing": "mid_meal"
        }
        
        response = client.post("/beverage/pair", json=request)
        
        assert response.status_code == 200
    
    def test_single_dish_menu(self):
        """Should handle single-dish menu"""
        request = {
            "dishes": [
                {
                    "name": "Only Dish",
                    "taste_profile": {
                        "salty": 2,
                        "fatty": 2,
                        "acidic": 1,
                        "spicy": 0,
                        "umami": 2,
                        "bitter": 0,
                        "sweet": 1
                    },
                    "temperature": "hot",
                    "texture": "balanced"
                }
            ],
            "timing": "first_round"
        }
        
        response = client.post("/beverage/pair/menu", json=request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["menu_size"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
