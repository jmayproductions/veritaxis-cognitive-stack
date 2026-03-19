"""
YES_CHEF Unit Tests
Tests for core functionality.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pytest
from datetime import datetime

from core.schemas.taste import TasteAxis, TasteAxisValue, TasteVector
from core.schemas.canon import CuisineAnchor, BalanceMethod, Technique, FixHierarchyLayer
from core.schemas.recipe import Recipe, RecipeStep, IngredientWithAmount
from core.schemas.errors import ValidationError
from core.canon.tenets import get_canon_tenets, get_balance_method
from core.canon.enforcement import CanonEnforcementEngine
from engines.fix_my_dish import FixMyDishEngine


class TestTasteSchemas:
    """Test taste-related schemas."""
    
    def test_taste_axis_value_creation(self):
        """Test creating a valid taste axis value."""
        axis_value = TasteAxisValue(
            axis=TasteAxis.ACID,
            preference_score=7,
            tolerance_min=5,
            tolerance_max=9
        )
        assert axis_value.preference_score == 7
        assert axis_value.tolerance_min == 5
        assert axis_value.tolerance_max == 9
    
    def test_taste_axis_value_validation(self):
        """Test taste axis value validation."""
        with pytest.raises(ValueError):
            TasteAxisValue(
                axis=TasteAxis.ACID,
                preference_score=11,  # Invalid: > 10
                tolerance_min=5,
                tolerance_max=9
            )
        
        with pytest.raises(ValueError):
            TasteAxisValue(
                axis=TasteAxis.ACID,
                preference_score=7,
                tolerance_min=8,  # Invalid: > preference_score
                tolerance_max=9
            )
    
    def test_taste_vector_creation(self):
        """Test creating a complete taste vector."""
        axes = [
            TasteAxisValue(axis, 5, 3, 7)
            for axis in TasteAxis
        ]
        
        vector = TasteVector(
            axes=axes,
            calibration_timestamp=datetime.now()
        )
        
        assert vector.profile_completeness == 1.0
        assert len(vector.axes) == len(TasteAxis)
    
    def test_taste_vector_incomplete(self):
        """Test that incomplete taste vector fails."""
        axes = [
            TasteAxisValue(TasteAxis.ACID, 5, 3, 7),
            TasteAxisValue(TasteAxis.SWEET, 5, 3, 7)
        ]
        
        with pytest.raises(ValueError):
            TasteVector(
                axes=axes,
                calibration_timestamp=datetime.now()
            )


class TestCanonEnforcement:
    """Test canon enforcement."""
    
    def test_load_canon_tenets(self):
        """Test loading canon tenets for cuisines."""
        french_tenets = get_canon_tenets(CuisineAnchor.FRENCH)
        assert len(french_tenets) > 0
        assert all(t.cuisine_anchor == CuisineAnchor.FRENCH for t in french_tenets)
        
        thai_tenets = get_canon_tenets(CuisineAnchor.THAI)
        assert len(thai_tenets) > 0
    
    def test_balance_methods(self):
        """Test balance method retrieval."""
        assert get_balance_method(CuisineAnchor.FRENCH) == BalanceMethod.SEQUENTIAL
        assert get_balance_method(CuisineAnchor.THAI) == BalanceMethod.SIMULTANEOUS
        assert get_balance_method(CuisineAnchor.CHINESE) == BalanceMethod.DYNAMIC
    
    def test_canon_enforcement_engine(self):
        """Test canon enforcement engine initialization."""
        engine = CanonEnforcementEngine()
        
        tenets = engine.load_canon(CuisineAnchor.ITALIAN)
        assert len(tenets) > 0
        
        # Check cache
        assert CuisineAnchor.ITALIAN in engine.loaded_cuisines


class TestFixMyDish:
    """Test Fix My Dish engine."""
    
    def test_fix_my_dish_engine_init(self):
        """Test engine initialization."""
        engine = FixMyDishEngine()
        assert engine.savory_tree is not None
        assert engine.canon_engine is not None
    
    def test_diagnose_flat_dish(self):
        """Test diagnosing a flat dish."""
        engine = FixMyDishEngine()
        
        recommendation = engine.diagnose_and_fix(
            symptoms=["flat"],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        assert recommendation.diagnosis.failure_layer == "balance"
        assert recommendation.diagnosis.failure_type == "too_flat"
        assert recommendation.primary_fix.target == "acid"
        assert "add_salt_first" in recommendation.forbidden_actions
    
    def test_diagnose_too_heavy(self):
        """Test diagnosing a too-heavy dish."""
        engine = FixMyDishEngine()
        
        recommendation = engine.diagnose_and_fix(
            symptoms=["too_heavy"],
            cuisine_anchor=CuisineAnchor.FRENCH
        )
        
        assert recommendation.diagnosis.failure_layer == "balance"
        assert recommendation.primary_fix.target == "acid"
        assert "add_fat" in recommendation.forbidden_actions
    
    def test_diagnose_undercooked(self):
        """Test diagnosing undercooked dish."""
        engine = FixMyDishEngine()
        
        recommendation = engine.diagnose_and_fix(
            symptoms=["undercooked"],
            cuisine_anchor=CuisineAnchor.CHINESE
        )
        
        assert recommendation.diagnosis.failure_layer == "technique"
        assert recommendation.diagnosis.failure_type == "undercooked"
        assert recommendation.primary_fix.target == "continue_cooking"
    
    def test_empty_symptoms_validation(self):
        """Test that empty symptoms list raises error."""
        engine = FixMyDishEngine()
        
        with pytest.raises(ValidationError):
            engine.diagnose_and_fix(
                symptoms=[],
                cuisine_anchor=CuisineAnchor.ITALIAN
            )
    
    def test_contradictory_symptoms(self):
        """Test detection of contradictory symptoms."""
        engine = FixMyDishEngine()
        
        with pytest.raises(ValidationError):
            engine.diagnose_and_fix(
                symptoms=["too_heavy", "too_light"],
                cuisine_anchor=CuisineAnchor.ITALIAN
            )
    
    def test_validate_fix_salt_first(self):
        """Test that salt-first fix is blocked."""
        engine = FixMyDishEngine()
        
        result = engine.validate_proposed_fix(
            fix_action="add_salt",
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        assert result["valid"] is False
        assert any("salt" in v["issue"].lower() for v in result["violations"])
    
    def test_validate_fix_thai_acid_removal(self):
        """Test that removing acid in Thai cuisine is blocked."""
        engine = FixMyDishEngine()
        
        result = engine.validate_proposed_fix(
            fix_action="remove_acid",
            cuisine_anchor=CuisineAnchor.THAI
        )
        
        assert result["valid"] is False
        assert any("acid" in v["issue"].lower() for v in result["violations"])


class TestFixHierarchy:
    """Test fix hierarchy enforcement."""
    
    def test_technique_before_balance(self):
        """Test that technique failures are diagnosed before balance."""
        engine = FixMyDishEngine()
        
        # Undercooked dish also reporting flat
        recommendation = engine.diagnose_and_fix(
            symptoms=["undercooked", "flat"],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        # Should diagnose technique failure first
        assert recommendation.diagnosis.failure_layer == "technique"
    
    def test_balance_before_seasoning(self):
        """Test that balance is checked before seasoning."""
        engine = FixMyDishEngine()
        
        # Flat dish should get balance fix, not seasoning
        recommendation = engine.diagnose_and_fix(
            symptoms=["flat"],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        assert recommendation.diagnosis.failure_layer == "balance"
        assert "add_salt_first" in recommendation.forbidden_actions


def test_example_workflow():
    """Test complete workflow."""
    from yes_chef import YesChef
    
    # Initialize system
    chef = YesChef()
    
    # Diagnose a dish
    recommendation = chef.diagnose_dish(
        symptoms=["too_heavy"],
        cuisine=CuisineAnchor.ITALIAN
    )
    
    assert recommendation.primary_fix.target == "acid"
    assert recommendation.explanation is not None
    
    # Start calibration
    session = chef.start_calibration(user_id="test_user")
    
    assert "session_id" in session
    assert "question" in session
    assert session["total_questions"] >= 10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
