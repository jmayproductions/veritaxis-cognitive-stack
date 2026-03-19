"""
YES_CHEF Core Schemas - Operations & Constraints
Data structures for staffing, equipment, and station validation.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional


class SkillTier(Enum):
    """Skill tiers for kitchen staff."""
    T1 = "T1"  # Prep Cook
    T2 = "T2"  # Line Cook
    T3 = "T3"  # Station Lead
    T4 = "T4"  # Sous Chef
    T5 = "T5"  # Executive Chef
    P1 = "P1"  # Pastry Prep
    P2 = "P2"  # Pastry Chef
    E1 = "E1"  # Expo


@dataclass
class StaffRole:
    """A kitchen staff member's role and capabilities."""
    role: str
    tier: SkillTier
    count: int
    max_concurrent_tasks: int
    training_variance: float  # Percentage
    station_assignment: Optional[str] = None


@dataclass
class StaffingProfile:
    """Complete staffing configuration for service."""
    service_id: str
    total_staff: int
    roles: List[StaffRole]
    peak_capacity_covers_per_hour: int
    max_concurrent_tickets: int


@dataclass
class Equipment:
    """A piece of kitchen equipment with capacity."""
    equipment_type: str
    capacity: int
    capacity_unit: str  # "sq_inches", "basket_count", "burner_count", etc.
    available: bool
    condition: str  # "good", "degraded", "unavailable"
    shared: bool  # Whether multiple items can use simultaneously
    exclusive_conflicts: List[str] = field(default_factory=list)


@dataclass
class EquipmentProfile:
    """Complete equipment inventory for a kitchen."""
    kitchen_id: str
    equipment: List[Equipment]
    max_simultaneous_heat_sources: Optional[int] = None
    electrical_limit_amps: Optional[int] = None
    gas_limit_btu: Optional[int] = None


@dataclass
class Station:
    """A kitchen station with throughput constraints."""
    station_id: str
    primary_equipment: List[str]
    base_throughput_items_per_hour: int
    peak_multiplier: float
    dependency_risk: str  # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    current_load: int = 0
    assigned_items: List[str] = field(default_factory=list)
    staff_assigned: List[str] = field(default_factory=list)
    
    @property
    def load_percentage(self) -> float:
        """Current load as percentage of base throughput."""
        if self.base_throughput_items_per_hour == 0:
            return 0.0
        return (self.current_load / self.base_throughput_items_per_hour) * 100
    
    @property
    def bottleneck_risk(self) -> str:
        """Risk classification based on load percentage."""
        load_pct = self.load_percentage
        if load_pct < 60:
            return "none"
        elif load_pct < 75:
            return "low"
        elif load_pct < 90:
            return "medium"
        elif load_pct < 100:
            return "high"
        else:
            return "critical"


@dataclass
class StationLoadProfile:
    """Load distribution across all stations."""
    service_id: str
    stations: List[Station]
    peak_hour_expected: bool
    overall_bottleneck: Optional[str] = None


class TaskClassification(Enum):
    """How work is distributed between prep and service."""
    PREP_ONLY = "prep_only"
    PREP_HEAVY = "prep_heavy"
    BALANCED = "balanced"
    SERVICE_HEAVY = "service_heavy"
    SERVICE_ONLY = "service_only"


@dataclass
class PrepBudget:
    """Prep time allocation and capacity."""
    service_id: str
    prep_staff_hours: float
    prep_window_hours: float
    allocated_prep_time: Dict[str, float]  # category -> hours
    buffer_percentage: float = 0.15
    
    @property
    def total_prep_capacity(self) -> float:
        """Total available prep hours."""
        return self.prep_staff_hours * self.prep_window_hours


@dataclass
class ServiceBudget:
    """Service time constraints."""
    service_id: str
    service_duration_hours: float
    covers_expected: int
    peak_covers_per_hour: int
    max_service_time_tasks_per_station: int
    forbidden_during_service: List[str] = field(default_factory=list)


@dataclass
class OperationsValidationResult:
    """Result of validating menu against operational constraints."""
    valid: bool
    errors: List[Dict[str, str]] = field(default_factory=list)
    warnings: List[Dict[str, str]] = field(default_factory=list)
    staffing_issues: List[str] = field(default_factory=list)
    equipment_issues: List[str] = field(default_factory=list)
    station_issues: List[str] = field(default_factory=list)
    prep_service_issues: List[str] = field(default_factory=list)
