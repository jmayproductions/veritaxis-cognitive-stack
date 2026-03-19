"""
YES_CHEF Core Schemas - Menu Engineering
Data structures for menu compilation, scoring, and validation.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from .recipe import Recipe, DishRole
from .canon import CuisineAnchor


@dataclass
class MenuItem:
    """A dish within a menu with role and positioning."""
    item_id: str
    recipe: Recipe
    section: str  # "starters", "mains", "desserts", etc.
    role: str  # DishRole
    position: int
    prep_overlap_tags: List[str] = field(default_factory=list)
    station_assignment: str = ""
    cost_tier: str = "medium"  # "low", "medium", "high"
    hold_stability_minutes: Optional[int] = None


@dataclass
class MenuSection:
    """A section of a menu with constraints."""
    section_id: str
    section_name: str
    item_cap: int
    required_roles: List[str] = field(default_factory=list)
    optional: bool = False
    omission_justification: Optional[str] = None


@dataclass
class MenuSkeleton:
    """The structural framework for a menu."""
    sections: List[MenuSection]
    total_item_cap: int
    reset_positions: List[int] = field(default_factory=list)
    progression_type: str = "light_to_rich"  # or "rich_to_light", "distributed"


@dataclass
class Menu:
    """Complete menu with items and validation metadata."""
    menu_id: str
    menu_name: str
    cuisine_anchors: List[CuisineAnchor]
    menu_type: str  # "a_la_carte", "tasting", "prix_fixe", "bar"
    operating_mode: str  # "restaurant", "ghost_kitchen", "pop_up", "food_truck"
    
    skeleton: MenuSkeleton
    items: List[MenuItem]
    
    # Validation results
    canon_validated: bool = False
    balance_score: Optional[int] = None
    execution_score: Optional[int] = None
    
    def __post_init__(self):
        """Validate menu structure."""
        if not self.items:
            raise ValueError("Menu must have at least one item")
        if len(self.items) > self.skeleton.total_item_cap:
            raise ValueError(f"Item count {len(self.items)} exceeds cap {self.skeleton.total_item_cap}")


@dataclass
class MenuScore:
    """Complete scoring breakdown for a menu."""
    overall_score: int  # 0-100
    
    # Dimension scores (each 0-15 except cost which is 0-10)
    culinary_integrity: int
    balance_progression: int
    menu_cohesion: int
    execution_feasibility: int
    cost_margin_logic: int
    distinctiveness: int
    guest_experience: int
    
    # Qualitative assessment
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    critical_issues: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate score ranges."""
        if not (0 <= self.overall_score <= 100):
            raise ValueError("overall_score must be 0-100")
        
        dimension_scores = [
            self.culinary_integrity,
            self.balance_progression,
            self.menu_cohesion,
            self.execution_feasibility,
            self.distinctiveness,
            self.guest_experience
        ]
        
        for score in dimension_scores:
            if not (0 <= score <= 15):
                raise ValueError(f"Dimension scores must be 0-15, got {score}")
        
        if not (0 <= self.cost_margin_logic <= 10):
            raise ValueError("cost_margin_logic must be 0-10")


@dataclass
class AxisCoverageMap:
    """Analysis of taste axis coverage across a menu."""
    axis_counts: Dict[str, int]  # How many dishes peak on each axis
    missing_axes: List[str]
    over_indexed_axes: List[str]
    distribution_quality: float  # 0.0-1.0


@dataclass
class PrepOverlapAnalysis:
    """Analysis of shared prep components across menu."""
    shared_components: Dict[str, List[str]]  # component -> item_ids
    overlap_score: float  # 0-100, higher is better
    bottleneck_components: List[str]


@dataclass
class StationLoadMap:
    """Load distribution across kitchen stations."""
    station_loads: Dict[str, float]  # station -> load percentage
    bottlenecks: List[str]
    critical_stations: List[str]


@dataclass
class ConceptProfile:
    """Restaurant concept constraints for menu generation."""
    concept_id: str
    target_audience: str
    price_tier: str  # "budget", "mid", "premium", "luxury"
    service_style: str  # "fast_casual", "casual", "fine_dining"
    seat_count: Optional[int] = None
    equipment_limits: List[str] = field(default_factory=list)
    staff_count: Optional[int] = None
    delivery_first: bool = False
