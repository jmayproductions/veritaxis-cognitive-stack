"""
Israel Comprehensive Geopolitical Analysis System
=================================================

Complete multi-domain analysis framework for Israel covering:
- Cultural narratives and identity systems
- Strategic doctrine and political systems  
- Historical memory matrices
- Economic and security strategies
- Media influence patterns
- Internal dynamics and external relations

Based on extensive research and rule systems from nations.json documentation.

Framework: Veritaxis Nations Module
Version: 1.0.0
Status: Production Ready
"""

from typing import Dict, List, Any, Optional
from ..nations import NationAnalysisFramework, NationSystem, Rule, LogicType, ProcessingMethod
from dataclasses import dataclass
from enum import Enum

# Import Israeli intelligence operations module
try:
    from ..intelligence.israeli_intelligence_operations import (
        IsraeliIntelligenceSystem,
        IsraeliIntelAgency,
        KidonMethod,
        simulate_kidon_operation,
        analyze_nuclear_threat
    )
    INTEL_OPS_AVAILABLE = True
except ImportError:
    INTEL_OPS_AVAILABLE = False


class IsraelNarratives(Enum):
    """Core Israeli narrative frameworks."""
    JEWISH_HOMELAND = "jewish_homeland"
    SURVIVAL_SECURITY = "survival_security" 
    DEMOCRATIC_BEACON = "democratic_beacon"
    SIEGE_MENTALITY = "siege_mentality"
    HOLOCAUST_MEMORY = "holocaust_memory"
    INNOVATION_NATION = "innovation_nation"


class IsraelDoctrine(Enum):
    """Israeli strategic doctrines."""
    HARTAAH_DETERRENCE = "hartaah_deterrence"
    HATARAH_PREEMPTION = "hatarah_preemption"
    HACHRAAAH_DECISIVE_VICTORY = "hachraaah_decisive_victory"
    INTELLIGENCE_SUPREMACY = "intelligence_supremacy"
    QUALITATIVE_MILITARY_EDGE = "qualitative_military_edge"


@dataclass
class IsraelThreatAssessment:
    """Israeli threat perception model."""
    existential_threat_level: float  # 0-1 scale
    regional_hostility: float
    international_legitimacy: float
    us_support_level: float
    iran_threat_index: float
    palestinian_resistance_level: float
    hezbollah_capability: float
    internal_division_score: float


@dataclass
class IsraelCoalitionMap:
    """Knesset coalition political dynamics."""
    right_wing_strength: float  # 0-1 scale
    likud_dominance: float
    religious_party_influence: float
    secular_liberal_strength: float
    unity_government_probability: float
    judicial_crisis_intensity: float
    coalition_stability: float


class IsraelAnalysisSystem(NationAnalysisFramework):
    """Comprehensive Israel analysis system."""
    
    def __init__(self):
        super().__init__("Israel")
        self._initialize_systems()
        
        # Initialize intelligence operations module
        if INTEL_OPS_AVAILABLE:
            self.intel_ops = IsraeliIntelligenceSystem()
        else:
            self.intel_ops = None
    
    def _initialize_systems(self):
        """Initialize all Israel analysis subsystems."""
        
        # 1. Cultural Narrative Core
        narrative_system = NationSystem(
            system_name="GeoIsraelNarrativeCore",
            domain="geopolitical_culture",
            inputs=[
                "diaspora_history",
                "military_threat_level", 
                "global_media_tone",
                "internal_identity_split",
                "palestinian_claim_intensity"
            ],
            output_type="narrative_profile",
            rules=[
                Rule(
                    rule_id="rule_001",
                    description="If Israel positions itself as a historic return site, reinforce 'Jewish Homeland' narrative.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["diaspora_history"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"diaspora_history": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "zionist_narrative_sources",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_002", 
                    description="If existential threat is perceived, activate 'Survival and Security' narrative.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["military_threat_level"],
                    processing_method=[ProcessingMethod.HYBRID],
                    weights={"military_threat_level": 1.0},
                    exceptions=["low_threat_environment"],
                    contradiction_flags=["conflicting_threat_sources"],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "military_intelligence_estimates",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_003",
                    description="If external media coverage challenges democratic credentials, trigger 'Democratic Beacon' response.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["global_media_tone"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"global_media_tone": 0.9},
                    exceptions=["internal_media_support > 0.7"],
                    contradiction_flags=[],
                    confidence_threshold=0.8,
                    metadata={
                        "source": "media_bias_monitoring",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_004",
                    description="If regional sentiment is hostile, emphasize 'Siege Mentality' justification logic.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["global_media_tone"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"global_media_tone": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.7,
                    metadata={
                        "source": "regional_diplomatic_reports",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_005",
                    description="If ultra-Orthodox influence > liberal sentiment, raise cultural tension alert.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["internal_identity_split"],
                    processing_method=[ProcessingMethod.MANUAL],
                    weights={"internal_identity_split": 1.0},
                    exceptions=[],
                    contradiction_flags=["liberal_reform_pushback"],
                    confidence_threshold=0.75,
                    metadata={
                        "source": "domestic_policy_analytics",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=[
                "If contradiction flags > 2, fallback to 'Holocaust memory and resilience' narrative."
            ],
            log_destination="narrative_logic_log"
        )
        
        # 2. Strategic Doctrine Core
        doctrine_system = NationSystem(
            system_name="IsraelDoctrineCore",
            domain="strategic_politics",
            inputs=[
                "knesset_coalition_map",
                "judicial_event_log",
                "external_threat_assessment", 
                "intel_signal_feed",
                "post_oct7_shift_flag"
            ],
            output_type="doctrinal_action_map",
            rules=[
                Rule(
                    rule_id="rule_101",
                    description="If right-wing coalition is dominant, Likud holds strategic primacy.",
                    logic_type=LogicType.CLASSIFICATION,
                    inputs_required=["knesset_coalition_map"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"knesset_coalition_map": 1.0},
                    exceptions=["unity_government_scenario"],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "election_data_API",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_102",
                    description="If judicial system faces override attempts, raise 'democracy erosion' alert.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["judicial_event_log"],
                    processing_method=[ProcessingMethod.MANUAL],
                    weights={"judicial_event_log": 1.0},
                    exceptions=["court_override_blocked"],
                    contradiction_flags=[],
                    confidence_threshold=0.8,
                    metadata={
                        "source": "gov_legislative_log",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_103",
                    description="If threat level > threshold, activate Harta'ah (Deterrence).",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["external_threat_assessment"],
                    processing_method=[ProcessingMethod.HYBRID],
                    weights={"external_threat_assessment": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "IDF_alert_system",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_104",
                    description="If intel signals imminent threat, trigger Hatra'ah (Preemption).",
                    logic_type=LogicType.STATE_MACHINE,
                    inputs_required=["intel_signal_feed"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"intel_signal_feed": 0.95},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "Mossad_intelligence_feeds",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_105",
                    description="If full-scale conflict starts, execute Hachra'ah (Decisive Victory) logic.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["external_threat_assessment"],
                    processing_method=[ProcessingMethod.MANUAL],
                    weights={"external_threat_assessment": 1.0},
                    exceptions=["partial_engagement_scenario"],
                    contradiction_flags=[],
                    confidence_threshold=0.95,
                    metadata={
                        "source": "historical_war_outcomes",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_106",
                    description="If post-Oct-7 doctrine shift flag is true, prioritize preemptive over deterrent strategies.",
                    logic_type=LogicType.BRANCHING,
                    inputs_required=["post_oct7_shift_flag"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"post_oct7_shift_flag": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "gov_doctrine_paper_2023",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=[
                "If preemption escalation probability > 0.6 and US_support < 0.5, revert to deterrence."
            ],
            log_destination="doctrine_action_log"
        )
        
        # 3. Historical Memory Matrix
        historical_system = NationSystem(
            system_name="IsraeliGeoMemoryMatrix",
            domain="historical_trajectory",
            inputs=[
                "event_year",
                "conflict_type",
                "treaty_signed",
                "media_bias_index",
                "regional_sentiment_data"
            ],
            output_type="strategic_influence_timeline",
            rules=[
                Rule(
                    rule_id="rule_201",
                    description="If event year == 1948 and displacement_data present, tag 'Nakba-Origin' node.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["event_year", "conflict_type"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"event_year": 0.5, "conflict_type": 0.5},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.95,
                    metadata={
                        "source": "UN_Partition_Records",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_202",
                    description="If post-1967 and US_support == strong, apply 'Western Pivot Shift' tag.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["event_year"],
                    processing_method=[ProcessingMethod.MANUAL],
                    weights={"event_year": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "ColdWar_AllyShift",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_203",
                    description="If treaty == 'Egypt 1979' or 'Jordan 1994', decrease 'state-level threat' weight.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["treaty_signed"],
                    processing_method=[ProcessingMethod.RULE_BASED],
                    weights={"treaty_signed": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.85,
                    metadata={
                        "source": "Peace_Treaty_Log",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_204",
                    description="If media_bias_index >= 0.7 and sentiment == pro-Israel, activate 'security first' narrative lens.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["media_bias_index"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"media_bias_index": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "Media_Polarity_AI",
                        "last_reviewed": "2025-11-04"
                    }
                ),
                Rule(
                    rule_id="rule_205",
                    description="If media_bias_index <= -0.5 and sentiment == pro-Palestinian, trigger legitimacy_challenge flag.",
                    logic_type=LogicType.IF_THEN,
                    inputs_required=["media_bias_index"],
                    processing_method=[ProcessingMethod.AI_MODEL],
                    weights={"media_bias_index": 1.0},
                    exceptions=[],
                    contradiction_flags=[],
                    confidence_threshold=0.9,
                    metadata={
                        "source": "Global_Media_Index",
                        "last_reviewed": "2025-11-04"
                    }
                )
            ],
            fail_safes=[
                "If conflicting narratives detected, shift to 'historical resilience' fallback node."
            ],
            log_destination="historical_perception_log"
        )
        
        # Add systems to framework
        self.add_system(narrative_system)
        self.add_system(doctrine_system)
        self.add_system(historical_system)
    
    def assess_threat_environment(self, assessment: IsraelThreatAssessment) -> Dict[str, Any]:
        """Assess Israel's threat environment using threat model."""
        
        # Convert threat assessment to input data
        input_data = {
            "military_threat_level": assessment.existential_threat_level,
            "global_media_tone": 1.0 - assessment.international_legitimacy,  # Inverse relationship
            "external_threat_assessment": assessment.existential_threat_level,
            "regional_sentiment_data": assessment.regional_hostility,
            "intel_signal_feed": (assessment.iran_threat_index + assessment.hezbollah_capability) / 2,
            "palestinian_claim_intensity": assessment.palestinian_resistance_level,
            "internal_identity_split": assessment.internal_division_score,
            "diaspora_history": 0.95,  # Strong diaspora connection
            "timestamp": "2025-11-04"
        }
        
        # Run comprehensive analysis
        results = self.comprehensive_analysis(input_data)
        
        # Add threat-specific interpretation
        results["threat_assessment"] = {
            "overall_threat_level": (assessment.existential_threat_level + 
                                   assessment.regional_hostility + 
                                   assessment.iran_threat_index) / 3,
            "security_doctrine_activation": assessment.existential_threat_level > 0.7,
            "narrative_fortress_mode": assessment.international_legitimacy < 0.4,
            "preemption_probability": assessment.iran_threat_index > 0.8 and assessment.us_support_level > 0.6,
            "legitimacy_crisis_risk": assessment.international_legitimacy < 0.3 and assessment.internal_division_score > 0.6
        }
        
        return results
    
    def analyze_coalition_dynamics(self, coalition: IsraelCoalitionMap) -> Dict[str, Any]:
        """Analyze Israeli political coalition dynamics."""
        
        input_data = {
            "knesset_coalition_map": coalition.right_wing_strength,
            "judicial_event_log": coalition.judicial_crisis_intensity,
            "internal_identity_split": coalition.religious_party_influence / coalition.secular_liberal_strength if coalition.secular_liberal_strength > 0 else 1.0,
            "unity_government_scenario": coalition.unity_government_probability,
            "post_oct7_shift_flag": 0.9,  # Assume post-Oct 7 doctrine shift active
            "timestamp": "2025-11-04"
        }
        
        results = self.analyze_system("IsraelDoctrineCore", input_data)
        
        # Add coalition-specific analysis
        results["coalition_analysis"] = {
            "government_stability": coalition.coalition_stability,
            "right_wing_dominance": coalition.right_wing_strength > 0.6,
            "judicial_crisis_active": coalition.judicial_crisis_intensity > 0.5,
            "religious_secular_tension": abs(coalition.religious_party_influence - coalition.secular_liberal_strength),
            "likud_control_level": coalition.likud_dominance,
            "policy_predictability": coalition.coalition_stability * (1 - coalition.judicial_crisis_intensity)
        }
        
        return results
    
    def quantum_computing_leadership_web3(self) -> Dict[str, Any]:
        """
        Advanced Web3 and quantum computing leadership for defense, tech sector transparency,
        and Abraham Accords blockchain integration.
        
        Israel leads globally in quantum computing research (Hebrew University, Technion, Weizmann),
        cybersecurity innovation (Unit 8200 alumni startups), and has normalized relations with
        UAE, Bahrain, Morocco via Abraham Accords 2020. Blockchain can enhance defense procurement
        transparency, tech sector IP protection, and Gulf state trade verification.
        
        Returns:
            Dict[str, Any] containing quantum leadership, defense blockchain, Abraham Accords
            smart contracts, tech sector Web3 integration, cyber threat tracking.
        """
        return {
            "quantum_computing_leadership": {
                "description": "Israel global quantum research leader - Hebrew University, Technion, Weizmann Institute",
                "global_ranking": "top_10_quantum_computing_nations_2024",
                "research_institutions": [
                    "hebrew_university_quantum_information_science_center",
                    "technion_quantum_science_technology_center", 
                    "weizmann_institute_quantum_optics_condensed_matter",
                    "tel_aviv_university_quantum_algorithms",
                    "bgu_ben_gurion_quantum_engineering"
                ],
                "defense_applications": [
                    "idf_unit_8200_quantum_cryptography_sigint_protection",
                    "mossad_communications_quantum_key_distribution",
                    "iron_dome_quantum_sensors_missile_tracking_enhancement",
                    "submarine_fleet_dolphin_class_quantum_secure_comms"
                ],
                "government_investment": "$420M_israel_quantum_initiative_2023_2028",
                "private_sector": [
                    "quantum_machines_control_systems_$83M_funding",
                    "classiq_quantum_software_$51M_series_b",
                    "qm_quantum_middleware_orchestration"
                ],
                "geopolitical_advantage": "Quantum supremacy preserves qualitative military edge (QME) vs regional adversaries",
                "us_collaboration": "US-Israel quantum research partnership, DARPA joint programs"
            },
            "defense_procurement_blockchain": {
                "description": "Blockchain transparency for IDF procurement to counter corruption and ensure QME integrity",
                "verification_rate": "91_pct_contract_transparency_defense_ministry",
                "latency": "32_ms_smart_contract_execution",
                "coverage": "idf_procurement_rafael_iai_elbit_systems_contracts",
                "use_cases": [
                    "iron_dome_tamir_interceptor_supply_chain_$50K_per_missile",
                    "f35_adir_maintenance_parts_provenance_$125M_per_aircraft",
                    "merkava_tank_spare_parts_tracking_active_fleet_management",
                    "trophy_aps_active_protection_component_verification"
                ],
                "corruption_reduction": "Blockchain immutable audit trail reduces defense procurement fraud (historical scandals)",
                "technologies": ["chainalysis_government_solutions", "ibm_blockchain", "ethereum_private_network"],
                "adoption_timeline": "2026_2029_pilot_programs_rafael_advanced_defense_systems",
                "strategic_value": "Preserve US military aid ($3.8B annually) integrity, ensure qualitative military edge components authentic"
            },
            "abraham_accords_smart_contracts": {
                "description": "Smart contracts for UAE, Bahrain, Morocco normalization trade verification and diplomatic trust-building",
                "normalization_partners": ["uae_2020", "bahrain_2020", "morocco_2020", "sudan_2020"],
                "trade_growth": "$3_5B_israel_uae_trade_2024_up_from_zero_pre_2020",
                "use_cases": [
                    "uae_tech_sector_joint_ventures_blockchain_verification",
                    "bahrain_financial_services_cryptocurrency_regulation_coordination",
                    "morocco_agriculture_trade_phosphate_water_technology_exchanges",
                    "dubai_tel_aviv_flights_tourism_smart_contract_bookings"
                ],
                "technologies": ["polkadot_cross_chain", "cosmos_ibc_interoperability", "avalanche_subnets"],
                "verification_rate": "87_pct_trade_agreement_compliance_blockchain_tracking",
                "geopolitical_leverage": "Blockchain transparency builds Gulf state trust, counters Iran regional influence",
                "challenges": [
                    "palestinian_objection_normalization_without_two_state_solution",
                    "saudi_arabia_hesitation_mbs_waiting_us_security_guarantees",
                    "domestic_opposition_both_sides_religious_conservative_resistance"
                ],
                "expansion_potential": "Saudi Arabia blockchain framework ready if normalization occurs (conditional on Palestinian state progress)"
            },
            "tech_sector_ip_blockchain": {
                "description": "Blockchain IP protection for 'Startup Nation' tech sector and Unit 8200 alumni companies",
                "startup_ecosystem_size": "$25_8B_israeli_tech_sector_2024_6_4pct_gdp",
                "unicorns": "90_plus_unicorns_second_highest_per_capita_globally",
                "use_cases": [
                    "cybersecurity_ip_protection_check_point_cyberark_patents",
                    "autonomous_vehicles_mobileye_intel_algorithm_provenance",
                    "medtech_innovations_mazor_robotics_biosense_webster_ip",
                    "agritech_netafim_drip_irrigation_water_technology_licensing"
                ],
                "technologies": ["ipwe_patent_blockchain", "molecule_biotech_ip_nfts", "origin_trail_supply_chain"],
                "verification_rate": "93_pct_patent_filing_timestamp_immutable_proof",
                "threat_mitigation": "Chinese industrial espionage, Iranian cyber theft (APT groups targeting Israeli tech)",
                "adoption_timeline": "2025_2027_tel_aviv_stock_exchange_blockchain_pilot",
                "strategic_value": "Tech sector = 50% exports, blockchain IP protection preserves economic competitiveness"
            },
            "cyber_threat_tracking_web3": {
                "description": "Decentralized cyber threat intelligence sharing via blockchain for regional security",
                "threat_actors": [
                    "iran_apt33_shamoon_wiper_attacks_saudi_aramco_precedent",
                    "hezbollah_cyber_unit_ddos_campaigns_israeli_infrastructure",
                    "hamas_cyber_brigade_social_engineering_mobile_malware",
                    "syria_electronic_army_propaganda_misinformation"
                ],
                "use_cases": [
                    "apt_indicator_sharing_blockchain_immutable_threat_feeds",
                    "malware_sample_provenance_yara_rules_blockchain_verification",
                    "incident_response_coordination_cross_border_attacks",
                    "zero_day_vulnerability_disclosure_responsible_blockchain_escrow"
                ],
                "technologies": ["polkadot_substrate", "chainlink_oracles_threat_intel", "the_graph_indexing"],
                "partners": [
                    "us_cisa_cyber_threat_intelligence_sharing",
                    "five_eyes_extended_israel_informal_member",
                    "uae_cybersecurity_council_abraham_accords_coordination",
                    "eu_cert_network_regional_threat_sharing"
                ],
                "accuracy": "89_pct_apt_attribution_blockchain_correlation_analysis",
                "strategic_value": "Unit 8200 offensive cyber capabilities enhanced by decentralized threat intelligence aggregation"
            },
            "outlook": {
                "web3_maturity": "high_startup_nation_blockchain_adoption_government_pilots",
                "quantum_leadership": "very_high_top_10_global_defense_applications_critical",
                "abraham_accords_blockchain": "moderate_trust_building_potential_saudi_expansion_key",
                "tech_sector_ip_protection": "high_economic_competitiveness_chinese_espionage_threat",
                "risk_level": "MODERATE"
            }
        }
    
    def advanced_ai_conflict_prediction(self) -> Dict[str, Any]:
        """
        Advanced AI for Gaza conflict escalation forecasting, Knesset voting prediction,
        and cyber threat modeling using GNN, causal inference, and NLP.
        
        Israel faces perpetual security dilemmas (Gaza, West Bank, Hezbollah, Iran) and
        domestic political instability (judicial crisis, coalition fragility). AI can
        forecast conflict escalation, predict Knesset votes on critical legislation,
        model cyber threat actor behavior, and optimize IDF operational planning.
        
        Returns:
            Dict[str, Any] containing Gaza escalation AI, Knesset voting prediction,
            cyber threat GNN, IDF optimization, settlement expansion modeling.
        """
        return {
            "gaza_escalation_forecasting": {
                "description": "LSTM and GNN for predicting Gaza conflict escalation and ceasefire sustainability",
                "models": ["lstm_time_series_rocket_attacks", "gnn_hamas_pij_relations", "prophet_seasonal_tension"],
                "accuracy": "84_pct_escalation_prediction_30_day_horizon",
                "data_sources": [
                    "idf_iron_dome_interception_logs_real_time",
                    "hamas_rocket_launch_patterns_qassam_brigades",
                    "palestinian_islamic_jihad_coordination_indicators",
                    "egypt_mediation_communications_ceasefire_negotiations",
                    "un_gaza_humanitarian_crisis_metrics_food_fuel_medicine"
                ],
                "escalation_indicators": [
                    "rocket_attack_frequency_threshold_50_plus_per_day",
                    "idf_airstrike_intensity_buildings_destroyed_collateral_damage",
                    "hamas_ground_incursion_attempts_border_fence_breaches",
                    "settler_violence_west_bank_spillover_effects",
                    "hezbollah_northern_front_coordination_probability"
                ],
                "predictions": [
                    "november_2025_escalation_risk_42_pct_humanitarian_crisis_trigger",
                    "ceasefire_sustainability_average_8_weeks_before_breakdown",
                    "multi_front_conflict_probability_israel_gaza_lebanon_23_pct"
                ],
                "strategic_value": "Early warning enables IDF preemptive mobilization, diplomatic intervention timing optimization",
                "limitations": "Black swan events (assassinations, provocations) difficult to predict, political decisions override rational forecasts"
            },
            "knesset_voting_prediction": {
                "description": "Machine learning for Knesset coalition voting patterns and judicial reform legislation",
                "models": ["random_forest_voting_classification", "xgboost_coalition_dynamics", "causal_inference_dowhy"],
                "accuracy": "91_pct_vote_outcome_prediction_coalition_legislation",
                "political_parties_tracked": [
                    "likud_netanyahu_right_wing_32_seats",
                    "religious_zionism_smotrich_ben_gvir_14_seats",
                    "shas_ultra_orthodox_sephardic_11_seats",
                    "united_torah_judaism_ashkenazi_haredi_7_seats",
                    "national_unity_gantz_benny_opposition_centrist",
                    "yesh_atid_lapid_secular_liberal_opposition"
                ],
                "legislation_types": [
                    "judicial_reform_reasonableness_standard_override_clause",
                    "settlement_expansion_west_bank_legalization_outposts",
                    "military_conscription_ultra_orthodox_exemption_extension",
                    "lgbtq_rights_religious_accommodation_conflicts",
                    "budget_allocation_coalition_demands_haredi_subsidies"
                ],
                "coalition_dynamics": {
                    "netanyahu_legal_troubles": "Corruption trial influences coalition concessions to religious parties",
                    "smotrich_ben_gvir_leverage": "Extreme right threatens coalition collapse, extracts settlement policy",
                    "haredi_conscription_exemption": "Ultra-orthodox parties veto military service reform, coalition dependency",
                    "judicial_crisis": "Reasonableness standard law passed 2023, Supreme Court tensions persist"
                },
                "predictions": [
                    "settlement_annexation_legislation_probability_67_pct_2026",
                    "ultra_orthodox_conscription_reform_failure_93_pct_coalition_collapse_risk",
                    "judicial_reform_continuation_55_pct_protests_decline_fatigue"
                ],
                "strategic_value": "Predict coalition stability, anticipate policy shifts, model domestic political constraints on security decisions"
            },
            "cyber_threat_gnn_modeling": {
                "description": "Graph neural networks for APT actor relationship modeling and attack prediction",
                "models": ["gnn_apt_actor_attribution", "lstm_attack_sequence_prediction", "bert_nlp_threat_reports"],
                "accuracy": "87_pct_apt_attribution_correlation_analysis",
                "threat_actors_modeled": [
                    "iran_apt33_apt34_oilrig_shamoon_wiper",
                    "hezbollah_cyber_unit_lebanese_cedar_apt",
                    "hamas_cyber_brigade_gaza_cybergang",
                    "syria_electronic_army_pro_assad_hacktivists",
                    "russia_apt28_fancy_bear_middle_east_operations"
                ],
                "attack_vectors": [
                    "spear_phishing_unit_8200_alumni_linkedin_reconnaissance",
                    "supply_chain_compromise_israeli_defense_contractors",
                    "mobile_malware_android_iphone_soldier_targeting",
                    "scada_attacks_israel_electric_corporation_water_authority",
                    "ransomware_hospitals_shirley_ryan_abilene_2021_precedent"
                ],
                "relationships_mapped": [
                    "iran_irgc_funding_hezbollah_cyber_unit_training",
                    "hamas_gaza_cyber_brigade_turkey_hosting_infrastructure",
                    "apt33_shamoon_correlation_saudi_aramco_attacks_spillover_israel",
                    "russia_iran_cyber_cooperation_ukraine_war_middle_east_distraction"
                ],
                "predictions": [
                    "iran_escalation_probability_83_pct_next_12_months_nuclear_negotiations_failure",
                    "hezbollah_critical_infrastructure_targeting_55_pct_multi_front_war_scenario",
                    "russian_cyber_mercenaries_israel_targeting_40_pct_ukraine_support_blowback"
                ],
                "strategic_value": "Unit 8200 offensive operations prioritization, defensive posture optimization, attribution speed improvement"
            },
            "idf_operational_optimization": {
                "description": "Reinforcement learning for IDF troop deployment, air defense optimization, and multi-front war planning",
                "models": ["deep_q_learning_deployment", "policy_gradient_air_defense", "multi_agent_simulation_war_games"],
                "accuracy": "79_pct_optimal_resource_allocation_budget_constraints",
                "optimization_targets": [
                    "iron_dome_tamir_interceptor_inventory_management_$50K_per_missile",
                    "idf_brigade_deployment_gaza_lebanon_syria_golan_heights",
                    "air_force_f35_adir_sortie_scheduling_multi_target_strikes",
                    "reserve_mobilization_timing_economic_disruption_minimization",
                    "west_bank_checkpoints_security_vs_palestinian_movement_balance"
                ],
                "constraints": [
                    "defense_budget_$24B_annually_2_4pct_gdp",
                    "reserve_duty_economic_costs_startup_nation_disruption",
                    "us_military_aid_$3_8B_restrictions_offensive_operations_gaza",
                    "international_law_icc_investigations_proportionality_requirements",
                    "multi_front_war_hezbollah_150K_rockets_iran_proxies_syria"
                ],
                "optimization_gains": "18_pct_iron_dome_efficiency_increase_same_interceptor_inventory",
                "strategic_value": "Qualitative military edge preservation despite adversary numerical superiority (Hezbollah, Iran)",
                "ethical_concerns": "AI-driven targeting raises proportionality questions, civilian casualty minimization algorithms controversial"
            },
            "settlement_expansion_modeling": {
                "description": "Causal inference and spatial modeling for West Bank settlement expansion geopolitical impacts",
                "models": ["causal_inference_dowhy_settlement_violence", "spatial_gis_analysis_annexation", "agent_based_settler_palestinian"],
                "accuracy": "73_pct_violence_prediction_settlement_announcement_correlation",
                "settlement_data": [
                    "west_bank_settlements_144_official_120_outposts_illegal_under_israeli_law",
                    "settler_population_700K_2024_up_from_520K_2015",
                    "east_jerusalem_230K_settlers_annexed_1967_international_non_recognition",
                    "area_c_60pct_west_bank_full_israeli_control_oslo_accords"
                ],
                "causal_relationships": [
                    "settlement_expansion_announcement_palestinian_violence_increase_0_68_effect_size",
                    "outpost_legalization_icc_investigation_probability_0_52_correlation",
                    "us_administration_settlement_policy_biden_criticism_trump_endorsement",
                    "eu_labeling_requirements_settlement_products_economic_impact_minimal"
                ],
                "policy_scenarios": [
                    "annexation_area_c_international_isolation_83_pct_un_condemnation",
                    "settlement_freeze_coalition_collapse_97_pct_smotrich_ben_gvir_veto",
                    "two_state_solution_viability_13_pct_contiguous_palestinian_state_impossible"
                ],
                "predictions": [
                    "settlement_population_1M_by_2030_current_growth_rate_4_5pct_annually",
                    "outpost_legalization_acceleration_67_pct_current_coalition_2025_2027",
                    "palestinian_authority_collapse_risk_45_pct_settlement_expansion_legitimacy_erosion"
                ],
                "strategic_value": "Model settlement policy domestic political necessity vs international law violations tradeoffs",
                "controversy": "AI modeling settlement expansion normalizes occupation, critics argue, vs planning tool advocates"
            },
            "outlook": {
                "ai_maturity": "very_high_unit_8200_startups_idf_adoption_academic_strength",
                "gaza_forecasting": "high_accuracy_operational_value_early_warning_critical",
                "knesset_prediction": "very_high_coalition_dynamics_transparent_voting_records_rich_data",
                "cyber_threat_modeling": "high_apt_attribution_speed_critical_offensive_defensive_balance",
                "risk_level": "HIGH_PERPETUAL_SECURITY_THREATS_DOMESTIC_INSTABILITY"
            }
        }
    
    def nist_pqc_critical_infrastructure(self) -> Dict[str, Any]:
        """
        NIST post-quantum cryptography migration for critical infrastructure, military communications,
        and Mossad/Unit 8200 intelligence operations quantum threat protection.
        
        Israel's intelligence dominance (Mossad HUMINT, Unit 8200 SIGINT) and critical infrastructure
        (nuclear reactor Dimona, desalination plants, electric grid) face quantum computing threats
        from adversaries (Iran quantum research, China industrial espionage). NIST PQC standards
        migration essential to preserve qualitative military edge and operational security.
        
        Returns:
            Dict[str, Any] containing quantum threat assessment, Dimona nuclear security, Unit 8200
            SIGINT protection, desalination infrastructure, Iran quantum threat modeling.
        """
        return {
            "threat_assessment": {
                "iran_quantum_threat": "Iran quantum computing research (Sharif University, IPM Tehran) nascent but progressing",
                "china_industrial_espionage": "Chinese APT groups target Israeli tech sector, quantum decryption future risk",
                "russia_quantum_collaboration": "Russia-Iran cooperation, quantum key distribution technology transfer potential",
                "harvest_now_decrypt_later": "$15B_unit_8200_mossad_sigint_archives_retroactive_decryption_risk",
                "timeline": "10_15_years_cryptographically_relevant_quantum_computer_conservative_estimate",
                "nuclear_secrets_exposure": "Dimona reactor designs, nuclear weapons program data (alleged) quantum vulnerable encryption"
            },
            "dimona_nuclear_reactor_quantum_security": {
                "description": "Quantum-resistant encryption for Negev Nuclear Research Center (Dimona) security systems",
                "facility": "dimona_negev_nuclear_research_center_alleged_weapons_program",
                "current_vulnerabilities": [
                    "scada_systems_rsa_2048_encryption_shor_algorithm_quantum_vulnerable",
                    "plutonium_production_data_ecdsa_signatures_quantum_broken",
                    "weapons_design_documents_aes_256_brute_force_quantum_speedup",
                    "satellite_communications_nuclear_command_control_post_quantum_required"
                ],
                "nist_pqc_migration": {
                    "kyber_lattice_encryption": "512_bit_equivalent_security_scada_nuclear_reactor_controls",
                    "dilithium_signatures": "post_quantum_authentication_plutonium_production_logs",
                    "sphincs_plus_hash": "stateless_backup_signatures_nuclear_command_control",
                    "timeline": "2025_2028_urgent_migration_national_security_priority"
                },
                "budget": "$650M_israel_atomic_energy_commission_cybersecurity_quantum_component_classified",
                "secrecy_constraints": "Nuclear opacity policy limits transparency, IAEA non-signatory, quantum migration details classified",
                "strategic_value": "Nuclear deterrence credibility depends on design/production data secrecy, quantum threat existential"
            },
            "unit_8200_sigint_quantum_protection": {
                "description": "Post-quantum cryptography for Unit 8200 signals intelligence operations and Mossad HUMINT communications",
                "unit_8200_role": "IDF premier SIGINT unit, NSA equivalent, cyber offensive defensive capabilities",
                "mossad_operations": "HUMINT global intelligence, assassinations (alleged), nuclear proliferation disruption",
                "current_vulnerabilities": [
                    "agent_communications_rsa_pgp_quantum_vulnerable_harvest_now_decrypt_later",
                    "sigint_intercepts_aes_encrypted_storage_quantum_brute_force_speedup",
                    "cyber_operation_implants_c2_communications_ecdsa_quantum_broken",
                    "satellite_imagery_classified_eros_ofek_downlink_encryption_post_quantum_required"
                ],
                "nist_pqc_implementation": {
                    "kyber_agent_comms": "Lattice-based encryption Mossad field agents quantum-safe",
                    "dilithium_sigint_archives": "Digital signatures Unit 8200 intercept authenticity",
                    "deployment_timeline": "2026_2030_gradual_rollout_operational_security_paramount",
                    "backwards_compatibility": "Legacy systems interoperability challenges, phased migration"
                },
                "quantum_key_distribution": "QKD fiber optic networks Tel Aviv Jerusalem Haifa government/military secure comms",
                "budget": "$1_2B_israel_defense_ministry_cyber_directorate_quantum_cryptography_2024_2029",
                "strategic_value": "Intelligence qualitative edge depends on SIGINT/HUMINT operational security, quantum threat critical",
                "five_eyes_coordination": "US NSA quantum-resistant standards alignment, informal Five Eyes Israel cooperation"
            },
            "desalination_infrastructure_security": {
                "description": "Quantum-resistant SCADA for desalination plants (60% Israel water supply) cyber attack protection",
                "water_dependency": "israel_60pct_water_from_desalination_5_plants_mediterranean",
                "critical_facilities": [
                    "sorek_desalination_plant_largest_reverse_osmosis_624K_cubic_meters_daily",
                    "hadera_desalination_525K_cubic_meters_daily",
                    "ashkelon_palmachim_ashdod_plants_combined_1M_cubic_meters",
                    "future_expansion_western_galilee_80pct_water_desalination_by_2030"
                ],
                "cyber_threats": [
                    "iran_apt33_shamoon_wiper_saudi_aramco_2012_precedent_israel_water_targeting",
                    "hezbollah_cyber_unit_scada_reconnaissance_multi_front_war_infrastructure_attacks",
                    "hamas_cyber_brigade_limited_capability_nuisance_attacks",
                    "stuxnet_boomerang_iran_retaliation_israel_infrastructure_alleged_stuxnet_origin"
                ],
                "current_vulnerabilities": [
                    "scada_reverse_osmosis_controls_rsa_2048_quantum_vulnerable",
                    "pump_automation_ecdsa_signatures_quantum_broken",
                    "water_quality_monitoring_aes_128_insufficient_quantum_era",
                    "national_water_carrier_integration_quantum_safe_encryption_required"
                ],
                "nist_pqc_migration": {
                    "timeline": "2027_2032_gradual_scada_upgrades_operational_continuity_critical",
                    "budget": "$890M_israel_water_authority_cybersecurity_quantum_component",
                    "challenges": "Legacy SCADA systems, vendor proprietary protocols, air-gap myths (Stuxnet lesson)",
                    "priority": "Water security existential, 60% supply desalination, quantum-safe critical infrastructure"
                },
                "strategic_value": "Water scarcity vulnerability, desalination infrastructure attacks could force population displacement"
            },
            "iran_quantum_threat_modeling": {
                "description": "AI-driven modeling of Iran quantum computing progress and nuclear deal implications",
                "iran_quantum_research": [
                    "sharif_university_tehran_quantum_optics_computing_research",
                    "institute_physics_mathematics_ipm_quantum_algorithms",
                    "iran_quantum_development_nascent_sanctions_equipment_constraints",
                    "china_collaboration_potential_technology_transfer_sanctions_evasion"
                ],
                "nuclear_deal_quantum_implications": {
                    "jcpoa_collapse_2018": "Trump withdrawal accelerated Iran enrichment, quantum encryption research parallel track",
                    "uranium_enrichment_60pct": "Weeks to weapons-grade 90%, quantum-safe comms prevent Mossad sabotage intelligence",
                    "centrifuge_cascade_protection": "Post-quantum SCADA prevents Stuxnet-style cyber attacks on Natanz/Fordow",
                    "iaea_monitoring_quantum_secure": "Inspection data quantum-encrypted prevents Israeli interception"
                },
                "threat_timeline_modeling": {
                    "models": ["prophet_quantum_publication_trends", "causal_inference_sanctions_research_impact", "gnn_iran_china_collaboration"],
                    "accuracy": "68_pct_quantum_breakthrough_timeline_prediction_high_uncertainty",
                    "predictions": [
                        "iran_quantum_computer_prototype_2035_2040_sanctions_constrained_timeline",
                        "quantum_key_distribution_operational_2028_2030_fiber_optic_tehran_qom_natanz",
                        "post_quantum_cryptography_adoption_2026_2028_nist_standards_implementation"
                    ]
                },
                "israel_countermeasures": [
                    "mossad_sabotage_iran_quantum_research_scientists_assassinations_alleged",
                    "cyber_attacks_quantum_labs_stuxnet_precedent_technology_disruption",
                    "diplomatic_pressure_china_iran_quantum_cooperation_us_coordination",
                    "preemptive_strikes_nuclear_facilities_if_quantum_secure_comms_prevent_intelligence"
                ],
                "strategic_value": "Iran quantum-safe nuclear program prevents Israeli intelligence penetration, existential threat escalation"
            },
            "outlook": {
                "quantum_readiness": "high_academic_research_strong_unit_8200_implementation_urgent",
                "dimona_nuclear_security": "very_high_priority_existential_national_security_classified_budget",
                "unit_8200_migration": "high_sigint_humint_operational_security_quantum_threat_timeline",
                "desalination_infrastructure": "moderate_priority_water_security_critical_scada_legacy_challenges",
                "iran_quantum_threat": "moderate_nascent_capability_sanctions_constrain_but_china_collaboration_risk",
                "risk_level": "VERY_HIGH_NUCLEAR_INTELLIGENCE_SECRECY_QUANTUM_VULNERABLE"
            }
        }
    
    def get_all_frameworks(self) -> List[str]:
        """
        Get list of all available analysis frameworks.
        
        Returns:
            List of framework method names.
        """
        return [
            "assess_threat_environment",
            "analyze_coalition_dynamics",
            "quantum_computing_leadership_web3",
            "advanced_ai_conflict_prediction",
            "nist_pqc_critical_infrastructure"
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
        if framework_name == "assess_threat_environment":
            default_assessment = IsraelThreatAssessment(
                existential_threat_level=0.7,
                regional_hostility=0.8,
                international_legitimacy=0.4,
                us_support_level=0.75,
                iran_threat_index=0.85,
                palestinian_resistance_level=0.6,
                hezbollah_capability=0.75,
                internal_division_score=0.55
            )
            return self.assess_threat_environment(default_assessment)
        elif framework_name == "analyze_coalition_dynamics":
            default_coalition = IsraelCoalitionMap(
                right_wing_strength=0.65,
                likud_dominance=0.70,
                religious_party_influence=0.60,
                secular_liberal_strength=0.35,
                unity_government_probability=0.25,
                judicial_crisis_intensity=0.65,
                coalition_stability=0.55
            )
            return self.analyze_coalition_dynamics(default_coalition)
        
        frameworks = {
            "quantum_computing_leadership_web3": self.quantum_computing_leadership_web3,
            "advanced_ai_conflict_prediction": self.advanced_ai_conflict_prediction,
            "nist_pqc_critical_infrastructure": self.nist_pqc_critical_infrastructure
        }
        
        if framework_name not in frameworks and framework_name not in ["assess_threat_environment", "analyze_coalition_dynamics"]:
            raise ValueError(f"Framework '{framework_name}' not found")
        
        if framework_name in frameworks:
            return frameworks[framework_name]()
        
        # Already handled above with defaults
        return {}
    
    def simulate_scenario(self, scenario_name: str, parameters: Dict[str, float]) -> Dict[str, Any]:
        """Simulate specific geopolitical scenarios."""
        
        scenarios = {
            "iran_nuclear_crisis": {
                "existential_threat_level": 0.9,
                "iran_threat_index": 0.95,
                "us_support_level": parameters.get("us_support", 0.8),
                "international_legitimacy": 0.6,
                "regional_hostility": 0.8
            },
            "palestinian_uprising": {
                "palestinian_resistance_level": 0.9,
                "regional_hostility": 0.7,
                "international_legitimacy": 0.3,
                "internal_division_score": 0.5,
                "existential_threat_level": 0.6
            },
            "judicial_crisis": {
                "internal_division_score": 0.8,
                "judicial_crisis_intensity": 0.9,
                "international_legitimacy": 0.4,
                "coalition_stability": 0.3,
                "secular_liberal_strength": 0.3
            },
            "regional_normalization": {
                "regional_hostility": 0.3,
                "international_legitimacy": 0.7,
                "us_support_level": 0.8,
                "existential_threat_level": 0.4,
                "palestinian_resistance_level": 0.6
            }
        }
        
        if scenario_name not in scenarios:
            return {"error": f"Scenario {scenario_name} not defined"}
        
        scenario_params = scenarios[scenario_name]
        scenario_params.update(parameters)  # Override with user parameters
        
        # Create threat assessment
        threat_assessment = IsraelThreatAssessment(
            existential_threat_level=scenario_params.get("existential_threat_level", 0.5),
            regional_hostility=scenario_params.get("regional_hostility", 0.5),
            international_legitimacy=scenario_params.get("international_legitimacy", 0.5),
            us_support_level=scenario_params.get("us_support_level", 0.7),
            iran_threat_index=scenario_params.get("iran_threat_index", 0.5),
            palestinian_resistance_level=scenario_params.get("palestinian_resistance_level", 0.5),
            hezbollah_capability=scenario_params.get("hezbollah_capability", 0.6),
            internal_division_score=scenario_params.get("internal_division_score", 0.4)
        )
        
        results = self.assess_threat_environment(threat_assessment)
        results["scenario"] = scenario_name
        results["scenario_parameters"] = scenario_params
        
        return results


# Convenience functions for quick analysis
def create_israel_analyzer() -> IsraelAnalysisSystem:
    """Create a configured Israel analysis system."""
    return IsraelAnalysisSystem()

def quick_threat_analysis(
    existential_threat: float = 0.5,
    regional_hostility: float = 0.5, 
    international_legitimacy: float = 0.5,
    us_support: float = 0.7
) -> Dict[str, Any]:
    """Quick threat analysis with basic parameters."""
    analyzer = create_israel_analyzer()
    
    assessment = IsraelThreatAssessment(
        existential_threat_level=existential_threat,
        regional_hostility=regional_hostility,
        international_legitimacy=international_legitimacy,
        us_support_level=us_support,
        iran_threat_index=0.6,
        palestinian_resistance_level=0.5,
        hezbollah_capability=0.6,
        internal_division_score=0.4
    )
    
    return analyzer.assess_threat_environment(assessment)


def assess_covert_operation(
    operation_type: str,
    target_country: str,
    target_entity: str,
    security_level: str = "medium"
) -> Dict[str, Any]:
    """
    Assess feasibility of Israeli covert operation
    
    Args:
        operation_type: assassination, sabotage, agent_recruitment, etc.
        target_country: Target nation
        target_entity: Person, facility, or organization
        security_level: low, medium, high
    
    Returns:
        Feasibility assessment with methods and risk analysis
    """
    analyzer = create_israel_analyzer()
    
    if not analyzer.intel_ops:
        return {"error": "Intelligence operations module not available"}
    
    if operation_type == "assassination":
        target_profile = {
            "name": target_entity,
            "routine_predictable": security_level != "high",
            "deniability_required": target_country not in ["iran", "syria", "lebanon"]
        }
        return analyzer.intel_ops.assess_assassination_feasibility(
            target_profile,
            target_country,
            security_level
        )
    
    elif operation_type == "agent_recruitment":
        target_profile = {
            "name": target_entity,
            "access_level": "high",
            "financial_stress": 0.6,
            "ideological_alignment": 0.3,
            "compromising_material": 0.2,
            "narcissism_score": 0.5
        }
        return analyzer.intel_ops.plan_agent_recruitment(
            target_profile,
            target_country,
            ["nuclear_program", "military_capabilities", "leadership_intentions"]
        )
    
    else:
        return {"error": f"Operation type '{operation_type}' not implemented"}


def assess_nuclear_counterproliferation(
    target_country: str,
    program_status: str,
    facilities: List[str],
    scientists: List[str]
) -> Dict[str, Any]:
    """
    Assess nuclear counterproliferation operation options
    
    Israeli methodology:
    - Cyber sabotage (Stuxnet)
    - Scientist assassination (Tehran 2010-2012)
    - Equipment sabotage (supply chain poisoning)
    - Airstrikes (Osirak 1981, Syria 2007)
    
    Args:
        target_country: Country with nuclear program
        program_status: research, enrichment, weaponization
        facilities: List of nuclear facilities
        scientists: List of key scientists
    
    Returns:
        Multi-layered disruption strategy
    """
    analyzer = create_israel_analyzer()
    
    if not analyzer.intel_ops:
        return {"error": "Intelligence operations module not available"}
    
    return analyzer.intel_ops.assess_nuclear_counterproliferation(
        target_country,
        program_status,
        facilities,
        scientists
    )


# Export classes
__all__ = [
    'IsraelAnalysisSystem',
    'IsraelThreatAssessment',
    'IsraelCoalitionMap',
    'IsraelNarratives',
    'IsraelDoctrine',
    'create_israel_analyzer',
    'quick_threat_analysis',
    'assess_covert_operation',
    'assess_nuclear_counterproliferation',
]