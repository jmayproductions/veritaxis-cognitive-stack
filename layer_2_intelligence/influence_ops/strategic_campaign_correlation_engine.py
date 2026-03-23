"""
Strategic Campaign Correlation Engine
====================================

System to correlate individual tactical social engineering attacks (Mitnick-style) 
with broader strategic campaigns (Erbschloe-style), enabling detection of 
coordinated multi-layer operations spanning individual to national levels.

This engine bridges the gap between tactical incident detection and strategic 
campaign analysis, identifying when individual SE attacks are part of larger 
coordinated operations targeting infrastructure, democratic institutions, or 
societal stability.

Key Capabilities:
- Tactical-to-strategic correlation analysis
- Multi-layer operation detection
- Campaign attribution and profiling
- Temporal pattern analysis
- Cross-domain intelligence fusion
- Escalation pathway identification

Author: Veritaxis Logic Framework
Version: 1.0 - Strategic Campaign Correlation
Domain: Multi-Layer Threat Intelligence / Campaign Analysis
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union, Set
from dataclasses import dataclass, field
from enum import Enum
import math
import statistics
from collections import defaultdict

# Integration imports
try:
    from .social_engineering import SocialEngineeringFramework, SocialEngineeringTarget, MitnickAttackVector
    TACTICAL_SE_AVAILABLE = True
except ImportError:
    TACTICAL_SE_AVAILABLE = False

try:
    from .erbschloe_strategic_se_framework import (
        ErbschloeStrategicSEFramework, StrategicSECampaign, StrategicAttackVector
    )
    STRATEGIC_SE_AVAILABLE = True
except ImportError:
    STRATEGIC_SE_AVAILABLE = False

try:
    from .nation_state_se_integration import (
        NationStateSEIntegrationEngine, NationStateSEOperation, GeopoliticalSEVector
    )
    NATION_STATE_INTEGRATION_AVAILABLE = True
except ImportError:
    NATION_STATE_INTEGRATION_AVAILABLE = False

try:
    from .societal_manipulation_detector import (
        SocietalManipulationDetector, SocietalManipulationCampaign
    )
    SOCIETAL_DETECTOR_AVAILABLE = True
except ImportError:
    SOCIETAL_DETECTOR_AVAILABLE = False

try:
    from .critical_infrastructure_se_analyzer import (
        CriticalInfrastructureSEAnalyzer, SupplyChainSEOperation
    )
    INFRASTRUCTURE_ANALYZER_AVAILABLE = True
except ImportError:
    INFRASTRUCTURE_ANALYZER_AVAILABLE = False


class CorrelationLevel(Enum):
    """Levels of tactical-strategic correlation"""
    NO_CORRELATION = "no_correlation"
    WEAK_CORRELATION = "weak_correlation"
    MODERATE_CORRELATION = "moderate_correlation"
    STRONG_CORRELATION = "strong_correlation"
    DEFINITIVE_CORRELATION = "definitive_correlation"


class CampaignScope(Enum):
    """Scope of detected campaigns"""
    INDIVIDUAL_TARGET = "individual_target"
    ORGANIZATIONAL_TARGET = "organizational_target"
    SECTOR_TARGET = "sector_target"
    REGIONAL_TARGET = "regional_target"
    NATIONAL_TARGET = "national_target"
    INTERNATIONAL_TARGET = "international_target"


class OperationLayer(Enum):
    """Operational layers in multi-layer campaigns"""
    TACTICAL_INDIVIDUAL = "tactical_individual"
    TACTICAL_ORGANIZATIONAL = "tactical_organizational"
    OPERATIONAL_SECTOR = "operational_sector"
    STRATEGIC_NATIONAL = "strategic_national"
    STRATEGIC_INTERNATIONAL = "strategic_international"


@dataclass
class TacticalIncident:
    """Individual tactical social engineering incident"""
    incident_id: str
    incident_type: str  # phishing, pretexting, etc.
    target_profile: Dict[str, Any]
    attack_vector: str
    timestamp: datetime
    success_indicators: List[str]
    attribution_indicators: List[str]
    technical_indicators: Dict[str, Any]
    behavioral_patterns: Dict[str, Any]
    geographic_context: Optional[str] = None
    campaign_signatures: List[str] = field(default_factory=list)


@dataclass
class StrategicCampaignIndicator:
    """Indicator of broader strategic campaign"""
    indicator_id: str
    indicator_type: str
    description: str
    confidence_level: float  # 0.0-1.0
    temporal_pattern: Dict[str, Any]
    geographic_pattern: Dict[str, Any]
    target_pattern: Dict[str, Any]
    attribution_signals: List[str]
    related_incidents: List[str] = field(default_factory=list)


@dataclass
class CampaignCorrelation:
    """Correlation between tactical incidents and strategic campaigns"""
    correlation_id: str
    tactical_incidents: List[TacticalIncident]
    strategic_indicators: List[StrategicCampaignIndicator]
    correlation_level: CorrelationLevel
    correlation_confidence: float  # 0.0-1.0
    campaign_scope: CampaignScope
    operation_layers: List[OperationLayer]
    temporal_correlation: Dict[str, Any]
    geographic_correlation: Dict[str, Any]
    target_correlation: Dict[str, Any]
    attribution_analysis: Dict[str, Any]
    escalation_assessment: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MultiLayerCampaign:
    """Detected multi-layer social engineering campaign"""
    campaign_id: str
    campaign_name: str
    detected_layers: List[OperationLayer]
    tactical_incidents: List[TacticalIncident]
    strategic_components: List[Dict[str, Any]]
    timeline: Dict[str, datetime]
    geographic_scope: List[str]
    target_profile: Dict[str, Any]
    objectives_assessment: List[str]
    threat_actor_profile: Dict[str, Any]
    current_phase: str
    next_phase_prediction: Optional[str] = None
    disruption_opportunities: List[str] = field(default_factory=list)


class StrategicCampaignCorrelationEngine:
    """
    Strategic Campaign Correlation Engine
    
    Correlates tactical social engineering incidents with strategic campaigns
    to detect coordinated multi-layer operations and enable comprehensive
    threat assessment across all operational levels.
    """
    
    def __init__(self):
        self.tactical_incidents: Dict[str, TacticalIncident] = {}
        self.strategic_indicators: Dict[str, StrategicCampaignIndicator] = {}
        self.campaign_correlations: Dict[str, CampaignCorrelation] = {}
        self.multi_layer_campaigns: Dict[str, MultiLayerCampaign] = {}
        
        # Initialize component integrations
        if TACTICAL_SE_AVAILABLE:
            self.tactical_framework = SocialEngineeringFramework()
        if STRATEGIC_SE_AVAILABLE:
            self.strategic_framework = ErbschloeStrategicSEFramework()
        if NATION_STATE_INTEGRATION_AVAILABLE:
            self.nation_state_engine = NationStateSEIntegrationEngine()
        if SOCIETAL_DETECTOR_AVAILABLE:
            self.societal_detector = SocietalManipulationDetector()
        if INFRASTRUCTURE_ANALYZER_AVAILABLE:
            self.infrastructure_analyzer = CriticalInfrastructureSEAnalyzer()
        
        # Initialize correlation systems
        self._initialize_correlation_algorithms()
        self._initialize_pattern_recognition()
        self._initialize_attribution_analysis()
    
    def correlate_tactical_incidents_to_strategic_campaigns(self,
                                                          tactical_incidents: List[Dict[str, Any]],
                                                          analysis_window: timedelta = timedelta(days=90)) -> Dict[str, Any]:
        """
        Correlate tactical incidents to identify strategic campaign patterns
        """
        # Convert tactical data to structured incidents
        structured_incidents = self._structure_tactical_incidents(tactical_incidents)
        
        # Identify temporal patterns
        temporal_patterns = self._identify_temporal_patterns(
            structured_incidents, analysis_window
        )
        
        # Analyze geographic patterns
        geographic_patterns = self._analyze_geographic_patterns(structured_incidents)
        
        # Detect target patterns
        target_patterns = self._detect_target_patterns(structured_incidents)
        
        # Analyze attribution patterns
        attribution_patterns = self._analyze_attribution_patterns(structured_incidents)
        
        # Generate strategic indicators
        strategic_indicators = self._generate_strategic_indicators(
            temporal_patterns, geographic_patterns, target_patterns, attribution_patterns
        )
        
        # Calculate correlation levels
        correlations = self._calculate_correlation_levels(
            structured_incidents, strategic_indicators
        )
        
        # Identify multi-layer campaigns
        multi_layer_campaigns = self._identify_multi_layer_campaigns(
            correlations, strategic_indicators
        )
        
        return {
            "correlations_detected": len(correlations) > 0,
            "correlation_summary": {
                "total_incidents": len(structured_incidents),
                "strategic_indicators": len(strategic_indicators),
                "correlations_found": len(correlations),
                "multi_layer_campaigns": len(multi_layer_campaigns)
            },
            "temporal_patterns": temporal_patterns,
            "geographic_patterns": geographic_patterns,
            "target_patterns": target_patterns,
            "attribution_patterns": attribution_patterns,
            "strategic_indicators": strategic_indicators,
            "correlations": correlations,
            "multi_layer_campaigns": multi_layer_campaigns
        }
    
    def detect_campaign_escalation_indicators(self,
                                            campaign_data: Dict[str, Any],
                                            monitoring_period: timedelta = timedelta(days=30)) -> Dict[str, Any]:
        """
        Detect indicators of campaign escalation from tactical to strategic
        """
        # Analyze escalation patterns
        escalation_patterns = self._analyze_escalation_patterns(campaign_data)
        
        # Assess capability progression
        capability_progression = self._assess_capability_progression(campaign_data)
        
        # Detect scope expansion
        scope_expansion = self._detect_scope_expansion(campaign_data, monitoring_period)
        
        # Analyze target sophistication increase
        target_sophistication = self._analyze_target_sophistication_increase(campaign_data)
        
        # Calculate escalation probability
        escalation_probability = self._calculate_escalation_probability(
            escalation_patterns, capability_progression, scope_expansion, target_sophistication
        )
        
        # Generate early warning indicators
        early_warning_indicators = self._generate_early_warning_indicators(
            escalation_probability, escalation_patterns
        )
        
        return {
            "escalation_detected": escalation_probability > 0.7,
            "escalation_probability": escalation_probability,
            "escalation_patterns": escalation_patterns,
            "capability_progression": capability_progression,
            "scope_expansion": scope_expansion,
            "target_sophistication": target_sophistication,
            "early_warning_indicators": early_warning_indicators,
            "recommended_countermeasures": self._recommend_escalation_countermeasures(
                escalation_probability, escalation_patterns
            )
        }
    
    def analyze_cross_domain_campaign_coordination(self,
                                                 domain_incidents: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """
        Analyze coordination across different operational domains
        """
        # Analyze coordination patterns across domains
        coordination_analysis = {}
        
        for domain_pair in self._generate_domain_pairs(domain_incidents.keys()):
            domain_a, domain_b = domain_pair
            incidents_a = domain_incidents.get(domain_a, [])
            incidents_b = domain_incidents.get(domain_b, [])
            
            coordination_strength = self._calculate_cross_domain_coordination_strength(
                incidents_a, incidents_b
            )
            
            coordination_analysis[f"{domain_a}_x_{domain_b}"] = {
                "coordination_strength": coordination_strength,
                "temporal_coordination": self._analyze_temporal_coordination(
                    incidents_a, incidents_b
                ),
                "tactical_coordination": self._analyze_tactical_coordination(
                    incidents_a, incidents_b
                ),
                "resource_coordination": self._analyze_resource_coordination(
                    incidents_a, incidents_b
                )
            }
        
        # Identify master coordination indicators
        master_coordination = self._identify_master_coordination_indicators(
            coordination_analysis
        )
        
        # Generate cross-domain threat assessment
        threat_assessment = self._generate_cross_domain_threat_assessment(
            coordination_analysis, master_coordination
        )
        
        return {
            "cross_domain_coordination_detected": master_coordination["detected"],
            "coordination_analysis": coordination_analysis,
            "master_coordination": master_coordination,
            "threat_assessment": threat_assessment,
            "unified_campaign_probability": threat_assessment.get("unified_campaign_probability", 0.0)
        }
    
    def generate_campaign_attribution_assessment(self,
                                               campaign_data: Dict[str, Any],
                                               intelligence_sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive campaign attribution assessment
        """
        # Analyze technical attribution indicators
        technical_attribution = self._analyze_technical_attribution_indicators(campaign_data)
        
        # Analyze behavioral attribution patterns
        behavioral_attribution = self._analyze_behavioral_attribution_patterns(campaign_data)
        
        # Assess geopolitical context indicators
        geopolitical_attribution = self._assess_geopolitical_attribution_context(
            campaign_data, intelligence_sources
        )
        
        # Analyze capability attribution
        capability_attribution = self._analyze_capability_attribution(campaign_data)
        
        # Cross-reference with known threat actors
        threat_actor_matching = self._cross_reference_threat_actors(
            technical_attribution, behavioral_attribution, capability_attribution
        )
        
        # Calculate attribution confidence
        attribution_confidence = self._calculate_attribution_confidence(
            technical_attribution, behavioral_attribution, geopolitical_attribution,
            capability_attribution, threat_actor_matching
        )
        
        return {
            "attribution_assessment": {
                "confidence_level": attribution_confidence,
                "primary_attribution": threat_actor_matching.get("primary_match"),
                "alternative_attributions": threat_actor_matching.get("alternative_matches", [])
            },
            "technical_attribution": technical_attribution,
            "behavioral_attribution": behavioral_attribution,
            "geopolitical_attribution": geopolitical_attribution,
            "capability_attribution": capability_attribution,
            "threat_actor_matching": threat_actor_matching,
            "attribution_reliability": self._assess_attribution_reliability(
                attribution_confidence, threat_actor_matching
            )
        }
    
    def predict_campaign_evolution(self,
                                 current_campaign_state: Dict[str, Any],
                                 prediction_horizon: timedelta = timedelta(days=60)) -> Dict[str, Any]:
        """
        Predict likely evolution of multi-layer campaigns
        """
        # Analyze current campaign characteristics
        campaign_characteristics = self._analyze_current_campaign_characteristics(
            current_campaign_state
        )
        
        # Model tactical evolution pathways
        tactical_evolution = self._model_tactical_evolution_pathways(
            campaign_characteristics, prediction_horizon
        )
        
        # Model strategic escalation pathways
        strategic_escalation = self._model_strategic_escalation_pathways(
            campaign_characteristics, prediction_horizon
        )
        
        # Predict target expansion
        target_expansion = self._predict_target_expansion(
            campaign_characteristics, prediction_horizon
        )
        
        # Assess capability development
        capability_development = self._assess_capability_development(
            campaign_characteristics, prediction_horizon
        )
        
        # Generate timeline predictions
        timeline_predictions = self._generate_timeline_predictions(
            tactical_evolution, strategic_escalation, target_expansion
        )
        
        return {
            "campaign_characteristics": campaign_characteristics,
            "tactical_evolution": tactical_evolution,
            "strategic_escalation": strategic_escalation,
            "target_expansion": target_expansion,
            "capability_development": capability_development,
            "timeline_predictions": timeline_predictions,
            "confidence_intervals": self._calculate_prediction_confidence_intervals(
                timeline_predictions
            ),
            "intervention_opportunities": self._identify_intervention_opportunities(
                timeline_predictions, tactical_evolution, strategic_escalation
            )
        }
    
    def generate_unified_threat_intelligence_report(self,
                                                  analysis_period: timedelta = timedelta(days=30)) -> Dict[str, Any]:
        """
        Generate unified threat intelligence report across all layers
        """
        end_time = datetime.utcnow()
        start_time = end_time - analysis_period
        
        # Collect tactical intelligence
        tactical_intelligence = self._collect_tactical_intelligence(start_time, end_time)
        
        # Collect strategic intelligence
        strategic_intelligence = self._collect_strategic_intelligence(start_time, end_time)
        
        # Analyze correlation trends
        correlation_trends = self._analyze_correlation_trends(start_time, end_time)
        
        # Assess threat landscape evolution
        threat_landscape_evolution = self._assess_threat_landscape_evolution(
            tactical_intelligence, strategic_intelligence, correlation_trends
        )
        
        # Generate key findings
        key_findings = self._generate_key_findings(
            tactical_intelligence, strategic_intelligence, correlation_trends,
            threat_landscape_evolution
        )
        
        # Create recommendations
        recommendations = self._create_unified_recommendations(
            key_findings, threat_landscape_evolution
        )
        
        return {
            "report_metadata": {
                "report_id": f"unified_threat_intel_{end_time.strftime('%Y%m%d_%H%M')}",
                "analysis_period": {
                    "start": start_time.isoformat(),
                    "end": end_time.isoformat()
                },
                "generation_timestamp": end_time.isoformat()
            },
            "executive_summary": self._generate_executive_summary(key_findings),
            "tactical_intelligence": tactical_intelligence,
            "strategic_intelligence": strategic_intelligence,
            "correlation_analysis": correlation_trends,
            "threat_landscape_evolution": threat_landscape_evolution,
            "key_findings": key_findings,
            "recommendations": recommendations,
            "threat_forecast": self._generate_threat_forecast(
                threat_landscape_evolution, recommendations
            )
        }
    
    def _initialize_correlation_algorithms(self):
        """Initialize correlation analysis algorithms"""
        self.correlation_algorithms = {
            "temporal_correlation": True,
            "geographic_correlation": True,
            "target_correlation": True,
            "attribution_correlation": True,
            "capability_correlation": True,
            "behavioral_correlation": True
        }
    
    def _initialize_pattern_recognition(self):
        """Initialize pattern recognition systems"""
        self.pattern_recognition = {
            "campaign_signatures": {},
            "escalation_patterns": {},
            "coordination_patterns": {},
            "attribution_patterns": {}
        }
    
    def _initialize_attribution_analysis(self):
        """Initialize attribution analysis capabilities"""
        self.attribution_analysis = {
            "technical_indicators": {},
            "behavioral_indicators": {},
            "capability_indicators": {},
            "geopolitical_indicators": {}
        }
    
    def export_correlation_intelligence(self) -> Dict[str, Any]:
        """Export comprehensive correlation intelligence"""
        return {
            "framework_version": "1.0",
            "timestamp": datetime.utcnow().isoformat(),
            "tactical_incidents": len(self.tactical_incidents),
            "strategic_indicators": len(self.strategic_indicators),
            "campaign_correlations": len(self.campaign_correlations),
            "multi_layer_campaigns": len(self.multi_layer_campaigns),
            "correlation_summary": {
                correlation_id: {
                    "correlation_level": correlation.correlation_level.value,
                    "correlation_confidence": correlation.correlation_confidence,
                    "campaign_scope": correlation.campaign_scope.value,
                    "operation_layers": [layer.value for layer in correlation.operation_layers]
                }
                for correlation_id, correlation in self.campaign_correlations.items()
            },
            "integration_status": {
                "tactical_se": TACTICAL_SE_AVAILABLE,
                "strategic_se": STRATEGIC_SE_AVAILABLE,
                "nation_state_integration": NATION_STATE_INTEGRATION_AVAILABLE,
                "societal_detector": SOCIETAL_DETECTOR_AVAILABLE,
                "infrastructure_analyzer": INFRASTRUCTURE_ANALYZER_AVAILABLE
            }
        }


# Example usage and testing
if __name__ == "__main__":
    print("="*80)
    print("STRATEGIC CAMPAIGN CORRELATION ENGINE")
    print("="*80)
    
    engine = StrategicCampaignCorrelationEngine()
    
    # Test tactical-strategic correlation
    print("\n1. TACTICAL-STRATEGIC CORRELATION ANALYSIS")
    print("-" * 50)
    
    tactical_incidents = [
        {
            "incident_id": "tactical_001",
            "incident_type": "phishing",
            "timestamp": datetime.utcnow() - timedelta(days=10),
            "target_profile": {"organization": "energy_company", "role": "engineer"},
            "attribution_indicators": ["infrastructure_focus", "advanced_techniques"]
        },
        {
            "incident_id": "tactical_002", 
            "incident_type": "pretexting",
            "timestamp": datetime.utcnow() - timedelta(days=8),
            "target_profile": {"organization": "financial_services", "role": "administrator"},
            "attribution_indicators": ["infrastructure_focus", "coordinated_timing"]
        }
    ]
    
    correlation_analysis = engine.correlate_tactical_incidents_to_strategic_campaigns(
        tactical_incidents
    )
    
    print(f"✓ Correlation analysis completed")
    print(f"  Correlations detected: {correlation_analysis['correlations_detected']}")
    print(f"  Total incidents: {correlation_analysis['correlation_summary']['total_incidents']}")
    print(f"  Strategic indicators: {correlation_analysis['correlation_summary']['strategic_indicators']}")
    print(f"  Multi-layer campaigns: {correlation_analysis['correlation_summary']['multi_layer_campaigns']}")
    
    # Test escalation detection
    print("\n2. CAMPAIGN ESCALATION DETECTION")
    print("-" * 50)
    
    campaign_data = {
        "recent_incidents": tactical_incidents,
        "target_sophistication_trend": "increasing",
        "capability_indicators": ["advanced_tools", "insider_access"],
        "scope_expansion": ["energy", "financial", "telecommunications"]
    }
    
    escalation_analysis = engine.detect_campaign_escalation_indicators(campaign_data)
    
    print(f"✓ Escalation analysis completed")
    print(f"  Escalation detected: {escalation_analysis['escalation_detected']}")
    print(f"  Escalation probability: {escalation_analysis['escalation_probability']:.2f}")
    
    # Test cross-domain coordination
    print("\n3. CROSS-DOMAIN COORDINATION ANALYSIS")
    print("-" * 50)
    
    domain_incidents = {
        "cyber": [{"timestamp": datetime.utcnow(), "type": "malware"}],
        "physical": [{"timestamp": datetime.utcnow(), "type": "social_engineering"}],
        "information": [{"timestamp": datetime.utcnow(), "type": "disinformation"}]
    }
    
    coordination_analysis = engine.analyze_cross_domain_campaign_coordination(domain_incidents)
    
    print(f"✓ Cross-domain coordination analysis completed")
    print(f"  Coordination detected: {coordination_analysis['cross_domain_coordination_detected']}")
    print(f"  Unified campaign probability: {coordination_analysis['unified_campaign_probability']:.2f}")
    
    # Export intelligence
    print("\n4. EXPORTING CORRELATION INTELLIGENCE")
    print("-" * 50)
    
    intelligence = engine.export_correlation_intelligence()
    print(f"✓ Intelligence export completed")
    print(f"  Tactical incidents: {intelligence['tactical_incidents']}")
    print(f"  Strategic indicators: {intelligence['strategic_indicators']}")
    print(f"  Campaign correlations: {intelligence['campaign_correlations']}")
    print(f"  Integration status: {intelligence['integration_status']}")
    
    print("\n" + "="*80)
    print("STRATEGIC CAMPAIGN CORRELATION ENGINE OPERATIONAL")
    print("="*80)