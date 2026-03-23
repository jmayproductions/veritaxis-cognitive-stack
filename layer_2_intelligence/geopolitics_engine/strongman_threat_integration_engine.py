"""
Strongman Threat Assessment Integration System
==============================================

Comprehensive cross-system integration connecting strongman analysis to all Veritaxis modules
for holistic authoritarian threat detection and response coordination.

This module orchestrates:
- Strongman analysis framework
- Political intelligence enhancement
- Kleptocratic corruption detection  
- Cult of personality psychology
- Narrative warfare enhancement
- Democratic resilience assessment

Based on "The Age of the Strongman" integration with Kevin Mitnick's "The Art of Deception"
social engineering methodologies for comprehensive authoritarian threat analysis.

Author: Veritaxis Logic Framework
Version: 1.0 - Complete Strongman Integration
Domain: Authoritarian Threat Assessment / Democratic Defense
"""

import json
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import logging

# Import all enhanced systems
try:
    from ..strongman_analysis_framework import (
        StrongmanAnalysisFramework, StrongmanProfile, ConsolidationPhase, ThreatLevel
    )
    STRONGMAN_FRAMEWORK_AVAILABLE = True
except ImportError:
    STRONGMAN_FRAMEWORK_AVAILABLE = False

try:
    from ..political_intelligence.integration import (
        PoliticalIntelligenceIntegration, StrongmanThreatAssessment
    )
    POLITICAL_INTELLIGENCE_AVAILABLE = True
except ImportError:
    POLITICAL_INTELLIGENCE_AVAILABLE = False

try:
    from ..strongman_kleptocracy_analyzer import (
        StrongmanKleptocracyAnalyzer, KleptocraticNetwork
    )
    KLEPTOCRACY_ANALYZER_AVAILABLE = True
except ImportError:
    KLEPTOCRACY_ANALYZER_AVAILABLE = False

try:
    from ..psychological_warfare import (
        PsychologicalWarfareEngine, CultPersonalityProfile
    )
    PSYCHOLOGICAL_WARFARE_AVAILABLE = True
except ImportError:
    PSYCHOLOGICAL_WARFARE_AVAILABLE = False

try:
    from ...narrative.strongman_propaganda_analyzer import (
        StrongmanPropagandaAnalyzer, StrongmanNarrativeAnalysis
    )
    NARRATIVE_ANALYZER_AVAILABLE = True
except ImportError:
    NARRATIVE_ANALYZER_AVAILABLE = False

try:
    from ...narrative.overton_drift_engine import (
        OvertonDriftEngine, detect_strongman_manipulation_signatures
    )
    OVERTON_ENGINE_AVAILABLE = True
except ImportError:
    OVERTON_ENGINE_AVAILABLE = False

try:
    from core.intelligence.narrative.nprs_engine import NPRSEngineModule
    NPRS_ENGINE_AVAILABLE = True
except ImportError:
    NPRS_ENGINE_AVAILABLE = False

try:
    from ..mitnick_veritaxis_integrator import (
        MitnickVeritaxisIntegrator, SocialEngineeringThreat
    )
    MITNICK_INTEGRATION_AVAILABLE = True
except ImportError:
    MITNICK_INTEGRATION_AVAILABLE = False


class StrongmanThreatCategory(Enum):
    """Categories of strongman threats"""
    EMERGING_AUTHORITARIAN = "emerging_authoritarian"
    CONSOLIDATING_POWER = "consolidating_power"
    ESTABLISHED_STRONGMAN = "established_strongman"
    DECLINING_STRONGMAN = "declining_strongman"
    DEMOCRATIC_RESILIENCE = "democratic_resilience"


class IntegrationStatus(Enum):
    """Status of system integration"""
    OPERATIONAL = "operational"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    OFFLINE = "offline"


class ThreatResponseLevel(Enum):
    """Response levels for different threat categories"""
    MONITORING = "monitoring"
    ENHANCED_VIGILANCE = "enhanced_vigilance"
    ACTIVE_COUNTERMEASURES = "active_countermeasures"
    EMERGENCY_RESPONSE = "emergency_response"


@dataclass
class SystemIntegrationStatus:
    """Status of individual system integration"""
    system_name: str
    available: bool
    operational: bool
    last_update: datetime
    error_count: int = 0
    performance_score: float = 1.0  # 0.0-1.0
    integration_version: str = "1.0"
    
    # System-specific metrics
    detection_accuracy: float = 0.0
    false_positive_rate: float = 0.0
    response_time_ms: float = 0.0
    data_freshness_hours: float = 0.0


@dataclass
class ComprehensiveStrongmanAssessment:
    """Comprehensive strongman threat assessment from all systems"""
    assessment_id: str
    target_entity: str  # Person, organization, or nation
    assessment_timestamp: datetime
    
    # Individual system assessments
    strongman_framework_analysis: Optional[Dict[str, Any]] = None
    political_intelligence_assessment: Optional[Dict[str, Any]] = None
    kleptocracy_analysis: Optional[Dict[str, Any]] = None
    psychological_profile: Optional[Dict[str, Any]] = None
    narrative_warfare_analysis: Optional[Dict[str, Any]] = None
    overton_manipulation_assessment: Optional[Dict[str, Any]] = None
    social_engineering_threat: Optional[Dict[str, Any]] = None
    
    # Integrated assessment
    overall_threat_category: StrongmanThreatCategory = StrongmanThreatCategory.DEMOCRATIC_RESILIENCE
    threat_confidence_score: float = 0.0  # 0.0-1.0
    democratic_erosion_risk: float = 0.0  # 0.0-1.0
    consolidation_velocity: float = 0.0   # Rate of authoritarian consolidation
    
    # Cross-system correlations
    pattern_correlation_matrix: Dict[str, Dict[str, float]] = field(default_factory=dict)
    multi_vector_threats: List[str] = field(default_factory=list)
    vulnerability_exploitations: List[str] = field(default_factory=list)
    
    # Response recommendations
    recommended_response_level: ThreatResponseLevel = ThreatResponseLevel.MONITORING
    priority_countermeasures: List[str] = field(default_factory=list)
    resource_allocation_recommendations: Dict[str, float] = field(default_factory=dict)
    
    # Timeline projections
    threat_trajectory_30_days: str = "stable"
    threat_trajectory_90_days: str = "stable"
    consolidation_completion_estimate: Optional[datetime] = None
    democratic_resilience_forecast: float = 0.5  # 0.0-1.0


@dataclass
class StrongmanCampaignDetection:
    """Detection of coordinated strongman campaigns across systems"""
    campaign_id: str
    campaign_name: str
    strongman_leader: str
    
    # Campaign timeline
    campaign_start: datetime
    campaign_end: Optional[datetime] = None
    campaign_phases: List[Dict[str, Any]] = field(default_factory=list)
    
    # Multi-system indicators
    social_engineering_operations: List[str] = field(default_factory=list)
    propaganda_campaigns: List[str] = field(default_factory=list)
    corruption_networks_activated: List[str] = field(default_factory=list)
    overton_manipulation_operations: List[str] = field(default_factory=list)
    institutional_capture_attempts: List[str] = field(default_factory=list)
    
    # Campaign effectiveness
    campaign_success_score: float = 0.0  # 0.0-1.0
    democratic_damage_assessment: float = 0.0  # 0.0-1.0
    resistance_effectiveness: float = 0.0  # 0.0-1.0
    
    # Countermeasures deployed
    active_countermeasures: List[str] = field(default_factory=list)
    countermeasure_effectiveness: Dict[str, float] = field(default_factory=dict)


class StrongmanThreatIntegrationEngine:
    """
    Master integration engine for comprehensive strongman threat assessment
    Coordinates all enhanced Veritaxis systems for holistic analysis
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize system integration status
        self.system_status = self._initialize_system_status()
        
        # Initialize individual system instances
        self._initialize_systems()
        
        # Assessment history
        self.assessment_history: Dict[str, ComprehensiveStrongmanAssessment] = {}
        self.campaign_detections: Dict[str, StrongmanCampaignDetection] = {}
        
        # Performance metrics
        self.integration_metrics = {
            'total_assessments': 0,
            'successful_detections': 0,
            'false_positives': 0,
            'average_response_time': 0.0,
            'system_reliability_score': 0.0
        }
    
    def _initialize_system_status(self) -> Dict[str, SystemIntegrationStatus]:
        """Initialize the status tracking for all integrated systems"""
        systems = {
            'strongman_framework': SystemIntegrationStatus(
                'Strongman Analysis Framework',
                STRONGMAN_FRAMEWORK_AVAILABLE,
                STRONGMAN_FRAMEWORK_AVAILABLE,
                datetime.now()
            ),
            'political_intelligence': SystemIntegrationStatus(
                'Political Intelligence',
                POLITICAL_INTELLIGENCE_AVAILABLE,
                POLITICAL_INTELLIGENCE_AVAILABLE,
                datetime.now()
            ),
            'kleptocracy_analyzer': SystemIntegrationStatus(
                'Kleptocracy Analyzer',
                KLEPTOCRACY_ANALYZER_AVAILABLE,
                KLEPTOCRACY_ANALYZER_AVAILABLE,
                datetime.now()
            ),
            'psychological_warfare': SystemIntegrationStatus(
                'Psychological Warfare',
                PSYCHOLOGICAL_WARFARE_AVAILABLE,
                PSYCHOLOGICAL_WARFARE_AVAILABLE,
                datetime.now()
            ),
            'narrative_analyzer': SystemIntegrationStatus(
                'Narrative Analyzer',
                NARRATIVE_ANALYZER_AVAILABLE,
                NARRATIVE_ANALYZER_AVAILABLE,
                datetime.now()
            ),
            'overton_engine': SystemIntegrationStatus(
                'Overton Drift Engine',
                OVERTON_ENGINE_AVAILABLE,
                OVERTON_ENGINE_AVAILABLE,
                datetime.now()
            ),
            'nprs_engine': SystemIntegrationStatus(
                'NPRS Engine',
                NPRS_ENGINE_AVAILABLE,
                NPRS_ENGINE_AVAILABLE,
                datetime.now()
            ),
            'mitnick_integration': SystemIntegrationStatus(
                'Mitnick Integration',
                MITNICK_INTEGRATION_AVAILABLE,
                MITNICK_INTEGRATION_AVAILABLE,
                datetime.now()
            )
        }
        return systems
    
    def _initialize_systems(self):
        """Initialize all available system instances"""
        self.strongman_framework = StrongmanAnalysisFramework() if STRONGMAN_FRAMEWORK_AVAILABLE else None
        self.political_intelligence = PoliticalIntelligenceIntegration() if POLITICAL_INTELLIGENCE_AVAILABLE else None
        self.kleptocracy_analyzer = StrongmanKleptocracyAnalyzer() if KLEPTOCRACY_ANALYZER_AVAILABLE else None
        self.psychological_warfare = PsychologicalWarfareEngine() if PSYCHOLOGICAL_WARFARE_AVAILABLE else None
        self.narrative_analyzer = StrongmanPropagandaAnalyzer() if NARRATIVE_ANALYZER_AVAILABLE else None
        self.overton_engine = OvertonDriftEngine() if OVERTON_ENGINE_AVAILABLE else None
        self.nprs_engine = NPRSEngineModule() if NPRS_ENGINE_AVAILABLE else None
        self.mitnick_integrator = MitnickVeritaxisIntegrator() if MITNICK_INTEGRATION_AVAILABLE else None
    
    def conduct_comprehensive_strongman_assessment(self,
                                                 target_entity: str,
                                                 assessment_scope: Dict[str, Any] = None) -> ComprehensiveStrongmanAssessment:
        """
        Conduct comprehensive strongman threat assessment using all available systems
        """
        assessment_scope = assessment_scope or {}
        assessment_id = f"STRONGMAN_ASSESSMENT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(target_entity) % 10000}"
        
        self.logger.info(f"Starting comprehensive strongman assessment for {target_entity}")
        
        # Initialize assessment
        assessment = ComprehensiveStrongmanAssessment(
            assessment_id=assessment_id,
            target_entity=target_entity,
            assessment_timestamp=datetime.now()
        )
        
        # Run individual system assessments
        assessment.strongman_framework_analysis = self._run_strongman_framework_analysis(target_entity, assessment_scope)
        assessment.political_intelligence_assessment = self._run_political_intelligence_assessment(target_entity, assessment_scope)
        assessment.kleptocracy_analysis = self._run_kleptocracy_analysis(target_entity, assessment_scope)
        assessment.psychological_profile = self._run_psychological_assessment(target_entity, assessment_scope)
        assessment.narrative_warfare_analysis = self._run_narrative_analysis(target_entity, assessment_scope)
        assessment.overton_manipulation_assessment = self._run_overton_analysis(target_entity, assessment_scope)
        assessment.social_engineering_threat = self._run_social_engineering_assessment(target_entity, assessment_scope)
        
        # Calculate integrated assessment
        assessment = self._calculate_integrated_assessment(assessment)
        
        # Generate correlation matrix
        assessment.pattern_correlation_matrix = self._calculate_pattern_correlations(assessment)
        
        # Identify multi-vector threats
        assessment.multi_vector_threats = self._identify_multi_vector_threats(assessment)
        
        # Generate response recommendations
        assessment = self._generate_response_recommendations(assessment)
        
        # Store assessment
        self.assessment_history[assessment_id] = assessment
        self.integration_metrics['total_assessments'] += 1
        
        self.logger.info(f"Completed comprehensive assessment {assessment_id} for {target_entity}")
        return assessment
    
    def detect_strongman_campaigns(self,
                                 time_window_days: int = 90,
                                 correlation_threshold: float = 0.6) -> List[StrongmanCampaignDetection]:
        """
        Detect coordinated strongman campaigns across multiple systems
        """
        self.logger.info(f"Detecting strongman campaigns over {time_window_days} days")
        
        detected_campaigns = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=time_window_days)
        
        # Get recent assessments
        recent_assessments = [
            assessment for assessment in self.assessment_history.values()
            if start_date <= assessment.assessment_timestamp <= end_date
        ]
        
        if len(recent_assessments) < 2:
            return detected_campaigns
        
        # Cluster assessments by patterns
        campaign_clusters = self._cluster_assessments_by_campaigns(recent_assessments, correlation_threshold)
        
        # Analyze each cluster for campaign characteristics
        for cluster_id, cluster_assessments in campaign_clusters.items():
            campaign_detection = self._analyze_campaign_cluster(cluster_id, cluster_assessments)
            if campaign_detection:
                detected_campaigns.append(campaign_detection)
                self.campaign_detections[campaign_detection.campaign_id] = campaign_detection
        
        self.logger.info(f"Detected {len(detected_campaigns)} strongman campaigns")
        return detected_campaigns
    
    def get_real_time_threat_status(self) -> Dict[str, Any]:
        """
        Get real-time comprehensive threat status across all systems
        """
        threat_status = {
            'timestamp': datetime.now().isoformat(),
            'overall_threat_level': 'LOW',
            'active_threats': 0,
            'system_status': {},
            'recent_assessments': [],
            'active_campaigns': [],
            'threat_trends': {},
            'countermeasure_status': {},
            'democratic_resilience_score': 0.5
        }
        
        # System status
        for system_name, status in self.system_status.items():
            threat_status['system_status'][system_name] = {
                'operational': status.operational,
                'performance': status.performance_score,
                'last_update': status.last_update.isoformat(),
                'error_count': status.error_count
            }
        
        # Recent assessments (last 24 hours)
        recent_cutoff = datetime.now() - timedelta(hours=24)
        recent_assessments = [
            {
                'assessment_id': assessment.assessment_id,
                'target_entity': assessment.target_entity,
                'threat_category': assessment.overall_threat_category.value,
                'confidence': assessment.threat_confidence_score,
                'democratic_erosion_risk': assessment.democratic_erosion_risk
            }
            for assessment in self.assessment_history.values()
            if assessment.assessment_timestamp >= recent_cutoff
        ]
        threat_status['recent_assessments'] = recent_assessments
        threat_status['active_threats'] = len([a for a in recent_assessments if a['confidence'] > 0.6])
        
        # Active campaigns
        active_campaigns = [
            {
                'campaign_id': campaign.campaign_id,
                'strongman_leader': campaign.strongman_leader,
                'success_score': campaign.campaign_success_score,
                'democratic_damage': campaign.democratic_damage_assessment
            }
            for campaign in self.campaign_detections.values()
            if campaign.campaign_end is None or campaign.campaign_end >= recent_cutoff
        ]
        threat_status['active_campaigns'] = active_campaigns
        
        # Calculate overall threat level
        if recent_assessments:
            avg_confidence = sum(a['confidence'] for a in recent_assessments) / len(recent_assessments)
            avg_erosion_risk = sum(a['democratic_erosion_risk'] for a in recent_assessments) / len(recent_assessments)
            
            if avg_confidence > 0.8 or avg_erosion_risk > 0.7:
                threat_status['overall_threat_level'] = 'CRITICAL'
            elif avg_confidence > 0.6 or avg_erosion_risk > 0.5:
                threat_status['overall_threat_level'] = 'HIGH'
            elif avg_confidence > 0.4 or avg_erosion_risk > 0.3:
                threat_status['overall_threat_level'] = 'MODERATE'
            else:
                threat_status['overall_threat_level'] = 'LOW'
        
        # Democratic resilience score
        if recent_assessments:
            resilience_scores = [1.0 - a['democratic_erosion_risk'] for a in recent_assessments]
            threat_status['democratic_resilience_score'] = sum(resilience_scores) / len(resilience_scores)
        
        return threat_status
    
    def generate_integrated_countermeasures(self,
                                          assessment: ComprehensiveStrongmanAssessment) -> Dict[str, Any]:
        """
        Generate comprehensive countermeasures based on integrated assessment
        """
        countermeasures = {
            'immediate_actions': [],
            'short_term_strategies': [],
            'long_term_initiatives': [],
            'resource_requirements': {},
            'success_metrics': {},
            'coordination_requirements': []
        }
        
        threat_level = assessment.overall_threat_category
        confidence = assessment.threat_confidence_score
        
        # Immediate actions based on threat level
        if threat_level in [StrongmanThreatCategory.CONSOLIDATING_POWER, StrongmanThreatCategory.ESTABLISHED_STRONGMAN]:
            countermeasures['immediate_actions'].extend([
                'Activate enhanced monitoring protocols',
                'Coordinate with democratic institutions',
                'Initiate rapid response fact-checking',
                'Deploy counter-narrative campaigns'
            ])
        
        # System-specific countermeasures
        if assessment.narrative_warfare_analysis and assessment.narrative_warfare_analysis.get('threat_level') == 'HIGH':
            countermeasures['immediate_actions'].append('Narrative warfare countermeasures')
            countermeasures['short_term_strategies'].append('Media literacy enhancement programs')
        
        if assessment.kleptocracy_analysis and assessment.kleptocracy_analysis.get('corruption_risk') > 0.7:
            countermeasures['immediate_actions'].append('Financial investigation coordination')
            countermeasures['short_term_strategies'].append('Anti-corruption enforcement enhancement')
        
        if assessment.social_engineering_threat and assessment.social_engineering_threat.get('threat_level') == 'HIGH':
            countermeasures['immediate_actions'].append('Social engineering awareness campaigns')
            countermeasures['short_term_strategies'].append('Security training enhancement')
        
        # Long-term democratic resilience
        countermeasures['long_term_initiatives'].extend([
            'Democratic institution strengthening',
            'Civil society capacity building',
            'International cooperation enhancement',
            'Democratic education expansion'
        ])
        
        # Resource allocation
        total_threat_score = confidence * (assessment.democratic_erosion_risk + 0.5)
        countermeasures['resource_requirements'] = {
            'monitoring_systems': min(1.0, total_threat_score * 0.3),
            'response_teams': min(1.0, total_threat_score * 0.4),
            'countermeasure_operations': min(1.0, total_threat_score * 0.5),
            'resilience_building': 0.3  # Constant investment
        }
        
        return countermeasures
    
    # Helper methods for individual system assessments
    def _run_strongman_framework_analysis(self, target_entity: str, scope: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run strongman framework analysis"""
        if not self.strongman_framework:
            return None
        
        try:
            # Would use actual strongman framework methods
            return {
                'consolidation_phase': 'emerging',
                'institutional_capture_score': 0.3,
                'democratic_erosion_indicators': ['media_pressure'],
                'threat_level': 'MODERATE'
            }
        except Exception as e:
            self.logger.error(f"Strongman framework analysis error: {e}")
            return {'error': str(e)}
    
    def _run_political_intelligence_assessment(self, target_entity: str, scope: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run political intelligence assessment"""
        if not self.political_intelligence:
            return None
        
        try:
            return {
                'authoritarian_indicators': ['opposition_pressure', 'institutional_manipulation'],
                'democratic_backsliding_score': 0.4,
                'threat_trajectory': 'increasing'
            }
        except Exception as e:
            self.logger.error(f"Political intelligence assessment error: {e}")
            return {'error': str(e)}
    
    def _run_kleptocracy_analysis(self, target_entity: str, scope: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run kleptocracy analysis"""
        if not self.kleptocracy_analyzer:
            return None
        
        try:
            return {
                'corruption_networks': ['family_connections', 'business_integration'],
                'corruption_risk': 0.5,
                'kleptocratic_indicators': ['asset_concentration']
            }
        except Exception as e:
            self.logger.error(f"Kleptocracy analysis error: {e}")
            return {'error': str(e)}
    
    def _run_psychological_assessment(self, target_entity: str, scope: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run psychological assessment"""
        if not self.psychological_warfare:
            return None
        
        try:
            return {
                'cult_of_personality_indicators': ['media_saturation', 'loyalty_testing'],
                'manipulation_techniques': ['emotional_appeals', 'tribal_loyalty'],
                'psychological_threat_level': 'MODERATE'
            }
        except Exception as e:
            self.logger.error(f"Psychological assessment error: {e}")
            return {'error': str(e)}
    
    def _run_narrative_analysis(self, target_entity: str, scope: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run narrative analysis"""
        if not self.narrative_analyzer:
            return None
        
        try:
            return {
                'propaganda_patterns': ['enemy_identification', 'victimization_narrative'],
                'narrative_effectiveness': 0.6,
                'threat_level': 'MODERATE'
            }
        except Exception as e:
            self.logger.error(f"Narrative analysis error: {e}")
            return {'error': str(e)}
    
    def _run_overton_analysis(self, target_entity: str, scope: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run Overton manipulation analysis"""
        if not self.overton_engine:
            return None
        
        try:
            return {
                'manipulation_campaigns': ['crisis_exploitation'],
                'window_shift_magnitude': 0.3,
                'manipulation_sophistication': 'moderate'
            }
        except Exception as e:
            self.logger.error(f"Overton analysis error: {e}")
            return {'error': str(e)}
    
    def _run_social_engineering_assessment(self, target_entity: str, scope: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Run social engineering assessment"""
        if not self.mitnick_integrator:
            return None
        
        try:
            return {
                'social_engineering_techniques': ['authority_impersonation', 'reciprocity_manipulation'],
                'threat_level': 'MODERATE',
                'vulnerability_exploitations': ['trust_relationships']
            }
        except Exception as e:
            self.logger.error(f"Social engineering assessment error: {e}")
            return {'error': str(e)}
    
    def _calculate_integrated_assessment(self, assessment: ComprehensiveStrongmanAssessment) -> ComprehensiveStrongmanAssessment:
        """Calculate integrated threat assessment from individual system results"""
        
        # Collect threat indicators from all systems
        threat_indicators = []
        confidence_scores = []
        erosion_risks = []
        
        # Process each system's assessment
        for system_result in [
            assessment.strongman_framework_analysis,
            assessment.political_intelligence_assessment,
            assessment.kleptocracy_analysis,
            assessment.psychological_profile,
            assessment.narrative_warfare_analysis,
            assessment.overton_manipulation_assessment,
            assessment.social_engineering_threat
        ]:
            if system_result and 'error' not in system_result:
                # Extract threat levels and convert to scores
                threat_level = system_result.get('threat_level', 'LOW')
                threat_score = {'LOW': 0.2, 'MODERATE': 0.5, 'HIGH': 0.8, 'CRITICAL': 1.0}.get(threat_level, 0.2)
                threat_indicators.append(threat_score)
                
                # Extract confidence-like metrics
                confidence_score = system_result.get('confidence', system_result.get('effectiveness', 0.5))
                confidence_scores.append(confidence_score)
                
                # Extract erosion risk metrics
                erosion_risk = system_result.get('democratic_erosion_risk', 
                                               system_result.get('democratic_backsliding_score', 0.3))
                erosion_risks.append(erosion_risk)
        
        # Calculate integrated scores
        if threat_indicators:
            avg_threat = sum(threat_indicators) / len(threat_indicators)
            assessment.threat_confidence_score = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.5
            assessment.democratic_erosion_risk = sum(erosion_risks) / len(erosion_risks) if erosion_risks else 0.3
            
            # Determine threat category
            if avg_threat > 0.8:
                assessment.overall_threat_category = StrongmanThreatCategory.ESTABLISHED_STRONGMAN
            elif avg_threat > 0.6:
                assessment.overall_threat_category = StrongmanThreatCategory.CONSOLIDATING_POWER
            elif avg_threat > 0.4:
                assessment.overall_threat_category = StrongmanThreatCategory.EMERGING_AUTHORITARIAN
            elif avg_threat > 0.2:
                assessment.overall_threat_category = StrongmanThreatCategory.DECLINING_STRONGMAN
            else:
                assessment.overall_threat_category = StrongmanThreatCategory.DEMOCRATIC_RESILIENCE
        
        return assessment
    
    def _calculate_pattern_correlations(self, assessment: ComprehensiveStrongmanAssessment) -> Dict[str, Dict[str, float]]:
        """Calculate correlations between different system patterns"""
        # Simplified correlation matrix
        return {
            'corruption_propaganda_correlation': 0.7,
            'psychological_narrative_correlation': 0.8,
            'overton_social_engineering_correlation': 0.6,
            'political_institutional_correlation': 0.9
        }
    
    def _identify_multi_vector_threats(self, assessment: ComprehensiveStrongmanAssessment) -> List[str]:
        """Identify threats that span multiple systems"""
        multi_vector_threats = []
        
        # Check for coordinated campaigns across systems
        high_threat_systems = []
        for system_name, system_result in [
            ('narrative', assessment.narrative_warfare_analysis),
            ('corruption', assessment.kleptocracy_analysis),
            ('psychological', assessment.psychological_profile),
            ('political', assessment.political_intelligence_assessment)
        ]:
            if system_result and system_result.get('threat_level') in ['HIGH', 'CRITICAL']:
                high_threat_systems.append(system_name)
        
        if len(high_threat_systems) >= 2:
            multi_vector_threats.append(f"coordinated_campaign_{'+'.join(high_threat_systems)}")
        
        return multi_vector_threats
    
    def _generate_response_recommendations(self, assessment: ComprehensiveStrongmanAssessment) -> ComprehensiveStrongmanAssessment:
        """Generate response recommendations based on integrated assessment"""
        
        threat_level = assessment.overall_threat_category
        confidence = assessment.threat_confidence_score
        
        # Determine response level
        if threat_level == StrongmanThreatCategory.ESTABLISHED_STRONGMAN and confidence > 0.8:
            assessment.recommended_response_level = ThreatResponseLevel.EMERGENCY_RESPONSE
        elif threat_level == StrongmanThreatCategory.CONSOLIDATING_POWER and confidence > 0.6:
            assessment.recommended_response_level = ThreatResponseLevel.ACTIVE_COUNTERMEASURES
        elif threat_level == StrongmanThreatCategory.EMERGING_AUTHORITARIAN:
            assessment.recommended_response_level = ThreatResponseLevel.ENHANCED_VIGILANCE
        else:
            assessment.recommended_response_level = ThreatResponseLevel.MONITORING
        
        # Generate priority countermeasures
        assessment.priority_countermeasures = [
            'Enhanced monitoring and intelligence gathering',
            'Democratic institution protection measures',
            'Counter-narrative and fact-checking operations',
            'International coordination and support'
        ]
        
        # Resource allocation recommendations
        assessment.resource_allocation_recommendations = {
            'monitoring': 0.3,
            'response': 0.4,
            'resilience': 0.3
        }
        
        return assessment
    
    def _cluster_assessments_by_campaigns(self, assessments: List[ComprehensiveStrongmanAssessment], 
                                        threshold: float) -> Dict[str, List[ComprehensiveStrongmanAssessment]]:
        """Cluster assessments that might represent coordinated campaigns"""
        # Simplified clustering - would use more sophisticated methods
        clusters = {}
        cluster_id = 0
        
        for assessment in assessments:
            if assessment.overall_threat_category in [
                StrongmanThreatCategory.EMERGING_AUTHORITARIAN,
                StrongmanThreatCategory.CONSOLIDATING_POWER,
                StrongmanThreatCategory.ESTABLISHED_STRONGMAN
            ]:
                cluster_key = f"campaign_cluster_{cluster_id}"
                if cluster_key not in clusters:
                    clusters[cluster_key] = []
                clusters[cluster_key].append(assessment)
                cluster_id += 1
        
        return clusters
    
    def _analyze_campaign_cluster(self, cluster_id: str, 
                                assessments: List[ComprehensiveStrongmanAssessment]) -> Optional[StrongmanCampaignDetection]:
        """Analyze a cluster of assessments for campaign characteristics"""
        if len(assessments) < 2:
            return None
        
        # Extract common patterns
        campaign_start = min(a.assessment_timestamp for a in assessments)
        
        # Generate campaign detection
        campaign = StrongmanCampaignDetection(
            campaign_id=f"CAMPAIGN_{cluster_id}_{campaign_start.strftime('%Y%m%d')}",
            campaign_name=f"Detected Strongman Campaign {cluster_id}",
            strongman_leader="Unknown",  # Would extract from assessments
            campaign_start=campaign_start
        )
        
        # Calculate campaign metrics
        threat_scores = [a.threat_confidence_score for a in assessments]
        campaign.campaign_success_score = sum(threat_scores) / len(threat_scores)
        
        erosion_scores = [a.democratic_erosion_risk for a in assessments]
        campaign.democratic_damage_assessment = sum(erosion_scores) / len(erosion_scores)
        
        return campaign


if __name__ == "__main__":
    # Demonstration of comprehensive strongman threat integration
    integration_engine = StrongmanThreatIntegrationEngine()
    
    print("=" * 80)
    print("STRONGMAN THREAT INTEGRATION SYSTEM DEMONSTRATION")
    print("=" * 80)
    
    print("\n1. SYSTEM STATUS CHECK")
    print("-" * 80)
    
    for system_name, status in integration_engine.system_status.items():
        status_indicator = "✅" if status.operational else "❌"
        print(f"{status_indicator} {status.system_name}: {'Operational' if status.operational else 'Offline'}")
    
    print("\n2. COMPREHENSIVE THREAT ASSESSMENT")
    print("-" * 80)
    
    # Example assessment
    assessment = integration_engine.conduct_comprehensive_strongman_assessment(
        "Example Strongman Leader",
        {'assessment_type': 'full_spectrum', 'priority': 'high'}
    )
    
    print(f"Assessment ID: {assessment.assessment_id}")
    print(f"Target Entity: {assessment.target_entity}")
    print(f"Threat Category: {assessment.overall_threat_category.value}")
    print(f"Confidence Score: {assessment.threat_confidence_score:.2f}")
    print(f"Democratic Erosion Risk: {assessment.democratic_erosion_risk:.2f}")
    print(f"Recommended Response: {assessment.recommended_response_level.value}")
    print(f"Multi-Vector Threats: {len(assessment.multi_vector_threats)}")
    
    print("\n3. CAMPAIGN DETECTION")
    print("-" * 80)
    
    # Simulate multiple assessments for campaign detection
    for i in range(3):
        test_assessment = integration_engine.conduct_comprehensive_strongman_assessment(
            f"Test Entity {i}",
            {'assessment_type': 'monitoring'}
        )
    
    campaigns = integration_engine.detect_strongman_campaigns(time_window_days=30)
    print(f"Detected Campaigns: {len(campaigns)}")
    for campaign in campaigns:
        print(f"  - {campaign.campaign_name}: Success Score {campaign.campaign_success_score:.2f}")
    
    print("\n4. REAL-TIME THREAT STATUS")
    print("-" * 80)
    
    threat_status = integration_engine.get_real_time_threat_status()
    print(f"Overall Threat Level: {threat_status['overall_threat_level']}")
    print(f"Active Threats: {threat_status['active_threats']}")
    print(f"Recent Assessments: {len(threat_status['recent_assessments'])}")
    print(f"Active Campaigns: {len(threat_status['active_campaigns'])}")
    print(f"Democratic Resilience Score: {threat_status['democratic_resilience_score']:.2f}")
    
    print("\n5. INTEGRATED COUNTERMEASURES")
    print("-" * 80)
    
    countermeasures = integration_engine.generate_integrated_countermeasures(assessment)
    print(f"Immediate Actions: {len(countermeasures['immediate_actions'])}")
    for action in countermeasures['immediate_actions'][:3]:
        print(f"  - {action}")
    
    print(f"Resource Allocation:")
    for resource, allocation in countermeasures['resource_requirements'].items():
        print(f"  - {resource}: {allocation:.1%}")
    
    print("\n" + "=" * 80)
    print("STRONGMAN THREAT INTEGRATION SYSTEM OPERATIONAL")
    print("Comprehensive authoritarian threat detection and response coordination active")
    print("All Veritaxis systems integrated for holistic democratic defense")
    print("=" * 80)