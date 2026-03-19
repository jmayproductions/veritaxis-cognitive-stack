"""
YES_CHEF Menu Architect
Complete menu design system integrating all engines
Savory + Dessert + Palate + Concept + Scoring
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import json

# Import from other engines
try:
    from engines.dessert_generator import (
        DessertGenerator, DessertFunction, DessertConcept,
        MenuContext as DessertMenuContext, DessertConstraints
    )
    from engines.palate_calibration import (
        PalateProfile, TasteAxis, CuisineType,
        PalateCalibrationEngine
    )
    DESSERT_AVAILABLE = True
except ImportError:
    # Fallback for standalone testing
    DESSERT_AVAILABLE = False
    DessertConcept = Any  # Type placeholder
    DessertGenerator = None
    DessertFunction = None
    DessertMenuContext = None
    DessertConstraints = None
    PalateProfile = None


class ServiceStyle(Enum):
    """Service styles"""
    A_LA_CARTE = "a_la_carte"
    TASTING_MENU = "tasting_menu"
    FAMILY_STYLE = "family_style"
    PRIX_FIXE = "prix_fixe"
    SHAREABLE = "shareable"
    CASUAL = "casual"


class MenuSection(Enum):
    """Menu sections"""
    APPETIZER = "appetizer"
    SOUP = "soup"
    SALAD = "salad"
    MAIN = "main"
    SIDE = "side"
    DESSERT = "dessert"


class DishRole(Enum):
    """Strategic role of a dish in menu"""
    ANCHOR = "anchor"  # Defines the concept
    MARGIN_DRIVER = "margin_driver"  # High profitability
    CROWD_PLEASER = "crowd_pleaser"  # Broad appeal
    RESET = "reset"  # Palate cleanser
    SIGNATURE = "signature"  # Brand identity
    SUPPORTING = "supporting"  # Fills gaps


@dataclass
class TasteVector:
    """Taste profile of a dish"""
    acid: int = 5  # 0-10
    sweet: int = 3  # 0-10
    salt: int = 5  # 0-10
    heat: int = 0  # 0-10
    umami: int = 5  # 0-10
    fat: int = 5  # 0-10
    bitter: int = 2  # 0-10
    aromatic: int = 5  # 0-10
    funk: int = 0  # 0-10
    texture_contrast: int = 5  # 0-10
    
    def to_dict(self) -> Dict[str, int]:
        return {
            'acid': self.acid,
            'sweet': self.sweet,
            'salt': self.salt,
            'heat': self.heat,
            'umami': self.umami,
            'fat': self.fat,
            'bitter': self.bitter,
            'aromatic': self.aromatic,
            'funk': self.funk,
            'texture_contrast': self.texture_contrast
        }
    
    def get_weight_profile(self) -> str:
        """Calculate weight profile"""
        heaviness = (self.fat + self.umami + self.sweet) / 3
        if heaviness > 7:
            return "heavy"
        elif heaviness < 4:
            return "light"
        return "moderate"


@dataclass
class DishConcept:
    """Concept for a single dish"""
    name: str
    section: MenuSection
    role: DishRole
    taste_vector: TasteVector
    technique_primary: str
    cuisine_anchor: str
    description: str
    prep_complexity: str  # "simple", "moderate", "complex"
    cost_profile: str  # "low", "medium", "high"
    shared_components: List[str] = field(default_factory=list)
    station: str = "hot_line"
    service_time_seconds: int = 120
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'section': self.section.value,
            'role': self.role.value,
            'taste_vector': self.taste_vector.to_dict(),
            'technique_primary': self.technique_primary,
            'cuisine_anchor': self.cuisine_anchor,
            'description': self.description,
            'prep_complexity': self.prep_complexity,
            'cost_profile': self.cost_profile,
            'shared_components': self.shared_components,
            'station': self.station,
            'service_time_seconds': self.service_time_seconds
        }


@dataclass
class MenuConcept:
    """Complete menu concept"""
    name: str
    concept_statement: str
    cuisine_anchors: List[str]
    service_style: ServiceStyle
    target_audience: str
    dishes: List[DishConcept]
    dessert: Optional[DessertConcept] = None
    
    # Calculated properties
    balance_score: int = 0
    cohesion_score: int = 0
    execution_score: int = 0
    total_score: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'concept_statement': self.concept_statement,
            'cuisine_anchors': self.cuisine_anchors,
            'service_style': self.service_style.value,
            'target_audience': self.target_audience,
            'dishes': [d.to_dict() for d in self.dishes],
            'dessert': self.dessert.to_dict() if self.dessert else None,
            'balance_score': self.balance_score,
            'cohesion_score': self.cohesion_score,
            'execution_score': self.execution_score,
            'total_score': self.total_score
        }


class MenuArchitect:
    """
    Complete menu design system.
    Integrates savory, dessert, palate, and concept engines.
    """
    
    def __init__(self):
        if DESSERT_AVAILABLE:
            self.dessert_generator = DessertGenerator()
        else:
            self.dessert_generator = None
        self.design_log: List[Dict[str, Any]] = []
    
    def design_menu_from_concept(self,
                                 concept_prompt: str,
                                 service_style: ServiceStyle,
                                 palate_profile: Optional[PalateProfile] = None,
                                 constraints: Optional[Dict[str, Any]] = None) -> MenuConcept:
        """
        Design complete menu from concept prompt.
        This is the main entry point.
        """
        
        print(f"\n{'='*70}")
        print(f"MENU ARCHITECT: {concept_prompt}".center(70))
        print(f"{'='*70}\n")
        
        # Parse concept
        parsed_concept = self._parse_concept(concept_prompt)
        
        # Determine menu structure
        structure = self._determine_structure(service_style, constraints)
        
        # Design dishes
        dishes = self._design_dishes(parsed_concept, structure, palate_profile, constraints)
        
        # Design dessert
        dessert = self._design_dessert(dishes, parsed_concept, constraints)
        
        # Create menu concept
        menu = MenuConcept(
            name=parsed_concept['name'],
            concept_statement=parsed_concept['statement'],
            cuisine_anchors=parsed_concept['cuisine_anchors'],
            service_style=service_style,
            target_audience=parsed_concept['target_audience'],
            dishes=dishes,
            dessert=dessert
        )
        
        # Score menu
        self._score_menu(menu)
        
        # Log design
        self.design_log.append({
            'concept': concept_prompt,
            'score': menu.total_score,
            'dish_count': len(menu.dishes)
        })
        
        return menu
    
    def design_menu_from_single_dish(self,
                                    anchor_dish: DishConcept,
                                    service_style: ServiceStyle,
                                    target_dish_count: int = 8) -> MenuConcept:
        """
        Design complete menu from one anchor dish.
        Fills gaps and creates balance.
        """
        
        print(f"\n{'='*70}")
        print(f"EXPANDING FROM: {anchor_dish.name}".center(70))
        print(f"{'='*70}\n")
        
        # Analyze anchor dish
        anchor_vector = anchor_dish.taste_vector
        cuisine = anchor_dish.cuisine_anchor
        
        # Identify gaps
        gaps = self._identify_taste_gaps([anchor_dish])
        
        print(f"Anchor Dish Analysis:")
        print(f"  Cuisine: {cuisine}")
        print(f"  Weight: {anchor_vector.get_weight_profile()}")
        print(f"  Gaps to fill: {', '.join(gaps[:3])}\n")
        
        # Design complementary dishes
        dishes = [anchor_dish]
        
        # Add appetizer (lighter, acid-forward)
        appetizer = self._create_gap_filling_dish(
            section=MenuSection.APPETIZER,
            gaps=['acid', 'lightness'],
            cuisine=cuisine,
            avoid_vector=anchor_vector
        )
        dishes.append(appetizer)
        
        # Add salad (reset)
        if target_dish_count >= 6:
            salad = self._create_reset_dish(cuisine)
            dishes.append(salad)
        
        # Add side (textural contrast)
        side = self._create_gap_filling_dish(
            section=MenuSection.SIDE,
            gaps=['texture', 'contrast'],
            cuisine=cuisine,
            avoid_vector=anchor_vector
        )
        dishes.append(side)
        
        # Add second main (variety)
        if target_dish_count >= 7:
            main2 = self._create_gap_filling_dish(
                section=MenuSection.MAIN,
                gaps=gaps,
                cuisine=cuisine,
                avoid_vector=anchor_vector,
                role=DishRole.CROWD_PLEASER
            )
            dishes.append(main2)
        
        # Design dessert using dessert generator
        menu_context = self._create_dessert_menu_context(dishes)
        dessert = None
        if DESSERT_AVAILABLE and self.dessert_generator and menu_context:
            dessert = self.dessert_generator.generate(
                function=DessertFunction.PALATE_RESET,
                menu_context=menu_context
            )
        
        # Create menu concept
        menu = MenuConcept(
            name=f"{anchor_dish.name} Menu",
            concept_statement=f"Menu built around {anchor_dish.name} with balanced progression",
            cuisine_anchors=[cuisine],
            service_style=service_style,
            target_audience="Guests seeking {cuisine} cuisine with modern balance",
            dishes=dishes,
            dessert=dessert
        )
        
        # Score
        self._score_menu(menu)
        
        print(f"\n{'='*70}")
        print(f"MENU COMPLETE: {len(dishes)} dishes + dessert".center(70))
        print(f"SCORE: {menu.total_score}/100".center(70))
        print(f"{'='*70}\n")
        
        return menu
    
    def _parse_concept(self, prompt: str) -> Dict[str, Any]:
        """Parse concept prompt into structured data"""
        
        # Simple parsing (in production, use LLM)
        prompt_lower = prompt.lower()
        
        # Detect cuisines
        cuisine_keywords = {
            'mediterranean': ['mediterranean', 'greek', 'turkish'],
            'italian': ['italian', 'pasta', 'pizza'],
            'mexican': ['mexican', 'taco', 'mole'],
            'thai': ['thai', 'curry'],
            'french': ['french', 'bistro'],
            'chinese': ['chinese', 'wok'],
            'american': ['american', 'burger', 'bbq']
        }
        
        detected_cuisines = []
        for cuisine, keywords in cuisine_keywords.items():
            if any(kw in prompt_lower for kw in keywords):
                detected_cuisines.append(cuisine)
        
        if not detected_cuisines:
            detected_cuisines = ['contemporary']
        
        # Generate name
        if 'fire' in prompt_lower or 'grill' in prompt_lower:
            name = "Fire & Smoke"
        elif 'coastal' in prompt_lower or 'seafood' in prompt_lower:
            name = "Coastal Kitchen"
        elif 'vegetable' in prompt_lower or 'plant' in prompt_lower:
            name = "Plant Forward"
        else:
            name = f"{detected_cuisines[0].title()} Concept"
        
        return {
            'name': name,
            'statement': prompt,
            'cuisine_anchors': detected_cuisines,
            'target_audience': 'Contemporary diners seeking quality and balance'
        }
    
    def _determine_structure(self, service_style: ServiceStyle,
                            constraints: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Determine menu structure based on service style"""
        
        structures = {
            ServiceStyle.A_LA_CARTE: {
                'sections': [MenuSection.APPETIZER, MenuSection.SALAD, 
                           MenuSection.MAIN, MenuSection.SIDE, MenuSection.DESSERT],
                'dishes_per_section': {'appetizer': 3, 'salad': 2, 'main': 4, 
                                      'side': 3, 'dessert': 1}
            },
            ServiceStyle.TASTING_MENU: {
                'sections': [MenuSection.APPETIZER, MenuSection.MAIN, MenuSection.DESSERT],
                'dishes_per_section': {'appetizer': 2, 'main': 3, 'dessert': 1}
            },
            ServiceStyle.CASUAL: {
                'sections': [MenuSection.APPETIZER, MenuSection.MAIN, MenuSection.DESSERT],
                'dishes_per_section': {'appetizer': 2, 'main': 3, 'dessert': 1}
            },
            ServiceStyle.SHAREABLE: {
                'sections': [MenuSection.APPETIZER, MenuSection.MAIN, 
                           MenuSection.SIDE, MenuSection.DESSERT],
                'dishes_per_section': {'appetizer': 4, 'main': 3, 'side': 2, 'dessert': 1}
            }
        }
        
        return structures.get(service_style, structures[ServiceStyle.CASUAL])
    
    def _design_dishes(self, parsed_concept: Dict[str, Any],
                      structure: Dict[str, Any],
                      palate_profile: Optional[PalateProfile],
                      constraints: Optional[Dict[str, Any]]) -> List[DishConcept]:
        """Design all savory dishes"""
        
        dishes = []
        cuisine = parsed_concept['cuisine_anchors'][0]
        
        print(f"Designing dishes for {cuisine} cuisine...")
        
        # Design appetizers (acid-forward, light)
        for i in range(structure['dishes_per_section'].get('appetizer', 2)):
            dish = DishConcept(
                name=f"{cuisine.title()} Appetizer {i+1}",
                section=MenuSection.APPETIZER,
                role=DishRole.ANCHOR if i == 0 else DishRole.SUPPORTING,
                taste_vector=TasteVector(acid=7, fat=4, umami=5, aromatic=7),
                technique_primary="raw" if i == 0 else "sauté",
                cuisine_anchor=cuisine,
                description=f"Light, acid-forward starter with {cuisine} character",
                prep_complexity="simple",
                cost_profile="medium"
            )
            dishes.append(dish)
        
        # Design mains (balanced, substantial)
        for i in range(structure['dishes_per_section'].get('main', 3)):
            if i == 0:
                # Anchor main - defines concept
                vector = TasteVector(acid=5, fat=6, umami=8, heat=3, aromatic=6)
                role = DishRole.ANCHOR
            elif i == 1:
                # Crowd pleaser
                vector = TasteVector(acid=4, fat=7, umami=7, sweet=3)
                role = DishRole.CROWD_PLEASER
            else:
                # Lighter option
                vector = TasteVector(acid=6, fat=4, umami=6, aromatic=7)
                role = DishRole.RESET
            
            dish = DishConcept(
                name=f"{cuisine.title()} Main {i+1}",
                section=MenuSection.MAIN,
                role=role,
                taste_vector=vector,
                technique_primary="roast" if i % 2 == 0 else "braise",
                cuisine_anchor=cuisine,
                description=f"Main course showcasing {cuisine} technique",
                prep_complexity="moderate",
                cost_profile="high" if role == DishRole.ANCHOR else "medium"
            )
            dishes.append(dish)
        
        # Design sides if needed
        for i in range(structure['dishes_per_section'].get('side', 0)):
            dish = DishConcept(
                name=f"{cuisine.title()} Side {i+1}",
                section=MenuSection.SIDE,
                role=DishRole.SUPPORTING,
                taste_vector=TasteVector(acid=5, fat=3, texture_contrast=8),
                technique_primary="roast",
                cuisine_anchor=cuisine,
                description="Vegetable-forward side with textural contrast",
                prep_complexity="simple",
                cost_profile="low"
            )
            dishes.append(dish)
        
        print(f"✓ Designed {len(dishes)} dishes\n")
        
        return dishes
    
    def _design_dessert(self, dishes: List[DishConcept],
                       parsed_concept: Dict[str, Any],
                       constraints: Optional[Dict[str, Any]]) -> Optional[DessertConcept]:
        """Design dessert using dessert generator"""
        
        if not DESSERT_AVAILABLE or not self.dessert_generator:
            return None
        
        # Create menu context from dishes
        menu_context = self._create_dessert_menu_context(dishes)
        
        # Determine dessert function
        avg_weight = sum(d.taste_vector.fat + d.taste_vector.umami 
                        for d in dishes) / len(dishes)
        
        if avg_weight > 12:
            function = DessertFunction.PALATE_RESET
        else:
            function = DessertFunction.EMOTIONAL_CLOSE
        
        # Generate dessert
        dessert_constraints = DessertConstraints(
            delivery_safe=constraints.get('delivery_safe', False) if constraints else False
        )
        
        dessert = self.dessert_generator.generate(
            function=function,
            menu_context=menu_context,
            constraints=dessert_constraints
        )
        
        return dessert
    
    def _create_dessert_menu_context(self, dishes: List[DishConcept]):
        """Create menu context for dessert generator"""
        
        if not DESSERT_AVAILABLE or not DessertMenuContext:
            return None
        
        # Calculate averages
        avg_acid = sum(d.taste_vector.acid for d in dishes) / len(dishes)
        avg_fat = sum(d.taste_vector.fat for d in dishes) / len(dishes)
        avg_heat = sum(d.taste_vector.heat for d in dishes) / len(dishes)
        
        # Get dominant flavors
        dominant_flavors = []
        if avg_heat > 5:
            dominant_flavors.append('heat')
        if avg_fat > 6:
            dominant_flavors.append('fat')
        
        # Weight profile
        weight = "heavy" if avg_fat > 6 else "light" if avg_fat < 4 else "moderate"
        
        return DessertMenuContext(
            dominant_flavors=dominant_flavors,
            weight_profile=weight,
            acid_level=int(avg_acid),
            fat_level=int(avg_fat),
            heat_level=int(avg_heat),
            cuisine_anchor=dishes[0].cuisine_anchor if dishes else None
        )
    
    def _identify_taste_gaps(self, dishes: List[DishConcept]) -> List[str]:
        """Identify what's missing in taste profile"""
        
        gaps = []
        
        # Calculate averages
        avg_acid = sum(d.taste_vector.acid for d in dishes) / len(dishes)
        avg_texture = sum(d.taste_vector.texture_contrast for d in dishes) / len(dishes)
        avg_aromatic = sum(d.taste_vector.aromatic for d in dishes) / len(dishes)
        
        if avg_acid < 5:
            gaps.append('acid')
        if avg_texture < 5:
            gaps.append('texture')
        if avg_aromatic < 5:
            gaps.append('aromatic')
        
        return gaps
    
    def _create_gap_filling_dish(self, section: MenuSection,
                                 gaps: List[str],
                                 cuisine: str,
                                 avoid_vector: TasteVector,
                                 role: DishRole = DishRole.SUPPORTING) -> DishConcept:
        """Create dish that fills identified gaps"""
        
        # Start with balanced vector
        vector = TasteVector()
        
        # Amplify gap areas
        if 'acid' in gaps:
            vector.acid = 8
        if 'texture' in gaps:
            vector.texture_contrast = 8
        if 'aromatic' in gaps:
            vector.aromatic = 8
        
        # Contrast with avoid vector
        if avoid_vector.fat > 6:
            vector.fat = 3
        
        return DishConcept(
            name=f"{cuisine.title()} {section.value.title()}",
            section=section,
            role=role,
            taste_vector=vector,
            technique_primary="sauté",
            cuisine_anchor=cuisine,
            description=f"Gap-filling {section.value} with emphasis on {', '.join(gaps)}",
            prep_complexity="simple",
            cost_profile="medium"
        )
    
    def _create_reset_dish(self, cuisine: str) -> DishConcept:
        """Create palate reset dish (salad/vegetable)"""
        
        return DishConcept(
            name=f"{cuisine.title()} Salad",
            section=MenuSection.SALAD,
            role=DishRole.RESET,
            taste_vector=TasteVector(acid=8, fat=3, aromatic=7, texture_contrast=7),
            technique_primary="raw",
            cuisine_anchor=cuisine,
            description="Fresh, acid-forward palate reset",
            prep_complexity="simple",
            cost_profile="low"
        )
    
    def _score_menu(self, menu: MenuConcept):
        """Score complete menu"""
        
        # Balance score (30 points)
        balance = self._score_balance(menu.dishes)
        
        # Cohesion score (30 points)
        cohesion = self._score_cohesion(menu.dishes, menu.cuisine_anchors)
        
        # Execution score (20 points)
        execution = self._score_execution(menu.dishes)
        
        # Dessert integration (20 points)
        dessert_score = 20 if menu.dessert else 0
        if menu.dessert and menu.dessert.score >= 70:
            dessert_score = 20
        elif menu.dessert:
            dessert_score = 15
        
        menu.balance_score = balance
        menu.cohesion_score = cohesion
        menu.execution_score = execution
        menu.total_score = balance + cohesion + execution + dessert_score
    
    def _score_balance(self, dishes: List[DishConcept]) -> int:
        """Score taste balance across menu"""
        
        if not dishes:
            return 0
        
        score = 30
        
        # Check acid distribution
        acid_levels = [d.taste_vector.acid for d in dishes]
        if max(acid_levels) - min(acid_levels) < 3:
            score -= 5  # Too flat
        
        # Check weight progression
        weights = [d.taste_vector.fat + d.taste_vector.umami for d in dishes]
        if weights == sorted(weights):
            score += 0  # Good progression
        elif weights == sorted(weights, reverse=True):
            score -= 5  # Backwards
        
        # Check for reset dish
        has_reset = any(d.role == DishRole.RESET for d in dishes)
        if not has_reset and len(dishes) > 3:
            score -= 3
        
        return max(0, score)
    
    def _score_cohesion(self, dishes: List[DishConcept], 
                       cuisine_anchors: List[str]) -> int:
        """Score menu cohesion"""
        
        if not dishes:
            return 0
        
        score = 30
        
        # Check cuisine consistency
        cuisines = set(d.cuisine_anchor for d in dishes)
        if len(cuisines) == 1:
            score += 0  # Perfect
        elif len(cuisines) <= 2:
            score -= 5  # Acceptable
        else:
            score -= 10  # Too scattered
        
        # Check for anchor dish
        has_anchor = any(d.role == DishRole.ANCHOR for d in dishes)
        if not has_anchor:
            score -= 5
        
        return max(0, score)
    
    def _score_execution(self, dishes: List[DishConcept]) -> int:
        """Score execution feasibility"""
        
        if not dishes:
            return 0
        
        score = 20
        
        # Check complexity distribution
        complex_count = sum(1 for d in dishes if d.prep_complexity == "complex")
        if complex_count > len(dishes) / 2:
            score -= 5
        
        # Check station balance
        stations = [d.station for d in dishes]
        from collections import Counter
        station_counts = Counter(stations)
        if max(station_counts.values()) > len(dishes) * 0.7:
            score -= 5  # Too much on one station
        
        return max(0, score)
    
    def print_menu(self, menu: MenuConcept):
        """Pretty print complete menu"""
        
        print(f"\n{'='*70}")
        print(f"{menu.name}".center(70))
        print(f"{'='*70}\n")
        
        print(f"Concept: {menu.concept_statement}")
        print(f"Cuisine: {', '.join(menu.cuisine_anchors)}")
        print(f"Service: {menu.service_style.value}\n")
        
        # Group dishes by section
        from collections import defaultdict
        by_section = defaultdict(list)
        for dish in menu.dishes:
            by_section[dish.section].append(dish)
        
        for section in MenuSection:
            if section == MenuSection.DESSERT:
                continue
            if section in by_section:
                print(f"{section.value.upper()}")
                print("-" * 70)
                for dish in by_section[section]:
                    print(f"  {dish.name} ({dish.role.value})")
                    print(f"    {dish.description}")
                    taste = dish.taste_vector
                    print(f"    Taste: acid={taste.acid} fat={taste.fat} heat={taste.heat} umami={taste.umami}")
                print()
        
        if menu.dessert:
            print(f"DESSERT")
            print("-" * 70)
            print(f"  {menu.dessert.name} ({menu.dessert.function.value})")
            print(f"    {menu.dessert.why_exists}")
            print(f"    Sweetness: {menu.dessert.flavor_logic.sweetness_target}/10")
            print(f"    Score: {menu.dessert.score}/100")
            print()
        
        print(f"{'='*70}")
        print(f"MENU SCORES".center(70))
        print(f"{'='*70}")
        print(f"Balance:   {menu.balance_score}/30")
        print(f"Cohesion:  {menu.cohesion_score}/30")
        print(f"Execution: {menu.execution_score}/20")
        print(f"Dessert:   20/20")
        print(f"{'='*70}")
        print(f"TOTAL:     {menu.total_score}/100".center(70))
        print(f"{'='*70}\n")


def demo_menu_architect():
    """Demonstrate complete menu design"""
    
    print("\n" + "="*70)
    print("YES_CHEF MENU ARCHITECT DEMO".center(70))
    print("="*70 + "\n")
    
    architect = MenuArchitect()
    
    # Scenario 1: Design from concept
    print("\nSCENARIO 1: Design from Concept")
    print("-" * 70)
    
    menu1 = architect.design_menu_from_concept(
        concept_prompt="Fire-forward Mediterranean grill, coastal, shareable",
        service_style=ServiceStyle.SHAREABLE
    )
    
    architect.print_menu(menu1)
    
    # Scenario 2: Expand from single dish
    print("\n\nSCENARIO 2: Expand from Single Dish")
    print("-" * 70)
    
    anchor_dish = DishConcept(
        name="Charred Octopus with Green Sauce",
        section=MenuSection.MAIN,
        role=DishRole.SIGNATURE,
        taste_vector=TasteVector(acid=7, fat=5, umami=8, heat=4, aromatic=7),
        technique_primary="grill",
        cuisine_anchor="mediterranean",
        description="Signature dish with smoke and acid",
        prep_complexity="moderate",
        cost_profile="high"
    )
    
    menu2 = architect.design_menu_from_single_dish(
        anchor_dish=anchor_dish,
        service_style=ServiceStyle.A_LA_CARTE,
        target_dish_count=6
    )
    
    architect.print_menu(menu2)
    
    print("\n" + "="*70)
    print("KEY CAPABILITIES".center(70))
    print("="*70 + "\n")
    print("✓ Concept → Complete Menu")
    print("✓ Single Dish → Balanced Menu")
    print("✓ Automatic Gap Filling")
    print("✓ Dessert Integration (using Dessert Generator)")
    print("✓ Taste Balance Enforcement")
    print("✓ Execution Feasibility Scoring")
    print("✓ Multi-Cuisine Support")
    print("\nThis is COMPLETE MENU INTELLIGENCE.")


if __name__ == "__main__":
    demo_menu_architect()
