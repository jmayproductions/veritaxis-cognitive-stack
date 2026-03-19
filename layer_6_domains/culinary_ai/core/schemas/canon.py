"""
YES_CHEF Core Schemas - Culinary Canon & Enforcement
Data structures for cuisine anchors, tenets, and balance methods.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional


class CuisineAnchor(Enum):
    """Enumeration of supported cuisine traditions."""
    FRENCH = "french"
    ITALIAN = "italian"
    CHINESE = "chinese"
    MEXICAN = "mexican"
    THAI = "thai"
    TURKISH = "turkish"
    GREEK = "greek"


class BalanceMethod(Enum):
    """How taste balance is achieved in a dish or cuisine."""
    SEQUENTIAL = "sequential"       # Balance achieved in order (French, Italian, Greek)
    SIMULTANEOUS = "simultaneous"   # All tastes present at once (Thai, Mexican)
    DISTRIBUTED = "distributed"     # Balance across multiple dishes (Turkish meze)
    DYNAMIC = "dynamic"             # Balance through motion and timing (Chinese)


class FixHierarchyLayer(Enum):
    """Ordered layers for dish failure diagnosis and correction."""
    TECHNIQUE = "technique"
    BALANCE = "balance"
    TEXTURE = "texture"
    AROMA = "aroma"
    SEASONING = "seasoning"


@dataclass
class FixHierarchy:
    """The ordered sequence of fix categories."""
    layers: List[FixHierarchyLayer] = field(default_factory=lambda: [
        FixHierarchyLayer.TECHNIQUE,
        FixHierarchyLayer.BALANCE,
        FixHierarchyLayer.TEXTURE,
        FixHierarchyLayer.AROMA,
        FixHierarchyLayer.SEASONING
    ])


@dataclass
class CuisineTenet:
    """A foundational rule for a specific cuisine tradition."""
    tenet_id: str
    cuisine_anchor: CuisineAnchor
    description: str
    enforcement_level: str  # "soft", "moderate", "hard"
    required: bool
    violation_consequence: str
    examples: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate enforcement level."""
        valid_levels = ["soft", "moderate", "hard"]
        if self.enforcement_level not in valid_levels:
            raise ValueError(f"enforcement_level must be one of {valid_levels}")


@dataclass
class CuisineTasteInterpretation:
    """How a taste axis is interpreted within a specific cuisine context."""
    cuisine_anchor: CuisineAnchor
    axis: 'TasteAxis'  # Forward reference
    required: bool
    removal_allowed: bool
    expression_options: List[str]
    softening_methods: List[str] = field(default_factory=list)
    intensity_default: Optional[int] = None
    
    def __post_init__(self):
        """Validate constraints."""
        if self.required and self.removal_allowed:
            raise ValueError("If required=True, removal_allowed must be False")
        if self.intensity_default is not None:
            if not (0 <= self.intensity_default <= 10):
                raise ValueError("intensity_default must be 0-10")


class ConflictSeverity(Enum):
    """Severity levels for canon conflicts."""
    SOFT = "soft"        # Allow with guidance
    MODERATE = "moderate"  # Redirect with explanation
    HARD = "hard"        # Reject and reframe


class ResolutionAction(Enum):
    """Actions taken to resolve canon conflicts."""
    ALLOW_WITH_GUIDANCE = "allow_with_guidance"
    REDIRECT_WITH_EXPLANATION = "redirect_with_explanation"
    REJECT_AND_REFRAME = "reject_and_reframe"


@dataclass
class ConflictResolution:
    """Result of resolving a conflict between user preference and canon."""
    conflict_severity: ConflictSeverity
    resolution_action: ResolutionAction
    explanation: str
    alternative_path: Optional[Dict[str, any]] = None


class Technique(Enum):
    """Cooking techniques mapped to cuisine and skill requirements."""
    # Basic techniques
    CHOP = "chop"
    DICE = "dice"
    JULIENNE = "julienne"
    SAUTE = "saute"
    PAN_FRY = "pan_fry"
    BLANCH = "blanch"
    BOIL = "boil"
    STEAM = "steam"
    
    # Intermediate techniques
    BRAISE = "braise"
    ROAST = "roast"
    CONFIT = "confit"
    GRILL = "grill"
    GRILL_HIGH_HEAT = "grill_high_heat"
    DEEP_FRY = "deep_fry"
    WOK = "wok"
    WOK_HEI = "wok_hei"
    
    # Advanced techniques
    SAUCE_EMULSION = "sauce_emulsion"
    REDUCTION = "reduction"
    SOUS_VIDE = "sous_vide"
    MOLECULAR = "molecular"
    
    # Pastry techniques
    LAMINATE = "laminate"
    TEMPER = "temper"
    PROOF = "proof"
    CHOUX = "choux"
    CUSTARD = "custard"
    GANACHE = "ganache"


@dataclass
class TechniqueRequirement:
    """Requirements and constraints for a cooking technique."""
    technique: Technique
    skill_tier: str  # T1-T5, P1-P2, E1
    equipment_required: List[str]
    time_estimate_minutes: Optional[int] = None
    cuisine_affinity: List[CuisineAnchor] = field(default_factory=list)
