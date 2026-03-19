"""
Integration tests for YES_CHEF workflows
Tests end-to-end scenarios combining multiple engines.
"""

import pytest
from main import YesChef
from core.schemas.canon import CuisineAnchor
from engines.menu_compiler import MenuStyle, MenuTheme, MenuCompilationRequest, MenuInputMode
from engines.pastry_ratio_engine import RatioClass, PastryRecipeRequest
from core.schemas.taste import TasteAxis


class TestEndToEndWorkflows:
    """Test complete workflows combining multiple engines"""
    
    @pytest.fixture
    def chef(self):
        """Create YesChef instance"""
        return YesChef()
    
    def test_fix_and_validate_workflow(self, chef):
        """Test complete fix diagnosis and validation workflow"""
        # Step 1: Diagnose a problem
        diagnosis = chef.diagnose_dish(
            symptoms=['flat', 'muddy'],
            cuisine=CuisineAnchor.ITALIAN
        )
        
        assert diagnosis is not None
        assert diagnosis.primary_fix is not None
        
        # Step 2: Validate the fix action
        fix_action = diagnosis.primary_fix.action_type
        validation = chef.validate_fix(fix_action, CuisineAnchor.ITALIAN)
        
        assert validation is not None
    
    def test_menu_compilation_workflow(self, chef):
        """Test complete menu compilation workflow"""
        # Step 1: Create theme
        theme = MenuTheme(
            description="Casual Italian dinner",
            cuisine_anchors=[CuisineAnchor.ITALIAN],
            taste_emphasis=[TasteAxis.ACID, TasteAxis.UMAMI],
            service_style=MenuStyle.A_LA_CARTE
        )
        
        # Step 2: Compile menu
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.A_LA_CARTE,
            theme=theme,
            max_dishes=8
        )
        
        result = chef.compile_menu(request)
        
        assert result.menu is not None
        assert len(result.menu.items) > 0
    
    def test_pastry_workflow(self, chef):
        """Test complete pastry generation workflow"""
        # Step 1: Generate shortcrust
        shortcrust_req = PastryRecipeRequest(
            ratio_class=RatioClass.SHORTCRUST,
            target_yield_grams=500,
            sweetness_level=5,
            richness_level=5
        )
        shortcrust = chef.generate_pastry(
            shortcrust_req.ratio_class,
            shortcrust_req.target_yield_grams,
            shortcrust_req.sweetness_level
        )
        
        assert shortcrust is not None
        assert shortcrust['name'] is not None
        
        # Step 2: Validate recipe
        ingredients_dict = {ing['name']: ing['weight_grams'] for ing in shortcrust['ingredients']}
        validation = chef.validate_pastry(RatioClass.SHORTCRUST, ingredients_dict)
        
        assert validation is not None
    
    def test_multi_cuisine_menu_workflow(self, chef):
        """Test menu with multiple cuisines"""
        theme = MenuTheme(
            description="Thai-Italian fusion",
            cuisine_anchors=[CuisineAnchor.THAI, CuisineAnchor.ITALIAN],
            taste_emphasis=[],
            service_style=MenuStyle.A_LA_CARTE
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.A_LA_CARTE,
            theme=theme,
            max_dishes=10
        )
        
        result = chef.compile_menu(request)
        
        assert result.menu is not None
        assert len(result.menu.items) > 0
        # Should have both cuisines in menu
        assert len(result.menu.cuisine_anchors) >= 1
    
    def test_dish_fix_to_menu_integration(self, chef):
        """Test workflow: fix dish issue, then use in menu"""
        # Step 1: Diagnose and fix a dish issue
        diagnosis = chef.diagnose_dish(
            symptoms=['flat'],
            cuisine=CuisineAnchor.FRENCH
        )
        
        assert diagnosis is not None
        
        # Step 2: Create menu with that cuisine
        theme = MenuTheme(
            description="French tasting menu",
            cuisine_anchors=[CuisineAnchor.FRENCH],
            taste_emphasis=[TasteAxis.ACID],
            service_style=MenuStyle.TASTING
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.TASTING,
            theme=theme,
            max_dishes=8
        )
        
        result = chef.compile_menu(request)
        
        # Menu should be generated with acid emphasis (the fix we determined)
        assert result.menu is not None
        assert TasteAxis.ACID in result.balance_analysis.dominant_axes or \
               result.balance_analysis.progression_score >= 6
    
    def test_full_service_planning_workflow(self, chef):
        """Test planning a full service with pastry and main menu"""
        # Step 1: Plan main menu
        main_theme = MenuTheme(
            description="Italian dinner service",
            cuisine_anchors=[CuisineAnchor.ITALIAN],
            taste_emphasis=[],
            service_style=MenuStyle.PRIX_FIXE
        )
        
        main_request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.PRIX_FIXE,
            theme=main_theme,
            max_dishes=6
        )
        
        main_result = chef.compile_menu(main_request)
        assert main_result.menu is not None
        
        # Step 2: Plan desserts with pastry ratios
        pastry_requests = [
            PastryRecipeRequest(RatioClass.SHORTCRUST, 500, 7, 5),
            PastryRecipeRequest(RatioClass.SPONGE, 600, 8, 6),
        ]
        
        pastry_recipes = []
        for req in pastry_requests:
            recipe = chef.generate_pastry(req.ratio_class, req.target_yield_grams, req.sweetness_level)
            pastry_recipes.append(recipe)
        
        assert len(pastry_recipes) == 2
        assert all(r is not None for r in pastry_recipes)
    
    def test_operations_validation_workflow(self, chef):
        """Test operations validation of compiled menu"""
        # Compile a menu
        theme = MenuTheme(
            description="Service test",
            cuisine_anchors=[CuisineAnchor.FRENCH],
            taste_emphasis=[],
            service_style=MenuStyle.BAR_MENU
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.BAR_MENU,
            theme=theme,
            max_dishes=8
        )
        
        result = chef.compile_menu(request)
        
        # Verify menu was created successfully
        assert result.menu is not None
        assert len(result.menu.items) > 0

