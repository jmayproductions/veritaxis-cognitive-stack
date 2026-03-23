"""
Relational Models for Geopolitical Simulation
==============================================

Models bilateral and multilateral relationships between nations:
- Trade flows and dependencies
- Military alliances
- Diplomatic relations
- Active conflicts
- Strategic dependencies
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from enum import Enum


class RelationshipType(Enum):
    """Types of relationships between entities"""
    TRADE = "trade"
    ALLIANCE = "alliance"
    DIPLOMATIC = "diplomatic"
    CONFLICT = "conflict"
    DEPENDENCY = "dependency"
    CHOKEPOINT = "chokepoint"


@dataclass
class TradeRelationship:
    """
    Bilateral trade relationship between two nations.
    
    Tracks volume, key commodities, and dependency metrics.
    Used for calculating economic cascade effects.
    """
    exporter: str  # Nation name (exporting)
    importer: str  # Nation name (importing)
    annual_volume_usd: float  # Total trade value in USD
    key_commodities: List[str] = field(default_factory=list)  # ["semiconductors", "oil", etc.]
    dependency_score: float = 0.0  # 0-1: How dependent is importer on this source
    year: int = 2024
    
    # Optional: sector breakdown
    commodity_breakdown: Dict[str, float] = field(default_factory=dict)  # commodity -> USD value
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate relationship data"""
        assert 0 <= self.dependency_score <= 1, "Dependency score must be 0-1"
        assert self.annual_volume_usd >= 0, "Trade volume cannot be negative"
        assert self.exporter != self.importer, "Cannot trade with self"
    
    def to_dict(self) -> Dict:
        return {
            "exporter": self.exporter,
            "importer": self.importer,
            "annual_volume_usd": self.annual_volume_usd,
            "key_commodities": self.key_commodities,
            "dependency_score": self.dependency_score,
            "year": self.year,
            "commodity_breakdown": self.commodity_breakdown,
        }
    
    @property
    def relationship_id(self) -> str:
        """Unique identifier for this relationship"""
        return f"trade_{self.exporter}_{self.importer}_{self.year}"


@dataclass
class AllianceRelationship:
    """
    Multilateral alliance or bilateral military pact.
    
    Examples: NATO, AUKUS, Quad, bilateral defense treaties
    """
    alliance_name: str
    members: List[str]  # Nation names
    type: str  # "military", "economic", "political", "multilateral"
    mutual_defense_clause: bool = False
    activation_triggers: List[str] = field(default_factory=list)
    formed_year: int = 2024
    commitment_level: float = 0.5  # 0-1: How binding is the alliance
    
    # Optional: specific obligations
    requires_unanimous_consent: bool = False
    has_nuclear_umbrella: bool = False
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        assert 0 <= self.commitment_level <= 1, "Commitment level must be 0-1"
        assert len(self.members) >= 2, "Alliance must have at least 2 members"
    
    def is_member(self, nation: str) -> bool:
        """Check if nation is member of this alliance"""
        return nation in self.members
    
    def would_activate(self, attacked_nation: str, attack_type: str) -> bool:
        """
        Determine if alliance would activate for this attack.
        
        Args:
            attacked_nation: Nation under attack
            attack_type: Type of attack (e.g., "armed_attack", "cyber_attack")
        
        Returns:
            True if alliance would activate
        """
        if not self.is_member(attacked_nation):
            return False
        
        if not self.mutual_defense_clause:
            return False
        
        # Check if attack type is in triggers
        if self.activation_triggers and attack_type not in self.activation_triggers:
            return False
        
        return True
    
    def to_dict(self) -> Dict:
        return {
            "alliance_name": self.alliance_name,
            "members": self.members,
            "type": self.type,
            "mutual_defense_clause": self.mutual_defense_clause,
            "activation_triggers": self.activation_triggers,
            "formed_year": self.formed_year,
            "commitment_level": self.commitment_level,
        }


@dataclass
class DiplomaticRelationship:
    """
    Bilateral diplomatic relationship between two nations.
    
    Captures current status, incidents, and relationship trajectory.
    """
    nation_a: str
    nation_b: str
    status: str  # "allied", "friendly", "neutral", "tense", "hostile", "severed"
    embassy_present: bool = True
    ambassador_level: str = "full"  # "full", "chargé d'affaires", "none"
    recent_incidents: List[str] = field(default_factory=list)
    relationship_score: float = 0.0  # -1 (hostile) to +1 (allied)
    
    # Optional: specific issues
    territorial_disputes: List[str] = field(default_factory=list)
    trade_disputes: List[str] = field(default_factory=list)
    human_rights_issues: List[str] = field(default_factory=list)
    
    # Metadata
    last_updated: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        assert -1 <= self.relationship_score <= 1, "Relationship score must be -1 to +1"
        assert self.nation_a != self.nation_b, "Cannot have diplomatic relation with self"
    
    def get_status_numeric(self) -> float:
        """Convert status to numeric value"""
        status_map = {
            "allied": 1.0,
            "friendly": 0.5,
            "neutral": 0.0,
            "tense": -0.3,
            "hostile": -0.7,
            "severed": -1.0,
        }
        return status_map.get(self.status, 0.0)
    
    def to_dict(self) -> Dict:
        return {
            "nation_a": self.nation_a,
            "nation_b": self.nation_b,
            "status": self.status,
            "embassy_present": self.embassy_present,
            "ambassador_level": self.ambassador_level,
            "recent_incidents": self.recent_incidents,
            "relationship_score": self.relationship_score,
            "territorial_disputes": self.territorial_disputes,
        }


@dataclass
class ConflictRelationship:
    """
    Active or historical conflict between two or more nations.
    
    Tracks intensity, casualties, territorial disputes, and status.
    """
    aggressor: str
    defender: str
    conflict_type: str  # "territorial", "ideological", "resource", "proxy_war", "civil_war"
    active: bool = True
    start_date: datetime = field(default_factory=datetime.now)
    end_date: Optional[datetime] = None
    
    # Conflict metrics
    casualties: int = 0  # Total casualties
    territorial_disputes: List[str] = field(default_factory=list)
    intensity_level: float = 0.5  # 0-1: 0=cold war, 1=hot war
    
    # Participants
    aggressor_allies: List[str] = field(default_factory=list)
    defender_allies: List[str] = field(default_factory=list)
    
    # Optional: specific events
    major_battles: List[str] = field(default_factory=list)
    peace_attempts: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        assert 0 <= self.intensity_level <= 1, "Intensity level must be 0-1"
        assert self.aggressor != self.defender, "Aggressor and defender must be different"
    
    def get_all_combatants(self) -> List[str]:
        """Get all nations involved in conflict"""
        combatants = [self.aggressor, self.defender]
        combatants.extend(self.aggressor_allies)
        combatants.extend(self.defender_allies)
        return list(set(combatants))  # Remove duplicates
    
    def get_conflict_duration_days(self) -> int:
        """Calculate conflict duration in days"""
        end = self.end_date or datetime.now()
        return (end - self.start_date).days
    
    def to_dict(self) -> Dict:
        return {
            "aggressor": self.aggressor,
            "defender": self.defender,
            "conflict_type": self.conflict_type,
            "active": self.active,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "casualties": self.casualties,
            "territorial_disputes": self.territorial_disputes,
            "intensity_level": self.intensity_level,
            "all_combatants": self.get_all_combatants(),
        }


@dataclass
class DependencyRelationship:
    """
    Strategic dependency between nations for critical resources or capabilities.
    
    Used for cascade analysis: if provider cuts off supply, what happens?
    """
    dependent: str  # Nation that depends
    provider: str  # Nation providing resource
    resource: str  # "semiconductors", "oil", "rare_earths", "military_tech", etc.
    dependency_level: float = 0.5  # 0-1: How much dependent needs this
    substitutability: float = 0.5  # 0-1: How easily can dependent find alternatives
    strategic_importance: float = 0.5  # 0-1: How critical is this resource
    
    # Optional: quantitative metrics
    annual_import_value: Optional[float] = None  # USD
    percentage_of_total_imports: Optional[float] = None  # 0-1
    time_to_substitute_days: Optional[int] = None
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        assert 0 <= self.dependency_level <= 1, "Dependency level must be 0-1"
        assert 0 <= self.substitutability <= 1, "Substitutability must be 0-1"
        assert 0 <= self.strategic_importance <= 1, "Strategic importance must be 0-1"
        assert self.dependent != self.provider, "Cannot depend on self"
    
    def get_vulnerability_score(self) -> float:
        """
        Calculate overall vulnerability: high dependency + low substitutability + high importance = high vulnerability
        """
        return (
            self.dependency_level * 0.4 +
            (1 - self.substitutability) * 0.3 +
            self.strategic_importance * 0.3
        )
    
    def to_dict(self) -> Dict:
        return {
            "dependent": self.dependent,
            "provider": self.provider,
            "resource": self.resource,
            "dependency_level": self.dependency_level,
            "substitutability": self.substitutability,
            "strategic_importance": self.strategic_importance,
            "vulnerability_score": self.get_vulnerability_score(),
        }


@dataclass
class ChokePointRelationship:
    """
    Critical maritime chokepoint, canal, or strategic infrastructure.
    
    Models transit dependencies, vulnerabilities, and alternative routes.
    Examples: Strait of Hormuz, Suez Canal, Strait of Malacca, Panama Canal
    """
    name: str  # "Strait of Hormuz", "Suez Canal", etc.
    type: str  # "strait", "canal", "port", "pipeline"
    controller: str  # Nation controlling the chokepoint
    location: str  # Geographic description
    
    # Transit metrics
    daily_oil_flow_bbl: Optional[float] = None  # Barrels per day (oil/gas)
    annual_trade_volume_usd: Optional[float] = None  # Total trade value passing through
    percentage_global_oil: Optional[float] = None  # % of global oil trade
    percentage_global_trade: Optional[float] = None  # % of global goods trade
    
    # Dependencies
    dependent_nations: List[str] = field(default_factory=list)  # Nations relying on this route
    primary_commodities: List[str] = field(default_factory=list)  # Oil, LNG, containers, etc.
    
    # Vulnerability assessment
    vulnerability_score: float = 0.5  # 0-1: How vulnerable to disruption
    military_presence: List[str] = field(default_factory=list)  # Nations with military in area
    threat_actors: List[str] = field(default_factory=list)  # Potential disruptors
    
    # Alternative routes
    has_alternative: bool = False
    alternative_routes: List[str] = field(default_factory=list)
    alternative_cost_multiplier: float = 1.5  # How much more expensive is alternative
    alternative_time_days: int = 7  # Extra days via alternative route
    
    # Strategic importance
    strategic_importance: float = 0.8  # 0-1: Overall geopolitical importance
    economic_impact_if_blocked: str = "Severe"  # Description of impact
    
    # Historical incidents
    past_disruptions: List[str] = field(default_factory=list)  # Historical blockages/attacks
    
    # Metadata
    year: int = 2024
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        assert 0 <= self.vulnerability_score <= 1, "Vulnerability score must be 0-1"
        assert 0 <= self.strategic_importance <= 1, "Strategic importance must be 0-1"
        if self.percentage_global_oil:
            assert 0 <= self.percentage_global_oil <= 1, "Percentage must be 0-1"
        if self.percentage_global_trade:
            assert 0 <= self.percentage_global_trade <= 1, "Percentage must be 0-1"
    
    def get_disruption_impact_score(self) -> float:
        """
        Calculate impact if chokepoint is blocked.
        
        Factors: strategic importance, lack of alternatives, vulnerability
        """
        alternative_penalty = 0.0 if self.has_alternative else 0.3
        return (
            self.strategic_importance * 0.4 +
            self.vulnerability_score * 0.3 +
            alternative_penalty
        )
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "type": self.type,
            "controller": self.controller,
            "location": self.location,
            "daily_oil_flow_bbl": self.daily_oil_flow_bbl,
            "annual_trade_volume_usd": self.annual_trade_volume_usd,
            "percentage_global_oil": self.percentage_global_oil,
            "percentage_global_trade": self.percentage_global_trade,
            "dependent_nations": self.dependent_nations,
            "vulnerability_score": self.vulnerability_score,
            "strategic_importance": self.strategic_importance,
            "disruption_impact_score": self.get_disruption_impact_score(),
        }


# Relationship registry for easy lookup
class RelationshipRegistry:
    """
    Registry for managing all relationships in the simulation.
    
    Supports efficient lookup by entity, type, and relationship ID.
    """
    
    def __init__(self):
        self.trade: Dict[Tuple[str, str], TradeRelationship] = {}
        self.alliances: Dict[str, AllianceRelationship] = {}
        self.diplomatic: Dict[Tuple[str, str], DiplomaticRelationship] = {}
        self.conflicts: Dict[Tuple[str, str], ConflictRelationship] = {}
        self.dependencies: Dict[Tuple[str, str, str], DependencyRelationship] = {}  # (dependent, provider, resource)
        self.chokepoints: Dict[str, ChokePointRelationship] = {}  # chokepoint_name -> ChokePointRelationship
    
    def add_trade(self, rel: TradeRelationship):
        """Add trade relationship"""
        key = (rel.exporter, rel.importer)
        self.trade[key] = rel
    
    def add_alliance(self, rel: AllianceRelationship):
        """Add alliance"""
        self.alliances[rel.alliance_name] = rel
    
    def add_diplomatic(self, rel: DiplomaticRelationship):
        """Add diplomatic relationship"""
        key = tuple(sorted([rel.nation_a, rel.nation_b]))  # Symmetric
        self.diplomatic[key] = rel
    
    def add_conflict(self, rel: ConflictRelationship):
        """Add conflict"""
        key = (rel.aggressor, rel.defender)
        self.conflicts[key] = rel
    
    def add_dependency(self, rel: DependencyRelationship):
        """Add dependency"""
        key = (rel.dependent, rel.provider, rel.resource)
        self.dependencies[key] = rel
    
    def add_chokepoint(self, rel: ChokePointRelationship):
        """Add critical chokepoint"""
        self.chokepoints[rel.name] = rel
    
    def get_trade(self, exporter: str, importer: str) -> Optional[TradeRelationship]:
        """Get trade relationship"""
        return self.trade.get((exporter, importer))
    
    def get_diplomatic(self, nation_a: str, nation_b: str) -> Optional[DiplomaticRelationship]:
        """Get diplomatic relationship"""
        key = tuple(sorted([nation_a, nation_b]))
        return self.diplomatic.get(key)
    
    def get_alliances_for_nation(self, nation: str) -> List[AllianceRelationship]:
        """Get all alliances a nation belongs to"""
        return [a for a in self.alliances.values() if a.is_member(nation)]
    
    def get_active_conflicts(self) -> List[ConflictRelationship]:
        """Get all active conflicts"""
        return [c for c in self.conflicts.values() if c.active]
    
    def get_dependencies_for_nation(self, nation: str) -> List[DependencyRelationship]:
        """Get all dependencies where nation is dependent"""
        return [d for d in self.dependencies.values() if d.dependent == nation]
    
    def get_chokepoint(self, name: str) -> Optional[ChokePointRelationship]:
        """Get chokepoint by name"""
        return self.chokepoints.get(name)
    
    def get_chokepoints_by_controller(self, nation: str) -> List[ChokePointRelationship]:
        """Get all chokepoints controlled by a nation"""
        return [c for c in self.chokepoints.values() if c.controller == nation]
    
    def get_chokepoints_for_dependent(self, nation: str) -> List[ChokePointRelationship]:
        """Get all chokepoints a nation depends on for trade"""
        return [c for c in self.chokepoints.values() if nation in c.dependent_nations]
    
    def to_dict(self) -> Dict:
        """Export all relationships to dictionary"""
        return {
            "trade": [r.to_dict() for r in self.trade.values()],
            "alliances": [r.to_dict() for r in self.alliances.values()],
            "diplomatic": [r.to_dict() for r in self.diplomatic.values()],
            "conflicts": [r.to_dict() for r in self.conflicts.values()],
            "dependencies": [r.to_dict() for r in self.dependencies.values()],
            "chokepoints": [r.to_dict() for r in self.chokepoints.values()],
        }
