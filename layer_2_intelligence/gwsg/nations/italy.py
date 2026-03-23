"""
Italy Geopolitical Analysis Module
Nations Module #19 - EU Big 4 Completion
Enhanced with Mediterranean specialization and comprehensive 6-subsystem framework
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import json

@dataclass
class CulturalMetrics:
    """Cultural identity and soft power metrics for Italy"""
    social_media_reach: int = 44_000_000  # Total users across platforms
    cultural_export_revenue: float = 55.0  # €55B (fashion: €22B, tourism: €28B, food: €5B)
    ethnoreligious_diversity: float = 0.15  # Low diversity, 95% ethnic Italian
    cultural_friction_score: float = 0.45  # North-South economic disparity
    parsing_accuracy: float = 0.87  # AI parsing accuracy for dialects
    soft_power_index: float = 0.82  # Global cultural influence
    cultural_sentiment: float = 0.80  # 80% positive cultural narratives
    unesco_sites: int = 59  # UNESCO World Heritage Sites
    tourist_arrivals: int = 62_000_000  # Annual tourist arrivals
    diaspora_remittances: float = 9.0  # €9B remittances from diaspora

@dataclass
class PoliticalMetrics:
    """Political system and governance metrics for Italy"""
    stability_index: float = 0.72  # World Bank political stability (up from 0.65)
    leadership_turnover: float = 1.3  # Average government duration in years
    policy_consistency: float = 0.62  # Policy consistency score
    meloni_approval: float = 0.62  # Current leadership approval
    government_count: int = 68  # Governments since 1946
    coalition_stability: float = 0.75  # Predicted coalition stability through 2026
    informal_power_influence: float = 15.0  # €15B business elite influence
    nato_defense_target: float = 2.0  # Target 2% GDP defense spending by 2028
    eu_reform_advocacy: float = 0.70  # Support for EU fiscal flexibility

@dataclass
class EconomicMetrics:
    """Economic performance and trade metrics for Italy"""
    gdp_total: float = 2100.0  # €2.1T total GDP
    manufacturing_share: float = 0.20  # 20% of GDP from manufacturing
    tourism_share: float = 0.12  # 12% of GDP from tourism
    sme_percentage: float = 0.70  # 70% of firms are SMEs
    eu_trade_share: float = 0.60  # 60% of exports to EU
    trade_surplus: float = 32.0  # €32B trade surplus
    fdi_stock: float = 410.0  # €410B foreign direct investment
    crypto_transactions: float = 12.0  # €12B crypto transactions
    illicit_flows: float = 6.0  # €6B illicit flows (mafia-linked)
    energy_import_dependency: float = 0.80  # 80% energy import dependency

@dataclass
class SecurityMetrics:
    """Security and defense capabilities for Italy"""
    defense_budget: float = 32.0  # €32B defense budget (1.6% GDP)
    terrorism_index: float = 0.2  # Low terrorism risk
    nato_alliance_strength: float = 0.9  # Strong NATO integration
    mediterranean_operations: bool = True  # Active in Mediterranean security
    leonardo_defense_tech: bool = True  # Leonardo aerospace/defense capabilities
    naval_assets: str = "Cavour carrier"  # Key naval capabilities
    cybersecurity_attacks: int = 500_000  # Annual cyberattacks
    cybersecurity_mitigation: float = 0.95  # 95% of attacks mitigated
    sigonella_base: bool = True  # Strategic NATO base in Sicily

@dataclass
class EnergyMetrics:
    """Energy security and resource metrics for Italy"""
    renewable_capacity: float = 50.0  # 50 GW renewable capacity
    renewable_share: float = 0.22  # 22% renewable energy
    algerian_gas_dependency: float = 0.40  # 40% gas from Algeria
    energy_security_index: float = 0.5  # Energy security score
    critical_material_risk: float = 0.4  # Moderate lithium/cobalt risk
    carbon_emissions: float = 390.0  # 390 MtCO2 emissions
    energy_investment_target: float = 25.0  # €25B renewable investment by 2030
    renewable_target_2030: float = 0.30  # 30% renewable by 2030
    eni_energy_diplomacy: bool = True  # ENI strategic energy partnerships

@dataclass
class TechnologyMetrics:
    """Technology and innovation capabilities for Italy"""
    rd_spending_gdp: float = 0.015  # 1.5% GDP R&D spending
    rd_spending_total: float = 33.0  # €33B total R&D spending
    ai_publications: int = 2600  # Annual AI publications
    blockchain_adoption: float = 12.0  # €12B blockchain transactions
    decentralized_ai_accuracy: float = 0.88  # On-chain AI accuracy
    tech_competitiveness: float = 0.62  # Technology competitiveness index
    innovation_hubs: List[str] = None  # Major innovation centers
    leonardo_tech_leadership: bool = True  # Leonardo tech capabilities
    quantum_resistance: int = 256  # Quantum-resistant cryptography bits
    
    def __post_init__(self):
        if self.innovation_hubs is None:
            self.innovation_hubs = ["Milan", "Turin", "Rome"]

class MediterraneanGeopolitics:
    """Specialized analysis for Italy's Mediterranean strategy"""
    
    def __init__(self):
        self.strategic_partnerships = {
            "Algeria": {
                "gas_supply_percentage": 0.40,
                "eni_operations": True,
                "strategic_importance": "critical"
            },
            "Libya": {
                "migration_route": True,
                "energy_interests": True,
                "stability_concern": "high"
            },
            "Tunisia": {
                "migration_partnership": True,
                "trade_relations": True,
                "stability_support": True
            }
        }
        
        self.naval_capabilities = {
            "cavour_carrier": True,
            "mediterranean_patrol": True,
            "nato_operations": True,
            "anti_migration_ops": True
        }
    
    def analyze_mediterranean_influence(self) -> Dict:
        """Analyze Italy's Mediterranean regional influence"""
        return {
            "energy_security": {
                "algerian_gas_dependency": 0.40,
                "diversification_efforts": "moderate",
                "pipeline_infrastructure": "established"
            },
            "migration_management": {
                "primary_route": "central_mediterranean",
                "annual_arrivals": 320_000,
                "eu_burden_sharing": "limited"
            },
            "naval_presence": {
                "fleet_capability": "advanced",
                "nato_integration": "high",
                "regional_leadership": "moderate"
            }
        }
    
    def predict_regional_scenarios(self) -> Dict:
        """Predict Mediterranean regional scenarios"""
        return {
            "energy_crisis": {
                "probability": 0.25,
                "impact": "high",
                "mitigation": "diversification_strategy"
            },
            "migration_surge": {
                "probability": 0.35,
                "impact": "medium",
                "mitigation": "eu_partnerships"
            },
            "libya_stabilization": {
                "probability": 0.30,
                "impact": "high",
                "mitigation": "diplomatic_engagement"
            }
        }

class EUIntegrationMetrics:
    """Analysis of Italy's EU integration and reform advocacy"""
    
    def __init__(self):
        self.eu_membership_data = {
            "founding_member": True,
            "membership_year": 1957,
            "euro_adoption": 2002,
            "schengen_member": True
        }
        
        self.fiscal_positions = {
            "stability_pact_disagreement": 0.60,
            "migration_quota_opposition": 0.70,
            "fiscal_flexibility_support": 0.75,
            "recovery_fund_beneficiary": True
        }
    
    def analyze_eu_integration_depth(self) -> Dict:
        """Analyze Italy's EU integration characteristics"""
        return {
            "institutional_integration": {
                "council_voting_power": "high",
                "parliament_seats": 76,
                "commission_influence": "moderate",
                "ecb_influence": "moderate"
            },
            "economic_integration": {
                "eurozone_member": True,
                "single_market_benefits": "high",
                "trade_integration": 0.60,
                "fiscal_transfers": "recipient"
            },
            "policy_alignment": {
                "common_policies": 0.75,
                "opt_outs": 0,
                "selective_compliance": "migration"
            }
        }
    
    def predict_eu_reform_positions(self) -> Dict:
        """Predict Italy's positions on EU reforms"""
        return {
            "fiscal_reform": {
                "stability_pact_revision": 0.75,
                "debt_mutualization": 0.80,
                "investment_flexibility": 0.85
            },
            "migration_reform": {
                "burden_sharing": 0.85,
                "external_borders": 0.70,
                "return_policy": 0.60
            },
            "defense_integration": {
                "european_army": 0.65,
                "defense_spending": 0.70,
                "strategic_autonomy": 0.75
            }
        }

class ItalyGeopoliticalSystem:
    """Comprehensive geopolitical analysis system for Italy"""
    
    def __init__(self):
        self.cultural_metrics = CulturalMetrics()
        self.political_metrics = PoliticalMetrics()
        self.economic_metrics = EconomicMetrics()
        self.security_metrics = SecurityMetrics()
        self.energy_metrics = EnergyMetrics()
        self.technology_metrics = TechnologyMetrics()
        self.mediterranean_analysis = MediterraneanGeopolitics()
        self.eu_integration = EUIntegrationMetrics()
        
        # Historical context markers
        self.historical_milestones = {
            "roman_empire": "27 BCE - 476 CE",
            "renaissance": "14th - 17th centuries",
            "unification": 1861,
            "eu_founding": 1957,
            "euro_adoption": 2002,
            "belt_road_exit": 2023
        }
        
        # Current geopolitical positioning
        self.alliance_memberships = {
            "eu_member": True,
            "nato_member": True,
            "g7_member": True,
            "g20_member": True,
            "belt_road_exit": 2023
        }
    
    def calculate_comprehensive_power_index(self) -> float:
        """Calculate Italy's comprehensive power index"""
        weights = {
            "economic": 0.25,
            "cultural": 0.20,
            "political": 0.15,
            "security": 0.15,
            "energy": 0.10,
            "technology": 0.15
        }
        
        # Normalize metrics to 0-1 scale
        economic_score = min(self.economic_metrics.gdp_total / 3000, 1.0)  # Relative to max €3T
        cultural_score = self.cultural_metrics.soft_power_index
        political_score = self.political_metrics.stability_index
        security_score = self.security_metrics.nato_alliance_strength
        energy_score = self.energy_metrics.energy_security_index
        technology_score = self.technology_metrics.tech_competitiveness
        
        comprehensive_index = (
            weights["economic"] * economic_score +
            weights["cultural"] * cultural_score +
            weights["political"] * political_score +
            weights["security"] * security_score +
            weights["energy"] * energy_score +
            weights["technology"] * technology_score
        )
        
        return round(comprehensive_index, 3)
    
    def analyze_regional_influence(self) -> Dict:
        """Analyze Italy's regional influence patterns"""
        return {
            "european_influence": {
                "eu_institutional_power": "high",
                "mediterranean_leadership": "moderate",
                "southern_europe_anchor": True,
                "northern_europe_relations": "strong"
            },
            "mediterranean_influence": self.mediterranean_analysis.analyze_mediterranean_influence(),
            "global_influence": {
                "g7_participation": "active",
                "un_security_council": False,
                "cultural_soft_power": "very_high",
                "economic_diplomacy": "moderate"
            },
            "transatlantic_relations": {
                "nato_commitment": "strong",
                "us_alignment": 0.93,  # 93% UN voting alignment
                "defense_cooperation": "high"
            }
        }
    
    def predict_strategic_scenarios(self) -> Dict:
        """Predict key strategic scenarios for Italy"""
        base_scenarios = {
            "eu_fiscal_reform": {
                "probability": 0.75,
                "timeline": "2026",
                "impact": "high",
                "italy_position": "supportive"
            },
            "nato_spending_increase": {
                "probability": 0.82,
                "timeline": "2028",
                "impact": "medium",
                "target": "2% GDP"
            },
            "migration_policy_hardening": {
                "probability": 0.65,
                "timeline": "2027",
                "impact": "medium",
                "domestic_pressure": "high"
            },
            "energy_diversification": {
                "probability": 0.85,
                "timeline": "2030",
                "impact": "high",
                "renewable_target": "30%"
            }
        }
        
        # Add Mediterranean-specific scenarios
        mediterranean_scenarios = self.mediterranean_analysis.predict_regional_scenarios()
        
        return {**base_scenarios, "mediterranean": mediterranean_scenarios}
    
    def analyze_economic_vulnerabilities(self) -> Dict:
        """Analyze key economic vulnerabilities"""
        return {
            "debt_sustainability": {
                "debt_to_gdp": "high",
                "eu_fiscal_rules": "constraining",
                "ecb_support": "critical"
            },
            "energy_dependency": {
                "import_dependency": self.energy_metrics.energy_import_dependency,
                "russian_exposure": "reduced",
                "algerian_dependency": self.energy_metrics.algerian_gas_dependency
            },
            "demographic_pressure": {
                "aging_population": "severe",
                "low_birth_rate": 1.2,
                "migration_needs": "high"
            },
            "north_south_divide": {
                "economic_disparity": "significant",
                "investment_needs": "high",
                "political_tensions": "moderate"
            }
        }
    
    def generate_strategic_recommendations(self) -> Dict:
        """Generate strategic recommendations for Italy"""
        return {
            "cultural_diplomacy": {
                "asia_expansion": {
                    "investment": "€150M",
                    "expected_return": "12% soft power boost",
                    "timeline": "2025-2027"
                },
                "unesco_partnerships": {
                    "focus": "made_in_italy_brand",
                    "target_regions": ["Asia", "Latin America"]
                }
            },
            "technology_investment": {
                "rd_target": "2% GDP by 2030",
                "investment_amount": "€40B",
                "focus_areas": ["decentralized_ai", "quantum_security"]
            },
            "energy_strategy": {
                "renewable_expansion": {
                    "target": "30% by 2030",
                    "investment": "€25B",
                    "diversification": "critical"
                },
                "gas_diversification": {
                    "reduce_algerian_dependency": True,
                    "lng_infrastructure": "expand"
                }
            },
            "mediterranean_strategy": {
                "migration_partnerships": {
                    "tunisia_cooperation": "enhance",
                    "libya_stabilization": "support",
                    "eu_burden_sharing": "advocate"
                },
                "energy_diplomacy": {
                    "algeria_relations": "maintain",
                    "egypt_partnerships": "develop"
                }
            }
        }
    
    def export_analysis(self) -> Dict:
        """Export comprehensive analysis data"""
        return {
            "nation": "Italy",
            "module_version": "1.0",
            "analysis_date": datetime.now().isoformat(),
            "comprehensive_power_index": self.calculate_comprehensive_power_index(),
            "metrics": {
                "cultural": self.cultural_metrics.__dict__,
                "political": self.political_metrics.__dict__,
                "economic": self.economic_metrics.__dict__,
                "security": self.security_metrics.__dict__,
                "energy": self.energy_metrics.__dict__,
                "technology": self.technology_metrics.__dict__
            },
            "specialized_analysis": {
                "mediterranean_geopolitics": self.mediterranean_analysis.analyze_mediterranean_influence(),
                "eu_integration": self.eu_integration.analyze_eu_integration_depth()
            },
            "strategic_analysis": {
                "regional_influence": self.analyze_regional_influence(),
                "scenarios": self.predict_strategic_scenarios(),
                "vulnerabilities": self.analyze_economic_vulnerabilities(),
                "recommendations": self.generate_strategic_recommendations()
            },
            "alliance_memberships": self.alliance_memberships,
            "historical_context": self.historical_milestones
        }

def main():
    """Main function to demonstrate Italy analysis capabilities"""
    italy_system = ItalyGeopoliticalSystem()
    
    print("=== ITALY GEOPOLITICAL ANALYSIS SYSTEM ===")
    print("Nations Module #19 - EU Big 4 Completion")
    print(f"Comprehensive Power Index: {italy_system.calculate_comprehensive_power_index()}")
    
    print("\n=== KEY METRICS ===")
    print(f"GDP: €{italy_system.economic_metrics.gdp_total}B")
    print(f"Cultural Soft Power: {italy_system.cultural_metrics.soft_power_index}")
    print(f"Political Stability: {italy_system.political_metrics.stability_index}")
    print(f"Energy Security: {italy_system.energy_metrics.energy_security_index}")
    print(f"NATO Alliance Strength: {italy_system.security_metrics.nato_alliance_strength}")
    
    print("\n=== MEDITERRANEAN STRATEGY ===")
    med_influence = italy_system.mediterranean_analysis.analyze_mediterranean_influence()
    print(f"Algerian Gas Dependency: {med_influence['energy_security']['algerian_gas_dependency']*100}%")
    print(f"Migration Route Management: Central Mediterranean")
    print(f"Naval Capabilities: Advanced (Cavour carrier)")
    
    print("\n=== EU INTEGRATION ===")
    eu_data = italy_system.eu_integration.analyze_eu_integration_depth()
    print(f"EU Founding Member: {italy_system.eu_integration.eu_membership_data['founding_member']}")
    print(f"Trade Integration: {eu_data['economic_integration']['trade_integration']*100}%")
    print(f"Policy Alignment: {eu_data['policy_alignment']['common_policies']*100}%")
    
    print("\n=== STRATEGIC SCENARIOS ===")
    scenarios = italy_system.predict_strategic_scenarios()
    print(f"EU Fiscal Reform Probability: {scenarios['eu_fiscal_reform']['probability']*100}%")
    print(f"NATO Spending Target: {scenarios['nato_spending_increase']['probability']*100}% by 2028")
    print(f"Energy Diversification: {scenarios['energy_diversification']['probability']*100}% by 2030")
    
    return italy_system

if __name__ == "__main__":
    italy_analysis = main()