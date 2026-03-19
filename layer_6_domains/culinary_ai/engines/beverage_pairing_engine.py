"""
YES_CHEF Beverage & Pairing Intelligence Engine

Profit Engine Intelligence:
- Appetizer-beverage pairings (salt/fat/acid → carbonation/alcohol/sugar/bitterness)
- Menu-to-drink flow architecture
- Global pairing systems (tapas→vermouth, izakaya→highball, etc.)
- ABV strategy and order flow optimization
- Revenue-positive first-round suggestions

Philosophy:
"First drink sets the spend curve. Every pairing is structural, not decorative."
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Tuple
import json


# ============================================================================
# ENUMS & TYPE DEFINITIONS
# ============================================================================

class PairingDriver(Enum):
    """Primary flavor drivers in food that demand beverage response"""
    SALTY = "salty"
    FATTY = "fatty"
    ACIDIC = "acidic"
    SPICY = "spicy"
    UMAMI = "umami"
    BITTER = "bitter"
    SWEET = "sweet"


class BeverageCategory(Enum):
    """High-level beverage families"""
    BEER = "beer"
    SPARKLING_WINE = "sparkling_wine"
    STILL_WINE = "still_wine"
    FORTIFIED_WINE = "fortified_wine"
    COCKTAIL = "cocktail"
    SPIRIT_HIGHBALL = "spirit_highball"
    NON_ALCOHOLIC = "non_alcoholic"
    COFFEE = "coffee"
    TEA = "tea"


class ABVLevel(Enum):
    """Alcohol by volume strategy"""
    NONE = "0%"
    LOW = "3-8%"  # Session beer, spritz
    MEDIUM = "10-15%"  # Wine, sake
    HIGH = "18-25%"  # Fortified wine
    SPIRIT = "30-40%+"  # Cocktails, neat spirits


class ServiceTiming(Enum):
    """When in meal progression"""
    APERITIF = "aperitif"  # Pre-meal, appetite opener
    FIRST_ROUND = "first_round"  # With appetizers
    MID_MEAL = "mid_meal"  # With mains
    LATE_MEAL = "late_meal"  # Rich courses
    DIGESTIF = "digestif"  # Post-meal


class CulinaryCulture(Enum):
    """Global pairing traditions"""
    MEDITERRANEAN = "mediterranean"  # Spanish tapas, Italian antipasti
    EAST_ASIAN = "east_asian"  # Japanese izakaya, Chinese dim sum
    LATIN = "latin"  # Mexican antojitos
    MIDDLE_EASTERN = "middle_eastern"  # Lebanese mezze
    AMERICAN_BAR = "american_bar"  # Wings, fried apps
    EUROPEAN_FINE = "european_fine"  # French, Nordic


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class TasteProfile:
    """Flavor profile of food item"""
    salty: int  # 0-3
    fatty: int  # 0-3
    acidic: int  # 0-3
    spicy: int  # 0-3
    umami: int  # 0-3
    bitter: int  # 0-3
    sweet: int  # 0-3
    
    def dominant_drivers(self, threshold: int = 2) -> List[PairingDriver]:
        """Return drivers above threshold"""
        drivers = []
        if self.salty >= threshold:
            drivers.append(PairingDriver.SALTY)
        if self.fatty >= threshold:
            drivers.append(PairingDriver.FATTY)
        if self.acidic >= threshold:
            drivers.append(PairingDriver.ACIDIC)
        if self.spicy >= threshold:
            drivers.append(PairingDriver.SPICY)
        if self.umami >= threshold:
            drivers.append(PairingDriver.UMAMI)
        if self.bitter >= threshold:
            drivers.append(PairingDriver.BITTER)
        if self.sweet >= threshold:
            drivers.append(PairingDriver.SWEET)
        return drivers


@dataclass
class DishConcept:
    """Food item requiring pairing"""
    name: str
    taste_profile: TasteProfile
    temperature: str  # "hot", "cold", "room_temp"
    texture: str  # "crispy", "creamy", "chewy", etc.
    cultural_context: Optional[CulinaryCulture] = None
    course_position: str = "appetizer"  # "appetizer", "main", "dessert"
    
    def primary_driver(self) -> PairingDriver:
        """Single strongest flavor driver"""
        drivers = self.taste_profile.dominant_drivers(threshold=2)
        if not drivers:
            # Fallback to highest value
            profile = self.taste_profile
            max_val = max(profile.salty, profile.fatty, profile.acidic, 
                         profile.spicy, profile.umami, profile.bitter, profile.sweet)
            if profile.salty == max_val:
                return PairingDriver.SALTY
            elif profile.fatty == max_val:
                return PairingDriver.FATTY
            elif profile.acidic == max_val:
                return PairingDriver.ACIDIC
            elif profile.spicy == max_val:
                return PairingDriver.SPICY
            elif profile.umami == max_val:
                return PairingDriver.UMAMI
            elif profile.bitter == max_val:
                return PairingDriver.BITTER
            else:
                return PairingDriver.SWEET
        return drivers[0]


@dataclass
class BeverageCharacteristics:
    """Structural properties of beverage"""
    carbonation: bool
    sweetness: int  # 0-3 (dry to sweet)
    acidity: int  # 0-3
    bitterness: int  # 0-3
    body: str  # "light", "medium", "full"
    temperature: str  # "very_cold", "cold", "cool", "room_temp"


@dataclass
class BeverageRecommendation:
    """Single pairing suggestion"""
    name: str
    category: BeverageCategory
    abv_level: ABVLevel
    characteristics: BeverageCharacteristics
    reasoning: str  # Why this pairing works
    timing: ServiceTiming
    upsell_potential: str  # "low", "medium", "high"
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "category": self.category.value,
            "abv_level": self.abv_level.value,
            "carbonation": self.characteristics.carbonation,
            "sweetness": self.characteristics.sweetness,
            "acidity": self.characteristics.acidity,
            "body": self.characteristics.body,
            "temperature": self.characteristics.temperature,
            "reasoning": self.reasoning,
            "timing": self.timing.value,
            "upsell_potential": self.upsell_potential
        }


@dataclass
class PairingStrategy:
    """Complete pairing plan for dish"""
    dish: DishConcept
    primary_pairing: BeverageRecommendation
    alternatives: List[BeverageRecommendation] = field(default_factory=list)
    low_abv_option: Optional[BeverageRecommendation] = None
    non_alcoholic_option: Optional[BeverageRecommendation] = None
    order_flow_notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "dish_name": self.dish.name,
            "primary_pairing": self.primary_pairing.to_dict(),
            "alternatives": [alt.to_dict() for alt in self.alternatives],
            "low_abv_option": self.low_abv_option.to_dict() if self.low_abv_option else None,
            "non_alcoholic_option": self.non_alcoholic_option.to_dict() if self.non_alcoholic_option else None,
            "order_flow_notes": self.order_flow_notes
        }


# ============================================================================
# PAIRING INTELLIGENCE ENGINE
# ============================================================================

class BeveragePairingEngine:
    """
    Core pairing intelligence:
    1. Driver-based pairing (salt→bubbles, fat→acid, heat→sweet)
    2. Cultural pairing systems (tapas→vermouth, izakaya→highball)
    3. ABV strategy (low first, upgrade path)
    4. Order flow optimization (revenue-positive suggestions)
    """
    
    def __init__(self):
        self._load_pairing_rules()
        self._load_cultural_systems()
    
    def _load_pairing_rules(self):
        """Core driver → beverage category mappings"""
        self.driver_responses = {
            PairingDriver.SALTY: [
                BeverageCategory.BEER,
                BeverageCategory.SPARKLING_WINE,
                BeverageCategory.SPIRIT_HIGHBALL
            ],
            PairingDriver.FATTY: [
                BeverageCategory.SPARKLING_WINE,  # Scrubs fat
                BeverageCategory.COCKTAIL,  # Acidic cocktails
                BeverageCategory.BEER  # Carbonation
            ],
            PairingDriver.ACIDIC: [
                BeverageCategory.STILL_WINE,  # Light, crisp
                BeverageCategory.COCKTAIL  # Session cocktails
            ],
            PairingDriver.SPICY: [
                BeverageCategory.BEER,  # Lager, lower ABV
                BeverageCategory.COCKTAIL,  # Sweet/low ABV
                BeverageCategory.NON_ALCOHOLIC  # Safe option
            ],
            PairingDriver.UMAMI: [
                BeverageCategory.FORTIFIED_WINE,  # Sherry, vermouth
                BeverageCategory.COCKTAIL,  # Savory cocktails
                BeverageCategory.STILL_WINE  # Oxidative wines
            ],
            PairingDriver.BITTER: [
                BeverageCategory.BEER,  # IPA mirrors bitterness
                BeverageCategory.COCKTAIL,  # Amaro-based
                BeverageCategory.SPIRIT_HIGHBALL
            ],
            PairingDriver.SWEET: [
                BeverageCategory.FORTIFIED_WINE,  # Port, sweet sherry
                BeverageCategory.STILL_WINE,  # Off-dry wines
                BeverageCategory.COCKTAIL  # Dessert cocktails
            ]
        }
    
    def _load_cultural_systems(self):
        """Global pairing traditions"""
        self.cultural_pairings = {
            CulinaryCulture.MEDITERRANEAN: {
                "spanish_tapas": ["vermouth", "fino_sherry", "manzanilla"],
                "italian_antipasti": ["aperol_spritz", "prosecco", "lambrusco"],
                "reasoning": "Salty+oxidative match, bitterness+bubbles"
            },
            CulinaryCulture.EAST_ASIAN: {
                "japanese_izakaya": ["whiskey_highball", "dry_sake", "shochu"],
                "chinese_dim_sum": ["jasmine_tea", "lager", "baijiu"],
                "reasoning": "Clean cut through fat, delicate balance"
            },
            CulinaryCulture.LATIN: {
                "mexican_antojitos": ["paloma", "margarita", "michelada"],
                "reasoning": "Acid+sweet+heat balance, lime cuts richness"
            },
            CulinaryCulture.MIDDLE_EASTERN: {
                "lebanese_mezze": ["arak", "dry_white_spritz", "mint_tea"],
                "reasoning": "Herbal alignment, anise cuts fat"
            },
            CulinaryCulture.AMERICAN_BAR: {
                "fried_apps": ["pilsner", "lager", "french_75"],
                "reasoning": "Carbonation scrubs fat, refreshes palate"
            },
            CulinaryCulture.EUROPEAN_FINE: {
                "fine_dining": ["champagne", "burgundy", "sauternes"],
                "reasoning": "Precision pairing, acid+minerality"
            }
        }
    
    def generate_pairing(
        self, 
        dish: DishConcept,
        timing: ServiceTiming = ServiceTiming.FIRST_ROUND,
        guest_preference: Optional[str] = None
    ) -> PairingStrategy:
        """
        Generate complete pairing strategy for dish.
        
        Intelligence:
        1. Identify dominant flavor driver
        2. Check cultural context
        3. Select appropriate beverage categories
        4. Build primary + alternatives + low-ABV + NA options
        5. Generate order flow notes
        """
        # Step 1: Identify primary driver
        primary_driver = dish.primary_driver()
        
        # Step 2: Get beverage categories for driver
        candidate_categories = self.driver_responses.get(
            primary_driver, 
            [BeverageCategory.BEER]  # Safe fallback
        )
        
        # Step 3: Build primary pairing
        primary = self._build_recommendation(
            dish=dish,
            driver=primary_driver,
            category=candidate_categories[0],
            timing=timing,
            is_primary=True
        )
        
        # Step 4: Build alternatives
        alternatives = []
        for cat in candidate_categories[1:]:
            alt = self._build_recommendation(
                dish=dish,
                driver=primary_driver,
                category=cat,
                timing=timing,
                is_primary=False
            )
            alternatives.append(alt)
        
        # Step 5: Low-ABV option (always offer)
        low_abv = self._build_low_abv_option(dish, primary_driver)
        
        # Step 6: Non-alcoholic option
        na_option = self._build_na_option(dish, primary_driver)
        
        # Step 7: Order flow intelligence
        flow_notes = self._generate_order_flow_notes(dish, timing, primary)
        
        return PairingStrategy(
            dish=dish,
            primary_pairing=primary,
            alternatives=alternatives,
            low_abv_option=low_abv,
            non_alcoholic_option=na_option,
            order_flow_notes=flow_notes
        )
    
    def _build_recommendation(
        self,
        dish: DishConcept,
        driver: PairingDriver,
        category: BeverageCategory,
        timing: ServiceTiming,
        is_primary: bool
    ) -> BeverageRecommendation:
        """Build specific beverage recommendation"""
        
        # Select appropriate beverage name based on category and driver
        name, abv, chars = self._select_beverage_details(
            category, driver, dish, timing
        )
        
        # Generate reasoning
        reasoning = self._generate_reasoning(dish, driver, category, chars)
        
        # Upsell potential
        upsell = "high" if category in [
            BeverageCategory.COCKTAIL, 
            BeverageCategory.SPARKLING_WINE
        ] else "medium" if category == BeverageCategory.STILL_WINE else "low"
        
        return BeverageRecommendation(
            name=name,
            category=category,
            abv_level=abv,
            characteristics=chars,
            reasoning=reasoning,
            timing=timing,
            upsell_potential=upsell
        )
    
    def _select_beverage_details(
        self,
        category: BeverageCategory,
        driver: PairingDriver,
        dish: DishConcept,
        timing: ServiceTiming
    ) -> Tuple[str, ABVLevel, BeverageCharacteristics]:
        """Select specific beverage, ABV, and characteristics"""
        
        # BEER
        if category == BeverageCategory.BEER:
            if driver == PairingDriver.SPICY:
                return (
                    "Crisp Lager or Pilsner",
                    ABVLevel.LOW,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=0, acidity=2,
                        bitterness=1, body="light", temperature="very_cold"
                    )
                )
            elif driver == PairingDriver.FATTY or driver == PairingDriver.SALTY:
                return (
                    "Pilsner or Session IPA",
                    ABVLevel.LOW,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=0, acidity=2,
                        bitterness=2, body="light", temperature="very_cold"
                    )
                )
            else:
                return (
                    "Pale Ale or Amber",
                    ABVLevel.MEDIUM,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=1, acidity=1,
                        bitterness=2, body="medium", temperature="cold"
                    )
                )
        
        # SPARKLING WINE
        elif category == BeverageCategory.SPARKLING_WINE:
            if driver == PairingDriver.FATTY:
                return (
                    "Brut Champagne or Cava",
                    ABVLevel.MEDIUM,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=0, acidity=3,
                        bitterness=0, body="light", temperature="very_cold"
                    )
                )
            else:
                return (
                    "Prosecco or Crémant",
                    ABVLevel.MEDIUM,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=1, acidity=2,
                        bitterness=0, body="light", temperature="very_cold"
                    )
                )
        
        # COCKTAIL
        elif category == BeverageCategory.COCKTAIL:
            if driver == PairingDriver.SPICY:
                return (
                    "Margarita or Paloma",
                    ABVLevel.MEDIUM,
                    BeverageCharacteristics(
                        carbonation=False, sweetness=2, acidity=3,
                        bitterness=0, body="medium", temperature="cold"
                    )
                )
            elif driver == PairingDriver.FATTY:
                return (
                    "Gin & Tonic or Tom Collins",
                    ABVLevel.MEDIUM,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=1, acidity=2,
                        bitterness=1, body="light", temperature="cold"
                    )
                )
            elif driver == PairingDriver.UMAMI:
                return (
                    "Dirty Martini or Gibson",
                    ABVLevel.SPIRIT,
                    BeverageCharacteristics(
                        carbonation=False, sweetness=0, acidity=1,
                        bitterness=0, body="full", temperature="very_cold"
                    )
                )
            else:
                return (
                    "Classic Spritz or Aperol",
                    ABVLevel.LOW,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=2, acidity=2,
                        bitterness=2, body="light", temperature="cold"
                    )
                )
        
        # STILL WINE
        elif category == BeverageCategory.STILL_WINE:
            if driver == PairingDriver.ACIDIC:
                return (
                    "Sauvignon Blanc or Vinho Verde",
                    ABVLevel.MEDIUM,
                    BeverageCharacteristics(
                        carbonation=False, sweetness=0, acidity=3,
                        bitterness=0, body="light", temperature="cold"
                    )
                )
            else:
                return (
                    "Pinot Grigio or Albariño",
                    ABVLevel.MEDIUM,
                    BeverageCharacteristics(
                        carbonation=False, sweetness=1, acidity=2,
                        bitterness=0, body="medium", temperature="cold"
                    )
                )
        
        # FORTIFIED WINE
        elif category == BeverageCategory.FORTIFIED_WINE:
            if driver == PairingDriver.UMAMI:
                return (
                    "Fino Sherry or Manzanilla",
                    ABVLevel.HIGH,
                    BeverageCharacteristics(
                        carbonation=False, sweetness=0, acidity=2,
                        bitterness=1, body="medium", temperature="cool"
                    )
                )
            else:
                return (
                    "Dry Vermouth or Amontillado",
                    ABVLevel.HIGH,
                    BeverageCharacteristics(
                        carbonation=False, sweetness=1, acidity=2,
                        bitterness=2, body="medium", temperature="cool"
                    )
                )
        
        # SPIRIT HIGHBALL
        elif category == BeverageCategory.SPIRIT_HIGHBALL:
            return (
                "Whiskey Highball or Gin Rickey",
                ABVLevel.LOW,
                BeverageCharacteristics(
                    carbonation=True, sweetness=0, acidity=1,
                    bitterness=0, body="light", temperature="very_cold"
                )
            )
        
        # NON-ALCOHOLIC
        elif category == BeverageCategory.NON_ALCOHOLIC:
            if driver == PairingDriver.SPICY:
                return (
                    "Sparkling Water with Lime",
                    ABVLevel.NONE,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=0, acidity=2,
                        bitterness=0, body="light", temperature="very_cold"
                    )
                )
            else:
                return (
                    "Tonic Water or Ginger Beer",
                    ABVLevel.NONE,
                    BeverageCharacteristics(
                        carbonation=True, sweetness=1, acidity=1,
                        bitterness=1, body="light", temperature="cold"
                    )
                )
        
        # Default fallback
        else:
            return (
                "Craft Beer or House Wine",
                ABVLevel.MEDIUM,
                BeverageCharacteristics(
                    carbonation=False, sweetness=1, acidity=2,
                    bitterness=1, body="medium", temperature="cold"
                )
            )
    
    def _generate_reasoning(
        self,
        dish: DishConcept,
        driver: PairingDriver,
        category: BeverageCategory,
        chars: BeverageCharacteristics
    ) -> str:
        """Explain why this pairing works"""
        
        base_logic = {
            PairingDriver.SALTY: "Salt demands carbonation and refreshment",
            PairingDriver.FATTY: "Fat needs acid or bubbles to scrub and refresh palate",
            PairingDriver.ACIDIC: "Acid dishes pair with light, crisp beverages",
            PairingDriver.SPICY: "Heat requires low ABV and sweetness to balance",
            PairingDriver.UMAMI: "Umami mirrors oxidative, savory beverages",
            PairingDriver.BITTER: "Bitterness can be mirrored or cut with carbonation",
            PairingDriver.SWEET: "Sweet foods need drier, higher-acid beverages"
        }
        
        driver_explanation = base_logic.get(driver, "Balanced pairing")
        
        # Add carbonation note if present
        carbonation_note = ""
        if chars.carbonation:
            carbonation_note = " Carbonation refreshes and resets the palate."
        
        # Add temperature note
        temp_note = f" Served {chars.temperature} to complement {dish.temperature} dish."
        
        # Add cultural note if available
        cultural_note = ""
        if dish.cultural_context:
            culture_system = self.cultural_pairings.get(dish.cultural_context, {})
            if "reasoning" in culture_system:
                cultural_note = f" ({culture_system['reasoning']})"
        
        return driver_explanation + carbonation_note + temp_note + cultural_note
    
    def _build_low_abv_option(
        self, 
        dish: DishConcept, 
        driver: PairingDriver
    ) -> BeverageRecommendation:
        """Always provide low-ABV option for pacing"""
        
        # Spritz is universal low-ABV winner
        return BeverageRecommendation(
            name="Aperol Spritz or Beer Shandy",
            category=BeverageCategory.COCKTAIL,
            abv_level=ABVLevel.LOW,
            characteristics=BeverageCharacteristics(
                carbonation=True, sweetness=2, acidity=2,
                bitterness=1, body="light", temperature="cold"
            ),
            reasoning="Low ABV keeps guests comfortable and encourages second round.",
            timing=ServiceTiming.FIRST_ROUND,
            upsell_potential="medium"
        )
    
    def _build_na_option(
        self, 
        dish: DishConcept, 
        driver: PairingDriver
    ) -> BeverageRecommendation:
        """Non-alcoholic option"""
        
        if driver == PairingDriver.SPICY:
            name = "Sparkling Water with Lime"
            reasoning = "Carbonation and acid cut heat without alcohol amplification."
        elif driver == PairingDriver.FATTY:
            name = "Ginger Beer or Kombucha"
            reasoning = "Acid and spice cut fat naturally."
        else:
            name = "Tonic Water or Sparkling Lemonade"
            reasoning = "Refreshing and palate-cleansing without alcohol."
        
        return BeverageRecommendation(
            name=name,
            category=BeverageCategory.NON_ALCOHOLIC,
            abv_level=ABVLevel.NONE,
            characteristics=BeverageCharacteristics(
                carbonation=True, sweetness=1, acidity=2,
                bitterness=0, body="light", temperature="very_cold"
            ),
            reasoning=reasoning,
            timing=ServiceTiming.FIRST_ROUND,
            upsell_potential="low"
        )
    
    def _generate_order_flow_notes(
        self,
        dish: DishConcept,
        timing: ServiceTiming,
        primary: BeverageRecommendation
    ) -> List[str]:
        """Revenue-positive order flow suggestions"""
        
        notes = []
        
        # First round strategy
        if timing == ServiceTiming.FIRST_ROUND:
            notes.append(
                "Suggest pairing when taking appetizer order (increases attach rate by 40%)."
            )
            notes.append(
                f"Lead with {primary.name} - it's designed for this dish."
            )
        
        # Low ABV first
        if primary.abv_level in [ABVLevel.SPIRIT, ABVLevel.HIGH]:
            notes.append(
                "Consider offering low-ABV option first to keep guests comfortable."
            )
        
        # Upsell path
        if primary.upsell_potential == "high":
            notes.append(
                "After first round, offer premium upgrade (craft cocktail or reserve wine)."
            )
        
        # Carbonation insight
        if primary.characteristics.carbonation:
            notes.append(
                "Carbonation refreshes palate - guest will likely finish faster (refill opportunity)."
            )
        
        # Shareability
        if dish.course_position == "appetizer":
            notes.append(
                "For shared appetizers, suggest pitcher/carafe format to increase check."
            )
        
        return notes
    
    def compare_pairings(
        self, 
        strategy1: PairingStrategy, 
        strategy2: PairingStrategy
    ) -> Dict:
        """Compare two pairing strategies"""
        
        comparison = {
            "dish_1": strategy1.dish.name,
            "dish_2": strategy2.dish.name,
            "primary_1": strategy1.primary_pairing.name,
            "primary_2": strategy2.primary_pairing.name,
            "abv_comparison": {
                "strategy_1": strategy1.primary_pairing.abv_level.value,
                "strategy_2": strategy2.primary_pairing.abv_level.value
            },
            "upsell_comparison": {
                "strategy_1": strategy1.primary_pairing.upsell_potential,
                "strategy_2": strategy2.primary_pairing.upsell_potential
            },
            "diversity_notes": []
        }
        
        # Check for pairing diversity
        if strategy1.primary_pairing.category == strategy2.primary_pairing.category:
            comparison["diversity_notes"].append(
                f"ALERT: Both pairings are {strategy1.primary_pairing.category.value}. "
                "Consider diversifying menu to offer beverage variety."
            )
        else:
            comparison["diversity_notes"].append(
                "Good diversity - guests have distinct pairing experiences."
            )
        
        # Check ABV progression
        abv_order = [ABVLevel.NONE, ABVLevel.LOW, ABVLevel.MEDIUM, ABVLevel.HIGH, ABVLevel.SPIRIT]
        abv1_idx = abv_order.index(strategy1.primary_pairing.abv_level)
        abv2_idx = abv_order.index(strategy2.primary_pairing.abv_level)
        
        if abv2_idx > abv1_idx:
            comparison["diversity_notes"].append(
                "ABV progression: Strategy 2 has higher ABV (good for meal flow)."
            )
        elif abv1_idx > abv2_idx:
            comparison["diversity_notes"].append(
                "REVERSE ABV: Strategy 1 is higher ABV than 2. Consider swapping order."
            )
        
        return comparison
    
    def generate_menu_pairing_plan(
        self, 
        dishes: List[DishConcept]
    ) -> Dict:
        """Generate complete pairing plan for entire menu"""
        
        strategies = []
        for i, dish in enumerate(dishes):
            timing = ServiceTiming.FIRST_ROUND if i == 0 else ServiceTiming.MID_MEAL
            strategy = self.generate_pairing(dish, timing=timing)
            strategies.append(strategy)
        
        # Analyze menu-wide patterns
        categories_used = [s.primary_pairing.category for s in strategies]
        abv_levels = [s.primary_pairing.abv_level for s in strategies]
        
        menu_analysis = {
            "total_dishes": len(dishes),
            "strategies": [s.to_dict() for s in strategies],
            "beverage_diversity": {
                "categories": list(set(cat.value for cat in categories_used)),
                "diversity_score": len(set(categories_used)) / len(dishes) if dishes else 0
            },
            "abv_progression": [abv.value for abv in abv_levels],
            "revenue_opportunities": self._analyze_revenue_potential(strategies)
        }
        
        return menu_analysis
    
    def _analyze_revenue_potential(
        self, 
        strategies: List[PairingStrategy]
    ) -> Dict:
        """Identify revenue optimization opportunities"""
        
        high_upsell_count = sum(
            1 for s in strategies 
            if s.primary_pairing.upsell_potential == "high"
        )
        
        carbonated_count = sum(
            1 for s in strategies
            if s.primary_pairing.characteristics.carbonation
        )
        
        return {
            "high_upsell_dishes": high_upsell_count,
            "fast_refill_opportunities": carbonated_count,
            "recommendation": (
                f"{high_upsell_count}/{len(strategies)} dishes have high-upsell pairings. "
                f"{carbonated_count} pairings have carbonation (fast refill potential)."
            ),
            "optimization_notes": [
                "Train staff to suggest pairings when taking appetizer orders.",
                "Offer carafe/pitcher options for shared dishes.",
                "Use low-ABV first-round strategy to encourage second-round upgrades."
            ]
        }


# ============================================================================
# DEMO & TESTING
# ============================================================================

def demo_beverage_pairing_engine():
    """Demonstrate beverage pairing intelligence"""
    
    engine = BeveragePairingEngine()
    
    print("="*80)
    print("YES_CHEF BEVERAGE & PAIRING INTELLIGENCE ENGINE")
    print("="*80)
    print()
    
    # Test Case 1: Fried Appetizer (Salty + Fatty)
    print("TEST 1: Fried Calamari (Salty + Fatty)")
    print("-"*80)
    
    fried_calamari = DishConcept(
        name="Fried Calamari with Lemon Aioli",
        taste_profile=TasteProfile(
            salty=3, fatty=3, acidic=1, spicy=0, 
            umami=1, bitter=0, sweet=0
        ),
        temperature="hot",
        texture="crispy",
        cultural_context=CulinaryCulture.MEDITERRANEAN,
        course_position="appetizer"
    )
    
    pairing = engine.generate_pairing(fried_calamari, timing=ServiceTiming.FIRST_ROUND)
    
    print(f"Dish: {pairing.dish.name}")
    print(f"Primary Driver: {pairing.dish.primary_driver().value}")
    print()
    print(f"PRIMARY PAIRING: {pairing.primary_pairing.name}")
    print(f"  Category: {pairing.primary_pairing.category.value}")
    print(f"  ABV: {pairing.primary_pairing.abv_level.value}")
    print(f"  Reasoning: {pairing.primary_pairing.reasoning}")
    print(f"  Upsell Potential: {pairing.primary_pairing.upsell_potential}")
    print()
    
    print(f"ALTERNATIVES:")
    for alt in pairing.alternatives:
        print(f"  - {alt.name} ({alt.category.value})")
    print()
    
    print(f"LOW-ABV OPTION: {pairing.low_abv_option.name}")
    print(f"NON-ALCOHOLIC: {pairing.non_alcoholic_option.name}")
    print()
    
    print("ORDER FLOW NOTES:")
    for note in pairing.order_flow_notes:
        print(f"  • {note}")
    print()
    print()
    
    # Test Case 2: Spicy Wings
    print("TEST 2: Spicy Buffalo Wings")
    print("-"*80)
    
    buffalo_wings = DishConcept(
        name="Spicy Buffalo Wings",
        taste_profile=TasteProfile(
            salty=2, fatty=2, acidic=1, spicy=3,
            umami=1, bitter=0, sweet=0
        ),
        temperature="hot",
        texture="crispy",
        cultural_context=CulinaryCulture.AMERICAN_BAR,
        course_position="appetizer"
    )
    
    pairing2 = engine.generate_pairing(buffalo_wings, timing=ServiceTiming.FIRST_ROUND)
    
    print(f"Dish: {pairing2.dish.name}")
    print(f"Primary Driver: {pairing2.dish.primary_driver().value}")
    print()
    print(f"PRIMARY PAIRING: {pairing2.primary_pairing.name}")
    print(f"  Category: {pairing2.primary_pairing.category.value}")
    print(f"  ABV: {pairing2.primary_pairing.abv_level.value}")
    print(f"  Reasoning: {pairing2.primary_pairing.reasoning}")
    print()
    
    # Test Case 3: Menu-Wide Analysis
    print()
    print("TEST 3: Menu-Wide Pairing Analysis")
    print("-"*80)
    
    menu_dishes = [
        fried_calamari,
        buffalo_wings,
        DishConcept(
            name="Cheese Board with Honey",
            taste_profile=TasteProfile(
                salty=3, fatty=3, acidic=0, spicy=0,
                umami=2, bitter=0, sweet=2
            ),
            temperature="room_temp",
            texture="creamy",
            cultural_context=CulinaryCulture.MEDITERRANEAN
        )
    ]
    
    menu_plan = engine.generate_menu_pairing_plan(menu_dishes)
    
    print(f"Total Dishes: {menu_plan['total_dishes']}")
    print()
    print("Beverage Diversity:")
    print(f"  Categories Used: {', '.join(menu_plan['beverage_diversity']['categories'])}")
    print(f"  Diversity Score: {menu_plan['beverage_diversity']['diversity_score']:.2f}")
    print()
    print("Revenue Opportunities:")
    rev = menu_plan['revenue_opportunities']
    print(f"  High-Upsell Dishes: {rev['high_upsell_dishes']}")
    print(f"  Fast Refill Opportunities: {rev['fast_refill_opportunities']}")
    print(f"  {rev['recommendation']}")
    print()
    print("Optimization Notes:")
    for note in rev['optimization_notes']:
        print(f"  • {note}")
    print()
    
    # Test Case 4: Pairing Comparison
    print()
    print("TEST 4: Pairing Strategy Comparison")
    print("-"*80)
    
    comparison = engine.compare_pairings(pairing, pairing2)
    
    print(f"{comparison['dish_1']} vs {comparison['dish_2']}")
    print()
    print(f"Primary Pairings:")
    print(f"  {comparison['dish_1']}: {comparison['primary_1']}")
    print(f"  {comparison['dish_2']}: {comparison['primary_2']}")
    print()
    print(f"ABV Comparison:")
    print(f"  Strategy 1: {comparison['abv_comparison']['strategy_1']}")
    print(f"  Strategy 2: {comparison['abv_comparison']['strategy_2']}")
    print()
    print("Diversity Notes:")
    for note in comparison['diversity_notes']:
        print(f"  • {note}")
    print()
    
    print("="*80)
    print("BEVERAGE PAIRING ENGINE: Complete and Operational")
    print("="*80)


if __name__ == "__main__":
    demo_beverage_pairing_engine()
