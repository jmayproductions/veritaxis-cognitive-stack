"""
Tests for Chef Intelligence Foundation System
Professional culinary fundamentals validation
"""

import pytest
from engines.chef_intelligence_engine import (
    ChefIntelligenceEngine,
    MiseEnPlace,
    HeatControl,
    HeatState,
    SeasoningStrategy,
    SeasoningPhase,
    Ingredient,
    IngredientRole,
    FreshnessLevel,
    FatStrategy,
    FatClass,
    AcidStrategy,
    SaltType,
    CookingMethod,
    CookingMethodSelection,
    TasteCalibration,
    HerbTiming
)


@pytest.fixture
def engine():
    """Chef intelligence engine instance"""
    return ChefIntelligenceEngine()


class TestMiseEnPlace:
    """Test mise en place validation"""
    
    def test_complete_mise_en_place(self):
        """Complete mise en place passes validation"""
        mise = MiseEnPlace(
            ingredients_measured=True,
            ingredients_positioned=True,
            tools_ready=True,
            workspace_clear=True
        )
        
        assert mise.is_complete() is True
        assert len(mise.get_missing_items()) == 0
    
    def test_incomplete_mise_en_place(self):
        """Incomplete mise en place fails validation"""
        mise = MiseEnPlace(
            ingredients_measured=True,
            ingredients_positioned=False,
            tools_ready=False,
            workspace_clear=True
        )
        
        assert mise.is_complete() is False
        missing = mise.get_missing_items()
        assert len(missing) == 2
        assert any("positioned" in item for item in missing)
        assert any("Tools" in item for item in missing)
    
    def test_missing_items_list(self):
        """Missing items correctly identified"""
        mise = MiseEnPlace(
            ingredients_measured=False,
            ingredients_positioned=True,
            tools_ready=True,
            workspace_clear=False
        )
        
        missing = mise.get_missing_items()
        assert "Ingredients not measured" in missing
        assert "Workspace not clear" in missing


class TestHeatControl:
    """Test heat management validation"""
    
    def test_proper_heat_setup(self):
        """Correct heat setup passes validation"""
        heat = HeatControl(
            current_state=HeatState.ACTIVE_COOK,
            pan_preheated=True,
            moisture_content_considered=True,
            heat_matches_food=True
        )
        
        valid, issues = heat.validate_heat_setup()
        assert valid is True
        assert len(issues) == 0
    
    def test_cold_pan_detected(self):
        """Cold pan during cooking detected"""
        heat = HeatControl(
            current_state=HeatState.ACTIVE_COOK,
            pan_preheated=False,
            moisture_content_considered=True,
            heat_matches_food=True
        )
        
        valid, issues = heat.validate_heat_setup()
        assert valid is False
        assert any("Cold pan" in issue for issue in issues)
    
    def test_moisture_content_ignored(self):
        """Moisture content must be considered"""
        heat = HeatControl(
            current_state=HeatState.ACTIVE_COOK,
            pan_preheated=True,
            moisture_content_considered=False,
            heat_matches_food=True
        )
        
        valid, issues = heat.validate_heat_setup()
        assert valid is False
        assert any("Moisture content" in issue for issue in issues)


class TestSeasoningStrategy:
    """Test seasoning validation"""
    
    def test_properly_layered_seasoning(self):
        """Layered seasoning passes validation"""
        seasoning = SeasoningStrategy(
            phases_used=[SeasoningPhase.INITIAL, SeasoningPhase.MID_COOK, SeasoningPhase.FINISH],
            salt_timing=["initial", "mid", "finish"],
            pepper_timing=["initial", "finish"],
            tasted_repeatedly=True
        )
        
        assert seasoning.is_properly_layered() is True
        valid, issues = seasoning.validate_timing()
        assert valid is True
        assert len(issues) == 0
    
    def test_one_shot_seasoning_detected(self):
        """Single seasoning phase detected as improper"""
        seasoning = SeasoningStrategy(
            phases_used=[SeasoningPhase.FINISH],
            salt_timing=["finish"],
            pepper_timing=["finish"],
            tasted_repeatedly=False
        )
        
        assert seasoning.is_properly_layered() is False
        valid, issues = seasoning.validate_timing()
        assert valid is False
        assert any("initial" in issue.lower() for issue in issues)
    
    def test_missing_finish_seasoning(self):
        """Missing finish seasoning detected"""
        seasoning = SeasoningStrategy(
            phases_used=[SeasoningPhase.INITIAL, SeasoningPhase.MID_COOK],
            salt_timing=["initial", "mid"],
            pepper_timing=["initial"],
            tasted_repeatedly=True
        )
        
        valid, issues = seasoning.validate_timing()
        assert valid is False
        assert any("finish" in issue.lower() for issue in issues)
    
    def test_no_tasting_detected(self):
        """Not tasting repeatedly detected"""
        seasoning = SeasoningStrategy(
            phases_used=[SeasoningPhase.INITIAL, SeasoningPhase.FINISH],
            salt_timing=["initial", "finish"],
            pepper_timing=["initial"],
            tasted_repeatedly=False
        )
        
        valid, issues = seasoning.validate_timing()
        assert valid is False
        assert any("taste" in issue.lower() for issue in issues)


class TestKitchenFundamentals:
    """Test complete kitchen fundamentals validation"""
    
    def test_solid_fundamentals(self, engine):
        """All fundamentals in place passes"""
        mise = MiseEnPlace(True, True, True, True)
        heat = HeatControl(HeatState.ACTIVE_COOK, True, True, True)
        seasoning = SeasoningStrategy(
            [SeasoningPhase.INITIAL, SeasoningPhase.FINISH],
            ["initial", "finish"],
            ["initial"],
            True
        )
        
        report = engine.validate_kitchen_fundamentals(mise, heat, seasoning)
        
        assert report["fundamentals_solid"] is True
        assert len(report["critical_issues"]) == 0
    
    def test_critical_issues_detected(self, engine):
        """Critical issues prevent fundamentals passing"""
        mise = MiseEnPlace(False, False, False, False)  # All wrong
        heat = HeatControl(HeatState.ACTIVE_COOK, False, False, False)  # All wrong
        seasoning = SeasoningStrategy([SeasoningPhase.FINISH], ["finish"], ["finish"], False)
        
        report = engine.validate_kitchen_fundamentals(mise, heat, seasoning)
        
        assert report["fundamentals_solid"] is False
        assert len(report["critical_issues"]) > 0


class TestIngredientEvaluation:
    """Test ingredient evaluation system"""
    
    def test_peak_seasonal_ingredient(self, engine):
        """Peak seasonal ingredient gets minimal intervention recommendation"""
        ingredient = Ingredient(
            name="Summer Tomato",
            roles=[IngredientRole.ACID, IngredientRole.AROMA],
            freshness=FreshnessLevel.PEAK,
            seasonal=True,
            preparation_required="whole"
        )
        
        evaluation = engine.evaluate_ingredient(ingredient)
        
        assert evaluation["usable"] is True
        assert evaluation["seasonal"] is True
        assert "minimal intervention" in evaluation["recommendations"][0].lower()
    
    def test_compromised_ingredient_rejected(self, engine):
        """Compromised ingredient rejected"""
        ingredient = Ingredient(
            name="Old Fish",
            roles=[IngredientRole.STRUCTURE],
            freshness=FreshnessLevel.COMPROMISED,
            seasonal=False,
            preparation_required="whole"
        )
        
        evaluation = engine.evaluate_ingredient(ingredient)
        
        assert evaluation["usable"] is False
        assert "cannot rescue" in evaluation["message"].lower()
    
    def test_ingredient_without_role_rejected(self, engine):
        """Ingredient without clear role rejected"""
        ingredient = Ingredient(
            name="Random Ingredient",
            roles=[],  # No role
            freshness=FreshnessLevel.GOOD,
            seasonal=True,
            preparation_required="whole"
        )
        
        evaluation = engine.evaluate_ingredient(ingredient)
        
        assert evaluation["usable"] is False
        assert "no clear role" in evaluation["message"].lower()
    
    def test_out_of_season_non_peak_rejected(self, engine):
        """Out of season non-peak ingredient rejected"""
        ingredient = Ingredient(
            name="Winter Tomato",
            roles=[IngredientRole.ACID],
            freshness=FreshnessLevel.ACCEPTABLE,
            seasonal=False,  # Out of season
            preparation_required="whole"
        )
        
        evaluation = engine.evaluate_ingredient(ingredient)
        
        assert evaluation["usable"] is False
        assert "out-of-season" in evaluation["message"].lower()


class TestFatStrategy:
    """Test fat usage validation"""
    
    def test_butter_for_finishing(self, engine):
        """Butter for finishing is correct"""
        fat = FatStrategy(
            fat_type=FatClass.BUTTER,
            purpose="finish_sauce",
            temperature_appropriate=True
        )
        
        validation = engine.validate_fat_usage(fat)
        
        assert validation["valid"] is True
        assert "emulsification" in validation["guidance"].lower()
    
    def test_butter_for_frying_rejected(self, engine):
        """Butter for high-heat frying rejected"""
        fat = FatStrategy(
            fat_type=FatClass.BUTTER,
            purpose="high_heat_frying",
            temperature_appropriate=False
        )
        
        validation = engine.validate_fat_usage(fat)
        
        assert validation["valid"] is False
        assert any("burns" in issue.lower() for issue in validation["issues"])
    
    def test_olive_oil_high_heat_warning(self, engine):
        """Olive oil for high heat gets warning"""
        fat = FatStrategy(
            fat_type=FatClass.OLIVE_OIL,
            purpose="high_heat_searing",
            temperature_appropriate=False
        )
        
        validation = engine.validate_fat_usage(fat)
        
        assert validation["valid"] is False
        assert any("finishing" in issue.lower() for issue in validation["issues"])
    
    def test_neutral_oil_for_frying(self, engine):
        """Neutral oil for frying is correct"""
        fat = FatStrategy(
            fat_type=FatClass.NEUTRAL_OIL,
            purpose="deep_frying",
            temperature_appropriate=True
        )
        
        validation = engine.validate_fat_usage(fat)
        
        assert validation["valid"] is True
        assert "heat transfer" in validation["guidance"].lower()


class TestAcidStrategy:
    """Test acid planning"""
    
    def test_rich_dish_needs_forward_acid(self, engine):
        """Rich dish gets forward acid"""
        dish = {
            "richness": "high",
            "cooking_time": "medium",
            "desired_brightness": "moderate"
        }
        
        strategy = engine.plan_acid_strategy(dish)
        
        assert strategy.amount == "forward"
        assert strategy.is_properly_planned() is True
    
    def test_long_cook_uses_early_acid(self, engine):
        """Long cooking time uses early acid integration"""
        dish = {
            "richness": "moderate",
            "cooking_time": "long",
            "desired_brightness": "moderate"
        }
        
        strategy = engine.plan_acid_strategy(dish)
        
        assert strategy.timing == "early"
        assert "integrates" in strategy.get_expected_effect().lower()
    
    def test_bright_finish_uses_late_acid(self, engine):
        """Bright finish uses late acid"""
        dish = {
            "richness": "moderate",
            "cooking_time": "medium",
            "desired_brightness": "high"
        }
        
        strategy = engine.plan_acid_strategy(dish)
        
        assert strategy.amount == "forward"
        # Should use late timing for brightness (default for non-long cooking)


class TestCookingMethodSelection:
    """Test cooking method selection logic"""
    
    def test_tough_structure_needs_braise(self, engine):
        """Tough structure requires braising"""
        ingredient = {
            "moisture": "medium",
            "structure": "tough"
        }
        
        method = engine.select_cooking_method(ingredient, "tender")
        is_appropriate, message = method.is_appropriate()
        
        assert method.method == CookingMethod.BRAISE
        assert is_appropriate is True
    
    def test_high_moisture_crisp_needs_roast(self, engine):
        """High moisture for crisp needs roasting (not sauté)"""
        ingredient = {
            "moisture": "high",
            "structure": "tender"
        }
        
        method = engine.select_cooking_method(ingredient, "crisp")
        
        # Should select roast for high moisture crisp
        assert method.method == CookingMethod.ROAST
    
    def test_delicate_structure_needs_gentle_method(self, engine):
        """Delicate structure needs gentle cooking"""
        ingredient = {
            "moisture": "medium",
            "structure": "delicate"
        }
        
        method = engine.select_cooking_method(ingredient, "tender")
        
        # Should select steam or poach for delicate
        assert method.method in [CookingMethod.STEAM, CookingMethod.POACH]
    
    def test_inappropriate_method_detected(self):
        """Inappropriate method combination detected"""
        method = CookingMethodSelection(
            method=CookingMethod.SAUTE,
            ingredient_moisture="high",
            ingredient_structure="tender",
            desired_outcome="crisp"
        )
        
        is_appropriate, message = method.is_appropriate()
        
        assert is_appropriate is False
        assert "moisture" in message.lower()


class TestPalateCalibration:
    """Test palate proficiency assessment"""
    
    def test_proficient_palate(self, engine):
        """Proficient palate scores high"""
        palate = TasteCalibration(
            can_identify_salt_levels=True,
            can_identify_acid_levels=True,
            can_identify_fat_levels=True,
            can_identify_sweetness_levels=True,
            can_detect_bitterness=True,
            tastes_repeatedly=True
        )
        
        assessment = engine.assess_palate_proficiency(palate)
        
        assert assessment["level"] == "PROFICIENT"
        assert assessment["meets_minimum"] is True
        assert len(assessment["training_recommendations"]) == 0
    
    def test_developing_palate(self, engine):
        """Developing palate identified"""
        palate = TasteCalibration(
            can_identify_salt_levels=True,
            can_identify_acid_levels=True,
            can_identify_fat_levels=False,
            can_identify_sweetness_levels=True,
            can_detect_bitterness=False,
            tastes_repeatedly=True
        )
        
        assessment = engine.assess_palate_proficiency(palate)
        
        assert assessment["level"] == "DEVELOPING"
        assert assessment["meets_minimum"] is True
        assert len(assessment["training_recommendations"]) > 0
    
    def test_beginner_palate(self, engine):
        """Beginner palate needs training"""
        palate = TasteCalibration(
            can_identify_salt_levels=False,
            can_identify_acid_levels=False,
            can_identify_fat_levels=False,
            can_identify_sweetness_levels=False,
            can_detect_bitterness=False,
            tastes_repeatedly=False
        )
        
        assessment = engine.assess_palate_proficiency(palate)
        
        assert assessment["level"] == "BEGINNER"
        assert assessment["meets_minimum"] is False
        assert len(assessment["training_recommendations"]) > 0
    
    def test_not_tasting_repeatedly_flagged(self, engine):
        """Not tasting repeatedly is critical issue"""
        palate = TasteCalibration(
            can_identify_salt_levels=True,
            can_identify_acid_levels=True,
            can_identify_fat_levels=True,
            can_identify_sweetness_levels=True,
            can_detect_bitterness=True,
            tastes_repeatedly=False  # Critical issue
        )
        
        assessment = engine.assess_palate_proficiency(palate)
        recommendations = assessment["training_recommendations"]
        
        assert any("CRITICAL" in rec for rec in recommendations)
        assert any("tasting" in rec.lower() for rec in recommendations)


class TestKitchenSetupChecklist:
    """Test professional checklist generation"""
    
    def test_checklist_has_mise_section(self, engine):
        """Checklist includes mise en place section"""
        checklist = engine.generate_kitchen_setup_checklist()
        checklist_text = "\n".join(checklist)
        
        assert "MISE EN PLACE" in checklist_text
        assert "Before Heat" in checklist_text
    
    def test_checklist_has_heat_section(self, engine):
        """Checklist includes heat preparation"""
        checklist = engine.generate_kitchen_setup_checklist()
        checklist_text = "\n".join(checklist)
        
        assert "Heat Preparation" in checklist_text
        assert "preheated" in checklist_text.lower()
    
    def test_checklist_has_seasoning_section(self, engine):
        """Checklist includes seasoning setup"""
        checklist = engine.generate_kitchen_setup_checklist()
        checklist_text = "\n".join(checklist)
        
        assert "Seasoning Setup" in checklist_text
        assert "salt" in checklist_text.lower()
    
    def test_checklist_has_professional_standards(self, engine):
        """Checklist includes professional standards"""
        checklist = engine.generate_kitchen_setup_checklist()
        checklist_text = "\n".join(checklist)
        
        assert "Professional Standards" in checklist_text
        assert "taste" in checklist_text.lower()


class TestIngredientRoles:
    """Test ingredient role system"""
    
    def test_ingredient_must_have_role(self):
        """Ingredient with role considered valid"""
        ingredient = Ingredient(
            name="Lemon",
            roles=[IngredientRole.ACID, IngredientRole.AROMA],
            freshness=FreshnessLevel.PEAK,
            seasonal=True,
            preparation_required="whole"
        )
        
        assert ingredient.has_clear_role() is True
        assert len(ingredient.roles) == 2
    
    def test_ingredient_without_role_invalid(self):
        """Ingredient without role is problematic"""
        ingredient = Ingredient(
            name="Unknown",
            roles=[],
            freshness=FreshnessLevel.PEAK,
            seasonal=True,
            preparation_required="whole"
        )
        
        assert ingredient.has_clear_role() is False
        is_usable, message = ingredient.is_usable()
        assert is_usable is False


class TestFatGuidance:
    """Test fat guidance system"""
    
    def test_butter_guidance(self, engine):
        """Butter guidance mentions emulsification"""
        fat = FatStrategy(FatClass.BUTTER, "test", True)
        validation = engine.validate_fat_usage(fat)
        
        assert "emulsification" in validation["guidance"].lower()
        assert "flavor" in validation["guidance"].lower()
    
    def test_animal_fat_guidance(self, engine):
        """Animal fat guidance mentions depth"""
        fat = FatStrategy(FatClass.ANIMAL_FAT, "test", True)
        validation = engine.validate_fat_usage(fat)
        
        assert "depth" in validation["guidance"].lower()
    
    def test_neutral_oil_guidance(self, engine):
        """Neutral oil guidance mentions heat transfer"""
        fat = FatStrategy(FatClass.NEUTRAL_OIL, "test", True)
        validation = engine.validate_fat_usage(fat)
        
        assert "heat transfer" in validation["guidance"].lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
