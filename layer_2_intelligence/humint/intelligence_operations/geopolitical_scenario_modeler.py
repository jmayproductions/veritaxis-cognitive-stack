"""
Geopolitical Scenario Modeler
Models strategic competition scenarios in energy transition geopolitics.

Based on: Scholten D. Handbooks On The Geopolitics of the Energy Transition 2023
Integration: Scenario planning for strategic intelligence and wargaming
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from enum import Enum
from datetime import datetime, timedelta


class ScenarioType(Enum):
    """Types of geopolitical scenarios."""
    CHINA_EXPORT_RESTRICTIONS = "china_export_restrictions"
    TAIWAN_CONFLICT = "taiwan_conflict"
    MIDDLE_EAST_INSTABILITY = "middle_east_instability"
    RUSSIA_SANCTIONS_ESCALATION = "russia_sanctions_escalation"
    CRITICAL_MINERAL_SHORTAGE = "critical_mineral_shortage"
    TECHNOLOGY_DECOUPLING = "technology_decoupling"
    CLIMATE_EMERGENCY_ACCELERATION = "climate_emergency_acceleration"
    FOSSIL_FUEL_STRANDED_ASSETS = "fossil_fuel_stranded_assets"
    EU_ENERGY_CRISIS = "eu_energy_crisis"
    INDIA_CHINA_BORDER_CONFLICT = "india_china_border_conflict"
    BOLIVIA_LITHIUM_NATIONALIZATION = "bolivia_lithium_nationalization"
    THACKER_PASS_CANCELLATION = "thacker_pass_cancellation"
    CHILE_WATER_CRISIS = "chile_water_crisis"
    RESOLUTION_COPPER_OPPOSITION = "resolution_copper_opposition"


class ActorType(Enum):
    """Types of strategic actors."""
    NATION_STATE = "nation_state"
    REGIONAL_BLOC = "regional_bloc"  # EU, ASEAN, etc.
    CORPORATION = "corporation"
    INTERNATIONAL_ORGANIZATION = "international_organization"  # UN, WTO, etc.
    NON_STATE_ACTOR = "non_state_actor"  # Militant groups, etc.


class EventType(Enum):
    """Types of events in scenarios."""
    POLICY_CHANGE = "policy_change"
    MILITARY_ACTION = "military_action"
    ECONOMIC_SANCTION = "economic_sanction"
    TECHNOLOGY_BREAKTHROUGH = "technology_breakthrough"
    SUPPLY_DISRUPTION = "supply_disruption"
    POLITICAL_CRISIS = "political_crisis"
    ENVIRONMENTAL_DISASTER = "environmental_disaster"
    MARKET_SHOCK = "market_shock"
    ALLIANCE_SHIFT = "alliance_shift"
    INFRASTRUCTURE_ATTACK = "infrastructure_attack"


class OutcomeCategory(Enum):
    """Outcome categories for scenarios."""
    ECONOMIC_IMPACT = "economic_impact"
    SECURITY_IMPACT = "security_impact"
    ENVIRONMENTAL_IMPACT = "environmental_impact"
    TECHNOLOGICAL_IMPACT = "technological_impact"
    DIPLOMATIC_IMPACT = "diplomatic_impact"
    HUMANITARIAN_IMPACT = "humanitarian_impact"


@dataclass
class Actor:
    """Strategic actor in geopolitical scenario."""
    name: str
    actor_type: ActorType
    capabilities: List[str]
    interests: List[str]
    vulnerabilities: List[str]
    strategic_goals: List[str]
    alliances: List[str]
    adversaries: List[str]
    
    
@dataclass
class Event:
    """Event in scenario timeline."""
    event_id: str
    event_type: EventType
    timestamp_days: int  # Days from scenario start
    actor: str
    target: Optional[str]
    description: str
    triggers: List[str]  # What caused this event
    immediate_effects: List[str]
    probability: float  # 0-1


@dataclass
class Outcome:
    """Outcome of scenario."""
    category: OutcomeCategory
    description: str
    affected_actors: List[str]
    severity: float  # 0-1 (minimal to catastrophic)
    timeframe: str  # immediate, short-term, medium-term, long-term
    reversibility: float  # 0-1 (irreversible to easily reversed)
    cascading_effects: List[str]


@dataclass
class ScenarioPath:
    """Possible path through scenario."""
    path_id: str
    description: str
    events: List[Event]
    probability: float  # 0-1
    outcomes: List[Outcome]
    total_severity: float  # 0-100
    strategic_implications: List[str]


@dataclass
class Scenario:
    """Complete geopolitical scenario."""
    scenario_id: str
    scenario_type: ScenarioType
    name: str
    description: str
    actors: List[Actor]
    trigger_event: Event
    timeline_days: int
    possible_paths: List[ScenarioPath]
    most_likely_path: Optional[ScenarioPath]
    best_case_path: Optional[ScenarioPath]
    worst_case_path: Optional[ScenarioPath]
    probability: float  # 0-1
    created_date: datetime
    mitigation_strategies: List[str]
    intelligence_requirements: List[str]


class GeopoliticalScenarioModeler:
    """
    Models geopolitical scenarios in energy transition context.
    
    Focuses on:
    - China rare earth export restrictions (weaponization)
    - Taiwan conflict impact on semiconductor/solar supply chains
    - Middle East fossil fuel stranded assets and instability
    - US-China strategic competition over critical minerals
    - EU energy security vulnerabilities
    - Technology decoupling scenarios
    """
    
    def __init__(self):
        self.scenarios: List[Scenario] = []
        self.actors: Dict[str, Actor] = {}
        
        # Initialize key actors
        self._initialize_actors()
    
    def _initialize_actors(self):
        """Initialize key strategic actors."""
        
        # China
        self.actors["China"] = Actor(
            name="China",
            actor_type=ActorType.NATION_STATE,
            capabilities=[
                "rare_earth_processing_monopoly_85_percent",
                "battery_manufacturing_dominance_76_percent",
                "solar_panel_production_80_percent",
                "critical_mineral_processing_control",
                "largest_ev_market",
                "belt_and_road_initiative",
                "military_modernization"
            ],
            interests=[
                "maintain_technology_leadership",
                "secure_energy_supply",
                "reunify_taiwan",
                "expand_regional_influence",
                "challenge_us_hegemony"
            ],
            vulnerabilities=[
                "energy_import_dependency_malacca_strait",
                "demographic_decline",
                "debt_levels",
                "environmental_degradation",
                "taiwan_independence_movement"
            ],
            strategic_goals=[
                "become_global_clean_energy_leader",
                "dominate_ev_supply_chain",
                "secure_critical_mineral_sources",
                "reduce_us_dollar_dependency"
            ],
            alliances=["Russia", "Pakistan", "Iran"],
            adversaries=["United States", "India", "Japan", "Australia"]
        )
        
        # United States
        self.actors["United States"] = Actor(
            name="United States",
            actor_type=ActorType.NATION_STATE,
            capabilities=[
                "military_supremacy",
                "technology_innovation",
                "financial_system_control",
                "alliance_network",
                "energy_self_sufficiency",
                "space_capabilities"
            ],
            interests=[
                "maintain_global_hegemony",
                "contain_china_rise",
                "secure_critical_mineral_supply",
                "protect_taiwan",
                "energy_security"
            ],
            vulnerabilities=[
                "critical_mineral_import_dependency",
                "china_supply_chain_dependency",
                "political_polarization",
                "deficit_spending",
                "infrastructure_decay"
            ],
            strategic_goals=[
                "rebuild_domestic_manufacturing",
                "secure_critical_mineral_supply_chains",
                "maintain_semiconductor_leadership",
                "counter_china_influence"
            ],
            alliances=["EU", "Japan", "South Korea", "Australia", "NATO"],
            adversaries=["China", "Russia", "Iran", "North Korea"]
        )
        
        # European Union
        self.actors["European Union"] = Actor(
            name="European Union",
            actor_type=ActorType.REGIONAL_BLOC,
            capabilities=[
                "regulatory_power",
                "large_market_size",
                "technology_standards_setting",
                "renewable_energy_deployment",
                "diplomatic_influence"
            ],
            interests=[
                "energy_independence",
                "climate_leadership",
                "strategic_autonomy",
                "economic_competitiveness"
            ],
            vulnerabilities=[
                "russia_gas_dependency",
                "china_critical_mineral_dependency",
                "fragmented_governance",
                "demographic_decline",
                "economic_stagnation"
            ],
            strategic_goals=[
                "achieve_carbon_neutrality_2050",
                "reduce_china_dependency",
                "secure_critical_raw_materials",
                "maintain_industrial_competitiveness"
            ],
            alliances=["United States", "NATO"],
            adversaries=["Russia"]
        )
        
        # Russia
        self.actors["Russia"] = Actor(
            name="Russia",
            actor_type=ActorType.NATION_STATE,
            capabilities=[
                "energy_exports_oil_gas",
                "nuclear_weapons",
                "cyber_capabilities",
                "disinformation_operations",
                "military_power"
            ],
            interests=[
                "maintain_energy_revenues",
                "prevent_nato_expansion",
                "restore_great_power_status",
                "support_fossil_fuel_demand"
            ],
            vulnerabilities=[
                "fossil_fuel_stranded_assets",
                "economic_sanctions",
                "demographic_decline",
                "technology_gap",
                "energy_transition_threat"
            ],
            strategic_goals=[
                "slow_energy_transition",
                "maintain_gas_exports_to_eu",
                "expand_asian_energy_markets",
                "undermine_western_cohesion"
            ],
            alliances=["China", "Iran", "Belarus"],
            adversaries=["United States", "EU", "NATO", "Ukraine"]
        )
        
        # Saudi Arabia
        self.actors["Saudi Arabia"] = Actor(
            name="Saudi Arabia",
            actor_type=ActorType.NATION_STATE,
            capabilities=[
                "oil_production_capacity",
                "opec_leadership",
                "sovereign_wealth_fund",
                "regional_military_power"
            ],
            interests=[
                "maximize_oil_revenues",
                "economic_diversification",
                "counter_iran",
                "maintain_regime_stability"
            ],
            vulnerabilities=[
                "oil_demand_peak_risk",
                "stranded_asset_exposure",
                "demographic_pressure",
                "regional_instability",
                "succession_risks"
            ],
            strategic_goals=[
                "vision_2030_diversification",
                "monetize_oil_reserves_before_demand_peak",
                "develop_renewable_energy_exports",
                "maintain_regional_influence"
            ],
            alliances=["United States", "UAE", "Egypt"],
            adversaries=["Iran", "Yemen Houthis"]
        )
        
        # Bolivia
        self.actors["Bolivia"] = Actor(
            name="Bolivia",
            actor_type=ActorType.NATION_STATE,
            capabilities=[
                "worlds_largest_lithium_reserves_21_million_tonnes",
                "uyuni_salt_flats",
                "resource_nationalism_history"
            ],
            interests=[
                "economic_development",
                "resource_sovereignty",
                "reduce_foreign_dependency",
                "indigenous_rights"
            ],
            vulnerabilities=[
                "political_instability_coups",
                "limited_technical_capacity",
                "landlocked_geography",
                "infrastructure_deficit"
            ],
            strategic_goals=[
                "develop_domestic_lithium_industry",
                "avoid_resource_curse",
                "maintain_state_control",
                "value_added_processing"
            ],
            alliances=["China", "Russia"],
            adversaries=["United States", "Chile", "multinational_corporations"]
        )
        
        # Chile
        self.actors["Chile"] = Actor(
            name="Chile",
            actor_type=ActorType.NATION_STATE,
            capabilities=[
                "lithium_production_28_percent_global",
                "atacama_desert_brine_deposits",
                "copper_production_28_percent_global",
                "stable_democracy"
            ],
            interests=[
                "economic_growth",
                "environmental_sustainability",
                "indigenous_rights",
                "water_security"
            ],
            vulnerabilities=[
                "water_scarcity_atacama_desert",
                "indigenous_community_conflicts",
                "environmental_opposition",
                "political_shifts_leftward"
            ],
            strategic_goals=[
                "maximize_lithium_revenues",
                "balance_extraction_environment",
                "indigenous_consultation",
                "value_added_processing"
            ],
            alliances=["United States", "Argentina"],
            adversaries=["Bolivia"]
        )
    
    def create_scenario(
        self,
        scenario_type: ScenarioType,
        custom_parameters: Optional[Dict] = None
    ) -> Scenario:
        """
        Create geopolitical scenario for analysis.
        
        Args:
            scenario_type: Type of scenario to model
            custom_parameters: Optional custom scenario parameters
            
        Returns:
            Complete Scenario with multiple paths
        """
        
        if scenario_type == ScenarioType.CHINA_EXPORT_RESTRICTIONS:
            return self._create_china_export_restriction_scenario()
        elif scenario_type == ScenarioType.TAIWAN_CONFLICT:
            return self._create_taiwan_conflict_scenario()
        elif scenario_type == ScenarioType.CRITICAL_MINERAL_SHORTAGE:
            return self._create_critical_mineral_shortage_scenario()
        elif scenario_type == ScenarioType.FOSSIL_FUEL_STRANDED_ASSETS:
            return self._create_stranded_assets_scenario()
        elif scenario_type == ScenarioType.BOLIVIA_LITHIUM_NATIONALIZATION:
            return self._create_bolivia_nationalization_scenario()
        elif scenario_type == ScenarioType.THACKER_PASS_CANCELLATION:
            return self._create_thacker_pass_cancellation_scenario()
        else:
            # Generic scenario template
            return self._create_generic_scenario(scenario_type)
    
    def _create_china_export_restriction_scenario(self) -> Scenario:
        """
        Scenario: China restricts rare earth exports as geopolitical weapon.
        
        Based on 2010 rare earth crisis and current strategic competition.
        """
        
        # Trigger event
        trigger = Event(
            event_id="china_rare_earth_export_ban",
            event_type=EventType.POLICY_CHANGE,
            timestamp_days=0,
            actor="China",
            target="United States",
            description="China announces export restrictions on rare earth elements to US/allies",
            triggers=[
                "taiwan_strait_tensions",
                "us_semiconductor_export_controls",
                "south_china_sea_dispute"
            ],
            immediate_effects=[
                "rare_earth_prices_spike_300_percent",
                "western_manufacturing_disruption",
                "supply_chain_panic"
            ],
            probability=0.4
        )
        
        # Path 1: Escalation
        escalation_events = [
            trigger,
            Event(
                event_id="us_retaliation",
                event_type=EventType.ECONOMIC_SANCTION,
                timestamp_days=7,
                actor="United States",
                target="China",
                description="US imposes sanctions on Chinese battery manufacturers",
                triggers=["china_rare_earth_export_ban"],
                immediate_effects=[
                    "china_ev_exports_disrupted",
                    "global_battery_shortage",
                    "supply_chain_decoupling_accelerates"
                ],
                probability=0.7
            ),
            Event(
                event_id="china_technology_theft_escalation",
                event_type=EventType.POLICY_CHANGE,
                timestamp_days=30,
                actor="China",
                target="Western corporations",
                description="China mandates technology transfer for market access",
                triggers=["us_retaliation"],
                immediate_effects=[
                    "western_companies_exit_china",
                    "supply_chain_bifurcation",
                    "technology_decoupling"
                ],
                probability=0.6
            )
        ]
        
        escalation_outcomes = [
            Outcome(
                category=OutcomeCategory.ECONOMIC_IMPACT,
                description="Global EV production falls 40% due to rare earth shortage",
                affected_actors=["United States", "European Union", "Japan"],
                severity=0.8,
                timeframe="short-term",
                reversibility=0.4,
                cascading_effects=[
                    "climate_targets_missed",
                    "renewable_energy_deployment_delayed",
                    "fossil_fuel_demand_sustained"
                ]
            ),
            Outcome(
                category=OutcomeCategory.SECURITY_IMPACT,
                description="US military readiness degraded by magnet shortage",
                affected_actors=["United States"],
                severity=0.7,
                timeframe="medium-term",
                reversibility=0.3,
                cascading_effects=[
                    "f35_production_halted",
                    "missile_production_delayed",
                    "strategic_vulnerability"
                ]
            ),
            Outcome(
                category=OutcomeCategory.TECHNOLOGICAL_IMPACT,
                description="Technology decoupling creates parallel supply chains",
                affected_actors=["China", "United States", "European Union"],
                severity=0.6,
                timeframe="long-term",
                reversibility=0.2,
                cascading_effects=[
                    "innovation_fragmentation",
                    "duplicate_infrastructure_costs",
                    "reduced_economies_of_scale"
                ]
            )
        ]
        
        escalation_path = ScenarioPath(
            path_id="escalation",
            description="Tit-for-tat retaliation leads to technology decoupling",
            events=escalation_events,
            probability=0.5,
            outcomes=escalation_outcomes,
            total_severity=75.0,
            strategic_implications=[
                "us_must_establish_domestic_rare_earth_processing_within_3_years",
                "strategic_rare_earth_reserve_essential",
                "allied_coordination_critical_australia_japan",
                "technology_decoupling_becomes_permanent_feature"
            ]
        )
        
        # Path 2: De-escalation
        deescalation_events = [
            trigger,
            Event(
                event_id="diplomatic_resolution",
                event_type=EventType.POLICY_CHANGE,
                timestamp_days=14,
                actor="United States",
                target="China",
                description="US-China negotiate rare earth trade agreement",
                triggers=["economic_pressure", "business_lobbying"],
                immediate_effects=[
                    "export_restrictions_partially_lifted",
                    "strategic_mineral_dialogue_established",
                    "temporary_stability"
                ],
                probability=0.4
            )
        ]
        
        deescalation_outcomes = [
            Outcome(
                category=OutcomeCategory.ECONOMIC_IMPACT,
                description="Supply chains stabilize but China leverage remains",
                affected_actors=["United States", "European Union", "China"],
                severity=0.4,
                timeframe="short-term",
                reversibility=0.7,
                cascading_effects=[
                    "continued_china_dependency",
                    "future_coercion_risk",
                    "diversification_efforts_accelerate"
                ]
            )
        ]
        
        deescalation_path = ScenarioPath(
            path_id="deescalation",
            description="Diplomatic resolution but structural vulnerability remains",
            events=deescalation_events,
            probability=0.3,
            outcomes=deescalation_outcomes,
            total_severity=40.0,
            strategic_implications=[
                "temporary_stability_masks_structural_vulnerability",
                "diversification_remains_strategic_imperative",
                "china_demonstrated_coercive_capability"
            ]
        )
        
        scenario = Scenario(
            scenario_id="china_rare_earth_restrictions_2025",
            scenario_type=ScenarioType.CHINA_EXPORT_RESTRICTIONS,
            name="China Rare Earth Export Restrictions",
            description="China weaponizes rare earth monopoly in response to US technology controls",
            actors=[
                self.actors["China"],
                self.actors["United States"],
                self.actors["European Union"]
            ],
            trigger_event=trigger,
            timeline_days=365,
            possible_paths=[escalation_path, deescalation_path],
            most_likely_path=escalation_path,
            best_case_path=deescalation_path,
            worst_case_path=escalation_path,
            probability=0.4,
            created_date=datetime.now(),
            mitigation_strategies=[
                "establish_domestic_rare_earth_processing_capacity",
                "build_6_month_strategic_reserve",
                "develop_rare_earth_free_magnet_alternatives",
                "coordinate_with_allies_australia_japan_canada",
                "invest_in_recycling_technology"
            ],
            intelligence_requirements=[
                "china_export_quota_monitoring",
                "rare_earth_price_tracking",
                "china_taiwan_tension_indicators",
                "alternative_supplier_capacity_assessment",
                "technology_breakthrough_monitoring"
            ]
        )
        
        self.scenarios.append(scenario)
        return scenario
    
    def _create_taiwan_conflict_scenario(self) -> Scenario:
        """
        Scenario: Military conflict over Taiwan disrupts semiconductor/solar supply chains.
        """
        
        trigger = Event(
            event_id="taiwan_invasion",
            event_type=EventType.MILITARY_ACTION,
            timestamp_days=0,
            actor="China",
            target="Taiwan",
            description="China launches military operation to reunify Taiwan",
            triggers=[
                "taiwan_independence_declaration",
                "us_military_presence_taiwan",
                "chinese_domestic_political_pressure"
            ],
            immediate_effects=[
                "semiconductor_production_halted",
                "taiwan_strait_closed",
                "us_military_intervention",
                "global_supply_chain_collapse"
            ],
            probability=0.2  # Low but catastrophic
        )
        
        worst_case_events = [
            trigger,
            Event(
                event_id="semiconductor_fab_destruction",
                event_type=EventType.INFRASTRUCTURE_ATTACK,
                timestamp_days=3,
                actor="China",
                target="Taiwan semiconductor fabs",
                description="TSMC fabs damaged in missile strikes",
                triggers=["taiwan_invasion"],
                immediate_effects=[
                    "90_percent_advanced_chip_production_offline",
                    "apple_nvidia_amd_production_halted",
                    "global_electronics_industry_collapse"
                ],
                probability=0.8
            ),
            Event(
                event_id="us_china_naval_conflict",
                event_type=EventType.MILITARY_ACTION,
                timestamp_days=7,
                actor="United States",
                target="China",
                description="US naval forces engage PLA Navy in Taiwan Strait",
                triggers=["taiwan_invasion"],
                immediate_effects=[
                    "shipping_disruption_asia_pacific",
                    "energy_supply_routes_threatened",
                    "risk_of_nuclear_escalation"
                ],
                probability=0.6
            )
        ]
        
        worst_case_outcomes = [
            Outcome(
                category=OutcomeCategory.ECONOMIC_IMPACT,
                description="Global GDP contracts 10% due to semiconductor shortage",
                affected_actors=["Global"],
                severity=0.95,
                timeframe="immediate",
                reversibility=0.1,  # Takes years to rebuild fabs
                cascading_effects=[
                    "electronics_production_collapse",
                    "automotive_industry_shutdown",
                    "ai_development_halted",
                    "military_hardware_production_disrupted",
                    "global_recession"
                ]
            ),
            Outcome(
                category=OutcomeCategory.SECURITY_IMPACT,
                description="US-China military conflict threatens nuclear escalation",
                affected_actors=["United States", "China", "Global"],
                severity=1.0,  # Existential
                timeframe="immediate",
                reversibility=0.0,
                cascading_effects=[
                    "nuclear_weapons_use_risk",
                    "global_alliance_system_collapse",
                    "international_order_breakdown"
                ]
            )
        ]
        
        worst_case_path = ScenarioPath(
            path_id="taiwan_conflict_worst_case",
            description="Military conflict destroys semiconductor fabs, triggers US-China war",
            events=worst_case_events,
            probability=0.15,
            outcomes=worst_case_outcomes,
            total_severity=95.0,
            strategic_implications=[
                "catastrophic_global_impact_semiconductor_dependency",
                "us_must_establish_domestic_advanced_semiconductor_production",
                "strategic_ambiguity_policy_failure",
                "china_invasion_prevention_top_strategic_priority"
            ]
        )
        
        scenario = Scenario(
            scenario_id="taiwan_conflict_2026",
            scenario_type=ScenarioType.TAIWAN_CONFLICT,
            name="Taiwan Strait Military Conflict",
            description="China-Taiwan military conflict disrupts critical semiconductor supply chain",
            actors=[
                self.actors["China"],
                self.actors["United States"],
                Actor(
                    name="Taiwan",
                    actor_type=ActorType.NATION_STATE,
                    capabilities=["advanced_semiconductor_manufacturing_90_percent_global"],
                    interests=["maintain_de_facto_independence"],
                    vulnerabilities=["military_inferiority_to_china"],
                    strategic_goals=["deter_chinese_invasion"],
                    alliances=["United States"],
                    adversaries=["China"]
                )
            ],
            trigger_event=trigger,
            timeline_days=180,
            possible_paths=[worst_case_path],
            most_likely_path=None,  # Hopefully doesn't happen
            best_case_path=None,
            worst_case_path=worst_case_path,
            probability=0.2,
            created_date=datetime.now(),
            mitigation_strategies=[
                "chips_act_domestic_semiconductor_production",
                "strategic_chip_stockpiling",
                "allied_semiconductor_capacity_japan_korea",
                "maintain_credible_deterrence",
                "reduce_tsmc_dependency_diversification"
            ],
            intelligence_requirements=[
                "pla_military_readiness_indicators",
                "taiwan_strait_naval_activity",
                "china_domestic_political_stability",
                "semiconductor_fab_resilience_assessment",
                "us_defense_commitments_monitoring"
            ]
        )
        
        self.scenarios.append(scenario)
        return scenario
    
    def _create_critical_mineral_shortage_scenario(self) -> Scenario:
        """Scenario: Global lithium shortage halts EV transition."""
        
        trigger = Event(
            event_id="lithium_supply_crisis",
            event_type=EventType.SUPPLY_DISRUPTION,
            timestamp_days=0,
            actor="Multiple",
            target="Global EV industry",
            description="Lithium demand growth (18%/year) outpaces supply expansion",
            triggers=[
                "ev_adoption_acceleration",
                "mining_project_delays",
                "water_scarcity_limiting_extraction"
            ],
            immediate_effects=[
                "lithium_carbonate_prices_triple",
                "ev_production_constrained",
                "battery_costs_increase"
            ],
            probability=0.6
        )
        
        scenario = Scenario(
            scenario_id="lithium_shortage_2025",
            scenario_type=ScenarioType.CRITICAL_MINERAL_SHORTAGE,
            name="Global Lithium Supply Crisis",
            description="Demand growth outpaces supply, constraining EV transition",
            actors=[self.actors["China"], self.actors["United States"], self.actors["European Union"]],
            trigger_event=trigger,
            timeline_days=730,
            possible_paths=[],
            most_likely_path=None,
            best_case_path=None,
            worst_case_path=None,
            probability=0.6,
            created_date=datetime.now(),
            mitigation_strategies=[
                "accelerate_lithium_mining_projects",
                "invest_in_sodium_ion_battery_alternatives",
                "improve_battery_recycling_rates",
                "reduce_battery_size_through_efficiency"
            ],
            intelligence_requirements=[
                "global_lithium_project_pipeline_monitoring",
                "china_lithium_processing_capacity_expansion",
                "battery_chemistry_innovation_tracking",
                "ev_demand_forecast_updates"
            ]
        )
        
        self.scenarios.append(scenario)
        return scenario
    
    def _create_stranded_assets_scenario(self) -> Scenario:
        """Scenario: Fossil fuel stranded assets trigger Middle East instability."""
        
        trigger = Event(
            event_id="oil_demand_peak",
            event_type=EventType.MARKET_SHOCK,
            timestamp_days=0,
            actor="Global markets",
            target="Oil exporters",
            description="Global oil demand peaks and begins structural decline",
            triggers=[
                "ev_adoption_acceleration",
                "renewable_energy_cost_parity",
                "carbon_pricing_implementation"
            ],
            immediate_effects=[
                "oil_prices_collapse_below_40_usd",
                "petrostates_revenue_crisis",
                "stranded_asset_realization"
            ],
            probability=0.5
        )
        
        scenario = Scenario(
            scenario_id="stranded_assets_2030",
            scenario_type=ScenarioType.FOSSIL_FUEL_STRANDED_ASSETS,
            name="Fossil Fuel Stranded Assets Crisis",
            description="Peak oil demand triggers economic crisis in petrostates",
            actors=[
                self.actors["Saudi Arabia"],
                self.actors["Russia"],
                Actor(
                    name="Venezuela",
                    actor_type=ActorType.NATION_STATE,
                    capabilities=[],
                    interests=["maximize_oil_revenue"],
                    vulnerabilities=["extra_heavy_oil_high_emissions", "poor_governance"],
                    strategic_goals=["regime_survival"],
                    alliances=[],
                    adversaries=["United States"]
                )
            ],
            trigger_event=trigger,
            timeline_days=3650,  # 10 years
            possible_paths=[],
            most_likely_path=None,
            best_case_path=None,
            worst_case_path=None,
            probability=0.5,
            created_date=datetime.now(),
            mitigation_strategies=[
                "support_petrostates_economic_diversification",
                "manage_orderly_energy_transition",
                "establish_stability_funds",
                "prevent_regional_conflict_spillover"
            ],
            intelligence_requirements=[
                "oil_demand_trend_monitoring",
                "petrostate_fiscal_sustainability_analysis",
                "political_stability_indicators",
                "economic_diversification_progress_tracking"
            ]
        )
        
        self.scenarios.append(scenario)
        return scenario
    
    def _create_bolivia_nationalization_scenario(self) -> Scenario:
        """
        Scenario: Bolivia nationalizes lithium industry, creating OPEC-style cartel.
        
        Based on Bolivia's resource nationalism history and Uyuni Salt Flats reserves.
        """
        
        trigger = Event(
            event_id="bolivia_lithium_nationalization",
            event_type=EventType.POLICY_CHANGE,
            timestamp_days=0,
            actor="Bolivia",
            target="Foreign lithium companies",
            description="Bolivia nationalizes foreign lithium operations, forms lithium cartel with Chile/Argentina",
            triggers=[
                "political_shift_leftward",
                "china_investment_promises",
                "indigenous_pressure",
                "low_lithium_prices"
            ],
            immediate_effects=[
                "foreign_investment_halt",
                "lithium_prices_spike_50_percent",
                "us_domestic_production_urgency",
                "lithium_triangle_cartel_formation"
            ],
            probability=0.45
        )
        
        scenario = Scenario(
            scenario_id="bolivia_lithium_nationalization_2026",
            scenario_type=ScenarioType.BOLIVIA_LITHIUM_NATIONALIZATION,
            name="Bolivia Lithium Nationalization",
            description="Bolivia nationalizes lithium industry, potentially forming OPEC-style lithium cartel",
            actors=[self.actors["Bolivia"], self.actors["Chile"], self.actors["China"], self.actors["United States"]],
            trigger_event=trigger,
            timeline_days=730,
            possible_paths=[],
            most_likely_path=None,
            best_case_path=None,
            worst_case_path=None,
            probability=0.45,
            created_date=datetime.now(),
            mitigation_strategies=[
                "accelerate_thacker_pass_nevada_production",
                "increase_australia_lithium_investment",
                "develop_sodium_ion_battery_alternatives",
                "diplomatic_engagement_bolivia",
                "support_opposition_to_nationalization"
            ],
            intelligence_requirements=[
                "bolivia_political_stability_monitoring",
                "china_bolivia_investment_tracking",
                "lithium_triangle_cartel_indicators",
                "indigenous_movement_dynamics",
                "uyuni_salt_flats_development_status"
            ]
        )
        
        self.scenarios.append(scenario)
        return scenario
    
    def _create_thacker_pass_cancellation_scenario(self) -> Scenario:
        """
        Scenario: Thacker Pass lithium mine cancelled due to indigenous opposition.
        
        Based on Paiute-Shoshone sacred site (Peehee mu'huh) and environmental lawsuits.
        """
        
        trigger = Event(
            event_id="thacker_pass_cancellation",
            event_type=EventType.POLICY_CHANGE,
            timestamp_days=0,
            actor="US Courts / Indigenous Groups",
            target="Lithium Americas",
            description="Federal court halts Thacker Pass lithium mine over indigenous sacred site (Peehee mu'huh)",
            triggers=[
                "indigenous_lawsuit_victory",
                "environmental_impact_findings",
                "political_opposition",
                "public_pressure"
            ],
            immediate_effects=[
                "us_domestic_lithium_production_halted",
                "continued_china_dependency",
                "lithium_prices_increase",
                "ev_transition_delays"
            ],
            probability=0.35
        )
        
        scenario = Scenario(
            scenario_id="thacker_pass_cancellation_2026",
            scenario_type=ScenarioType.THACKER_PASS_CANCELLATION,
            name="Thacker Pass Lithium Mine Cancellation",
            description="Indigenous opposition and lawsuits cancel largest US lithium project",
            actors=[
                Actor(
                    name="Lithium Americas",
                    actor_type=ActorType.CORPORATION,
                    capabilities=["thacker_pass_40k_tonnes_capacity"],
                    interests=["profit_maximization", "us_lithium_production"],
                    vulnerabilities=["legal_challenges", "political_opposition"],
                    strategic_goals=["become_major_us_lithium_supplier"],
                    alliances=["United States"],
                    adversaries=["Paiute-Shoshone_tribes", "environmental_groups"]
                ),
                self.actors["United States"]
            ],
            trigger_event=trigger,
            timeline_days=1095,  # 3 years
            possible_paths=[],
            most_likely_path=None,
            best_case_path=None,
            worst_case_path=None,
            probability=0.35,
            created_date=datetime.now(),
            mitigation_strategies=[
                "expedite_alternative_us_lithium_projects",
                "increase_australia_imports",
                "improve_indigenous_consultation_process",
                "develop_direct_lithium_extraction_technology",
                "accelerate_battery_recycling"
            ],
            intelligence_requirements=[
                "lawsuit_progress_monitoring",
                "indigenous_opposition_strength",
                "alternative_us_lithium_projects_status",
                "political_support_dynamics",
                "environmental_assessment_outcomes"
            ]
        )
        
        self.scenarios.append(scenario)
        return scenario
    
    def _create_generic_scenario(self, scenario_type: ScenarioType) -> Scenario:
        """Create generic scenario template."""
        
        return Scenario(
            scenario_id=f"{scenario_type.value}_{datetime.now().year}",
            scenario_type=scenario_type,
            name=scenario_type.value.replace('_', ' ').title(),
            description="Generic scenario - customize as needed",
            actors=[],
            trigger_event=Event(
                event_id="generic_trigger",
                event_type=EventType.POLICY_CHANGE,
                timestamp_days=0,
                actor="Unknown",
                target=None,
                description="Scenario trigger event",
                triggers=[],
                immediate_effects=[],
                probability=0.5
            ),
            timeline_days=365,
            possible_paths=[],
            most_likely_path=None,
            best_case_path=None,
            worst_case_path=None,
            probability=0.3,
            created_date=datetime.now(),
            mitigation_strategies=[],
            intelligence_requirements=[]
        )
    
    def analyze_scenario_risk(self, scenario: Scenario) -> Dict[str, float]:
        """Analyze risk metrics for scenario."""
        
        risk_metrics = {
            "probability": scenario.probability,
            "average_severity": 0.0,
            "worst_case_severity": 0.0,
            "economic_impact": 0.0,
            "security_impact": 0.0,
            "cascading_risk": 0.0
        }
        
        if scenario.possible_paths:
            severities = [path.total_severity for path in scenario.possible_paths]
            risk_metrics["average_severity"] = sum(severities) / len(severities)
            risk_metrics["worst_case_severity"] = max(severities)
            
            # Analyze outcome categories
            all_outcomes = [outcome for path in scenario.possible_paths for outcome in path.outcomes]
            
            economic_outcomes = [o for o in all_outcomes if o.category == OutcomeCategory.ECONOMIC_IMPACT]
            if economic_outcomes:
                risk_metrics["economic_impact"] = sum(o.severity for o in economic_outcomes) / len(economic_outcomes) * 100
            
            security_outcomes = [o for o in all_outcomes if o.category == OutcomeCategory.SECURITY_IMPACT]
            if security_outcomes:
                risk_metrics["security_impact"] = sum(o.severity for o in security_outcomes) / len(security_outcomes) * 100
            
            # Cascading risk based on cascading effects count
            total_cascading = sum(len(o.cascading_effects) for o in all_outcomes)
            risk_metrics["cascading_risk"] = min(total_cascading * 10, 100)
        
        return risk_metrics
    
    def get_scenario_intelligence_priorities(self, scenario: Scenario) -> List[str]:
        """Get prioritized intelligence collection requirements."""
        return scenario.intelligence_requirements
    
    def compare_scenarios(self, scenario_ids: List[str]) -> Dict[str, Dict]:
        """Compare multiple scenarios by risk metrics."""
        
        comparison = {}
        
        for scenario in self.scenarios:
            if scenario.scenario_id in scenario_ids:
                comparison[scenario.scenario_id] = {
                    "name": scenario.name,
                    "probability": scenario.probability,
                    "risk_metrics": self.analyze_scenario_risk(scenario),
                    "mitigation_count": len(scenario.mitigation_strategies)
                }
        
        return comparison
