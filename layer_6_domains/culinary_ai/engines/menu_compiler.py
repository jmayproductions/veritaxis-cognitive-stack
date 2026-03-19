"""
YES_CHEF Menu Compiler Engine
Orchestrates complete menus from recipes, themes, or concepts with balance and execution logic.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from enum import Enum
from datetime import datetime

from core.schemas.menu import Menu, MenuItem
from core.schemas.recipe import Recipe, DishRole
from core.schemas.taste import TasteAxis, TasteVector, TasteAxisValue
from core.schemas.canon import CuisineAnchor, BalanceMethod
from engines.recipe_engine import RecipeEngine, RecipeGenerationRequest
from engines.recipe_analyzer import RecipeAnalyzer


class MenuInputMode(Enum):
    """How the menu compilation was initiated"""
    FROM_RECIPE = "from_recipe"  # Expand one recipe to full menu
    FROM_THEME = "from_theme"    # Generate from theme/prompt
    FROM_CONCEPT = "from_concept"  # Full restaurant concept


class MenuStyle(Enum):
    """Service style for menu"""
    TASTING = "tasting"
    A_LA_CARTE = "a_la_carte"
    PRIX_FIXE = "prix_fixe"
    FAMILY_STYLE = "family_style"
    BAR_MENU = "bar_menu"
    FAST_CASUAL = "fast_casual"


@dataclass
class MenuSkeleton:
    """Structure template before recipes are generated"""
    sections: List[str]  # e.g., ["starters", "mains", "desserts"]
    section_counts: Dict[str, int]  # How many dishes per section
    required_roles: List[DishRole]  # Must have: anchor, reset, etc.
    style: MenuStyle


@dataclass
class MenuTheme:
    """Theme/prompt for menu generation"""
    description: str  # e.g., "Late-night Tokyo meets Mexico City"
    cuisine_anchors: List[CuisineAnchor]
    taste_emphasis: List[TasteAxis]  # Which axes to emphasize
    avoid_axes: List[TasteAxis] = field(default_factory=list)
    service_style: Optional[MenuStyle] = None
    constraints: Dict[str, any] = field(default_factory=dict)


@dataclass
class PrepOverlap:
    """Tracks shared mise en place across dishes"""
    ingredient_name: str
    used_in_dishes: List[str]
    total_amount_needed: str
    prep_method: str


@dataclass
class MenuBalance:
    """Analysis of menu taste balance"""
    axis_distribution: Dict[TasteAxis, List[int]]  # Scores per dish
    dominant_axes: List[TasteAxis]
    missing_axes: List[TasteAxis]
    back_to_back_heavy: bool
    has_reset_dish: bool
    progression_score: int  # 0-10
    balance_issues: List[str]


@dataclass
class MenuCompilationRequest:
    """Request to compile a menu"""
    mode: MenuInputMode
    style: MenuStyle
    
    # For FROM_RECIPE mode
    anchor_recipe: Optional[Recipe] = None
    
    # For FROM_THEME mode
    theme: Optional[MenuTheme] = None
    
    # For FROM_CONCEPT mode
    concept_name: Optional[str] = None
    target_audience: Optional[str] = None
    
    # Constraints (all modes)
    max_dishes: int = 12
    food_cost_target: Optional[float] = None
    equipment_limits: List[str] = field(default_factory=list)
    staff_size: Optional[int] = None


@dataclass
class MenuCompilationResult:
    """Complete compiled menu with analysis"""
    menu: Menu
    input_mode: MenuInputMode
    balance_analysis: MenuBalance
    prep_overlaps: List[PrepOverlap]
    execution_warnings: List[str]
    overall_score: int  # 0-100
    generated_at: datetime


class MenuCompiler:
    """
    Compiles complete menus with balance, progression, and execution logic.
    6-stage pipeline: Input → Skeleton → Generate → Validate → Refine → Output
    """
    
    def __init__(self):
        self.recipe_engine = RecipeEngine()
        self.recipe_analyzer = RecipeAnalyzer()
    
    def compile_menu(self, request: MenuCompilationRequest) -> MenuCompilationResult:
        """
        Main compilation pipeline.
        
        Stages:
        1. Input normalization
        2. Skeleton generation
        3. Item generation
        4. Menu validation
        5. Auto-refinement
        6. Output preparation
        """
        
        # Stage 1: Normalize input
        normalized = self._normalize_input(request)
        
        # Stage 2: Generate skeleton
        skeleton = self._generate_skeleton(normalized, request.style)
        
        # Stage 3: Generate menu items
        menu_items = self._generate_menu_items(skeleton, normalized, request)
        
        # Stage 4: Validate balance and execution
        balance_analysis = self._analyze_balance(menu_items)
        execution_warnings = self._check_execution(menu_items, request)
        
        # Stage 5: Auto-refine if needed
        if balance_analysis.balance_issues or execution_warnings:
            menu_items = self._auto_refine(
                menu_items, 
                balance_analysis, 
                execution_warnings,
                request
            )
            # Re-analyze after refinement
            balance_analysis = self._analyze_balance(menu_items)
            execution_warnings = self._check_execution(menu_items, request)
        
        # Stage 6: Prepare output
        menu = self._create_menu_object(menu_items, skeleton, normalized)
        prep_overlaps = self._identify_prep_overlaps(menu_items)
        overall_score = self._calculate_menu_score(balance_analysis, execution_warnings)
        
        return MenuCompilationResult(
            menu=menu,
            input_mode=request.mode,
            balance_analysis=balance_analysis,
            prep_overlaps=prep_overlaps,
            execution_warnings=execution_warnings,
            overall_score=overall_score,
            generated_at=datetime.now()
        )
    
    def _normalize_input(self, request: MenuCompilationRequest) -> Dict:
        """Stage 1: Normalize and validate input"""
        
        if request.mode == MenuInputMode.FROM_RECIPE:
            if not request.anchor_recipe:
                raise ValueError("FROM_RECIPE mode requires anchor_recipe")
            return {
                "cuisine_anchors": [request.anchor_recipe.cuisine_anchor],
                "anchor_dish": request.anchor_recipe,
                "taste_direction": request.anchor_recipe.target_taste_vector
            }
        
        elif request.mode == MenuInputMode.FROM_THEME:
            if not request.theme:
                raise ValueError("FROM_THEME mode requires theme")
            return {
                "cuisine_anchors": request.theme.cuisine_anchors,
                "taste_emphasis": request.theme.taste_emphasis,
                "avoid_axes": request.theme.avoid_axes,
                "description": request.theme.description
            }
        
        elif request.mode == MenuInputMode.FROM_CONCEPT:
            if not request.concept_name:
                raise ValueError("FROM_CONCEPT mode requires concept_name")
            # For concepts, we extract cuisines from the name/description
            return {
                "concept_name": request.concept_name,
                "target_audience": request.target_audience or "general",
                "cuisine_anchors": self._infer_cuisines_from_concept(request.concept_name)
            }
        
        return {}
    
    def _infer_cuisines_from_concept(self, concept_name: str) -> List[CuisineAnchor]:
        """Infer cuisine anchors from concept name/description"""
        # Simple keyword matching - could be more sophisticated
        concept_lower = concept_name.lower()
        cuisines = []
        
        if "french" in concept_lower or "bistro" in concept_lower:
            cuisines.append(CuisineAnchor.FRENCH)
        if "italian" in concept_lower or "trattoria" in concept_lower:
            cuisines.append(CuisineAnchor.ITALIAN)
        if "thai" in concept_lower:
            cuisines.append(CuisineAnchor.THAI)
        if "chinese" in concept_lower or "wok" in concept_lower:
            cuisines.append(CuisineAnchor.CHINESE)
        if "mexican" in concept_lower or "taco" in concept_lower:
            cuisines.append(CuisineAnchor.MEXICAN)
        if "turkish" in concept_lower or "kebab" in concept_lower:
            cuisines.append(CuisineAnchor.TURKISH)
        if "greek" in concept_lower or "taverna" in concept_lower:
            cuisines.append(CuisineAnchor.GREEK)
        
        # Default to French if nothing detected
        if not cuisines:
            cuisines.append(CuisineAnchor.FRENCH)
        
        return cuisines
    
    def _generate_skeleton(self, normalized: Dict, style: MenuStyle) -> MenuSkeleton:
        """Stage 2: Generate menu structure template"""
        
        if style == MenuStyle.TASTING:
            return MenuSkeleton(
                sections=["amuse", "starters", "mains", "pre_dessert", "dessert"],
                section_counts={"amuse": 1, "starters": 2, "mains": 3, "pre_dessert": 1, "dessert": 1},
                required_roles=[DishRole.OPENER, DishRole.HERO, DishRole.RESET, DishRole.CLOSER],
                style=style
            )
        
        elif style == MenuStyle.A_LA_CARTE:
            return MenuSkeleton(
                sections=["appetizers", "salads", "mains", "sides", "desserts"],
                section_counts={"appetizers": 3, "salads": 2, "mains": 5, "sides": 3, "desserts": 2},
                required_roles=[DishRole.ANCHOR, DishRole.RESET, DishRole.VEG_OPTION],
                style=style
            )
        
        elif style == MenuStyle.FAST_CASUAL:
            return MenuSkeleton(
                sections=["mains", "sides", "add_ons"],
                section_counts={"mains": 3, "sides": 2, "add_ons": 2},
                required_roles=[DishRole.HERO, DishRole.MARGIN_ANCHOR],
                style=style
            )
        
        elif style == MenuStyle.BAR_MENU:
            return MenuSkeleton(
                sections=["small_plates", "shareables", "sweets"],
                section_counts={"small_plates": 4, "shareables": 3, "sweets": 1},
                required_roles=[DishRole.ANCHOR, DishRole.RESET],
                style=style
            )
        
        else:  # PRIX_FIXE or FAMILY_STYLE
            return MenuSkeleton(
                sections=["starters", "mains", "desserts"],
                section_counts={"starters": 2, "mains": 3, "desserts": 1},
                required_roles=[DishRole.OPENER, DishRole.HERO, DishRole.CLOSER],
                style=style
            )
    
    def _generate_menu_items(
        self, 
        skeleton: MenuSkeleton, 
        normalized: Dict,
        request: MenuCompilationRequest
    ) -> List[Recipe]:
        """Stage 3: Generate actual recipes for each menu slot"""
        
        items = []
        cuisine_anchors = normalized.get("cuisine_anchors", [CuisineAnchor.FRENCH])
        primary_cuisine = cuisine_anchors[0]
        
        # If we have an anchor dish, add it first
        if "anchor_dish" in normalized:
            items.append(normalized["anchor_dish"])
        
        # Generate remaining dishes
        total_needed = sum(skeleton.section_counts.values())
        dishes_to_generate = total_needed - len(items)
        
        # Create a simple palate profile for generation
        # In production, this would come from user or concept
        from core.schemas.taste import PalateProfile, ToleranceBand
        
        base_palate = self._create_base_palate(normalized)
        
        # Generate dishes with varying taste profiles
        for i in range(dishes_to_generate):
            # Vary the emphasis per dish to avoid redundancy
            varied_palate = self._vary_palate(base_palate, i, dishes_to_generate)
            
            dish_type = self._select_dish_type(i, skeleton, len(items))
            
            try:
                gen_request = RecipeGenerationRequest(
                    cuisine_anchor=primary_cuisine,
                    palate_profile=varied_palate,
                    dish_type=dish_type,
                    dish_name=f"{primary_cuisine.value.title()} {dish_type.title()} {i+1}"
                )
                result = self.recipe_engine.generate_recipe(gen_request)
                items.append(result.recipe)
            except Exception as e:
                # Log error but continue
                print(f"Warning: Could not generate dish {i+1}: {e}")
                continue
        
        return items
    
    def _create_base_palate(self, normalized: Dict) -> 'PalateProfile':
        """Create a base palate profile from normalized input"""
        from core.schemas.taste import PalateProfile, ToleranceBand
        
        now = datetime.now()
        
        # Default balanced profile
        taste_vector = TasteVector(
            axes=[
                TasteAxisValue(axis=TasteAxis.ACID, preference_score=6, tolerance_min=4, tolerance_max=8),
                TasteAxisValue(axis=TasteAxis.SWEET, preference_score=5, tolerance_min=3, tolerance_max=7),
                TasteAxisValue(axis=TasteAxis.SALT, preference_score=6, tolerance_min=4, tolerance_max=8),
                TasteAxisValue(axis=TasteAxis.HEAT, preference_score=4, tolerance_min=2, tolerance_max=6),
                TasteAxisValue(axis=TasteAxis.UMAMI, preference_score=7, tolerance_min=5, tolerance_max=9),
                TasteAxisValue(axis=TasteAxis.FAT, preference_score=6, tolerance_min=4, tolerance_max=8),
                TasteAxisValue(axis=TasteAxis.BITTER, preference_score=3, tolerance_min=1, tolerance_max=5),
                TasteAxisValue(axis=TasteAxis.AROMATIC_INTENSITY, preference_score=6, tolerance_min=4, tolerance_max=8),
                TasteAxisValue(axis=TasteAxis.FUNK, preference_score=4, tolerance_min=2, tolerance_max=6),
                TasteAxisValue(axis=TasteAxis.TEXTURE_CONTRAST, preference_score=6, tolerance_min=4, tolerance_max=8),
            ],
            calibration_timestamp=now
        )
        
        # Adjust for theme emphasis if present
        if "taste_emphasis" in normalized:
            for axis in normalized["taste_emphasis"]:
                axis_val = taste_vector.get_axis_value(axis)
                if axis_val:
                    axis_val.preference_score = min(9, axis_val.preference_score + 2)
        
        return PalateProfile(
            user_id="menu_compiler",
            taste_vector=taste_vector,
            tolerance_bands=[
                ToleranceBand(axis=av.axis, min=av.tolerance_min, max=av.tolerance_max)
                for av in taste_vector.axes
            ],
            created_at=now,
            last_calibration=now
        )
    
    def _vary_palate(self, base: 'PalateProfile', index: int, total: int) -> 'PalateProfile':
        """Create variation of palate to avoid menu redundancy"""
        # Simple variation: adjust one axis based on position
        import copy
        varied = copy.deepcopy(base)
        
        # Cycle through axes
        axis_index = index % len(TasteAxis)
        target_axis = list(TasteAxis)[axis_index]
        
        axis_val = varied.taste_vector.get_axis_value(target_axis)
        if axis_val:
            # Vary by position - early dishes lighter, middle heavier, end lighter again
            position_ratio = index / total
            if position_ratio < 0.3:  # Early dishes
                if target_axis == TasteAxis.FAT:
                    axis_val.preference_score = max(3, axis_val.preference_score - 2)
                elif target_axis == TasteAxis.ACID:
                    axis_val.preference_score = min(9, axis_val.preference_score + 2)
            elif position_ratio > 0.7:  # Late dishes (reset)
                if target_axis == TasteAxis.ACID:
                    axis_val.preference_score = min(8, axis_val.preference_score + 1)
                elif target_axis == TasteAxis.FAT:
                    axis_val.preference_score = max(4, axis_val.preference_score - 1)
        
        return varied
    
    def _select_dish_type(self, index: int, skeleton: MenuSkeleton, current_count: int) -> str:
        """Select appropriate dish type based on menu position"""
        # Valid types from recipe engine: protein, vegetable, sauce, soup, grain, dessert
        if index < 3:
            return "vegetable"  # Light starters
        elif index < 6:
            return "protein"    # Mains
        elif index < 7:
            return "grain"      # Sides
        else:
            return "dessert" if "dessert" in skeleton.sections or "sweets" in skeleton.sections else "soup"
    
    def _analyze_balance(self, items: List[Recipe]) -> MenuBalance:
        """Stage 4a: Analyze taste balance across menu"""
        
        axis_distribution: Dict[TasteAxis, List[int]] = {axis: [] for axis in TasteAxis}
        
        # Collect scores per axis across all dishes
        for recipe in items:
            if recipe.target_taste_vector:
                for axis in TasteAxis:
                    axis_val = recipe.target_taste_vector.get_axis_value(axis)
                    if axis_val:
                        axis_distribution[axis].append(axis_val.preference_score)
        
        # Identify dominant axes (>70% dishes score high)
        dominant = []
        for axis, scores in axis_distribution.items():
            if scores:
                high_count = sum(1 for s in scores if s >= 7)
                if high_count / len(scores) > 0.7:
                    dominant.append(axis)
        
        # Identify missing axes (no dish scores high)
        missing = []
        for axis, scores in axis_distribution.items():
            if scores:
                has_high = any(s >= 6 for s in scores)
                if not has_high:
                    missing.append(axis)
        
        # Check for back-to-back heavy dishes
        back_to_back_heavy = False
        for i in range(len(items) - 1):
            curr_fat = items[i].target_taste_vector.get_axis_value(TasteAxis.FAT) if items[i].target_taste_vector else None
            next_fat = items[i+1].target_taste_vector.get_axis_value(TasteAxis.FAT) if items[i+1].target_taste_vector else None
            if curr_fat and next_fat and curr_fat.preference_score >= 7 and next_fat.preference_score >= 7:
                back_to_back_heavy = True
                break
        
        # Check for reset dish (high acid, low fat)
        has_reset = False
        for recipe in items:
            if recipe.target_taste_vector:
                acid = recipe.target_taste_vector.get_axis_value(TasteAxis.ACID)
                fat = recipe.target_taste_vector.get_axis_value(TasteAxis.FAT)
                if acid and fat and acid.preference_score >= 6 and fat.preference_score <= 4:
                    has_reset = True
                    break
        
        # Calculate progression score
        progression_score = 10
        if back_to_back_heavy:
            progression_score -= 3
        if not has_reset and len(items) > 4:
            progression_score -= 2
        if len(dominant) > 2:
            progression_score -= 2
        
        # Generate balance issues
        issues = []
        if dominant:
            issues.append(f"Over-indexes on {', '.join([a.value for a in dominant])}")
        if missing and len(missing) > 2:
            issues.append(f"Missing representation: {', '.join([a.value for a in missing[:2]])}")
        if back_to_back_heavy:
            issues.append("Back-to-back heavy dishes detected")
        if not has_reset and len(items) > 4:
            issues.append("No reset dish (high acid, low fat) found")
        
        return MenuBalance(
            axis_distribution=axis_distribution,
            dominant_axes=dominant,
            missing_axes=missing,
            back_to_back_heavy=back_to_back_heavy,
            has_reset_dish=has_reset,
            progression_score=progression_score,
            balance_issues=issues
        )
    
    def _check_execution(self, items: List[Recipe], request: MenuCompilationRequest) -> List[str]:
        """Stage 4b: Check execution feasibility"""
        warnings = []
        
        # Check technique clustering (too many dishes with same technique)
        technique_counts = {}
        for recipe in items:
            if recipe.technique:
                technique_counts[recipe.technique] = technique_counts.get(recipe.technique, 0) + 1
        
        for technique, count in technique_counts.items():
            if count > len(items) * 0.4:  # More than 40% same technique
                warnings.append(f"Technique bottleneck: {count} dishes use {technique.value}")
        
        # Check ingredient count (cost/complexity indicator)
        total_ingredients = sum(len(recipe.ingredients) for recipe in items)
        avg_ingredients = total_ingredients / len(items) if items else 0
        if avg_ingredients > 10:
            warnings.append(f"High ingredient complexity: avg {avg_ingredients:.1f} per dish")
        
        # Check max dishes limit
        if len(items) > request.max_dishes:
            warnings.append(f"Menu exceeds max dishes: {len(items)} > {request.max_dishes}")
        
        return warnings
    
    def _auto_refine(
        self, 
        items: List[Recipe], 
        balance: MenuBalance,
        warnings: List[str],
        request: MenuCompilationRequest
    ) -> List[Recipe]:
        """Stage 5: Auto-refine menu to address issues"""
        
        refined = items.copy()
        
        # If we have back-to-back heavy, try to swap in a lighter dish
        if balance.back_to_back_heavy and len(refined) > 3:
            # Find the first heavy pair and remove the second one
            for i in range(len(refined) - 1):
                curr_fat = refined[i].target_taste_vector.get_axis_value(TasteAxis.FAT) if refined[i].target_taste_vector else None
                next_fat = refined[i+1].target_taste_vector.get_axis_value(TasteAxis.FAT) if refined[i+1].target_taste_vector else None
                if curr_fat and next_fat and curr_fat.preference_score >= 7 and next_fat.preference_score >= 7:
                    # Remove the second heavy dish
                    refined.pop(i+1)
                    break
        
        # If exceeds max dishes, trim from the end
        if len(refined) > request.max_dishes:
            refined = refined[:request.max_dishes]
        
        return refined
    
    def _create_menu_object(
        self, 
        items: List[Recipe], 
        skeleton: MenuSkeleton,
        normalized: Dict
    ) -> Menu:
        """Stage 6a: Create final Menu object"""
        
        # Group items into sections based on skeleton
        sections = []
        all_items = []
        item_index = 0
        
        for section_name in skeleton.sections:
            section_count = skeleton.section_counts.get(section_name, 0)
            section_items = []
            
            for _ in range(section_count):
                if item_index < len(items):
                    recipe = items[item_index]
                    menu_item = MenuItem(
                        item_id=f"item_{item_index}",
                        recipe=recipe,
                        section=section_name,
                        role=DishRole.ANCHOR,  # Simplified - would assign based on position
                        position=item_index
                    )
                    section_items.append(menu_item)
                    item_index += 1
            
            if section_items:
                from core.schemas.menu import MenuSection as SchemaMenuSection
                schema_section = SchemaMenuSection(
                    section_id=f"section_{section_name}",
                    section_name=section_name,
                    item_cap=section_count,
                    required_roles=[]
                )
                sections.append(schema_section)
                all_items.extend(section_items)
        
        # Determine primary cuisine
        cuisine_anchors = normalized.get("cuisine_anchors", [CuisineAnchor.FRENCH])
        
        menu_name = normalized.get("concept_name", f"{cuisine_anchors[0].value.title()} Menu")
        
        # Create menu skeleton using schema class
        from core.schemas.menu import MenuSkeleton as SchemaMenuSkeleton
        schema_menu_skeleton = SchemaMenuSkeleton(
            sections=sections,
            total_item_cap=sum(skeleton.section_counts.values())
        )
        
        return Menu(
            menu_id=f"menu_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            menu_name=menu_name,
            cuisine_anchors=cuisine_anchors,
            menu_type=skeleton.style.value,
            operating_mode="restaurant",
            skeleton=schema_menu_skeleton,
            items=all_items
        )
    
    def _identify_prep_overlaps(self, items: List[Recipe]) -> List[PrepOverlap]:
        """Stage 6b: Identify shared ingredients/prep"""
        
        ingredient_usage: Dict[str, List[str]] = {}
        
        for recipe in items:
            for ingredient_amount in recipe.ingredients:
                ing_name = ingredient_amount.ingredient if isinstance(ingredient_amount.ingredient, str) else ingredient_amount.ingredient.name
                ing_name_normalized = ing_name.lower().strip()
                
                if ing_name_normalized not in ingredient_usage:
                    ingredient_usage[ing_name_normalized] = []
                ingredient_usage[ing_name_normalized].append(recipe.name)
        
        # Filter to only shared ingredients (used in 2+ dishes)
        overlaps = []
        for ing_name, dishes in ingredient_usage.items():
            if len(dishes) >= 2:
                overlaps.append(PrepOverlap(
                    ingredient_name=ing_name,
                    used_in_dishes=dishes,
                    total_amount_needed="varies",
                    prep_method="standard"
                ))
        
        return overlaps
    
    def _calculate_menu_score(self, balance: MenuBalance, warnings: List[str]) -> int:
        """Calculate overall menu quality score (0-100)"""
        
        score = 100
        
        # Deduct for balance issues
        score -= len(balance.balance_issues) * 8
        
        # Deduct for execution warnings
        score -= len(warnings) * 10
        
        # Add bonus for good progression
        if balance.progression_score >= 8:
            score += 5
        
        # Ensure in range
        return max(0, min(100, score))
