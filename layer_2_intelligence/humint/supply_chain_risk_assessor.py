"""
Supply Chain Risk Assessor
Analyzes supply chain vulnerabilities and strategic dependencies in energy transition.

Based on: Scholten D. Handbooks On The Geopolitics of the Energy Transition 2023
Integration: Supply chain security analysis for strategic intelligence
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from enum import Enum
from datetime import datetime, timedelta


class SupplyChainRiskType(Enum):
    """Types of supply chain risks."""
    CONCENTRATION_RISK = "concentration_risk"  # Single supplier dominance
    GEOGRAPHIC_RISK = "geographic_risk"  # Regional concentration
    POLITICAL_RISK = "political_risk"  # Political instability
    TECHNOLOGY_RISK = "technology_risk"  # Technology lock-in
    CAPACITY_RISK = "capacity_risk"  # Insufficient production capacity
    QUALITY_RISK = "quality_risk"  # Quality/standards issues
    ENVIRONMENTAL_RISK = "environmental_risk"  # Environmental regulations
    LABOR_RISK = "labor_risk"  # Forced labor/ethics concerns
    TRANSPORT_RISK = "transport_risk"  # Logistics vulnerabilities
    PRICE_VOLATILITY_RISK = "price_volatility_risk"  # Price instability
    SOCIAL_LICENSE_RISK = "social_license_risk"  # Indigenous/community opposition
    WATER_SCARCITY_RISK = "water_scarcity_risk"  # Water resource constraints
    PERMITTING_RISK = "permitting_risk"  # Regulatory approval delays
    NATIONALIZATION_RISK = "nationalization_risk"  # Government seizure of assets


class MitigationStrategy(Enum):
    """Supply chain risk mitigation strategies."""
    DIVERSIFICATION = "diversification"  # Multiple suppliers
    STOCKPILING = "stockpiling"  # Strategic reserves
    DOMESTIC_PRODUCTION = "domestic_production"  # Onshoring/reshoring
    FRIENDLY_SHORING = "friendly_shoring"  # Allied nation sourcing
    SUBSTITUTION = "substitution"  # Alternative materials
    RECYCLING = "recycling"  # Circular economy
    TECHNOLOGY_DEVELOPMENT = "technology_development"  # R&D investment
    TRADE_AGREEMENTS = "trade_agreements"  # Bilateral/multilateral deals
    VERTICAL_INTEGRATION = "vertical_integration"  # Control supply chain
    EARLY_WARNING_SYSTEMS = "early_warning_systems"  # Monitoring/intelligence


class RiskSeverity(Enum):
    """Risk severity levels."""
    EXISTENTIAL = "existential"  # Could halt entire industry
    CRITICAL = "critical"  # Major disruption likely
    SEVERE = "severe"  # Significant impact
    MODERATE = "moderate"  # Manageable impact
    LOW = "low"  # Minor impact


@dataclass
class SupplyChainNode:
    """Individual node in supply chain."""
    node_id: str
    node_type: str  # exploration, extraction, processing, manufacturing, distribution
    resource: str
    location: str
    operator: str
    market_share: float  # 0-100
    production_capacity: int
    capacity_utilization: float  # 0-1
    technology_level: float  # 0-1 (low to high tech)
    political_stability_index: float  # 0-1
    environmental_compliance: bool
    labor_standards_compliance: bool
    water_intensity: Optional[float] = None  # Liters per kg of resource
    indigenous_land: bool = False  # Located on indigenous territory
    permitting_status: str = "operational"  # operational, pending, contested
    social_license_risk: float = 0.0  # 0-1 (community opposition level)
    environmental_opposition: bool = False  # Active environmental protests
    
    
@dataclass
class SupplyRoute:
    """Transportation route in supply chain."""
    route_id: str
    origin: str
    destination: str
    transport_mode: str  # sea, air, rail, road, pipeline
    distance_km: int
    transit_time_days: int
    chokepoint_vulnerabilities: List[str]  # Strait of Hormuz, etc.
    alternative_routes: List[str]
    cost_per_ton: float
    reliability_score: float  # 0-1


@dataclass
class ChokepointVulnerability:
    """Critical chokepoint in supply chain."""
    chokepoint_name: str
    location: str
    affected_resources: List[str]
    throughput_percentage: float  # % of global supply
    alternative_availability: bool
    militarization_risk: float  # 0-1
    closure_scenarios: List[str]
    economic_impact_usd_per_day: float


@dataclass
class SupplyChainRisk:
    """Identified risk in supply chain."""
    risk_type: SupplyChainRiskType
    severity: RiskSeverity
    affected_resources: List[str]
    probability: float  # 0-1
    impact_score: float  # 0-100
    time_horizon: str  # immediate, near-term, medium-term, long-term
    risk_description: str
    cascading_effects: List[str]
    early_warning_indicators: List[str]


@dataclass
class MitigationPlan:
    """Risk mitigation plan."""
    target_risk: SupplyChainRiskType
    strategies: List[MitigationStrategy]
    implementation_cost_usd: float
    implementation_timeline_months: int
    effectiveness_rating: float  # 0-1
    feasibility_rating: float  # 0-1
    resource_requirements: List[str]
    dependencies: List[str]
    success_metrics: List[str]


@dataclass
class SupplyChainAssessment:
    """Complete supply chain risk assessment."""
    resource: str
    assessment_date: datetime
    supply_chain_nodes: List[SupplyChainNode]
    supply_routes: List[SupplyRoute]
    identified_risks: List[SupplyChainRisk]
    chokepoints: List[ChokepointVulnerability]
    overall_risk_score: float  # 0-100
    resilience_score: float  # 0-100
    recommended_mitigations: List[MitigationPlan]
    strategic_recommendations: List[str]


class SupplyChainRiskAssessor:
    """
    Assesses supply chain risks in energy transition geopolitics.
    
    Focuses on:
    - Critical mineral supply chains (lithium, cobalt, rare earths)
    - China's supply chain dominance and weaponization potential
    - Transportation chokepoints and vulnerabilities
    - Mitigation strategies (stockpiling, friendly-shoring, substitution)
    - Strategic competition implications (US-China-EU)
    """
    
    def __init__(self):
        self.assessments: List[SupplyChainAssessment] = []
        self.known_chokepoints: List[ChokepointVulnerability] = []
        
        # Initialize critical chokepoints
        self._initialize_chokepoints()
    
    def _initialize_chokepoints(self):
        """Initialize known supply chain chokepoints."""
        
        # Strait of Malacca (China energy imports)
        self.known_chokepoints.append(ChokepointVulnerability(
            chokepoint_name="Strait of Malacca",
            location="Malaysia-Indonesia-Singapore",
            affected_resources=["oil", "lng", "coal", "manufactured_goods"],
            throughput_percentage=25.0,  # ~25% of global oil trade
            alternative_availability=True,  # Sunda Strait, Lombok Strait
            militarization_risk=0.4,
            closure_scenarios=[
                "military_conflict_taiwan",
                "piracy_escalation",
                "environmental_disaster"
            ],
            economic_impact_usd_per_day=1_000_000_000  # $1B/day
        ))
        
        # Taiwan Strait (semiconductor supply chain)
        self.known_chokepoints.append(ChokepointVulnerability(
            chokepoint_name="Taiwan Strait",
            location="Taiwan-China",
            affected_resources=["semiconductors", "electronics", "solar_panels"],
            throughput_percentage=90.0,  # Advanced semiconductors
            alternative_availability=False,  # No realistic alternatives
            militarization_risk=0.7,  # High tension
            closure_scenarios=[
                "china_taiwan_conflict",
                "naval_blockade",
                "missile_strikes"
            ],
            economic_impact_usd_per_day=5_000_000_000  # $5B/day
        ))
        
        # Democratic Republic of Congo (cobalt mining)
        self.known_chokepoints.append(ChokepointVulnerability(
            chokepoint_name="DRC Cobalt Mines",
            location="Democratic Republic of Congo",
            affected_resources=["cobalt"],
            throughput_percentage=70.0,  # 70% of global cobalt
            alternative_availability=True,  # But limited (Australia, Philippines)
            militarization_risk=0.6,
            closure_scenarios=[
                "civil_war_escalation",
                "mine_nationalization",
                "chinese_control_tightening",
                "environmental_regulations"
            ],
            economic_impact_usd_per_day=50_000_000  # $50M/day
        ))
        
        # China rare earth processing
        self.known_chokepoints.append(ChokepointVulnerability(
            chokepoint_name="China Rare Earth Processing",
            location="China (multiple provinces)",
            affected_resources=["rare_earth_elements", "neodymium", "dysprosium"],
            throughput_percentage=85.0,  # 85% of global processing
            alternative_availability=False,  # Very limited alternatives
            militarization_risk=0.5,
            closure_scenarios=[
                "export_restrictions",
                "technology_export_controls",
                "geopolitical_coercion",
                "environmental_crackdown"
            ],
            economic_impact_usd_per_day=100_000_000  # $100M/day
        ))
        
        # Lithium Triangle (Chile/Argentina/Bolivia)
        self.known_chokepoints.append(ChokepointVulnerability(
            chokepoint_name="Lithium Triangle",
            location="Chile-Argentina-Bolivia",
            affected_resources=["lithium"],
            throughput_percentage=55.0,  # 55% of global lithium reserves
            alternative_availability=True,  # Australia, Nevada
            militarization_risk=0.3,
            closure_scenarios=[
                "bolivia_nationalization",
                "chile_water_crisis",
                "argentina_political_instability",
                "lithium_cartel_formation"
            ],
            economic_impact_usd_per_day=30_000_000  # $30M/day
        ))
        
        # Thacker Pass (US domestic lithium)
        self.known_chokepoints.append(ChokepointVulnerability(
            chokepoint_name="Thacker Pass Lithium Mine",
            location="Nevada, United States",
            affected_resources=["lithium"],
            throughput_percentage=1.0,  # Small but strategically important for US
            alternative_availability=True,
            militarization_risk=0.0,
            closure_scenarios=[
                "indigenous_opposition_lawsuit",
                "environmental_permitting_delays",
                "water_rights_disputes",
                "political_opposition"
            ],
            economic_impact_usd_per_day=5_000_000  # $5M/day (US strategic impact higher)
        ))
    
    def assess_supply_chain(
        self,
        resource: str,
        target_country: str = "United States"
    ) -> SupplyChainAssessment:
        """
        Perform comprehensive supply chain risk assessment.
        
        Args:
            resource: Resource to assess (e.g., "lithium", "cobalt")
            target_country: Country perspective for assessment
            
        Returns:
            SupplyChainAssessment with risks and mitigations
        """
        
        # Map supply chain
        nodes = self._map_supply_chain_nodes(resource)
        routes = self._map_supply_routes(resource, target_country)
        
        # Identify risks
        risks = self._identify_risks(nodes, routes, resource)
        
        # Identify relevant chokepoints
        chokepoints = self._identify_chokepoints(resource, routes)
        
        # Calculate scores
        overall_risk = self._calculate_overall_risk(risks)
        resilience = self._calculate_resilience(nodes, routes, risks)
        
        # Generate mitigations
        mitigations = self._generate_mitigation_plans(risks, resource)
        
        # Strategic recommendations
        recommendations = self._generate_strategic_recommendations(
            resource, risks, overall_risk, resilience
        )
        
        assessment = SupplyChainAssessment(
            resource=resource,
            assessment_date=datetime.now(),
            supply_chain_nodes=nodes,
            supply_routes=routes,
            identified_risks=risks,
            chokepoints=chokepoints,
            overall_risk_score=overall_risk,
            resilience_score=resilience,
            recommended_mitigations=mitigations,
            strategic_recommendations=recommendations
        )
        
        self.assessments.append(assessment)
        return assessment
    
    def _map_supply_chain_nodes(self, resource: str) -> List[SupplyChainNode]:
        """Map supply chain nodes for resource."""
        
        if resource.lower() == "lithium":
            return [
                # Extraction (Australia dominates)
                SupplyChainNode(
                    node_id="lithium_extraction_australia",
                    node_type="extraction",
                    resource="lithium_spodumene_ore",
                    location="Western Australia (Greenbushes, Pilbara)",
                    operator="Multiple (Albemarle, Tianqi, IGO)",
                    market_share=52.0,
                    production_capacity=180000,  # tonnes/year
                    capacity_utilization=0.85,
                    technology_level=0.8,
                    political_stability_index=0.9,
                    environmental_compliance=True,
                    labor_standards_compliance=True,
                    water_intensity=500.0,  # Liters per kg (spodumene less water-intensive)
                    indigenous_land=True,  # Aboriginal land rights considerations
                    permitting_status="operational",
                    social_license_risk=0.2,
                    environmental_opposition=False
                ),
                # Extraction (Lithium Triangle - Chile)
                SupplyChainNode(
                    node_id="lithium_extraction_chile",
                    node_type="extraction",
                    resource="lithium_brine",
                    location="Atacama Desert, Chile",
                    operator="SQM, Albemarle",
                    market_share=28.0,
                    production_capacity=100000,  # tonnes/year
                    capacity_utilization=0.90,
                    technology_level=0.7,
                    political_stability_index=0.8,
                    environmental_compliance=False,  # Water scarcity issues
                    labor_standards_compliance=True,
                    water_intensity=2000.0,  # Very water-intensive (evaporation ponds)
                    indigenous_land=True,  # Indigenous communities affected
                    permitting_status="operational",
                    social_license_risk=0.6,  # Water conflicts with communities
                    environmental_opposition=True  # Water scarcity protests
                ),
                # Extraction (Lithium Triangle - Bolivia)
                SupplyChainNode(
                    node_id="lithium_extraction_bolivia",
                    node_type="extraction",
                    resource="lithium_brine",
                    location="Uyuni Salt Flats, Bolivia",
                    operator="YLB (state-owned)",
                    market_share=0.5,  # Potential, not realized
                    production_capacity=5000,  # Very limited current production
                    capacity_utilization=0.10,  # Mostly undeveloped
                    technology_level=0.4,  # Technology challenges
                    political_stability_index=0.5,  # Political instability
                    environmental_compliance=False,
                    labor_standards_compliance=False,
                    water_intensity=2000.0,
                    indigenous_land=True,
                    permitting_status="pending",
                    social_license_risk=0.5,
                    environmental_opposition=False
                ),
                # Extraction (US - Thacker Pass)
                SupplyChainNode(
                    node_id="lithium_extraction_thacker_pass_nevada",
                    node_type="extraction",
                    resource="lithium_clay",
                    location="Thacker Pass, Nevada, United States",
                    operator="Lithium Americas",
                    market_share=0.0,  # Not yet operational
                    production_capacity=40000,  # Planned capacity
                    capacity_utilization=0.0,  # Not operational
                    technology_level=0.8,
                    political_stability_index=0.95,
                    environmental_compliance=True,
                    labor_standards_compliance=True,
                    water_intensity=1500.0,
                    indigenous_land=True,  # Paiute-Shoshone sacred site
                    permitting_status="contested",  # Legal challenges
                    social_license_risk=0.8,  # Strong indigenous opposition
                    environmental_opposition=True  # Active lawsuits
                ),
                # Processing (China dominates)
                SupplyChainNode(
                    node_id="lithium_processing_china",
                    node_type="processing",
                    resource="lithium_hydroxide",
                    location="China (Jiangxi, Sichuan)",
                    operator="Chinese state-backed companies",
                    market_share=65.0,
                    production_capacity=500000,  # tonnes/year
                    capacity_utilization=0.90,
                    technology_level=0.9,
                    political_stability_index=0.8,
                    environmental_compliance=False,  # Lower standards
                    labor_standards_compliance=False,
                    water_intensity=800.0,
                    indigenous_land=False,
                    permitting_status="operational",
                    social_license_risk=0.1,
                    environmental_opposition=False
                ),
                # Battery manufacturing (China dominates)
                SupplyChainNode(
                    node_id="battery_manufacturing_china",
                    node_type="manufacturing",
                    resource="lithium_ion_batteries",
                    location="China (multiple provinces)",
                    operator="CATL, BYD, etc.",
                    market_share=76.0,
                    production_capacity=800,  # GWh/year
                    capacity_utilization=0.85,
                    technology_level=0.95,
                    political_stability_index=0.8,
                    environmental_compliance=False,
                    labor_standards_compliance=False,
                    water_intensity=50.0,
                    indigenous_land=False,
                    permitting_status="operational",
                    social_license_risk=0.1,
                    environmental_opposition=False
                )
            ]
        
        elif resource.lower() == "cobalt":
            return [
                # Mining (DRC dominates)
                SupplyChainNode(
                    node_id="cobalt_mining_drc",
                    node_type="mining",
                    resource="cobalt_ore",
                    location="Democratic Republic of Congo",
                    operator="Chinese companies (Glencore, etc.)",
                    market_share=70.0,
                    production_capacity=140000,  # tonnes/year
                    capacity_utilization=0.80,
                    technology_level=0.4,  # Artisanal mining
                    political_stability_index=0.3,  # Very unstable
                    environmental_compliance=False,
                    labor_standards_compliance=False  # Child labor concerns
                ),
                # Processing (China dominates)
                SupplyChainNode(
                    node_id="cobalt_processing_china",
                    node_type="processing",
                    resource="refined_cobalt",
                    location="China",
                    operator="Chinese companies",
                    market_share=70.0,
                    production_capacity=100000,  # tonnes/year
                    capacity_utilization=0.85,
                    technology_level=0.85,
                    political_stability_index=0.8,
                    environmental_compliance=False,
                    labor_standards_compliance=False
                )
            ]
        
        elif resource.lower() == "rare_earths":
            return [
                # Mining (China dominates)
                SupplyChainNode(
                    node_id="rare_earth_mining_china",
                    node_type="mining",
                    resource="rare_earth_ores",
                    location="Inner Mongolia, Jiangxi",
                    operator="Chinese state companies",
                    market_share=60.0,
                    production_capacity=140000,  # tonnes/year
                    capacity_utilization=0.75,
                    technology_level=0.7,
                    political_stability_index=0.8,
                    environmental_compliance=False,
                    labor_standards_compliance=False
                ),
                # Processing (China near-monopoly)
                SupplyChainNode(
                    node_id="rare_earth_processing_china",
                    node_type="processing",
                    resource="rare_earth_oxides",
                    location="China",
                    operator="Chinese state companies",
                    market_share=85.0,
                    production_capacity=120000,  # tonnes/year
                    capacity_utilization=0.85,
                    technology_level=0.9,
                    political_stability_index=0.8,
                    environmental_compliance=False,
                    labor_standards_compliance=False
                ),
                # Magnet production (China near-monopoly)
                SupplyChainNode(
                    node_id="neodymium_magnet_china",
                    node_type="manufacturing",
                    resource="neodymium_magnets",
                    location="China",
                    operator="Chinese companies",
                    market_share=90.0,
                    production_capacity=50000,  # tonnes/year
                    capacity_utilization=0.90,
                    technology_level=0.95,
                    political_stability_index=0.8,
                    environmental_compliance=False,
                    labor_standards_compliance=False
                )
            ]
        
        elif resource.lower() == "copper":
            return [
                # Extraction (Chile dominates)
                SupplyChainNode(
                    node_id="copper_extraction_chile",
                    node_type="extraction",
                    resource="copper_ore",
                    location="Chile (Escondida, Chuquicamata)",
                    operator="BHP, Codelco (state-owned)",
                    market_share=28.0,  # Chile = 28% global production
                    production_capacity=5_700_000,  # tonnes/year
                    capacity_utilization=0.85,
                    technology_level=0.8,
                    political_stability_index=0.8,
                    environmental_compliance=True,
                    labor_standards_compliance=True,
                    water_intensity=3000.0,  # Very water-intensive in desert
                    indigenous_land=False,
                    permitting_status="operational",
                    social_license_risk=0.4,  # Water conflicts
                    environmental_opposition=True
                ),
                # Extraction (Resolution Copper - Arizona)
                SupplyChainNode(
                    node_id="copper_extraction_resolution_arizona",
                    node_type="extraction",
                    resource="copper_ore",
                    location="Oak Flat (Chi'chil Bildagoteel), Arizona, United States",
                    operator="Rio Tinto, BHP",
                    market_share=0.0,  # Not yet operational
                    production_capacity=400_000,  # Planned capacity
                    capacity_utilization=0.0,
                    technology_level=0.9,
                    political_stability_index=0.95,
                    environmental_compliance=True,
                    labor_standards_compliance=True,
                    water_intensity=2500.0,
                    indigenous_land=True,  # Apache sacred site
                    permitting_status="contested",  # Wendsler Nosie opposition
                    social_license_risk=0.9,  # Apache Stronghold resistance
                    environmental_opposition=True
                ),
                # Refining (China dominates)
                SupplyChainNode(
                    node_id="copper_refining_china",
                    node_type="processing",
                    resource="refined_copper",
                    location="China",
                    operator="Chinese state companies",
                    market_share=40.0,  # China = 40% global refining
                    production_capacity=10_000_000,  # tonnes/year
                    capacity_utilization=0.88,
                    technology_level=0.85,
                    political_stability_index=0.8,
                    environmental_compliance=False,
                    labor_standards_compliance=False
                )
            ]
        
        else:
            return []
    
    def _map_supply_routes(self, resource: str, target_country: str) -> List[SupplyRoute]:
        """Map transportation routes for resource supply."""
        
        if resource.lower() == "lithium" and target_country == "United States":
            return [
                SupplyRoute(
                    route_id="australia_to_china_lithium",
                    origin="Western Australia",
                    destination="China ports",
                    transport_mode="sea",
                    distance_km=5800,
                    transit_time_days=14,
                    chokepoint_vulnerabilities=["Strait of Malacca"],
                    alternative_routes=["Sunda Strait", "Lombok Strait"],
                    cost_per_ton=50.0,
                    reliability_score=0.85
                ),
                SupplyRoute(
                    route_id="china_to_us_batteries",
                    origin="China ports",
                    destination="US West Coast",
                    transport_mode="sea",
                    distance_km=10000,
                    transit_time_days=21,
                    chokepoint_vulnerabilities=["South China Sea"],
                    alternative_routes=["Air freight (expensive)"],
                    cost_per_ton=80.0,
                    reliability_score=0.75
                )
            ]
        
        return []
    
    def _identify_risks(
        self,
        nodes: List[SupplyChainNode],
        routes: List[SupplyRoute],
        resource: str
    ) -> List[SupplyChainRisk]:
        """Identify supply chain risks."""
        
        risks = []
        
        # Check for concentration risks
        for node in nodes:
            if node.market_share > 60:
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.CONCENTRATION_RISK,
                    severity=RiskSeverity.CRITICAL if node.market_share > 80 else RiskSeverity.SEVERE,
                    affected_resources=[resource],
                    probability=0.8,
                    impact_score=85.0 if node.market_share > 80 else 70.0,
                    time_horizon="immediate",
                    risk_description=f"{node.operator} controls {node.market_share}% of {node.node_type}",
                    cascading_effects=[
                        "price_manipulation_possible",
                        "export_restrictions_vulnerability",
                        "supply_disruption_catastrophic"
                    ],
                    early_warning_indicators=[
                        "export_quota_announcements",
                        "regulatory_changes",
                        "geopolitical_tensions"
                    ]
                ))
            
            # Political risk
            if node.political_stability_index < 0.5:
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.POLITICAL_RISK,
                    severity=RiskSeverity.SEVERE,
                    affected_resources=[resource],
                    probability=0.6,
                    impact_score=75.0,
                    time_horizon="near-term",
                    risk_description=f"Political instability in {node.location}",
                    cascading_effects=[
                        "production_disruption",
                        "nationalization_risk",
                        "supply_interruption"
                    ],
                    early_warning_indicators=[
                        "civil_unrest",
                        "government_changes",
                        "policy_shifts"
                    ]
                ))
            
            # Labor/environmental risk
            if not node.labor_standards_compliance:
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.LABOR_RISK,
                    severity=RiskSeverity.MODERATE,
                    affected_resources=[resource],
                    probability=0.7,
                    impact_score=50.0,
                    time_horizon="medium-term",
                    risk_description=f"Labor standards violations in {node.location}",
                    cascading_effects=[
                        "sanctions_exposure",
                        "reputational_damage",
                        "import_restrictions"
                    ],
                    early_warning_indicators=[
                        "human_rights_investigations",
                        "NGO_reports",
                        "media_exposure"
                    ]
                ))
            
            # Social license risk (indigenous/community opposition)
            if node.social_license_risk > 0.6:
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.SOCIAL_LICENSE_RISK,
                    severity=RiskSeverity.SEVERE if node.social_license_risk > 0.8 else RiskSeverity.MODERATE,
                    affected_resources=[resource],
                    probability=node.social_license_risk,
                    impact_score=70.0 if node.social_license_risk > 0.8 else 50.0,
                    time_horizon="immediate",
                    risk_description=f"Indigenous/community opposition in {node.location}",
                    cascading_effects=[
                        "project_cancellation",
                        "permitting_delays",
                        "litigation_costs",
                        "reputational_damage"
                    ],
                    early_warning_indicators=[
                        "protest_activity",
                        "lawsuit_filings",
                        "media_campaigns",
                        "political_pressure"
                    ]
                ))
            
            # Water scarcity risk
            if node.water_intensity and node.water_intensity > 1500.0:
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.WATER_SCARCITY_RISK,
                    severity=RiskSeverity.SEVERE,
                    affected_resources=[resource],
                    probability=0.6,
                    impact_score=65.0,
                    time_horizon="near-term",
                    risk_description=f"High water intensity ({node.water_intensity} L/kg) in {node.location}",
                    cascading_effects=[
                        "community_water_conflicts",
                        "environmental_restrictions",
                        "production_curtailment",
                        "regulatory_shutdown"
                    ],
                    early_warning_indicators=[
                        "drought_conditions",
                        "water_permit_disputes",
                        "community_protests",
                        "environmental_assessments"
                    ]
                ))
            
            # Permitting risk
            if node.permitting_status == "contested" or node.permitting_status == "pending":
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.PERMITTING_RISK,
                    severity=RiskSeverity.CRITICAL if node.permitting_status == "contested" else RiskSeverity.MODERATE,
                    affected_resources=[resource],
                    probability=0.7 if node.permitting_status == "contested" else 0.4,
                    impact_score=60.0,
                    time_horizon="long-term",
                    risk_description=f"Permitting {node.permitting_status} in {node.location} - delays of 10+ years possible",
                    cascading_effects=[
                        "project_timeline_delays",
                        "cost_overruns",
                        "investment_uncertainty",
                        "alternative_supplier_advantage"
                    ],
                    early_warning_indicators=[
                        "legal_challenges",
                        "regulatory_reviews",
                        "political_opposition",
                        "environmental_impact_studies"
                    ]
                ))
            
            # Nationalization risk (political instability + state interest)
            if node.political_stability_index < 0.6 and "state" not in node.operator.lower():
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.NATIONALIZATION_RISK,
                    severity=RiskSeverity.CRITICAL,
                    affected_resources=[resource],
                    probability=0.3,
                    impact_score=80.0,
                    time_horizon="medium-term",
                    risk_description=f"Nationalization risk in {node.location} - government seizure potential",
                    cascading_effects=[
                        "asset_seizure",
                        "contract_cancellation",
                        "supply_disruption",
                        "investor_exodus"
                    ],
                    early_warning_indicators=[
                        "political_rhetoric",
                        "resource_nationalism_policies",
                        "government_changes",
                        "economic_crisis"
                    ]
                ))
        
        # Transportation risks
        for route in routes:
            if route.chokepoint_vulnerabilities:
                risks.append(SupplyChainRisk(
                    risk_type=SupplyChainRiskType.TRANSPORT_RISK,
                    severity=RiskSeverity.SEVERE,
                    affected_resources=[resource],
                    probability=0.4,
                    impact_score=70.0,
                    time_horizon="immediate",
                    risk_description=f"Chokepoint vulnerabilities: {', '.join(route.chokepoint_vulnerabilities)}",
                    cascading_effects=[
                        "delivery_delays",
                        "cost_increases",
                        "supply_interruption"
                    ],
                    early_warning_indicators=[
                        "geopolitical_tensions",
                        "military_exercises",
                        "piracy_reports"
                    ]
                ))
        
        return risks
    
    def _identify_chokepoints(
        self,
        resource: str,
        routes: List[SupplyRoute]
    ) -> List[ChokepointVulnerability]:
        """Identify relevant chokepoints for resource."""
        
        relevant_chokepoints = []
        
        for route in routes:
            for chokepoint_name in route.chokepoint_vulnerabilities:
                for known_chokepoint in self.known_chokepoints:
                    if chokepoint_name.lower() in known_chokepoint.chokepoint_name.lower():
                        if resource in known_chokepoint.affected_resources or \
                           any(resource in r for r in known_chokepoint.affected_resources):
                            relevant_chokepoints.append(known_chokepoint)
        
        return relevant_chokepoints
    
    def _calculate_overall_risk(self, risks: List[SupplyChainRisk]) -> float:
        """Calculate overall risk score."""
        
        if not risks:
            return 0.0
        
        # Weight by severity and probability
        severity_weights = {
            RiskSeverity.EXISTENTIAL: 1.0,
            RiskSeverity.CRITICAL: 0.9,
            RiskSeverity.SEVERE: 0.7,
            RiskSeverity.MODERATE: 0.5,
            RiskSeverity.LOW: 0.3
        }
        
        weighted_scores = [
            risk.impact_score * risk.probability * severity_weights[risk.severity]
            for risk in risks
        ]
        
        overall = sum(weighted_scores) / len(risks)
        return round(min(overall, 100.0), 1)
    
    def _calculate_resilience(
        self,
        nodes: List[SupplyChainNode],
        routes: List[SupplyRoute],
        risks: List[SupplyChainRisk]
    ) -> float:
        """Calculate supply chain resilience score."""
        
        # Start with base resilience
        resilience = 100.0
        
        # Penalize for high concentration
        for node in nodes:
            if node.market_share > 60:
                resilience -= (node.market_share - 60) * 0.5
        
        # Penalize for political instability
        avg_stability = sum(n.political_stability_index for n in nodes) / len(nodes) if nodes else 1.0
        resilience *= avg_stability
        
        # Penalize for critical/severe risks
        critical_risks = sum(1 for r in risks if r.severity in [RiskSeverity.CRITICAL, RiskSeverity.EXISTENTIAL])
        resilience -= critical_risks * 10
        
        # Reward for alternative routes
        if routes:
            avg_alternatives = sum(len(r.alternative_routes) for r in routes) / len(routes)
            resilience += avg_alternatives * 5
        
        return round(max(min(resilience, 100.0), 0.0), 1)
    
    def _generate_mitigation_plans(
        self,
        risks: List[SupplyChainRisk],
        resource: str
    ) -> List[MitigationPlan]:
        """Generate risk mitigation plans."""
        
        plans = []
        
        # Address concentration risks
        concentration_risks = [r for r in risks if r.risk_type == SupplyChainRiskType.CONCENTRATION_RISK]
        if concentration_risks:
            plans.append(MitigationPlan(
                target_risk=SupplyChainRiskType.CONCENTRATION_RISK,
                strategies=[
                    MitigationStrategy.DIVERSIFICATION,
                    MitigationStrategy.FRIENDLY_SHORING,
                    MitigationStrategy.DOMESTIC_PRODUCTION,
                    MitigationStrategy.STOCKPILING
                ],
                implementation_cost_usd=5_000_000_000,  # $5B
                implementation_timeline_months=60,  # 5 years
                effectiveness_rating=0.75,
                feasibility_rating=0.6,
                resource_requirements=[
                    "government_funding",
                    "private_sector_investment",
                    "technology_transfer",
                    "skilled_workforce"
                ],
                dependencies=[
                    "allied_nation_cooperation",
                    "regulatory_support",
                    "market_demand_guarantee"
                ],
                success_metrics=[
                    "reduce_single_source_dependency_below_40_percent",
                    "establish_6_month_strategic_reserve",
                    "develop_domestic_processing_capacity"
                ]
            ))
        
        # Address political risks
        political_risks = [r for r in risks if r.risk_type == SupplyChainRiskType.POLITICAL_RISK]
        if political_risks:
            plans.append(MitigationPlan(
                target_risk=SupplyChainRiskType.POLITICAL_RISK,
                strategies=[
                    MitigationStrategy.DIVERSIFICATION,
                    MitigationStrategy.EARLY_WARNING_SYSTEMS,
                    MitigationStrategy.STOCKPILING
                ],
                implementation_cost_usd=500_000_000,  # $500M
                implementation_timeline_months=24,  # 2 years
                effectiveness_rating=0.6,
                feasibility_rating=0.8,
                resource_requirements=[
                    "intelligence_capabilities",
                    "diplomatic_engagement",
                    "storage_infrastructure"
                ],
                dependencies=[
                    "stable_alternative_suppliers",
                    "transport_infrastructure"
                ],
                success_metrics=[
                    "diversify_to_3_plus_countries",
                    "establish_90_day_reserve",
                    "implement_risk_monitoring"
                ]
            ))
        
        # Address transport risks
        transport_risks = [r for r in risks if r.risk_type == SupplyChainRiskType.TRANSPORT_RISK]
        if transport_risks:
            plans.append(MitigationPlan(
                target_risk=SupplyChainRiskType.TRANSPORT_RISK,
                strategies=[
                    MitigationStrategy.DIVERSIFICATION,
                    MitigationStrategy.STOCKPILING,
                    MitigationStrategy.EARLY_WARNING_SYSTEMS
                ],
                implementation_cost_usd=1_000_000_000,  # $1B
                implementation_timeline_months=36,  # 3 years
                effectiveness_rating=0.7,
                feasibility_rating=0.7,
                resource_requirements=[
                    "alternative_shipping_routes",
                    "strategic_storage_facilities",
                    "intelligence_on_chokepoints"
                ],
                dependencies=[
                    "allied_naval_presence",
                    "diplomatic_relations"
                ],
                success_metrics=[
                    "identify_3_plus_alternative_routes",
                    "maintain_120_day_reserve",
                    "real_time_chokepoint_monitoring"
                ]
            ))
        
        return plans
    
    def _generate_strategic_recommendations(
        self,
        resource: str,
        risks: List[SupplyChainRisk],
        overall_risk: float,
        resilience: float
    ) -> List[str]:
        """Generate strategic recommendations."""
        
        recommendations = []
        
        if overall_risk > 70:
            recommendations.append(
                f"URGENT: {resource} supply chain faces critical risks - immediate action required"
            )
        
        if resilience < 40:
            recommendations.append(
                f"Supply chain resilience dangerously low ({resilience}/100) - diversification essential"
            )
        
        # Check for China dependency
        concentration_risks = [r for r in risks if r.risk_type == SupplyChainRiskType.CONCENTRATION_RISK]
        if concentration_risks:
            recommendations.append(
                "China supply chain dominance creates economic coercion vulnerability"
            )
            recommendations.append(
                "Recommend: Establish domestic/allied processing capacity within 5 years"
            )
            recommendations.append(
                "Recommend: Build 6-month strategic reserve to buffer disruptions"
            )
        
        # Check for political instability
        political_risks = [r for r in risks if r.risk_type == SupplyChainRiskType.POLITICAL_RISK]
        if political_risks:
            recommendations.append(
                "Political instability in source countries threatens supply security"
            )
            recommendations.append(
                "Recommend: Diversify to stable democracies (friendly-shoring)"
            )
        
        # Labor/environmental risks
        labor_risks = [r for r in risks if r.risk_type == SupplyChainRiskType.LABOR_RISK]
        if labor_risks:
            recommendations.append(
                "Labor standards violations create sanctions/reputational risk"
            )
            recommendations.append(
                "Recommend: Implement ethical sourcing requirements and audits"
            )
        
        return recommendations
