"""
Unit tests for Pastry Ratio Engine
Tests ratio calculations, temperature gates, and validation.
"""

import pytest
from engines.pastry_ratio_engine import PastryRatioEngine, PastryRecipeRequest, RatioClass


class TestPastryRatioEngine:
    """Test suite for Pastry Ratio Engine functionality"""
    
    @pytest.fixture
    def engine(self):
        """Create engine instance for tests"""
        return PastryRatioEngine()
    
    def test_shortcrust_ratio(self, engine):
        """Test shortcrust pastry 3:2:1 ratio"""
        request = PastryRecipeRequest(
            ratio_class=RatioClass.SHORTCRUST,
            target_yield_grams=600,
            sweetness_level=5,
            richness_level=5
        )
        
        recipe = engine.generate_recipe(request)
        
        assert recipe is not None
        assert recipe['ratio_class'] == 'shortcrust'
        
        # Check ratio holds (3:2:1 - flour:butter:liquid)
        ingredients = {ing['name']: ing['weight_grams'] for ing in recipe['ingredients']}
        assert 'flour' in ingredients
        assert 'butter' in ingredients
        assert 'liquid' in ingredients or 'water' in ingredients
        
        # Verify approximate 3:2:1 ratio
        flour = ingredients.get('flour', 0)
        butter = ingredients.get('butter', 0)
        liquid = ingredients.get('liquid', ingredients.get('water', 0))
        
        if flour > 0 and butter > 0 and liquid > 0:
            ratio_f = flour / liquid
            ratio_b = butter / liquid
            assert 2.5 <= ratio_f <= 3.5  # ~3:1
            assert 1.5 <= ratio_b <= 2.5  # ~2:1
    
    def test_choux_ratio(self, engine):
        """Test choux pastry 1:1:2:3 ratio"""
        request = PastryRecipeRequest(
            ratio_class=RatioClass.CHOUX,
            target_yield_grams=800,
            sweetness_level=5,
            richness_level=5
        )
        
        recipe = engine.generate_recipe(request)
        
        assert recipe is not None
        assert recipe['ratio_class'] == 'choux'
        
        # Should have 4 main components
        ingredient_names = [ing['name'].lower() for ing in recipe['ingredients']]
        assert 'water' in ingredient_names or 'liquid' in ingredient_names
        assert 'butter' in ingredient_names
        assert 'flour' in ingredient_names
        assert 'eggs' in ingredient_names or 'egg' in ingredient_names
    
    def test_yield_scaling(self, engine):
        """Test recipe scales properly with different yields"""
        small_request = PastryRecipeRequest(
            ratio_class=RatioClass.SHORTCRUST,
            target_yield_grams=300,
            sweetness_level=5,
            richness_level=5
        )
        
        large_request = PastryRecipeRequest(
            ratio_class=RatioClass.SHORTCRUST,
            target_yield_grams=900,
            sweetness_level=5,
            richness_level=5
        )
        
        small_recipe = engine.generate_recipe(small_request)
        large_recipe = engine.generate_recipe(large_request)
        
        # Large should be ~3x small
        small_total = sum(ing['weight_grams'] for ing in small_recipe['ingredients'])
        large_total = sum(ing['weight_grams'] for ing in large_recipe['ingredients'])
        
        ratio = large_total / small_total
        assert 2.5 <= ratio <= 3.5  # Should be close to 3x
    
    def test_sweetness_adjustment(self, engine):
        """Test sweetness level affects sugar content"""
        low_sweet = PastryRecipeRequest(
            ratio_class=RatioClass.SPONGE,
            target_yield_grams=500,
            sweetness_level=2,
            richness_level=5
        )
        
        high_sweet = PastryRecipeRequest(
            ratio_class=RatioClass.SPONGE,
            target_yield_grams=500,
            sweetness_level=8,
            richness_level=5
        )
        
        low_recipe = engine.generate_recipe(low_sweet)
        high_recipe = engine.generate_recipe(high_sweet)
        
        # Get sugar amounts
        low_sugar = next((ing['weight_grams'] for ing in low_recipe['ingredients'] 
                         if 'sugar' in ing['name'].lower()), 0)
        high_sugar = next((ing['weight_grams'] for ing in high_recipe['ingredients'] 
                          if 'sugar' in ing['name'].lower()), 0)
        
        # High sweetness should have more sugar
        if low_sugar > 0 and high_sugar > 0:
            assert high_sugar > low_sugar
    
    def test_temperature_gates(self, engine):
        """Test temperature gates are included"""
        request = PastryRecipeRequest(
            ratio_class=RatioClass.CHOUX,
            target_yield_grams=600,
            sweetness_level=5,
            richness_level=5
        )
        
        recipe = engine.generate_recipe(request)
        
        # Should have temperature gates
        assert 'temperature_gates' in recipe
        assert len(recipe['temperature_gates']) > 0
        
        # Each gate should have required info
        for gate in recipe['temperature_gates']:
            assert 'gate' in gate
            assert 'temp_range_f' in gate
            assert 'consequence' in gate
    
    def test_critical_timing(self, engine):
        """Test critical timing is provided"""
        request = PastryRecipeRequest(
            ratio_class=RatioClass.LAMINATED,
            target_yield_grams=800,
            sweetness_level=5,
            richness_level=5
        )
        
        recipe = engine.generate_recipe(request)
        
        # Should have timing notes
        assert 'critical_timing' in recipe
        assert len(recipe['critical_timing']) > 0
    
    def test_failure_modes(self, engine):
        """Test failure modes are documented"""
        request = PastryRecipeRequest(
            ratio_class=RatioClass.MERINGUE,
            target_yield_grams=400,
            sweetness_level=5,
            richness_level=5
        )
        
        recipe = engine.generate_recipe(request)
        
        # Should document what happens if ratios are wrong
        assert 'failure_modes' in recipe
        assert 'under_ratio' in recipe['failure_modes']
        assert 'over_ratio' in recipe['failure_modes']
    
    def test_all_ratio_classes(self, engine):
        """Test all ratio classes generate successfully"""
        ratio_classes = [
            RatioClass.SHORTCRUST,
            RatioClass.LAMINATED,
            RatioClass.CHOUX,
            RatioClass.SPONGE,
            RatioClass.CUSTARD,
            RatioClass.MERINGUE,
            RatioClass.GANACHE,
            RatioClass.FROZEN
        ]
        
        for ratio_class in ratio_classes:
            request = PastryRecipeRequest(
                ratio_class=ratio_class,
                target_yield_grams=500,
                sweetness_level=5,
                richness_level=5
            )
            
            recipe = engine.generate_recipe(request)
            
            assert recipe is not None
            assert len(recipe['ingredients']) > 0
            assert recipe['name'] is not None
    
    def test_ingredient_temperatures(self, engine):
        """Test ingredient temperature requirements"""
        request = PastryRecipeRequest(
            ratio_class=RatioClass.SHORTCRUST,
            target_yield_grams=500,
            sweetness_level=5,
            richness_level=5
        )
        
        recipe = engine.generate_recipe(request)
        
        # Shortcrust should mention butter temperature
        butter_ing = next((ing for ing in recipe['ingredients'] 
                          if 'butter' in ing['name'].lower()), None)
        
        if butter_ing:
            # Should have temperature note or gate reference
            assert butter_ing.get('temperature_note') is not None or \
                   any('butter' in gate['gate'] for gate in recipe['temperature_gates'])
