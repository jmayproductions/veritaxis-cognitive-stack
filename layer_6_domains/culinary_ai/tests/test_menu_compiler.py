"""
Unit tests for Menu Compiler Engine
Tests menu generation, balance analysis, and constraints.
"""

import pytest
from engines.menu_compiler import MenuCompiler, MenuCompilationRequest, MenuInputMode, MenuStyle, MenuTheme
from core.schemas.canon import CuisineAnchor
from core.schemas.taste import TasteAxis


class TestMenuCompiler:
    """Test suite for Menu Compiler functionality"""
    
    @pytest.fixture
    def compiler(self):
        """Create compiler instance for tests"""
        return MenuCompiler()
    
    def test_compile_from_theme(self, compiler):
        """Test menu compilation from theme"""
        theme = MenuTheme(
            description="Greek bar menu",
            cuisine_anchors=[CuisineAnchor.GREEK],
            taste_emphasis=[TasteAxis.ACID, TasteAxis.UMAMI],
            service_style=MenuStyle.BAR_MENU
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.BAR_MENU,
            theme=theme,
            max_dishes=8
        )
        
        result = compiler.compile_menu(request)
        
        assert result is not None
        assert result.menu is not None
        assert len(result.menu.items) <= 8
        assert result.overall_score > 0
    
    def test_tasting_menu_structure(self, compiler):
        """Test tasting menu has proper progression"""
        theme = MenuTheme(
            description="French tasting menu",
            cuisine_anchors=[CuisineAnchor.FRENCH],
            taste_emphasis=[],
            service_style=MenuStyle.TASTING
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.TASTING,
            theme=theme,
            max_dishes=12
        )
        
        result = compiler.compile_menu(request)
        
        # Should have multiple courses (at least 2 sections)
        assert len(result.menu.skeleton.sections) >= 2
        # Should have good progression score
        assert result.balance_analysis.progression_score >= 6
    
    def test_bar_menu_small_plates(self, compiler):
        """Test bar menu focuses on small plates"""
        theme = MenuTheme(
            description="Italian bar menu",
            cuisine_anchors=[CuisineAnchor.ITALIAN],
            taste_emphasis=[],
            service_style=MenuStyle.BAR_MENU
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.BAR_MENU,
            theme=theme,
            max_dishes=10
        )
        
        result = compiler.compile_menu(request)
        
        # Bar menus should have 6-12 items
        assert 6 <= len(result.menu.items) <= 12
        # Should have small plates section
        section_names = [s.section_name.lower() for s in result.menu.skeleton.sections]
        assert any('small' in name or 'share' in name for name in section_names)
    
    def test_balance_analysis(self, compiler):
        """Test menu balance analysis"""
        theme = MenuTheme(
            description="Thai menu",
            cuisine_anchors=[CuisineAnchor.THAI],
            taste_emphasis=[TasteAxis.HEAT, TasteAxis.ACID],
            service_style=MenuStyle.A_LA_CARTE
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.A_LA_CARTE,
            theme=theme,
            max_dishes=8
        )
        
        result = compiler.compile_menu(request)
        
        # Should have balance analysis
        assert result.balance_analysis is not None
        assert result.balance_analysis.progression_score >= 0
        assert result.balance_analysis.progression_score <= 10
        
        # Should identify dominant axes
        if theme.taste_emphasis:
            # Dominant should include emphasized tastes
            dominant_values = [ax.value for ax in result.balance_analysis.dominant_axes]
            # At least one emphasis should be dominant
            assert any(emphasis in dominant_values for emphasis in [ax.value for ax in theme.taste_emphasis])
    
    def test_prep_overlaps(self, compiler):
        """Test prep overlap detection"""
        theme = MenuTheme(
            description="Greek menu",
            cuisine_anchors=[CuisineAnchor.GREEK],
            taste_emphasis=[],
            service_style=MenuStyle.BAR_MENU
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.BAR_MENU,
            theme=theme,
            max_dishes=8
        )
        
        result = compiler.compile_menu(request)
        
        # Should detect shared ingredients
        assert len(result.prep_overlaps) > 0
        
        # Common Greek ingredients should appear
        overlap_ingredients = [o.ingredient_name.lower() for o in result.prep_overlaps]
        assert any('olive oil' in ing or 'lemon' in ing for ing in overlap_ingredients)
    
    def test_dish_count_constraint(self, compiler):
        """Test max_dishes constraint is respected"""
        theme = MenuTheme(
            description="Simple menu",
            cuisine_anchors=[CuisineAnchor.ITALIAN],
            taste_emphasis=[],
            service_style=MenuStyle.FAST_CASUAL
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.FAST_CASUAL,
            theme=theme,
            max_dishes=5
        )
        
        result = compiler.compile_menu(request)
        
        # Should not exceed max_dishes
        assert len(result.menu.items) <= 5
    
    def test_reset_dish_detection(self, compiler):
        """Test detection of palate reset dishes"""
        theme = MenuTheme(
            description="Tasting menu",
            cuisine_anchors=[CuisineAnchor.FRENCH],
            taste_emphasis=[],
            service_style=MenuStyle.TASTING
        )
        
        request = MenuCompilationRequest(
            mode=MenuInputMode.FROM_THEME,
            style=MenuStyle.TASTING,
            theme=theme,
            max_dishes=12
        )
        
        result = compiler.compile_menu(request)
        
        # Tasting menus should have reset dish
        # (or be flagged if missing)
        assert isinstance(result.balance_analysis.has_reset_dish, bool)
    
    def test_multiple_cuisines(self, compiler):
        """Test fusion menu with multiple cuisines"""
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
            max_dishes=8
        )
        
        result = compiler.compile_menu(request)
        
        # Should compile successfully with multiple cuisines
        assert result is not None
        assert len(result.menu.items) > 0
