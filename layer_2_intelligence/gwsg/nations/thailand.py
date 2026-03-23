"""
Veritaxis Geopolitical Analysis Framework
Thailand Module - 30th Nation Integration
Southeast Asian Regional Power & Democratic Transition Model

Thailand represents Southeast Asian ASEAN leadership, Buddhist cultural influence,
and middle power balancing between US-China rivalry with democratic transition dynamics.
"""

import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SoutheastAsianRegionalPower:
    """Thailand as ASEAN founding member and regional coordinator"""
    
    # ASEAN Leadership Metrics
    asean_influence_score: float = 0.82  # High ASEAN coordination capability
    regional_trade_volume: float = 145.0  # Billion USD in ASEAN trade
    mekong_cooperation_lead: bool = True  # Greater Mekong Subregion leadership
    
    # Regional Integration
    asean_secretariat_proximity: float = 0.9  # Bangkok regional hub status
    bilateral_agreements: int = 34  # ASEAN+3, RCEP, bilateral treaties
    cross_border_investment: float = 67.0  # Billion USD regional FDI flows
    
    def calculate_regional_influence(self) -> float:
        """Calculate Thailand's Southeast Asian influence index"""
        components = [
            self.asean_influence_score * 0.4,
            (self.regional_trade_volume / 200.0) * 0.3,  # Normalized to max 200B
            (self.bilateral_agreements / 50.0) * 0.3
        ]
        return sum(components)

@dataclass
class DemocraticTransitionDynamics:
    """Thailand's complex democratic evolution and military-civil balance"""
    
    # Democratic Development
    constitutional_iterations: int = 20  # Constitutional changes since 1932
    civilian_government_stability: float = 0.65  # Moderate stability
    military_intervention_risk: float = 0.35  # Historical coup tendency
    
    # Political Dynamics
    monarch_influence_score: float = 0.85  # King Vajiralongkorn constitutional role
    political_party_fragmentation: float = 0.72  # Multi-party competition
    civil_society_space: float = 0.58  # Restricted but active civil society
    
    # Recent Trends
    youth_democratic_movements: float = 0.74  # 2020-2022 protests impact
    judicial_independence: float = 0.51  # Limited judicial autonomy
    media_freedom_index: float = 0.42  # Restricted press environment
    
    def assess_democratic_trajectory(self) -> Dict[str, float]:
        """Analyze Thailand's democratic transition prospects"""
        return {
            "institutional_stability": (self.constitutional_iterations / 25.0) * 0.6 + self.civilian_government_stability * 0.4,
            "civil_participation": (self.youth_democratic_movements + self.civil_society_space) / 2.0,
            "systemic_risks": (self.military_intervention_risk + (1 - self.judicial_independence)) / 2.0
        }

@dataclass 
class MiddlePowerBalancing:
    """Thailand's strategic balancing between major powers"""
    
    # US Relations
    us_alliance_strength: float = 0.73  # Treaty ally since 1954
    us_trade_volume: float = 42.8  # Billion USD bilateral trade
    us_military_cooperation: float = 0.78  # Joint exercises, Cobra Gold
    
    # China Relations  
    china_trade_volume: float = 67.2  # Billion USD - largest trading partner
    bri_participation: float = 0.68  # Selective Belt and Road engagement
    china_investment_flows: float = 23.5  # Billion USD Chinese FDI
    
    # Strategic Autonomy
    non_alignment_preference: float = 0.81  # Historical non-aligned stance
    regional_initiative_leadership: float = 0.75  # ASEAN centrality principle
    hedging_strategy_effectiveness: float = 0.79  # Balanced engagement success
    
    def calculate_balancing_index(self) -> Dict[str, float]:
        """Assess Thailand's middle power balancing strategy"""
        us_alignment = (self.us_alliance_strength + self.us_military_cooperation) / 2.0
        china_engagement = (self.bri_participation + (self.china_trade_volume / 100.0)) / 2.0
        
        return {
            "us_alignment_index": us_alignment,
            "china_engagement_index": china_engagement,
            "strategic_autonomy": self.non_alignment_preference,
            "balancing_effectiveness": (us_alignment + china_engagement + self.strategic_autonomy) / 3.0
        }

@dataclass
class BuddhistCulturalInfluence:
    """Thailand's Buddhist soft power and cultural diplomacy"""
    
    # Buddhist Leadership
    theravada_buddhism_center: float = 0.89  # Regional Buddhist leadership
    monastic_education_network: int = 45000  # Temple-based education system
    buddhist_diplomacy_reach: float = 0.67  # Cultural-religious influence
    
    # Cultural Exports
    tourism_soft_power: float = 145.2  # Million USD cultural tourism revenue
    thai_language_global_reach: int = 850000  # Thai language learners globally
    cultural_festivals_global: int = 180  # Thai cultural events worldwide
    
    # Spiritual Influence
    meditation_center_exports: int = 340  # Thai meditation centers globally
    royal_patronage_buddhism: float = 0.92  # Monarchy-Buddhism integration
    interfaith_dialogue_leadership: float = 0.71  # Regional religious diplomacy
    
    def assess_cultural_soft_power(self) -> float:
        """Calculate Thailand's Buddhist cultural influence index"""
        components = [
            self.theravada_buddhism_center * 0.35,
            (self.tourism_soft_power / 200.0) * 0.25,  # Normalized
            (self.meditation_center_exports / 500.0) * 0.25,  # Normalized
            self.interfaith_dialogue_leadership * 0.15
        ]
        return sum(components)

@dataclass
class EconomicManufacturingHub:
    """Thailand's role as Southeast Asian manufacturing and economic center"""
    
    # Manufacturing Base
    automotive_production: float = 2.1  # Million vehicles annually
    electronics_exports: float = 89.4  # Billion USD electronics/components
    agricultural_exports: float = 31.7  # Billion USD rice, rubber, seafood
    
    # Economic Indicators
    gdp_nominal: float = 543.0  # Billion USD 2024
    gdp_per_capita: float = 7850.0  # USD per capita
    manufacturing_gdp_share: float = 0.268  # 26.8% of GDP
    
    # Regional Economic Role
    regional_supply_chain_hub: float = 0.84  # ASEAN supply chain integration
    fdi_attraction_rank: int = 3  # 3rd in ASEAN for FDI
    special_economic_zones: int = 12  # Industrial development zones
    
    def calculate_economic_influence(self) -> Dict[str, float]:
        """Assess Thailand's economic positioning"""
        return {
            "manufacturing_strength": (self.automotive_production + self.electronics_exports / 100.0) / 2.0,
            "export_diversification": (self.electronics_exports + self.agricultural_exports) / 150.0,
            "regional_integration": self.regional_supply_chain_hub,
            "overall_economic_power": (self.gdp_nominal / 1000.0) * self.regional_supply_chain_hub
        }

@dataclass
class ThailandGeopoliticalProfile:
    """Comprehensive Thailand geopolitical analysis framework"""
    
    def __init__(self):
        self.country_name = "Thailand"
        self.region = "Southeast Asia"
        self.power_classification = "Middle Power"
        self.government_type = "Constitutional Monarchy"
        self.capital = "Bangkok"
        
        # Initialize analysis components
        self.regional_power = SoutheastAsianRegionalPower()
        self.democratic_transition = DemocraticTransitionDynamics()
        self.middle_power_balancing = MiddlePowerBalancing()
        self.buddhist_influence = BuddhistCulturalInfluence()
        self.economic_hub = EconomicManufacturingHub()
        
        # Power Index Calculation
        self.power_index = self._calculate_overall_power_index()
        
        # Analysis timestamp
        self.last_updated = datetime.now()
        
        logger.info(f"Initialized Thailand geopolitical profile with power index: {self.power_index:.3f}")
    
    def _calculate_overall_power_index(self) -> float:
        """Calculate Thailand's comprehensive geopolitical power index"""
        
        regional_influence = self.regional_power.calculate_regional_influence()
        democratic_metrics = self.democratic_transition.assess_democratic_trajectory()
        balancing_effectiveness = self.middle_power_balancing.calculate_balancing_index()
        cultural_influence = self.buddhist_influence.assess_cultural_soft_power()
        economic_power = self.economic_hub.calculate_economic_influence()
        
        # Weighted power index calculation
        power_components = [
            regional_influence * 0.25,  # ASEAN leadership weight
            balancing_effectiveness["balancing_effectiveness"] * 0.25,  # Strategic balancing
            economic_power["overall_economic_power"] * 0.20,  # Economic strength
            cultural_influence * 0.15,  # Buddhist soft power
            democratic_metrics["institutional_stability"] * 0.15  # Governance stability
        ]
        
        return sum(power_components)
    
    def generate_strategic_assessment(self) -> Dict[str, Any]:
        """Generate comprehensive Thailand strategic assessment"""
        
        balancing_analysis = self.middle_power_balancing.calculate_balancing_index()
        democratic_analysis = self.democratic_transition.assess_democratic_trajectory()
        economic_analysis = self.economic_hub.calculate_economic_influence()
        
        return {
            "country_profile": {
                "name": self.country_name,
                "classification": self.power_classification,
                "power_index": self.power_index,
                "regional_role": "ASEAN Leader & Buddhist Cultural Center"
            },
            "strategic_positioning": {
                "us_china_balancing": balancing_analysis["balancing_effectiveness"],
                "regional_influence": self.regional_power.calculate_regional_influence(),
                "strategic_autonomy": balancing_analysis["strategic_autonomy"]
            },
            "domestic_dynamics": {
                "democratic_trajectory": democratic_analysis["institutional_stability"],
                "civil_participation": democratic_analysis["civil_participation"],
                "systemic_risks": democratic_analysis["systemic_risks"]
            },
            "economic_strength": {
                "manufacturing_hub": economic_analysis["manufacturing_strength"],
                "regional_integration": economic_analysis["regional_integration"],
                "export_capacity": economic_analysis["export_diversification"]
            },
            "soft_power_assets": {
                "buddhist_influence": self.buddhist_influence.assess_cultural_soft_power(),
                "cultural_diplomacy": self.buddhist_influence.buddhist_diplomacy_reach,
                "tourism_appeal": self.buddhist_influence.tourism_soft_power / 200.0
            },
            "key_relationships": {
                "asean_leadership": self.regional_power.asean_influence_score,
                "us_alliance": balancing_analysis["us_alignment_index"],
                "china_engagement": balancing_analysis["china_engagement_index"]
            },
            "strategic_challenges": [
                "Military-civilian balance in democratic transition",
                "South China Sea territorial complexity",
                "US-China competition pressure",
                "Regional refugee and migration flows",
                "Economic diversification from manufacturing dependence"
            ],
            "opportunities": [
                "ASEAN centrality and leadership expansion",
                "Buddhist cultural diplomacy enhancement",
                "Green economy transition coordination",
                "Digital economy regional hub development",
                "Mekong cooperation framework leadership"
            ]
        }
    
    def export_analysis(self) -> str:
        """Export Thailand analysis in JSON format"""
        assessment = self.generate_strategic_assessment()
        return json.dumps(assessment, indent=2, default=str)

class ThailandProcessor:
    """Main processor for Thailand geopolitical analysis"""
    
    def __init__(self):
        self.profile = ThailandGeopoliticalProfile()
        logger.info("Thailand geopolitical processor initialized")
    
    def analyze(self, focus_area: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform Thailand geopolitical analysis
        
        Args:
            focus_area: Optional specific analysis focus
            
        Returns:
            Dict containing analysis results
        """
        if focus_area == "regional_power":
            return {
                "analysis_type": "Southeast Asian Regional Power",
                "asean_influence": self.profile.regional_power.calculate_regional_influence(),
                "trade_integration": self.profile.regional_power.regional_trade_volume,
                "institutional_leadership": self.profile.regional_power.asean_influence_score
            }
        
        elif focus_area == "democratic_transition":
            return {
                "analysis_type": "Democratic Transition Dynamics",
                "trajectory_assessment": self.profile.democratic_transition.assess_democratic_trajectory(),
                "civilian_stability": self.profile.democratic_transition.civilian_government_stability,
                "reform_pressure": self.profile.democratic_transition.youth_democratic_movements
            }
        
        elif focus_area == "strategic_balancing":
            return {
                "analysis_type": "Middle Power Strategic Balancing",
                "balancing_metrics": self.profile.middle_power_balancing.calculate_balancing_index(),
                "autonomy_preservation": self.profile.middle_power_balancing.non_alignment_preference,
                "hedging_effectiveness": self.profile.middle_power_balancing.hedging_strategy_effectiveness
            }
        
        elif focus_area == "cultural_influence":
            return {
                "analysis_type": "Buddhist Cultural Soft Power",
                "cultural_influence_index": self.profile.buddhist_influence.assess_cultural_soft_power(),
                "regional_buddhist_leadership": self.profile.buddhist_influence.theravada_buddhism_center,
                "global_cultural_reach": self.profile.buddhist_influence.cultural_festivals_global
            }
        
        else:
            # Comprehensive analysis
            return self.profile.generate_strategic_assessment()
    
    def get_power_index(self) -> float:
        """Get Thailand's calculated power index"""
        return self.profile.power_index
    
    def get_regional_role(self) -> str:
        """Get Thailand's primary regional role"""
        return "Southeast Asian Regional Power & ASEAN Leader"
    
    def get_strategic_classification(self) -> str:
        """Get Thailand's strategic classification"""
        return "Middle Power - Democratic Transition & Strategic Balancing"

# Module-level convenience functions
def get_thailand_processor() -> ThailandProcessor:
    """Get initialized Thailand processor"""
    return ThailandProcessor()

def analyze_thailand(focus_area: Optional[str] = None) -> Dict[str, Any]:
    """Quick Thailand analysis function"""
    processor = get_thailand_processor()
    return processor.analyze(focus_area)

if __name__ == "__main__":
    # Test Thailand analysis
    processor = get_thailand_processor()
    
    print("=== THAILAND GEOPOLITICAL ANALYSIS ===")
    print(f"Power Index: {processor.get_power_index():.3f}")
    print(f"Regional Role: {processor.get_regional_role()}")
    print(f"Classification: {processor.get_strategic_classification()}")
    
    print("\n=== COMPREHENSIVE ASSESSMENT ===")
    assessment = processor.analyze()
    print(json.dumps(assessment, indent=2, default=str))
    
    print("\n=== ASEAN REGIONAL POWER ANALYSIS ===")
    regional_analysis = processor.analyze("regional_power")
    print(json.dumps(regional_analysis, indent=2, default=str))
    
    print("\n=== DEMOCRATIC TRANSITION ANALYSIS ===")
    democratic_analysis = processor.analyze("democratic_transition")
    print(json.dumps(democratic_analysis, indent=2, default=str))
    
    print("\n=== STRATEGIC BALANCING ANALYSIS ===")
    balancing_analysis = processor.analyze("strategic_balancing")
    print(json.dumps(balancing_analysis, indent=2, default=str))