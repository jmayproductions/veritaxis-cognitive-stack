"""
YES_CHEF Bar Chef & Cocktail Science Engine

Production Intelligence:
- Cocktail structural theory (base, acid, sweet, bitter, dilution)
- Dilution science and ice governance
- Batch production formulas (stable acid replacement, pre-dilution)
- Frozen cocktail machine science (Brix, ABV, crystal control)
- Draft cocktail systems (kegs, carbonation, shelf life)
- Bar mise en place and cost governance

Philosophy:
"Consistency beats creativity under volume. One perfect drink → 1,000 identical drinks."
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Tuple
import json
from decimal import Decimal


# ============================================================================
# ENUMS & TYPE DEFINITIONS
# ============================================================================

class CocktailMethod(Enum):
    """Preparation method"""
    SHAKEN = "shaken"
    STIRRED = "stirred"
    BUILT = "built"
    BLENDED = "blended"
    FROZEN_MACHINE = "frozen_machine"


class IceType(Enum):
    """Ice form factor"""
    LARGE_CUBE = "large_cube"  # Slow dilution
    KOLD_DRAFT = "kold_draft"  # Balanced standard
    CRUSHED = "crushed"  # Rapid dilution
    MACHINE_FLAKE = "machine_flake"  # Unstable
    SPHERE = "sphere"  # Ultra-slow dilution


class ServiceStyle(Enum):
    """How cocktail is served"""
    MADE_TO_ORDER = "made_to_order"
    BATCHED_BOTTLED = "batched_bottled"
    DRAFT_SYSTEM = "draft_system"
    FROZEN_MACHINE = "frozen_machine"


class AcidType(Enum):
    """Acid source for cocktails"""
    FRESH_CITRUS = "fresh_citrus"  # Lime, lemon (unstable, must be fresh)
    STABLE_ACID = "stable_acid"  # Citric + malic solution
    VERJUS = "verjus"  # Grape juice acid
    SHRUB = "shrub"  # Vinegar-based
    WINE_ACID = "wine_acid"  # Tartaric acid


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class CocktailStructure:
    """The 5 structural pillars of any cocktail"""
    base_spirit: str  # "vodka", "tequila", "rum", etc.
    base_abv: float  # Percentage alcohol by volume in base
    base_oz: float  # Ounces of base spirit
    
    acid_type: AcidType
    acid_oz: float  # Ounces of acid component
    
    sweet_component: str  # "simple syrup", "agave", "honey", etc.
    sweet_oz: float  # Ounces of sweet
    
    bitter_component: Optional[str] = None  # "Angostura", "orange bitters", etc.
    bitter_dashes: int = 0
    
    target_dilution_percent: float = 20.0  # Target dilution percentage
    
    def total_volume(self) -> float:
        """Total volume before dilution"""
        return self.base_oz + self.acid_oz + self.sweet_oz
    
    def final_abv(self) -> float:
        """Calculate final ABV after dilution"""
        alcohol_oz = self.base_oz * (self.base_abv / 100.0)
        diluted_total = self.total_volume() / (1 - self.target_dilution_percent / 100.0)
        return (alcohol_oz / diluted_total) * 100.0
    
    def dilution_oz(self) -> float:
        """Calculate required dilution in ounces"""
        pre_dilution = self.total_volume()
        post_dilution = pre_dilution / (1 - self.target_dilution_percent / 100.0)
        return post_dilution - pre_dilution


@dataclass
class DilutionProfile:
    """Dilution specifications for cocktail method"""
    method: CocktailMethod
    target_percent: float  # Target dilution percentage
    ice_type: IceType
    shake_time_seconds: Optional[int] = None
    stir_time_seconds: Optional[int] = None
    
    def to_dict(self) -> Dict:
        return {
            "method": self.method.value,
            "target_percent": f"{self.target_percent}%",
            "ice_type": self.ice_type.value,
            "shake_time": self.shake_time_seconds,
            "stir_time": self.stir_time_seconds
        }


@dataclass
class BatchFormula:
    """Batched cocktail production formula"""
    cocktail_name: str
    base_recipe: CocktailStructure
    batch_size_servings: int
    
    # Batching adjustments
    stable_acid_replacement: bool  # Replace fresh citrus?
    pre_dilution_added: bool
    sweetness_adjustment_factor: float = 0.95  # Reduce sweetness 5% when batching
    
    def calculate_batch_volumes(self) -> Dict[str, float]:
        """Calculate scaled volumes for batch"""
        base = self.base_recipe
        multiplier = self.batch_size_servings
        
        volumes = {
            "base_spirit_oz": base.base_oz * multiplier,
            "acid_oz": base.acid_oz * multiplier,
            "sweet_oz": base.sweet_oz * multiplier * self.sweetness_adjustment_factor,
        }
        
        # Add pre-dilution if enabled
        if self.pre_dilution_added:
            single_dilution = base.dilution_oz()
            volumes["water_oz"] = single_dilution * multiplier
        
        return volumes
    
    def batch_instructions(self) -> List[str]:
        """Generate batch production instructions"""
        instructions = [
            f"Batch Formula: {self.cocktail_name} ({self.batch_size_servings} servings)",
            "",
            "INGREDIENTS:"
        ]
        
        volumes = self.calculate_batch_volumes()
        for ingredient, oz in volumes.items():
            instructions.append(f"  • {ingredient}: {oz:.1f} oz")
        
        instructions.append("")
        instructions.append("BATCHING NOTES:")
        
        if self.stable_acid_replacement:
            instructions.append("  • CRITICAL: Replace fresh citrus with stable acid solution")
            instructions.append("    (Citric + malic acid or verjus)")
        
        if self.pre_dilution_added:
            instructions.append("  • Dilution pre-calculated and added to batch")
            instructions.append("  • Serve over ice but do NOT shake/stir")
        else:
            instructions.append("  • Dilution NOT included - shake/stir each serving individually")
        
        instructions.append(f"  • Sweetness reduced {(1 - self.sweetness_adjustment_factor) * 100:.0f}% for batch perception")
        instructions.append("")
        instructions.append("STORAGE:")
        instructions.append("  • Refrigerate in sealed container")
        instructions.append("  • Label with date and expected shelf life")
        if self.stable_acid_replacement:
            instructions.append("  • Shelf life: 3-5 days (with stable acid)")
        else:
            instructions.append("  • Shelf life: 24 hours MAX (fresh citrus)")
        
        return instructions


@dataclass
class FrozenCocktailSpec:
    """Frozen cocktail machine specifications"""
    cocktail_name: str
    
    # Critical frozen parameters
    target_brix: float  # Sugar content (12-15 ideal)
    target_abv: float  # Alcohol by volume (8-10% ideal for freezing)
    
    # Components
    base_spirit_oz: float
    base_spirit_abv: float
    
    sweet_oz: float
    sweet_brix: float  # Brix of sweetener
    
    acid_oz: float
    
    water_oz: float  # Dilution
    
    def validate_frozen_specs(self) -> Tuple[bool, List[str]]:
        """Validate if cocktail will freeze properly"""
        issues = []
        
        # Check ABV (too high = won't freeze)
        total_volume = self.base_spirit_oz + self.sweet_oz + self.acid_oz + self.water_oz
        alcohol_volume = self.base_spirit_oz * (self.base_spirit_abv / 100.0)
        final_abv = (alcohol_volume / total_volume) * 100.0
        
        if final_abv > 12:
            issues.append(f"ABV too high ({final_abv:.1f}%) - won't freeze properly. Target: 8-10%")
        elif final_abv < 6:
            issues.append(f"ABV too low ({final_abv:.1f}%) - may freeze too hard")
        
        # Check Brix (too low = icy, too high = syrupy)
        total_sugar_oz = self.sweet_oz * (self.sweet_brix / 100.0)
        final_brix = (total_sugar_oz / total_volume) * 100.0
        
        if final_brix < 10:
            issues.append(f"Brix too low ({final_brix:.1f}%) - will be icy. Target: 12-15%")
        elif final_brix > 18:
            issues.append(f"Brix too high ({final_brix:.1f}%) - will be too syrupy")
        
        # Check total volume (machine capacity consideration)
        if total_volume < 32:
            issues.append(f"Volume too small ({total_volume:.1f} oz) - consider scaling up for machine")
        
        return (len(issues) == 0, issues)
    
    def to_dict(self) -> Dict:
        total_volume = self.base_spirit_oz + self.sweet_oz + self.acid_oz + self.water_oz
        alcohol_volume = self.base_spirit_oz * (self.base_spirit_abv / 100.0)
        final_abv = (alcohol_volume / total_volume) * 100.0
        
        total_sugar_oz = self.sweet_oz * (self.sweet_brix / 100.0)
        final_brix = (total_sugar_oz / total_volume) * 100.0
        
        valid, issues = self.validate_frozen_specs()
        
        return {
            "cocktail_name": self.cocktail_name,
            "final_abv": f"{final_abv:.1f}%",
            "final_brix": f"{final_brix:.1f}°Bx",
            "total_volume_oz": f"{total_volume:.1f}",
            "will_freeze": valid,
            "issues": issues
        }


@dataclass
class BarMiseEnPlace:
    """Bar prep and mise en place system"""
    station_name: str
    batched_cocktails: List[str] = field(default_factory=list)
    acid_solutions: List[str] = field(default_factory=list)
    sweeteners: List[str] = field(default_factory=list)
    garnishes: List[str] = field(default_factory=list)
    ice_bins: List[str] = field(default_factory=list)
    
    prep_notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "station": self.station_name,
            "batched_cocktails": self.batched_cocktails,
            "acid_solutions": self.acid_solutions,
            "sweeteners": self.sweeteners,
            "garnishes": self.garnishes,
            "ice_bins": self.ice_bins,
            "prep_notes": self.prep_notes
        }


# ============================================================================
# BAR CHEF ENGINE
# ============================================================================

class BarChefEngine:
    """
    Production bar intelligence:
    1. Cocktail structural theory (5 pillars)
    2. Dilution science (method-specific targets)
    3. Batch production (stable acids, pre-dilution)
    4. Frozen machine specs (Brix, ABV validation)
    5. Bar mise en place (systemized prep)
    """
    
    def __init__(self):
        self._load_dilution_profiles()
        self._load_cocktail_theory()
    
    def _load_dilution_profiles(self):
        """Standard dilution targets by method"""
        self.dilution_profiles = {
            CocktailMethod.SHAKEN: DilutionProfile(
                method=CocktailMethod.SHAKEN,
                target_percent=20.0,
                ice_type=IceType.KOLD_DRAFT,
                shake_time_seconds=12
            ),
            CocktailMethod.STIRRED: DilutionProfile(
                method=CocktailMethod.STIRRED,
                target_percent=25.0,
                ice_type=IceType.LARGE_CUBE,
                stir_time_seconds=30
            ),
            CocktailMethod.BUILT: DilutionProfile(
                method=CocktailMethod.BUILT,
                target_percent=15.0,
                ice_type=IceType.LARGE_CUBE
            ),
            CocktailMethod.FROZEN_MACHINE: DilutionProfile(
                method=CocktailMethod.FROZEN_MACHINE,
                target_percent=35.0,
                ice_type=IceType.MACHINE_FLAKE  # Machine creates ice
            )
        }
    
    def _load_cocktail_theory(self):
        """Core cocktail axioms and failure modes"""
        self.cocktail_axioms = [
            "consistency_beats_creativity_under_volume",
            "alcohol_is_heat_and_preservative",
            "dilution_is_an_ingredient",
            "ice_is_a_variable_not_a_constant",
            "batching_requires_rebalancing"
        ]
        
        self.failure_modes = {
            "too_sour": "acid_not_rebalanced",
            "too_sweet": "cheap_mix_or_batching_error",
            "watery": "ice_melt_ignored",
            "burning": "abv_too_high",
            "flat": "over_diluted",
            "harsh": "under_diluted"
        }
    
    def design_cocktail(
        self,
        name: str,
        base_spirit: str,
        base_abv: float,
        base_oz: float,
        acid_oz: float,
        sweet_oz: float,
        method: CocktailMethod,
        acid_type: AcidType = AcidType.FRESH_CITRUS,
        sweet_component: str = "simple_syrup"
    ) -> CocktailStructure:
        """
        Design cocktail with structural theory.
        
        Returns properly balanced cocktail with dilution calculated.
        """
        # Get dilution profile for method
        dilution_profile = self.dilution_profiles.get(method)
        if not dilution_profile:
            dilution_profile = self.dilution_profiles[CocktailMethod.SHAKEN]  # Fallback
        
        cocktail = CocktailStructure(
            base_spirit=base_spirit,
            base_abv=base_abv,
            base_oz=base_oz,
            acid_type=acid_type,
            acid_oz=acid_oz,
            sweet_component=sweet_component,
            sweet_oz=sweet_oz,
            target_dilution_percent=dilution_profile.target_percent
        )
        
        return cocktail
    
    def analyze_cocktail(self, cocktail: CocktailStructure) -> Dict:
        """Analyze cocktail balance and characteristics"""
        
        analysis = {
            "name": f"{cocktail.base_spirit} Cocktail",
            "pre_dilution_volume": f"{cocktail.total_volume():.1f} oz",
            "target_dilution": f"{cocktail.target_dilution_percent}%",
            "dilution_needed": f"{cocktail.dilution_oz():.1f} oz",
            "final_volume": f"{cocktail.total_volume() + cocktail.dilution_oz():.1f} oz",
            "final_abv": f"{cocktail.final_abv():.1f}%",
            "balance_check": self._check_balance(cocktail),
            "acid_type": cocktail.acid_type.value
        }
        
        return analysis
    
    def _check_balance(self, cocktail: CocktailStructure) -> List[str]:
        """Check if cocktail ratios are balanced"""
        notes = []
        
        # Check spirit ratio (should be 40-60% of pre-dilution volume)
        spirit_ratio = cocktail.base_oz / cocktail.total_volume()
        if spirit_ratio < 0.35:
            notes.append("WEAK: Spirit ratio too low (< 35%)")
        elif spirit_ratio > 0.65:
            notes.append("STRONG: Spirit ratio too high (> 65%)")
        else:
            notes.append("✓ Spirit ratio balanced")
        
        # Check acid:sweet ratio (should be roughly 1:1 to 1:2)
        acid_sweet_ratio = cocktail.acid_oz / cocktail.sweet_oz if cocktail.sweet_oz > 0 else 0
        if acid_sweet_ratio < 0.4:
            notes.append("SWEET: Needs more acid")
        elif acid_sweet_ratio > 1.5:
            notes.append("SOUR: Needs more sweet")
        else:
            notes.append("✓ Acid:Sweet balanced")
        
        # Check final ABV (should be 12-18% for most cocktails)
        final_abv = cocktail.final_abv()
        if final_abv < 10:
            notes.append("LOW ABV: May taste weak")
        elif final_abv > 20:
            notes.append("HIGH ABV: May be too strong")
        else:
            notes.append("✓ ABV appropriate for sipping")
        
        return notes
    
    def create_batch_formula(
        self,
        cocktail: CocktailStructure,
        batch_size: int,
        cocktail_name: str
    ) -> BatchFormula:
        """
        Convert single cocktail to batch production formula.
        
        Automatically:
        - Recommends stable acid if using fresh citrus
        - Adds pre-dilution
        - Reduces sweetness 5% for batch perception
        """
        # Check if using fresh citrus (must replace for batching)
        needs_stable_acid = cocktail.acid_type == AcidType.FRESH_CITRUS
        
        batch = BatchFormula(
            cocktail_name=cocktail_name,
            base_recipe=cocktail,
            batch_size_servings=batch_size,
            stable_acid_replacement=needs_stable_acid,
            pre_dilution_added=True,  # Always pre-dilute batches
            sweetness_adjustment_factor=0.95  # 5% reduction
        )
        
        return batch
    
    def create_frozen_spec(
        self,
        name: str,
        base_spirit: str,
        base_spirit_abv: float,
        base_spirit_oz: float,
        sweet_oz: float,
        sweet_brix: float,
        acid_oz: float,
        water_oz: float
    ) -> FrozenCocktailSpec:
        """
        Create frozen cocktail machine specification.
        
        Validates Brix and ABV for proper freezing.
        """
        spec = FrozenCocktailSpec(
            cocktail_name=name,
            target_brix=13.0,  # Ideal middle
            target_abv=9.0,  # Ideal middle
            base_spirit_oz=base_spirit_oz,
            base_spirit_abv=base_spirit_abv,
            sweet_oz=sweet_oz,
            sweet_brix=sweet_brix,
            acid_oz=acid_oz,
            water_oz=water_oz
        )
        
        return spec
    
    def calculate_frozen_machine_specs(
        self,
        cocktail: CocktailStructure,
        target_brix: Optional[float] = None,
        cocktail_name: str = "Frozen Cocktail"
    ) -> FrozenCocktailSpec:
        """
        Calculate frozen machine specs from cocktail structure.
        
        API-friendly wrapper around create_frozen_spec.
        """
        # Use default Brix if not specified
        if target_brix is None:
            target_brix = 13.0
        
        # For frozen, need to calculate appropriate water addition
        # Frozen cocktails need 35% dilution
        target_dilution = 0.35
        pre_dilution_vol = cocktail.total_volume()
        water_needed = pre_dilution_vol * (target_dilution / (1 - target_dilution))
        
        spec = FrozenCocktailSpec(
            cocktail_name=cocktail_name,
            target_brix=target_brix,
            target_abv=cocktail.final_abv(),
            base_spirit_oz=cocktail.base_oz,
            base_spirit_abv=cocktail.base_abv,
            sweet_oz=cocktail.sweet_oz,
            sweet_brix=65.0,  # Assume rich simple syrup
            acid_oz=cocktail.acid_oz,
            water_oz=water_needed
        )
        
        return spec
    
    def calculate_draft_system_specs(
        self,
        cocktail: CocktailStructure,
        keg_size_gallons: float,
        carbonation_volumes: float,
        cocktail_name: str = "Draft Cocktail"
    ) -> Dict:
        """
        Calculate draft system specifications for keg cocktails.
        
        Returns keg formula, carbonation specs, and serving guidelines.
        """
        # Calculate servings per keg (assuming 4.5 oz cocktails)
        serving_size_oz = 4.5
        total_oz_in_keg = keg_size_gallons * 128  # 128 oz per gallon
        servings = int(total_oz_in_keg / serving_size_oz)
        
        # Create batch formula for keg
        batch = self.create_batch_formula(
            cocktail=cocktail,
            batch_size=servings,
            cocktail_name=cocktail_name
        )
        
        # Calculate carbonation pressure (approximate)
        # Volumes CO2 to PSI at 38°F: rough formula is (volumes * 7) + 3
        serving_pressure_psi = (carbonation_volumes * 7) + 3
        
        # Calculate dilution water needed
        water_oz = cocktail.dilution_oz()
        
        # Draft system specs
        specs = {
            "cocktail_name": cocktail_name,
            "keg_size_gallons": keg_size_gallons,
            "total_servings": servings,
            "serving_size_oz": serving_size_oz,
            "carbonation_volumes": carbonation_volumes,
            "serving_pressure_psi": round(serving_pressure_psi, 1),
            "storage_temp_f": 38,
            "shelf_life_days": 14 if batch.stable_acid_replacement else 3,
            "batch_formula": {
                "base_spirit_oz": cocktail.base_oz * servings,
                "acid_oz": cocktail.acid_oz * servings,
                "sweet_oz": cocktail.sweet_oz * servings * 0.95,  # 5% reduction
                "water_oz": water_oz * servings,
                "total_volume_oz": cocktail.total_volume() * servings
            },
            "requires_stable_acid": batch.stable_acid_replacement,
            "notes": [
                "Store at 38°F",
                f"Serve at {serving_pressure_psi} PSI",
                f"Shelf life: {14 if batch.stable_acid_replacement else 3} days",
                "No pulp or fresh citrus for draft system",
                "Clean lines every 2 weeks"
            ]
        }
        
        return specs
    
    def generate_mise_en_place(
        self,
        station_name: str,
        service_volume: str = "high"  # "low", "medium", "high"
    ) -> BarMiseEnPlace:
        """
        Generate bar mise en place checklist.
        
        Systemized prep for consistent service.
        """
        mise = BarMiseEnPlace(station_name=station_name)
        
        # Standard acid solutions
        mise.acid_solutions = [
            "Citric + Malic Acid Solution (5% each)",
            "Fresh Lime Juice (if used same day)",
            "Fresh Lemon Juice (if used same day)"
        ]
        
        # Standard sweeteners
        mise.sweeteners = [
            "Simple Syrup 1:1 (50° Brix)",
            "Rich Simple Syrup 2:1 (65° Brix)",
            "Agave Nectar",
            "Honey Syrup 1:1"
        ]
        
        # Ice prep
        mise.ice_bins = [
            "Large Cube Bin (stirred drinks)",
            "Kold Draft Bin (shaken drinks)",
            "Crushed Ice (tropical drinks)"
        ]
        
        # Prep notes based on volume
        if service_volume == "high":
            mise.prep_notes = [
                "Batch high-volume cocktails (Margarita, Paloma, Daiquiri)",
                "Pre-dilute batched cocktails",
                "Use stable acid solutions only",
                "Pre-portion garnishes",
                "Check frozen machine Brix and ABV daily"
            ]
        elif service_volume == "medium":
            mise.prep_notes = [
                "Batch signature cocktails only",
                "Fresh citrus acceptable (use within 4 hours)",
                "Label all batches with time",
                "Check ice levels hourly"
            ]
        else:  # low
            mise.prep_notes = [
                "Made-to-order preferred",
                "Fresh citrus throughout service",
                "Focus on technique consistency"
            ]
        
        return mise
    
    def diagnose_cocktail_failure(
        self,
        symptom: str,
        cocktail: Optional[CocktailStructure] = None
    ) -> Dict:
        """
        Diagnose cocktail failure and provide fix.
        
        Bar chef troubleshooting intelligence.
        """
        diagnosis = {
            "symptom": symptom,
            "likely_cause": self.failure_modes.get(symptom.lower().replace(" ", "_"), "unknown"),
            "fixes": []
        }
        
        if "sour" in symptom.lower():
            diagnosis["fixes"] = [
                "Add 0.25 oz simple syrup",
                "Reduce acid by 0.25 oz next batch",
                "Check if acid solution is too concentrated"
            ]
        elif "sweet" in symptom.lower():
            diagnosis["fixes"] = [
                "Add 0.25 oz fresh citrus",
                "Reduce sweetener by 0.25 oz next batch",
                "Check sweetener Brix (may be too high)"
            ]
        elif "watery" in symptom.lower() or "flat" in symptom.lower():
            diagnosis["fixes"] = [
                "Over-diluted - reduce shake/stir time",
                "Check ice type (crushed melts too fast)",
                "Verify pre-dilution calculation in batch"
            ]
        elif "burning" in symptom.lower() or "harsh" in symptom.lower():
            diagnosis["fixes"] = [
                "Under-diluted - increase shake/stir time",
                "Add 0.5 oz water to batch",
                "ABV too high - reduce base spirit"
            ]
        else:
            diagnosis["fixes"] = [
                "Verify recipe ratios",
                "Check ingredient freshness",
                "Ensure proper dilution method"
            ]
        
        # If cocktail provided, analyze it
        if cocktail:
            analysis = self.analyze_cocktail(cocktail)
            diagnosis["cocktail_analysis"] = analysis
        
        return diagnosis
    
    def compare_service_styles(
        self,
        cocktail: CocktailStructure,
        cocktail_name: str
    ) -> Dict:
        """
        Compare different service style options for cocktail.
        
        Made-to-order vs Batch vs Frozen vs Draft
        """
        comparison = {
            "cocktail_name": cocktail_name,
            "made_to_order": {
                "consistency": "medium",
                "speed": "slow",
                "labor": "high",
                "best_for": "low_volume_craft_bars"
            },
            "batched": {
                "consistency": "high",
                "speed": "fast",
                "labor": "low",
                "shelf_life": "3-5 days with stable acid",
                "best_for": "high_volume_bars_weddings"
            },
            "frozen_machine": {
                "consistency": "very_high",
                "speed": "very_fast",
                "labor": "very_low",
                "best_for": "pool_bars_beach_clubs",
                "limitations": "ABV < 12%, requires machine"
            },
            "draft_system": {
                "consistency": "very_high",
                "speed": "instant",
                "labor": "very_low",
                "best_for": "high_volume_cocktail_bars",
                "limitations": "no_pulp_no_fresh_citrus"
            }
        }
        
        # Determine best service style based on cocktail properties
        final_abv = cocktail.final_abv()
        uses_fresh_citrus = cocktail.acid_type == AcidType.FRESH_CITRUS
        
        recommendations = []
        
        if final_abv <= 12:
            recommendations.append("FROZEN MACHINE compatible (ABV in range)")
        else:
            recommendations.append("FROZEN MACHINE not compatible (ABV too high)")
        
        if uses_fresh_citrus:
            recommendations.append("BATCH requires stable acid replacement")
            recommendations.append("DRAFT not recommended (fresh citrus)")
        else:
            recommendations.append("BATCH ready (stable acid)")
            recommendations.append("DRAFT compatible")
        
        comparison["recommendations"] = recommendations
        
        return comparison


# ============================================================================
# DEMO & TESTING
# ============================================================================

def demo_bar_chef_engine():
    """Demonstrate bar chef & cocktail science intelligence"""
    
    engine = BarChefEngine()
    
    print("="*80)
    print("YES_CHEF BAR CHEF & COCKTAIL SCIENCE ENGINE")
    print("="*80)
    print()
    
    # Test Case 1: Design Classic Margarita
    print("TEST 1: Classic Margarita Design")
    print("-"*80)
    
    margarita = engine.design_cocktail(
        name="Classic Margarita",
        base_spirit="tequila_blanco",
        base_abv=40.0,
        base_oz=2.0,
        acid_oz=1.0,
        sweet_oz=0.75,
        method=CocktailMethod.SHAKEN,
        acid_type=AcidType.FRESH_CITRUS,
        sweet_component="agave_nectar"
    )
    
    analysis = engine.analyze_cocktail(margarita)
    
    print(f"Cocktail: {analysis['name']}")
    print(f"Pre-Dilution Volume: {analysis['pre_dilution_volume']}")
    print(f"Target Dilution: {analysis['target_dilution']}")
    print(f"Dilution Needed: {analysis['dilution_needed']}")
    print(f"Final Volume: {analysis['final_volume']}")
    print(f"Final ABV: {analysis['final_abv']}")
    print()
    print("Balance Check:")
    for note in analysis['balance_check']:
        print(f"  {note}")
    print()
    print()
    
    # Test Case 2: Batch Production Formula
    print("TEST 2: Batch Production Formula (50 servings)")
    print("-"*80)
    
    batch = engine.create_batch_formula(
        cocktail=margarita,
        batch_size=50,
        cocktail_name="Classic Margarita"
    )
    
    instructions = batch.batch_instructions()
    for line in instructions:
        print(line)
    print()
    print()
    
    # Test Case 3: Frozen Margarita Machine Spec
    print("TEST 3: Frozen Margarita Machine Spec")
    print("-"*80)
    
    frozen_marg = engine.create_frozen_spec(
        name="Frozen Margarita",
        base_spirit="tequila_blanco",
        base_spirit_abv=40.0,
        base_spirit_oz=8.0,  # Lower ratio for frozen
        sweet_oz=6.0,
        sweet_brix=65.0,  # Rich simple syrup
        acid_oz=4.0,
        water_oz=20.0  # Higher dilution for frozen
    )
    
    frozen_analysis = frozen_marg.to_dict()
    
    print(f"Cocktail: {frozen_analysis['cocktail_name']}")
    print(f"Final ABV: {frozen_analysis['final_abv']}")
    print(f"Final Brix: {frozen_analysis['final_brix']}")
    print(f"Total Volume: {frozen_analysis['total_volume_oz']} oz")
    print(f"Will Freeze: {'✓ YES' if frozen_analysis['will_freeze'] else '✗ NO'}")
    
    if frozen_analysis['issues']:
        print("\nISSUES:")
        for issue in frozen_analysis['issues']:
            print(f"  • {issue}")
    else:
        print("\n✓ Frozen spec validated - will freeze properly")
    print()
    print()
    
    # Test Case 4: Bar Mise En Place
    print("TEST 4: Bar Mise En Place (High Volume)")
    print("-"*80)
    
    mise = engine.generate_mise_en_place(
        station_name="Main Bar",
        service_volume="high"
    )
    
    mise_dict = mise.to_dict()
    
    print(f"Station: {mise_dict['station']}")
    print()
    print("Acid Solutions:")
    for acid in mise_dict['acid_solutions']:
        print(f"  • {acid}")
    print()
    print("Sweeteners:")
    for sweet in mise_dict['sweeteners']:
        print(f"  • {sweet}")
    print()
    print("Ice Bins:")
    for ice in mise_dict['ice_bins']:
        print(f"  • {ice}")
    print()
    print("Prep Notes:")
    for note in mise_dict['prep_notes']:
        print(f"  • {note}")
    print()
    print()
    
    # Test Case 5: Diagnose Failure
    print("TEST 5: Cocktail Failure Diagnosis")
    print("-"*80)
    
    diagnosis = engine.diagnose_cocktail_failure(
        symptom="too sour",
        cocktail=margarita
    )
    
    print(f"Symptom: {diagnosis['symptom']}")
    print(f"Likely Cause: {diagnosis['likely_cause']}")
    print()
    print("Fixes:")
    for fix in diagnosis['fixes']:
        print(f"  • {fix}")
    print()
    print()
    
    # Test Case 6: Service Style Comparison
    print("TEST 6: Service Style Comparison")
    print("-"*80)
    
    comparison = engine.compare_service_styles(
        cocktail=margarita,
        cocktail_name="Classic Margarita"
    )
    
    print(f"Cocktail: {comparison['cocktail_name']}")
    print()
    print("Service Style Options:")
    print()
    print("Made-to-Order:")
    for key, val in comparison['made_to_order'].items():
        print(f"  {key}: {val}")
    print()
    print("Batched:")
    for key, val in comparison['batched'].items():
        print(f"  {key}: {val}")
    print()
    print("Frozen Machine:")
    for key, val in comparison['frozen_machine'].items():
        print(f"  {key}: {val}")
    print()
    print("Draft System:")
    for key, val in comparison['draft_system'].items():
        print(f"  {key}: {val}")
    print()
    print("Recommendations:")
    for rec in comparison['recommendations']:
        print(f"  • {rec}")
    print()
    
    print("="*80)
    print("BAR CHEF ENGINE: Complete and Operational")
    print("="*80)


if __name__ == "__main__":
    demo_bar_chef_engine()
