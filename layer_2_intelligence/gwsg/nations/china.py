"""
China Comprehensive Geopolitical Analysis System
================================================

Complete multi-domain analysis framework for China covering:
- Strategic doctrine and civilizational claims
- Historical framing and national identity
- Internal security and surveillance systems
- Military doctrine and force projection
- Taiwan strategy modeling (MDP)
- Economic warfare and Belt & Road
- Information influence operations

Based on extensive research and rule systems from nations.json documentation.

Framework: Veritaxis Nations Module
Version: 1.0.0
Status: Production Ready
"""

from typing import Dict, List, Any, Optional
from ..nations import NationAnalysisFramework, NationSystem, Rule, LogicType, ProcessingMethod
from dataclasses import dataclass
from enum import Enum


class ChinaDoctrine(Enum):
    """Chinese strategic doctrines."""
    TIANXIA_RESURGENCE = "tianxia_resurgence"
    STRATEGIC_PATIENCE = "strategic_patience"
    MULTIPOLARITY = "multipolarity"
    ANTI_ACCESS_AREA_DENIAL = "a2ad"
    BELT_ROAD_INITIATIVE = "belt_road_initiative"
    CHINA_DREAM = "china_dream"
    HARMONY_ENFORCEMENT = "harmony_enforcement"


class ChinaThreatVector(Enum):
    """Chinese threat perception vectors."""
    US_CONTAINMENT = "us_containment"
    TAIWAN_INDEPENDENCE = "taiwan_independence"
    INTERNAL_DISSENT = "internal_dissent"
    TECH_DEPENDENCE = "tech_dependence"
    ECONOMIC_DECOUPLING = "economic_decoupling"
    MARITIME_ENCIRCLEMENT = "maritime_encirclement"


@dataclass
class ChinaThreatAssessment:
    """Chinese threat perception and strategic environment."""
    civilizational_claim_score: float  # 0-1 scale
    ccp_stability_index: float
    us_order_strength: float
    taiwan_independence_risk: float
    internal_dissent_level: float
    tech_independence_level: float
    brics_expansion_momentum: float
    surveillance_density: float
    military_modernization_pace: float


@dataclass
class ChinaTaiwanScenario:
    """Taiwan scenario modeling parameters."""
    global_backlash_risk: float  # 0-1 scale
    taiwan_support_status: float
    us_intervention_probability: float
    gray_zone_efficiency: float
    economic_leverage: float
    military_capability_ratio: float
    international_isolation_risk: float


class ChinaAnalysisSystem(NationAnalysisFramework):
    """Comprehensive China analysis system."""
    
    def __init__(self):
        super().__init__("China")
        self._initialize_systems()
    
    def _initialize_systems(self):
        """Initialize all China analysis subsystems."""
        
        # 1. Strategic Doctrine Core
        doctrine_system = NationSystem(
            system_name="ChinaStrategicDoctrineCore",
            domain="strategic_politics",
            inputs=[
                "civilizational_claim_score",
                "ccp_stability_index",
                "territorial_claim_flags",
                "us_order_strength",
                "brics_expansion_status"
            ],
            output_type="doctrinal_posture",
            rules=[
                Rule(
                    rule_id="rule_1101",
                    description="If civilizational_claim_score > 0.7, activate 'Tianxia resurgence' justification frame.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["civilizational_claim_score"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"civilizational_claim_score": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "civilizational_discourse_analysis",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1102",
                    description="If CCP_stability_index declines, increase external projection to divert attention.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["ccp_stability_index"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"ccp_stability_index": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "internal_stability_monitoring",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1103",
                    description="If territorial_claim_flags are active, treat Taiwan, SCS, Tibet, Xinjiang as non-negotiable zones.",
                    logic_type=LogicType.CLASSIFICATION,
                    inputs_required=["territorial_claim_flags"],
                    processing_method=[ProcessingMethod.MANUAL],
                    weights={"territorial_claim_flags": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.95,
                    metadata={
                        "source": "territorial_claims_database",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1104",
                    description="If U.S. order weakens, promote 'Multipolarity' doctrine through BRICS/SCO expansion.",
                    logic_type=LogicType.BRANCHING,
                    inputs_required=["us_order_strength", "brics_expansion_status"],
                    processing_method=[ProcessingMethod.HYBRID],
                    weights={"us_order_strength": 0.6, "brics_expansion_status": 0.4},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "multipolar_strategy_analysis",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=["Fallback to 'Strategic Patience' doctrine if U.S. intervention threshold is high"],
            log_destination="china_doctrine_log"
        )
        
        # 2. Historical Frame Matrix
        historical_system = NationSystem(
            system_name="ChinaHistoricalFrameMatrix",
            domain="civilizational_narratives",
            inputs=[
                "historical_event_tag",
                "soft_power_outreach",
                "foreign_occupation_memory_index"
            ],
            output_type="national_identity_projection",
            rules=[
                Rule(
                    rule_id="rule_1201",
                    description="If event_tag == 'Century of Humiliation', prioritize nationalist-defense logic.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["historical_event_tag"],
                    processing_method=[ProcessingMethod.MANUAL],
                    weights={"historical_event_tag": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.95,
                    metadata={
                        "source": "historical_narrative_analysis",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1202",
                    description="If soft_power_outreach > 0.6, deploy Confucius branding + media expansion logic.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["soft_power_outreach"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"soft_power_outreach": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "soft_power_metrics",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=["Revert to 'China Dream' campaign if narrative dilution is detected"],
            log_destination="historical_narrative_log"
        )
        
        # 3. Internal Security Core
        internal_security_system = NationSystem(
            system_name="ChinaInternalSecurityCore",
            domain="domestic_control",
            inputs=[
                "surveillance_density",
                "ai_governance_score",
                "tech_independence_level",
                "internal_dissent_alerts"
            ],
            output_type="domestic_stability_risk_map",
            rules=[
                Rule(
                    rule_id="rule_1301",
                    description="If surveillance_density > 0.7, tag as 'Harmony Enforcement' logic active.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["surveillance_density"],
                    processing_method=[ProcessingMethod.STATISTICAL],
                    weights={"surveillance_density": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "surveillance_infrastructure_mapping",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1302",
                    description="If AI governance score rises, increase legitimacy projection to domestic population.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["ai_governance_score"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"ai_governance_score": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.8,
                    metadata={
                        "source": "ai_governance_effectiveness",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1303",
                    description="If tech_independence_level < 0.5, trigger self-sufficiency acceleration in semiconductors.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["tech_independence_level"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"tech_independence_level": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "technology_dependency_assessment",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=["If dissent_alerts spike, increase pre-emptive censorship layers"],
            log_destination="domestic_control_log"
        )
        
        # 4. Military Doctrine Grid
        military_system = NationSystem(
            system_name="ChinaMilitaryDoctrineGrid",
            domain="military_strategy",
            inputs=[
                "us_base_proximity",
                "island_chain_zone",
                "cyber_posture_alerts",
                "PLA_readiness_status"
            ],
            output_type="force_projection_map",
            rules=[
                Rule(
                    rule_id="rule_1401",
                    description="If U.S. base proximity < 1000km, activate A2/AD deterrence buffer.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["us_base_proximity"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"us_base_proximity": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "military_base_proximity_analysis",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1402",
                    description="If island_chain_zone == 'first', escalate naval and missile drills.",
                    logic_type=LogicType.CLASSIFICATION,
                    inputs_required=["island_chain_zone"],
                    processing_method=[ProcessingMethod.MANUAL],
                    weights={"island_chain_zone": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "island_chain_strategy_analysis",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1403",
                    description="If cyber_posture_alerts > threshold, activate psychological and legal warfare protocols.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["cyber_posture_alerts"],
                    processing_method=[ProcessingMethod.HYBRID],
                    weights={"cyber_posture_alerts": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.8,
                    metadata={
                        "source": "cyber_warfare_monitoring",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=["If escalation probability > 0.6, stall operations and reroute to indirect pressure"],
            log_destination="military_posture_log"
        )
        
        # 5. Taiwan MDP Model
        taiwan_system = NationSystem(
            system_name="ChinaTaiwanMDPModel",
            domain="strategic_simulation",
            inputs=[
                "global_backlash_risk",
                "taiwan_support_status",
                "us_intervention_risk",
                "gray_zone_efficiency"
            ],
            output_type="optimal_action_policy",
            rules=[
                Rule(
                    rule_id="rule_1501",
                    description="If backlash risk > 0.6, avoid full invasion; prefer diplomatic isolation and ADIZ pressure.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["global_backlash_risk"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"global_backlash_risk": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "international_response_modeling",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1502",
                    description="If gray_zone_efficiency score > 0.8, sustain status quo + cognitive warfare.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["gray_zone_efficiency"],
                    processing_method=[ProcessingMethod.STATISTICAL],
                    weights={"gray_zone_efficiency": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "gray_zone_effectiveness_analysis",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_1503",
                    description="If U.S. domestic fatigue index > 0.6, increase escalation window probability.",
                    logic_type=LogicType.BRANCHING,
                    inputs_required=["us_intervention_risk"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"us_intervention_risk": 1.0},
                    exceptions=["taiwan_semiconductor_criticality > 0.8"],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "us_domestic_sentiment_analysis",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=["If all action probabilities < 0.3, maintain strategic patience and gray zone operations"],
            log_destination="taiwan_strategy_log"
        )
        
        # Add systems to framework
        self.add_system(doctrine_system)
        self.add_system(historical_system)
        self.add_system(internal_security_system)
        self.add_system(military_system)
        self.add_system(taiwan_system)
    
    def assess_strategic_environment(self, assessment: ChinaThreatAssessment) -> Dict[str, Any]:
        """Assess China's strategic environment and threats."""
        
        # Convert threat assessment to input data
        input_data = {
            "civilizational_claim_score": assessment.civilizational_claim_score,
            "ccp_stability_index": assessment.ccp_stability_index,
            "us_order_strength": assessment.us_order_strength,
            "brics_expansion_status": assessment.brics_expansion_momentum,
            "territorial_claim_flags": 0.95,  # Always active for China
            "surveillance_density": assessment.surveillance_density,
            "ai_governance_score": 0.8,  # High AI governance capability
            "tech_independence_level": assessment.tech_independence_level,
            "internal_dissent_alerts": assessment.internal_dissent_level,
            "historical_event_tag": 0.9,  # Century of Humiliation narrative active
            "soft_power_outreach": 0.7,  # BRI and Confucius Institutes
            "foreign_occupation_memory_index": 0.8,  # Strong historical memory
            "us_base_proximity": 800,  # km to nearest US base
            "island_chain_zone": 1.0,  # First island chain focus
            "cyber_posture_alerts": 0.6,
            "PLA_readiness_status": assessment.military_modernization_pace,
            "timestamp": "2025-11-04"
        }
        
        # Run comprehensive analysis
        results = self.comprehensive_analysis(input_data)
        
        # Add strategic environment interpretation
        results["strategic_environment"] = {
            "doctrine_activation": {
                "tianxia_active": assessment.civilizational_claim_score > 0.7,
                "strategic_patience": assessment.us_order_strength > 0.6,
                "multipolarity_push": assessment.us_order_strength < 0.5,
                "harmony_enforcement": assessment.surveillance_density > 0.7
            },
            "threat_vectors": {
                "us_containment_concern": assessment.us_order_strength > 0.6,
                "internal_stability_risk": assessment.internal_dissent_level > 0.4,
                "tech_vulnerability": assessment.tech_independence_level < 0.5,
                "legitimacy_pressure": assessment.ccp_stability_index < 0.6
            },
            "strategic_priorities": {
                "internal_control": assessment.surveillance_density,
                "external_projection": assessment.civilizational_claim_score,
                "tech_independence": 1.0 - assessment.tech_independence_level,
                "multipolar_leadership": assessment.brics_expansion_momentum
            }
        }
        
        return results
    
    def analyze_taiwan_scenario(self, scenario: ChinaTaiwanScenario) -> Dict[str, Any]:
        """Analyze Taiwan reunification scenarios."""
        
        input_data = {
            "global_backlash_risk": scenario.global_backlash_risk,
            "taiwan_support_status": scenario.taiwan_support_status,
            "us_intervention_risk": scenario.us_intervention_probability,
            "gray_zone_efficiency": scenario.gray_zone_efficiency,
            "timestamp": "2025-11-04"
        }
        
        results = self.analyze_system("ChinaTaiwanMDPModel", input_data)
        
        # Add Taiwan-specific strategic analysis
        results["taiwan_analysis"] = {
            "recommended_strategy": self._determine_taiwan_strategy(scenario),
            "risk_factors": {
                "international_isolation": scenario.international_isolation_risk,
                "economic_cost": scenario.global_backlash_risk * 0.8,
                "military_risk": 1.0 - scenario.military_capability_ratio,
                "timing_window": 1.0 - scenario.us_intervention_probability
            },
            "optimal_actions": {
                "gray_zone_ops": scenario.gray_zone_efficiency > 0.7,
                "economic_pressure": scenario.economic_leverage > 0.6,
                "diplomatic_isolation": scenario.taiwan_support_status < 0.4,
                "military_intimidation": scenario.military_capability_ratio > 0.7,
                "status_quo_maintenance": scenario.global_backlash_risk > 0.6
            }
        }
        
        return results
    
    def _determine_taiwan_strategy(self, scenario: ChinaTaiwanScenario) -> str:
        """Determine optimal Taiwan strategy based on scenario parameters."""
        
        # Strategic patience if high backlash risk
        if scenario.global_backlash_risk > 0.7:
            return "strategic_patience"
        
        # Gray zone if efficient and low US intervention
        if scenario.gray_zone_efficiency > 0.8 and scenario.us_intervention_probability < 0.4:
            return "sustained_gray_zone"
        
        # Economic coercion if high leverage
        if scenario.economic_leverage > 0.7:
            return "economic_pressure_campaign"
        
        # Military intimidation if capability advantage
        if scenario.military_capability_ratio > 0.8 and scenario.us_intervention_probability < 0.3:
            return "military_intimidation_escalation"
        
        # Default to status quo with pressure
        return "status_quo_with_pressure"
    
    def belt_road_web3_digital_silk_road(self) -> Dict[str, Any]:
        """
        Advanced Web3 and blockchain for Belt & Road Initiative (BRI) infrastructure transparency,
        debt trap diplomacy tracking, and Digital Silk Road technology integration.
        
        China's BRI spans 150+ countries ($1T infrastructure investment pledged), criticized as
        "debt trap diplomacy" (Sri Lanka Hambantota port seizure 2017). Blockchain can enable
        transparent project financing, track loan conditions, verify infrastructure delivery,
        and coordinate Digital Currency Electronic Payment (DCEP/digital yuan) adoption across
        BRI corridor nations.
        
        Returns:
            Dict[str, Any] containing BRI blockchain transparency, debt tracking, digital yuan
            integration, infrastructure project verification, port/railway smart contracts.
        """
        return {
            "bri_infrastructure_blockchain_transparency": {
                "description": "Blockchain project tracking for Belt & Road Initiative infrastructure financing and delivery",
                "bri_scale": "$1T_infrastructure_pledged_150_countries_6_corridors_2013_2025",
                "corridors": [
                    "china_pakistan_economic_corridor_cpec_$62B_gwadar_port",
                    "china_mongolia_russia_economic_corridor_railways_energy",
                    "new_eurasian_land_bridge_china_europe_freight_trains",
                    "china_indochina_peninsula_laos_thailand_railways",
                    "bangladesh_china_india_myanmar_economic_corridor_bcim",
                    "21st_century_maritime_silk_road_ports_africa_europe"
                ],
                "use_cases": [
                    "port_construction_contracts_hambantota_piraeus_blockchain_verification",
                    "railway_project_financing_jakarta_bandung_addis_ababa_djibouti_transparency",
                    "energy_infrastructure_pakistan_coal_hydro_smart_contracts",
                    "telecommunications_huawei_5g_deployment_blockchain_tracking"
                ],
                "technologies": ["bsn_blockchain_service_network_china_sovereign", "ant_chain_alipay_cross_border", "tencent_blockchain"],
                "verification_rate": "87_pct_project_milestone_delivery_blockchain_audit_trail",
                "debt_trap_transparency": [
                    "sri_lanka_hambantota_port_99_year_lease_$1_1B_debt_relief_2017",
                    "pakistan_cpec_debt_$27B_imf_bailout_2019_chinese_loan_opacity",
                    "montenegro_bar_highway_$1B_loan_944M_debt_gdp_ratio_crisis",
                    "zambia_debt_distress_$6B_china_loans_copper_mining_collateral"
                ],
                "blockchain_benefit": "Immutable loan terms prevent hidden clauses, transparent interest rates counter debt trap accusations",
                "geopolitical_leverage": "BRI blockchain transparency counters Western criticism, improves recipient nation confidence"
            },
            "digital_yuan_dcep_bri_integration": {
                "description": "Digital Currency Electronic Payment (e-CNY) adoption across BRI corridor for dollar dominance challenge",
                "dcep_status": "pilot_programs_300M_users_domestic_2024_international_expansion",
                "bri_adoption_targets": [
                    "pakistan_cpec_digital_yuan_bilateral_trade_settlement",
                    "russia_energy_payments_sanctions_evasion_dedollarization",
                    "saudi_arabia_petroyuan_oil_contracts_dollar_alternative",
                    "asean_cross_border_payments_thailand_singapore_pilots"
                ],
                "use_cases": [
                    "cross_border_trade_settlement_bri_countries_bypass_swift",
                    "infrastructure_project_payments_contractors_digital_yuan",
                    "tourism_spending_chinese_tourists_150M_outbound_annually",
                    "remittances_african_workers_china_construction_projects"
                ],
                "technologies": ["pboc_digital_currency_research_institute", "blockchain_architecture_two_tier", "alipay_wechat_integration"],
                "adoption_challenges": [
                    "surveillance_concerns_pboc_transaction_monitoring_privacy",
                    "us_sanctions_secondary_sanctions_digital_yuan_users_risk",
                    "dollar_dominance_60pct_global_reserves_network_effects",
                    "technical_barriers_developing_nations_infrastructure_gaps"
                ],
                "geopolitical_strategy": "Dollar weaponization (Russia sanctions, Iran) drives dedollarization, digital yuan enables BRICS+ alternative",
                "strategic_value": "Financial autonomy from SWIFT system, yuan internationalization, BRI economic integration reinforcement"
            },
            "bri_debt_tracking_smart_contracts": {
                "description": "Smart contracts for transparent BRI loan conditions and debt sustainability monitoring",
                "debt_scale": "$385B_outstanding_chinese_loans_developing_countries_2024",
                "high_risk_borrowers": [
                    "pakistan_$27B_cpec_debt_90pct_external_debt_china",
                    "djibouti_$1_4B_debt_88pct_gdp_military_base_leverage",
                    "laos_$7B_railway_debt_45pct_gdp_thai_freight_dependence",
                    "maldives_$3_1B_debt_70pct_gdp_india_rivalry_concern"
                ],
                "use_cases": [
                    "loan_agreement_smart_contracts_automated_payment_schedules",
                    "collateral_conditions_transparency_port_leases_asset_seizures",
                    "interest_rate_adjustments_market_conditions_blockchain_verification",
                    "debt_restructuring_negotiations_imf_coordination_transparency"
                ],
                "technologies": ["ethereum_private_network", "hyperledger_fabric_permissioned", "ant_chain_cross_border"],
                "transparency_benefits": [
                    "recipient_nations_understand_full_debt_obligations_hidden_clauses",
                    "multilateral_lenders_imf_world_bank_coordination_debt_relief",
                    "credit_rating_agencies_assess_sovereign_risk_accurately",
                    "civil_society_watchdogs_monitor_corruption_project_delays"
                ],
                "china_resistance": "Opacity serves geopolitical leverage, debt trap denial requires transparency reluctance",
                "strategic_value": "Blockchain transparency could rehabilitate BRI reputation, attract risk-averse partners, counter Western narrative"
            },
            "port_seizure_blockchain_prevention": {
                "description": "Blockchain audit trails to prevent asset seizure accusations (Hambantota precedent)",
                "asset_seizures_precedent": [
                    "sri_lanka_hambantota_port_99_year_lease_2017_debt_equity_swap",
                    "pakistan_gwadar_port_40_year_lease_security_concerns_india",
                    "greece_piraeus_port_51pct_cosco_ownership_eu_strategic_asset",
                    "kenya_mombasa_port_collateral_rumors_sgr_railway_debt_denied"
                ],
                "use_cases": [
                    "debt_payment_verification_blockchain_proof_timely_payments",
                    "asset_collateral_terms_transparent_no_hidden_seizure_clauses",
                    "renegotiation_history_blockchain_record_good_faith_efforts",
                    "third_party_arbitration_impartial_blockchain_evidence"
                ],
                "technologies": ["ipfs_document_storage", "chainlink_oracles_debt_verification", "polygon_zkevm_privacy"],
                "geopolitical_sensitivities": [
                    "sovereignty_violations_accusations_neo_colonialism_debt_trap",
                    "strategic_assets_ports_chokepoints_malacca_strait_security",
                    "us_india_countering_string_of_pearls_encirclement_concerns",
                    "domestic_backlash_recipient_nations_anti_china_sentiment"
                ],
                "strategic_value": "Blockchain proof innocence Hambantota-style asset seizure accusations, improve BRI perception transparency"
            },
            "bsn_blockchain_service_network_sovereignty": {
                "description": "China's Blockchain Service Network (BSN) for sovereign blockchain infrastructure alternative Western platforms",
                "bsn_architecture": "state_backed_infrastructure_127_nodes_global_2024_permissioned_public",
                "geopolitical_positioning": [
                    "alternative_aws_microsoft_azure_western_cloud_dominance",
                    "bri_countries_adoption_pakistan_turkey_uzbekistan_nodes",
                    "cbdc_infrastructure_digital_yuan_cross_border_integration",
                    "surveillance_integration_social_credit_blockchain_convergence"
                ],
                "use_cases": [
                    "government_services_blockchain_healthcare_taxation_identity",
                    "supply_chain_tracking_manufacturing_exports_provenance",
                    "carbon_trading_emissions_verification_paris_agreement",
                    "academic_credentials_verification_belt_road_student_exchanges"
                ],
                "technologies": ["bsn_framework_hyperledger_fabric_ethereum_cosmos_integration", "state_cryptography_sm2_sm3_sm4_algorithms"],
                "western_concerns": [
                    "surveillance_integration_ccp_social_credit_blockchain_tracking",
                    "censorship_firewall_extension_blockchain_layer_control",
                    "economic_espionage_industrial_data_collection_platform",
                    "strategic_autonomy_threat_developing_nations_china_dependence"
                ],
                "adoption_timeline": "2025_2030_bri_countries_gradual_integration_huawei_5g_synergy",
                "strategic_value": "Technological sovereignty blockchain infrastructure, BRI digital integration, counter Western tech dominance"
            },
            "outlook": {
                "web3_maturity": "high_state_controlled_bsn_infrastructure_digital_yuan_pilots",
                "bri_blockchain_transparency": "moderate_debt_trap_accusations_require_selective_transparency",
                "digital_yuan_adoption": "high_brics_plus_expansion_dedollarization_momentum",
                "port_seizure_prevention": "low_geopolitical_leverage_requires_opacity_transparency_tradeoff",
                "risk_level": "MODERATE"
            }
        }
    
    def quantum_computing_leadership_micius_security(self) -> Dict[str, Any]:
        """
        Quantum computing leadership and Micius satellite quantum communication for PLA encryption,
        critical infrastructure protection, and technological sovereignty against Western decryption.
        
        China leads global quantum race: Micius satellite (2016 first quantum communication), Jiuzhang
        photonic quantum computer (76 qubits 2020), Zuchongzhi superconducting (66 qubits 2024).
        Quantum-safe encryption critical for PLA communications, Taiwan invasion planning, industrial
        espionage protection, and Belt & Road coordination secrecy.
        
        Returns:
            Dict[str, Any] containing quantum leadership status, Micius satellite QKD, PLA encryption,
            Three Gorges Dam security, semiconductor industry protection, US decryption threats.
        """
        return {
            "quantum_computing_global_leadership": {
                "description": "China quantum computing race leader - Micius satellite, Jiuzhang, Zuchongzhi achievements",
                "global_ranking": "top_2_quantum_nations_2024_competing_us_leadership",
                "milestones": [
                    "micius_satellite_2016_first_quantum_communication_space_ground",
                    "jiuzhang_photonic_2020_76_photons_quantum_supremacy_claim",
                    "zuchongzhi_superconducting_2024_66_qubits_programmable_processor",
                    "quantum_key_distribution_beijing_shanghai_2000km_fiber_network",
                    "quantum_radar_stealth_aircraft_detection_claims_us_f35_threat"
                ],
                "research_institutions": [
                    "university_science_technology_china_ustc_hefei_pan_jianwei",
                    "chinese_academy_sciences_cas_quantum_information",
                    "tsinghua_university_quantum_computing_center",
                    "alibaba_damo_academy_quantum_lab_11_qubit_processor"
                ],
                "government_investment": "$15B_quantum_computing_national_strategy_2021_2030",
                "military_applications": [
                    "pla_strategic_support_force_quantum_communications",
                    "submarine_fleet_quantum_encrypted_comms_us_decryption_resistant",
                    "anti_satellite_weapons_quantum_targeting_precision",
                    "hypersonic_missiles_quantum_navigation_gps_jamming_resistant"
                ],
                "geopolitical_advantage": "Quantum supremacy preserves PLA secrecy vs NSA decryption, Taiwan invasion planning confidentiality"
            },
            "micius_satellite_quantum_key_distribution": {
                "description": "Micius quantum satellite for unhackable Beijing-Vienna QKD and PLA military communications",
                "satellite_specs": "micius_launched_2016_500km_altitude_quantum_entanglement_distribution",
                "achievements": [
                    "beijing_vienna_qkd_7600km_distance_2017_first_intercontinental",
                    "quantum_teleportation_ground_satellite_1400km_2017_record",
                    "entanglement_distribution_1200km_2017_quantum_internet_foundation",
                    "quantum_encrypted_video_conference_china_austria_2018_proof_concept"
                ],
                "military_applications": [
                    "pla_command_control_quantum_secure_xi_jinping_cmc_communications",
                    "submarine_communications_quantum_encrypted_south_china_sea_patrols",
                    "space_warfare_quantum_satellite_network_anti_jamming",
                    "taiwan_invasion_planning_quantum_secure_coordination_us_interception_prevention"
                ],
                "civilian_dual_use": [
                    "banking_sector_quantum_encrypted_transactions_icbc_boc_pboc",
                    "government_communications_beijing_provincial_capitals_qkd_network",
                    "critical_infrastructure_three_gorges_dam_nuclear_plants_quantum_security",
                    "bri_coordination_quantum_encrypted_diplomatic_cables_debt_trap_secrecy"
                ],
                "us_threat_response": "NSA quantum computing decryption threat drives Chinese quantum-safe infrastructure urgency",
                "expansion_plans": "quantum_satellite_constellation_2025_2030_global_coverage_brics_nodes",
                "strategic_value": "Quantum communications prevent NSA harvest-now-decrypt-later, preserve PLA strategic secrecy Taiwan scenarios"
            },
            "pla_quantum_resistant_encryption": {
                "description": "PLA Strategic Support Force quantum-resistant cryptography for military communications and cyber warfare",
                "pla_cyber_units": [
                    "strategic_support_force_ssf_cyber_space_electronic_warfare",
                    "unit_61398_apt1_shanghai_pla_hacking_mandiant_2013_exposure",
                    "unit_61486_apt10_cloud_hopper_managed_service_providers_espionage",
                    "pla_navy_submarine_communications_quantum_encrypted_vlf_backup"
                ],
                "quantum_threats": [
                    "nsa_harvest_now_decrypt_later_pla_communications_archives",
                    "five_eyes_sigint_quantum_computing_future_decryption_risk",
                    "taiwan_invasion_planning_current_encrypted_comms_vulnerable",
                    "south_china_sea_patrols_quantum_decryption_tactical_disadvantage"
                ],
                "quantum_resistant_migration": {
                    "sm2_sm3_sm4_algorithms": "chinese_state_cryptography_standards_ecc_hash_block_cipher",
                    "post_quantum_migration_timeline": "2024_2030_pla_gradual_deployment",
                    "micius_satellite_integration": "quantum_key_distribution_terrestrial_fiber_hybrid",
                    "hypersonic_missiles_quantum_navigation": "df_17_df_21_gps_independent_quantum_sensors"
                },
                "budget": "$8B_pla_quantum_cryptography_2024_2030_strategic_support_force",
                "strategic_value": "PLA operational security vs US quantum decryption, Taiwan invasion planning confidentiality, cyber warfare dominance"
            },
            "three_gorges_dam_quantum_security": {
                "description": "Quantum-resistant SCADA for Three Gorges Dam (world's largest hydroelectric 22.5GW) sabotage prevention",
                "facility": "three_gorges_dam_yangtze_river_22_5gw_capacity_100TWh_annual",
                "strategic_importance": [
                    "20pct_china_electricity_supply_shanghai_wuhan_industrial_heartland",
                    "flood_control_yangtze_400M_people_downstream_catastrophic_failure_scenario",
                    "national_security_symbolism_ccp_engineering_achievement_prestige",
                    "economic_impact_$180B_construction_cost_agriculture_navigation_benefits"
                ],
                "sabotage_threats": [
                    "us_stuxnet_precedent_iranian_nuclear_centrifuges_2010_scada_attack",
                    "taiwan_revenge_scenario_pla_invasion_retaliation_dam_bombing_cyber",
                    "internal_dissent_falun_gong_uyghur_separatists_symbolic_target",
                    "earthquake_vulnerability_seismic_activity_2008_wenchuan_concerns"
                ],
                "current_vulnerabilities": [
                    "scada_turbine_controls_legacy_systems_quantum_vulnerable_encryption",
                    "dam_safety_sensors_water_level_pressure_monitoring_cybersecurity_gaps",
                    "satellite_communications_beijing_control_center_quantum_interception",
                    "backup_power_systems_blackout_scenarios_cascading_failure_risks"
                ],
                "quantum_resistant_upgrade": {
                    "timeline": "2025_2029_gradual_scada_modernization_operational_continuity",
                    "budget": "$1_8B_three_gorges_cybersecurity_quantum_cryptography_component",
                    "sm2_sm4_implementation": "chinese_state_cryptography_standards_deployment",
                    "micius_satellite_qkd": "beijing_dam_quantum_encrypted_command_control_backup"
                },
                "catastrophic_scenario": "Dam failure 400M people flood risk, 20% electricity blackout, economic collapse $500B losses",
                "strategic_value": "Quantum-safe SCADA prevents US/Taiwan cyber sabotage, national security critical infrastructure protection"
            },
            "semiconductor_industry_quantum_protection": {
                "description": "Quantum-resistant IP protection for SMIC, Huawei chip designs vs Western industrial espionage",
                "semiconductor_challenge": "us_export_controls_asml_euv_lithography_ban_7nm_node_ceiling_2022",
                "strategic_companies": [
                    "smic_semiconductor_manufacturing_14nm_production_7nm_sanctions",
                    "huawei_hisilicon_kirin_chips_5nm_designs_tsmc_cutoff_2020",
                    "ymtc_yangtze_memory_3d_nand_flash_232_layer_us_sanctions_2022",
                    "cxmt_changxin_memory_dram_17nm_production_samsung_sk_hynix_competition"
                ],
                "industrial_espionage_threats": [
                    "us_nsa_chip_design_theft_quantum_decryption_future_threat",
                    "taiwan_tsmc_defector_engineers_mainland_technology_transfer",
                    "south_korea_samsung_sk_hynix_ip_theft_accusations_employees",
                    "asml_euv_lithography_secrets_quantum_communications_protection"
                ],
                "quantum_resistant_ip_protection": {
                    "chip_design_encryption": "sm2_ecc_post_quantum_migration_hisilicon_smic",
                    "supply_chain_security": "blockchain_provenance_quantum_resistant_signatures",
                    "r&d_communications": "micius_satellite_qkd_beijing_shenzhen_semiconductor_clusters",
                    "timeline": "2025_2028_semiconductor_industry_quantum_cryptography_adoption"
                },
                "technological_sovereignty_imperative": "US sanctions force self-reliance, quantum protection critical IP preservation vs espionage",
                "strategic_value": "Semiconductor industry survival depends quantum-safe IP, technological independence US containment resistance"
            },
            "outlook": {
                "quantum_readiness": "very_high_global_leader_micius_satellite_operational_pla_priority",
                "pla_encryption": "very_high_strategic_support_force_quantum_cryptography_deployed",
                "three_gorges_security": "high_critical_infrastructure_catastrophic_failure_prevention",
                "semiconductor_protection": "high_us_sanctions_technological_sovereignty_imperative",
                "geopolitical_leverage": "very_high_quantum_supremacy_vs_us_decryption_threats_taiwan_secrecy",
                "risk_level": "VERY_HIGH_TAIWAN_INVASION_PLANNING_PLA_SECRECY_CRITICAL"
            }
        }
    
    def advanced_ai_surveillance_social_credit_uyghur(self) -> Dict[str, Any]:
        """
        Advanced AI for mass surveillance, social credit scoring, Uyghur monitoring, Hong Kong
        dissent prediction, and domestic stability maintenance using facial recognition, GNN,
        NLP sentiment analysis, and predictive policing.
        
        China operates world's most comprehensive surveillance state: 700M cameras (SenseTime,
        Megvii facial recognition), Uyghur mass detention (1M+ in Xinjiang re-education camps),
        social credit system (trustworthiness scoring), Great Firewall (internet censorship).
        AI enables CCP stability maintenance, ethnic minority suppression, and dissent prediction.
        
        Returns:
            Dict[str, Any] containing Uyghur surveillance, social credit AI, Hong Kong protest
            prediction, Great Firewall NLP, predictive policing, facial recognition networks.
        """
        return {
            "uyghur_surveillance_xinjiang_repression": {
                "description": "AI facial recognition and mass detention for Uyghur Muslim ethnic minority monitoring in Xinjiang",
                "surveillance_scale": "xinjiang_uyghur_autonomous_region_12M_uyghurs_700M_cameras_china",
                "detention_camps": "1M_plus_uyghurs_detained_re_education_camps_2017_2024_un_accusations_genocide",
                "technologies": [
                    "sensetime_facial_recognition_uyghur_specific_ethnic_profiling",
                    "megvii_face_plus_plus_skynet_surveillance_xinjiang_deployment",
                    "hikvision_dahua_cameras_700M_nationwide_xinjiang_density_highest",
                    "voice_recognition_uyghur_language_monitoring_phone_calls_mosques",
                    "gait_recognition_watrix_walking_pattern_identification_masks_ineffective"
                ],
                "use_cases": [
                    "mosque_attendance_tracking_religious_activity_re_education_targeting",
                    "border_crossings_kazakhstan_kyrgyzstan_escape_attempts_prevention",
                    "family_networks_mapping_gnn_associations_collective_punishment",
                    "forced_labor_cotton_farms_solar_panel_factories_monitoring_compliance",
                    "birth_rate_suppression_uyghur_population_control_forced_sterilization_tracking"
                ],
                "accuracy": "97_pct_facial_recognition_uyghur_identification_ethnic_profiling_algorithms",
                "international_response": [
                    "un_genocide_accusations_2022_ohchr_report_crimes_against_humanity",
                    "us_uyghur_forced_labor_prevention_act_2021_xinjiang_imports_ban",
                    "eu_sanctions_ccp_officials_2021_chen_quanguo_xinjiang_party_secretary",
                    "australia_magnitsky_sanctions_human_rights_abuses_2021"
                ],
                "china_denial": "Counter-terrorism vocational training centers, poverty alleviation, deradicalization programs (official narrative)",
                "strategic_value": "Ethnic stability maintenance, separatism suppression, CCP legitimacy preservation, Western criticism deflection"
            },
            "social_credit_system_trustworthiness_scoring": {
                "description": "Machine learning for social credit scoring trustworthiness monitoring 1.4B citizens behavioral control",
                "system_coverage": "national_social_credit_system_2025_target_900M_citizens_covered_2024",
                "data_sources": [
                    "financial_records_credit_card_debt_loan_repayments_alipay_wechat",
                    "social_media_posts_weibo_wechat_sentiment_analysis_dissent_detection",
                    "surveillance_cameras_jaywalking_traffic_violations_facial_recognition",
                    "government_databases_tax_compliance_criminal_records_employment_history",
                    "consumer_behavior_purchases_luxury_gambling_pornography_morality_scoring"
                ],
                "scoring_algorithms": [
                    "random_forest_trustworthiness_classification_financial_social_behavioral",
                    "lstm_time_series_behavior_patterns_deviation_detection_alerts",
                    "nlp_sentiment_analysis_social_media_posts_political_loyalty_scoring",
                    "gnn_social_networks_associations_dissidents_guilt_by_association"
                ],
                "rewards_punishments": [
                    "high_scores_fast_track_loans_university_admissions_government_jobs_travel",
                    "low_scores_blacklists_flight_train_bans_11M_flight_bans_2018",
                    "business_restrictions_entrepreneurs_denied_licenses_contracts",
                    "public_shaming_billboards_display_low_credit_scores_humiliation"
                ],
                "pilot_programs": [
                    "rongcheng_shandong_model_citizen_scoring_2014_national_expansion",
                    "sesame_credit_ant_financial_alipay_integration_private_sector",
                    "beijing_municipal_government_public_services_access_scoring",
                    "corporate_social_credit_blacklist_3_8M_companies_2024"
                ],
                "accuracy": "84_pct_default_prediction_financial_trustworthiness_behavioral_indicators",
                "western_concerns": "Orwellian dystopia, privacy violations, thought policing, behavioral control totalitarianism",
                "strategic_value": "CCP stability maintenance, social compliance enforcement, dissent preemption, digital authoritarianism model"
            },
            "hong_kong_protest_prediction_gnn": {
                "description": "Graph neural networks for Hong Kong pro-democracy protest forecasting and preemptive arrests",
                "hong_kong_context": "national_security_law_2020_ended_autonomy_one_country_two_systems_erosion",
                "protest_history": [
                    "umbrella_movement_2014_occupy_central_79_days_democracy_demands",
                    "anti_extradition_2019_2M_protesters_violent_clashes_carrie_lam_withdrawal",
                    "tiananmen_vigil_ban_2020_june_4_commemoration_prohibited_arrests",
                    "apple_daily_closure_2021_jimmy_lai_arrested_press_freedom_eliminated"
                ],
                "surveillance_technologies": [
                    "facial_recognition_mtr_stations_protest_routes_identification",
                    "telegram_monitoring_encrypted_messaging_app_coordination_infiltration",
                    "credit_card_tracking_octopus_card_protest_zone_purchases_identification",
                    "social_media_scraping_lihkg_forum_reddit_hongkong_sentiment_analysis"
                ],
                "gnn_protest_prediction": {
                    "models": ["gnn_social_network_analysis_telegram_groups", "lstm_protest_timing_sequences", "bert_nlp_cantonese_mandarin"],
                    "accuracy": "79_pct_protest_event_prediction_72_hour_horizon",
                    "features": [
                        "social_network_centrality_protest_organizers_influencers_identification",
                        "sentiment_analysis_lihkg_posts_anger_mobilization_keywords",
                        "temporal_patterns_weekend_holidays_anniversary_dates_tiananmen",
                        "spatial_hotspots_admiralty_mong_kok_causeway_bay_clustering"
                    ]
                },
                "preemptive_arrests": [
                    "national_security_law_arrests_10K_plus_detained_2020_2024",
                    "47_democrats_primary_election_subversion_charges_2021_mass_trial",
                    "joshua_wong_agnes_chow_student_leaders_imprisonment",
                    "apple_daily_staff_journalists_arrested_sedition_charges_2021"
                ],
                "strategic_value": "CCP control preservation Hong Kong, protest suppression, one country one system enforcement, autonomy elimination",
                "international_backlash": "UK BNO passport scheme 300K emigration, US sanctions officials, global safe harbor Hong Kongers"
            },
            "great_firewall_nlp_censorship_ai": {
                "description": "Natural language processing for Great Firewall real-time censorship and VPN detection",
                "censorship_scale": "great_firewall_1989_inception_1B_users_blocked_google_facebook_twitter_youtube",
                "blocked_content": [
                    "tiananmen_square_massacre_1989_june_4_tank_man_censorship",
                    "xi_jinping_winnie_pooh_memes_ridicule_prohibited_image_recognition",
                    "falun_gong_spiritual_movement_banned_1999_organ_harvesting_allegations",
                    "dalai_lama_tibet_independence_separatism_keywords_blocked",
                    "covid_19_origin_wuhan_lab_leak_censorship_who_investigation"
                ],
                "nlp_technologies": [
                    "keyword_filtering_tiananmen_64_june_4_homonyms_censorship",
                    "bert_sentiment_analysis_anti_ccp_posts_weibo_wechat_deletion",
                    "image_recognition_protest_symbols_tank_man_hong_kong_umbrellas",
                    "vpn_detection_deep_packet_inspection_shadowsocks_tor_blocking",
                    "homophone_detection_mandarin_wordplay_resistance_memes_ai_learning"
                ],
                "real_time_censorship": [
                    "weibo_posts_deleted_within_minutes_ai_automated_human_review_escalation",
                    "wechat_group_chats_monitored_keyword_triggers_group_dissolution",
                    "live_streaming_douyin_tiktok_political_content_instant_termination",
                    "academic_databases_sci_hub_google_scholar_vpn_access_blocking"
                ],
                "accuracy": "93_pct_sensitive_content_detection_false_positives_overzealous_censorship",
                "circumvention_cat_mouse": [
                    "vpn_usage_100M_chinese_users_shadowsocks_v2ray_obfuscation",
                    "homophone_wordplay_river_crab_hexie_harmonization_resistance_culture",
                    "image_steganography_hidden_messages_photos_ai_detection_evolution",
                    "foreign_sim_cards_hong_kong_macau_roaming_great_firewall_bypass"
                ],
                "strategic_value": "Information control CCP narrative dominance, dissent suppression, ideological conformity enforcement, regime stability",
                "export_model": "Digital authoritarianism global south autocrats, Venezuela Russia Iran great firewall adoption"
            },
            "predictive_policing_stability_maintenance": {
                "description": "Machine learning for predictive policing protest preemption and stability maintenance weiwen",
                "weiwen_system": "stability_maintenance_budget_$196B_2024_exceeds_military_spending_domestic_security",
                "models": ["random_forest_protest_risk_classification", "prophet_seasonal_protest_patterns", "causal_inference_dowhy_grievance_triggers"],
                "prediction_targets": [
                    "labor_unrest_factory_strikes_wage_disputes_migrant_workers",
                    "land_disputes_rural_evictions_local_government_corruption",
                    "environmental_protests_pollution_chemical_plants_nimby_movements",
                    "ethnic_tensions_xinjiang_tibet_inner_mongolia_separatism_risks",
                    "pension_protests_aging_population_social_security_insolvency"
                ],
                "accuracy": "76_pct_mass_incident_prediction_30_day_horizon_weiwen_deployment",
                "preemptive_measures": [
                    "activist_detention_re_education_through_labor_laojiao_abolished_2013_replaced_alternatives",
                    "internet_shutdowns_local_blackouts_protest_zones_coordination_prevention",
                    "forced_relocations_petitioners_beijing_black_jails_provincial_capitals",
                    "surveillance_intensification_protest_hotspots_camera_density_increase_50pct"
                ],
                "economic_cost": "$196B annual weiwen spending 2024, exceeds PLA budget $225B, stability priority over military",
                "strategic_value": "CCP regime survival, social stability maintenance, protest preemption, legitimacy preservation authoritarian model"
            },
            "outlook": {
                "ai_maturity": "very_high_global_leader_surveillance_facial_recognition_deployment",
                "uyghur_surveillance": "very_high_genocide_accusations_ethnic_suppression_technological_totalitarianism",
                "social_credit_system": "high_national_expansion_2025_900M_citizens_behavioral_control",
                "hong_kong_repression": "very_high_autonomy_eliminated_national_security_law_enforcement",
                "great_firewall_censorship": "very_high_information_control_1B_users_ai_automated",
                "predictive_policing": "high_weiwen_budget_exceeds_military_regime_stability_priority",
                "risk_level": "EXTREME_DIGITAL_AUTHORITARIANISM_HUMAN_RIGHTS_VIOLATIONS_GLOBAL_MODEL_EXPORT"
            }
        }
    
    def get_all_frameworks(self) -> List[str]:
        """
        Get list of all available analysis frameworks.
        
        Returns:
            List of framework method names.
        """
        return [
            "assess_strategic_environment",
            "analyze_taiwan_scenario",
            "belt_road_web3_digital_silk_road",
            "quantum_computing_leadership_micius_security",
            "advanced_ai_surveillance_social_credit_uyghur"
        ]
    
    def get_framework_analysis(self, framework_name: str) -> Dict[str, Any]:
        """
        Get analysis from specific framework.
        
        Args:
            framework_name: Name of framework to execute
            
        Returns:
            Framework analysis results dictionary
            
        Raises:
            ValueError: If framework_name not recognized
        """
        # For methods that require parameters, use defaults
        if framework_name == "assess_strategic_environment":
            default_assessment = ChinaThreatAssessment(
                civilizational_claim_score=0.85,
                ccp_stability_index=0.80,
                us_order_strength=0.70,
                taiwan_independence_risk=0.60,
                internal_dissent_level=0.25,
                tech_independence_level=0.65,
                brics_expansion_momentum=0.75,
                surveillance_density=0.90,
                military_modernization_pace=0.80
            )
            return self.assess_strategic_environment(default_assessment)
        elif framework_name == "analyze_taiwan_scenario":
            default_scenario = ChinaTaiwanScenario(
                global_backlash_risk=0.70,
                taiwan_support_status=0.75,
                us_intervention_probability=0.65,
                gray_zone_efficiency=0.70,
                economic_leverage=0.60,
                military_capability_ratio=0.75,
                international_isolation_risk=0.55
            )
            return self.analyze_taiwan_scenario(default_scenario)
        
        frameworks = {
            "belt_road_web3_digital_silk_road": self.belt_road_web3_digital_silk_road,
            "quantum_computing_leadership_micius_security": self.quantum_computing_leadership_micius_security,
            "advanced_ai_surveillance_social_credit_uyghur": self.advanced_ai_surveillance_social_credit_uyghur
        }
        
        if framework_name not in frameworks and framework_name not in ["assess_strategic_environment", "analyze_taiwan_scenario"]:
            raise ValueError(f"Framework '{framework_name}' not found")
        
        if framework_name in frameworks:
            return frameworks[framework_name]()
        
        # Already handled above with defaults
        return {}
    
    def simulate_us_china_crisis(self, crisis_type: str, parameters: Dict[str, float]) -> Dict[str, Any]:
        """Simulate US-China crisis scenarios."""
        
        crisis_scenarios = {
            "taiwan_strait_crisis": {
                "civilizational_claim_score": 0.9,
                "us_order_strength": 0.7,
                "taiwan_independence_risk": 0.8,
                "global_backlash_risk": 0.7,
                "military_capability_ratio": 0.75
            },
            "south_china_sea_confrontation": {
                "civilizational_claim_score": 0.8,
                "us_order_strength": 0.8,
                "military_modernization_pace": 0.8,
                "us_base_proximity": 600,
                "global_backlash_risk": 0.5
            },
            "tech_cold_war": {
                "tech_independence_level": 0.3,
                "us_order_strength": 0.6,
                "ccp_stability_index": 0.7,
                "internal_dissent_level": 0.3,
                "brics_expansion_momentum": 0.8
            },
            "internal_unrest": {
                "ccp_stability_index": 0.4,
                "surveillance_density": 0.9,
                "internal_dissent_level": 0.7,
                "civilizational_claim_score": 0.6,
                "us_order_strength": 0.7
            }
        }
        
        if crisis_type not in crisis_scenarios:
            return {"error": f"Crisis scenario {crisis_type} not defined"}
        
        crisis_params = crisis_scenarios[crisis_type]
        crisis_params.update(parameters)
        
        # Create threat assessment
        threat_assessment = ChinaThreatAssessment(
            civilizational_claim_score=crisis_params.get("civilizational_claim_score", 0.7),
            ccp_stability_index=crisis_params.get("ccp_stability_index", 0.8),
            us_order_strength=crisis_params.get("us_order_strength", 0.7),
            taiwan_independence_risk=crisis_params.get("taiwan_independence_risk", 0.5),
            internal_dissent_level=crisis_params.get("internal_dissent_level", 0.2),
            tech_independence_level=crisis_params.get("tech_independence_level", 0.6),
            brics_expansion_momentum=crisis_params.get("brics_expansion_momentum", 0.7),
            surveillance_density=crisis_params.get("surveillance_density", 0.8),
            military_modernization_pace=crisis_params.get("military_modernization_pace", 0.7)
        )
        
        results = self.assess_strategic_environment(threat_assessment)
        results["crisis_scenario"] = crisis_type
        results["crisis_parameters"] = crisis_params
        
        return results


# Convenience functions
def create_china_analyzer() -> ChinaAnalysisSystem:
    """Create a configured China analysis system."""
    return ChinaAnalysisSystem()

def quick_china_assessment(
    civilizational_claim: float = 0.8,
    ccp_stability: float = 0.8,
    us_order_strength: float = 0.7,
    tech_independence: float = 0.6
) -> Dict[str, Any]:
    """Quick China strategic assessment."""
    analyzer = create_china_analyzer()
    
    assessment = ChinaThreatAssessment(
        civilizational_claim_score=civilizational_claim,
        ccp_stability_index=ccp_stability,
        us_order_strength=us_order_strength,
        taiwan_independence_risk=0.5,
        internal_dissent_level=0.2,
        tech_independence_level=tech_independence,
        brics_expansion_momentum=0.7,
        surveillance_density=0.8,
        military_modernization_pace=0.7
    )
    
    return analyzer.assess_strategic_environment(assessment)


# Export classes
__all__ = [
    'ChinaAnalysisSystem',
    'ChinaThreatAssessment', 
    'ChinaTaiwanScenario',
    'ChinaDoctrine',
    'ChinaThreatVector',
    'create_china_analyzer',
    'quick_china_assessment',
]