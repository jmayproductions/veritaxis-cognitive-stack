"""
YES_CHEF Core Schemas - Pastry Ratio Engine
Data structures for ratio-based pastry validation.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional


class RatioClass(Enum):
    """Structural pastry categories with defined ratio requirements."""
    SHORTCRUST = "shortcrust"
    LAMINATED_DOUGH = "laminated_dough"
    CHOUX = "choux"
    SPONGE = "sponge"
    CUSTARD = "custard"
    MERINGUE = "meringue"
    GANACHE = "ganache"
    FROZEN = "frozen"


@dataclass
class RatioSpecification:
    """Canonical ratio for a pastry class."""
    ratio_class: RatioClass
    ideal_ratio: Dict[str, float]  # ingredient role -> ratio value
    acceptable_deviation: float  # percentage
    failure_threshold: float  # percentage beyond which failure guaranteed
    failure_symptoms: List[str] = field(default_factory=list)


@dataclass
class IngredientRole:
    """Role an ingredient plays in a pastry structure."""
    role: str  # "flour", "fat", "liquid", "eggs", "sugar", "leavening"
    function: str  # "structure", "tenderness", "binding", "richness"
    required: bool


@dataclass
class TemperatureConstraint:
    """Temperature requirement for a pastry process."""
    process_name: str
    min_temp_celsius: Optional[float] = None
    max_temp_celsius: Optional[float] = None
    target_temp_celsius: Optional[float] = None
    critical: bool = True
    consequence_if_violated: str = ""


@dataclass
class TextureLayer:
    """A layer in a pastry's texture profile."""
    layer_name: str
    texture_type: str  # "crisp", "creamy", "chewy", "light", "dense"
    required: bool
    
    
@dataclass
class PastryRecipe:
    """Recipe with ratio enforcement for pastry."""
    recipe_id: str
    name: str
    ratio_class: RatioClass
    ingredient_weights: Dict[str, float]  # ingredient role -> weight in grams
    computed_ratio: Dict[str, float]
    temperature_requirements: List[TemperatureConstraint]
    texture_layers: List[TextureLayer] = field(default_factory=list)
    
    def validate_ratio(self, spec: RatioSpecification) -> bool:
        """Check if computed ratio falls within acceptable deviation."""
        for role, ideal_value in spec.ideal_ratio.items():
            if role not in self.computed_ratio:
                return False
            
            actual_value = self.computed_ratio[role]
            deviation = abs(actual_value - ideal_value) / ideal_value
            
            if deviation > spec.acceptable_deviation:
                return False
        
        return True


@dataclass
class PastryFailure:
    """Structural failure in pastry with diagnosis."""
    failure_type: str  # "structure", "ratio", "temperature", "texture"
    symptom: str
    root_cause: str
    recoverable: bool
    fix_action: Optional[str] = None
    prevention_note: str = ""
