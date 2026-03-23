"""
WARTRAD-X v1.0 (Warfare Tradition + Strategic Geography Profiling System) — Data Models
=========================================================================================

Comprehensive nation warfare profiling system.

8 CORE COMPONENTS:
1. Identity Layer — Civilizational root, religion, cultural OS
2. Generational Trauma Stack — Foundational, modern, mythologized trauma
3. Warfare Doctrine DNA — Historical style, modern doctrine, tactical bias
4. Psychological War Profile — Risk tolerance, time horizon, escalation
5. Geographic Power Index (GPI) — Importance, defense, offense, terrain
6. Strategic Pressure Points — Vulnerabilities and breaking points
7. Alliance + Enemy Matrix — Relationships and tensions
8. Modern War Outlook Scorecard — Composite war probability scores

SCORING MODEL: All metrics 0-100 for consistency
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMERATIONS
# ============================================================================

class CivilizationalRoot(Enum):
    """Civilizational identity classification."""
    WESTERN = "western"
    EASTERN = "eastern"
    ISLAMIC = "islamic"
    INDIC = "indic"
    AFRICAN = "african"
    LATIN_AMERICAN = "latin_american"
    HYBRID = "hybrid"


class EmpireLineage(Enum):
    """Historical empire influence."""
    ROMAN = "roman"
    OTTOMAN = "ottoman"
    SOVIET = "soviet"
    COLONIAL = "colonial"
    CHINESE = "chinese"
    PERSIAN = "persian"
    MONGOL = "mongol"
    BRITISH = "british"
    FRENCH = "french"
    SPANISH = "spanish"
    NONE = "none"


class ReligionType(Enum):
    """Dominant religion or philosophy."""
    CHRISTIAN_CATHOLIC = "christian_catholic"
    CHRISTIAN_PROTESTANT = "christian_protestant"
    CHRISTIAN_ORTHODOX = "christian_orthodox"
    ISLAM_SUNNI = "islam_sunni"
    ISLAM_SHIA = "islam_shia"
    SECULAR_ATHEIST = "secular_atheist"
    CONFUCIAN = "confucian"
    HINDU = "hindu"
    BUDDHIST = "buddhist"
    TRIBAL = "tribal"
    SYNCRETIC = "syncretic"
    JUDAISM = "judaism"


class CulturalAxis(Enum):
    """Cultural operating system axes."""
    INDIVIDUALIST = "individualist"
    COLLECTIVIST = "collectivist"
    HONOR_BASED = "honor_based"
    LAW_BASED = "law_based"
    EXPANSIONIST = "expansionist"
    DEFENSIVE = "defensive"
    CENTRALIZED = "centralized"
    FRAGMENTED = "fragmented"


class TraumaType(Enum):
    """Type of generational trauma."""
    REVENGE_DRIVEN = "revenge_driven"
    SURVIVAL_DRIVEN = "survival_driven"
    IDENTITY_DRIVEN = "identity_driven"
    HUMILIATION_DRIVEN = "humiliation_driven"
    OCCUPATION_DRIVEN = "occupation_driven"


class HistoricalWarfareStyle(Enum):
    """Historical military operational style."""
    GUERRILLA_INSURGENCY = "guerrilla_insurgency"
    CONVENTIONAL_ARMY = "conventional_army"
    NAVAL_DOMINANCE = "naval_dominance"
    HYBRID_WARFARE = "hybrid_warfare"
    PROXY_WARFARE = "proxy_warfare"
    NOMADIC_CAVALRY = "nomadic_cavalry"
    FORTRESS_DEFENSE = "fortress_defense"


class ModernDoctrine(Enum):
    """Contemporary military doctrine."""
    NATO_PRECISION = "nato_precision"
    ASYMMETRIC_WARFARE = "asymmetric_warfare"
    CYBER_INFORMATION = "cyber_information"
    NUCLEAR_DETERRENCE = "nuclear_deterrence"
    MASS_MOBILIZATION = "mass_mobilization"
    SPECIAL_OPERATIONS = "special_operations"
    AREA_DENIAL = "area_denial"


class TacticalBias(Enum):
    """Operational tactical preference."""
    AGGRESSIVE = "aggressive"
    DEFENSIVE = "defensive"
    OPPORTUNISTIC = "opportunistic"
    ATTRITION = "attrition"
    MANEUVER = "maneuver"


class TerrainType(Enum):
    """Dominant terrain classification."""
    FLAT_PLAINS = "flat_plains"
    MOUNTAINOUS = "mountainous"
    JUNGLE = "jungle"
    DESERT = "desert"
    URBAN_DENSE = "urban_dense"
    COASTAL = "coastal"
    ARCTIC_TUNDRA = "arctic_tundra"
    ISLAND = "island"


# ============================================================================
# COMPONENT 1: IDENTITY LAYER
# ============================================================================

@dataclass
class IdentityLayer:
    """
    WHO THEY ARE — Civilizational and cultural identity.
    
    Attributes:
        civilizational_root: Primary civilizational identity
        empire_lineages: Historical empire influences
        dominant_religion: Primary religious/philosophical system
        secondary_religions: Minority religions
        cultural_axes: Cultural operating system characteristics
        founding_narrative: Core national founding story
    """
    civilizational_root: CivilizationalRoot
    empire_lineages: List[EmpireLineage] = field(default_factory=list)
    dominant_religion: Optional[ReligionType] = None
    secondary_religions: List[ReligionType] = field(default_factory=list)
    cultural_axes: List[CulturalAxis] = field(default_factory=list)
    founding_narrative: str = ""
    
    def is_individualist(self) -> bool:
        """Check if culture is individualist."""
        return CulturalAxis.INDIVIDUALIST in self.cultural_axes
    
    def is_expansionist(self) -> bool:
        """Check if culture is expansionist."""
        return CulturalAxis.EXPANSIONIST in self.cultural_axes
    
    def is_centralized(self) -> bool:
        """Check if culture is centralized."""
        return CulturalAxis.CENTRALIZED in self.cultural_axes


# ============================================================================
# COMPONENT 2: GENERATIONAL TRAUMA STACK
# ============================================================================

@dataclass
class TraumaEvent:
    """Individual historical trauma event."""
    name: str
    year: int
    description: str
    trauma_type: TraumaType
    intensity: float  # 0-100
    still_mythologized: bool = False


@dataclass
class GenerationalTrauma:
    """
    WHY THEY FIGHT — Historical trauma driving behavior.
    
    Attributes:
        foundational_trauma: Defining historical events (invasions, collapse)
        modern_trauma: Last 100 years (wars, sanctions, occupation)
        mythologized_narratives: Stories taught to citizens
        trauma_intensity_score: Aggregate trauma level (0-100)
        primary_trauma_type: Dominant trauma driver
    """
    foundational_trauma: List[TraumaEvent] = field(default_factory=list)
    modern_trauma: List[TraumaEvent] = field(default_factory=list)
    mythologized_narratives: List[str] = field(default_factory=list)
    trauma_intensity_score: float = 0.0  # 0-100
    primary_trauma_type: Optional[TraumaType] = None
    
    def calculate_intensity(self) -> float:
        """Calculate aggregate trauma intensity."""
        all_events = self.foundational_trauma + self.modern_trauma
        if not all_events:
            return 0.0
        
        # Weight recent events more heavily
        total_weighted = 0.0
        total_weight = 0.0
        
        for event in all_events:
            # Recency weight (events after 1900 get more weight)
            recency_multiplier = 1.5 if event.year >= 1900 else 1.0
            # Mythologization boost
            myth_multiplier = 1.3 if event.still_mythologized else 1.0
            
            weight = recency_multiplier * myth_multiplier
            total_weighted += event.intensity * weight
            total_weight += weight
        
        return min(100.0, total_weighted / total_weight if total_weight > 0 else 0.0)


# ============================================================================
# COMPONENT 3: WARFARE DOCTRINE DNA
# ============================================================================

@dataclass
class WarfareDoctrine:
    """
    HOW THEY FIGHT — Military doctrine and tactical preferences.
    
    Attributes:
        historical_styles: Traditional warfare approaches
        modern_doctrines: Contemporary military strategies
        tactical_bias: Operational preference (aggressive/defensive/etc)
        casualty_tolerance: Willingness to accept casualties (0-100)
        speed_vs_endurance: Preference for speed (0) vs endurance (100)
        technology_reliance: Dependence on advanced tech (0-100)
    """
    historical_styles: List[HistoricalWarfareStyle] = field(default_factory=list)
    modern_doctrines: List[ModernDoctrine] = field(default_factory=list)
    tactical_bias: Optional[TacticalBias] = None
    casualty_tolerance: float = 50.0  # 0-100 (low to high)
    speed_vs_endurance: float = 50.0  # 0=speed, 100=endurance
    technology_reliance: float = 50.0  # 0-100
    
    def favors_asymmetric(self) -> bool:
        """Check if doctrine favors asymmetric warfare."""
        return (ModernDoctrine.ASYMMETRIC_WARFARE in self.modern_doctrines or
                HistoricalWarfareStyle.GUERRILLA_INSURGENCY in self.historical_styles)
    
    def has_nuclear_capability(self) -> bool:
        """Check if nuclear deterrence is part of doctrine."""
        return ModernDoctrine.NUCLEAR_DETERRENCE in self.modern_doctrines


# ============================================================================
# COMPONENT 4: PSYCHOLOGICAL WAR PROFILE
# ============================================================================

@dataclass
class PsychologicalProfile:
    """
    PSYCHOLOGICAL MAKEUP — Decision-making and escalation patterns.
    
    Attributes:
        risk_tolerance: Willingness to take strategic risks (0-100)
        time_horizon: Short-term (0) vs generational (100) thinking
        narrative_control_importance: How critical propaganda/narrative is (0-100)
        escalation_willingness: Likelihood to escalate conflicts (0-100)
        patience_level: Strategic patience (0-100)
        style_description: One-sentence psychological profile
    """
    risk_tolerance: float = 50.0  # 0-100 (low to extreme)
    time_horizon: float = 50.0  # 0=short-term, 100=generational
    narrative_control_importance: float = 50.0  # 0-100
    escalation_willingness: float = 50.0  # 0-100
    patience_level: float = 50.0  # 0-100 (low to extreme patience)
    style_description: str = ""
    
    def is_high_risk(self) -> bool:
        """Check if nation is high-risk taker."""
        return self.risk_tolerance > 70.0
    
    def is_long_game_player(self) -> bool:
        """Check if nation plays long game."""
        return self.time_horizon > 70.0 and self.patience_level > 60.0


# ============================================================================
# COMPONENT 5: GEOGRAPHIC POWER INDEX (GPI)
# ============================================================================

@dataclass
class GeographicPowerIndex:
    """
    GEOGRAPHIC POWER — Strategic geographic assessment.
    
    Attributes:
        importance_score: Overall strategic importance (0-100)
        defensive_strength: Natural defensive advantages (0-100)
        offensive_projection: Ability to project power outward (0-100)
        terrain_types: Dominant terrain classifications
        choke_points_controlled: Critical trade/military choke points
        resource_access_score: Access to strategic resources (0-100)
        border_vulnerability_score: Border exposure/risk (0-100, higher=more vulnerable)
        depth_of_territory: Strategic depth for defense (0-100)
    """
    importance_score: float = 0.0  # 0-100
    defensive_strength: float = 0.0  # 0-100
    offensive_projection: float = 0.0  # 0-100
    terrain_types: List[TerrainType] = field(default_factory=list)
    choke_points_controlled: List[str] = field(default_factory=list)
    resource_access_score: float = 0.0  # 0-100
    border_vulnerability_score: float = 50.0  # 0-100
    depth_of_territory: float = 50.0  # 0-100
    
    def composite_power_score(self) -> float:
        """Calculate composite geographic power."""
        return (self.importance_score + self.defensive_strength + self.offensive_projection) / 3.0
    
    def is_fortress_nation(self) -> bool:
        """Check if geography favors defense."""
        return self.defensive_strength > 75.0
    
    def is_regional_hegemon_capable(self) -> bool:
        """Check if geography supports regional dominance."""
        return (self.offensive_projection > 70.0 and 
                self.importance_score > 70.0)


# ============================================================================
# COMPONENT 6: STRATEGIC PRESSURE POINTS
# ============================================================================

@dataclass
class PressurePoint:
    """Individual strategic vulnerability."""
    name: str
    category: str  # internal, economic, supply_chain, border
    severity: float  # 0-100
    description: str
    exploitability: float  # 0-100 (how easy to exploit)


@dataclass
class StrategicPressurePoints:
    """
    WHERE THEY BREAK — Vulnerabilities and weaknesses.
    
    Attributes:
        internal_divisions: Ethnic, political, regional fractures
        economic_choke_points: Critical economic vulnerabilities
        supply_chain_dependencies: External dependencies
        border_vulnerabilities: Weak border points
        pressure_points: All pressure points
    """
    internal_divisions: List[PressurePoint] = field(default_factory=list)
    economic_choke_points: List[PressurePoint] = field(default_factory=list)
    supply_chain_dependencies: List[PressurePoint] = field(default_factory=list)
    border_vulnerabilities: List[PressurePoint] = field(default_factory=list)
    
    @property
    def pressure_points(self) -> List[PressurePoint]:
        """Get all pressure points combined."""
        return (self.internal_divisions + self.economic_choke_points +
                self.supply_chain_dependencies + self.border_vulnerabilities)
    
    def overall_vulnerability_score(self) -> float:
        """Calculate aggregate vulnerability."""
        if not self.pressure_points:
            return 0.0
        
        return sum(p.severity for p in self.pressure_points) / len(self.pressure_points)


# ============================================================================
# COMPONENT 7: ALLIANCE + ENEMY MATRIX
# ============================================================================

@dataclass
class AllianceMatrix:
    """
    FRIENDS AND ENEMIES — Relationship landscape.
    
    Attributes:
        core_allies: Strongest allies (country names)
        proxy_relationships: Indirect influence relationships
        historical_enemies: Traditional adversaries
        hidden_tensions: Unresolved conflicts with ostensible allies
        alliance_reliability_score: How reliable alliances are (0-100)
    """
    core_allies: List[str] = field(default_factory=list)
    proxy_relationships: List[str] = field(default_factory=list)
    historical_enemies: List[str] = field(default_factory=list)
    hidden_tensions: List[Tuple[str, str]] = field(default_factory=list)  # (country, tension_reason)
    alliance_reliability_score: float = 50.0  # 0-100
    
    def is_isolated(self) -> bool:
        """Check if nation is diplomatically isolated."""
        return len(self.core_allies) < 2 and self.alliance_reliability_score < 40.0
    
    def enemy_count(self) -> int:
        """Count historical enemies."""
        return len(self.historical_enemies)


# ============================================================================
# COMPONENT 8: MODERN WAR OUTLOOK SCORECARD
# ============================================================================

@dataclass
class WarOutlook:
    """
    MODERN WAR PROBABILITY — Composite war readiness and likelihood.
    
    Attributes:
        war_likelihood_index: Probability of initiating war (0-100)
        escalation_probability: Likelihood to escalate existing conflicts (0-100)
        defensive_resilience: Ability to withstand attack (0-100)
        expansion_potential: Capability to expand influence (0-100)
        nuclear_threshold: How quickly nuclear escalation likely (0-100, higher=faster)
        last_updated: When profile was generated
    """
    war_likelihood_index: float = 0.0  # 0-100
    escalation_probability: float = 0.0  # 0-100
    defensive_resilience: float = 0.0  # 0-100
    expansion_potential: float = 0.0  # 0-100
    nuclear_threshold: float = 50.0  # 0-100 (higher = faster to escalate)
    last_updated: datetime = field(default_factory=datetime.now)
    
    def overall_threat_level(self) -> str:
        """Calculate overall threat categorization."""
        avg = (self.war_likelihood_index + self.escalation_probability + 
               self.expansion_potential) / 3.0
        
        if avg >= 75:
            return "EXTREME"
        elif avg >= 60:
            return "HIGH"
        elif avg >= 40:
            return "MODERATE"
        elif avg >= 20:
            return "LOW"
        else:
            return "MINIMAL"


# ============================================================================
# COMPLETE WARTRAD-X PROFILE
# ============================================================================

@dataclass
class WARTRADProfile:
    """
    Complete WARTRAD-X nation warfare profile.
    
    Combines all 8 components into comprehensive assessment.
    """
    country_name: str
    iso_code: str  # ISO 3166-1 alpha-3
    
    # 8 Core Components
    identity: IdentityLayer
    trauma: GenerationalTrauma
    doctrine: WarfareDoctrine
    psychology: PsychologicalProfile
    geography: GeographicPowerIndex
    pressure_points: StrategicPressurePoints
    alliances: AllianceMatrix
    war_outlook: WarOutlook
    
    # Metadata
    profile_version: str = "1.0.0"
    generated_at: datetime = field(default_factory=datetime.now)
    confidence_score: float = 0.0  # 0-100 (data quality confidence)
    
    def summary(self) -> str:
        """Generate one-paragraph profile summary."""
        return (
            f"{self.country_name} — {self.identity.civilizational_root.value.upper()} civilization, "
            f"{self.identity.dominant_religion.value if self.identity.dominant_religion else 'secular'}, "
            f"trauma intensity {self.trauma.trauma_intensity_score:.0f}/100 ({self.trauma.primary_trauma_type.value if self.trauma.primary_trauma_type else 'mixed'}), "
            f"GPI {self.geography.composite_power_score():.0f}/100 "
            f"(defense: {self.geography.defensive_strength:.0f}, offense: {self.geography.offensive_projection:.0f}), "
            f"war likelihood {self.war_outlook.war_likelihood_index:.0f}/100, "
            f"threat level: {self.war_outlook.overall_threat_level()}"
        )
    
    def to_dict(self) -> Dict:
        """Export profile as dictionary."""
        return {
            "country": self.country_name,
            "iso_code": self.iso_code,
            "identity": {
                "civilization": self.identity.civilizational_root.value,
                "religion": self.identity.dominant_religion.value if self.identity.dominant_religion else None,
                "cultural_axes": [ca.value for ca in self.identity.cultural_axes]
            },
            "trauma": {
                "intensity": self.trauma.trauma_intensity_score,
                "type": self.trauma.primary_trauma_type.value if self.trauma.primary_trauma_type else None,
                "foundational_events": len(self.trauma.foundational_trauma),
                "modern_events": len(self.trauma.modern_trauma)
            },
            "doctrine": {
                "historical_styles": [hs.value for hs in self.doctrine.historical_styles],
                "modern_doctrines": [md.value for md in self.doctrine.modern_doctrines],
                "tactical_bias": self.doctrine.tactical_bias.value if self.doctrine.tactical_bias else None,
                "casualty_tolerance": self.doctrine.casualty_tolerance
            },
            "psychology": {
                "risk_tolerance": self.psychology.risk_tolerance,
                "time_horizon": self.psychology.time_horizon,
                "escalation_willingness": self.psychology.escalation_willingness,
                "style": self.psychology.style_description
            },
            "geography": {
                "gpi_composite": self.geography.composite_power_score(),
                "importance": self.geography.importance_score,
                "defense": self.geography.defensive_strength,
                "offense": self.geography.offensive_projection,
                "terrain": [tt.value for tt in self.geography.terrain_types]
            },
            "pressure_points": {
                "vulnerability_score": self.pressure_points.overall_vulnerability_score(),
                "count": len(self.pressure_points.pressure_points),
                "top_3": [
                    {"name": p.name, "severity": p.severity}
                    for p in sorted(self.pressure_points.pressure_points, key=lambda x: -x.severity)[:3]
                ]
            },
            "alliances": {
                "core_allies": self.alliances.core_allies,
                "enemies": self.alliances.historical_enemies,
                "reliability": self.alliances.alliance_reliability_score
            },
            "war_outlook": {
                "likelihood": self.war_outlook.war_likelihood_index,
                "escalation": self.war_outlook.escalation_probability,
                "resilience": self.war_outlook.defensive_resilience,
                "expansion": self.war_outlook.expansion_potential,
                "threat_level": self.war_outlook.overall_threat_level()
            },
            "generated_at": self.generated_at.isoformat(),
            "confidence": self.confidence_score
        }
