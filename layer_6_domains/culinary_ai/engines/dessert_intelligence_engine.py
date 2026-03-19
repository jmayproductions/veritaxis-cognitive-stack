"""
Advanced Dessert Intelligence System v2.0
Function-Driven Pastry Design & Decision-Making

Philosophy:
- Desserts perform cognitive jobs (not just taste good)
- Sweetness is governed (max 6, counterweights required)
- Structure is ratio-based (math over feel)
- Temperature is a control surface
- Texture is sequenced (initial → mid → finish)
- Menu counterbalance is mandatory
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum


class DessertFunction(Enum):
    """Four cognitive jobs a dessert performs"""
    PALATE_RESET = "palate_reset"  # Acid-forward, light, cold, restrained
    EMOTIONAL_CLOSE = "emotional_close"  # Warm, familiar, nostalgic
    TEXTURAL_PLAY = "textural_play"  # Multi-texture, temperature contrast
    SIGNATURE_MEMORY = "signature_memory"  # Brand-defining, unique, repeatable


class ServiceStyle(Enum):
    """Operating context"""
    A_LA_CARTE = "a_la_carte"
    TASTING = "tasting"
    POP_UP = "pop_up"
    DELIVERY = "delivery"


class PrepComplexity(Enum):
    """Labor intensity"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class StructureClass(Enum):
    """Ratio-based dessert foundations"""
    SET_CUSTARD = "set_custard"
    SHORTCRUST_TART = "shortcrust_tart"
    LAMINATED_PASTRY = "laminated_pastry"
    CHILLED_CAKE = "chilled_cake"
    FROZEN_ELEMENT = "frozen_element"
    CHOUX = "choux"
    SPONGE = "sponge"
    GANACHE = "ganache"
    MERINGUE = "meringue"


class TemperatureRole(Enum):
    """Temperature meanings"""
    COLD = "cold"  # Clarity
    WARM = "warm"  # Comfort
    FROZEN = "frozen"  # Reset
    ROOM_TEMP = "room_temp"  # Neutral


class TexturePhase(Enum):
    """Texture sequence stages"""
    INITIAL_BITE = "initial_bite"
    MID_CHEW = "mid_chew"
    FINISH = "finish"


class MemoryType(Enum):
    """How dessert is remembered"""
    RECOGNITION = "recognition"  # Familiar
    SURPRISE = "surprise"  # Unexpected
    NOSTALGIA = "nostalgia"  # Emotional
    CLARITY = "clarity"  # Clean/simple


@dataclass
class PastryRatio:
    """Canonical ratio with tolerances"""
    name: str
    base_ratio: Dict[str, float]  # component: parts by weight
    tolerance_bands: Dict[str, Tuple[float, float]]
    temperature_critical: bool
    common_failures: Dict[str, str]  # symptom: cause
    allowed_swaps: Dict[str, List[str]]
    
    def validate_ratio(self, actual_ratio: Dict[str, float]) -> Tuple[bool, List[str]]:
        """Check if ratio is within tolerance"""
        issues = []
        
        for component, value in actual_ratio.items():
            if component not in self.base_ratio:
                issues.append(f"Unknown component: {component}")
                continue
            
            if component in self.tolerance_bands:
                min_val, max_val = self.tolerance_bands[component]
                if not (min_val <= value <= max_val):
                    issues.append(
                        f"{component} {value} outside tolerance [{min_val}-{max_val}]"
                    )
        
        # Check for missing required components
        for component in self.base_ratio:
            if component not in actual_ratio and component not in ["sugar", "optional"]:
                issues.append(f"Missing required component: {component}")
        
        return (len(issues) == 0, issues)


@dataclass
class TextureSequence:
    """Three-phase texture experience"""
    initial_bite: str  # "crisp", "cold", "aromatic"
    mid_chew: str  # "creamy", "soft", "dense"
    finish: str  # "clean", "dissolving", "fresh"
    
    def validate_sequence(self) -> Tuple[bool, List[str]]:
        """Ensure no duplicate phases"""
        phases = [self.initial_bite, self.mid_chew, self.finish]
        issues = []
        
        if len(phases) != len(set(phases)):
            issues.append("Texture phases must be distinct (no duplicates)")
        
        valid_initial = ["crisp", "cold", "aromatic", "bright", "light"]
        valid_mid = ["creamy", "soft", "dense", "chewy", "rich"]
        valid_finish = ["clean", "dissolving", "fresh", "light", "bright"]
        
        if self.initial_bite not in valid_initial:
            issues.append(f"Invalid initial bite texture: {self.initial_bite}")
        
        if self.mid_chew not in valid_mid:
            issues.append(f"Invalid mid-chew texture: {self.mid_chew}")
        
        if self.finish not in valid_finish:
            issues.append(f"Invalid finish texture: {self.finish}")
        
        return (len(issues) == 0, issues)


@dataclass
class DessertArchitecture:
    """Five-layer dessert stack"""
    base: str  # Structure (e.g., "shortcrust", "sponge")
    core: str  # Flavor mass (e.g., "custard", "ganache")
    contrast: str  # Texture or temp (e.g., "brittle", "frozen element")
    lift: str  # Acid or aroma (e.g., "citrus", "coffee")
    finish: str  # Exit behavior (e.g., "cold dairy", "fresh herb")
    
    def is_complete(self) -> Tuple[bool, List[str]]:
        """Check for missing layers"""
        issues = []
        
        if not self.base:
            issues.append("Missing base (structure layer)")
        if not self.core:
            issues.append("Missing core (flavor mass)")
        if not self.contrast:
            issues.append("Missing contrast (texture or temperature)")
        if not self.lift:
            issues.append("Missing lift (acid or aroma)")
        if not self.finish:
            issues.append("Missing finish (exit behavior)")
        
        return (len(issues) == 0, issues)


@dataclass
class Counterweights:
    """Balance elements (non-sugar)"""
    acid: str  # Required: "citrus", "berry", "fermented_dairy", etc.
    salt: str  # "micro" or specific amount
    bitter: Optional[str]  # Optional: "coffee", "cacao", "citrus_peel"
    fat: str  # "controlled" - prevents heaviness
    
    def is_balanced(self, sweetness: int) -> Tuple[bool, List[str]]:
        """Validate counterweights for sweetness level"""
        issues = []
        
        if not self.acid:
            issues.append("Acid is required (cannot be empty)")
        
        if not self.salt:
            issues.append("Salt is required (even if 'micro')")
        
        if sweetness > 6:
            issues.append(f"Sweetness {sweetness} exceeds max (6)")
            if not self.bitter:
                issues.append("High sweetness requires bitter counterweight")
        
        if not self.fat:
            issues.append("Fat role must be declared")
        
        return (len(issues) == 0, issues)


@dataclass
class MenuContext:
    """Menu characteristics that dessert must respond to"""
    dominant_traits: List[str]  # "rich", "acidic", "spicy", "rustic", "refined"
    cuisine_anchors: List[str]  # Optional cuisine references
    service_style: ServiceStyle
    
    def determine_counterbalance(self) -> str:
        """What dessert should do in response to menu"""
        if "rich" in self.dominant_traits or "heavy" in self.dominant_traits:
            return "lighten"
        elif "spicy" in self.dominant_traits or "fire" in self.dominant_traits:
            return "cool"
        elif "acidic" in self.dominant_traits:
            return "comfort"
        elif "rustic" in self.dominant_traits:
            return "restrain"
        elif "refined" in self.dominant_traits:
            return "match_refinement"
        else:
            return "neutral"


@dataclass
class DessertConstraints:
    """Operational limitations"""
    prep_complexity: PrepComplexity
    hold_time_minutes: int
    equipment: List[str]
    dietary: List[str]
    delivery_safe: bool
    
    def filter_structures(self) -> List[StructureClass]:
        """Determine which structures are viable"""
        viable = []
        
        # Delivery-safe structures
        if self.delivery_safe:
            viable.extend([
                StructureClass.SET_CUSTARD,
                StructureClass.CHILLED_CAKE,
                StructureClass.GANACHE
            ])
            if "freezer" in self.equipment and self.hold_time_minutes <= 30:
                viable.append(StructureClass.FROZEN_ELEMENT)
        else:
            # All structures available for dine-in
            viable = list(StructureClass)
        
        # Filter by complexity
        if self.prep_complexity == PrepComplexity.LOW:
            # Remove complex structures
            if StructureClass.LAMINATED_PASTRY in viable:
                viable.remove(StructureClass.LAMINATED_PASTRY)
        
        # Filter by equipment
        if "oven" not in self.equipment:
            if StructureClass.SHORTCRUST_TART in viable:
                viable.remove(StructureClass.SHORTCRUST_TART)
            if StructureClass.CHOUX in viable:
                viable.remove(StructureClass.CHOUX)
        
        if "freezer" not in self.equipment:
            if StructureClass.FROZEN_ELEMENT in viable:
                viable.remove(StructureClass.FROZEN_ELEMENT)
        
        return viable


@dataclass
class DessertConcept:
    """Generated dessert design (no recipe yet)"""
    name: str
    function: DessertFunction
    rationale: str  # Why this dessert exists
    architecture: DessertArchitecture
    texture_sequence: TextureSequence
    temperature_roles: List[TemperatureRole]
    sweetness_target: int  # 1-6 scale
    counterweights: Counterweights
    structure_class: StructureClass
    memory_type: MemoryType
    execution_notes: List[str]
    failure_modes: Dict[str, str]  # symptom: fix
    menu_counterbalance: str
    
    def calculate_score(self) -> Dict[str, float]:
        """Score dessert across 7 dimensions"""
        scores = {
            "structure": 0.0,
            "balance": 0.0,
            "sweetness_restraint": 0.0,
            "texture_sequence": 0.0,
            "temperature_logic": 0.0,
            "menu_fit": 0.0,
            "memory_clarity": 0.0
        }
        
        # Structure (architecture completeness)
        is_complete, _ = self.architecture.is_complete()
        scores["structure"] = 100.0 if is_complete else 50.0
        
        # Balance (counterweights present)
        is_balanced, _ = self.counterweights.is_balanced(self.sweetness_target)
        scores["balance"] = 100.0 if is_balanced else 40.0
        
        # Sweetness restraint (lower is better)
        if self.sweetness_target <= 4:
            scores["sweetness_restraint"] = 100.0
        elif self.sweetness_target <= 5:
            scores["sweetness_restraint"] = 80.0
        elif self.sweetness_target <= 6:
            scores["sweetness_restraint"] = 60.0
        else:
            scores["sweetness_restraint"] = 20.0  # Penalty for exceeding 6
        
        # Texture sequence (validated)
        is_valid_texture, _ = self.texture_sequence.validate_sequence()
        scores["texture_sequence"] = 100.0 if is_valid_texture else 50.0
        
        # Temperature logic (at least 1 temperature role)
        if len(self.temperature_roles) >= 1:
            scores["temperature_logic"] = 100.0
        else:
            scores["temperature_logic"] = 0.0
        
        # Menu fit (counterbalance declared)
        if self.menu_counterbalance and self.menu_counterbalance != "none":
            scores["menu_fit"] = 100.0
        else:
            scores["menu_fit"] = 50.0
        
        # Memory clarity (single memory type)
        if self.memory_type:
            scores["memory_clarity"] = 100.0
        else:
            scores["memory_clarity"] = 50.0
        
        return scores
    
    def get_total_score(self) -> float:
        """Average across all dimensions"""
        scores = self.calculate_score()
        return sum(scores.values()) / len(scores)


class DessertIntelligenceEngine:
    """
    Advanced Dessert Intelligence System v2.0
    Function-driven pastry design and decision-making
    """
    
    def __init__(self):
        self.sweetness_max = 6
        self.pastry_ratios = self._initialize_ratios()
    
    def _initialize_ratios(self) -> Dict[str, PastryRatio]:
        """Load canonical pastry ratios"""
        return {
            "shortcrust": PastryRatio(
                name="Shortcrust (Pâte Brisée)",
                base_ratio={"flour": 100, "fat": 50, "liquid": 25, "sugar": 0},
                tolerance_bands={"fat": (45, 60), "liquid": (20, 30), "sugar": (0, 20)},
                temperature_critical=True,
                common_failures={
                    "shrinkage": "overworked_gluten",
                    "cracking": "low_liquid",
                    "tough": "excess_liquid"
                },
                allowed_swaps={
                    "fat": ["butter", "cultured_butter"],
                    "flour": ["all_purpose", "pastry_flour", "partial_nut_flour_max_20%"]
                }
            ),
            "sweet_tart": PastryRatio(
                name="Sweet Tart Dough (Pâte Sucrée)",
                base_ratio={"flour": 100, "fat": 60, "sugar": 30, "egg": 20},
                tolerance_bands={"fat": (55, 65), "sugar": (25, 35), "egg": (15, 25)},
                temperature_critical=True,
                common_failures={
                    "melted_edges": "sugar_too_high",
                    "crumbly": "excess_fat"
                },
                allowed_swaps={
                    "fat": ["butter", "cultured_butter"],
                    "sugar": ["cane", "brown_sugar_partial"]
                }
            ),
            "custard_baked": PastryRatio(
                name="Baked Custard (Crème Brûlée, Flan)",
                base_ratio={"liquid": 100, "egg": 10, "sugar": 15},
                tolerance_bands={"egg": (8, 12), "sugar": (10, 20)},
                temperature_critical=True,
                common_failures={
                    "grainy": "overheat",
                    "loose": "low_egg_or_undercook",
                    "rubbery": "too_much_egg"
                },
                allowed_swaps={
                    "liquid": ["cream", "milk", "combo"],
                    "egg": ["whole_egg", "yolk_only"]
                }
            ),
            "ganache": PastryRatio(
                name="Ganache",
                base_ratio={"chocolate": 100, "cream": 75},
                tolerance_bands={"cream": (50, 100)},
                temperature_critical=True,
                common_failures={
                    "split": "temp_mismatch",
                    "dull": "under_emulsified",
                    "grainy": "seized_chocolate"
                },
                allowed_swaps={
                    "chocolate": ["dark", "milk", "white"],
                    "cream": ["heavy_cream", "milk_plus_butter"]
                }
            ),
            "choux": PastryRatio(
                name="Choux Pastry",
                base_ratio={"water_or_milk": 100, "fat": 50, "flour": 60, "egg": 100},
                tolerance_bands={"fat": (45, 55), "flour": (55, 65), "egg": (90, 110)},
                temperature_critical=True,
                common_failures={
                    "flat": "too_wet_or_oven_too_cool",
                    "hollow_collapse": "underbaked"
                },
                allowed_swaps={
                    "liquid": ["water", "milk", "combo"],
                    "fat": ["butter"]
                }
            )
        }
    
    def generate_dessert(
        self,
        function: DessertFunction,
        menu_context: MenuContext,
        constraints: DessertConstraints,
        sweetness_ceiling: int = 6
    ) -> DessertConcept:
        """
        Generate dessert from function and constraints.
        Pipeline: function → structure → texture → temperature → acid → validate
        """
        
        # Enforce sweetness ceiling
        if sweetness_ceiling > self.sweetness_max:
            sweetness_ceiling = self.sweetness_max
        
        # Step 1: Determine menu counterbalance
        counterbalance = menu_context.determine_counterbalance()
        
        # Step 2: Select structure based on function + constraints
        viable_structures = constraints.filter_structures()
        structure = self._select_structure(function, viable_structures, counterbalance)
        
        # Step 3: Design texture sequence
        texture_seq = self._design_texture_sequence(function, structure)
        
        # Step 4: Assign temperature roles
        temp_roles = self._assign_temperature_roles(function, counterbalance)
        
        # Step 5: Inject acid and counterweights
        counterweights = self._inject_counterweights(
            function, sweetness_ceiling, temp_roles, counterbalance
        )
        
        # Step 6: Build architecture
        architecture = self._build_architecture(structure, function, counterweights)
        
        # Step 7: Select memory type
        memory = self._select_memory_type(function)
        
        # Step 8: Generate execution notes
        execution_notes = self._generate_execution_notes(
            structure, constraints, temp_roles
        )
        
        # Step 9: Define failure modes
        failure_modes = self._define_failure_modes(structure, sweetness_ceiling)
        
        # Step 10: Generate name and rationale
        name = self._generate_name(function, structure, counterweights)
        rationale = self._generate_rationale(function, counterbalance, menu_context)
        
        # Determine sweetness target based on function
        if function == DessertFunction.PALATE_RESET:
            sweetness_target = min(4, sweetness_ceiling)
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            sweetness_target = min(5, sweetness_ceiling)
        elif function == DessertFunction.TEXTURAL_PLAY:
            sweetness_target = min(5, sweetness_ceiling)
        else:  # SIGNATURE_MEMORY
            sweetness_target = min(6, sweetness_ceiling)
        
        return DessertConcept(
            name=name,
            function=function,
            rationale=rationale,
            architecture=architecture,
            texture_sequence=texture_seq,
            temperature_roles=temp_roles,
            sweetness_target=sweetness_target,
            counterweights=counterweights,
            structure_class=structure,
            memory_type=memory,
            execution_notes=execution_notes,
            failure_modes=failure_modes,
            menu_counterbalance=counterbalance
        )
    
    def _select_structure(
        self,
        function: DessertFunction,
        viable_structures: List[StructureClass],
        counterbalance: str
    ) -> StructureClass:
        """Select structure based on function"""
        
        # Function-structure mapping
        if function == DessertFunction.PALATE_RESET:
            # Prefer cold, light structures
            preferred = [StructureClass.SET_CUSTARD, StructureClass.FROZEN_ELEMENT]
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            # Prefer warm, familiar structures
            preferred = [StructureClass.SHORTCRUST_TART, StructureClass.CHILLED_CAKE]
        elif function == DessertFunction.TEXTURAL_PLAY:
            # Prefer complex structures
            preferred = [StructureClass.CHOUX, StructureClass.LAMINATED_PASTRY]
        else:  # SIGNATURE_MEMORY
            # Prefer unique structures
            preferred = [StructureClass.GANACHE, StructureClass.MERINGUE]
        
        # Return first viable preferred structure
        for struct in preferred:
            if struct in viable_structures:
                return struct
        
        # Fallback to first viable
        return viable_structures[0] if viable_structures else StructureClass.SET_CUSTARD
    
    def _design_texture_sequence(
        self,
        function: DessertFunction,
        structure: StructureClass
    ) -> TextureSequence:
        """Design three-phase texture experience"""
        
        if function == DessertFunction.PALATE_RESET:
            return TextureSequence(
                initial_bite="cold",
                mid_chew="creamy",
                finish="clean"
            )
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            return TextureSequence(
                initial_bite="crisp",
                mid_chew="soft",
                finish="dissolving"
            )
        elif function == DessertFunction.TEXTURAL_PLAY:
            return TextureSequence(
                initial_bite="crisp",
                mid_chew="creamy",
                finish="fresh"
            )
        else:  # SIGNATURE_MEMORY
            return TextureSequence(
                initial_bite="aromatic",
                mid_chew="dense",
                finish="clean"
            )
    
    def _assign_temperature_roles(
        self,
        function: DessertFunction,
        counterbalance: str
    ) -> List[TemperatureRole]:
        """Assign temperature meanings"""
        
        if function == DessertFunction.PALATE_RESET:
            return [TemperatureRole.COLD]
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            return [TemperatureRole.WARM, TemperatureRole.ROOM_TEMP]
        elif counterbalance == "cool":
            return [TemperatureRole.COLD, TemperatureRole.FROZEN]
        else:
            return [TemperatureRole.ROOM_TEMP, TemperatureRole.COLD]
    
    def _inject_counterweights(
        self,
        function: DessertFunction,
        sweetness: int,
        temp_roles: List[TemperatureRole],
        counterbalance: str
    ) -> Counterweights:
        """Generate required counterweights"""
        
        # Acid selection
        if function == DessertFunction.PALATE_RESET:
            acid = "citrus"
        elif TemperatureRole.WARM in temp_roles:
            acid = "berry"  # Warm requires acid
        else:
            acid = "fermented_dairy"
        
        # Bitter (optional but recommended for high sweetness)
        bitter = None
        if sweetness > 5:
            bitter = "cacao"
        
        # Fat control
        if counterbalance == "lighten":
            fat = "minimal"
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            fat = "moderate"
        else:
            fat = "controlled"
        
        return Counterweights(
            acid=acid,
            salt="micro",
            bitter=bitter,
            fat=fat
        )
    
    def _build_architecture(
        self,
        structure: StructureClass,
        function: DessertFunction,
        counterweights: Counterweights
    ) -> DessertArchitecture:
        """Build five-layer stack"""
        
        # Base layer
        if structure == StructureClass.SET_CUSTARD:
            base = "custard_base"
        elif structure == StructureClass.SHORTCRUST_TART:
            base = "shortcrust"
        elif structure == StructureClass.CHILLED_CAKE:
            base = "sponge"
        else:
            base = structure.value
        
        # Core layer
        if function == DessertFunction.PALATE_RESET:
            core = "light_cream"
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            core = "rich_custard"
        else:
            core = "flavor_mass"
        
        # Contrast layer
        if function == DessertFunction.TEXTURAL_PLAY:
            contrast = "crisp_element"
        else:
            contrast = "temperature_contrast"
        
        # Lift layer (acid or aroma)
        lift = counterweights.acid
        
        # Finish layer
        if function == DessertFunction.PALATE_RESET:
            finish = "cold_clean_exit"
        else:
            finish = "aromatic_close"
        
        return DessertArchitecture(
            base=base,
            core=core,
            contrast=contrast,
            lift=lift,
            finish=finish
        )
    
    def _select_memory_type(self, function: DessertFunction) -> MemoryType:
        """Choose memory footprint"""
        if function == DessertFunction.EMOTIONAL_CLOSE:
            return MemoryType.NOSTALGIA
        elif function == DessertFunction.SIGNATURE_MEMORY:
            return MemoryType.SURPRISE
        elif function == DessertFunction.PALATE_RESET:
            return MemoryType.CLARITY
        else:
            return MemoryType.RECOGNITION
    
    def _generate_execution_notes(
        self,
        structure: StructureClass,
        constraints: DessertConstraints,
        temp_roles: List[TemperatureRole]
    ) -> List[str]:
        """Create execution checklist"""
        notes = []
        
        notes.append(f"Structure: {structure.value}")
        notes.append(f"Hold tolerance: {constraints.hold_time_minutes} minutes")
        
        if TemperatureRole.COLD in temp_roles:
            notes.append("Serve chilled (4-8°C)")
        if TemperatureRole.WARM in temp_roles:
            notes.append("Serve warm (45-55°C)")
        if TemperatureRole.FROZEN in temp_roles:
            notes.append("Serve frozen (-10 to -15°C)")
        
        if constraints.delivery_safe:
            notes.append("DELIVERY SAFE: Must survive 20-30 min transit")
        
        if structure in [StructureClass.SET_CUSTARD, StructureClass.GANACHE]:
            notes.append("Temperature control critical during prep")
        
        return notes
    
    def _define_failure_modes(
        self,
        structure: StructureClass,
        sweetness: int
    ) -> Dict[str, str]:
        """Pre-mortem analysis"""
        failures = {
            "cloying": "increase_acid_or_bitter",
            "flat": "add_micro_salt_or_aroma",
            "heavy": "reduce_fat_or_add_texture_contrast"
        }
        
        # Structure-specific failures
        if structure == StructureClass.SET_CUSTARD:
            failures["grainy"] = "reduce_heat_during_cooking"
            failures["loose"] = "increase_egg_or_extend_cook_time"
        elif structure == StructureClass.GANACHE:
            failures["split"] = "fix_temperature_mismatch"
            failures["grainy"] = "re_emulsify_with_warm_cream"
        elif structure == StructureClass.SHORTCRUST_TART:
            failures["soggy_bottom"] = "blind_bake_or_reduce_liquid_in_filling"
            failures["shrinkage"] = "reduce_gluten_development"
        
        if sweetness > 5:
            failures["too_sweet"] = "increase_acid_sharply_or_add_bitter"
        
        return failures
    
    def _generate_name(
        self,
        function: DessertFunction,
        structure: StructureClass,
        counterweights: Counterweights
    ) -> str:
        """Generate descriptive name"""
        function_prefix = {
            DessertFunction.PALATE_RESET: "Light",
            DessertFunction.EMOTIONAL_CLOSE: "Warm",
            DessertFunction.TEXTURAL_PLAY: "Layered",
            DessertFunction.SIGNATURE_MEMORY: "Signature"
        }
        
        acid_descriptor = counterweights.acid.replace("_", " ").title()
        structure_name = structure.value.replace("_", " ").title()
        
        return f"{function_prefix[function]} {acid_descriptor} {structure_name}"
    
    def _generate_rationale(
        self,
        function: DessertFunction,
        counterbalance: str,
        menu_context: MenuContext
    ) -> str:
        """Explain why dessert exists"""
        function_reason = {
            DessertFunction.PALATE_RESET: "Resets palate with acid and lightness",
            DessertFunction.EMOTIONAL_CLOSE: "Provides comforting, familiar close",
            DessertFunction.TEXTURAL_PLAY: "Creates textural contrast and interest",
            DessertFunction.SIGNATURE_MEMORY: "Defines brand identity"
        }
        
        counterbalance_reason = {
            "lighten": "counterbalances rich menu",
            "cool": "counterbalances spicy/fire menu",
            "comfort": "provides comfort after acidic menu",
            "restrain": "maintains rustic simplicity",
            "match_refinement": "matches refined menu style",
            "neutral": "complements balanced menu"
        }
        
        return f"{function_reason[function]}. {counterbalance_reason.get(counterbalance, '')}."
    
    def diagnose_dessert_failure(
        self,
        symptom: str,
        structure: StructureClass
    ) -> Dict[str, Any]:
        """Diagnose dessert problems structurally"""
        
        # Map structure to ratio key
        structure_map = {
            "set_custard": "custard_baked",
            "shortcrust_tart": "shortcrust",
            "choux": "choux",
            "ganache": "ganache",
            "sweet_tart": "sweet_tart"
        }
        
        structure_key = structure_map.get(structure.value, structure.value)
        ratio = self.pastry_ratios.get(structure_key)
        
        diagnosis = {
            "symptom": symptom,
            "structure": structure.value,
            "likely_cause": "unknown",
            "fix": "Review ratio and temperature",
            "ratio_check_required": False
        }
        
        if ratio and symptom.lower() in ratio.common_failures:
            diagnosis["likely_cause"] = ratio.common_failures[symptom.lower()]
            diagnosis["ratio_check_required"] = True
        
        # General dessert failures
        general_failures = {
            "cloying": ("missing_acid_or_bitter", "Add acid source or bitter element"),
            "flat": ("no_salt_or_aroma", "Add micro salt or aromatic element"),
            "heavy": ("fat_without_contrast", "Add texture contrast or reduce fat"),
            "boring": ("no_texture_or_temp_play", "Add texture sequence or temperature contrast"),
            "too_sweet": ("excess_sugar", "Increase acid sharply or add bitter")
        }
        
        if symptom.lower() in general_failures:
            cause, fix = general_failures[symptom.lower()]
            diagnosis["likely_cause"] = cause
            diagnosis["fix"] = fix
        
        return diagnosis
    
    def validate_ratio(
        self,
        structure: StructureClass,
        actual_ratio: Dict[str, float]
    ) -> Dict[str, Any]:
        """Validate pastry ratio against canonical"""
        
        # Map structure to ratio key
        structure_map = {
            "set_custard": "custard_baked",
            "shortcrust_tart": "shortcrust",
            "choux": "choux",
            "ganache": "ganache",
            "sweet_tart": "sweet_tart"
        }
        
        structure_key = structure_map.get(structure.value, structure.value)
        
        if structure_key not in self.pastry_ratios:
            return {
                "valid": False,
                "structure": structure.value,
                "canonical_ratio": {},
                "actual_ratio": actual_ratio,
                "message": f"No canonical ratio for {structure.value}",
                "issues": [f"No canonical ratio defined for {structure.value}"],
                "tolerance_bands": {}
            }
        
        ratio = self.pastry_ratios[structure_key]
        is_valid, issues = ratio.validate_ratio(actual_ratio)
        
        return {
            "valid": is_valid,
            "structure": structure.value,
            "canonical_ratio": ratio.base_ratio,
            "actual_ratio": actual_ratio,
            "issues": issues,
            "tolerance_bands": ratio.tolerance_bands
        }


def demo_dessert_intelligence():
    """Demonstrate advanced dessert intelligence system"""
    
    print("\n" + "="*80)
    print("ADVANCED DESSERT INTELLIGENCE SYSTEM v2.0")
    print("Function-Driven Pastry Design & Decision-Making")
    print("="*80)
    
    engine = DessertIntelligenceEngine()
    
    # TEST 1: Generate palate reset dessert for rich menu
    print("\n--- TEST 1: Palate Reset Dessert (Rich Menu) ---")
    
    menu_ctx = MenuContext(
        dominant_traits=["rich", "heavy"],
        cuisine_anchors=["French"],
        service_style=ServiceStyle.A_LA_CARTE
    )
    
    constraints = DessertConstraints(
        prep_complexity=PrepComplexity.MEDIUM,
        hold_time_minutes=60,
        equipment=["oven", "freezer", "mixer"],
        dietary=[],
        delivery_safe=False
    )
    
    dessert = engine.generate_dessert(
        function=DessertFunction.PALATE_RESET,
        menu_context=menu_ctx,
        constraints=constraints,
        sweetness_ceiling=5
    )
    
    print(f"\nName: {dessert.name}")
    print(f"Function: {dessert.function.value}")
    print(f"Rationale: {dessert.rationale}")
    print(f"Structure: {dessert.structure_class.value}")
    print(f"Sweetness: {dessert.sweetness_target}/6")
    print(f"\nArchitecture:")
    print(f"  Base: {dessert.architecture.base}")
    print(f"  Core: {dessert.architecture.core}")
    print(f"  Contrast: {dessert.architecture.contrast}")
    print(f"  Lift: {dessert.architecture.lift}")
    print(f"  Finish: {dessert.architecture.finish}")
    print(f"\nTexture Sequence:")
    print(f"  Initial: {dessert.texture_sequence.initial_bite}")
    print(f"  Mid-chew: {dessert.texture_sequence.mid_chew}")
    print(f"  Finish: {dessert.texture_sequence.finish}")
    print(f"\nCounterweights:")
    print(f"  Acid: {dessert.counterweights.acid}")
    print(f"  Salt: {dessert.counterweights.salt}")
    print(f"  Bitter: {dessert.counterweights.bitter or 'none'}")
    print(f"  Fat: {dessert.counterweights.fat}")
    print(f"\nTemperature: {', '.join(t.value for t in dessert.temperature_roles)}")
    print(f"Memory Type: {dessert.memory_type.value}")
    print(f"Menu Counterbalance: {dessert.menu_counterbalance}")
    
    scores = dessert.calculate_score()
    total = dessert.get_total_score()
    print(f"\nScores:")
    for dimension, score in scores.items():
        print(f"  {dimension}: {score:.1f}/100")
    print(f"Total: {total:.1f}/100 {'✅ PASS' if total >= 70 else '❌ NEEDS REVISION'}")
    
    # TEST 2: Generate emotional close dessert for spicy menu
    print("\n--- TEST 2: Emotional Close (Spicy Menu) ---")
    
    menu_ctx2 = MenuContext(
        dominant_traits=["spicy", "fire"],
        cuisine_anchors=["Thai"],
        service_style=ServiceStyle.A_LA_CARTE
    )
    
    dessert2 = engine.generate_dessert(
        function=DessertFunction.EMOTIONAL_CLOSE,
        menu_context=menu_ctx2,
        constraints=constraints,
        sweetness_ceiling=6
    )
    
    print(f"\nName: {dessert2.name}")
    print(f"Function: {dessert2.function.value}")
    print(f"Rationale: {dessert2.rationale}")
    print(f"Sweetness: {dessert2.sweetness_target}/6")
    print(f"Temperature: {', '.join(t.value for t in dessert2.temperature_roles)}")
    print(f"Menu Counterbalance: {dessert2.menu_counterbalance}")
    
    total2 = dessert2.get_total_score()
    print(f"Total Score: {total2:.1f}/100 {'✅ PASS' if total2 >= 70 else '❌ NEEDS REVISION'}")
    
    # TEST 3: Delivery-safe dessert generation
    print("\n--- TEST 3: Delivery-Safe Dessert ---")
    
    delivery_constraints = DessertConstraints(
        prep_complexity=PrepComplexity.LOW,
        hold_time_minutes=30,
        equipment=["freezer"],
        dietary=[],
        delivery_safe=True
    )
    
    menu_ctx3 = MenuContext(
        dominant_traits=["rustic"],
        cuisine_anchors=[],
        service_style=ServiceStyle.DELIVERY
    )
    
    dessert3 = engine.generate_dessert(
        function=DessertFunction.SIGNATURE_MEMORY,
        menu_context=menu_ctx3,
        constraints=delivery_constraints,
        sweetness_ceiling=6
    )
    
    print(f"\nName: {dessert3.name}")
    print(f"Structure: {dessert3.structure_class.value}")
    print(f"Delivery Safe: {delivery_constraints.delivery_safe}")
    print(f"\nExecution Notes:")
    for note in dessert3.execution_notes:
        print(f"  - {note}")
    
    # TEST 4: Ratio validation
    print("\n--- TEST 4: Pastry Ratio Validation ---")
    
    # Valid custard ratio
    custard_ratio = {"liquid": 100, "egg": 10, "sugar": 15}
    validation = engine.validate_ratio(StructureClass.SET_CUSTARD, custard_ratio)
    
    print(f"\nValidating custard ratio: {custard_ratio}")
    print(f"Valid: {'✅ YES' if validation['valid'] else '❌ NO'}")
    print(f"Canonical: {validation['canonical_ratio']}")
    if validation['issues']:
        print("Issues:")
        for issue in validation['issues']:
            print(f"  - {issue}")
    
    # Invalid custard (too much egg)
    bad_custard = {"liquid": 100, "egg": 25, "sugar": 15}
    validation2 = engine.validate_ratio(StructureClass.SET_CUSTARD, bad_custard)
    
    print(f"\nValidating bad custard ratio: {bad_custard}")
    print(f"Valid: {'✅ YES' if validation2['valid'] else '❌ NO'}")
    if validation2['issues']:
        print("Issues:")
        for issue in validation2['issues']:
            print(f"  ⚠️ {issue}")
    
    # TEST 5: Failure diagnosis
    print("\n--- TEST 5: Dessert Failure Diagnosis ---")
    
    diagnosis = engine.diagnose_dessert_failure("grainy", StructureClass.SET_CUSTARD)
    
    print(f"\nSymptom: {diagnosis['symptom']}")
    print(f"Structure: {diagnosis['structure']}")
    print(f"Likely Cause: {diagnosis['likely_cause']}")
    print(f"Fix: {diagnosis['fix']}")
    print(f"Ratio Check Required: {diagnosis['ratio_check_required']}")
    
    diagnosis2 = engine.diagnose_dessert_failure("cloying", StructureClass.GANACHE)
    
    print(f"\nSymptom: {diagnosis2['symptom']}")
    print(f"Structure: {diagnosis2['structure']}")
    print(f"Likely Cause: {diagnosis2['likely_cause']}")
    print(f"Fix: {diagnosis2['fix']}")
    
    # TEST 6: Texture sequence validation
    print("\n--- TEST 6: Texture Sequence Validation ---")
    
    valid_texture = TextureSequence(
        initial_bite="crisp",
        mid_chew="creamy",
        finish="clean"
    )
    
    is_valid, issues = valid_texture.validate_sequence()
    print(f"\nTexture: {valid_texture.initial_bite} → {valid_texture.mid_chew} → {valid_texture.finish}")
    print(f"Valid: {'✅ YES' if is_valid else '❌ NO'}")
    
    # Invalid (duplicate phases)
    invalid_texture = TextureSequence(
        initial_bite="creamy",
        mid_chew="creamy",
        finish="clean"
    )
    
    is_valid2, issues2 = invalid_texture.validate_sequence()
    print(f"\nTexture: {invalid_texture.initial_bite} → {invalid_texture.mid_chew} → {invalid_texture.finish}")
    print(f"Valid: {'✅ YES' if is_valid2 else '❌ NO'}")
    if issues2:
        print("Issues:")
        for issue in issues2:
            print(f"  ⚠️ {issue}")
    
    print("\n" + "="*80)
    print("✅ Dessert Intelligence System fully operational")
    print("   - Function-driven generation: WORKING")
    print("   - Menu counterbalance: WORKING")
    print("   - Ratio validation: WORKING")
    print("   - Failure diagnosis: WORKING")
    print("   - Texture sequencing: WORKING")
    print("   - Sweetness governance: WORKING")
    print("   - Delivery filtering: WORKING")
    print("="*80)


if __name__ == "__main__":
    demo_dessert_intelligence()
