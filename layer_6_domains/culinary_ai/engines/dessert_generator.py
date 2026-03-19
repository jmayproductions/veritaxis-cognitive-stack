"""
YES_CHEF Dessert Generator
Function-driven pastry design engine
Desserts are designed, not brainstormed
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import json


class DessertFunction(Enum):
    """Core dessert functions - what job does it perform?"""
    PALATE_RESET = "palate_reset"  # Acid-forward, light, cold, restrained
    EMOTIONAL_CLOSE = "emotional_close"  # Warm, familiar, nostalgic
    TEXTURAL_PLAY = "textural_play"  # Multi-texture, temperature contrast
    SIGNATURE_MEMORY = "signature_memory"  # Brand-defining, unique, repeatable


class StructureClass(Enum):
    """Ratio-based structure classes"""
    CUSTARD = "custard"  # Eggs + liquid + heat
    PASTRY = "pastry"  # Flour + fat + liquid
    MOUSSE = "mousse"  # Foam + fat + stabilizer
    FROZEN = "frozen"  # Base + air + cold
    BAR = "bar"  # Press + cut + hold
    SPONGE = "sponge"  # Eggs + flour + air


class TexturePhase(Enum):
    """Texture phases in eating sequence"""
    INITIAL_BITE = "initial_bite"  # Wake the palate
    MID_CHEW = "mid_chew"  # Comfort
    FINISH = "finish"  # Clean exit


class TemperatureRole(Enum):
    """Temperature roles in dessert"""
    COLD = "cold"  # Sharp, clean
    FROZEN = "frozen"  # Intense, focused
    ROOM_TEMP = "room_temp"  # Neutral, carrier
    WARM = "warm"  # Comfort, aroma release


@dataclass
class DessertConstraints:
    """Constraints for dessert generation"""
    delivery_safe: bool = False
    hold_time_minutes: Optional[int] = None
    equipment_limitations: List[str] = field(default_factory=list)
    dietary_restrictions: List[str] = field(default_factory=list)
    cost_ceiling: Optional[str] = None  # "low", "medium", "high"
    skill_ceiling: Optional[str] = None  # "basic", "intermediate", "advanced"


@dataclass
class MenuContext:
    """Context about the menu this dessert serves"""
    dominant_flavors: List[str] = field(default_factory=list)
    weight_profile: str = "moderate"  # "light", "moderate", "heavy"
    acid_level: int = 5  # 0-10
    fat_level: int = 5  # 0-10
    heat_level: int = 0  # 0-10
    cuisine_anchor: Optional[str] = None


@dataclass
class DessertArchitecture:
    """The structural blueprint of a dessert"""
    base: str  # Foundation structure
    core: str  # Main component
    contrast: str  # Textural/flavor opposition
    lift: str  # Brightness/lightness element
    finish: str  # Exit behavior
    
    def to_dict(self) -> Dict[str, str]:
        return {
            'base': self.base,
            'core': self.core,
            'contrast': self.contrast,
            'lift': self.lift,
            'finish': self.finish
        }


@dataclass
class FlavorLogic:
    """Flavor architecture without specific ingredients"""
    sweetness_target: int  # 0-10 (capped at 6 typically)
    acid_source_class: str  # "citrus", "fermentation", "fruit"
    bitter_allowance: bool
    fat_role: str  # "carrier", "buffer", "richness"
    aroma_priority: str  # "vanilla", "citrus", "spice", "coffee"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'sweetness_target': self.sweetness_target,
            'acid_source_class': self.acid_source_class,
            'bitter_allowance': self.bitter_allowance,
            'fat_role': self.fat_role,
            'aroma_priority': self.aroma_priority
        }


@dataclass
class DessertConcept:
    """Complete dessert concept (pre-recipe)"""
    name: str
    function: DessertFunction
    why_exists: str
    architecture: DessertArchitecture
    flavor_logic: FlavorLogic
    texture_sequence: Dict[TexturePhase, str]
    temperature_plan: List[TemperatureRole]
    execution_notes: Dict[str, str]
    failure_modes: Dict[str, str]
    score: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'function': self.function.value,
            'why_exists': self.why_exists,
            'architecture': self.architecture.to_dict(),
            'flavor_logic': self.flavor_logic.to_dict(),
            'texture_sequence': {phase.value: texture for phase, texture in self.texture_sequence.items()},
            'temperature_plan': [temp.value for temp in self.temperature_plan],
            'execution_notes': self.execution_notes,
            'failure_modes': self.failure_modes,
            'score': self.score
        }


class DessertGenerator:
    """
    Function-driven dessert design engine.
    Generates desserts from intent, not ingredients.
    """
    
    # Structure class definitions with ratio logic
    STRUCTURE_CLASSES = {
        StructureClass.CUSTARD: {
            'ratio': 'eggs + liquid + heat',
            'functions': [DessertFunction.PALATE_RESET, DessertFunction.EMOTIONAL_CLOSE],
            'textures': ['creamy', 'smooth', 'set'],
            'temperature_compatible': [TemperatureRole.COLD, TemperatureRole.WARM]
        },
        StructureClass.PASTRY: {
            'ratio': 'flour + fat + liquid',
            'functions': [DessertFunction.EMOTIONAL_CLOSE, DessertFunction.TEXTURAL_PLAY],
            'textures': ['crisp', 'flaky', 'tender'],
            'temperature_compatible': [TemperatureRole.ROOM_TEMP, TemperatureRole.WARM]
        },
        StructureClass.MOUSSE: {
            'ratio': 'foam + fat + stabilizer',
            'functions': [DessertFunction.PALATE_RESET, DessertFunction.TEXTURAL_PLAY],
            'textures': ['airy', 'light', 'creamy'],
            'temperature_compatible': [TemperatureRole.COLD]
        },
        StructureClass.FROZEN: {
            'ratio': 'base + air + cold',
            'functions': [DessertFunction.PALATE_RESET, DessertFunction.SIGNATURE_MEMORY],
            'textures': ['smooth', 'crystalline', 'dense'],
            'temperature_compatible': [TemperatureRole.FROZEN]
        },
        StructureClass.BAR: {
            'ratio': 'press + cut + hold',
            'functions': [DessertFunction.EMOTIONAL_CLOSE, DessertFunction.TEXTURAL_PLAY],
            'textures': ['dense', 'chewy', 'crisp'],
            'temperature_compatible': [TemperatureRole.ROOM_TEMP, TemperatureRole.COLD]
        },
        StructureClass.SPONGE: {
            'ratio': 'eggs + flour + air',
            'functions': [DessertFunction.EMOTIONAL_CLOSE, DessertFunction.TEXTURAL_PLAY],
            'textures': ['light', 'tender', 'absorbent'],
            'temperature_compatible': [TemperatureRole.ROOM_TEMP, TemperatureRole.WARM]
        }
    }
    
    # Acid sources by class
    ACID_SOURCES = {
        'citrus': ['lemon', 'lime', 'orange', 'grapefruit', 'yuzu'],
        'fermentation': ['yogurt', 'buttermilk', 'crème fraîche'],
        'fruit': ['berry', 'passion fruit', 'rhubarb', 'apple', 'stone fruit']
    }
    
    def __init__(self):
        self.generation_log: List[Dict[str, Any]] = []
    
    def generate(self, 
                function: DessertFunction,
                menu_context: Optional[MenuContext] = None,
                constraints: Optional[DessertConstraints] = None,
                sweetness_ceiling: int = 6) -> DessertConcept:
        """
        Generate a complete dessert concept from function and constraints.
        This is the main entry point.
        """
        
        # Apply defaults
        if menu_context is None:
            menu_context = MenuContext()
        if constraints is None:
            constraints = DessertConstraints()
        
        print(f"\n{'='*70}")
        print(f"GENERATING DESSERT: {function.value}".center(70))
        print(f"{'='*70}\n")
        
        # STEP 1: Lock dessert function
        print(f"1. Function: {function.value}")
        
        # STEP 2: Enforce sweetness ceiling
        sweetness_target = min(sweetness_ceiling, 6)
        print(f"2. Sweetness ceiling: {sweetness_target}/10")
        
        # STEP 3: Select structure class
        structure = self._select_structure(function, constraints)
        print(f"3. Structure: {structure.value}")
        
        # STEP 4: Assign texture sequence
        texture_sequence = self._design_texture_sequence(function, structure)
        print(f"4. Texture sequence: {[t for t in texture_sequence.values()]}")
        
        # STEP 5: Assign temperature role
        temperature_plan = self._design_temperature_plan(function, structure, menu_context)
        print(f"5. Temperature plan: {[t.value for t in temperature_plan]}")
        
        # STEP 6: Inject acid + counterweights
        flavor_logic = self._design_flavor_logic(
            sweetness_target, 
            menu_context, 
            temperature_plan
        )
        print(f"6. Acid source: {flavor_logic.acid_source_class}")
        
        # STEP 7: Build architecture
        architecture = self._build_architecture(structure, texture_sequence, flavor_logic)
        print(f"7. Architecture: {architecture.base} → {architecture.core} → {architecture.contrast}")
        
        # STEP 8: Menu counterbalance check
        why_exists = self._generate_purpose(function, menu_context)
        print(f"8. Purpose: {why_exists}")
        
        # STEP 9: Execution notes
        execution_notes = self._generate_execution_notes(structure, constraints, temperature_plan)
        
        # STEP 10: Failure modes (pre-mortem)
        failure_modes = self._generate_failure_modes(sweetness_target, flavor_logic)
        
        # Create concept
        concept = DessertConcept(
            name=self._generate_name(function, structure, flavor_logic),
            function=function,
            why_exists=why_exists,
            architecture=architecture,
            flavor_logic=flavor_logic,
            texture_sequence=texture_sequence,
            temperature_plan=temperature_plan,
            execution_notes=execution_notes,
            failure_modes=failure_modes
        )
        
        # STEP 11: Score
        concept.score = self._score_dessert(concept, menu_context)
        print(f"\n{'='*70}")
        print(f"DESSERT SCORE: {concept.score}/100".center(70))
        print(f"{'='*70}\n")
        
        if concept.score < 70:
            print("⚠️  Score below 70 - revision recommended")
        else:
            print("✓ Dessert concept validated")
        
        # Log generation
        self.generation_log.append({
            'function': function.value,
            'score': concept.score,
            'name': concept.name
        })
        
        return concept
    
    def _select_structure(self, function: DessertFunction, 
                         constraints: DessertConstraints) -> StructureClass:
        """Select appropriate structure class"""
        
        # Filter by function compatibility
        compatible_structures = [
            struct for struct, info in self.STRUCTURE_CLASSES.items()
            if function in info['functions']
        ]
        
        # Filter by constraints
        if constraints.delivery_safe:
            # Exclude delicate structures
            compatible_structures = [
                s for s in compatible_structures 
                if s not in [StructureClass.MOUSSE, StructureClass.SPONGE]
            ]
        
        if constraints.skill_ceiling == "basic":
            # Exclude complex structures
            compatible_structures = [
                s for s in compatible_structures 
                if s in [StructureClass.BAR, StructureClass.FROZEN]
            ]
        
        # Default selection logic
        if not compatible_structures:
            return StructureClass.CUSTARD
        
        # Prefer first compatible
        return compatible_structures[0]
    
    def _design_texture_sequence(self, function: DessertFunction, 
                                 structure: StructureClass) -> Dict[TexturePhase, str]:
        """Design texture sequence for eating experience"""
        
        base_textures = self.STRUCTURE_CLASSES[structure]['textures']
        
        # Function-specific sequencing
        if function == DessertFunction.PALATE_RESET:
            return {
                TexturePhase.INITIAL_BITE: 'crisp',
                TexturePhase.MID_CHEW: 'creamy',
                TexturePhase.FINISH: 'clean_dissolve'
            }
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            return {
                TexturePhase.INITIAL_BITE: 'tender',
                TexturePhase.MID_CHEW: 'rich',
                TexturePhase.FINISH: 'lingering'
            }
        elif function == DessertFunction.TEXTURAL_PLAY:
            return {
                TexturePhase.INITIAL_BITE: 'crisp',
                TexturePhase.MID_CHEW: 'creamy_then_crunchy',
                TexturePhase.FINISH: 'textured'
            }
        else:  # SIGNATURE_MEMORY
            return {
                TexturePhase.INITIAL_BITE: base_textures[0],
                TexturePhase.MID_CHEW: 'distinctive',
                TexturePhase.FINISH: 'memorable'
            }
    
    def _design_temperature_plan(self, function: DessertFunction,
                                structure: StructureClass,
                                menu_context: MenuContext) -> List[TemperatureRole]:
        """Design temperature roles"""
        
        compatible_temps = self.STRUCTURE_CLASSES[structure]['temperature_compatible']
        
        # Function-driven temperature
        if function == DessertFunction.PALATE_RESET:
            return [TemperatureRole.COLD]
        
        # Menu counterbalance
        if menu_context.weight_profile == "heavy":
            return [TemperatureRole.COLD]
        elif menu_context.heat_level > 6:
            return [TemperatureRole.COLD, TemperatureRole.FROZEN]
        
        # Default from structure
        return [compatible_temps[0]]
    
    def _design_flavor_logic(self, sweetness_target: int,
                            menu_context: MenuContext,
                            temperature_plan: List[TemperatureRole]) -> FlavorLogic:
        """Design flavor architecture"""
        
        # Select acid source based on menu
        if menu_context.acid_level < 4:
            # Menu needs more acid
            acid_source = 'citrus'
        elif menu_context.weight_profile == "heavy":
            acid_source = 'citrus'
        else:
            acid_source = 'fruit'
        
        # Fat role based on temperature
        if TemperatureRole.FROZEN in temperature_plan:
            fat_role = 'richness'
        elif TemperatureRole.WARM in temperature_plan:
            fat_role = 'carrier'
        else:
            fat_role = 'buffer'
        
        # Bitter allowance
        bitter_allowed = sweetness_target > 5 or menu_context.weight_profile == "heavy"
        
        return FlavorLogic(
            sweetness_target=sweetness_target,
            acid_source_class=acid_source,
            bitter_allowance=bitter_allowed,
            fat_role=fat_role,
            aroma_priority='citrus' if acid_source == 'citrus' else 'vanilla'
        )
    
    def _build_architecture(self, structure: StructureClass,
                           texture_sequence: Dict[TexturePhase, str],
                           flavor_logic: FlavorLogic) -> DessertArchitecture:
        """Build dessert architecture"""
        
        # Structure-based components
        if structure == StructureClass.CUSTARD:
            base = 'set_custard_base'
            core = 'creamy_custard'
            contrast = 'crisp_element'
        elif structure == StructureClass.FROZEN:
            base = 'frozen_base'
            core = 'smooth_ice'
            contrast = 'textured_inclusion'
        elif structure == StructureClass.BAR:
            base = 'pressed_base'
            core = 'dense_filling'
            contrast = 'crisp_top'
        elif structure == StructureClass.MOUSSE:
            base = 'light_base'
            core = 'airy_mousse'
            contrast = 'dense_element'
        else:  # PASTRY, SPONGE
            base = 'tender_base'
            core = 'soft_center'
            contrast = 'crisp_layer'
        
        # Acid-based lift
        lift = f"{flavor_logic.acid_source_class}_brightness"
        
        # Temperature-based finish
        finish = 'clean_exit'
        
        return DessertArchitecture(
            base=base,
            core=core,
            contrast=contrast,
            lift=lift,
            finish=finish
        )
    
    def _generate_purpose(self, function: DessertFunction,
                         menu_context: MenuContext) -> str:
        """Generate why this dessert exists"""
        
        if function == DessertFunction.PALATE_RESET:
            if menu_context.weight_profile == "heavy":
                return "Resets palate after rich menu with acid and cold temperature"
            elif menu_context.heat_level > 6:
                return "Cools and cleanses after spicy menu"
            else:
                return "Provides bright, clean finish to the meal"
        
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            return "Delivers comfort and familiarity to close the experience"
        
        elif function == DessertFunction.TEXTURAL_PLAY:
            return "Creates memorable textural experience through contrast"
        
        else:  # SIGNATURE_MEMORY
            return "Defines brand identity through unique, repeatable dessert"
    
    def _generate_execution_notes(self, structure: StructureClass,
                                  constraints: DessertConstraints,
                                  temperature_plan: List[TemperatureRole]) -> Dict[str, str]:
        """Generate execution notes"""
        
        notes = {}
        
        # Hold tolerance
        if constraints.hold_time_minutes:
            notes['hold_tolerance'] = f"{constraints.hold_time_minutes} minutes maximum"
        else:
            notes['hold_tolerance'] = 'Serve immediately for best results'
        
        # Temperature sensitivity
        if TemperatureRole.FROZEN in temperature_plan:
            notes['temperature_critical'] = 'Must maintain frozen state until service'
        elif TemperatureRole.WARM in temperature_plan:
            notes['temperature_critical'] = 'Serve warm, not hot'
        
        # Plating risk
        if constraints.delivery_safe:
            notes['plating_risk'] = 'Designed for travel - minimal assembly'
        else:
            notes['plating_risk'] = 'Plate just before service'
        
        # Service timing
        notes['service_timing'] = 'Allow 2-3 minutes after main course'
        
        return notes
    
    def _generate_failure_modes(self, sweetness_target: int,
                                flavor_logic: FlavorLogic) -> Dict[str, str]:
        """Generate pre-mortem failure modes"""
        
        return {
            'if_cloying': f"Increase {flavor_logic.acid_source_class} acid or add bitter element",
            'if_flat': 'Check acid presence and temperature',
            'if_heavy': 'Reduce fat or add textural contrast',
            'if_one_note': 'Verify texture sequence and temperature contrast'
        }
    
    def _score_dessert(self, concept: DessertConcept,
                      menu_context: MenuContext) -> int:
        """Score dessert concept 0-100"""
        
        score = 0
        
        # Function clarity (15 points)
        score += 15
        
        # Sweetness governance (15 points)
        if concept.flavor_logic.sweetness_target <= 6:
            score += 15
        elif concept.flavor_logic.sweetness_target <= 7:
            score += 10
        else:
            score += 5
        
        # Acid presence (15 points)
        if concept.flavor_logic.acid_source_class:
            score += 15
        
        # Texture sequence (15 points)
        if len(concept.texture_sequence) >= 3:
            score += 15
        elif len(concept.texture_sequence) == 2:
            score += 10
        
        # Temperature logic (10 points)
        if len(concept.temperature_plan) > 0:
            score += 10
        
        # Menu counterbalance (15 points)
        if menu_context.weight_profile == "heavy" and TemperatureRole.COLD in concept.temperature_plan:
            score += 15
        elif menu_context.heat_level > 6 and TemperatureRole.COLD in concept.temperature_plan:
            score += 15
        else:
            score += 10
        
        # Architecture completeness (15 points)
        if all([concept.architecture.base, concept.architecture.core, 
                concept.architecture.contrast, concept.architecture.lift]):
            score += 15
        
        return min(score, 100)
    
    def _generate_name(self, function: DessertFunction,
                      structure: StructureClass,
                      flavor_logic: FlavorLogic) -> str:
        """Generate concept name"""
        
        # Simple descriptive naming
        structure_name = structure.value.replace('_', ' ').title()
        acid_descriptor = flavor_logic.acid_source_class.title()
        
        if function == DessertFunction.PALATE_RESET:
            return f"{acid_descriptor} {structure_name} Reset"
        elif function == DessertFunction.EMOTIONAL_CLOSE:
            return f"Classic {structure_name}"
        elif function == DessertFunction.TEXTURAL_PLAY:
            return f"{structure_name} with Contrast"
        else:
            return f"Signature {structure_name}"
    
    def print_concept(self, concept: DessertConcept):
        """Pretty print dessert concept"""
        
        print(f"\n{'='*70}")
        print(f"{concept.name}".center(70))
        print(f"{'='*70}\n")
        
        print(f"Function: {concept.function.value}")
        print(f"Purpose: {concept.why_exists}\n")
        
        print("Architecture:")
        print(f"  Base: {concept.architecture.base}")
        print(f"  Core: {concept.architecture.core}")
        print(f"  Contrast: {concept.architecture.contrast}")
        print(f"  Lift: {concept.architecture.lift}")
        print(f"  Finish: {concept.architecture.finish}\n")
        
        print("Flavor Logic:")
        print(f"  Sweetness: {concept.flavor_logic.sweetness_target}/10")
        print(f"  Acid: {concept.flavor_logic.acid_source_class}")
        print(f"  Bitter: {'Allowed' if concept.flavor_logic.bitter_allowance else 'Minimal'}")
        print(f"  Fat role: {concept.flavor_logic.fat_role}")
        print(f"  Aroma: {concept.flavor_logic.aroma_priority}\n")
        
        print("Texture Sequence:")
        for phase, texture in concept.texture_sequence.items():
            print(f"  {phase.value}: {texture}")
        
        print(f"\nTemperature: {', '.join([t.value for t in concept.temperature_plan])}\n")
        
        print("Execution Notes:")
        for key, note in concept.execution_notes.items():
            print(f"  {key}: {note}")
        
        print(f"\nFailure Modes:")
        for failure, fix in concept.failure_modes.items():
            print(f"  {failure}: {fix}")
        
        print(f"\n{'='*70}")
        print(f"SCORE: {concept.score}/100".center(70))
        print(f"{'='*70}")


def demo_dessert_generator():
    """Demonstrate dessert generation"""
    
    print("\n" + "="*70)
    print("YES_CHEF DESSERT GENERATOR DEMO".center(70))
    print("="*70 + "\n")
    
    generator = DessertGenerator()
    
    # Scenario 1: Palate reset after heavy menu
    print("\nSCENARIO 1: Palate Reset after Rich, Fire-Forward Menu")
    print("-" * 70)
    
    menu_context = MenuContext(
        dominant_flavors=['smoke', 'char', 'fat'],
        weight_profile='heavy',
        acid_level=3,
        fat_level=8,
        heat_level=7,
        cuisine_anchor='turkish'
    )
    
    constraints = DessertConstraints(
        delivery_safe=False,
        skill_ceiling='intermediate'
    )
    
    concept1 = generator.generate(
        function=DessertFunction.PALATE_RESET,
        menu_context=menu_context,
        constraints=constraints,
        sweetness_ceiling=5
    )
    
    generator.print_concept(concept1)
    
    # Scenario 2: Emotional close for comfort menu
    print("\n\nSCENARIO 2: Emotional Close for Family-Style Italian")
    print("-" * 70)
    
    menu_context2 = MenuContext(
        dominant_flavors=['tomato', 'garlic', 'olive oil'],
        weight_profile='moderate',
        acid_level=6,
        fat_level=5,
        cuisine_anchor='italian'
    )
    
    concept2 = generator.generate(
        function=DessertFunction.EMOTIONAL_CLOSE,
        menu_context=menu_context2,
        sweetness_ceiling=6
    )
    
    generator.print_concept(concept2)
    
    # Scenario 3: Delivery-safe dessert
    print("\n\nSCENARIO 3: Delivery-Safe Signature Dessert")
    print("-" * 70)
    
    constraints_delivery = DessertConstraints(
        delivery_safe=True,
        hold_time_minutes=30,
        skill_ceiling='basic'
    )
    
    concept3 = generator.generate(
        function=DessertFunction.SIGNATURE_MEMORY,
        constraints=constraints_delivery,
        sweetness_ceiling=6
    )
    
    generator.print_concept(concept3)
    
    print("\n" + "="*70)
    print("KEY PRINCIPLES".center(70))
    print("="*70 + "\n")
    print("✓ Desserts designed from FUNCTION, not ingredients")
    print("✓ Sweetness CAPPED, not maximized")
    print("✓ Acid REQUIRED in every dessert")
    print("✓ Menu COUNTERBALANCE enforced")
    print("✓ Texture SEQUENCE designed for experience")
    print("✓ Temperature INTENTIONAL, not random")
    print("✓ Failure modes ANTICIPATED, not discovered")
    
    print("\nThis is pastry as ENGINEERING, not inspiration.")


if __name__ == "__main__":
    demo_dessert_generator()
