"""
Unified Kinematic Intelligence Hub

Master integration layer connecting all kinematic-enhanced systems for 
comprehensive movement analysis, threat assessment, and behavioral validation
across the entire Veritaxis ecosystem.

Author: Veritaxis Kinematic Intelligence
Version: 1.0
Domain: Unified Intelligence / Comprehensive Threat Assessment
"""

import numpy as np
import cv2
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import json
import math
from datetime import datetime, timedelta
import asyncio
import concurrent.futures

# Import all kinematic frameworks
try:
    from kinematic_analysis_core import (
        BiomechanicalValidator, TemporalDynamicsAnalyzer,
        MovementSignature, KinematicViolation, KinematicConstraintType
    )
    from kinematic_enhanced_body_language import (
        KinematicEnhancedBodyLanguage, DeepfakeIndicator,
        KinematicDeepfakeDetection, EnhancedGestureAnalysis
    )
    from motion_pattern_analyzer import (
        AdvancedMotionPatternAnalyzer, BehavioralIndicator,
        DeceptionType, BehavioralProfile, DeceptionAnalysis
    )
    from kinematic_enhanced_social_engineering import (
        KinematicSocialEngineering, SEManipulationVector,
        SEDetectionResult, SEVictimVulnerability
    )
    from kinematic_enhanced_nprs import (
        KinematicNPRSEnhancer, KinematicNarrativeAnalysis,
        EnhancedNPRSResult, NarrativeConsistencyFlag
    )
    KINEMATIC_FRAMEWORK_AVAILABLE = True
except ImportError:
    KINEMATIC_FRAMEWORK_AVAILABLE = False

class ThreatLevel(Enum):
    """Unified threat assessment levels"""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"

class AnalysisScope(Enum):
    """Scope of kinematic analysis"""
    BASIC_VALIDATION = "basic_validation"
    DEEPFAKE_DETECTION = "deepfake_detection"
    BEHAVIORAL_PROFILING = "behavioral_profiling"
    DECEPTION_ANALYSIS = "deception_analysis"
    SE_DETECTION = "se_detection"
    NARRATIVE_VALIDATION = "narrative_validation"
    COMPREHENSIVE_ASSESSMENT = "comprehensive_assessment"

@dataclass
class KinematicThreatProfile:
    """Comprehensive threat profile from kinematic analysis"""
    threat_level: ThreatLevel
    primary_concerns: List[str]
    confidence_score: float  # 0-1
    
    # Component assessments
    deepfake_assessment: Optional[KinematicDeepfakeDetection]
    behavioral_profile: Optional[BehavioralProfile]
    deception_analysis: Optional[DeceptionAnalysis]
    se_assessment: Optional[SEDetectionResult]
    narrative_validation: Optional[EnhancedNPRSResult]
    
    # Unified metrics
    authenticity_score: float  # 0-1
    deception_probability: float  # 0-1
    manipulation_risk: float  # 0-1
    behavioral_consistency: float  # 0-1
    
    # Recommendations
    immediate_actions: List[str]
    investigation_priorities: List[str]
    countermeasures: List[str]

@dataclass
class KinematicIntelligenceReport:
    """Comprehensive intelligence report from kinematic analysis"""
    analysis_id: str
    timestamp: datetime
    video_sources: List[str]
    analysis_scope: AnalysisScope
    
    # Executive summary
    executive_summary: str
    key_findings: List[str]
    risk_assessment: str
    
    # Detailed analysis
    threat_profile: KinematicThreatProfile
    component_analyses: Dict[str, Any]
    cross_system_correlations: Dict[str, Any]
    
    # Operational intelligence
    actionable_intelligence: List[str]
    confidence_assessment: str
    validation_requirements: List[str]

class UnifiedKinematicIntelligenceHub:
    """Master hub for coordinated kinematic intelligence analysis"""
    
    def __init__(self):
        if KINEMATIC_FRAMEWORK_AVAILABLE:
            # Initialize all component systems
            self.body_language_enhancer = KinematicEnhancedBodyLanguage()
            self.motion_analyzer = AdvancedMotionPatternAnalyzer()
            self.se_analyzer = KinematicSocialEngineering()
            self.nprs_enhancer = KinematicNPRSEnhancer()
            self.validator = BiomechanicalValidator()
            self.temporal_analyzer = TemporalDynamicsAnalyzer()
            
            self.system_available = True
        else:
            self.system_available = False
        
        # Initialize intelligence coordination
        self._initialize_intelligence_coordination()
        
        # Configure analysis thresholds
        self.threat_thresholds = {
            "critical": 0.9,
            "high": 0.75,
            "moderate": 0.6,
            "low": 0.4,
            "minimal": 0.2
        }
        
        self.analysis_cache = {}
        self.coordination_rules = {}
        
    def _initialize_intelligence_coordination(self):
        """Initialize cross-system intelligence coordination rules"""
        
        # Define how different systems reinforce each other
        self.coordination_rules = {
            "deepfake_deception_correlation": {
                "weight": 0.8,
                "description": "Deepfake detection correlates strongly with deception patterns"
            },
            "se_behavioral_correlation": {
                "weight": 0.7,
                "description": "SE attempts correlate with specific behavioral patterns"
            },
            "narrative_authenticity_correlation": {
                "weight": 0.75,
                "description": "Narrative consistency correlates with behavioral authenticity"
            },
            "stress_deception_correlation": {
                "weight": 0.6,
                "description": "Stress patterns can indicate deceptive behavior"
            }
        }
        
        # Define escalation triggers
        self.escalation_triggers = {
            "multiple_system_alerts": 3,  # Number of systems flagging issues
            "high_confidence_threat": 0.85,  # Single system high confidence
            "critical_combination": ["deepfake_detected", "se_detected", "high_deception"]
        }
    
    def comprehensive_threat_assessment(self, video_path: str,
                                      narrative_text: Optional[str] = None,
                                      claimed_emotions: Optional[List[str]] = None,
                                      baseline_video: Optional[str] = None,
                                      context_info: Optional[Dict] = None) -> KinematicIntelligenceReport:
        """Perform comprehensive threat assessment using all kinematic systems"""
        
        if not self.system_available:
            return self._fallback_intelligence_report(video_path)
        
        analysis_id = f"kia_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{hash(video_path) % 10000:04d}"
        
        # Run all component analyses
        component_analyses = self._run_component_analyses(
            video_path, narrative_text, claimed_emotions, baseline_video, context_info
        )
        
        # Perform cross-system correlation analysis
        cross_correlations = self._analyze_cross_system_correlations(component_analyses)
        
        # Generate unified threat profile
        threat_profile = self._generate_unified_threat_profile(
            component_analyses, cross_correlations
        )
        
        # Generate executive summary and findings
        executive_summary, key_findings = self._generate_executive_summary(
            threat_profile, component_analyses
        )
        
        # Generate risk assessment
        risk_assessment = self._generate_risk_assessment(threat_profile)
        
        # Generate actionable intelligence
        actionable_intelligence = self._generate_actionable_intelligence(
            threat_profile, component_analyses
        )
        
        # Assess confidence and validation requirements
        confidence_assessment = self._assess_overall_confidence(component_analyses)
        validation_requirements = self._determine_validation_requirements(threat_profile)
        
        return KinematicIntelligenceReport(
            analysis_id=analysis_id,
            timestamp=datetime.now(),
            video_sources=[video_path] + ([baseline_video] if baseline_video else []),
            analysis_scope=AnalysisScope.COMPREHENSIVE_ASSESSMENT,
            executive_summary=executive_summary,
            key_findings=key_findings,
            risk_assessment=risk_assessment,
            threat_profile=threat_profile,
            component_analyses=component_analyses,
            cross_system_correlations=cross_correlations,
            actionable_intelligence=actionable_intelligence,
            confidence_assessment=confidence_assessment,
            validation_requirements=validation_requirements
        )
    
    def rapid_threat_screening(self, video_path: str,
                             priority_systems: Optional[List[str]] = None) -> Dict[str, Any]:
        """Perform rapid threat screening for time-critical assessments"""
        
        if not self.system_available:
            return {"status": "system_unavailable", "threat_level": "unknown"}
        
        # Default priority systems for rapid screening
        if not priority_systems:
            priority_systems = ["deepfake", "deception", "se_basic"]
        
        rapid_results = {}
        
        # Run priority analyses in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = {}
            
            if "deepfake" in priority_systems:
                futures["deepfake"] = executor.submit(
                    self.body_language_enhancer.detect_deepfake_movements, video_path
                )
            
            if "deception" in priority_systems:
                futures["deception"] = executor.submit(
                    self.motion_analyzer.detect_deception_indicators, video_path
                )
            
            if "se_basic" in priority_systems:
                futures["se_basic"] = executor.submit(
                    self.se_analyzer.detect_se_attempt, video_path
                )
            
            # Collect results
            for system, future in futures.items():
                try:
                    rapid_results[system] = future.result(timeout=30)  # 30 second timeout
                except concurrent.futures.TimeoutError:
                    rapid_results[system] = {"status": "timeout", "confidence": 0.0}
                except Exception as e:
                    rapid_results[system] = {"status": "error", "error": str(e)}
        
        # Generate rapid threat assessment
        rapid_threat_level = self._calculate_rapid_threat_level(rapid_results)
        
        # Generate immediate recommendations
        immediate_recommendations = self._generate_immediate_recommendations(
            rapid_threat_level, rapid_results
        )
        
        return {
            "rapid_threat_level": rapid_threat_level.value,
            "component_results": rapid_results,
            "immediate_recommendations": immediate_recommendations,
            "full_analysis_recommended": rapid_threat_level.value in ["high", "critical"],
            "analysis_timestamp": datetime.now().isoformat()
        }
    
    def behavioral_authenticity_validation(self, video_path: str,
                                         claimed_behavior: str,
                                         validation_context: Optional[Dict] = None) -> Dict[str, Any]:
        """Validate claimed behavior against kinematic evidence"""
        
        if not self.system_available:
            return {"status": "system_unavailable"}
        
        # Analyze behavioral patterns
        behavioral_profile = self.motion_analyzer.analyze_behavioral_patterns(video_path)
        
        # Enhance with body language analysis
        body_language_analysis = self.body_language_enhancer.enhance_existing_body_language_analysis(
            video_path, {"claimed_behavior": claimed_behavior}
        )
        
        # Validate against NPRS if narrative context provided
        nprs_validation = None
        if validation_context and "narrative" in validation_context:
            nprs_validation = self.nprs_enhancer.enhance_nprs_analysis(
                video_path, validation_context["narrative"]
            )
        
        # Calculate authenticity score
        authenticity_score = self._calculate_behavioral_authenticity(
            behavioral_profile, body_language_analysis, nprs_validation, claimed_behavior
        )
        
        # Generate validation report
        validation_report = self._generate_authenticity_validation_report(
            authenticity_score, behavioral_profile, claimed_behavior
        )
        
        return {
            "authenticity_score": authenticity_score,
            "behavioral_profile": behavioral_profile,
            "body_language_analysis": body_language_analysis,
            "nprs_validation": nprs_validation,
            "validation_report": validation_report
        }
    
    def _run_component_analyses(self, video_path: str, narrative_text: Optional[str],
                              claimed_emotions: Optional[List[str]], baseline_video: Optional[str],
                              context_info: Optional[Dict]) -> Dict[str, Any]:
        """Run all component analyses with error handling"""
        
        analyses = {}
        
        # Deepfake detection
        try:
            analyses["deepfake"] = self.body_language_enhancer.detect_deepfake_movements(video_path)
        except Exception as e:
            analyses["deepfake"] = {"status": "error", "error": str(e)}
        
        # Behavioral profiling
        try:
            analyses["behavioral"] = self.motion_analyzer.analyze_behavioral_patterns(
                video_path, baseline_video
            )
        except Exception as e:
            analyses["behavioral"] = {"status": "error", "error": str(e)}
        
        # Deception analysis
        try:
            analyses["deception"] = self.motion_analyzer.detect_deception_indicators(video_path)
        except Exception as e:
            analyses["deception"] = {"status": "error", "error": str(e)}
        
        # Social engineering detection
        try:
            analyses["social_engineering"] = self.se_analyzer.detect_se_attempt(
                video_path, context_info=context_info
            )
        except Exception as e:
            analyses["social_engineering"] = {"status": "error", "error": str(e)}
        
        # NPRS enhancement (if narrative provided)
        if narrative_text:
            try:
                analyses["nprs"] = self.nprs_enhancer.enhance_nprs_analysis(
                    video_path, narrative_text, claimed_emotions=claimed_emotions
                )
            except Exception as e:
                analyses["nprs"] = {"status": "error", "error": str(e)}
        
        return analyses
    
    def _analyze_cross_system_correlations(self, component_analyses: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze correlations between different system outputs"""
        
        correlations = {}
        
        # Deepfake-Deception correlation
        if ("deepfake" in component_analyses and "deception" in component_analyses and
            "status" not in component_analyses["deepfake"] and "status" not in component_analyses["deception"]):
            
            deepfake_confidence = component_analyses["deepfake"].confidence_score
            deception_confidence = component_analyses["deception"].confidence
            
            correlation_strength = min(deepfake_confidence, deception_confidence)
            correlations["deepfake_deception"] = {
                "correlation_strength": correlation_strength,
                "assessment": "High correlation suggests synthetic content with deceptive intent" if correlation_strength > 0.7 else "Low correlation"
            }
        
        # SE-Behavioral correlation
        if ("social_engineering" in component_analyses and "behavioral" in component_analyses and
            "status" not in component_analyses["social_engineering"] and "status" not in component_analyses["behavioral"]):
            
            se_confidence = component_analyses["social_engineering"].confidence
            stress_level = component_analyses["behavioral"].stress_level
            
            # SE attempts often correlate with elevated stress
            correlation_strength = se_confidence * stress_level
            correlations["se_behavioral"] = {
                "correlation_strength": correlation_strength,
                "assessment": "SE attempt correlates with stress patterns" if correlation_strength > 0.5 else "No significant correlation"
            }
        
        # NPRS-Authenticity correlation
        if ("nprs" in component_analyses and "behavioral" in component_analyses and
            "status" not in component_analyses["nprs"] and "status" not in component_analyses["behavioral"]):
            
            narrative_consistency = component_analyses["nprs"].narrative_consistency.narrative_consistency_score if component_analyses["nprs"].narrative_consistency else 0.5
            behavioral_authenticity = component_analyses["behavioral"].authenticity_score
            
            correlation_strength = (narrative_consistency + behavioral_authenticity) / 2.0
            correlations["nprs_authenticity"] = {
                "correlation_strength": correlation_strength,
                "assessment": "Strong narrative-behavioral alignment" if correlation_strength > 0.7 else "Potential inconsistencies detected"
            }
        
        return correlations
    
    def _generate_unified_threat_profile(self, component_analyses: Dict[str, Any],
                                       cross_correlations: Dict[str, Any]) -> KinematicThreatProfile:
        """Generate unified threat profile from all analyses"""
        
        # Extract key metrics from component analyses
        metrics = self._extract_unified_metrics(component_analyses)
        
        # Calculate overall threat level
        threat_level = self._calculate_threat_level(metrics, cross_correlations)
        
        # Identify primary concerns
        primary_concerns = self._identify_primary_concerns(component_analyses, metrics)
        
        # Calculate confidence score
        confidence_score = self._calculate_unified_confidence(component_analyses)
        
        # Generate recommendations
        immediate_actions = self._generate_immediate_actions(threat_level, primary_concerns)
        investigation_priorities = self._generate_investigation_priorities(component_analyses, metrics)
        countermeasures = self._generate_unified_countermeasures(component_analyses, threat_level)
        
        return KinematicThreatProfile(
            threat_level=threat_level,
            primary_concerns=primary_concerns,
            confidence_score=confidence_score,
            deepfake_assessment=component_analyses.get("deepfake"),
            behavioral_profile=component_analyses.get("behavioral"),
            deception_analysis=component_analyses.get("deception"),
            se_assessment=component_analyses.get("social_engineering"),
            narrative_validation=component_analyses.get("nprs"),
            authenticity_score=metrics.get("authenticity_score", 0.5),
            deception_probability=metrics.get("deception_probability", 0.0),
            manipulation_risk=metrics.get("manipulation_risk", 0.0),
            behavioral_consistency=metrics.get("behavioral_consistency", 0.5),
            immediate_actions=immediate_actions,
            investigation_priorities=investigation_priorities,
            countermeasures=countermeasures
        )
    
    def _extract_unified_metrics(self, component_analyses: Dict[str, Any]) -> Dict[str, float]:
        """Extract and normalize metrics from all component analyses"""
        
        metrics = {}
        
        # Authenticity score (from multiple sources)
        authenticity_scores = []
        if "behavioral" in component_analyses and "status" not in component_analyses["behavioral"]:
            authenticity_scores.append(component_analyses["behavioral"].authenticity_score)
        if "nprs" in component_analyses and "status" not in component_analyses["nprs"]:
            if component_analyses["nprs"].narrative_consistency:
                authenticity_scores.append(component_analyses["nprs"].narrative_consistency.authenticity_validation)
        
        metrics["authenticity_score"] = np.mean(authenticity_scores) if authenticity_scores else 0.5
        
        # Deception probability (from multiple sources)
        deception_probs = []
        if "behavioral" in component_analyses and "status" not in component_analyses["behavioral"]:
            deception_probs.append(component_analyses["behavioral"].deception_probability)
        if "deception" in component_analyses and "status" not in component_analyses["deception"]:
            deception_probs.append(component_analyses["deception"].confidence if component_analyses["deception"].deception_detected else 0.0)
        
        metrics["deception_probability"] = np.mean(deception_probs) if deception_probs else 0.0
        
        # Manipulation risk (SE + deepfake indicators)
        manipulation_risk = 0.0
        if "social_engineering" in component_analyses and "status" not in component_analyses["social_engineering"]:
            manipulation_risk += component_analyses["social_engineering"].confidence * 0.6
        if "deepfake" in component_analyses and "status" not in component_analyses["deepfake"]:
            manipulation_risk += component_analyses["deepfake"].confidence_score * 0.4
        
        metrics["manipulation_risk"] = min(1.0, manipulation_risk)
        
        # Behavioral consistency
        consistency_scores = []
        if "nprs" in component_analyses and "status" not in component_analyses["nprs"]:
            if component_analyses["nprs"].narrative_consistency:
                consistency_scores.append(component_analyses["nprs"].narrative_consistency.behavioral_narrative_alignment)
        if "behavioral" in component_analyses and "status" not in component_analyses["behavioral"]:
            # Use inverse of stress as proxy for consistency
            consistency_scores.append(1.0 - component_analyses["behavioral"].stress_level)
        
        metrics["behavioral_consistency"] = np.mean(consistency_scores) if consistency_scores else 0.5
        
        return metrics
    
    def _calculate_threat_level(self, metrics: Dict[str, float], 
                              cross_correlations: Dict[str, Any]) -> ThreatLevel:
        """Calculate overall threat level from unified metrics"""
        
        # Weight different threat indicators
        threat_score = (
            (1.0 - metrics.get("authenticity_score", 0.5)) * 0.3 +  # Low authenticity = threat
            metrics.get("deception_probability", 0.0) * 0.3 +       # High deception = threat
            metrics.get("manipulation_risk", 0.0) * 0.25 +          # High manipulation = threat
            (1.0 - metrics.get("behavioral_consistency", 0.5)) * 0.15  # Low consistency = threat
        )
        
        # Apply correlation bonuses
        for correlation_name, correlation_data in cross_correlations.items():
            correlation_strength = correlation_data.get("correlation_strength", 0.0)
            if correlation_strength > 0.7:
                threat_score += 0.1  # Bonus for strong negative correlations
        
        # Clamp and convert to threat level
        threat_score = max(0.0, min(1.0, threat_score))
        
        if threat_score >= self.threat_thresholds["critical"]:
            return ThreatLevel.CRITICAL
        elif threat_score >= self.threat_thresholds["high"]:
            return ThreatLevel.HIGH
        elif threat_score >= self.threat_thresholds["moderate"]:
            return ThreatLevel.MODERATE
        elif threat_score >= self.threat_thresholds["low"]:
            return ThreatLevel.LOW
        else:
            return ThreatLevel.MINIMAL
    
    def _generate_executive_summary(self, threat_profile: KinematicThreatProfile,
                                  component_analyses: Dict[str, Any]) -> Tuple[str, List[str]]:
        """Generate executive summary and key findings"""
        
        # Executive summary
        summary = f"""
        Kinematic Intelligence Assessment - Threat Level: {threat_profile.threat_level.value.upper()}
        
        Overall Assessment: {len(threat_profile.primary_concerns)} primary concerns identified with {threat_profile.confidence_score:.1%} confidence.
        Authenticity Score: {threat_profile.authenticity_score:.1%} | Deception Probability: {threat_profile.deception_probability:.1%}
        Manipulation Risk: {threat_profile.manipulation_risk:.1%} | Behavioral Consistency: {threat_profile.behavioral_consistency:.1%}
        
        Primary Concerns: {', '.join(threat_profile.primary_concerns[:3])}
        Immediate Actions Required: {len(threat_profile.immediate_actions)}
        """
        
        # Key findings
        key_findings = []
        
        # Deepfake findings
        if (threat_profile.deepfake_assessment and 
            hasattr(threat_profile.deepfake_assessment, 'is_synthetic') and 
            threat_profile.deepfake_assessment.is_synthetic):
            key_findings.append(f"Synthetic content detected with {threat_profile.deepfake_assessment.confidence_score:.1%} confidence")
        
        # Deception findings
        if (threat_profile.deception_analysis and 
            hasattr(threat_profile.deception_analysis, 'deception_detected') and 
            threat_profile.deception_analysis.deception_detected):
            key_findings.append(f"Deceptive behavior detected: {threat_profile.deception_analysis.deception_type.value if threat_profile.deception_analysis.deception_type else 'unspecified'}")
        
        # SE findings
        if (threat_profile.se_assessment and 
            hasattr(threat_profile.se_assessment, 'se_detected') and 
            threat_profile.se_assessment.se_detected):
            key_findings.append(f"Social engineering attempt detected: {threat_profile.se_assessment.manipulation_type.value if threat_profile.se_assessment.manipulation_type else 'unspecified'}")
        
        # Behavioral findings
        if threat_profile.behavioral_profile:
            stress_level = getattr(threat_profile.behavioral_profile, 'stress_level', 0)
            if stress_level > 0.7:
                key_findings.append(f"Elevated stress levels detected ({stress_level:.1%})")
        
        # NPRS findings
        if (threat_profile.narrative_validation and 
            threat_profile.narrative_validation.narrative_consistency and
            threat_profile.narrative_validation.narrative_consistency.narrative_consistency_score < 0.5):
            key_findings.append("Narrative inconsistencies detected through kinematic analysis")
        
        return summary.strip(), key_findings
    
    def _fallback_intelligence_report(self, video_path: str) -> KinematicIntelligenceReport:
        """Fallback report when kinematic framework unavailable"""
        
        return KinematicIntelligenceReport(
            analysis_id="fallback_analysis",
            timestamp=datetime.now(),
            video_sources=[video_path],
            analysis_scope=AnalysisScope.BASIC_VALIDATION,
            executive_summary="Kinematic framework unavailable - analysis could not be performed",
            key_findings=["System unavailable"],
            risk_assessment="Cannot assess risk without kinematic analysis",
            threat_profile=KinematicThreatProfile(
                threat_level=ThreatLevel.MODERATE,  # Conservative assessment
                primary_concerns=["Analysis system unavailable"],
                confidence_score=0.0,
                deepfake_assessment=None,
                behavioral_profile=None,
                deception_analysis=None,
                se_assessment=None,
                narrative_validation=None,
                authenticity_score=0.5,
                deception_probability=0.5,
                manipulation_risk=0.5,
                behavioral_consistency=0.5,
                immediate_actions=["Restore kinematic analysis capability"],
                investigation_priorities=["System diagnostics"],
                countermeasures=["Manual verification required"]
            ),
            component_analyses={"status": "system_unavailable"},
            cross_system_correlations={},
            actionable_intelligence=["Kinematic analysis system requires restoration"],
            confidence_assessment="No confidence - system unavailable",
            validation_requirements=["Manual analysis required"]
        )

def example_unified_kinematic_analysis():
    """Example usage of unified kinematic intelligence hub"""
    
    hub = UnifiedKinematicIntelligenceHub()
    
    # Comprehensive threat assessment
    threat_report = hub.comprehensive_threat_assessment(
        video_path="suspicious_video.mp4",
        narrative_text="I am completely honest and have nothing to hide.",
        claimed_emotions=["confidence", "honesty"]
    )
    
    print("Kinematic Intelligence Report:")
    print(f"  Analysis ID: {threat_report.analysis_id}")
    print(f"  Threat Level: {threat_report.threat_profile.threat_level.value}")
    print(f"  Confidence: {threat_report.threat_profile.confidence_score:.3f}")
    print(f"  Primary Concerns: {threat_report.threat_profile.primary_concerns[:2]}")
    print(f"  Key Findings: {threat_report.key_findings[:2]}")
    
    # Rapid screening
    rapid_result = hub.rapid_threat_screening("urgent_video.mp4")
    
    print(f"\nRapid Screening:")
    print(f"  Threat Level: {rapid_result['rapid_threat_level']}")
    print(f"  Full Analysis Recommended: {rapid_result['full_analysis_recommended']}")

if __name__ == "__main__":
    example_unified_kinematic_analysis()