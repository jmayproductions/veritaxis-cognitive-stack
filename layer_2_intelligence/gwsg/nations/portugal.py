"""
Veritaxis Portugal Geopolitical Analysis Module (23rd Nation)
=============================================================

Comprehensive analysis of Portugal as the Atlantic gateway with Lusophone global influence,
maritime heritage, and EU/NATO integration while maintaining historic ties to former colonies.
Focus on Iberian Peninsula completion, CPLP leadership, and Azores strategic importance.

Key Strategic Elements:
- Iberian Peninsula Completion (with Spain)
- Lusophone Global Network (220M Portuguese speakers)
- Atlantic Strategic Gateway (Azores airbase)
- CPLP Community Leadership
- EU Integration & NATO Atlanticism
- Maritime Cultural Heritage & Tourism Hub

Created: December 2024
Nation Sequence: 23rd (Iberian Peninsula Completion)
Power Index: 0.692 (Atlantic Gateway & Lusophone Hub)
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import numpy as np
from pathlib import Path

# Advanced ML and Analytics
import tensorflow as tf
from transformers import pipeline, AutoTokenizer, AutoModel
import torch
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler

# Blockchain and Web3 Integration
from web3 import Web3
import requests

# Geospatial and Visualization
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import folium
import geopandas as gpd

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class LusophoneInfluence:
    """Analysis of Portugal's unique Lusophone global network and cultural influence."""
    
    # CPLP Network Metrics
    portuguese_speakers_global: int = 220_000_000  # Global Portuguese speakers
    cplp_member_countries: int = 9  # Community of Portuguese Language Countries
    lusophone_trade_volume: float = 30_000_000_000  # €30B trade with CPLP
    diaspora_population_global: int = 5_000_000  # Portuguese diaspora worldwide
    
    # Cultural Export Power
    cultural_export_revenue: float = 22_000_000_000  # €22B tourism revenue
    cultural_goods_exports: float = 1_800_000_000  # €1.8B cultural goods
    fado_global_reach: float = 0.78  # Global recognition of fado music
    saudade_cultural_soft_power: float = 0.85  # Cultural concept global recognition
    
    # Colonial Legacy Management
    colonial_reparations_pressure: float = 0.35  # 35% of CPLP posts demand reparations
    africa_relations_complexity: float = 0.60  # Complex post-colonial relationships
    brazil_partnership_strength: float = 0.82  # Strong Brazil partnership
    lusophone_diplomatic_influence: float = 0.74  # CPLP diplomatic coordination
    
    # Digital Diaspora Engagement
    diaspora_remittances: float = 2_700_000_000  # €2.7B annual remittances
    social_media_lusophone_reach: float = 0.75  # Reach across Lusophone countries
    cultural_campaign_effectiveness: float = 0.68  # Digital cultural promotion
    migration_network_strength: float = 0.82  # Migration network coordination
    
    def calculate_lusophone_power_index(self) -> float:
        """Calculate Portugal's Lusophone influence power."""
        influence_factors = [
            (self.portuguese_speakers_global / 300_000_000) * 0.25,  # Language reach
            (self.lusophone_trade_volume / 50_000_000_000) * 0.20,   # Economic ties
            self.brazil_partnership_strength * 0.20,                 # Key partnership
            self.lusophone_diplomatic_influence * 0.15,              # Diplomatic power
            self.cultural_export_revenue / 30_000_000_000 * 0.10,    # Cultural power
            self.migration_network_strength * 0.10                   # Network strength
        ]
        return sum(influence_factors)
    
    def assess_colonial_legacy_challenges(self) -> Dict[str, float]:
        """Assess challenges from colonial legacy management."""
        return {
            "reparations_pressure": self.colonial_reparations_pressure,
            "africa_relationship_complexity": self.africa_relations_complexity,
            "historical_narrative_disputes": 0.45,  # Historical interpretation conflicts
            "cultural_appropriation_concerns": 0.30,  # Cultural heritage disputes
            "political_interference_accusations": 0.25,  # Neo-colonial accusations
            "economic_dependency_criticism": 0.40,  # Trade relationship imbalances
        }

@dataclass
class AtlanticStrategicPosition:
    """Analysis of Portugal's Atlantic strategic positioning and NATO role."""
    
    # Azores Strategic Importance
    azores_airbase_strategic_value: float = 0.92  # Critical Atlantic positioning
    us_azores_lease_revenue: float = 100_000_000  # €100M annual lease
    nato_atlantic_coordination: float = 0.88  # Atlantic alliance coordination
    maritime_domain_awareness: float = 0.84  # Atlantic maritime monitoring
    
    # NATO Integration Metrics
    nato_commitment_level: float = 0.90  # High NATO commitment
    defense_spending_gdp_ratio: float = 0.014  # 1.4% GDP (below 2% target)
    alliance_interoperability: float = 0.85  # Military interoperability score
    atlantic_security_contributions: float = 0.82  # Atlantic security role
    
    # EU Atlantic Strategy
    eu_atlantic_coordination: float = 0.79  # EU Atlantic strategy role
    maritime_security_leadership: float = 0.76  # Maritime security contributions
    climate_migration_gateway: float = 0.65  # African climate migration route
    energy_corridor_potential: float = 0.70  # Renewable energy corridor
    
    # Geopolitical Positioning
    us_relationship_strength: float = 0.88  # Strong US bilateral ties
    uk_historic_alliance: float = 0.86  # Historic UK alliance (1386)
    china_trade_balance: float = 0.40  # Moderate China engagement
    russia_sanctions_compliance: float = 0.95  # Strong sanctions compliance
    
    def calculate_atlantic_strategic_value(self) -> float:
        """Calculate Portugal's Atlantic strategic value."""
        strategic_components = [
            self.azores_airbase_strategic_value * 0.30,
            self.nato_atlantic_coordination * 0.25,
            self.maritime_domain_awareness * 0.20,
            self.us_relationship_strength * 0.15,
            self.eu_atlantic_coordination * 0.10
        ]
        return sum(strategic_components)
    
    def assess_strategic_vulnerabilities(self) -> Dict[str, float]:
        """Assess strategic vulnerabilities in Atlantic position."""
        return {
            "defense_spending_shortfall": 1 - (self.defense_spending_gdp_ratio / 0.02),
            "geographic_isolation": 0.45,  # Atlantic periphery challenges
            "climate_migration_pressure": 0.50,  # African climate migration
            "energy_import_dependency": 0.68,  # Energy import vulnerabilities
            "small_state_limitations": 0.55,  # Limited independent capabilities
        }

@dataclass
class MaritimeEconomicModel:
    """Analysis of Portugal's maritime-focused economic model and development."""
    
    # Core Economic Indicators
    gdp_total: float = 255_000_000_000  # €255B GDP
    gdp_per_capita: float = 24_750  # €24,750 per capita
    trade_balance: float = -7_000_000_000  # -€7B trade deficit
    eu_funds_dependency: float = 16_000_000_000  # €16B EU funds 2021-2027
    
    # Maritime and Tourism Economy
    tourism_gdp_contribution: float = 0.085  # 8.5% of GDP
    annual_tourist_arrivals: float = 15_500_000  # 15.5M annual visitors
    port_wine_exports: float = 1_200_000_000  # €1.2B port wine exports
    maritime_industries_revenue: float = 3_500_000_000  # €3.5B maritime industries
    
    # Innovation and Technology
    rd_spending_gdp_ratio: float = 0.016  # 1.6% of GDP on R&D
    fintech_sector_growth: float = 0.25  # 25% annual fintech growth
    renewable_energy_share: float = 0.52  # 52% renewable energy mix
    ai_research_output: int = 220  # AI publications annually
    
    # EU Integration Benefits
    eu_trade_dependency: float = 0.65  # 65% trade with EU
    structural_funds_impact: float = 0.15  # 15% GDP from EU funds historically
    eurozone_stability_contribution: float = 0.75  # Eurozone stability role
    single_market_integration: float = 0.88  # Single market integration depth
    
    def calculate_economic_sustainability_index(self) -> float:
        """Calculate economic sustainability and resilience."""
        sustainability_factors = [
            (self.tourism_gdp_contribution * 5) * 0.20,  # Tourism strength
            self.renewable_energy_share * 0.20,           # Energy sustainability
            self.rd_spending_gdp_ratio * 50 * 0.15,       # Innovation investment
            self.single_market_integration * 0.15,        # EU integration benefits
            (1 - abs(self.trade_balance) / self.gdp_total * 10) * 0.15,  # Trade balance
            self.fintech_sector_growth * 2 * 0.15         # Technology growth
        ]
        return min(sum(sustainability_factors), 1.0)
    
    def assess_economic_vulnerabilities(self) -> Dict[str, float]:
        """Assess economic model vulnerabilities."""
        return {
            "eu_funds_dependency": self.eu_funds_dependency / self.gdp_total,
            "trade_deficit_pressure": abs(self.trade_balance) / self.gdp_total,
            "tourism_concentration_risk": 0.60,  # High tourism dependency
            "energy_import_dependency": 0.68,    # Energy import reliance
            "low_productivity_growth": 0.55,     # Productivity challenges
            "demographic_transition": 0.65,      # Aging population pressures
        }

class PortugalGeopoliticalAnalysis:
    """
    Advanced geopolitical analysis system for Portugal.
    
    Integrates Lusophone influence, Atlantic strategic positioning, maritime economic model,
    and EU/NATO integration for comprehensive strategic assessment.
    """
    
    def __init__(self):
        self.country_name = "Portugal"
        self.country_code = "PT"
        self.analysis_date = datetime.now()
        self.power_index = 0.692  # Atlantic gateway & Lusophone hub
        
        # Initialize analysis components
        self.lusophone_influence = LusophoneInfluence()
        self.atlantic_position = AtlanticStrategicPosition()
        self.economic_model = MaritimeEconomicModel()
        
        # ML Models
        self.sentiment_analyzer = None
        self.lusophone_predictor = None
        
        # Data storage
        self.analysis_cache = {}
        self.blockchain_data = {}
        
        logger.info(f"Initialized Portugal Geopolitical Analysis Module - Power Index: {self.power_index}")
    
    async def initialize_ml_models(self):
        """Initialize machine learning models for analysis."""
        try:
            # Multilingual sentiment analysis for Lusophone network
            self.sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model="nlptown/bert-base-multilingual-uncased-sentiment",
                device=0 if torch.cuda.is_available() else -1
            )
            
            # Lusophone influence prediction model
            self.lusophone_predictor = GradientBoostingRegressor(
                n_estimators=120,
                random_state=42
            )
            
            logger.info("ML models initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing ML models: {e}")
            raise
    
    def calculate_comprehensive_power_index(self) -> Dict[str, float]:
        """Calculate comprehensive power index across all domains."""
        
        # Lusophone Influence (25% weight) - Portugal's unique strength
        lusophone_power = self.lusophone_influence.calculate_lusophone_power_index()
        lusophone_component = lusophone_power * 0.25
        
        # Atlantic Strategic Position (20% weight)
        atlantic_value = self.atlantic_position.calculate_atlantic_strategic_value()
        atlantic_component = atlantic_value * 0.20
        
        # Economic Sustainability (20% weight)
        economic_sustainability = self.economic_model.calculate_economic_sustainability_index()
        economic_component = economic_sustainability * 0.20
        
        # EU Integration Benefits (15% weight)
        eu_integration = np.mean([
            self.economic_model.single_market_integration,
            self.economic_model.eurozone_stability_contribution,
            self.atlantic_position.eu_atlantic_coordination
        ]) * 0.15
        
        # NATO Alliance Value (10% weight)
        nato_value = np.mean([
            self.atlantic_position.nato_commitment_level,
            self.atlantic_position.alliance_interoperability,
            self.atlantic_position.atlantic_security_contributions
        ]) * 0.10
        
        # Cultural Soft Power (10% weight)
        cultural_power = np.mean([
            self.lusophone_influence.fado_global_reach,
            self.lusophone_influence.saudade_cultural_soft_power,
            self.lusophone_influence.cultural_campaign_effectiveness
        ]) * 0.10
        
        total_power = (lusophone_component + atlantic_component + economic_component + 
                      eu_integration + nato_value + cultural_power)
        
        return {
            "total_power_index": total_power,
            "lusophone_influence": lusophone_component,
            "atlantic_strategic_position": atlantic_component,
            "economic_sustainability": economic_component,
            "eu_integration_benefits": eu_integration,
            "nato_alliance_value": nato_value,
            "cultural_soft_power": cultural_power,
            "component_breakdown": {
                "cplp_network_power": lusophone_power,
                "azores_strategic_value": self.atlantic_position.azores_airbase_strategic_value,
                "tourism_economic_contribution": self.economic_model.tourism_gdp_contribution,
                "diaspora_influence": self.lusophone_influence.migration_network_strength,
                "renewable_energy_transition": self.economic_model.renewable_energy_share
            }
        }
    
    async def analyze_lusophone_network_dynamics(self) -> Dict[str, Any]:
        """Analyze complex Lusophone network dynamics and opportunities."""
        
        # CPLP relationship assessment
        cplp_relationships = {
            "brazil_partnership": {
                "strength": self.lusophone_influence.brazil_partnership_strength,
                "trade_volume": 15_000_000_000,  # €15B bilateral trade
                "cultural_cooperation": 0.88,
                "diplomatic_coordination": 0.82
            },
            "angola_relations": {
                "complexity": 0.65,  # Post-colonial complexity
                "oil_energy_ties": 0.70,
                "reconstruction_cooperation": 0.75,
                "historical_tensions": 0.45
            },
            "mozambique_ties": {
                "development_aid": 0.78,
                "natural_gas_cooperation": 0.82,
                "cultural_exchange": 0.85,
                "infrastructure_projects": 0.70
            },
            "east_timor_support": {
                "diplomatic_backing": 0.95,
                "development_assistance": 0.88,
                "cultural_preservation": 0.92,
                "sovereignty_support": 0.98
            }
        }
        
        # Colonial legacy challenges
        legacy_challenges = self.lusophone_influence.assess_colonial_legacy_challenges()
        
        # Digital diaspora engagement opportunities
        diaspora_opportunities = {
            "remittance_facilitation": 0.85,  # Digital payment systems
            "cultural_content_creation": 0.78,  # Lusophone content platforms
            "education_network_expansion": 0.82,  # Portuguese language education
            "business_network_coordination": 0.75,  # Entrepreneurship networks
            "political_lobby_coordination": 0.70   # Diaspora political influence
        }
        
        # Network expansion potential
        expansion_potential = {
            "macau_bridge_role": 0.65,  # China-Lusophone bridge
            "lusophone_africa_integration": 0.70,  # African integration
            "brazil_eu_coordination": 0.75,  # Brazil-EU bridge
            "global_south_leadership": 0.60   # Global South coordination
        }
        
        return {
            "cplp_relationship_matrix": cplp_relationships,
            "colonial_legacy_challenges": legacy_challenges,
            "diaspora_engagement_opportunities": diaspora_opportunities,
            "network_expansion_potential": expansion_potential,
            "lusophone_influence_score": self.lusophone_influence.calculate_lusophone_power_index(),
            "network_resilience_assessment": {
                "cultural_cohesion": 0.78,
                "economic_interdependence": 0.65,
                "political_coordination": 0.70,
                "language_preservation": 0.85
            }
        }
    
    async def analyze_atlantic_strategic_importance(self) -> Dict[str, Any]:
        """Analyze Portugal's Atlantic strategic positioning."""
        
        # Azores strategic analysis
        azores_analysis = {
            "us_military_cooperation": {
                "airbase_strategic_value": self.atlantic_position.azores_airbase_strategic_value,
                "lease_revenue": self.atlantic_position.us_azores_lease_revenue,
                "nato_integration": 0.88,
                "crisis_response_capability": 0.85
            },
            "atlantic_monitoring": {
                "maritime_domain_awareness": self.atlantic_position.maritime_domain_awareness,
                "submarine_detection": 0.82,
                "shipping_lane_security": 0.89,
                "climate_monitoring": 0.75
            },
            "energy_hub_potential": {
                "offshore_wind_capacity": 0.85,
                "green_hydrogen_production": 0.70,
                "energy_storage_potential": 0.65,
                "eu_energy_corridor": 0.72
            }
        }
        
        # NATO Atlantic coordination
        nato_coordination = {
            "alliance_contributions": self.atlantic_position.atlantic_security_contributions,
            "interoperability_level": self.atlantic_position.alliance_interoperability,
            "defense_spending_gap": 1 - (self.atlantic_position.defense_spending_gdp_ratio / 0.02),
            "joint_operations_participation": 0.88
        }
        
        # Strategic vulnerabilities
        strategic_vulnerabilities = self.atlantic_position.assess_strategic_vulnerabilities()
        
        # Future strategic opportunities
        strategic_opportunities = {
            "africa_europe_bridge": 0.75,  # Migration and trade bridge
            "renewable_energy_hub": 0.80,  # Atlantic renewable energy
            "space_cooperation": 0.65,     # Azores space facilities
            "maritime_research_center": 0.70,  # Ocean research leadership
            "climate_resilience_model": 0.78   # Climate adaptation leadership
        }
        
        return {
            "azores_strategic_analysis": azores_analysis,
            "nato_coordination_assessment": nato_coordination,
            "strategic_vulnerabilities": strategic_vulnerabilities,
            "strategic_opportunities": strategic_opportunities,
            "overall_atlantic_value": self.atlantic_position.calculate_atlantic_strategic_value()
        }
    
    async def generate_portugal_scenarios(self) -> Dict[str, Any]:
        """Generate strategic scenarios for Portugal's future."""
        
        scenarios = {
            "lusophone_renaissance": {
                "probability": 0.65,
                "description": "Enhanced CPLP integration drives economic and cultural growth",
                "power_index_change": +0.15,
                "key_factors": [
                    "Brazil economic partnership expansion",
                    "Angola energy cooperation growth",
                    "Digital diaspora network integration",
                    "Lusophone education platform success"
                ],
                "timeline": "2025-2035"
            },
            
            "atlantic_energy_hub": {
                "probability": 0.70,
                "description": "Portugal becomes Atlantic renewable energy coordination center",
                "power_index_change": +0.12,
                "key_factors": [
                    "Azores green hydrogen production",
                    "Atlantic wind farm development",
                    "EU energy corridor leadership",
                    "Climate technology innovation"
                ],
                "timeline": "2026-2035"
            },
            
            "eu_peripheral_stagnation": {
                "probability": 0.35,
                "description": "Continued periphery status with limited growth potential",
                "power_index_change": -0.10,
                "key_factors": [
                    "EU funds dependency continuation",
                    "Low productivity growth persistence",
                    "Brain drain to core EU countries",
                    "Tourism dependency vulnerability"
                ],
                "timeline": "2025-2030"
            },
            
            "cultural_soft_power_expansion": {
                "probability": 0.60,
                "description": "Portuguese culture gains global recognition and influence",
                "power_index_change": +0.08,
                "key_factors": [
                    "Fado UNESCO heritage expansion",
                    "Lusophone film industry growth",
                    "Digital cultural content creation",
                    "Global Portuguese language promotion"
                ],
                "timeline": "2025-2032"
            },
            
            "climate_migration_gateway": {
                "probability": 0.55,
                "description": "Portugal manages African climate migration flows effectively",
                "power_index_change": +0.05,
                "key_factors": [
                    "Migration integration success",
                    "EU solidarity mechanism benefits",
                    "Africa partnership strengthening",
                    "Demographic revitalization"
                ],
                "timeline": "2025-2040"
            }
        }
        
        return scenarios
    
    def create_portugal_dashboard(self) -> Dict[str, Any]:
        """Create comprehensive dashboard for Portugal analysis."""
        
        # Power index calculation
        power_metrics = self.calculate_comprehensive_power_index()
        
        # Key performance indicators
        kpis = {
            "gdp_rank_europe": 15,  # 15th largest European economy
            "lusophone_network_reach": 220_000_000,  # Portuguese speakers
            "tourism_competitiveness_rank": 12,  # Global tourism ranking
            "renewable_energy_share": 0.52,  # 52% renewable energy
            "eu_integration_depth": 0.88,  # Single market integration
            "cplp_leadership_role": 0.78,  # CPLP coordination
        }
        
        # Strategic assets
        strategic_assets = {
            "azores_airbase": {
                "strategic_value": self.atlantic_position.azores_airbase_strategic_value,
                "annual_lease_revenue": self.atlantic_position.us_azores_lease_revenue,
                "nato_importance": "Critical Atlantic position"
            },
            "lusophone_network": {
                "total_speakers": self.lusophone_influence.portuguese_speakers_global,
                "cplp_countries": self.lusophone_influence.cplp_member_countries,
                "trade_volume": self.lusophone_influence.lusophone_trade_volume
            },
            "cultural_heritage": {
                "unesco_sites": 17,  # UNESCO World Heritage sites
                "cultural_exports": self.lusophone_influence.cultural_export_revenue,
                "fado_recognition": self.lusophone_influence.fado_global_reach
            },
            "renewable_energy": {
                "energy_mix_renewable": self.economic_model.renewable_energy_share,
                "atlantic_wind_potential": "High",
                "green_hydrogen_capacity": "Developing"
            }
        }
        
        # Regional positioning
        regional_positioning = {
            "iberian_partnership": {
                "spain_cooperation": 0.82,
                "peninsula_coordination": 0.75,
                "eu_southwestern_gateway": 0.78
            },
            "atlantic_identity": {
                "maritime_heritage": 0.90,
                "ocean_research_leadership": 0.70,
                "island_territories_management": 0.85
            },
            "lusophone_leadership": {
                "cplp_coordination": 0.78,
                "brazil_partnership": 0.82,
                "africa_relations": 0.65
            }
        }
        
        return {
            "country_overview": {
                "name": self.country_name,
                "power_index": self.power_index,
                "analysis_date": self.analysis_date.isoformat(),
                "strategic_classification": "Atlantic Gateway & Lusophone Hub"
            },
            "power_metrics": power_metrics,
            "key_performance_indicators": kpis,
            "strategic_assets": strategic_assets,
            "regional_positioning": regional_positioning,
            "lusophone_influence": {
                "network_power": self.lusophone_influence.calculate_lusophone_power_index(),
                "global_reach": self.lusophone_influence.portuguese_speakers_global,
                "diaspora_strength": self.lusophone_influence.migration_network_strength,
                "cultural_soft_power": self.lusophone_influence.saudade_cultural_soft_power
            }
        }
    
    async def generate_portugal_visualization(self) -> Dict[str, Any]:
        """Generate comprehensive visualizations for Portugal analysis."""
        
        try:
            # Atlantic strategic position radar chart
            atlantic_metrics = {
                'Lusophone Influence': self.lusophone_influence.calculate_lusophone_power_index(),
                'Atlantic Strategic Value': self.atlantic_position.calculate_atlantic_strategic_value(),
                'Economic Sustainability': self.economic_model.calculate_economic_sustainability_index(),
                'NATO Integration': np.mean([
                    self.atlantic_position.nato_commitment_level,
                    self.atlantic_position.alliance_interoperability
                ]),
                'EU Integration': self.economic_model.single_market_integration,
                'Cultural Soft Power': np.mean([
                    self.lusophone_influence.fado_global_reach,
                    self.lusophone_influence.saudade_cultural_soft_power
                ])
            }
            
            # Create radar chart
            fig_radar = go.Figure()
            
            fig_radar.add_trace(go.Scatterpolar(
                r=list(atlantic_metrics.values()),
                theta=list(atlantic_metrics.keys()),
                fill='toself',
                name='Portugal Strategic Profile',
                line_color='green'
            ))
            
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )),
                showlegend=True,
                title="Portugal Atlantic Gateway & Lusophone Influence"
            )
            
            # CPLP network visualization
            fig_cplp = go.Figure()
            
            cplp_data = {
                'Portugal': 1.0,  # Hub country
                'Brazil': 0.82,   # Strong partnership
                'Angola': 0.65,   # Complex relations
                'Mozambique': 0.70,  # Development cooperation
                'Cape Verde': 0.85,  # Close ties
                'Guinea-Bissau': 0.60,  # Moderate relations
                'São Tomé & Príncipe': 0.80,  # Strong support
                'East Timor': 0.95,  # Very strong support
                'Equatorial Guinea': 0.45   # Limited engagement
            }
            
            fig_cplp.add_trace(go.Bar(
                x=list(cplp_data.keys()),
                y=list(cplp_data.values()),
                marker_color='blue',
                name='CPLP Network Strength'
            ))
            
            fig_cplp.update_layout(
                title="Portugal CPLP Network Influence",
                xaxis_title="CPLP Member Countries",
                yaxis_title="Relationship Strength (0-1)",
                xaxis_tickangle=-45
            )
            
            return {
                "atlantic_strategic_radar": fig_radar.to_html(include_plotlyjs='cdn'),
                "cplp_network_strength": fig_cplp.to_html(include_plotlyjs='cdn'),
                "summary_metrics": {
                    "total_visualizations": 2,
                    "power_index": self.power_index,
                    "key_strengths": [
                        "Lusophone global network (220M speakers)",
                        "Azores Atlantic strategic position",
                        "Cultural soft power (fado, saudade)",
                        "Renewable energy transition leadership"
                    ],
                    "key_opportunities": [
                        "CPLP economic integration expansion",
                        "Atlantic energy hub development",
                        "Climate migration management",
                        "Digital diaspora engagement"
                    ]
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating visualizations: {e}")
            return {"error": str(e)}

# Analysis execution functions
async def run_portugal_analysis():
    """Execute comprehensive Portugal geopolitical analysis."""
    
    try:
        # Initialize analysis system
        pt_analysis = PortugalGeopoliticalAnalysis()
        await pt_analysis.initialize_ml_models()
        
        # Run comprehensive analysis
        logger.info("Starting comprehensive Portugal analysis...")
        
        # Calculate power metrics
        power_metrics = pt_analysis.calculate_comprehensive_power_index()
        logger.info(f"Portugal Power Index: {power_metrics['total_power_index']:.3f}")
        
        # Analyze Lusophone network
        lusophone_analysis = await pt_analysis.analyze_lusophone_network_dynamics()
        logger.info(f"Lusophone Network Power: {lusophone_analysis['lusophone_influence_score']:.3f}")
        
        # Analyze Atlantic strategic importance
        atlantic_analysis = await pt_analysis.analyze_atlantic_strategic_importance()
        logger.info(f"Atlantic Strategic Value: {atlantic_analysis['overall_atlantic_value']:.3f}")
        
        # Generate scenarios
        scenarios = await pt_analysis.generate_portugal_scenarios()
        logger.info(f"Generated {len(scenarios)} strategic scenarios")
        
        # Create dashboard
        dashboard = pt_analysis.create_portugal_dashboard()
        
        # Generate visualizations
        visualizations = await pt_analysis.generate_portugal_visualization()
        
        # Compile comprehensive results
        results = {
            "analysis_metadata": {
                "country": "Portugal",
                "power_index": pt_analysis.power_index,
                "analysis_date": pt_analysis.analysis_date.isoformat(),
                "module_version": "1.0.0"
            },
            "power_metrics": power_metrics,
            "lusophone_network_analysis": lusophone_analysis,
            "atlantic_strategic_analysis": atlantic_analysis,
            "strategic_scenarios": scenarios,
            "dashboard": dashboard,
            "visualizations": visualizations,
            "lusophone_influence": {
                "network_power": pt_analysis.lusophone_influence.calculate_lusophone_power_index(),
                "global_reach": pt_analysis.lusophone_influence.portuguese_speakers_global,
                "cplp_coordination": pt_analysis.lusophone_influence.lusophone_diplomatic_influence
            },
            "atlantic_positioning": {
                "strategic_value": pt_analysis.atlantic_position.calculate_atlantic_strategic_value(),
                "azores_importance": pt_analysis.atlantic_position.azores_airbase_strategic_value,
                "nato_integration": pt_analysis.atlantic_position.nato_commitment_level
            }
        }
        
        logger.info("Portugal analysis completed successfully")
        return results
        
    except Exception as e:
        logger.error(f"Error in Portugal analysis: {e}")
        raise

def get_portugal_summary() -> Dict[str, Any]:
    """Get quick summary of Portugal's geopolitical position."""
    
    return {
        "country": "Portugal",
        "power_index": 0.692,
        "classification": "Atlantic Gateway & Lusophone Hub",
        "key_strengths": [
            "Lusophone global network (220M Portuguese speakers)",
            "Azores Atlantic strategic airbase (NATO critical position)",
            "CPLP leadership (9 member countries coordination)",
            "Cultural soft power (fado, saudade global recognition)",
            "Renewable energy transition (52% renewable mix)",
            "Historic maritime heritage and tourism appeal"
        ],
        "strategic_vulnerabilities": [
            "EU funds dependency (€16B structural funds 2021-2027)",
            "Trade deficit pressure (-€7B annual deficit)",
            "Defense spending shortfall (1.4% vs 2% NATO target)",
            "Colonial legacy challenges in Africa",
            "Economic periphery status in EU",
            "Demographic transition and aging population"
        ],
        "alliance_commitments": {
            "nato_member": True,
            "eu_member": True,
            "cplp_leader": True,
            "azores_us_lease": True,
            "uk_historic_alliance": True
        },
        "economic_indicators": {
            "gdp": "€255B (15th in Europe)",
            "gdp_per_capita": "€24,750",
            "trade_balance": "-€7B deficit",
            "tourism_contribution": "8.5% of GDP",
            "renewable_energy": "52% of energy mix"
        }
    }

if __name__ == "__main__":
    # Run analysis if executed directly
    import asyncio
    
    async def main():
        results = await run_portugal_analysis()
        print(json.dumps(results, indent=2, default=str))
    
    asyncio.run(main())