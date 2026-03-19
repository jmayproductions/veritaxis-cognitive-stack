"""
YES_CHEF - Main Entry Point
Production-grade culinary intelligence system.
"""

from typing import Optional
from datetime import datetime
from core.schemas.taste import *
from core.schemas.canon import *
from core.schemas.recipe import *
from core.schemas.menu import *
from core.schemas.errors import *
from core.canon.enforcement import CanonEnforcementEngine
from engines.palate import PalateCalibrationEngine
from engines.fix_my_dish import FixMyDishEngine
from engines.scoring import MenuScoringEngine
from engines.recipe_analyzer import RecipeAnalyzer, RecipeAnalysisResult
from engines.menu_compiler import MenuCompiler
from engines.pastry_ratio_engine import PastryRatioEngine
from engines.operations_engine import OperationsEngine

__version__ = "1.1.0"
__all__ = [
    "YesChef",
    "CanonEnforcementEngine",
    "PalateCalibrationEngine",
    "FixMyDishEngine",
    "MenuScoringEngine",
    "RecipeAnalyzer",
    "MenuCompiler",
    "PastryRatioEngine",
    "OperationsEngine"
]


class YesChef:
    """
    Main orchestration class for YES_CHEF system.
    Provides unified interface to all engines.
    """
    
    def __init__(self):
        """Initialize YES_CHEF system."""
        self.canon = CanonEnforcementEngine()
        self.palate = PalateCalibrationEngine()
        self.fix_my_dish = FixMyDishEngine()
        self.scoring = MenuScoringEngine()
        self.analyzer = RecipeAnalyzer()
        self.menu_compiler = MenuCompiler()
        self.pastry = PastryRatioEngine()
        self.operations = OperationsEngine()
        
        print(f"YES_CHEF v{__version__} initialized")
        print("Modules loaded:")
        print("  - Canon Enforcement (7 cuisines)")
        print("  - Palate Calibration")
        print("  - Fix My Dish")
        print("  - Menu Scoring")
        print("  - Recipe Analysis")
        print("  - Menu Compiler (v1.1)")
        print("  - Pastry Ratio Engine (v1.1)")
        print("  - Operations Engine (v1.1)")
    
    # Palate operations
    def start_calibration(self, user_id: str, depth: str = "standard"):
        """Start palate calibration session."""
        return self.palate.start_calibration(user_id, depth=depth)
    
    def submit_answer(self, session_id: str, question_id: str, answer: str):
        """Submit calibration answer."""
        return self.palate.submit_answer(session_id, question_id, answer)
    
    # Fix My Dish operations
    def diagnose_dish(
        self,
        symptoms: List[str],
        cuisine: CuisineAnchor,
        cooking_method: Optional[Technique] = None
    ):
        """Diagnose and fix a failing dish."""
        return self.fix_my_dish.diagnose_and_fix(
            symptoms=symptoms,
            cuisine_anchor=cuisine,
            cooking_method=cooking_method
        )
    
    def validate_fix(self, fix_action: str, cuisine: CuisineAnchor):
        """Validate a proposed fix."""
        return self.fix_my_dish.validate_proposed_fix(fix_action, cuisine)
    
    # Menu operations
    def score_menu(self, menu: Menu):
        """Score a complete menu."""
        return self.scoring.score_menu(menu)
    
    # Canon operations
    def validate_recipe(self, recipe: Recipe):
        """Validate recipe against canon."""
        return self.canon.validate_recipe(recipe)
    
    def resolve_conflict(self, recipe: Recipe, user_preference: TasteVector, tenet: CuisineTenet):
        """Resolve preference vs canon conflict."""
        return self.canon.resolve_preference_conflict(recipe, user_preference, tenet)
    
    # Recipe generation
    def generate_recipe(self, cuisine: CuisineAnchor, palate_profile: PalateProfile, dish_type: str = "protein", dish_name: Optional[str] = None):
        """Generate a recipe from palate profile."""
        from engines.recipe_engine import RecipeGenerationRequest, RecipeEngine
        engine = RecipeEngine()
        request = RecipeGenerationRequest(
            cuisine_anchor=cuisine,
            palate_profile=palate_profile,
            dish_type=dish_type,
            dish_name=dish_name
        )
        return engine.generate_recipe(request)
    
    # Recipe analysis
    def analyze_recipe(self, recipe: Recipe, cuisine_anchor: CuisineAnchor, target_taste_vector: Optional[TasteVector] = None) -> RecipeAnalysisResult:
        """Analyze a user-submitted recipe for issues and improvements."""
        return self.analyzer.analyze_recipe(recipe, cuisine_anchor, target_taste_vector)
    
    # Menu compilation
    def compile_menu(self, request):
        """Compile a complete menu from recipe, theme, or concept."""
        return self.menu_compiler.compile_menu(request)
    
    # Pastry ratio operations
    def generate_pastry(self, ratio_class, target_yield_grams, sweetness_level=5, richness_level=5):
        """Generate a pastry recipe with precise ratios."""
        from engines.pastry_ratio_engine import PastryRecipeRequest
        request = PastryRecipeRequest(
            ratio_class=ratio_class,
            target_yield_grams=target_yield_grams,
            sweetness_level=sweetness_level,
            richness_level=richness_level
        )
        return self.pastry.generate_recipe(request)
    
    def validate_pastry(self, ratio_class, ingredient_weights):
        """Validate pastry ingredient ratios."""
        return self.pastry.validate_recipe(ratio_class, ingredient_weights)
    
    # Operations validation
    def validate_operations(self, menu, operational_constraints):
        """Validate menu against operational constraints (staffing, equipment, station load)."""
        return self.operations.validate_menu(menu, operational_constraints)


def main():
    """Example usage of YES_CHEF."""
    
    print("=" * 60)
    print("YES_CHEF - Culinary Intelligence System")
    print("=" * 60)
    print()
    
    chef = YesChef()
    print()
    
    # Example 1: Fix a flat dish
    print("EXAMPLE 1: Fix My Dish - Flat Italian Pasta")
    print("-" * 60)
    
    recommendation = chef.diagnose_dish(
        symptoms=["flat"],
        cuisine=CuisineAnchor.ITALIAN
    )
    
    print(f"Diagnosis: {recommendation.diagnosis.failure_type}")
    print(f"Root cause: {recommendation.diagnosis.root_cause}")
    print(f"Fix layer: {recommendation.diagnosis.failure_layer}")
    print()
    print(f"Primary fix: {recommendation.primary_fix.action_type} -> {recommendation.primary_fix.target}")
    print(f"Options: {', '.join(recommendation.primary_fix.specific_options)}")
    print(f"Dosage: {recommendation.primary_fix.dosage}")
    print()
    print(f"DO NOT: {', '.join(recommendation.forbidden_actions)}")
    print()
    print(f"Explanation: {recommendation.explanation}")
    print()
    
    # Example 2: Start palate calibration
    print("EXAMPLE 2: Palate Calibration")
    print("-" * 60)
    
    session = chef.start_calibration(user_id="user_001", depth="quick")
    print(f"Session started: {session['session_id']}")
    print(f"Total questions: {session['total_questions']}")
    print()
    print(f"Question 1: {session['question']['prompt']}")
    print("Options:")
    for i, option in enumerate(session['question']['options'], 1):
        print(f"  {i}. {option}")
    print()
    
    # Simulate answering
    result = chef.submit_answer(
        session_id=session['session_id'],
        question_id=session['question']['question_id'],
        answer=session['question']['options'][1]
    )
    
    print(f"Progress: {result['progress']:.0%}")
    if not result['complete']:
        print(f"Next question: {result['question']['prompt']}")
    
    print()
    
    # Example 3: Generate a recipe
    print("EXAMPLE 3: Recipe Generation - Thai Protein Dish")
    print("-" * 60)
    
    # Create a sample palate profile
    now = datetime.now()
    sample_palate = PalateProfile(
        user_id="user_001",
        taste_vector=TasteVector(
            axes=[
                TasteAxisValue(axis=TasteAxis.ACID, preference_score=8, tolerance_min=5, tolerance_max=10),
                TasteAxisValue(axis=TasteAxis.SWEET, preference_score=6, tolerance_min=3, tolerance_max=8),
                TasteAxisValue(axis=TasteAxis.SALT, preference_score=7, tolerance_min=5, tolerance_max=9),
                TasteAxisValue(axis=TasteAxis.HEAT, preference_score=7, tolerance_min=4, tolerance_max=9),
                TasteAxisValue(axis=TasteAxis.UMAMI, preference_score=8, tolerance_min=6, tolerance_max=10),
                TasteAxisValue(axis=TasteAxis.FAT, preference_score=5, tolerance_min=3, tolerance_max=7),
                TasteAxisValue(axis=TasteAxis.BITTER, preference_score=2, tolerance_min=0, tolerance_max=4),
                TasteAxisValue(axis=TasteAxis.AROMATIC_INTENSITY, preference_score=9, tolerance_min=7, tolerance_max=10),
                TasteAxisValue(axis=TasteAxis.FUNK, preference_score=6, tolerance_min=3, tolerance_max=8),
                TasteAxisValue(axis=TasteAxis.TEXTURE_CONTRAST, preference_score=7, tolerance_min=5, tolerance_max=9),
            ],
            calibration_timestamp=now
        ),
        tolerance_bands=[
            ToleranceBand(axis=TasteAxis.ACID, min=5, max=10),
            ToleranceBand(axis=TasteAxis.SWEET, min=3, max=8),
            ToleranceBand(axis=TasteAxis.SALT, min=5, max=9),
            ToleranceBand(axis=TasteAxis.HEAT, min=4, max=9),
            ToleranceBand(axis=TasteAxis.UMAMI, min=6, max=10),
            ToleranceBand(axis=TasteAxis.FAT, min=3, max=7),
            ToleranceBand(axis=TasteAxis.BITTER, min=0, max=4),
            ToleranceBand(axis=TasteAxis.AROMATIC_INTENSITY, min=7, max=10),
            ToleranceBand(axis=TasteAxis.FUNK, min=3, max=8),
            ToleranceBand(axis=TasteAxis.TEXTURE_CONTRAST, min=5, max=9),
        ],
        created_at=now,
        last_calibration=now
    )
    
    recipe_result = chef.generate_recipe(
        cuisine=CuisineAnchor.THAI,
        palate_profile=sample_palate,
        dish_type="protein",
        dish_name="Thai Aromatic Stir-Fry"
    )
    
    print(f"Recipe generated: {recipe_result.recipe.name}")
    print(f"Cuisine: {recipe_result.recipe.cuisine_anchor.value}")
    print(f"Balance method: {recipe_result.recipe.balance_method.value}")
    print(f"Total time: {recipe_result.recipe.total_time_minutes} minutes")
    print(f"\nIngredients ({len(recipe_result.recipe.ingredients)}):")
    for ing in recipe_result.recipe.ingredients[:5]:  # Show first 5
        ing_name = ing.ingredient if isinstance(ing.ingredient, str) else ing.ingredient.name
        print(f"  - {ing_name} ({ing.amount})")
    print(f"\nSteps: {len(recipe_result.recipe.steps)} total")
    print(f"Canon compliance: {'✅ Yes' if recipe_result.canon_compliance else '❌ No'}")
    if recipe_result.adjustment_notes:
        print(f"\nAdjustment notes:")
        for note in recipe_result.adjustment_notes[:2]:
            print(f"  • {note}")
    
    print()
    
    # Example 4: Analyze a user-submitted recipe
    print("EXAMPLE 4: Recipe Analysis - User Submitted Italian Dish")
    print("-" * 60)
    
    # Create a sample user recipe (with some issues)
    user_recipe = Recipe(
        recipe_id="user_001",
        name="Creamy Pasta with Chicken",
        cuisine_anchor=CuisineAnchor.ITALIAN,
        ingredients=[
            IngredientWithAmount(ingredient="pasta", amount="500g"),
            IngredientWithAmount(ingredient="chicken breast", amount="400g"),
            IngredientWithAmount(ingredient="heavy cream", amount="300ml"),
            IngredientWithAmount(ingredient="butter", amount="50g"),
            IngredientWithAmount(ingredient="cheese", amount="100g"),
            IngredientWithAmount(ingredient="garlic", amount="3 cloves"),
            IngredientWithAmount(ingredient="salt", amount="to taste"),
            IngredientWithAmount(ingredient="black pepper", amount="to taste"),
            IngredientWithAmount(ingredient="dried herbs", amount="1 tsp"),
        ],
        steps=[
            RecipeStep(step_number=1, instruction="Cook pasta according to package", duration_estimate_minutes=10),
            RecipeStep(step_number=2, instruction="Saute chicken in butter until cooked", duration_estimate_minutes=8),
            RecipeStep(step_number=3, instruction="Add cream and cheese, simmer", duration_estimate_minutes=5),
            RecipeStep(step_number=4, instruction="Toss with pasta and season", duration_estimate_minutes=2),
        ],
        technique=Technique.SAUTE,
        balance_method=BalanceMethod.SEQUENTIAL,
        target_taste_vector=TasteVector(
            axes=[
                TasteAxisValue(axis=TasteAxis.ACID, preference_score=0, tolerance_min=0, tolerance_max=2),
                TasteAxisValue(axis=TasteAxis.SWEET, preference_score=1, tolerance_min=0, tolerance_max=3),
                TasteAxisValue(axis=TasteAxis.SALT, preference_score=6, tolerance_min=4, tolerance_max=8),
                TasteAxisValue(axis=TasteAxis.HEAT, preference_score=1, tolerance_min=0, tolerance_max=3),
                TasteAxisValue(axis=TasteAxis.UMAMI, preference_score=7, tolerance_min=5, tolerance_max=9),
                TasteAxisValue(axis=TasteAxis.FAT, preference_score=9, tolerance_min=7, tolerance_max=10),
                TasteAxisValue(axis=TasteAxis.BITTER, preference_score=0, tolerance_min=0, tolerance_max=2),
                TasteAxisValue(axis=TasteAxis.AROMATIC_INTENSITY, preference_score=5, tolerance_min=3, tolerance_max=7),
                TasteAxisValue(axis=TasteAxis.FUNK, preference_score=2, tolerance_min=0, tolerance_max=4),
                TasteAxisValue(axis=TasteAxis.TEXTURE_CONTRAST, preference_score=3, tolerance_min=2, tolerance_max=5),
            ],
            calibration_timestamp=now
        ),
        serves=4,
        total_time_minutes=25
    )
    
    analysis = chef.analyze_recipe(
        recipe=user_recipe,
        cuisine_anchor=CuisineAnchor.ITALIAN
    )
    
    print(f"Recipe: {analysis.recipe_name}")
    print(f"Overall Score: {analysis.overall_score}/100")
    print(f"Canon Compliant: {'✅ Yes' if analysis.canon_compliant else '❌ No'}")
    print()
    print("Detailed Scores:")
    print(f"  Technique: {analysis.technique_score}/100")
    print(f"  Balance: {analysis.balance_score}/100")
    print(f"  Coherence: {analysis.coherence_score}/100")
    print()
    
    if analysis.issues:
        print(f"Issues Found ({len(analysis.issues)}):")
        for issue in analysis.issues[:3]:  # Show top 3
            print(f"  [{issue.severity.value.upper()}] {issue.description}")
            print(f"    Fix: {issue.fix_suggestion}")
    
    print()
    print("Priority Fixes:")
    for i, fix in enumerate(analysis.priority_fixes[:3], 1):
        print(f"  {i}. {fix}")
    
    print()
    if analysis.improvement_notes:
        print("Improvement Notes:")
        for note in analysis.improvement_notes[:2]:
            print(f"  • {note}")
    
    print()
    
    # Example 5: Compile a menu from a theme
    print("EXAMPLE 5: Menu Compilation - Mediterranean Bar Menu")
    print("-" * 60)
    
    from engines.menu_compiler import MenuCompilationRequest, MenuInputMode, MenuStyle, MenuTheme
    
    theme = MenuTheme(
        description="Mediterranean coastal bar - fresh, bright, shareable",
        cuisine_anchors=[CuisineAnchor.GREEK, CuisineAnchor.TURKISH],
        taste_emphasis=[TasteAxis.ACID, TasteAxis.AROMATIC_INTENSITY],
        avoid_axes=[TasteAxis.HEAT],
        service_style=MenuStyle.BAR_MENU
    )
    
    menu_request = MenuCompilationRequest(
        mode=MenuInputMode.FROM_THEME,
        style=MenuStyle.BAR_MENU,
        theme=theme,
        max_dishes=8
    )
    
    print("Compiling menu... (this may take a moment)")
    menu_result = chef.compile_menu(menu_request)
    
    print(f"\nMenu: {menu_result.menu.menu_name}")
    print(f"Overall Score: {menu_result.overall_score}/100")
    print(f"Dishes: {len(menu_result.menu.items)}")
    print()
    
    print("Sections:")
    for section in menu_result.menu.skeleton.sections:
        section_items = [item for item in menu_result.menu.items if item.section == section.section_name]
        print(f"  {section.section_name.title()}: {len(section_items)} items")
        for item in section_items[:2]:  # Show first 2 per section
            print(f"    - {item.recipe.name}")
    
    print()
    print("Balance Analysis:")
    print(f"  Progression Score: {menu_result.balance_analysis.progression_score}/10")
    print(f"  Has Reset Dish: {'✅ Yes' if menu_result.balance_analysis.has_reset_dish else '❌ No'}")
    if menu_result.balance_analysis.balance_issues:
        print(f"  Issues: {len(menu_result.balance_analysis.balance_issues)}")
        for issue in menu_result.balance_analysis.balance_issues[:2]:
            print(f"    • {issue}")
    
    print()
    if menu_result.prep_overlaps:
        print(f"Prep Overlaps ({len(menu_result.prep_overlaps)} shared ingredients):")
        for overlap in menu_result.prep_overlaps[:3]:
            print(f"  • {overlap.ingredient_name} (used in {len(overlap.used_in_dishes)} dishes)")
    
    if menu_result.execution_warnings:
        print()
        print("Execution Warnings:")
        for warning in menu_result.execution_warnings[:2]:
            print(f"  ⚠️ {warning}")
    
    print()
    
    # Example 6: Pastry Ratio Engineering - Shortcrust
    print("EXAMPLE 6: Pastry Ratio Engine - Shortcrust Pastry")
    print("-" * 60)
    
    from engines.pastry_ratio_engine import RatioClass, PastryRecipeRequest
    
    # Generate a canonical shortcrust recipe
    pastry_recipe = chef.generate_pastry(
        ratio_class=RatioClass.SHORTCRUST,
        target_yield_grams=500,
        sweetness_level=3  # Less sweet for savory tart
    )
    
    print(f"Recipe: {pastry_recipe['name']}")
    print(f"Ratio Class: {pastry_recipe['ratio_class']}")
    print(f"Target Yield: {pastry_recipe['target_yield_grams']}g")
    print()
    
    print("Ingredients (by ratio):")
    for ing in pastry_recipe['ingredients']:
        temp_note = f" [{ing['temperature_note']}]" if ing['temperature_note'] else ""
        print(f"  {ing['name'].title()}: {ing['weight_grams']}g (ratio {ing['ratio_value']}){temp_note}")
        if ing['timing_note']:
            print(f"    ↳ {ing['timing_note']}")
    
    print()
    print("Temperature Gates:")
    for gate in pastry_recipe['temperature_gates'][:2]:
        print(f"  • {gate['gate']}: {gate['temp_range_f']}")
        print(f"    {gate['consequence']}")
    
    print()
    print("Critical Timing:")
    for timing in pastry_recipe['critical_timing'][:2]:
        print(f"  • {timing}")
    
    print()
    
    # Validate a user's recipe
    print("Validating user shortcrust recipe...")
    user_pastry_weights = {
        "flour": 300,    # Correct would be 273g
        "butter": 200,   # Correct would be 182g  
        "liquid": 100    # Correct (base component)
    }
    
    validation = chef.validate_pastry(RatioClass.SHORTCRUST, user_pastry_weights)
    
    print(f"Valid: {'✅ Yes' if validation.is_valid else '❌ No'}")
    print(f"Ratio Accuracy: {validation.ratio_accuracy:.1f}%")
    
    if validation.issues:
        print()
        print("Issues:")
        for issue in validation.issues[:2]:
            print(f"  ⚠️ {issue}")
    
    if validation.adjustment_notes:
        print()
        print("Adjustments:")
        for note in validation.adjustment_notes[:3]:
            print(f"  • {note}")
    
    # ========================================================================
    # EXAMPLE 7: Operations Engine - Validate Menu Survivability
    # ========================================================================
    print()
    print("=" * 60)
    print("EXAMPLE 7: Operations Engine - Validate Menu Survivability")
    print("-" * 60)
    
    # Create operational constraints for a small restaurant
    from core.schemas.operations import (
        StaffingProfile, StaffRole, SkillTier,
        EquipmentProfile, Equipment,
        StationLoadProfile, Station,
        PrepBudget, ServiceBudget
    )
    from engines.operations_engine import OperationalConstraints
    
    # Staffing: 4 person crew
    staffing = StaffingProfile(
        service_id="dinner_service",
        total_staff=4,
        roles=[
            StaffRole(role="Line Cook 1", tier=SkillTier.T3, count=1, max_concurrent_tasks=4, training_variance=0.05),
            StaffRole(role="Line Cook 2", tier=SkillTier.T2, count=1, max_concurrent_tasks=3, training_variance=0.10),
            StaffRole(role="Prep Cook", tier=SkillTier.T1, count=1, max_concurrent_tasks=2, training_variance=0.15),
            StaffRole(role="Expo", tier=SkillTier.E1, count=1, max_concurrent_tasks=1, training_variance=0.05),
        ],
        peak_capacity_covers_per_hour=40,
        max_concurrent_tickets=12
    )
    
    # Equipment: Limited kitchen
    equipment = EquipmentProfile(
        kitchen_id="main_kitchen",
        equipment=[
            Equipment(equipment_type="grill", capacity=24, capacity_unit="sq_inches", available=True, condition="good", shared=True),
            Equipment(equipment_type="range_burner", capacity=4, capacity_unit="burner_count", available=True, condition="good", shared=True),
            Equipment(equipment_type="oven_convection", capacity=4, capacity_unit="rack_count", available=True, condition="good", shared=True),
            Equipment(equipment_type="fryer", capacity=2, capacity_unit="basket_count", available=True, condition="good", shared=True),
            Equipment(equipment_type="reach_in_freezer", capacity=20, capacity_unit="cubic_feet", available=True, condition="good", shared=True),
        ]
    )
    
    # Stations: 3 active stations
    stations = StationLoadProfile(
        service_id="dinner_service",
        stations=[
            Station(station_id="grill", primary_equipment=["grill"], base_throughput_items_per_hour=40, peak_multiplier=1.3, dependency_risk="LOW"),
            Station(station_id="sauté", primary_equipment=["range_burner"], base_throughput_items_per_hour=35, peak_multiplier=1.4, dependency_risk="MEDIUM"),
            Station(station_id="fry", primary_equipment=["fryer"], base_throughput_items_per_hour=50, peak_multiplier=1.2, dependency_risk="LOW"),
        ],
        peak_hour_expected=True
    )
    
    # Prep budget: 6 hours with 2 people
    prep_budget = PrepBudget(
        service_id="dinner_service",
        prep_staff_hours=2.0,
        prep_window_hours=6.0,
        allocated_prep_time={
            "stocks_bases": 2.0,
            "proteins": 3.0,
            "vegetables": 2.0,
            "sauces": 2.0,
            "pastry": 1.0,
            "mise_en_place": 2.0
        },
        buffer_percentage=0.15
    )
    
    # Service budget
    service_budget = ServiceBudget(
        service_id="dinner_service",
        service_duration_hours=4.0,
        covers_expected=120,
        peak_covers_per_hour=40,
        max_service_time_tasks_per_station=5,
        forbidden_during_service=["new_stock_production", "dough_lamination", "deep_cleaning"]
    )
    
    # Combine into constraints
    constraints = OperationalConstraints(
        staffing=staffing,
        equipment=equipment,
        station_load=stations,
        prep_budget=prep_budget,
        service_budget=service_budget
    )
    
    # Validate the Mediterranean menu from Example 5
    print(f"Validating menu: {menu_result.menu.menu_name}")
    print(f"Staff: {staffing.total_staff} ({', '.join([r.tier.value for r in staffing.roles])})")
    print(f"Equipment: {len(equipment.equipment)} pieces")
    print(f"Stations: {len(stations.stations)}")
    print()
    
    ops_result = chef.validate_operations(menu_result.menu, constraints)
    
    print(f"Operations Valid: {'✅ Yes' if ops_result.valid else '❌ No'}")
    print(f"Errors: {len(ops_result.errors)}")
    print(f"Warnings: {len(ops_result.warnings)}")
    
    if ops_result.errors:
        print()
        print("Critical Issues:")
        for error in ops_result.errors[:3]:
            print(f"  ❌ [{error['code']}] {error['description']}")
    
    if ops_result.warnings:
        print()
        print("Warnings:")
        for warning in ops_result.warnings[:2]:
            print(f"  ⚠️ [{warning['code']}] {warning['description']}")
    
    if ops_result.staffing_issues:
        print()
        print("Staffing Issues:")
        for issue in ops_result.staffing_issues[:2]:
            print(f"  • {issue}")
    
    if ops_result.station_issues:
        print()
        print("Station Issues:")
        for issue in ops_result.station_issues[:2]:
            print(f"  • {issue}")
    
    print()
    print("=" * 60)
    print("System ready for production use.")
    print("=" * 60)


if __name__ == "__main__":
    main()
