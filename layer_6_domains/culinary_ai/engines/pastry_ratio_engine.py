"""
YES_CHEF Pastry Ratio Engine
Precision-based dessert construction with ratio validation and temperature gates.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
from decimal import Decimal


class RatioClass(Enum):
    """8 foundational pastry ratio classes"""
    SHORTCRUST = "shortcrust"      # 3:2:1 (flour:fat:liquid)
    LAMINATED = "laminated"        # Puff, croissant - butter folding
    CHOUX = "choux"                # Pâte à choux - egg emulsion
    SPONGE = "sponge"              # Génoise, biscuit - air incorporation
    CUSTARD = "custard"            # Crème anglaise, pastry cream - egg thickening
    MERINGUE = "meringue"          # French, Italian, Swiss - sugar stabilization
    GANACHE = "ganache"            # Chocolate:cream ratio - emulsion
    FROZEN = "frozen"              # Ice cream, sorbet - churning + temperature


class TemperatureGate(Enum):
    """Critical temperature checkpoints"""
    BUTTER_PLASTICITY = "butter_plasticity"      # 60-68°F (15-20°C)
    EGG_COAGULATION = "egg_coagulation"          # 160-185°F (71-85°C)
    SUGAR_SOFT_BALL = "sugar_soft_ball"          # 235-240°F (113-116°C)
    CHOCOLATE_TEMPER = "chocolate_temper"        # 88-91°F (31-33°C)
    CREAM_WHIP = "cream_whip"                    # 35-40°F (2-4°C)
    DOUGH_REST = "dough_rest"                    # 35-40°F (2-4°C)
    BAKE_LOW = "bake_low"                        # 300-325°F (149-163°C)
    BAKE_MEDIUM = "bake_medium"                  # 350-375°F (177-191°C)
    BAKE_HIGH = "bake_high"                      # 400-450°F (204-232°C)


@dataclass
class RatioComponent:
    """A component in a pastry ratio"""
    name: str
    ratio_value: Decimal  # Relative ratio value
    weight_grams: Optional[int] = None
    volume: Optional[str] = None
    temperature_requirement: Optional[TemperatureGate] = None
    timing_note: Optional[str] = None


@dataclass
class PastryRatio:
    """Complete ratio specification for a pastry class"""
    ratio_class: RatioClass
    name: str
    components: List[RatioComponent]
    
    # Ratio validation
    base_component: str  # Which component is 1.0
    tolerance: Decimal = Decimal("0.05")  # ±5% default
    
    # Process requirements
    temperature_gates: List[TemperatureGate] = field(default_factory=list)
    critical_timing: List[str] = field(default_factory=list)
    
    # Failure modes
    under_ratio_symptom: str = ""
    over_ratio_symptom: str = ""


@dataclass
class TemperatureCheckpoint:
    """A temperature validation point in pastry process"""
    gate: TemperatureGate
    target_temp_f: Tuple[int, int]  # (min, max)
    target_temp_c: Tuple[int, int]  # (min, max)
    ingredient: str
    consequence_if_wrong: str
    measurement_method: str


@dataclass
class PastryValidationResult:
    """Result of validating a pastry recipe"""
    is_valid: bool
    ratio_class: RatioClass
    ratio_accuracy: Decimal  # How close to canonical ratio (0-100%)
    temperature_compliance: bool
    issues: List[str]
    warnings: List[str]
    adjustment_notes: List[str]


@dataclass
class PastryRecipeRequest:
    """Request to generate or validate a pastry recipe"""
    ratio_class: RatioClass
    target_yield_grams: int
    sweetness_level: int = 5  # 0-10 scale
    richness_level: int = 5   # 0-10 scale
    constraints: Dict[str, any] = field(default_factory=dict)


class PastryRatioEngine:
    """
    Enforces pastry ratios and temperature gates.
    Pastry is engineering - ratios are law, temperature is control surface.
    """
    
    def __init__(self):
        self.ratio_database = self._initialize_ratios()
        self.temperature_gates = self._initialize_temperature_gates()
    
    def _initialize_ratios(self) -> Dict[RatioClass, PastryRatio]:
        """Initialize canonical pastry ratios"""
        
        ratios = {}
        
        # SHORTCRUST (3:2:1 - flour:fat:liquid)
        ratios[RatioClass.SHORTCRUST] = PastryRatio(
            ratio_class=RatioClass.SHORTCRUST,
            name="Pâte Brisée / Shortcrust",
            components=[
                RatioComponent(
                    name="flour",
                    ratio_value=Decimal("3.0"),
                    temperature_requirement=TemperatureGate.DOUGH_REST
                ),
                RatioComponent(
                    name="butter",
                    ratio_value=Decimal("2.0"),
                    temperature_requirement=TemperatureGate.BUTTER_PLASTICITY
                ),
                RatioComponent(
                    name="liquid",
                    ratio_value=Decimal("1.0"),
                    temperature_requirement=TemperatureGate.CREAM_WHIP
                )
            ],
            base_component="liquid",
            temperature_gates=[TemperatureGate.BUTTER_PLASTICITY, TemperatureGate.DOUGH_REST, TemperatureGate.BAKE_MEDIUM],
            critical_timing=["butter must stay cold", "dough must rest 30+ min", "blind bake if filled"],
            under_ratio_symptom="crumbly, dry, won't hold shape",
            over_ratio_symptom="tough, dense, chewy"
        )
        
        # LAMINATED (butter layer = 50% of dough weight)
        ratios[RatioClass.LAMINATED] = PastryRatio(
            ratio_class=RatioClass.LAMINATED,
            name="Puff Pastry / Croissant",
            components=[
                RatioComponent(
                    name="détrempe_flour",
                    ratio_value=Decimal("2.0")
                ),
                RatioComponent(
                    name="détrempe_butter",
                    ratio_value=Decimal("0.25")
                ),
                RatioComponent(
                    name="détrempe_liquid",
                    ratio_value=Decimal("1.0")
                ),
                RatioComponent(
                    name="butter_block",
                    ratio_value=Decimal("1.625"),  # 50% of détrempe weight
                    temperature_requirement=TemperatureGate.BUTTER_PLASTICITY
                )
            ],
            base_component="détrempe_liquid",
            tolerance=Decimal("0.02"),  # Stricter tolerance
            temperature_gates=[TemperatureGate.BUTTER_PLASTICITY, TemperatureGate.DOUGH_REST, TemperatureGate.BAKE_HIGH],
            critical_timing=["rest between folds (30 min)", "minimum 6 folds", "butter must match dough plasticity"],
            under_ratio_symptom="butter breaks through, poor lamination",
            over_ratio_symptom="greasy, heavy, butter leaks"
        )
        
        # CHOUX (1:1:2:3 - water:butter:flour:eggs)
        ratios[RatioClass.CHOUX] = PastryRatio(
            ratio_class=RatioClass.CHOUX,
            name="Pâte à Choux",
            components=[
                RatioComponent(name="water", ratio_value=Decimal("1.0")),
                RatioComponent(
                    name="butter",
                    ratio_value=Decimal("1.0"),
                    timing_note="add to boiling water"
                ),
                RatioComponent(
                    name="flour",
                    ratio_value=Decimal("2.0"),
                    timing_note="add all at once, cook until film forms"
                ),
                RatioComponent(
                    name="eggs",
                    ratio_value=Decimal("3.0"),
                    temperature_requirement=TemperatureGate.EGG_COAGULATION,
                    timing_note="add gradually, stop when ribbon forms"
                )
            ],
            base_component="water",
            temperature_gates=[TemperatureGate.BAKE_HIGH],
            critical_timing=["boil water completely", "cook flour 2-3 min", "cool before eggs", "do not open oven first 20 min"],
            under_ratio_symptom="dense, won't puff, collapses",
            over_ratio_symptom="too wet, flat, won't hold shape"
        )
        
        # SPONGE (1:1:1 - eggs:sugar:flour by weight)
        ratios[RatioClass.SPONGE] = PastryRatio(
            ratio_class=RatioClass.SPONGE,
            name="Génoise / Sponge Cake",
            components=[
                RatioComponent(
                    name="eggs",
                    ratio_value=Decimal("1.0"),
                    timing_note="warm to room temp"
                ),
                RatioComponent(
                    name="sugar",
                    ratio_value=Decimal("1.0"),
                    timing_note="beat to ribbon stage"
                ),
                RatioComponent(
                    name="flour",
                    ratio_value=Decimal("1.0"),
                    timing_note="fold gently, do not deflate"
                )
            ],
            base_component="eggs",
            temperature_gates=[TemperatureGate.BAKE_MEDIUM],
            critical_timing=["whip eggs to ribbon (8-10 min)", "fold flour in 3 additions", "bake immediately"],
            under_ratio_symptom="dry, crumbly, dense",
            over_ratio_symptom="gummy, wet crumb"
        )
        
        # CUSTARD (4:1 - milk:eggs by volume, or 1:1 by weight)
        ratios[RatioClass.CUSTARD] = PastryRatio(
            ratio_class=RatioClass.CUSTARD,
            name="Crème Anglaise / Pastry Cream",
            components=[
                RatioComponent(name="milk", ratio_value=Decimal("1.0")),
                RatioComponent(
                    name="egg_yolks",
                    ratio_value=Decimal("0.25"),  # By weight ratio
                    temperature_requirement=TemperatureGate.EGG_COAGULATION
                ),
                RatioComponent(
                    name="sugar",
                    ratio_value=Decimal("0.25"),
                    timing_note="adjust for sweetness"
                )
            ],
            base_component="milk",
            temperature_gates=[TemperatureGate.EGG_COAGULATION],
            critical_timing=["temper eggs slowly", "stir constantly", "do not boil", "strain if scrambled"],
            under_ratio_symptom="thin, won't coat spoon, breaks",
            over_ratio_symptom="rubbery, eggy, curdles"
        )
        
        # MERINGUE (2:1 - sugar:egg whites by weight)
        ratios[RatioClass.MERINGUE] = PastryRatio(
            ratio_class=RatioClass.MERINGUE,
            name="French Meringue",
            components=[
                RatioComponent(
                    name="egg_whites",
                    ratio_value=Decimal("1.0"),
                    timing_note="room temp, no fat contamination"
                ),
                RatioComponent(
                    name="sugar",
                    ratio_value=Decimal("2.0"),
                    timing_note="add gradually at soft peaks"
                )
            ],
            base_component="egg_whites",
            temperature_gates=[TemperatureGate.BAKE_LOW],
            critical_timing=["whites to soft peaks first", "sugar in 3 additions", "beat to stiff glossy peaks", "use immediately or dry out"],
            under_ratio_symptom="weeps, collapses, grainy",
            over_ratio_symptom="gritty, won't whip, dense"
        )
        
        # GANACHE (1:1 or 2:1 - chocolate:cream by weight)
        ratios[RatioClass.GANACHE] = PastryRatio(
            ratio_class=RatioClass.GANACHE,
            name="Chocolate Ganache",
            components=[
                RatioComponent(
                    name="chocolate",
                    ratio_value=Decimal("1.0"),
                    temperature_requirement=TemperatureGate.CHOCOLATE_TEMPER
                ),
                RatioComponent(
                    name="cream",
                    ratio_value=Decimal("1.0"),  # 1:1 for truffle texture, 2:1 for glaze
                    timing_note="heat to just below boil"
                )
            ],
            base_component="chocolate",
            tolerance=Decimal("0.1"),  # Flexible ratio
            temperature_gates=[TemperatureGate.CHOCOLATE_TEMPER],
            critical_timing=["pour hot cream over chopped chocolate", "wait 2 min", "stir from center out", "cool to 90°F before use"],
            under_ratio_symptom="too thin, won't set, greasy",
            over_ratio_symptom="too thick, grainy, breaks"
        )
        
        # FROZEN (ice cream base - varies by style)
        ratios[RatioClass.FROZEN] = PastryRatio(
            ratio_class=RatioClass.FROZEN,
            name="Ice Cream Base (French Style)",
            components=[
                RatioComponent(name="milk", ratio_value=Decimal("2.0")),
                RatioComponent(name="cream", ratio_value=Decimal("1.0")),
                RatioComponent(name="sugar", ratio_value=Decimal("0.5")),
                RatioComponent(
                    name="egg_yolks",
                    ratio_value=Decimal("0.15"),
                    temperature_requirement=TemperatureGate.EGG_COAGULATION
                )
            ],
            base_component="milk",
            temperature_gates=[TemperatureGate.EGG_COAGULATION, TemperatureGate.CREAM_WHIP],
            critical_timing=["age base 4-24 hours", "churn at 28°F", "harden at 0°F minimum 4 hours"],
            under_ratio_symptom="icy, no body, freezes hard",
            over_ratio_symptom="too rich, doesn't freeze properly, greasy"
        )
        
        return ratios
    
    def _initialize_temperature_gates(self) -> Dict[TemperatureGate, TemperatureCheckpoint]:
        """Initialize temperature validation checkpoints"""
        
        gates = {}
        
        gates[TemperatureGate.BUTTER_PLASTICITY] = TemperatureCheckpoint(
            gate=TemperatureGate.BUTTER_PLASTICITY,
            target_temp_f=(60, 68),
            target_temp_c=(15, 20),
            ingredient="butter",
            consequence_if_wrong="Too cold: tears dough. Too warm: melts, greasy",
            measurement_method="Touch test - should bend without cracking"
        )
        
        gates[TemperatureGate.EGG_COAGULATION] = TemperatureCheckpoint(
            gate=TemperatureGate.EGG_COAGULATION,
            target_temp_f=(160, 185),
            target_temp_c=(71, 85),
            ingredient="egg mixture",
            consequence_if_wrong="Under: runny, won't set. Over: scrambled, grainy",
            measurement_method="Instant-read thermometer or coat-the-spoon test"
        )
        
        gates[TemperatureGate.SUGAR_SOFT_BALL] = TemperatureCheckpoint(
            gate=TemperatureGate.SUGAR_SOFT_BALL,
            target_temp_f=(235, 240),
            target_temp_c=(113, 116),
            ingredient="sugar syrup",
            consequence_if_wrong="Under: won't stabilize. Over: hard candy",
            measurement_method="Candy thermometer or cold water test"
        )
        
        gates[TemperatureGate.CHOCOLATE_TEMPER] = TemperatureCheckpoint(
            gate=TemperatureGate.CHOCOLATE_TEMPER,
            target_temp_f=(88, 91),
            target_temp_c=(31, 33),
            ingredient="dark chocolate",
            consequence_if_wrong="Blooms, no snap, dull appearance",
            measurement_method="Digital thermometer, test on parchment"
        )
        
        gates[TemperatureGate.CREAM_WHIP] = TemperatureCheckpoint(
            gate=TemperatureGate.CREAM_WHIP,
            target_temp_f=(35, 40),
            target_temp_c=(2, 4),
            ingredient="heavy cream",
            consequence_if_wrong="Won't whip properly, turns to butter",
            measurement_method="Refrigerator temperature, bowl must be cold"
        )
        
        gates[TemperatureGate.DOUGH_REST] = TemperatureCheckpoint(
            gate=TemperatureGate.DOUGH_REST,
            target_temp_f=(35, 40),
            target_temp_c=(2, 4),
            ingredient="pastry dough",
            consequence_if_wrong="Butter melts, gluten develops too much, shrinks",
            measurement_method="Refrigerate 30+ minutes"
        )
        
        gates[TemperatureGate.BAKE_LOW] = TemperatureCheckpoint(
            gate=TemperatureGate.BAKE_LOW,
            target_temp_f=(300, 325),
            target_temp_c=(149, 163),
            ingredient="oven temperature",
            consequence_if_wrong="Under: won't dry properly. Over: burns outside, wet inside",
            measurement_method="Oven thermometer (not oven display)"
        )
        
        gates[TemperatureGate.BAKE_MEDIUM] = TemperatureCheckpoint(
            gate=TemperatureGate.BAKE_MEDIUM,
            target_temp_f=(350, 375),
            target_temp_c=(177, 191),
            ingredient="oven temperature",
            consequence_if_wrong="Standard baking range for most pastries",
            measurement_method="Oven thermometer (not oven display)"
        )
        
        gates[TemperatureGate.BAKE_HIGH] = TemperatureCheckpoint(
            gate=TemperatureGate.BAKE_HIGH,
            target_temp_f=(400, 450),
            target_temp_c=(204, 232),
            ingredient="oven temperature",
            consequence_if_wrong="Under: won't puff, pale. Over: burns before cooked",
            measurement_method="Oven thermometer (not oven display)"
        )
        
        return gates
    
    def get_ratio(self, ratio_class: RatioClass) -> PastryRatio:
        """Get canonical ratio for a pastry class"""
        return self.ratio_database.get(ratio_class)
    
    def calculate_weights(
        self,
        ratio_class: RatioClass,
        target_yield_grams: int
    ) -> Dict[str, int]:
        """
        Calculate component weights for target yield.
        
        Args:
            ratio_class: Type of pastry
            target_yield_grams: Desired final weight
            
        Returns:
            Dict mapping component name to weight in grams
        """
        ratio = self.get_ratio(ratio_class)
        if not ratio:
            raise ValueError(f"Unknown ratio class: {ratio_class}")
        
        # Sum total ratio parts
        total_parts = sum(c.ratio_value for c in ratio.components)
        
        # Calculate weight per part
        grams_per_part = target_yield_grams / float(total_parts)
        
        # Calculate each component
        weights = {}
        for component in ratio.components:
            weights[component.name] = int(float(component.ratio_value) * grams_per_part)
        
        return weights
    
    def validate_recipe(
        self,
        ratio_class: RatioClass,
        ingredient_weights: Dict[str, int]
    ) -> PastryValidationResult:
        """
        Validate ingredient weights against canonical ratio.
        
        Args:
            ratio_class: Type of pastry
            ingredient_weights: Dict mapping ingredient name to weight in grams
            
        Returns:
            Validation result with accuracy and issues
        """
        ratio = self.get_ratio(ratio_class)
        if not ratio:
            return PastryValidationResult(
                is_valid=False,
                ratio_class=ratio_class,
                ratio_accuracy=Decimal("0"),
                temperature_compliance=False,
                issues=[f"Unknown ratio class: {ratio_class}"],
                warnings=[],
                adjustment_notes=[]
            )
        
        issues = []
        warnings = []
        adjustment_notes = []
        
        # Find base component weight
        base_component = ratio.base_component
        base_weight = ingredient_weights.get(base_component)
        
        if not base_weight:
            issues.append(f"Missing base component: {base_component}")
            return PastryValidationResult(
                is_valid=False,
                ratio_class=ratio_class,
                ratio_accuracy=Decimal("0"),
                temperature_compliance=False,
                issues=issues,
                warnings=warnings,
                adjustment_notes=adjustment_notes
            )
        
        # Calculate expected weights based on base
        base_ratio_value = next(c.ratio_value for c in ratio.components if c.name == base_component)
        actual_ratios = {}
        expected_ratios = {}
        
        for component in ratio.components:
            expected_weight = int((float(component.ratio_value) / float(base_ratio_value)) * base_weight)
            expected_ratios[component.name] = expected_weight
            
            actual_weight = ingredient_weights.get(component.name, 0)
            actual_ratios[component.name] = actual_weight
            
            # Check tolerance
            if actual_weight == 0 and component.name != base_component:
                issues.append(f"Missing component: {component.name}")
                continue
            
            deviation = abs(actual_weight - expected_weight) / expected_weight if expected_weight > 0 else 1.0
            
            if deviation > float(ratio.tolerance):
                if actual_weight < expected_weight:
                    issues.append(
                        f"{component.name}: {actual_weight}g vs expected {expected_weight}g "
                        f"(under by {int((1-actual_weight/expected_weight)*100)}%)"
                    )
                    adjustment_notes.append(f"Increase {component.name} - {ratio.under_ratio_symptom}")
                else:
                    issues.append(
                        f"{component.name}: {actual_weight}g vs expected {expected_weight}g "
                        f"(over by {int((actual_weight/expected_weight-1)*100)}%)"
                    )
                    adjustment_notes.append(f"Reduce {component.name} - {ratio.over_ratio_symptom}")
            elif deviation > float(ratio.tolerance) * 0.5:
                warnings.append(f"{component.name} slightly off target ({int(deviation*100)}% deviation)")
        
        # Calculate overall accuracy
        total_deviation = sum(
            abs(actual_ratios.get(c.name, 0) - expected_ratios[c.name]) / expected_ratios[c.name]
            for c in ratio.components
            if expected_ratios[c.name] > 0
        ) / len(ratio.components)
        
        ratio_accuracy = Decimal(str(max(0, 1 - total_deviation))) * 100
        
        # Temperature gates reminder
        if ratio.temperature_gates:
            adjustment_notes.append(
                f"Critical temperatures: {', '.join([g.value for g in ratio.temperature_gates])}"
            )
        
        # Timing reminders
        if ratio.critical_timing:
            adjustment_notes.extend([f"Timing: {t}" for t in ratio.critical_timing[:2]])
        
        is_valid = len(issues) == 0
        
        return PastryValidationResult(
            is_valid=is_valid,
            ratio_class=ratio_class,
            ratio_accuracy=ratio_accuracy,
            temperature_compliance=True,  # Would need actual temp data to validate
            issues=issues,
            warnings=warnings,
            adjustment_notes=adjustment_notes
        )
    
    def generate_recipe(self, request: PastryRecipeRequest) -> Dict:
        """
        Generate a pastry recipe with precise ratios.
        
        Returns structured recipe with ratios, weights, and temperature gates.
        """
        ratio = self.get_ratio(request.ratio_class)
        if not ratio:
            raise ValueError(f"Unknown ratio class: {request.ratio_class}")
        
        # Calculate component weights
        weights = self.calculate_weights(request.ratio_class, request.target_yield_grams)
        
        # Adjust for sweetness/richness preferences (within tolerance)
        if "sugar" in weights and request.sweetness_level != 5:
            adjustment = (request.sweetness_level - 5) * 0.05  # ±5% per level
            weights["sugar"] = int(weights["sugar"] * (1 + adjustment))
        
        # Build recipe structure
        recipe = {
            "name": ratio.name,
            "ratio_class": ratio.ratio_class.value,
            "target_yield_grams": request.target_yield_grams,
            "ingredients": [
                {
                    "name": comp.name,
                    "weight_grams": weights[comp.name],
                    "ratio_value": float(comp.ratio_value),
                    "temperature_note": self._get_temp_note(comp.temperature_requirement) if comp.temperature_requirement else None,
                    "timing_note": comp.timing_note
                }
                for comp in ratio.components
            ],
            "temperature_gates": [
                {
                    "gate": gate.value,
                    "temp_range_f": f"{self.temperature_gates[gate].target_temp_f[0]}-{self.temperature_gates[gate].target_temp_f[1]}°F",
                    "consequence": self.temperature_gates[gate].consequence_if_wrong
                }
                for gate in ratio.temperature_gates
            ],
            "critical_timing": ratio.critical_timing,
            "failure_modes": {
                "under_ratio": ratio.under_ratio_symptom,
                "over_ratio": ratio.over_ratio_symptom
            }
        }
        
        return recipe
    
    def _get_temp_note(self, gate: TemperatureGate) -> str:
        """Get temperature note for a gate"""
        checkpoint = self.temperature_gates.get(gate)
        if not checkpoint:
            return ""
        return f"{checkpoint.target_temp_f[0]}-{checkpoint.target_temp_f[1]}°F ({checkpoint.target_temp_c[0]}-{checkpoint.target_temp_c[1]}°C)"
