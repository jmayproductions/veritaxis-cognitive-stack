"""
Unified Nations Analysis Access Module
=====================================

Centralized access point for all 29 nation analysis systems.
Supports comprehensive geopolitical analysis across multiple countries
with unified API and cross-national comparative analysis.

Current Nations Supported:
- Israel (comprehensive Middle East analysis)
- China (economic and strategic competition analysis)
- United States (global hegemony and alliance management)
- Russia (hybrid warfare and energy diplomacy)
- Iran (regional influence and nuclear strategy)
- Turkey (regional power and NATO balancing)
- India (strategic autonomy and Quad partnership)
- Pakistan (hybrid warfare and nuclear deterrence)
- Saudi Arabia (Vision 2030 and energy transition)
- UAE (economic diversification and regional hub)
- Egypt (Suez Canal leverage and Gaza mediation)
- Brazil (BRICS leadership and multicultural democracy)
- Japan (US alliance and Indo-Pacific leadership)
- South Korea (Korean Wave and technological innovation)
- France (EU leadership and nuclear deterrence)
- Germany (Zeitenwende transformation and EU anchor)
- Australia (AUKUS partnership and Indo-Pacific leadership)
- Spain (EU integration and regional autonomy challenges)
- Italy (Mediterranean anchor and EU Big 4 completion)
- Poland (NATO Eastern flank anchor and Visegrád leadership)
- Netherlands (high-tech progressive hub and Benelux leader)
- Belgium (EU/NATO headquarters and linguistic federalism)
- Portugal (Atlantic gateway and Lusophone influence)
- Denmark (Nordic leadership hub and Arctic strategy)
- Austria (Central European bridge and neutrality doctrine)
- Czech Republic (Central European transformation and automotive hub)
- Albania (Western Balkan EU candidate and NATO member)
- Algeria (African energy superpower and non-aligned regional leader)
- Angola (African oil superpower and post-conflict reconstruction success)
- Thailand (Southeast Asian regional power and ASEAN leadership)
- Indonesia (archipelago maritime power and ASEAN co-leader)

Regional Analysis Capabilities:
- Indo-Pacific: United States, China, Japan, South Korea, Australia, India, Thailand, Indonesia
- Southeast Asia: Thailand (ASEAN leadership and Buddhist cultural influence), Indonesia (archipelago maritime power and non-aligned leadership)
- Europe: France, Germany, Spain, Italy, Poland, Netherlands, Belgium, Portugal, Denmark, Austria, Czech Republic
- Western Balkans: Albania
- North Africa: Algeria  
- Southern Africa: Angola
- Arab World: Saudi Arabia, UAE, Egypt, Algeria
- OPEC Energy: Saudi Arabia, UAE, Algeria, Angola
- Non-Aligned Movement: India, Brazil, Algeria, Angola, Thailand, Indonesia
- Lusophone World: Brazil, Angola
- Post-Conflict Reconstruction: Angola
- Buddhist Cultural Sphere: Thailand
- Democratic Transition Models: Thailand
- Islamic Democracy Models: Indonesia
- Critical Resource Powers: Indonesia

Framework: Veritaxis Nations Module
Version: 2.0.0
Status: Production Ready
"""

from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
import importlib
from ..nations import NationAnalysisFramework


class AvailableNations(Enum):
    """All available nation analysis systems."""
    ISRAEL = "israel"
    CHINA = "china"
    UNITED_STATES = "united_states"
    RUSSIA = "russia"
    IRAN = "iran"
    TURKEY = "turkey"
    INDIA = "india"
    PAKISTAN = "pakistan"
    SAUDI_ARABIA = "saudi_arabia"
    UAE = "uae"
    EGYPT = "egypt"
    BRAZIL = "brazil"
    JAPAN = "japan"
    SOUTH_KOREA = "south_korea"
    FRANCE = "france"
    GERMANY = "germany"
    AUSTRALIA = "australia"
    SPAIN = "spain"
    ITALY = "italy"
    POLAND = "poland"
    NETHERLANDS = "netherlands"
    BELGIUM = "belgium"
    PORTUGAL = "portugal"
    DENMARK = "denmark"
    AUSTRIA = "austria"
    CZECH_REPUBLIC = "czech_republic"
    ALBANIA = "albania"
    ALGERIA = "algeria"
    ANGOLA = "angola"
    THAILAND = "thailand"
    INDONESIA = "indonesia"


class RegionalBlocs(Enum):
    """Regional analysis groupings."""
    MIDDLE_EAST = ["israel", "iran", "turkey", "saudi_arabia", "uae", "egypt"]
    SOUTH_ASIA = ["india", "pakistan"]
    EAST_ASIA = ["china", "japan", "south_korea"]
    SOUTHEAST_ASIA = ["thailand", "indonesia"]
    LATIN_AMERICA = ["brazil"]
    EUROPE = ["france", "germany", "spain", "italy", "poland", "netherlands", "belgium", "portugal", "denmark", "austria", "czech_republic", "albania"]
    OCEANIA = ["australia"]
    WESTERN_EUROPE = ["france", "germany", "spain", "italy", "netherlands", "belgium", "portugal", "denmark", "austria", "czech_republic", "albania"]
    SOUTHERN_EUROPE = ["spain", "italy", "portugal"]
    EASTERN_EUROPE = ["poland"]
    CENTRAL_EUROPE = ["germany", "poland", "austria", "czech_republic"]
    BALKAN_STATES = ["albania"]
    
    # African and Middle Eastern Regional Blocs
    AFRICA = ["algeria", "angola"]
    NORTH_AFRICA = ["algeria"]
    SOUTHERN_AFRICA = ["angola"]
    ARAB_STATES = ["saudi_arabia", "uae", "egypt", "algeria"]
    ANGLO_SPHERE = ["united_states", "australia"]
    GULF_COOPERATION = ["saudi_arabia", "uae"]
    GREAT_POWERS = ["china", "united_states", "russia", "france", "germany"]
    NATO_MEMBERS = ["united_states", "turkey", "france", "germany", "spain", "italy", "poland", "netherlands", "belgium", "portugal", "denmark", "czech_republic", "albania"]
    EU_MEMBERS = ["france", "germany", "spain", "italy", "poland", "netherlands", "belgium", "portugal", "denmark", "austria", "czech_republic"]
    EU_CANDIDATES = ["albania"]
    EU_CORE = ["france", "germany", "spain", "italy", "poland", "netherlands", "belgium", "portugal", "denmark", "austria", "czech_republic"]
    EU_FOUNDING_MEMBERS = ["france", "germany", "italy", "netherlands", "belgium"]
    NUCLEAR_POWERS = ["china", "united_states", "russia", "india", "pakistan", "israel", "france"]
    QUAD_ALLIANCE = ["united_states", "india", "japan", "australia"]
    AUKUS_ALLIANCE = ["united_states", "australia"]
    ABRAHAM_ACCORDS = ["israel", "uae"]
    BRICS_ALLIANCE = ["china", "russia", "india", "brazil", "indonesia"]
    US_ALLIES = ["united_states", "israel", "japan", "south_korea", "australia", "thailand", "spain", "italy", "poland", "netherlands", "belgium", "portugal", "denmark", "austria", "czech_republic", "albania"]
    WESTERN_ALLIANCE = ["united_states", "france", "germany", "australia", "spain", "italy", "poland", "netherlands", "belgium", "portugal", "denmark", "austria", "czech_republic", "albania"]
    INDO_PACIFIC_DEMOCRACIES = ["united_states", "india", "japan", "south_korea", "australia", "thailand", "indonesia"]
    FIVE_EYES = ["united_states", "australia"]
    G7_MEMBERS = ["united_states", "japan", "germany", "france", "italy"]
    MEDITERRANEAN_POWERS = ["spain", "italy", "turkey", "egypt"]
    EUROZONE_MEMBERS = ["france", "germany", "spain", "italy", "poland", "netherlands", "belgium", "portugal", "austria"]
    VISEGRAD_GROUP = ["poland", "czech_republic"]
    
    # Energy and Strategic Alignment Blocs
    OPEC_MEMBERS = ["saudi_arabia", "uae", "algeria", "angola"]
    ENERGY_EXPORTERS = ["russia", "saudi_arabia", "uae", "algeria", "angola"]
    NON_ALIGNED = ["india", "turkey", "saudi_arabia", "egypt", "south_africa", "mexico", "indonesia"]
    
    # Cultural and Development Blocs
    LUSOPHONE_WORLD = ["brazil", "angola"]
    POST_CONFLICT_STATES = ["angola"]
    BUDDHIST_CULTURAL_SPHERE = ["thailand"]
    DEMOCRATIC_TRANSITION_MODELS = ["thailand"]
    ASEAN_LEADERS = ["thailand", "indonesia"]
    NATO_EASTERN_FLANK = ["poland"]
    THREE_SEAS_INITIATIVE = ["poland"]
    BENELUX = ["netherlands", "belgium"]
    IBERIAN_PENINSULA = ["spain", "portugal"]
    NORDIC_COUNCIL = ["denmark"]
    ISLAMIC_DEMOCRACY_MODELS = ["indonesia"]
    CRITICAL_RESOURCE_POWERS = ["indonesia"]


class UnifiedNationsAnalyzer:
    """Unified access to all nation analysis systems."""
    
    def __init__(self):
        self.analyzers: Dict[str, NationAnalysisFramework] = {}
        self._load_analyzers()
    
    def _load_analyzers(self):
        """Load all available nation analyzers."""
        nation_modules = {
            "israel": "modules.nations.israel",
            "china": "modules.nations.china", 
            "united_states": "modules.nations.united_states",
            "russia": "modules.nations.russia",
            "iran": "modules.nations.iran",
            "turkey": "modules.nations.turkey",
            "india": "modules.nations.india",
            "pakistan": "modules.nations.pakistan",
            "saudi_arabia": "modules.nations.saudi_arabia",
            "uae": "modules.nations.uae",
            "egypt": "modules.nations.egypt",
            "brazil": "modules.nations.brazil",
            "japan": "modules.nations.japan",
            "south_korea": "modules.nations.south_korea",
            "france": "modules.nations.france",
            "germany": "modules.nations.germany",
            "australia": "modules.nations.australia",
            "spain": "modules.nations.spain",
            "italy": "modules.nations.italy",
            "poland": "modules.nations.poland",
            "netherlands": "modules.nations.netherlands",
            "belgium": "modules.nations.belgium",
            "portugal": "modules.nations.portugal",
            "denmark": "modules.nations.denmark",
            "austria": "modules.nations.austria",
            "czech_republic": "modules.nations.czech_republic",
            "albania": "modules.nations.albania",
            "algeria": "modules.nations.algeria",
            "angola": "modules.nations.angola",
            "thailand": "modules.nations.thailand",
            "indonesia": "modules.nations.indonesia"
        }
        
        for nation, module_path in nation_modules.items():
            try:
                # Import the module and get the analyzer creation function
                module = importlib.import_module(module_path)
                
                # Each nation module should have a create_[nation]_analyzer function
                analyzer_func_name = f"create_{nation}_analyzer"
                if hasattr(module, analyzer_func_name):
                    analyzer_func = getattr(module, analyzer_func_name)
                    self.analyzers[nation] = analyzer_func()
                else:
                    print(f"Warning: {analyzer_func_name} not found in {module_path}")
                    
            except ImportError as e:
                print(f"Warning: Could not load {nation} analyzer: {e}")
    
    def available_nations(self) -> List[str]:
        """Get list of all available nation analyzers."""
        return list(self.analyzers.keys())
    
    def analyze_nation(self, nation: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a specific nation with input data."""
        if nation not in self.analyzers:
            return {"error": f"Nation {nation} not available. Available: {self.available_nations()}"}
        
        analyzer = self.analyzers[nation]
        return analyzer.comprehensive_analysis(input_data)
    
    def compare_nations(self, nations: List[str], input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Comparative analysis across multiple nations."""
        if not nations:
            return {"error": "No nations specified for comparison"}
        
        # Validate all nations are available
        unavailable = [n for n in nations if n not in self.analyzers]
        if unavailable:
            return {"error": f"Nations not available: {unavailable}"}
        
        results = {
            "comparison_type": "multi_nation",
            "nations_analyzed": nations,
            "timestamp": input_data.get("timestamp", "unknown"),
            "individual_analyses": {},
            "comparative_metrics": {},
            "regional_dynamics": {}
        }
        
        # Run individual analyses
        for nation in nations:
            results["individual_analyses"][nation] = self.analyze_nation(nation, input_data)
        
        # Calculate comparative metrics
        results["comparative_metrics"] = self._calculate_comparative_metrics(
            nations, results["individual_analyses"]
        )
        
        # Analyze regional dynamics if applicable
        results["regional_dynamics"] = self._analyze_regional_dynamics(nations, input_data)
        
        return results
    
    def _calculate_comparative_metrics(self, nations: List[str], analyses: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comparative metrics across nations."""
        metrics = {
            "strategic_complexity": {},
            "system_activity": {},
            "confidence_levels": {},
            "risk_factors": {}
        }
        
        for nation in nations:
            analysis = analyses.get(nation, {})
            overall = analysis.get("overall_assessment", {})
            
            metrics["strategic_complexity"][nation] = overall.get("total_triggered_rules", 0)
            metrics["system_activity"][nation] = overall.get("systems_active", 0)
            metrics["confidence_levels"][nation] = overall.get("average_confidence", 0.0)
            
            # Calculate risk factors based on triggered rules and confidence
            risk_score = (
                overall.get("total_triggered_rules", 0) * 0.3 +
                overall.get("systems_active", 0) * 0.4 +
                (1.0 - overall.get("average_confidence", 0.5)) * 0.3
            )
            metrics["risk_factors"][nation] = min(1.0, risk_score / 10.0)
        
        return metrics
    
    def _analyze_regional_dynamics(self, nations: List[str], input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze regional dynamics and interactions."""
        dynamics = {
            "regional_blocs_present": [],
            "potential_conflicts": [],
            "cooperation_opportunities": [],
            "balance_of_power": {}
        }
        
        # Identify which regional blocs are represented
        for bloc_name, bloc_nations in RegionalBlocs.__members__.items():
            if isinstance(bloc_nations.value, list):
                overlap = set(nations) & set(bloc_nations.value)
                if len(overlap) >= 2:  # At least 2 nations from the bloc
                    dynamics["regional_blocs_present"].append({
                        "bloc": bloc_name.lower(),
                        "nations_present": list(overlap),
                        "coverage": len(overlap) / len(bloc_nations.value)
                    })
        
        # Identify potential conflict zones
        conflict_pairs = [
            ("india", "pakistan"),  # Kashmir, rivalry
            ("israel", "iran"),  # Regional competition
            ("saudi_arabia", "iran"),  # Regional hegemony
            ("china", "india"),  # Border disputes
            ("china", "united_states"),  # Strategic competition
            ("russia", "united_states"),  # Great power competition
            ("turkey", "russia"),  # Regional conflicts
            ("china", "japan"),  # East China Sea disputes
            ("china", "south_korea"),  # Economic coercion potential
            ("japan", "south_korea"),  # Historical grievances
            ("china", "australia"),  # Trade coercion and Indo-Pacific competition
            ("russia", "germany"),  # Energy dependency and Ukraine conflict
            ("russia", "france"),  # Nuclear deterrence and European security
            ("china", "france"),  # Trade tensions and Indo-Pacific rivalry
            ("china", "germany"),  # Economic dependency and human rights tensions
        ]
        
        for nation1, nation2 in conflict_pairs:
            if nation1 in nations and nation2 in nations:
                dynamics["potential_conflicts"].append({
                    "nations": [nation1, nation2],
                    "conflict_type": "bilateral_tension",
                    "priority": "high"
                })
        
        # Identify cooperation opportunities
        cooperation_groups = [
            (["israel", "uae"], "abraham_accords"),
            (["saudi_arabia", "uae"], "gulf_cooperation"),
            (["united_states", "india", "japan", "australia"], "quad_partnership"),
            (["united_states", "australia"], "aukus_alliance"),
            (["china", "russia"], "strategic_partnership"),
            (["china", "pakistan"], "cpec_partnership"),
            (["brazil", "china", "russia", "india"], "brics_alliance"),
            (["united_states", "japan", "south_korea"], "trilateral_alliance"),
            (["egypt", "saudi_arabia", "uae"], "arab_cooperation"),
            (["france", "germany"], "franco_german_axis"),
            (["united_states", "france", "germany"], "nato_core_alliance"),
            (["france", "germany", "australia"], "western_democratic_alliance"),
            (["united_states", "australia"], "five_eyes_intelligence"),
            (["united_states", "japan", "australia"], "indo_pacific_security"),
            (["france", "germany"], "eu_leadership_tandem"),
            (["germany", "france"], "european_integration_leaders"),
        ]
        
        for group_nations, partnership_type in cooperation_groups:
            if all(nation in nations for nation in group_nations):
                dynamics["cooperation_opportunities"].append({
                    "nations": group_nations,
                    "partnership_type": partnership_type,
                    "strength": "strong"
                })
        
        return dynamics
    
    def analyze_regional_bloc(self, bloc: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a specific regional bloc."""
        bloc_upper = bloc.upper()
        if bloc_upper not in RegionalBlocs.__members__:
            return {"error": f"Regional bloc {bloc} not defined"}
        
        bloc_nations = getattr(RegionalBlocs, bloc_upper).value
        return self.compare_nations(bloc_nations, input_data)
    
    def simulate_crisis_scenario(self, scenario: str, involved_nations: List[str], 
                               parameters: Dict[str, float]) -> Dict[str, Any]:
        """Simulate crisis scenarios across multiple nations."""
        
        crisis_scenarios = {
            "gulf_crisis": {
                "description": "Regional Gulf crisis affecting cooperation",
                "primary_nations": ["saudi_arabia", "uae", "iran"],
                "secondary_nations": ["united_states", "china", "russia"],
                "impact_parameters": {
                    "regional_stability": 0.3,
                    "economic_cooperation": 0.4,
                    "energy_security": 0.3,
                    "diplomatic_tension": 0.8
                }
            },
            "kashmir_conflict": {
                "description": "Kashmir conflict escalation",
                "primary_nations": ["india", "pakistan"],
                "secondary_nations": ["china", "united_states"],
                "impact_parameters": {
                    "military_tension": 0.9,
                    "nuclear_risk": 0.6,
                    "regional_stability": 0.2,
                    "economic_disruption": 0.5
                }
            },
            "middle_east_war": {
                "description": "Israel-Iran conflict escalation",
                "primary_nations": ["israel", "iran"],
                "secondary_nations": ["saudi_arabia", "uae", "turkey", "united_states"],
                "impact_parameters": {
                    "military_conflict": 0.8,
                    "regional_instability": 0.9,
                    "energy_disruption": 0.7,
                    "global_impact": 0.6
                }
            },
            "great_power_competition": {
                "description": "US-China strategic competition escalation",
                "primary_nations": ["united_states", "china"],
                "secondary_nations": ["russia", "india"],
                "impact_parameters": {
                    "economic_decoupling": 0.7,
                    "technology_competition": 0.9,
                    "alliance_pressure": 0.8,
                    "global_stability": 0.4
                }
            },
            "north_korea_nuclear_crisis": {
                "description": "North Korea nuclear escalation",
                "primary_nations": ["south_korea", "japan"],
                "secondary_nations": ["united_states", "china"],
                "impact_parameters": {
                    "military_tension": 0.9,
                    "nuclear_risk": 0.8,
                    "alliance_coordination": 0.9,
                    "regional_stability": 0.2,
                    "economic_disruption": 0.6
                }
            },
            "taiwan_strait_crisis": {
                "description": "Taiwan Strait military crisis",
                "primary_nations": ["china", "united_states"],
                "secondary_nations": ["japan", "south_korea"],
                "impact_parameters": {
                    "military_conflict": 0.8,
                    "nuclear_risk": 0.4,
                    "global_economic_impact": 0.9,
                    "alliance_solidarity": 0.8,
                    "regional_stability": 0.1
                }
            },
            "suez_canal_crisis": {
                "description": "Suez Canal blockade or conflict",
                "primary_nations": ["egypt"],
                "secondary_nations": ["saudi_arabia", "uae", "turkey"],
                "impact_parameters": {
                    "global_trade_disruption": 0.9,
                    "energy_security": 0.8,
                    "regional_stability": 0.4,
                    "economic_disruption": 0.7
                }
            },
            "brics_expansion_challenge": {
                "description": "BRICS expansion challenging Western order",
                "primary_nations": ["china", "russia", "india", "brazil"],
                "secondary_nations": ["united_states"],
                "impact_parameters": {
                    "global_governance": 0.7,
                    "economic_realignment": 0.6,
                    "alliance_competition": 0.8,
                    "monetary_system_change": 0.5
                }
            }
        }
        
        if scenario not in crisis_scenarios:
            return {"error": f"Crisis scenario {scenario} not defined"}
        
        scenario_config = crisis_scenarios[scenario]
        
        # Validate involved nations
        unavailable = [n for n in involved_nations if n not in self.analyzers]
        if unavailable:
            return {"error": f"Nations not available: {unavailable}"}
        
        # Merge scenario parameters with custom parameters
        merged_params = scenario_config["impact_parameters"].copy()
        merged_params.update(parameters)
        
        # Create input data with crisis parameters
        crisis_input_data = {
            "crisis_scenario": scenario,
            "crisis_intensity": merged_params.get("crisis_intensity", 0.7),
            "timestamp": "2025-11-04"
        }
        crisis_input_data.update(merged_params)
        
        # Run analysis for each involved nation
        results = {
            "scenario": scenario,
            "description": scenario_config["description"],
            "involved_nations": involved_nations,
            "scenario_parameters": merged_params,
            "nation_responses": {},
            "scenario_assessment": {}
        }
        
        for nation in involved_nations:
            nation_response = self.analyze_nation(nation, crisis_input_data)
            results["nation_responses"][nation] = nation_response
        
        # Calculate scenario-level assessment
        results["scenario_assessment"] = self._assess_crisis_scenario(
            scenario, involved_nations, results["nation_responses"], merged_params
        )
        
        return results
    
    def _assess_crisis_scenario(self, scenario: str, nations: List[str], 
                              responses: Dict[str, Any], parameters: Dict[str, float]) -> Dict[str, Any]:
        """Assess overall crisis scenario outcomes."""
        
        assessment = {
            "escalation_probability": 0.0,
            "stability_impact": 0.0,
            "economic_disruption": 0.0,
            "resolution_complexity": 0.0,
            "key_decision_points": [],
            "risk_factors": []
        }
        
        # Calculate average response metrics
        total_triggered_rules = sum(
            response.get("overall_assessment", {}).get("total_triggered_rules", 0)
            for response in responses.values()
        )
        
        avg_confidence = sum(
            response.get("overall_assessment", {}).get("average_confidence", 0.0)
            for response in responses.values()
        ) / len(responses)
        
        # Calculate scenario metrics
        assessment["escalation_probability"] = min(1.0, total_triggered_rules / (len(nations) * 10))
        assessment["stability_impact"] = parameters.get("regional_stability", 0.5)
        assessment["economic_disruption"] = parameters.get("economic_disruption", 0.5)
        assessment["resolution_complexity"] = (total_triggered_rules / (len(nations) * 5)) * (1.0 - avg_confidence)
        
        # Identify key decision points based on nations involved
        if "nuclear_risk" in parameters and parameters["nuclear_risk"] > 0.5:
            assessment["key_decision_points"].append("Nuclear escalation management")
        
        if "energy_disruption" in parameters and parameters["energy_disruption"] > 0.6:
            assessment["key_decision_points"].append("Energy supply security")
        
        if len(nations) >= 4:
            assessment["key_decision_points"].append("Coalition management")
        
        # Identify major risk factors
        if assessment["escalation_probability"] > 0.7:
            assessment["risk_factors"].append("High escalation risk")
        
        if assessment["stability_impact"] > 0.8:
            assessment["risk_factors"].append("Regional stability threat")
        
        if assessment["economic_disruption"] > 0.7:
            assessment["risk_factors"].append("Significant economic impact")
        
        return assessment
    
    def get_nation_capabilities(self, nation: str) -> Dict[str, Any]:
        """Get comprehensive capabilities assessment for a nation."""
        if nation not in self.analyzers:
            return {"error": f"Nation {nation} not available"}
        
        analyzer = self.analyzers[nation]
        
        # Get system information
        capabilities = {
            "nation": nation,
            "available_systems": list(analyzer.systems.keys()),
            "system_details": {},
            "analysis_domains": set(),
            "specialized_capabilities": []
        }
        
        # Analyze each system
        for system_name, system in analyzer.systems.items():
            capabilities["system_details"][system_name] = {
                "domain": system.domain,
                "inputs": len(system.inputs),
                "rules": len(system.rules),
                "output_type": system.output_type
            }
            
            capabilities["analysis_domains"].add(system.domain)
        
        capabilities["analysis_domains"] = list(capabilities["analysis_domains"])
        
        # Identify specialized capabilities by nation
        specializations = {
            "israel": ["hybrid_warfare", "technology_innovation", "intelligence_operations"],
            "china": ["economic_strategy", "technological_competition", "belt_road_initiative"],
            "united_states": ["alliance_management", "global_hegemony", "military_dominance"],
            "russia": ["hybrid_warfare", "energy_diplomacy", "information_warfare"],
            "iran": ["proxy_networks", "asymmetric_warfare", "regional_influence"],
            "turkey": ["regional_balancing", "nato_relations", "ottoman_legacy"],
            "india": ["strategic_autonomy", "quad_partnership", "border_management"],
            "pakistan": ["hybrid_warfare", "nuclear_deterrence", "proxy_operations"],
            "saudi_arabia": ["vision_2030", "energy_diplomacy", "islamic_leadership"],
            "uae": ["economic_diversification", "global_connectivity", "soft_power"],
            "egypt": ["suez_canal_leverage", "gaza_mediation", "arab_leadership"],
            "brazil": ["brics_leadership", "multicultural_democracy", "amazon_diplomacy"],
            "japan": ["us_alliance", "indo_pacific_leadership", "technological_innovation"],
            "south_korea": ["korean_wave", "technological_innovation", "alliance_coordination"],
            "france": ["eu_leadership", "nuclear_deterrence", "cultural_diplomacy"],
            "germany": ["zeitenwende_transformation", "eu_anchor", "industrial_competitiveness"],
            "australia": ["aukus_partnership", "indo_pacific_leadership", "middle_power_diplomacy"],
            "spain": ["eu_integration", "mediterranean_gateway", "regional_autonomy_management", "latin_american_influence"]
        }
        
        capabilities["specialized_capabilities"] = specializations.get(nation, [])
        
        return capabilities
    
    def analyze_western_alliance_coordination(self, scenario: str, parameters: Dict[str, float]) -> Dict[str, Any]:
        """Analyze Western democratic alliance coordination scenarios."""
        
        western_alliance_scenarios = {
            "china_strategic_competition": {
                "nations": ["united_states", "france", "germany", "australia"],
                "china_pressure": 0.8,
                "alliance_solidarity": 0.8,
                "economic_decoupling": 0.6,
                "technological_sovereignty": 0.7,
                "indo_pacific_deterrence": 0.8
            },
            "russia_ukraine_support": {
                "nations": ["united_states", "france", "germany"],
                "russia_aggression": 0.9,
                "ukraine_support": 0.9,
                "energy_security": 0.6,
                "sanctions_coordination": 0.8,
                "defense_burden_sharing": 0.7
            },
            "eu_nato_coordination": {
                "nations": ["united_states", "france", "germany", "spain"],
                "eu_strategic_autonomy": 0.7,
                "nato_burden_sharing": 0.8,
                "transatlantic_partnership": 0.8,
                "defense_industrial_cooperation": 0.7,
                "multilateral_leadership": 0.8
            },
            "aukus_indo_pacific_integration": {
                "nations": ["united_states", "australia", "france"],
                "aukus_implementation": 0.8,
                "indo_pacific_strategy": 0.8,
                "france_partnership_repair": 0.6,
                "quad_coordination": 0.8,
                "pacific_island_engagement": 0.8
            },
            "climate_transition_coordination": {
                "nations": ["france", "germany", "australia", "spain"],
                "renewable_energy_transition": 0.8,
                "green_technology_cooperation": 0.8,
                "carbon_neutrality": 0.7,
                "climate_diplomacy": 0.8,
                "just_transition": 0.7
            },
            "democratic_values_defense": {
                "nations": ["united_states", "france", "germany", "australia"],
                "authoritarianism_pressure": 0.7,
                "democratic_resilience": 0.8,
                "information_warfare_defense": 0.7,
                "rule_of_law_promotion": 0.8,
                "human_rights_advocacy": 0.8
            },
            "mediterranean_stability_coordination": {
                "nations": ["france", "spain"],
                "north_africa_migration": 0.7,
                "morocco_algeria_tensions": 0.6,
                "energy_security_cooperation": 0.7,
                "counter_terrorism": 0.8,
                "eu_external_border_management": 0.7
            }
        }
        
        if scenario not in western_alliance_scenarios:
            return {"error": f"Western alliance scenario {scenario} not available"}
        
        scenario_config = western_alliance_scenarios[scenario]
        scenario_config.update(parameters)
        
        # Analyze participating nations
        nations = scenario_config["nations"]
        
        # Create scenario-specific input data
        input_data = {
            "alliance_coordination": scenario_config.get("alliance_solidarity", 0.8),
            "external_pressure": scenario_config.get("china_pressure", 0.7),
            "democratic_resilience": scenario_config.get("democratic_resilience", 0.8),
            "economic_integration": scenario_config.get("economic_decoupling", 0.7),
            "defense_cooperation": scenario_config.get("defense_burden_sharing", 0.8),
            "timestamp": "2025-11-04"
        }
        
        # Run comparative analysis
        results = self.compare_nations(nations, input_data)
        
        # Add Western alliance specific analysis
        results["western_alliance_analysis"] = {
            "scenario": scenario,
            "participating_nations": nations,
            "coordination_effectiveness": {
                "policy_alignment": scenario_config.get("alliance_solidarity", 0.8),
                "burden_sharing": scenario_config.get("defense_burden_sharing", 0.8),
                "information_sharing": 0.9,  # Strong information coordination
                "diplomatic_coordination": 0.8,  # Good diplomatic alignment
                "economic_cooperation": scenario_config.get("economic_integration", 0.7)
            },
            "strategic_challenges": {
                "sovereignty_tensions": 0.3,  # Low sovereignty concerns among allies
                "burden_sharing_disputes": 0.4,  # Moderate burden sharing issues
                "priority_misalignment": 0.3,  # Low priority conflicts
                "domestic_opposition": 0.4,  # Moderate domestic resistance
                "resource_constraints": 0.5  # Moderate resource limitations
            },
            "alliance_strengths": {
                "shared_democratic_values": 0.9,  # Strong value alignment
                "institutional_frameworks": 0.8,  # Good institutional cooperation
                "economic_integration": 0.8,  # Strong economic ties
                "technological_cooperation": 0.8,  # Good tech cooperation
                "intelligence_sharing": 0.9  # Excellent intelligence coordination
            },
            "scenario_outcomes": {
                "alliance_cohesion": scenario_config.get("alliance_solidarity", 0.8),
                "objective_achievement": 0.8,  # High success probability
                "cost_effectiveness": 0.7,  # Good cost management
                "strategic_deterrence": scenario_config.get("indo_pacific_deterrence", 0.8),
                "long_term_sustainability": 0.8  # Strong long-term viability
            }
        }
        
        return results
    
    def analyze_triple_alliance_dynamics(self, alliance_type: str) -> Dict[str, Any]:
        """Analyze specific triple alliance dynamics (France-Germany-Australia coordination)."""
        
        alliance_configurations = {
            "western_democratic_core": {
                "nations": ["france", "germany", "australia"],
                "focus": "democratic_values_coordination",
                "strength": 0.8
            },
            "climate_leadership_triangle": {
                "nations": ["france", "germany", "australia"],
                "focus": "climate_transition_leadership",
                "strength": 0.85
            },
            "china_response_coordination": {
                "nations": ["france", "germany", "australia"],
                "focus": "china_strategic_balance",
                "strength": 0.75
            },
            "multilateral_diplomacy_axis": {
                "nations": ["france", "germany", "australia"],
                "focus": "multilateral_institution_leadership",
                "strength": 0.8
            }
        }
        
        if alliance_type not in alliance_configurations:
            return {"error": f"Alliance type {alliance_type} not available"}
        
        config = alliance_configurations[alliance_type]
        
        input_data = {
            "alliance_focus": config["focus"],
            "coordination_strength": config["strength"],
            "external_pressure": 0.7,
            "domestic_support": 0.8,
            "timestamp": "2025-11-04"
        }
        
        results = self.compare_nations(config["nations"], input_data)
        
        # Add triple alliance specific analysis
        results["triple_alliance_dynamics"] = {
            "alliance_type": alliance_type,
            "configuration": config,
            "coordination_mechanisms": {
                "diplomatic_consultation": 0.8,
                "policy_coordination": 0.7,
                "economic_cooperation": 0.8,
                "defense_coordination": 0.6,  # Variable by issue
                "multilateral_leadership": 0.8
            },
            "complementary_strengths": {
                "france_eu_leadership": 0.9,
                "germany_economic_anchor": 0.9,
                "australia_indo_pacific_bridge": 0.8,
                "combined_influence": 0.8
            },
            "collaboration_challenges": {
                "geographic_distance": 0.4,  # France-Germany vs Australia distance
                "priority_differences": 0.3,  # Low priority conflicts
                "institutional_complexity": 0.4,  # Moderate institutional challenges
                "domestic_constraints": 0.4  # Moderate domestic limitations
            }
        }
        
        return results


# Convenience functions
def create_unified_analyzer() -> UnifiedNationsAnalyzer:
    """Create a unified nations analyzer."""
    return UnifiedNationsAnalyzer()

def quick_comparative_analysis(nations: List[str], 
                             regional_tension: float = 0.5,
                             economic_pressure: float = 0.5) -> Dict[str, Any]:
    """Quick comparative analysis across specified nations."""
    analyzer = create_unified_analyzer()
    
    input_data = {
        "regional_tension": regional_tension,
        "economic_pressure": economic_pressure,
        "timestamp": "2025-11-04"
    }
    
    return analyzer.compare_nations(nations, input_data)

def simulate_regional_crisis(crisis_type: str = "gulf_crisis") -> Dict[str, Any]:
    """Simulate a regional crisis scenario."""
    analyzer = create_unified_analyzer()
    
    crisis_configs = {
        "gulf_crisis": (["saudi_arabia", "uae", "iran"], {"crisis_intensity": 0.7}),
        "south_asia_tension": (["india", "pakistan"], {"military_tension": 0.8}),
        "middle_east_conflict": (["israel", "iran", "saudi_arabia"], {"regional_instability": 0.8}),
        "great_power_competition": (["united_states", "china", "russia"], {"strategic_competition": 0.9})
    }
    
    if crisis_type not in crisis_configs:
        return {"error": f"Crisis type {crisis_type} not available"}
    
    nations, parameters = crisis_configs[crisis_type]
    return analyzer.simulate_crisis_scenario(crisis_type, nations, parameters)


# Export main classes and functions
__all__ = [
    'UnifiedNationsAnalyzer',
    'AvailableNations',
    'RegionalBlocs',
    'create_unified_analyzer',
    'quick_comparative_analysis',
    'simulate_regional_crisis',
]