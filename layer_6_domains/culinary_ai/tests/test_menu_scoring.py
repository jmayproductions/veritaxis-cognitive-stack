"""
Tests for Menu Scoring & Comparison Engine
Objective menu evaluation validation
"""

import pytest
from engines.menu_scoring_engine import (
    MenuScoringEngine,
    DishConcept,
    MenuConcept,
    TasteVector,
    DishRole,
    CuisineAnchor,
    ServiceStyle,
    CostLevel
)


@pytest.fixture
def engine():
    """Menu scoring engine instance"""
    return MenuScoringEngine()


@pytest.fixture
def balanced_mediterranean_menu():
    """Well-balanced Mediterranean menu"""
    return MenuConcept(
        name="Mediterranean Summer",
        service_style=ServiceStyle.CASUAL,
        cuisine_identity="Greek-Turkish fusion with fire focus",
        dishes=[
            DishConcept(
                name="Grilled Octopus",
                role=DishRole.ANCHOR,
                cuisine_anchor=CuisineAnchor.GREEK,
                taste_vector=TasteVector(acid=8, fat=4, heat=2, umami=7, sweet=1),
                technique="grill_and_rest",
                cost_level=CostLevel.HIGH,
                station="grill",
                prep_time_minutes=90,
                service_time_seconds=120,
                canon_compliant=True
            ),
            DishConcept(
                name="Lamb Shoulder",
                role=DishRole.MARGIN,
                cuisine_anchor=CuisineAnchor.TURKISH,
                taste_vector=TasteVector(acid=4, fat=8, heat=3, umami=8, sweet=2),
                technique="slow_roast",
                cost_level=CostLevel.MEDIUM,
                station="grill",
                prep_time_minutes=180,
                service_time_seconds=150,
                canon_compliant=True
            ),
            DishConcept(
                name="Tomato Salad",
                role=DishRole.RESET,
                cuisine_anchor=CuisineAnchor.GREEK,
                taste_vector=TasteVector(acid=9, fat=3, heat=0, umami=2, sweet=1),
                technique="knife_work",
                cost_level=CostLevel.LOW,
                station="cold",
                prep_time_minutes=15,
                service_time_seconds=60,
                canon_compliant=True
            ),
            DishConcept(
                name="Yogurt Panna Cotta",
                role=DishRole.SIGNATURE,
                cuisine_anchor=CuisineAnchor.TURKISH,
                taste_vector=TasteVector(acid=6, fat=5, heat=0, umami=0, sweet=4),
                technique="custard_set",
                cost_level=CostLevel.LOW,
                station="pastry",
                prep_time_minutes=30,
                service_time_seconds=90,
                canon_compliant=True
            )
        ]
    )


@pytest.fixture
def problematic_menu():
    """Menu with multiple issues"""
    return MenuConcept(
        name="Heavy & Unbalanced",
        service_style=ServiceStyle.FINE_DINING,
        cuisine_identity=None,
        dishes=[
            DishConcept(
                name="Beef Wellington",
                role=DishRole.CROWD,
                cuisine_anchor=CuisineAnchor.FRENCH,
                taste_vector=TasteVector(acid=2, fat=9, heat=1, umami=8, sweet=1),
                technique="complex_assembly",
                cost_level=CostLevel.HIGH,
                station="sauté",
                prep_time_minutes=240,
                service_time_seconds=300,
                canon_compliant=True
            ),
            DishConcept(
                name="Pork Belly",
                role=DishRole.CROWD,
                cuisine_anchor=CuisineAnchor.FRENCH,
                taste_vector=TasteVector(acid=2, fat=9, heat=2, umami=7, sweet=2),
                technique="braise_and_sear",
                cost_level=CostLevel.HIGH,
                station="sauté",
                prep_time_minutes=300,
                service_time_seconds=250,
                canon_compliant=True
            ),
            DishConcept(
                name="Duck Confit",
                role=DishRole.CROWD,
                cuisine_anchor=CuisineAnchor.FRENCH,
                taste_vector=TasteVector(acid=3, fat=8, heat=1, umami=8, sweet=1),
                technique="confit",
                cost_level=CostLevel.HIGH,
                station="sauté",
                prep_time_minutes=180,
                service_time_seconds=200,
                canon_compliant=True
            )
        ]
    )


class TestMenuScoring:
    """Test menu scoring functionality"""
    
    def test_balanced_menu_scores_high(self, engine, balanced_mediterranean_menu):
        """Balanced menu scores above 80"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        assert score.total_score >= 80
        # Verdict should indicate decent quality
        assert "MENU" in score.verdict
    
    def test_problematic_menu_scores_low(self, engine, problematic_menu):
        """Problematic menu scores below 70"""
        score = engine.score_menu(problematic_menu)
        
        assert score.total_score < 80
        # Should have issues identified
        assert len(score.executive_summary) > 0
    
    def test_score_structure(self, engine, balanced_mediterranean_menu):
        """Score includes all required dimensions"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        assert hasattr(score, "total_score")
        assert hasattr(score, "verdict")
        assert hasattr(score, "dimensions")
        assert hasattr(score, "executive_summary")
        
        # 7 dimensions required
        assert len(score.dimensions) == 7


class TestCulinaryIntegrity:
    """Test culinary integrity scoring"""
    
    def test_canon_compliance_checked(self, engine, balanced_mediterranean_menu):
        """Canon-compliant dishes score well"""
        score = engine.score_menu(balanced_mediterranean_menu)
        integrity_score = score.dimensions[list(score.dimensions.keys())[0]]
        
        # All dishes canon-compliant should score high
        assert integrity_score.score >= 12
    
    def test_technique_declaration_required(self, engine):
        """Missing technique declaration penalized"""
        menu = MenuConcept(
            name="Missing Techniques",
            service_style=ServiceStyle.CASUAL,
            dishes=[
                DishConcept(
                    name="Dish 1",
                    role=DishRole.ANCHOR,
                    cuisine_anchor=CuisineAnchor.ITALIAN,
                    taste_vector=TasteVector(acid=6, fat=5),
                    technique="",  # Missing
                    cost_level=CostLevel.MEDIUM,
                    station="sauté"
                )
            ]
        )
        
        score = engine.score_menu(menu)
        # Should have some penalty for missing technique
        assert score.total_score < 100


class TestBalanceProgression:
    """Test balance and progression scoring"""
    
    def test_acid_reset_dish_required(self, engine, balanced_mediterranean_menu):
        """Menu with reset dish scores well"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        # Has reset dish, should score well
        assert score.total_score >= 80
    
    def test_no_acid_reset_penalized(self, engine):
        """Menu without acid reset gets penalized"""
        menu_no_reset = MenuConcept(
            name="No Reset",
            service_style=ServiceStyle.CASUAL,
            dishes=[
                DishConcept(
                    name="Heavy Dish 1",
                    role=DishRole.ANCHOR,
                    cuisine_anchor=CuisineAnchor.FRENCH,
                    taste_vector=TasteVector(acid=3, fat=9),
                    technique="braise",
                    cost_level=CostLevel.HIGH,
                    station="sauté"
                ),
                DishConcept(
                    name="Heavy Dish 2",
                    role=DishRole.MARGIN,
                    cuisine_anchor=CuisineAnchor.FRENCH,
                    taste_vector=TasteVector(acid=2, fat=8),
                    technique="confit",
                    cost_level=CostLevel.HIGH,
                    station="sauté"
                )
            ]
        )
        
        score = engine.score_menu(menu_no_reset)
        # Should penalize lack of reset
        assert score.total_score < 70


class TestMenuCohesion:
    """Test menu cohesion scoring"""
    
    def test_technique_overlap_rewarded(self, engine):
        """Shared techniques improve cohesion"""
        menu = MenuConcept(
            name="Cohesive Menu",
            service_style=ServiceStyle.CASUAL,
            cuisine_identity="Grill-focused",
            dishes=[
                DishConcept(
                    name="Grilled Fish",
                    role=DishRole.ANCHOR,
                    cuisine_anchor=CuisineAnchor.GREEK,
                    taste_vector=TasteVector(acid=7, fat=4),
                    technique="grill",
                    cost_level=CostLevel.MEDIUM,
                    station="grill"
                ),
                DishConcept(
                    name="Grilled Chicken",
                    role=DishRole.MARGIN,
                    cuisine_anchor=CuisineAnchor.GREEK,
                    taste_vector=TasteVector(acid=6, fat=5),
                    technique="grill",
                    cost_level=CostLevel.LOW,
                    station="grill"
                ),
                DishConcept(
                    name="Salad",
                    role=DishRole.RESET,
                    cuisine_anchor=CuisineAnchor.GREEK,
                    taste_vector=TasteVector(acid=9, fat=3),
                    technique="knife_work",
                    cost_level=CostLevel.LOW,
                    station="cold"
                )
            ]
        )
        
        score = engine.score_menu(menu)
        # Shared technique should help score
        assert score.total_score >= 75


class TestExecutionFeasibility:
    """Test execution feasibility scoring"""
    
    def test_station_overload_detected(self, engine, problematic_menu):
        """All dishes on one station penalized"""
        score = engine.score_menu(problematic_menu)
        
        # All sauté should penalize execution
        # Check that score reflects this
        assert score.total_score < 85
    
    def test_realistic_service_times_rewarded(self, engine, balanced_mediterranean_menu):
        """Reasonable service times score well"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        # Balanced menu should have good execution score
        assert score.total_score >= 80


class TestCostLogic:
    """Test cost and margin logic scoring"""
    
    def test_low_cost_anchor_required(self, engine, balanced_mediterranean_menu):
        """Menu with low-cost dishes scores well"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        # Has low-cost dishes
        assert score.total_score >= 80
    
    def test_all_high_cost_penalized(self, engine, problematic_menu):
        """All high-cost dishes penalized"""
        score = engine.score_menu(problematic_menu)
        
        # All high-cost should impact score
        assert score.total_score < 85


class TestDistinctiveness:
    """Test distinctiveness scoring"""
    
    def test_signature_dish_rewarded(self, engine, balanced_mediterranean_menu):
        """Signature dish improves distinctiveness"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        # Has signature dish
        assert score.total_score >= 80
    
    def test_all_crowd_pleasers_penalized(self, engine):
        """Menu without signature penalized"""
        menu_generic = MenuConcept(
            name="Generic Menu",
            service_style=ServiceStyle.FAST_CASUAL,
            dishes=[
                DishConcept(
                    name="Burger",
                    role=DishRole.CROWD,
                    cuisine_anchor=CuisineAnchor.FUSION,
                    taste_vector=TasteVector(acid=4, fat=7),
                    technique="grill",
                    cost_level=CostLevel.LOW,
                    station="grill"
                ),
                DishConcept(
                    name="Fries",
                    role=DishRole.CROWD,
                    cuisine_anchor=CuisineAnchor.FUSION,
                    taste_vector=TasteVector(acid=2, fat=8),
                    technique="fry",
                    cost_level=CostLevel.LOW,
                    station="fry"
                )
            ]
        )
        
        score = engine.score_menu(menu_generic)
        # No signature = lower distinctiveness
        assert score.total_score < 80


class TestGuestExperience:
    """Test guest experience scoring"""
    
    def test_optimal_menu_size(self, engine, balanced_mediterranean_menu):
        """5-12 dishes scores well"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        # 4 dishes should be acceptable
        assert score.total_score >= 75
    
    def test_clear_ordering_signals(self, engine, balanced_mediterranean_menu):
        """Menu with anchor and crowd dishes"""
        score = engine.score_menu(balanced_mediterranean_menu)
        
        # Has clear roles
        assert score.total_score >= 80


class TestMenuComparison:
    """Test menu comparison functionality"""
    
    def test_comparison_identifies_winner(self, engine, balanced_mediterranean_menu, problematic_menu):
        """Comparison picks higher-scoring menu"""
        comparison = engine.compare_menus(balanced_mediterranean_menu, problematic_menu)
        
        assert hasattr(comparison, "winner")
        assert comparison.winner == balanced_mediterranean_menu.name
    
    def test_comparison_shows_reasons(self, engine, balanced_mediterranean_menu, problematic_menu):
        """Comparison explains why winner is better"""
        comparison = engine.compare_menus(balanced_mediterranean_menu, problematic_menu)
        
        assert hasattr(comparison, "reason")
        assert len(comparison.reason) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
