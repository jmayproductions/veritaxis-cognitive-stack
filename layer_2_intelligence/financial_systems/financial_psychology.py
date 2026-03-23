"""
Financial Psychology and Economic Warfare Framework

This module implements advanced financial psychology systems including behavioral finance
models, market manipulation detection, economic warfare strategies, and financial
misinformation operations for OSINT and counter-intelligence applications.

Author: Veritaxis Logic Framework
Version: 1.0
Domain: Financial Psychology / Economic Warfare / Market Manipulation / Behavioral Finance
Source: The Psychology of Money by Morgan Housel + Financial Misinformation Detection Systems
"""

import json
import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import hashlib


class WealthType(Enum):
    WEALTH = "wealth"          # Hidden, stored utility
    RICH = "rich"              # Visible status signaling


class MarketManipulationType(Enum):
    PUMP_AND_DUMP = "pump_and_dump"
    BEAR_RAID = "bear_raid"
    INSIDER_TRADING = "insider_trading"
    WASH_TRADING = "wash_trading"
    SPOOFING = "spoofing"
    CORNERING = "cornering"
    MISINFORMATION_CAMPAIGN = "misinformation_campaign"


class FinancialBias(Enum):
    LOSS_AVERSION = "loss_aversion"
    OVERCONFIDENCE = "overconfidence"
    HERDING = "herding"
    ANCHORING = "anchoring"
    RECENCY_BIAS = "recency_bias"
    CONFIRMATION_BIAS = "confirmation_bias"
    AVAILABILITY_HEURISTIC = "availability_heuristic"
    GREED_FEAR_CYCLE = "greed_fear_cycle"


class EconomicWarfareStrategy(Enum):
    CURRENCY_MANIPULATION = "currency_manipulation"
    SANCTIONS_EVASION = "sanctions_evasion"
    RESOURCE_WEAPONIZATION = "resource_weaponization"
    FINANCIAL_DESTABILIZATION = "financial_destabilization"
    TRADE_WAR_TACTICS = "trade_war_tactics"
    CRYPTO_DISRUPTION = "crypto_disruption"


class MarketSentiment(Enum):
    EXTREME_FEAR = "extreme_fear"
    FEAR = "fear"
    NEUTRAL = "neutral"
    GREED = "greed"
    EXTREME_GREED = "extreme_greed"


@dataclass
class FinancialProfile:
    """Individual financial psychology profile"""
    profile_id: str
    name: str
    wealth_type: WealthType
    risk_tolerance: float  # 0.0-1.0
    time_horizon: float   # 0.0-1.0 (short to long term)
    
    # Behavioral characteristics
    dominant_biases: List[FinancialBias]
    emotional_triggers: Dict[str, float]  # trigger -> sensitivity
    decision_heuristics: Dict[str, float]
    
    # Financial status
    net_worth: float
    income_stability: float  # 0.0-1.0
    debt_ratio: float       # 0.0-1.0
    
    # Psychological factors
    ego_attachment: float    # 0.0-1.0
    social_comparison_tendency: float  # 0.0-1.0
    financial_anxiety_level: float     # 0.0-1.0
    
    # Manipulation susceptibility
    misinformation_susceptibility: float = 0.5
    fomo_sensitivity: float = 0.5             # Fear of missing out
    authority_bias_strength: float = 0.5


@dataclass
class MarketManipulationOperation:
    """Market manipulation operation profile"""
    operation_id: str
    manipulation_type: MarketManipulationType
    target_asset: str
    target_profiles: List[str]  # Financial profile IDs
    
    # Operation parameters
    false_information: str
    distribution_channels: List[str]
    coordination_level: float    # 0.0-1.0
    
    # Timing and execution
    operation_timeline: Dict[str, datetime]
    market_conditions: Dict[str, float]
    
    # Effectiveness metrics
    price_impact: float = 0.0
    volume_impact: float = 0.0
    sentiment_shift: float = 0.0
    detection_risk: float = 0.5


@dataclass
class EconomicWarfareTarget:
    """Target for economic warfare operations"""
    target_id: str
    target_type: str  # nation, corporation, individual, market
    economic_vulnerabilities: Dict[str, float]
    financial_dependencies: Dict[str, float]
    
    # Strategic value
    systemic_importance: float   # 0.0-1.0
    network_centrality: float    # 0.0-1.0
    
    # Defense capabilities
    regulatory_strength: float   # 0.0-1.0
    counter_intelligence: float  # 0.0-1.0
    economic_resilience: float   # 0.0-1.0


class FinancialPsychologySystem:
    """
    Comprehensive financial psychology and economic warfare framework
    implementing behavioral finance models, market manipulation detection,
    and economic influence operations
    """
    
    def __init__(self):
        self.financial_profiles: Dict[str, FinancialProfile] = {}
        self.manipulation_operations: Dict[str, MarketManipulationOperation] = {}
        self.economic_targets: Dict[str, EconomicWarfareTarget] = {}
        
        # Market data
        self.market_sentiment: MarketSentiment = MarketSentiment.NEUTRAL
        self.market_volatility: float = 0.5
        self.misinformation_campaigns: Dict[str, Dict[str, Any]] = {}
        
        # Operation logging
        self.operation_log: List[Dict[str, Any]] = []
        
        # Initialize frameworks
        self._initialize_bias_models()
        self._initialize_manipulation_patterns()
    
    def create_financial_profile(self,
                                name: str,
                                wealth_characteristics: Dict[str, Any],
                                psychological_traits: Dict[str, Any]) -> FinancialProfile:
        """
        Create comprehensive financial psychology profile for analysis
        """
        profile_id = self._generate_profile_id(name)
        
        # Extract wealth characteristics
        wealth_type = WealthType(wealth_characteristics.get('wealth_type', 'wealth'))
        risk_tolerance = wealth_characteristics.get('risk_tolerance', 0.5)
        time_horizon = wealth_characteristics.get('time_horizon', 0.5)
        net_worth = wealth_characteristics.get('net_worth', 100000)
        income_stability = wealth_characteristics.get('income_stability', 0.5)
        debt_ratio = wealth_characteristics.get('debt_ratio', 0.3)
        
        # Extract psychological traits
        dominant_biases = [FinancialBias(bias) for bias in psychological_traits.get('dominant_biases', ['loss_aversion'])]
        emotional_triggers = psychological_traits.get('emotional_triggers', {
            'market_crash': 0.8,
            'social_pressure': 0.6,
            'fomo': 0.7,
            'authority_figures': 0.5
        })
        
        decision_heuristics = psychological_traits.get('decision_heuristics', {
            'follow_crowd': 0.6,
            'trust_experts': 0.7,
            'past_experience': 0.8,
            'gut_feeling': 0.4
        })
        
        ego_attachment = psychological_traits.get('ego_attachment', 0.5)
        social_comparison = psychological_traits.get('social_comparison_tendency', 0.6)
        financial_anxiety = psychological_traits.get('financial_anxiety_level', 0.5)
        
        # Calculate manipulation susceptibility
        susceptibility = self._calculate_manipulation_susceptibility(
            dominant_biases, emotional_triggers, ego_attachment, social_comparison
        )
        
        fomo_sensitivity = emotional_triggers.get('fomo', 0.5) * social_comparison
        authority_bias = decision_heuristics.get('trust_experts', 0.5)
        
        profile = FinancialProfile(
            profile_id=profile_id,
            name=name,
            wealth_type=wealth_type,
            risk_tolerance=risk_tolerance,
            time_horizon=time_horizon,
            dominant_biases=dominant_biases,
            emotional_triggers=emotional_triggers,
            decision_heuristics=decision_heuristics,
            net_worth=net_worth,
            income_stability=income_stability,
            debt_ratio=debt_ratio,
            ego_attachment=ego_attachment,
            social_comparison_tendency=social_comparison,
            financial_anxiety_level=financial_anxiety,
            misinformation_susceptibility=susceptibility,
            fomo_sensitivity=fomo_sensitivity,
            authority_bias_strength=authority_bias
        )
        
        self.financial_profiles[profile_id] = profile
        
        self._log_operation({
            'action': 'financial_profile_created',
            'profile_id': profile_id,
            'name': name,
            'wealth_type': wealth_type.value,
            'susceptibility': susceptibility,
            'timestamp': datetime.now()
        })
        
        return profile
    
    def simulate_market_manipulation(self,
                                   manipulation_type: MarketManipulationType,
                                   target_asset: str,
                                   target_profile_ids: List[str],
                                   operation_parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate market manipulation operation and measure effectiveness
        """
        operation_id = self._generate_operation_id(f"{manipulation_type.value}_{target_asset}")
        
        # Extract operation parameters
        false_info = operation_parameters.get('false_information', "Misleading market information")
        channels = operation_parameters.get('distribution_channels', ['social_media', 'forums'])
        coordination = operation_parameters.get('coordination_level', 0.5)
        
        # Create operation
        operation = MarketManipulationOperation(
            operation_id=operation_id,
            manipulation_type=manipulation_type,
            target_asset=target_asset,
            target_profiles=target_profile_ids,
            false_information=false_info,
            distribution_channels=channels,
            coordination_level=coordination,
            operation_timeline={
                'start': datetime.now(),
                'peak': datetime.now() + timedelta(hours=2),
                'end': datetime.now() + timedelta(hours=6)
            },
            market_conditions={
                'volatility': self.market_volatility,
                'sentiment': self._sentiment_to_value(self.market_sentiment),
                'volume': random.uniform(0.5, 1.5)
            }
        )
        
        # Simulate target responses
        target_responses = {}
        total_impact = 0.0
        
        for profile_id in target_profile_ids:
            if profile_id in self.financial_profiles:
                profile = self.financial_profiles[profile_id]
                response = self._simulate_individual_response(profile, operation)
                target_responses[profile_id] = response
                total_impact += response['behavior_change_magnitude']
        
        # Calculate operation effectiveness
        effectiveness = self._calculate_manipulation_effectiveness(
            operation, target_responses, len(target_profile_ids)
        )
        
        operation.price_impact = effectiveness['price_impact']
        operation.volume_impact = effectiveness['volume_impact']
        operation.sentiment_shift = effectiveness['sentiment_shift']
        operation.detection_risk = effectiveness['detection_risk']
        
        self.manipulation_operations[operation_id] = operation
        
        result = {
            'operation_id': operation_id,
            'manipulation_type': manipulation_type.value,
            'target_asset': target_asset,
            'target_count': len(target_profile_ids),
            'target_responses': target_responses,
            'effectiveness_metrics': effectiveness,
            'overall_impact': total_impact / len(target_profile_ids) if target_profile_ids else 0,
            'detection_risk': operation.detection_risk,
            'simulation_timestamp': datetime.now().isoformat()
        }
        
        self._log_operation({
            'action': 'market_manipulation_simulated',
            'operation_id': operation_id,
            'manipulation_type': manipulation_type.value,
            'target_asset': target_asset,
            'effectiveness': effectiveness['overall_effectiveness'],
            'detection_risk': operation.detection_risk,
            'timestamp': datetime.now()
        })
        
        return result
    
    def detect_financial_misinformation(self,
                                      content: str,
                                      source_info: Dict[str, Any],
                                      market_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect financial misinformation and assess manipulation probability
        """
        detection_id = self._generate_detection_id(content[:20])
        
        # Analyze content for manipulation indicators
        manipulation_indicators = self._analyze_manipulation_indicators(content)
        
        # Source credibility assessment
        source_credibility = self._assess_source_credibility(source_info)
        
        # Market context analysis
        context_anomalies = self._analyze_market_context(content, market_context)
        
        # Calculate misinformation probability
        misinformation_probability = self._calculate_misinformation_probability(
            manipulation_indicators, source_credibility, context_anomalies
        )
        
        # Identify likely manipulation type
        likely_manipulation_type = self._identify_manipulation_type(
            content, manipulation_indicators
        )
        
        # Assess potential impact
        impact_assessment = self._assess_misinformation_impact(
            content, market_context, misinformation_probability
        )
        
        result = {
            'detection_id': detection_id,
            'content_analyzed': content[:100] + "..." if len(content) > 100 else content,
            'misinformation_probability': misinformation_probability,
            'manipulation_indicators': manipulation_indicators,
            'source_credibility': source_credibility,
            'context_anomalies': context_anomalies,
            'likely_manipulation_type': likely_manipulation_type,
            'impact_assessment': impact_assessment,
            'recommended_actions': self._generate_response_recommendations(misinformation_probability),
            'detection_timestamp': datetime.now().isoformat()
        }
        
        if misinformation_probability > 0.7:
            self.misinformation_campaigns[detection_id] = result
            
        self._log_operation({
            'action': 'misinformation_detected',
            'detection_id': detection_id,
            'misinformation_probability': misinformation_probability,
            'likely_manipulation_type': likely_manipulation_type,
            'timestamp': datetime.now()
        })
        
        return result
    
    def simulate_economic_warfare_operation(self,
                                          target_id: str,
                                          warfare_strategy: EconomicWarfareStrategy,
                                          operation_scope: str,
                                          resource_allocation: Dict[str, float]) -> Dict[str, Any]:
        """
        Simulate economic warfare operation against target
        """
        if target_id not in self.economic_targets:
            raise ValueError(f"Economic target {target_id} not found")
            
        target = self.economic_targets[target_id]
        warfare_id = self._generate_warfare_id(warfare_strategy.value)
        
        # Calculate operation feasibility
        feasibility = self._calculate_warfare_feasibility(
            target, warfare_strategy, resource_allocation
        )
        
        # Simulate operation execution
        execution_results = self._simulate_warfare_execution(
            target, warfare_strategy, operation_scope, resource_allocation
        )
        
        # Calculate target impact
        economic_damage = self._calculate_economic_damage(
            target, warfare_strategy, execution_results
        )
        
        # Assess blowback risks
        blowback_assessment = self._assess_warfare_blowback(
            target, warfare_strategy, execution_results
        )
        
        # Calculate detection probability
        detection_probability = self._calculate_warfare_detection_risk(
            target, warfare_strategy, operation_scope
        )
        
        result = {
            'warfare_id': warfare_id,
            'target_id': target_id,
            'target_type': target.target_type,
            'warfare_strategy': warfare_strategy.value,
            'operation_scope': operation_scope,
            'feasibility_assessment': feasibility,
            'execution_results': execution_results,
            'economic_damage': economic_damage,
            'blowback_assessment': blowback_assessment,
            'detection_probability': detection_probability,
            'strategic_effectiveness': execution_results['overall_success'] * (1 - detection_probability),
            'simulation_timestamp': datetime.now().isoformat()
        }
        
        self._log_operation({
            'action': 'economic_warfare_simulated',
            'warfare_id': warfare_id,
            'target_id': target_id,
            'warfare_strategy': warfare_strategy.value,
            'economic_damage': economic_damage['total_damage'],
            'detection_probability': detection_probability,
            'timestamp': datetime.now()
        })
        
        return result
    
    def analyze_financial_vulnerability(self, profile_id: str) -> Dict[str, Any]:
        """
        Analyze financial and psychological vulnerabilities for targeting
        """
        if profile_id not in self.financial_profiles:
            raise ValueError(f"Financial profile {profile_id} not found")
            
        profile = self.financial_profiles[profile_id]
        
        # Behavioral vulnerability analysis
        behavioral_vulnerabilities = self._analyze_behavioral_vulnerabilities(profile)
        
        # Financial stress analysis
        financial_stress = self._calculate_financial_stress(profile)
        
        # Manipulation vector recommendations
        manipulation_vectors = self._identify_manipulation_vectors(profile)
        
        # Optimal timing analysis
        optimal_timing = self._analyze_optimal_timing(profile)
        
        # Risk assessment
        operation_risks = self._assess_targeting_risks(profile)
        
        result = {
            'profile_id': profile_id,
            'profile_name': profile.name,
            'overall_vulnerability': profile.misinformation_susceptibility,
            'behavioral_vulnerabilities': behavioral_vulnerabilities,
            'financial_stress_level': financial_stress,
            'manipulation_vectors': manipulation_vectors,
            'optimal_timing': optimal_timing,
            'operation_risks': operation_risks,
            'targeting_recommendations': self._generate_targeting_recommendations(profile),
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        self._log_operation({
            'action': 'vulnerability_analyzed',
            'profile_id': profile_id,
            'overall_vulnerability': profile.misinformation_susceptibility,
            'financial_stress': financial_stress,
            'timestamp': datetime.now()
        })
        
        return result
    
    def _initialize_bias_models(self) -> None:
        """Initialize behavioral finance bias models"""
        self.bias_models = {
            FinancialBias.LOSS_AVERSION: {
                'sensitivity': 2.25,  # Losses feel 2.25x worse than gains
                'triggers': ['market_decline', 'portfolio_loss', 'negative_news'],
                'behavior_impact': 0.8
            },
            FinancialBias.OVERCONFIDENCE: {
                'sensitivity': 1.5,
                'triggers': ['recent_gains', 'bull_market', 'success_stories'],
                'behavior_impact': 0.7
            },
            FinancialBias.HERDING: {
                'sensitivity': 1.0,
                'triggers': ['social_proof', 'crowd_behavior', 'fomo'],
                'behavior_impact': 0.9
            },
            FinancialBias.ANCHORING: {
                'sensitivity': 1.2,
                'triggers': ['first_price_seen', 'expert_prediction', 'historical_high'],
                'behavior_impact': 0.6
            }
        }
    
    def _initialize_manipulation_patterns(self) -> None:
        """Initialize market manipulation pattern recognition"""
        self.manipulation_patterns = {
            MarketManipulationType.PUMP_AND_DUMP: {
                'keywords': ['moon', 'rocket', 'buy now', 'limited time', 'insider info'],
                'sentiment_pattern': [0.9, 0.95, 1.0, 0.3, 0.1],  # High excitement then crash
                'volume_pattern': 'spike_then_drop',
                'detection_indicators': ['coordinated_posting', 'anonymous_sources', 'urgency_language']
            },
            MarketManipulationType.BEAR_RAID: {
                'keywords': ['crash', 'dump', 'worthless', 'scam', 'bubble'],
                'sentiment_pattern': [0.1, 0.05, 0.0, 0.2, 0.4],  # Fear then recovery
                'volume_pattern': 'panic_selling',
                'detection_indicators': ['short_interest_spike', 'coordinated_negative_news']
            },
            MarketManipulationType.MISINFORMATION_CAMPAIGN: {
                'keywords': ['exclusive', 'secret', 'insider', 'guaranteed', 'risk-free'],
                'sentiment_pattern': [0.8, 0.9, 0.7, 0.5, 0.3],  # Gradual decline
                'volume_pattern': 'artificial_activity',
                'detection_indicators': ['bot_activity', 'fake_sources', 'coordination']
            }
        }


if __name__ == "__main__":
    # Example usage will be in the extended file to stay within limits
    pass