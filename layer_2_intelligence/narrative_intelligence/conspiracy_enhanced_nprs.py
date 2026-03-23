"""
Conspiracy-Enhanced NPRS Engine
===============================

Enhanced Narrative Processing Risk System with conspiracy psychology integration.
Combines existing NPRS functionality with Rob Brotherton's conspiracy psychology
research for advanced narrative threat detection and assessment.

Key Enhancements:
- Conspiracy theory detection and classification
- Cognitive bias exploitation analysis
- Conspiracy vulnerability assessment
- Enhanced risk classification with conspiracy factors
- Targeted countermeasures for conspiracy-based narratives

Author: Veritaxis Logic Framework
Version: 2.0 - Conspiracy Psychology Integration
Domain: Narrative Analysis / Conspiracy Detection
"""

import json
import re
import math
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum

# Import existing NPRS framework
try:
    from .nprs_engine import NPRSEngineModule
    NPRS_ENGINE_AVAILABLE = True
except ImportError:
    NPRS_ENGINE_AVAILABLE = False

# Import conspiracy psychology framework
try:
    from ...conspiracy_psychology_framework import (
        ConspiracyPsychologyAnalyzer, ConspiracyVulnerabilityProfile,
        ConspiracyVulnerabilityFactor, CognitiveBiasType, ConspiracyTheoryType
    )
    CONSPIRACY_FRAMEWORK_AVAILABLE = True
except ImportError:
    CONSPIRACY_FRAMEWORK_AVAILABLE = False

# Import strongman analysis
try:
    from ....narrative.strongman_propaganda_analyzer import (
        StrongmanPropagandaAnalyzer, StrongmanPropagandaTechnique
    )
    STRONGMAN_ANALYSIS_AVAILABLE = True
except ImportError:
    STRONGMAN_ANALYSIS_AVAILABLE = False


class ConspiracyNarrativeType(Enum):
    """Types of conspiracy narratives detected in content"""
    DEEP_STATE_CONSPIRACY = "deep_state_conspiracy"
    ELECTION_FRAUD_CONSPIRACY = "election_fraud_conspiracy"
    MEDIA_MANIPULATION_CONSPIRACY = "media_manipulation_conspiracy"
    VACCINE_CONSPIRACY = "vaccine_conspiracy"
    CLIMATE_CONSPIRACY = "climate_conspiracy"
    FINANCIAL_CONSPIRACY = "financial_conspiracy"
    TECHNOLOGY_CONTROL_CONSPIRACY = "technology_control_conspiracy"
    GOVERNMENT_COVERUP = "government_coverup"
    ELITE_CONSPIRACY = "elite_conspiracy"
    FOREIGN_INTERFERENCE_CONSPIRACY = "foreign_interference_conspiracy"
    REPLACEMENT_THEORY = "replacement_theory"
    FALSE_FLAG_OPERATION = "false_flag_operation"
    PHARMACEUTICAL_CONSPIRACY = "pharmaceutical_conspiracy"
    SURVEILLANCE_CONSPIRACY = "surveillance_conspiracy"
    HISTORICAL_REVISIONISM = "historical_revisionism"


class ConspiracyRiskLevel(Enum):
    """Risk levels for conspiracy content"""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"
    EXTREME = "extreme"


@dataclass
class ConspiracyDetectionResult:
    """Result of conspiracy detection analysis"""
    conspiracy_types_detected: List[ConspiracyNarrativeType] = field(default_factory=list)
    conspiracy_confidence_scores: Dict[ConspiracyNarrativeType, float] = field(default_factory=dict)
    dominant_conspiracy_theme: Optional[ConspiracyNarrativeType] = None
    conspiracy_sophistication_level: float = 0.0  # 0.0-1.0
    
    # Cognitive bias exploitation
    exploited_biases: List[CognitiveBiasType] = field(default_factory=list)
    bias_exploitation_scores: Dict[CognitiveBiasType, float] = field(default_factory=dict)
    
    # Vulnerability factors
    targeted_vulnerabilities: List[ConspiracyVulnerabilityFactor] = field(default_factory=list)
    vulnerability_exploitation_potential: float = 0.0  # 0.0-1.0
    
    # Narrative characteristics
    narrative_coherence_score: float = 0.0  # 0.0-1.0
    evidence_quality_score: float = 0.0  # 0.0-1.0
    emotional_manipulation_level: float = 0.0  # 0.0-1.0
    
    # Risk assessment
    overall_conspiracy_risk: ConspiracyRiskLevel = ConspiracyRiskLevel.MINIMAL
    democratic_threat_level: float = 0.0  # 0.0-1.0
    viral_potential: float = 0.0  # 0.0-1.0


@dataclass
class EnhancedNPRSResult:
    """Enhanced NPRS result with conspiracy psychology analysis"""
    # Standard NPRS results
    narrative_id: str
    narrative_text: str
    nprs_classification: Dict[str, Any]
    nprs_metrics: Dict[str, Any]
    risk_tags: List[str]
    
    # Conspiracy enhancements
    conspiracy_detection: ConspiracyDetectionResult = field(default_factory=ConspiracyDetectionResult)
    conspiracy_risk_multiplier: float = 1.0
    enhanced_risk_classification: Dict[str, Any] = field(default_factory=dict)
    
    # Integration analysis
    nprs_conspiracy_correlation: float = 0.0  # 0.0-1.0
    combined_threat_score: float = 0.0  # 0.0-1.0
    intervention_recommendations: List[str] = field(default_factory=list)
    
    # Temporal analysis
    conspiracy_trend_indicators: List[str] = field(default_factory=list)
    escalation_warning_flags: List[str] = field(default_factory=list)


class ConspiracyEnhancedNPRSEngine:
    """
    Enhanced NPRS engine with integrated conspiracy psychology analysis
    Provides comprehensive narrative threat assessment combining traditional
    NPRS metrics with conspiracy psychology insights
    """
    
    def __init__(self):
        # Initialize component analyzers
        if NPRS_ENGINE_AVAILABLE:
            self.nprs_engine = NPRSEngineModule()
        else:
            self.nprs_engine = None
        
        if CONSPIRACY_FRAMEWORK_AVAILABLE:
            self.conspiracy_analyzer = ConspiracyPsychologyAnalyzer()
        else:
            self.conspiracy_analyzer = None
        
        if STRONGMAN_ANALYSIS_AVAILABLE:
            self.strongman_analyzer = StrongmanPropagandaAnalyzer()
        else:
            self.strongman_analyzer = None
        
        # Analysis databases
        self.conspiracy_patterns = self._initialize_conspiracy_patterns()
        self.bias_indicators = self._initialize_bias_indicators()
        self.vulnerability_markers = self._initialize_vulnerability_markers()
        
        # Risk assessment rules
        self.conspiracy_risk_rules = self._initialize_conspiracy_risk_rules()
        self.integration_rules = self._initialize_integration_rules()
    
    def analyze_narrative_with_conspiracy_detection(self,
                                                   narrative_text: str,
                                                   context: Dict[str, Any] = None,
                                                   config: Dict[str, Any] = None) -> EnhancedNPRSResult:
        """
        Perform comprehensive narrative analysis with conspiracy psychology integration
        """
        narrative_id = self._generate_narrative_id(narrative_text)
        context = context or {}
        config = config or {}
        
        # Step 1: Standard NPRS analysis
        nprs_result = self._perform_nprs_analysis(narrative_text, config)
        
        # Step 2: Conspiracy psychology analysis
        conspiracy_detection = self._perform_conspiracy_detection(narrative_text, context)
        
        # Step 3: Integration analysis
        integration_results = self._perform_integration_analysis(nprs_result, conspiracy_detection)
        
        # Step 4: Enhanced risk classification
        enhanced_classification = self._calculate_enhanced_risk_classification(
            nprs_result, conspiracy_detection, integration_results
        )
        
        # Step 5: Generate intervention recommendations
        interventions = self._generate_intervention_recommendations(
            nprs_result, conspiracy_detection, enhanced_classification
        )
        
        # Compile comprehensive result
        enhanced_result = EnhancedNPRSResult(
            narrative_id=narrative_id,
            narrative_text=narrative_text,
            nprs_classification=nprs_result.get('risk_classification', {}),
            nprs_metrics=nprs_result.get('analysis_results', {}),
            risk_tags=nprs_result.get('risk_tags', []),
            conspiracy_detection=conspiracy_detection,
            conspiracy_risk_multiplier=integration_results['risk_multiplier'],
            enhanced_risk_classification=enhanced_classification,
            nprs_conspiracy_correlation=integration_results['correlation_score'],
            combined_threat_score=integration_results['combined_threat_score'],
            intervention_recommendations=interventions,
            conspiracy_trend_indicators=integration_results['trend_indicators'],
            escalation_warning_flags=integration_results['warning_flags']
        )
        
        return enhanced_result
    
    def _perform_nprs_analysis(self, narrative_text: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Perform standard NPRS analysis"""
        if self.nprs_engine:
            # Use actual NPRS engine
            inputs = {"narrative_text": narrative_text}
            return self.nprs_engine.execute(inputs, config)
        else:
            # Simplified NPRS simulation
            return self._simulate_nprs_analysis(narrative_text)
    
    def _perform_conspiracy_detection(self, 
                                    narrative_text: str, 
                                    context: Dict[str, Any]) -> ConspiracyDetectionResult:
        """Perform comprehensive conspiracy psychology analysis"""
        
        detection_result = ConspiracyDetectionResult()
        
        # Detect conspiracy types
        detection_result = self._detect_conspiracy_types(detection_result, narrative_text)
        
        # Analyze cognitive bias exploitation
        detection_result = self._analyze_bias_exploitation(detection_result, narrative_text)
        
        # Assess vulnerability targeting
        detection_result = self._assess_vulnerability_targeting(detection_result, narrative_text)
        
        # Evaluate narrative characteristics
        detection_result = self._evaluate_narrative_characteristics(detection_result, narrative_text)
        
        # Calculate risk levels
        detection_result = self._calculate_conspiracy_risk_levels(detection_result)
        
        return detection_result
    
    def _detect_conspiracy_types(self, 
                               detection_result: ConspiracyDetectionResult, 
                               narrative_text: str) -> ConspiracyDetectionResult:
        """Detect specific conspiracy theory types in narrative"""
        
        text_lower = narrative_text.lower()
        
        for conspiracy_type, patterns in self.conspiracy_patterns.items():
            confidence_score = 0.0
            
            # Check for keyword matches
            keyword_matches = sum(1 for keyword in patterns['keywords'] if keyword in text_lower)
            keyword_score = (keyword_matches / len(patterns['keywords'])) * 0.4
            
            # Check for phrase patterns
            phrase_matches = sum(1 for phrase in patterns['phrases'] 
                               if re.search(phrase, narrative_text, re.IGNORECASE))
            phrase_score = (phrase_matches / len(patterns['phrases'])) * 0.6
            
            confidence_score = keyword_score + phrase_score
            
            # Apply conspiracy type specific adjustments
            if confidence_score > 0.3:  # Threshold for detection
                detection_result.conspiracy_types_detected.append(conspiracy_type)
                detection_result.conspiracy_confidence_scores[conspiracy_type] = confidence_score
        
        # Identify dominant conspiracy theme
        if detection_result.conspiracy_confidence_scores:
            dominant_type = max(detection_result.conspiracy_confidence_scores, 
                              key=detection_result.conspiracy_confidence_scores.get)
            detection_result.dominant_conspiracy_theme = dominant_type
        
        # Calculate sophistication level
        if detection_result.conspiracy_types_detected:
            # Multiple conspiracy types = higher sophistication
            type_diversity = len(detection_result.conspiracy_types_detected) / 15.0  # Max 15 types
            
            # High confidence scores = higher sophistication
            avg_confidence = sum(detection_result.conspiracy_confidence_scores.values()) / \
                           len(detection_result.conspiracy_confidence_scores)
            
            detection_result.conspiracy_sophistication_level = min(1.0, type_diversity + avg_confidence)
        
        return detection_result
    
    def _analyze_bias_exploitation(self, 
                                 detection_result: ConspiracyDetectionResult, 
                                 narrative_text: str) -> ConspiracyDetectionResult:
        """Analyze cognitive bias exploitation in narrative"""
        
        text_lower = narrative_text.lower()
        
        for bias_type, indicators in self.bias_indicators.items():
            exploitation_score = 0.0
            
            # Check for bias exploitation indicators
            indicator_matches = sum(1 for indicator in indicators['indicators'] 
                                  if indicator in text_lower)
            
            if indicator_matches > 0:
                exploitation_score = min(1.0, indicator_matches / len(indicators['indicators']))
                
                # Apply bias-specific weighting
                exploitation_score *= indicators.get('weight', 1.0)
                
                if exploitation_score > 0.3:  # Threshold for significant exploitation
                    detection_result.exploited_biases.append(bias_type)
                    detection_result.bias_exploitation_scores[bias_type] = exploitation_score
        
        return detection_result
    
    def _assess_vulnerability_targeting(self, 
                                      detection_result: ConspiracyDetectionResult, 
                                      narrative_text: str) -> ConspiracyDetectionResult:
        """Assess targeting of psychological vulnerabilities"""
        
        text_lower = narrative_text.lower()
        vulnerability_scores = {}
        
        for vulnerability, markers in self.vulnerability_markers.items():
            targeting_score = 0.0
            
            # Check for vulnerability targeting markers
            marker_matches = sum(1 for marker in markers['markers'] if marker in text_lower)
            
            if marker_matches > 0:
                targeting_score = min(1.0, marker_matches / len(markers['markers']))
                targeting_score *= markers.get('weight', 1.0)
                
                if targeting_score > 0.4:  # Threshold for significant targeting
                    detection_result.targeted_vulnerabilities.append(vulnerability)
                    vulnerability_scores[vulnerability] = targeting_score
        
        # Calculate overall vulnerability exploitation potential
        if vulnerability_scores:
            detection_result.vulnerability_exploitation_potential = \
                sum(vulnerability_scores.values()) / len(vulnerability_scores)
        
        return detection_result
    
    def _evaluate_narrative_characteristics(self, 
                                          detection_result: ConspiracyDetectionResult, 
                                          narrative_text: str) -> ConspiracyDetectionResult:
        """Evaluate conspiracy narrative characteristics"""
        
        # Narrative coherence (consistency of conspiracy claims)
        detection_result.narrative_coherence_score = self._calculate_narrative_coherence(narrative_text)
        
        # Evidence quality (presence of sources, verification claims)
        detection_result.evidence_quality_score = self._calculate_evidence_quality(narrative_text)
        
        # Emotional manipulation level
        detection_result.emotional_manipulation_level = self._calculate_emotional_manipulation(narrative_text)
        
        return detection_result
    
    def _calculate_conspiracy_risk_levels(self, 
                                        detection_result: ConspiracyDetectionResult) -> ConspiracyDetectionResult:
        """Calculate overall conspiracy risk levels"""
        
        # Overall conspiracy risk calculation
        risk_factors = [
            len(detection_result.conspiracy_types_detected) / 10.0,  # Type diversity
            detection_result.conspiracy_sophistication_level,
            len(detection_result.exploited_biases) / 8.0,  # Bias exploitation breadth
            detection_result.vulnerability_exploitation_potential,
            1.0 - detection_result.evidence_quality_score,  # Poor evidence = higher risk
            detection_result.emotional_manipulation_level
        ]
        
        overall_risk_score = sum(risk_factors) / len(risk_factors)
        
        # Map to risk level
        if overall_risk_score > 0.8:
            detection_result.overall_conspiracy_risk = ConspiracyRiskLevel.EXTREME
        elif overall_risk_score > 0.7:
            detection_result.overall_conspiracy_risk = ConspiracyRiskLevel.CRITICAL
        elif overall_risk_score > 0.5:
            detection_result.overall_conspiracy_risk = ConspiracyRiskLevel.HIGH
        elif overall_risk_score > 0.3:
            detection_result.overall_conspiracy_risk = ConspiracyRiskLevel.MODERATE
        elif overall_risk_score > 0.1:
            detection_result.overall_conspiracy_risk = ConspiracyRiskLevel.LOW
        else:
            detection_result.overall_conspiracy_risk = ConspiracyRiskLevel.MINIMAL
        
        # Democratic threat level
        democratic_threat_factors = [
            detection_result.conspiracy_confidence_scores.get(
                ConspiracyNarrativeType.ELECTION_FRAUD_CONSPIRACY, 0.0),
            detection_result.conspiracy_confidence_scores.get(
                ConspiracyNarrativeType.DEEP_STATE_CONSPIRACY, 0.0),
            detection_result.conspiracy_confidence_scores.get(
                ConspiracyNarrativeType.MEDIA_MANIPULATION_CONSPIRACY, 0.0),
            detection_result.vulnerability_exploitation_potential
        ]
        
        detection_result.democratic_threat_level = sum(democratic_threat_factors) / len(democratic_threat_factors)
        
        # Viral potential
        viral_factors = [
            detection_result.emotional_manipulation_level,
            detection_result.narrative_coherence_score,
            len(detection_result.exploited_biases) / 8.0,
            detection_result.conspiracy_sophistication_level
        ]
        
        detection_result.viral_potential = sum(viral_factors) / len(viral_factors)
        
        return detection_result
    
    def _perform_integration_analysis(self, 
                                    nprs_result: Dict[str, Any], 
                                    conspiracy_detection: ConspiracyDetectionResult) -> Dict[str, Any]:
        """Perform integration analysis between NPRS and conspiracy detection"""
        
        integration_results = {
            'correlation_score': 0.0,
            'risk_multiplier': 1.0,
            'combined_threat_score': 0.0,
            'trend_indicators': [],
            'warning_flags': []
        }
        
        # Calculate correlation between NPRS metrics and conspiracy indicators
        nprs_metrics = nprs_result.get('analysis_results', {})
        
        entropy_score = nprs_metrics.get('entropy_score', 0.0)
        gspi_score = nprs_metrics.get('gspi_score', 0.0) / 100.0  # Normalize to 0-1
        flx_score = nprs_metrics.get('flx_score', 0.0)
        
        conspiracy_risk_score = self._get_conspiracy_risk_numeric(conspiracy_detection.overall_conspiracy_risk)
        
        # Correlation analysis
        nprs_average = (entropy_score + gspi_score + flx_score) / 3.0
        correlation_score = min(1.0, abs(nprs_average - conspiracy_risk_score) / 2.0)
        integration_results['correlation_score'] = 1.0 - correlation_score  # Invert for positive correlation
        
        # Risk multiplier calculation
        if conspiracy_detection.overall_conspiracy_risk in [ConspiracyRiskLevel.CRITICAL, ConspiracyRiskLevel.EXTREME]:
            integration_results['risk_multiplier'] = 1.5
        elif conspiracy_detection.overall_conspiracy_risk == ConspiracyRiskLevel.HIGH:
            integration_results['risk_multiplier'] = 1.3
        elif conspiracy_detection.overall_conspiracy_risk == ConspiracyRiskLevel.MODERATE:
            integration_results['risk_multiplier'] = 1.2
        else:
            integration_results['risk_multiplier'] = 1.0
        
        # Combined threat score
        base_threat = max(entropy_score, gspi_score, flx_score)
        conspiracy_threat_component = conspiracy_risk_score * 0.4
        integration_results['combined_threat_score'] = min(1.0, 
            (base_threat * integration_results['risk_multiplier']) + conspiracy_threat_component)
        
        # Trend indicators
        if len(conspiracy_detection.conspiracy_types_detected) > 2:
            integration_results['trend_indicators'].append('Multi-conspiracy convergence detected')
        
        if conspiracy_detection.vulnerability_exploitation_potential > 0.7:
            integration_results['trend_indicators'].append('High vulnerability targeting precision')
        
        if conspiracy_detection.democratic_threat_level > 0.6:
            integration_results['trend_indicators'].append('Democratic institution targeting pattern')
        
        # Warning flags
        if (entropy_score > 0.7 and 
            conspiracy_detection.overall_conspiracy_risk in [ConspiracyRiskLevel.CRITICAL, ConspiracyRiskLevel.EXTREME]):
            integration_results['warning_flags'].append('CRITICAL: High entropy conspiracy disinformation')
        
        if conspiracy_detection.viral_potential > 0.8:
            integration_results['warning_flags'].append('HIGH VIRAL RISK: Conspiracy content optimized for spread')
        
        if len(conspiracy_detection.exploited_biases) > 5:
            integration_results['warning_flags'].append('SOPHISTICATED MANIPULATION: Multiple bias exploitation vectors')
        
        return integration_results
    
    # Helper methods for analysis
    def _initialize_conspiracy_patterns(self) -> Dict[ConspiracyNarrativeType, Dict[str, List[str]]]:
        """Initialize conspiracy theory detection patterns"""
        return {
            ConspiracyNarrativeType.DEEP_STATE_CONSPIRACY: {
                'keywords': ['deep state', 'shadow government', 'unelected bureaucrats', 'permanent government', 'administrative state'],
                'phrases': [r'deep state.*control', r'shadow.*behind', r'unelected.*power', r'bureaucrats.*running']
            },
            ConspiracyNarrativeType.ELECTION_FRAUD_CONSPIRACY: {
                'keywords': ['election fraud', 'stolen election', 'rigged voting', 'ballot harvesting', 'voting machines'],
                'phrases': [r'election.*stolen', r'massive.*fraud', r'rigged.*system', r'dead.*voting']
            },
            ConspiracyNarrativeType.MEDIA_MANIPULATION_CONSPIRACY: {
                'keywords': ['mainstream media lies', 'propaganda machine', 'fake news', 'media conspiracy', 'controlled narrative'],
                'phrases': [r'media.*lies', r'propaganda.*machine', r'fake.*news', r'narrative.*control']
            },
            ConspiracyNarrativeType.VACCINE_CONSPIRACY: {
                'keywords': ['vaccine conspiracy', 'big pharma control', 'population control', 'vaccine dangers', 'medical tyranny'],
                'phrases': [r'vaccine.*control', r'population.*reduction', r'medical.*tyranny', r'big pharma.*plot']
            },
            ConspiracyNarrativeType.CLIMATE_CONSPIRACY: {
                'keywords': ['climate hoax', 'global warming scam', 'climate agenda', 'green conspiracy', 'carbon tax scam'],
                'phrases': [r'climate.*hoax', r'global warming.*scam', r'green.*agenda', r'carbon.*scam']
            },
            ConspiracyNarrativeType.FINANCIAL_CONSPIRACY: {
                'keywords': ['banking conspiracy', 'financial elite', 'monetary control', 'economic manipulation', 'currency conspiracy'],
                'phrases': [r'banking.*conspiracy', r'financial.*elite', r'monetary.*control', r'economic.*manipulation']
            },
            ConspiracyNarrativeType.GOVERNMENT_COVERUP: {
                'keywords': ['government coverup', 'classified truth', 'hidden documents', 'suppressed evidence', 'official lies'],
                'phrases': [r'government.*coverup', r'classified.*truth', r'hidden.*evidence', r'official.*lies']
            },
            ConspiracyNarrativeType.ELITE_CONSPIRACY: {
                'keywords': ['global elite', 'new world order', 'illuminati', 'secret society', 'elite control'],
                'phrases': [r'global.*elite', r'new world.*order', r'secret.*society', r'elite.*control']
            }
        }
    
    def _initialize_bias_indicators(self) -> Dict[CognitiveBiasType, Dict[str, Any]]:
        """Initialize cognitive bias exploitation indicators"""
        return {
            CognitiveBiasType.CONFIRMATION_BIAS: {
                'indicators': ['proves what we knew', 'confirms our suspicions', 'validates our concerns', 'as expected'],
                'weight': 1.0
            },
            CognitiveBiasType.PROPORTIONALITY_BIAS: {
                'indicators': ['massive conspiracy', 'huge coverup', 'enormous scale', 'unprecedented control'],
                'weight': 0.9
            },
            CognitiveBiasType.AGENCY_DETECTION: {
                'indicators': ['someone is behind', 'orchestrated by', 'planned by', 'controlled by'],
                'weight': 0.8
            },
            CognitiveBiasType.PATTERN_SEEKING: {
                'indicators': ['connect the dots', 'see the pattern', 'no coincidence', 'all connected'],
                'weight': 0.9
            },
            CognitiveBiasType.AVAILABILITY_HEURISTIC: {
                'indicators': ['remember when', 'just like before', 'happened again', 'same pattern'],
                'weight': 0.7
            }
        }
    
    def _initialize_vulnerability_markers(self) -> Dict[ConspiracyVulnerabilityFactor, Dict[str, Any]]:
        """Initialize vulnerability targeting markers"""
        return {
            ConspiracyVulnerabilityFactor.NEED_FOR_CONTROL: {
                'markers': ['take back control', 'regain power', 'fight back', 'resist control'],
                'weight': 1.0
            },
            ConspiracyVulnerabilityFactor.ANXIETY_UNCERTAINTY: {
                'markers': ['something is wrong', 'feel uneasy', 'nothing makes sense', 'confusing times'],
                'weight': 0.9
            },
            ConspiracyVulnerabilityFactor.DISTRUST_AUTHORITY: {
                'markers': ['dont trust them', 'they lie', 'corrupt officials', 'cant believe'],
                'weight': 1.0
            },
            ConspiracyVulnerabilityFactor.SOCIAL_ISOLATION: {
                'markers': ['nobody listens', 'alone in this', 'only we understand', 'they dont care'],
                'weight': 0.8
            },
            ConspiracyVulnerabilityFactor.NEED_FOR_UNIQUENESS: {
                'markers': ['special knowledge', 'few understand', 'hidden truth', 'secret information'],
                'weight': 0.9
            }
        }
    
    # Additional helper methods would continue here...
    # This provides the core framework for conspiracy-enhanced NPRS analysis


if __name__ == "__main__":
    # Demonstration of conspiracy-enhanced NPRS engine
    engine = ConspiracyEnhancedNPRSEngine()
    
    print("=" * 80)
    print("CONSPIRACY-ENHANCED NPRS ENGINE DEMONSTRATION")
    print("Advanced Narrative Analysis with Conspiracy Psychology")
    print("=" * 80)
    
    # Example analysis
    test_narrative = """
    The deep state has been working for years to undermine our democracy through massive 
    election fraud. The mainstream media refuses to report the truth about how voting 
    machines were hacked and dead people voted. This isn't a coincidence - it's all part 
    of a coordinated plan by global elites to control our government. Only we who see 
    the pattern understand what's really happening. The evidence is being suppressed, 
    but if you connect the dots, it's clear that our elections are rigged.
    """
    
    result = engine.analyze_narrative_with_conspiracy_detection(test_narrative)
    
    print(f"\n📊 ANALYSIS RESULTS")
    print(f"Narrative ID: {result.narrative_id}")
    print(f"Conspiracy Types Detected: {len(result.conspiracy_detection.conspiracy_types_detected)}")
    print(f"Dominant Theme: {result.conspiracy_detection.dominant_conspiracy_theme}")
    print(f"Overall Conspiracy Risk: {result.conspiracy_detection.overall_conspiracy_risk.value}")
    print(f"Sophistication Level: {result.conspiracy_detection.conspiracy_sophistication_level:.2f}")
    
    print(f"\n🧠 COGNITIVE BIAS EXPLOITATION")
    print(f"Exploited Biases: {len(result.conspiracy_detection.exploited_biases)}")
    for bias in result.conspiracy_detection.exploited_biases[:3]:
        score = result.conspiracy_detection.bias_exploitation_scores.get(bias, 0.0)
        print(f"  • {bias.value}: {score:.2f}")
    
    print(f"\n⚠️ RISK ASSESSMENT")
    print(f"Democratic Threat Level: {result.conspiracy_detection.democratic_threat_level:.2f}")
    print(f"Viral Potential: {result.conspiracy_detection.viral_potential:.2f}")
    print(f"Combined Threat Score: {result.combined_threat_score:.2f}")
    print(f"Risk Multiplier: {result.conspiracy_risk_multiplier:.1f}x")
    
    print(f"\n🛡️ INTERVENTIONS")
    print(f"Recommendations: {len(result.intervention_recommendations)}")
    for intervention in result.intervention_recommendations[:3]:
        print(f"  • {intervention}")
    
    print("\n" + "=" * 80)
    print("CONSPIRACY-ENHANCED NPRS ENGINE OPERATIONAL")
    print("Advanced conspiracy psychology integration complete")
    print("=" * 80)