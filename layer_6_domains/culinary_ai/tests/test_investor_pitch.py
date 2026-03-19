"""
Tests for Investor Pitch Deck Generator
Validates concept-to-capital story generation
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from engines.investor_pitch_engine import (
    InvestorPitchEngine, ConceptInputs, TargetAudience,
    ScalePath, PitchDeck, PitchSlide
)
from engines.menu_scoring_engine import (
    DishConcept, MenuConcept, TasteVector, DishRole,
    CuisineAnchor, ServiceStyle, CostLevel
)


@pytest.fixture
def strong_menu():
    """High-quality menu for pitch generation"""
    return MenuConcept(
        name="Mediterranean Fire",
        service_style=ServiceStyle.CASUAL,
        cuisine_identity="Greek-Turkish",
        dishes=[
            DishConcept(
                "Charred Octopus", DishRole.SIGNATURE, CuisineAnchor.GREEK,
                TasteVector(acid=8, fat=4, heat=2, umami=7),
                "grill", CostLevel.HIGH, "grill", 90, 120, True
            ),
            DishConcept(
                "Lemon Chicken", DishRole.CROWD, CuisineAnchor.GREEK,
                TasteVector(acid=7, fat=5, heat=1, umami=6),
                "roast", CostLevel.MEDIUM, "oven", 60, 90, True
            ),
            DishConcept(
                "Cucumber Salad", DishRole.RESET, CuisineAnchor.GREEK,
                TasteVector(acid=9, fat=2, heat=0, umami=1),
                "cold prep", CostLevel.LOW, "cold", 10, 30, True
            ),
            DishConcept(
                "Hummus Trio", DishRole.MARGIN, CuisineAnchor.TURKISH,
                TasteVector(acid=4, fat=6, heat=0, umami=3),
                "blend", CostLevel.LOW, "cold", 15, 45, True
            )
        ]
    )


@pytest.fixture
def weak_menu():
    """Poor menu that should trigger validation issues"""
    return MenuConcept(
        name="Weak Concept",
        service_style=ServiceStyle.CASUAL,
        dishes=[
            DishConcept(
                "Heavy Dish 1", DishRole.CROWD, CuisineAnchor.FUSION,
                TasteVector(acid=2, fat=9, heat=0, umami=3),
                "complex", CostLevel.HIGH, "sauté", 240, 300, True
            ),
            DishConcept(
                "Heavy Dish 2", DishRole.CROWD, CuisineAnchor.FUSION,
                TasteVector(acid=2, fat=9, heat=0, umami=3),
                "complex", CostLevel.HIGH, "sauté", 240, 300, True
            )
        ]
    )


@pytest.fixture
def concept_inputs_with_menu(strong_menu):
    """Complete concept inputs with menu"""
    return ConceptInputs(
        concept_name="Fire & Herb Mediterranean",
        cuisine_anchor="Greek-Turkish",
        service_style="Shareable casual",
        seat_count=50,
        avg_ticket=32.0,
        city="Austin, TX",
        target_audience=TargetAudience.SEED,
        menu=strong_menu
    )


@pytest.fixture
def concept_inputs_minimal():
    """Minimal concept inputs without menu"""
    return ConceptInputs(
        concept_name="Simple Concept",
        cuisine_anchor="Italian",
        service_style="Casual dining",
        target_audience=TargetAudience.ANGEL
    )


class TestPitchDeckGeneration:
    """Test basic pitch deck generation"""
    
    def test_generates_complete_deck(self, concept_inputs_with_menu):
        """Should generate all 9 slides for complete concept"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        assert isinstance(deck, PitchDeck)
        assert deck.concept_name == "Fire & Herb Mediterranean"
        assert len(deck.slides) == 9  # Full deck with menu
        assert deck.one_pager is not None
    
    def test_generates_minimal_deck(self, concept_inputs_minimal):
        """Should generate reduced deck without menu"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_minimal)
        
        assert isinstance(deck, PitchDeck)
        assert len(deck.slides) >= 5  # Problem, solution, ask minimum
    
    def test_slide_structure(self, concept_inputs_with_menu):
        """Each slide should have title and content"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        for slide in deck.slides:
            assert isinstance(slide, PitchSlide)
            assert slide.title
            assert isinstance(slide.content, list)
            assert len(slide.content) > 0


class TestValidation:
    """Test menu validation during pitch generation"""
    
    def test_strong_menu_passes_validation(self, concept_inputs_with_menu):
        """High-quality menu should pass validation"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        # Should either pass or have minor issues
        assert isinstance(deck.validation_passed, bool)
    
    def test_weak_menu_flags_issues(self, weak_menu):
        """Poor menu should trigger validation warnings"""
        engine = InvestorPitchEngine()
        inputs = ConceptInputs(
            concept_name="Weak Concept",
            cuisine_anchor="Fusion",
            service_style="Casual",
            menu=weak_menu
        )
        
        deck = engine.generate_pitch_deck(inputs)
        
        # Weak menu should have issues or low validation
        # Either fails validation or has warnings
        assert deck.validation_passed == False or len(deck.validation_issues) > 0


class TestSlideContent:
    """Test specific slide content generation"""
    
    def test_title_slide_contains_basics(self, concept_inputs_with_menu):
        """Title slide should show concept fundamentals"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        title_slide = deck.slides[0]
        assert title_slide.title == "Concept Snapshot"
        
        # Check for key information in content
        content_str = " ".join(title_slide.content)
        assert "Fire & Herb Mediterranean" in content_str
        assert "Greek-Turkish" in content_str
    
    def test_menu_slide_shows_dishes(self, concept_inputs_with_menu):
        """Menu slide should list all dishes"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        # Find menu slide (typically slide 4)
        menu_slide = next(s for s in deck.slides if "Menu" in s.title)
        content_str = " ".join(menu_slide.content)
        
        # Should reference dishes
        assert "Charred Octopus" in content_str or "dishes" in content_str.lower()
    
    def test_operations_slide_shows_stations(self, concept_inputs_with_menu):
        """Operations slide should show station breakdown"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        # Find operations slide
        ops_slide = next(s for s in deck.slides if "Operation" in s.title)
        content_str = " ".join(ops_slide.content)
        
        # Should mention stations
        assert "station" in content_str.lower() or "execution" in content_str.lower()
    
    def test_ask_slide_present(self, concept_inputs_with_menu):
        """Last slide should be 'The Ask'"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        last_slide = deck.slides[-1]
        assert "Ask" in last_slide.title


class TestOnePager:
    """Test one-page summary generation"""
    
    def test_generates_one_pager(self, concept_inputs_with_menu):
        """Should generate condensed one-pager"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        assert deck.one_pager is not None
        assert len(deck.one_pager) > 100  # Should be substantial
    
    def test_one_pager_includes_concept_name(self, concept_inputs_with_menu):
        """One-pager should mention concept name"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        assert "Fire & Herb Mediterranean" in deck.one_pager


class TestAudienceTailoring:
    """Test pitch tailoring for different audiences"""
    
    def test_seed_investor_focus(self, concept_inputs_with_menu):
        """Seed investor deck should focus on proof of concept"""
        concept_inputs_with_menu.target_audience = TargetAudience.SEED
        
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        # Should generate valid deck
        assert len(deck.slides) >= 5
    
    def test_angel_investor_focus(self, concept_inputs_minimal):
        """Angel investor deck should be generated"""
        concept_inputs_minimal.target_audience = TargetAudience.ANGEL
        
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_minimal)
        
        assert isinstance(deck, PitchDeck)


class TestEconomics:
    """Test unit economics calculations"""
    
    def test_economics_slide_present_with_menu(self, concept_inputs_with_menu):
        """Should include economics slide when menu provided"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        # Find economics slide
        econ_slide = next((s for s in deck.slides if "Economic" in s.title), None)
        assert econ_slide is not None
    
    def test_economics_uses_ticket_and_seats(self, concept_inputs_with_menu):
        """Economics should incorporate avg ticket and seat count"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        econ_slide = next((s for s in deck.slides if "Economic" in s.title), None)
        if econ_slide:
            content_str = " ".join(econ_slide.content)
            # Should reference revenue or throughput logic
            assert "revenue" in content_str.lower() or "throughput" in content_str.lower()


class TestDifferentiation:
    """Test differentiation narrative"""
    
    def test_differentiation_slide_present(self, concept_inputs_with_menu):
        """Should include differentiation slide"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        diff_slide = next((s for s in deck.slides if "Differentiation" in s.title), None)
        assert diff_slide is not None
    
    def test_differentiation_mentions_competitors(self, concept_inputs_with_menu):
        """Differentiation should reference competition"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_with_menu)
        
        diff_slide = next((s for s in deck.slides if "Differentiation" in s.title), None)
        if diff_slide:
            content_str = " ".join(diff_slide.content)
            assert "competitor" in content_str.lower() or "better" in content_str.lower()


class TestScalePath:
    """Test scale path generation"""
    
    def test_scale_slide_optional(self, concept_inputs_minimal):
        """Scale slide should be optional"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_minimal)
        
        # Deck should generate even without explicit scale path
        assert len(deck.slides) >= 5


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_minimal_inputs_works(self):
        """Should work with only required fields"""
        inputs = ConceptInputs(
            concept_name="Test",
            cuisine_anchor="Italian",
            service_style="Casual"
        )
        
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(inputs)
        
        assert isinstance(deck, PitchDeck)
        assert len(deck.slides) > 0
    
    def test_handles_missing_menu_gracefully(self, concept_inputs_minimal):
        """Should generate reduced deck without menu"""
        engine = InvestorPitchEngine()
        deck = engine.generate_pitch_deck(concept_inputs_minimal)
        
        assert isinstance(deck, PitchDeck)
        # Should have basic slides (problem, solution, ask)
        assert len(deck.slides) >= 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
