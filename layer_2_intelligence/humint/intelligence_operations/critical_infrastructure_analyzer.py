"""
Critical Infrastructure Vulnerability Analyzer
Assesses geopolitical risks to critical infrastructure from energy transition dynamics.

Based on: Scholten D. Handbooks On The Geopolitics of the Energy Transition 2023
Integration: Geopolitical intelligence framework for strategic analysis
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
from datetime import datetime


class InfrastructureType(Enum):
    """Critical infrastructure categories in energy transition."""
    RARE_EARTH_MINING = "rare_earth_mining"
    LITHIUM_EXTRACTION = "lithium_extraction"
    COBALT_MINING = "cobalt_mining"
    BATTERY_MANUFACTURING = "battery_manufacturing"
    SOLAR_PANEL_PRODUCTION = "solar_panel_production"
    WIND_TURBINE_MANUFACTURING = "wind_turbine_manufacturing"
    HYDROGEN_PRODUCTION = "hydrogen_production"
    GRID_INFRASTRUCTURE = "grid_infrastructure"
    CHARGING_INFRASTRUCTURE = "charging_infrastructure"
    ENERGY_STORAGE = "energy_storage"


class GeopoliticalRisk(Enum):
    """Geopolitical risk factors affecting infrastructure."""
    SUPPLY_CHAIN_CONCENTRATION = "supply_chain_concentration"
    SINGLE_SOURCE_DEPENDENCY = "single_source_dependency"
    POLITICAL_INSTABILITY = "political_instability"
    RESOURCE_NATIONALISM = "resource_nationalism"
    ECONOMIC_COERCION = "economic_coercion"
    SANCTIONS_EXPOSURE = "sanctions_exposure"
    TECHNOLOGY_THEFT = "technology_theft"
    EXPORT_CONTROLS = "export_controls"
    STRANDED_ASSETS = "stranded_assets"
    DEMOGRAPHIC_PRESSURE = "demographic_pressure"


class StrategicActor(Enum):
    """Major strategic actors in energy transition geopolitics."""
    CHINA = "china"
    UNITED_STATES = "united_states"
    EUROPEAN_UNION = "european_union"
    RUSSIA = "russia"
    SAUDI_ARABIA = "saudi_arabia"
    INDIA = "india"
    JAPAN = "japan"
    SOUTH_KOREA = "south_korea"
    AUSTRALIA = "australia"
    OPEC_MEMBERS = "opec_members"


class VulnerabilityLevel(Enum):
    """Infrastructure vulnerability assessment levels."""
    CRITICAL = "critical"  # >80% single-source dependency
    HIGH = "high"  # 60-80% concentration
    MODERATE = "moderate"  # 40-60% concentration
    LOW = "low"  # 20-40% concentration
    MINIMAL = "minimal"  # <20% concentration


@dataclass
class SupplyChainNode:
    """Node in critical infrastructure supply chain."""
    resource: str
    dominant_supplier: StrategicActor
    market_share: float  # 0-100
    alternative_suppliers: List[StrategicActor]
    processing_capacity: str
    geopolitical_stability: float  # 0-1 (unstable to stable)
    export_control_risk: bool
    sanctions_vulnerability: bool


@dataclass
class InfrastructureVulnerability:
    """Vulnerability assessment for critical infrastructure."""
    infrastructure_type: InfrastructureType
    vulnerability_level: VulnerabilityLevel
    supply_chain_nodes: List[SupplyChainNode]
    geopolitical_risks: List[GeopoliticalRisk]
    dependent_actors: List[StrategicActor]
    risk_score: float  # 0-100
    mitigation_difficulty: float  # 0-1 (easy to difficult)
    timeline_to_crisis: Optional[int]  # months
    strategic_implications: List[str]
    
    
@dataclass
class CriticalMineralDependency:
    """Analysis of critical mineral dependencies."""
    mineral: str  # lithium, cobalt, rare earth elements, etc.
    global_demand_growth: float  # annual % growth
    china_control_percentage: float  # 0-100
    supply_bottlenecks: List[str]
    processing_monopolies: List[str]
    substitution_feasibility: float  # 0-1 (impossible to easy)
    stockpile_requirements: int  # days of supply needed
    price_volatility: float  # 0-1 (stable to volatile)


@dataclass
class StrandedAssetRisk:
    """Analysis of stranded fossil fuel assets in energy transition."""
    country: str
    fossil_fuel_type: str  # oil, gas, coal
    reserves_to_production_ratio: float  # years
    economic_diversification_capacity: float  # 0-1 (low to high)
    demographic_pressure: float  # population growth impact
    governance_quality: float  # 0-1 (poor to excellent)
    emissions_intensity: float  # relative production emissions
    liquidation_timeline: int  # years to monetize reserves
    political_instability_risk: float  # 0-1
    

class CriticalInfrastructureAnalyzer:
    """
    Analyzes critical infrastructure vulnerabilities in energy transition geopolitics.
    
    Focuses on:
    - Supply chain concentration risks (especially China dominance)
    - Critical mineral dependencies (rare earths, lithium, cobalt)
    - Strategic competition dynamics (US-China-EU)
    - Stranded asset risks in fossil fuel exporters
    - Energy security implications of transition
    """
    
    def __init__(self):
        self.infrastructure_assessments: List[InfrastructureVulnerability] = []
        self.mineral_dependencies: List[CriticalMineralDependency] = []
        self.stranded_asset_risks: List[StrandedAssetRisk] = []
        
        # Initialize known critical dependencies from geopolitical analysis
        self._initialize_china_dependencies()
        self._initialize_stranded_asset_profiles()
    
    def _initialize_china_dependencies(self):
        """Initialize known China supply chain dominance patterns."""
        # Based on geopolitical analysis: China controls 60-90% of critical mineral processing
        
        # Rare earth elements
        self.mineral_dependencies.append(CriticalMineralDependency(
            mineral="rare_earth_elements",
            global_demand_growth=7.5,  # % annual
            china_control_percentage=85.0,
            supply_bottlenecks=[
                "refining_capacity",
                "processing_technology",
                "environmental_regulations"
            ],
            processing_monopolies=[
                "neodymium_magnets_90_percent_china",
                "dysprosium_processing_100_percent_china"
            ],
            substitution_feasibility=0.2,  # Very difficult
            stockpile_requirements=180,  # 6 months
            price_volatility=0.7
        ))
        
        # Lithium processing
        self.mineral_dependencies.append(CriticalMineralDependency(
            mineral="lithium",
            global_demand_growth=18.0,  # % annual (EV boom)
            china_control_percentage=65.0,
            supply_bottlenecks=[
                "battery_grade_processing",
                "extraction_technology",
                "water_intensive_processing"
            ],
            processing_monopolies=[
                "lithium_hydroxide_processing_60_percent_china",
                "lithium_carbonate_processing_65_percent_china"
            ],
            substitution_feasibility=0.3,
            stockpile_requirements=90,
            price_volatility=0.8
        ))
        
        # Cobalt processing
        self.mineral_dependencies.append(CriticalMineralDependency(
            mineral="cobalt",
            global_demand_growth=12.0,
            china_control_percentage=70.0,
            supply_bottlenecks=[
                "drc_mining_concentration_70_percent",
                "refining_capacity_china_dominated",
                "ethical_sourcing_challenges"
            ],
            processing_monopolies=[
                "cobalt_refining_70_percent_china",
                "battery_cathode_production_80_percent_china"
            ],
            substitution_feasibility=0.4,
            stockpile_requirements=120,
            price_volatility=0.9
        ))
        
        # Copper refining
        self.mineral_dependencies.append(CriticalMineralDependency(
            mineral="copper",
            global_demand_growth=8.0,  # % annual (EV = 4x more copper than ICE)
            china_control_percentage=40.0,
            supply_bottlenecks=[
                "refining_capacity_china_40_percent",
                "ev_wiring_demand_surge",
                "renewable_energy_transmission"
            ],
            processing_monopolies=[
                "copper_refining_40_percent_china",
                "copper_wire_manufacturing_concentrated"
            ],
            substitution_feasibility=0.1,  # No substitutes for copper in wiring
            stockpile_requirements=60,
            price_volatility=0.6
        ))
    
    def _initialize_stranded_asset_profiles(self):
        """Initialize stranded asset risk profiles for major fossil fuel exporters."""
        
        # Saudi Arabia
        self.stranded_asset_risks.append(StrandedAssetRisk(
            country="Saudi Arabia",
            fossil_fuel_type="oil",
            reserves_to_production_ratio=65.0,  # years
            economic_diversification_capacity=0.6,  # Vision 2030 efforts
            demographic_pressure=0.7,  # +10M by 2040
            governance_quality=0.7,
            emissions_intensity=0.4,  # Relatively low
            liquidation_timeline=45,
            political_instability_risk=0.3
        ))
        
        # Venezuela (extra-heavy oil)
        self.stranded_asset_risks.append(StrandedAssetRisk(
            country="Venezuela",
            fossil_fuel_type="oil_extra_heavy",
            reserves_to_production_ratio=1500.0,  # Extremely high
            economic_diversification_capacity=0.1,  # Very low
            demographic_pressure=0.5,
            governance_quality=0.2,  # Poor governance
            emissions_intensity=0.9,  # Very high (complex refining)
            liquidation_timeline=150,  # Likely stranded
            political_instability_risk=0.8
        ))
        
        # Nigeria
        self.stranded_asset_risks.append(StrandedAssetRisk(
            country="Nigeria",
            fossil_fuel_type="oil_gas",
            reserves_to_production_ratio=45.0,
            economic_diversification_capacity=0.3,
            demographic_pressure=0.9,  # +140M by 2040
            governance_quality=0.3,
            emissions_intensity=0.6,
            liquidation_timeline=60,
            political_instability_risk=0.7
        ))
        
        # Russia
        self.stranded_asset_risks.append(StrandedAssetRisk(
            country="Russia",
            fossil_fuel_type="oil_gas",
            reserves_to_production_ratio=55.0,
            economic_diversification_capacity=0.4,
            demographic_pressure=0.2,  # Declining population
            governance_quality=0.4,
            emissions_intensity=0.5,
            liquidation_timeline=50,
            political_instability_risk=0.6
        ))
    
    def assess_infrastructure(
        self,
        infrastructure_type: InfrastructureType,
        target_country: StrategicActor
    ) -> InfrastructureVulnerability:
        """
        Assess critical infrastructure vulnerability for a specific actor.
        
        Args:
            infrastructure_type: Type of infrastructure to assess
            target_country: Country/actor being analyzed
            
        Returns:
            InfrastructureVulnerability assessment
        """
        supply_chain = self._map_supply_chain(infrastructure_type)
        risks = self._identify_geopolitical_risks(supply_chain, target_country)
        vulnerability_level = self._calculate_vulnerability_level(supply_chain, risks)
        risk_score = self._calculate_risk_score(supply_chain, risks)
        
        return InfrastructureVulnerability(
            infrastructure_type=infrastructure_type,
            vulnerability_level=vulnerability_level,
            supply_chain_nodes=supply_chain,
            geopolitical_risks=risks,
            dependent_actors=[target_country],
            risk_score=risk_score,
            mitigation_difficulty=self._assess_mitigation_difficulty(risks),
            timeline_to_crisis=self._estimate_crisis_timeline(risk_score, vulnerability_level),
            strategic_implications=self._generate_strategic_implications(
                infrastructure_type, vulnerability_level, risks
            )
        )
    
    def _map_supply_chain(self, infrastructure_type: InfrastructureType) -> List[SupplyChainNode]:
        """Map supply chain nodes for infrastructure type."""
        
        # Battery manufacturing supply chain (heavily China-dependent)
        if infrastructure_type == InfrastructureType.BATTERY_MANUFACTURING:
            return [
                SupplyChainNode(
                    resource="lithium_processing",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=65.0,
                    alternative_suppliers=[
                        StrategicActor.AUSTRALIA,
                        StrategicActor.UNITED_STATES
                    ],
                    processing_capacity="battery_grade_lithium_hydroxide",
                    geopolitical_stability=0.8,
                    export_control_risk=True,
                    sanctions_vulnerability=False
                ),
                SupplyChainNode(
                    resource="cobalt_refining",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=70.0,
                    alternative_suppliers=[StrategicActor.JAPAN],
                    processing_capacity="battery_grade_cobalt",
                    geopolitical_stability=0.8,
                    export_control_risk=True,
                    sanctions_vulnerability=False
                ),
                SupplyChainNode(
                    resource="cathode_production",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=80.0,
                    alternative_suppliers=[
                        StrategicActor.SOUTH_KOREA,
                        StrategicActor.JAPAN
                    ],
                    processing_capacity="battery_cathode_materials",
                    geopolitical_stability=0.8,
                    export_control_risk=True,
                    sanctions_vulnerability=False
                ),
                SupplyChainNode(
                    resource="anode_production",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=85.0,
                    alternative_suppliers=[StrategicActor.JAPAN],
                    processing_capacity="graphite_anode_materials",
                    geopolitical_stability=0.8,
                    export_control_risk=True,
                    sanctions_vulnerability=False
                )
            ]
        
        # Wind turbine manufacturing (rare earth magnets)
        elif infrastructure_type == InfrastructureType.WIND_TURBINE_MANUFACTURING:
            return [
                SupplyChainNode(
                    resource="neodymium_magnets",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=90.0,
                    alternative_suppliers=[],
                    processing_capacity="permanent_magnet_production",
                    geopolitical_stability=0.8,
                    export_control_risk=True,
                    sanctions_vulnerability=False
                ),
                SupplyChainNode(
                    resource="rare_earth_refining",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=85.0,
                    alternative_suppliers=[StrategicActor.UNITED_STATES],
                    processing_capacity="rare_earth_oxide_processing",
                    geopolitical_stability=0.8,
                    export_control_risk=True,
                    sanctions_vulnerability=False
                )
            ]
        
        # Solar panel production
        elif infrastructure_type == InfrastructureType.SOLAR_PANEL_PRODUCTION:
            return [
                SupplyChainNode(
                    resource="polysilicon_production",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=75.0,
                    alternative_suppliers=[
                        StrategicActor.UNITED_STATES,
                        StrategicActor.EUROPEAN_UNION
                    ],
                    processing_capacity="solar_grade_polysilicon",
                    geopolitical_stability=0.8,
                    export_control_risk=True,
                    sanctions_vulnerability=True  # Xinjiang forced labor concerns
                ),
                SupplyChainNode(
                    resource="solar_cell_manufacturing",
                    dominant_supplier=StrategicActor.CHINA,
                    market_share=80.0,
                    alternative_suppliers=[
                        StrategicActor.SOUTH_KOREA,
                        StrategicActor.INDIA
                    ],
                    processing_capacity="solar_cell_production",
                    geopolitical_stability=0.8,
                    export_control_risk=False,
                    sanctions_vulnerability=False
                )
            ]
        
        else:
            # Default generic supply chain
            return []
    
    def _identify_geopolitical_risks(
        self,
        supply_chain: List[SupplyChainNode],
        target: StrategicActor
    ) -> List[GeopoliticalRisk]:
        """Identify geopolitical risks based on supply chain analysis."""
        risks = []
        
        # Check for supply chain concentration
        for node in supply_chain:
            if node.market_share > 60:
                risks.append(GeopoliticalRisk.SUPPLY_CHAIN_CONCENTRATION)
            if node.market_share > 80:
                risks.append(GeopoliticalRisk.SINGLE_SOURCE_DEPENDENCY)
            if node.export_control_risk:
                risks.append(GeopoliticalRisk.EXPORT_CONTROLS)
            if node.sanctions_vulnerability:
                risks.append(GeopoliticalRisk.SANCTIONS_EXPOSURE)
            if node.dominant_supplier == StrategicActor.CHINA:
                risks.append(GeopoliticalRisk.ECONOMIC_COERCION)
        
        return list(set(risks))  # Remove duplicates
    
    def _calculate_vulnerability_level(
        self,
        supply_chain: List[SupplyChainNode],
        risks: List[GeopoliticalRisk]
    ) -> VulnerabilityLevel:
        """Calculate overall vulnerability level."""
        
        if not supply_chain:
            return VulnerabilityLevel.MINIMAL
        
        # Calculate average market concentration
        avg_concentration = sum(node.market_share for node in supply_chain) / len(supply_chain)
        
        if avg_concentration > 80:
            return VulnerabilityLevel.CRITICAL
        elif avg_concentration > 60:
            return VulnerabilityLevel.HIGH
        elif avg_concentration > 40:
            return VulnerabilityLevel.MODERATE
        elif avg_concentration > 20:
            return VulnerabilityLevel.LOW
        else:
            return VulnerabilityLevel.MINIMAL
    
    def _calculate_risk_score(
        self,
        supply_chain: List[SupplyChainNode],
        risks: List[GeopoliticalRisk]
    ) -> float:
        """Calculate numerical risk score (0-100)."""
        
        if not supply_chain:
            return 0.0
        
        # Base score from supply chain concentration
        avg_concentration = sum(node.market_share for node in supply_chain) / len(supply_chain)
        base_score = avg_concentration
        
        # Add risk multipliers
        risk_multiplier = 1.0 + (len(risks) * 0.1)
        
        # Check for critical risks
        if GeopoliticalRisk.SINGLE_SOURCE_DEPENDENCY in risks:
            risk_multiplier += 0.2
        if GeopoliticalRisk.ECONOMIC_COERCION in risks:
            risk_multiplier += 0.15
        
        final_score = min(base_score * risk_multiplier, 100.0)
        return round(final_score, 1)
    
    def _assess_mitigation_difficulty(self, risks: List[GeopoliticalRisk]) -> float:
        """Assess difficulty of mitigating identified risks (0-1)."""
        
        difficulty_scores = {
            GeopoliticalRisk.SINGLE_SOURCE_DEPENDENCY: 0.9,
            GeopoliticalRisk.SUPPLY_CHAIN_CONCENTRATION: 0.7,
            GeopoliticalRisk.ECONOMIC_COERCION: 0.8,
            GeopoliticalRisk.EXPORT_CONTROLS: 0.6,
            GeopoliticalRisk.TECHNOLOGY_THEFT: 0.5,
            GeopoliticalRisk.SANCTIONS_EXPOSURE: 0.4,
            GeopoliticalRisk.POLITICAL_INSTABILITY: 0.7,
            GeopoliticalRisk.RESOURCE_NATIONALISM: 0.8,
            GeopoliticalRisk.STRANDED_ASSETS: 0.6,
            GeopoliticalRisk.DEMOGRAPHIC_PRESSURE: 0.9
        }
        
        if not risks:
            return 0.0
        
        avg_difficulty = sum(difficulty_scores.get(risk, 0.5) for risk in risks) / len(risks)
        return round(avg_difficulty, 2)
    
    def _estimate_crisis_timeline(
        self,
        risk_score: float,
        vulnerability_level: VulnerabilityLevel
    ) -> Optional[int]:
        """Estimate months until potential supply crisis."""
        
        if vulnerability_level == VulnerabilityLevel.CRITICAL:
            return 6  # 6 months
        elif vulnerability_level == VulnerabilityLevel.HIGH:
            return 12  # 1 year
        elif vulnerability_level == VulnerabilityLevel.MODERATE:
            return 24  # 2 years
        else:
            return None  # No immediate crisis expected
    
    def _generate_strategic_implications(
        self,
        infrastructure_type: InfrastructureType,
        vulnerability_level: VulnerabilityLevel,
        risks: List[GeopoliticalRisk]
    ) -> List[str]:
        """Generate strategic implications of vulnerability assessment."""
        
        implications = []
        
        if vulnerability_level in [VulnerabilityLevel.CRITICAL, VulnerabilityLevel.HIGH]:
            implications.append(
                f"{infrastructure_type.value} faces severe dependency on single-source suppliers"
            )
        
        if GeopoliticalRisk.ECONOMIC_COERCION in risks:
            implications.append(
                "China could weaponize supply chain dominance for geopolitical leverage"
            )
        
        if GeopoliticalRisk.EXPORT_CONTROLS in risks:
            implications.append(
                "Export restrictions could halt production capacity in dependent nations"
            )
        
        if infrastructure_type == InfrastructureType.BATTERY_MANUFACTURING:
            implications.append(
                "EV transition vulnerable to supply disruption - strategic stockpiles needed"
            )
        
        if infrastructure_type == InfrastructureType.WIND_TURBINE_MANUFACTURING:
            implications.append(
                "Renewable energy targets constrained by rare earth magnet availability"
            )
        
        return implications
    
    def analyze_mineral_dependency(self, mineral: str) -> Optional[CriticalMineralDependency]:
        """Retrieve critical mineral dependency analysis."""
        for dep in self.mineral_dependencies:
            if dep.mineral.lower() == mineral.lower():
                return dep
        return None
    
    def analyze_stranded_assets(self, country: str) -> Optional[StrandedAssetRisk]:
        """Retrieve stranded asset risk analysis for country."""
        for risk in self.stranded_asset_risks:
            if risk.country.lower() == country.lower():
                return risk
        return None
    
    def get_china_dominance_assessment(self) -> Dict[str, float]:
        """Get overview of China's supply chain dominance across critical minerals."""
        return {
            dep.mineral: dep.china_control_percentage
            for dep in self.mineral_dependencies
        }
