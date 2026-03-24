"""
Logical Reasoning - Comprehensive Integration System
Unified logical reasoning analysis coordinator and integration framework.

This module provides comprehensive logical reasoning analysis by integrating:
- Fallacy detection and classification capabilities
- Argument structure analysis and evaluation
- Reasoning validation and consistency checking
- Educational feedback and improvement recommendations
- Cross-system correlation and unified reporting
- Academic and professional reasoning assessment
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union, Set
from datetime import datetime
from enum import Enum
import re
import uuid
import math
import json
from collections import Counter, defaultdict

# Import the component systems
from .fallacy_detection import FallacyDetectionEngine, FallacyInstance, FallacyType, SeverityLevel
from .argument_structure import ArgumentStructureAnalyzer, ArgumentStructure, ArgumentType, ArgumentStrength
from .reasoning_validator import ReasoningValidator, ReasoningValidationResult, ReasoningStrength, LogicalError


class ReasoningQuality(Enum):
    """Overall reasoning quality levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    SATISFACTORY = "satisfactory"
    NEEDS_IMPROVEMENT = "needs_improvement"
    POOR = "poor"
    UNACCEPTABLE = "unacceptable"


class AnalysisScope(Enum):
    """Scope of logical reasoning analysis"""
    COMPREHENSIVE = "comprehensive"
    FALLACY_FOCUSED = "fallacy_focused"
    STRUCTURE_FOCUSED = "structure_focused"
    VALIDITY_FOCUSED = "validity_focused"
    EDUCATIONAL = "educational"
    QUICK_ASSESSMENT = "quick_assessment"


class ImprovementPriority(Enum):
    """Priority levels for improvements"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    OPTIONAL = "optional"


@dataclass
class ReasoningInsight:
    """Cross-system reasoning insight"""
    insight_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Insight details
    insight_type: str = ""
    description: str = ""
    supporting_evidence: List[str] = field(default_factory=list)
    confidence: float = 0.0
    
    # Cross-system correlations
    fallacy_correlation: List[str] = field(default_factory=list)
    structure_correlation: List[str] = field(default_factory=list)
    validation_correlation: List[str] = field(default_factory=list)
    
    # Improvement implications
    improvement_suggestions: List[str] = field(default_factory=list)
    priority: ImprovementPriority = ImprovementPriority.MEDIUM


@dataclass
class CrossSystemCorrelation:
    """Correlation between different analysis systems"""
    correlation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Systems involved
    primary_system: str = ""
    secondary_systems: List[str] = field(default_factory=list)
    
    # Correlation details
    correlation_type: str = ""
    strength: float = 0.0
    description: str = ""
    
    # Findings
    consistent_findings: List[str] = field(default_factory=list)
    conflicting_findings: List[str] = field(default_factory=list)
    complementary_insights: List[str] = field(default_factory=list)


@dataclass
class UnifiedAssessment:
    """Unified assessment across all reasoning dimensions"""
    assessment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Overall scores
    overall_reasoning_quality: ReasoningQuality = ReasoningQuality.SATISFACTORY
    composite_score: float = 0.0
    
    # Dimension scores
    fallacy_score: float = 0.0
    structure_score: float = 0.0
    validity_score: float = 0.0
    consistency_score: float = 0.0
    
    # Weighted assessment
    dimension_weights: Dict[str, float] = field(default_factory=dict)
    weighted_scores: Dict[str, float] = field(default_factory=dict)
    
    # Confidence metrics
    assessment_confidence: float = 0.0
    reliability_indicators: Dict[str, float] = field(default_factory=dict)


@dataclass
class IntegratedImprovementPlan:
    """Comprehensive improvement plan across all systems"""
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Priority structure
    critical_improvements: List[str] = field(default_factory=list)
    high_priority_improvements: List[str] = field(default_factory=list)
    medium_priority_improvements: List[str] = field(default_factory=list)
    low_priority_improvements: List[str] = field(default_factory=list)
    
    # System-specific plans
    fallacy_improvement_plan: Dict[str, Any] = field(default_factory=dict)
    structure_improvement_plan: Dict[str, Any] = field(default_factory=dict)
    validation_improvement_plan: Dict[str, Any] = field(default_factory=dict)
    
    # Integrated strategies
    cross_cutting_strategies: List[str] = field(default_factory=list)
    sequential_steps: List[str] = field(default_factory=list)
    practice_recommendations: List[str] = field(default_factory=list)
    
    # Educational content
    key_principles: List[str] = field(default_factory=list)
    learning_resources: List[str] = field(default_factory=list)
    skill_development_areas: List[str] = field(default_factory=list)


@dataclass
class ComprehensiveAnalysisResult:
    """Comprehensive logical reasoning analysis result"""
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analyzed_text: str = ""
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    analysis_scope: AnalysisScope = AnalysisScope.COMPREHENSIVE
    
    # Component analysis results
    fallacy_analysis_id: Optional[str] = None
    structure_analysis_id: Optional[str] = None
    validation_analysis_id: Optional[str] = None
    
    # Cross-system insights
    reasoning_insights: List[ReasoningInsight] = field(default_factory=list)
    cross_system_correlations: List[CrossSystemCorrelation] = field(default_factory=list)
    
    # Unified assessment
    unified_assessment: UnifiedAssessment = field(default_factory=UnifiedAssessment)
    
    # Comprehensive findings
    key_strengths: List[str] = field(default_factory=list)
    key_weaknesses: List[str] = field(default_factory=list)
    surprising_findings: List[str] = field(default_factory=list)
    
    # Improvement planning
    integrated_improvement_plan: IntegratedImprovementPlan = field(default_factory=IntegratedImprovementPlan)
    
    # Educational recommendations
    educational_focus_areas: List[str] = field(default_factory=list)
    skill_development_priorities: List[str] = field(default_factory=list)
    practice_exercises: List[str] = field(default_factory=list)
    
    # Reporting and communication
    executive_summary: str = ""
    detailed_findings: Dict[str, Any] = field(default_factory=dict)
    recommendations_summary: str = ""
    
    # Analysis metadata
    confidence_indicators: Dict[str, float] = field(default_factory=dict)
    analysis_limitations: List[str] = field(default_factory=list)
    methodology_notes: str = ""


class LogicalReasoningIntegrator:
    """
    Comprehensive logical reasoning analysis system
    """
    
    def __init__(self):
        self.integrator_name = "LogicalReasoningIntegrator"
        self.version = "1.0.0"
        
        # Initialize component systems
        self.fallacy_detector = FallacyDetectionEngine()
        self.structure_analyzer = ArgumentStructureAnalyzer()
        self.reasoning_validator = ReasoningValidator()
        
        # Analysis results storage
        self.comprehensive_results: Dict[str, ComprehensiveAnalysisResult] = {}
        
        # Integration knowledge base
        self.correlation_patterns = self._initialize_correlation_patterns()
        self.insight_generators = self._initialize_insight_generators()
        self.assessment_criteria = self._initialize_assessment_criteria()
        
        # Weighting schemes for different analysis types
        self.standard_weights = {
            'fallacy_detection': 0.25,
            'structure_analysis': 0.30,
            'validity_checking': 0.30,
            'consistency_checking': 0.15
        }
        
        self.educational_weights = {
            'fallacy_detection': 0.35,
            'structure_analysis': 0.25,
            'validity_checking': 0.25,
            'consistency_checking': 0.15
        }
        
        # Quality thresholds
        self.quality_thresholds = {
            ReasoningQuality.EXCELLENT: 0.9,
            ReasoningQuality.GOOD: 0.75,
            ReasoningQuality.SATISFACTORY: 0.6,
            ReasoningQuality.NEEDS_IMPROVEMENT: 0.45,
            ReasoningQuality.POOR: 0.25,
            ReasoningQuality.UNACCEPTABLE: 0.0
        }
        
    def analyze_logical_reasoning(self, analysis_request: Dict[str, Any]) -> str:
        """
        Perform comprehensive logical reasoning analysis
        
        Args:
            analysis_request: Analysis parameters and text
            
        Returns:
            str: Analysis result ID
        """
        # Create comprehensive result
        result = ComprehensiveAnalysisResult(
            analyzed_text=analysis_request.get('text', ''),
            analysis_scope=AnalysisScope(analysis_request.get('scope', 'comprehensive')),
            methodology_notes=analysis_request.get('context', '')
        )
        
        # Determine analysis components based on scope
        components = self._determine_analysis_components(result.analysis_scope)
        
        # Run component analyses
        if 'fallacy_detection' in components:
            result.fallacy_analysis_id = self._run_fallacy_analysis(result.analyzed_text)
            
        if 'structure_analysis' in components:
            result.structure_analysis_id = self._run_structure_analysis(result.analyzed_text)
            
        if 'validation_analysis' in components:
            result.validation_analysis_id = self._run_validation_analysis(result.analyzed_text)
        
        # Generate cross-system insights
        result.reasoning_insights = self._generate_reasoning_insights(result)
        
        # Identify cross-system correlations
        result.cross_system_correlations = self._identify_cross_system_correlations(result)
        
        # Create unified assessment
        result.unified_assessment = self._create_unified_assessment(result)
        
        # Identify key findings
        result.key_strengths = self._identify_key_strengths(result)
        result.key_weaknesses = self._identify_key_weaknesses(result)
        result.surprising_findings = self._identify_surprising_findings(result)
        
        # Generate integrated improvement plan
        result.integrated_improvement_plan = self._generate_integrated_improvement_plan(result)
        
        # Add educational recommendations
        result = self._add_educational_recommendations(result)
        
        # Generate summaries and reports
        result.executive_summary = self._generate_executive_summary(result)
        result.detailed_findings = self._generate_detailed_findings(result)
        result.recommendations_summary = self._generate_recommendations_summary(result)
        
        # Calculate confidence indicators
        result.confidence_indicators = self._calculate_confidence_indicators(result)
        
        self.comprehensive_results[result.analysis_id] = result
        return result.analysis_id
    
    def compare_reasoning_analyses(self, analysis_ids: List[str]) -> Dict[str, Any]:
        """
        Compare reasoning quality across multiple analyses
        
        Args:
            analysis_ids: List of analysis IDs to compare
            
        Returns:
            Dict: Comparative analysis
        """
        analyses = [self.comprehensive_results[aid] for aid in analysis_ids 
                   if aid in self.comprehensive_results]
        
        if len(analyses) < 2:
            raise ValueError("At least 2 analyses required for comparison")
            
        comparison = {
            'quality_ranking': self._rank_by_quality(analyses),
            'dimension_comparison': self._compare_dimensions(analyses),
            'improvement_trajectories': self._analyze_improvement_trajectories(analyses),
            'best_practices_identified': self._identify_best_practices(analyses),
            'common_weaknesses': self._identify_common_weaknesses_across_analyses(analyses),
            'relative_strengths': self._identify_relative_strengths(analyses),
            'recommendation_synthesis': self._synthesize_recommendations(analyses)
        }
        
        return comparison
    
    def generate_educational_curriculum(self, analysis_ids: List[str]) -> Dict[str, Any]:
        """
        Generate educational curriculum based on analysis results
        
        Args:
            analysis_ids: Analyses to base curriculum on
            
        Returns:
            Dict: Educational curriculum
        """
        analyses = [self.comprehensive_results[aid] for aid in analysis_ids 
                   if aid in self.comprehensive_results]
        
        curriculum = {
            'foundational_concepts': self._identify_foundational_concepts(analyses),
            'skill_progression': self._design_skill_progression(analyses),
            'practice_modules': self._design_practice_modules(analyses),
            'assessment_framework': self._design_assessment_framework(analyses),
            'remediation_strategies': self._design_remediation_strategies(analyses),
            'advanced_challenges': self._design_advanced_challenges(analyses)
        }
        
        return curriculum
    
    def analyze_reasoning_patterns(self, analysis_id: str) -> Dict[str, Any]:
        """
        Analyze reasoning patterns in comprehensive analysis
        
        Args:
            analysis_id: Analysis to examine
            
        Returns:
            Dict: Pattern analysis
        """
        if analysis_id not in self.comprehensive_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.comprehensive_results[analysis_id]
        
        patterns = {
            'logical_patterns': self._identify_logical_patterns(result),
            'error_patterns': self._identify_error_patterns(result),
            'strength_patterns': self._identify_strength_patterns(result),
            'consistency_patterns': self._identify_consistency_patterns(result),
            'improvement_patterns': self._identify_improvement_patterns(result),
            'learning_patterns': self._identify_learning_patterns(result)
        }
        
        return patterns
    
    def generate_comprehensive_report(self, analysis_id: str,
                                   report_specifications: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive logical reasoning report
        
        Args:
            analysis_id: Analysis to report on
            report_specifications: Report requirements
            
        Returns:
            Dict: Comprehensive report
        """
        if analysis_id not in self.comprehensive_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.comprehensive_results[analysis_id]
        
        report = {
            'executive_summary': self._generate_comprehensive_executive_summary(result),
            'analysis_overview': self._generate_analysis_overview(result),
            'fallacy_analysis_section': self._generate_fallacy_report_section(result),
            'structure_analysis_section': self._generate_structure_report_section(result),
            'validation_analysis_section': self._generate_validation_report_section(result),
            'cross_system_insights': self._generate_insights_report_section(result),
            'unified_assessment_section': self._generate_assessment_report_section(result),
            'improvement_plan_section': self._generate_improvement_report_section(result),
            'educational_recommendations': self._generate_educational_report_section(result),
            'methodology_appendix': self._generate_methodology_report_section(),
            'technical_details': self._generate_technical_details_section(result)
        }
        
        return report
    
    def export_analysis_data(self, analysis_id: str,
                           export_format: str = 'json') -> Union[str, Dict[str, Any]]:
        """
        Export analysis data in specified format
        
        Args:
            analysis_id: Analysis to export
            export_format: Format for export (json, csv, xml)
            
        Returns:
            Exported data
        """
        if analysis_id not in self.comprehensive_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.comprehensive_results[analysis_id]
        
        if export_format.lower() == 'json':
            return self._export_to_json(result)
        elif export_format.lower() == 'csv':
            return self._export_to_csv(result)
        elif export_format.lower() == 'xml':
            return self._export_to_xml(result)
        else:
            raise ValueError(f"Unsupported export format: {export_format}")
    
    # Private integration methods
    def _initialize_correlation_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize cross-system correlation patterns"""
        
        return {
            'fallacy_structure_correlation': {
                'description': 'Fallacies often indicate structural weaknesses',
                'strength_indicators': ['weak_premises', 'invalid_inferences', 'missing_connections'],
                'confidence_boost': 0.2
            },
            'structure_validation_correlation': {
                'description': 'Poor structure leads to validity issues',
                'strength_indicators': ['unclear_premises', 'weak_conclusions', 'logical_gaps'],
                'confidence_boost': 0.25
            },
            'fallacy_validation_correlation': {
                'description': 'Fallacies indicate validation problems',
                'strength_indicators': ['invalid_rules', 'poor_inferences', 'consistency_issues'],
                'confidence_boost': 0.15
            }
        }
    
    def _initialize_insight_generators(self) -> Dict[str, callable]:
        """Initialize insight generation functions"""
        
        return {
            'cross_validation_insights': self._generate_cross_validation_insights,
            'pattern_recognition_insights': self._generate_pattern_recognition_insights,
            'improvement_correlation_insights': self._generate_improvement_correlation_insights,
            'educational_insights': self._generate_educational_insights
        }
    
    def _initialize_assessment_criteria(self) -> Dict[str, Dict[str, Any]]:
        """Initialize unified assessment criteria"""
        
        return {
            'logical_accuracy': {
                'weight': 0.3,
                'components': ['validity', 'soundness', 'consistency'],
                'threshold': 0.7
            },
            'structural_quality': {
                'weight': 0.25,
                'components': ['clarity', 'completeness', 'coherence'],
                'threshold': 0.65
            },
            'error_minimization': {
                'weight': 0.25,
                'components': ['fallacy_avoidance', 'consistency_maintenance'],
                'threshold': 0.75
            },
            'educational_value': {
                'weight': 0.2,
                'components': ['learning_potential', 'improvement_clarity'],
                'threshold': 0.6
            }
        }
    
    def _determine_analysis_components(self, scope: AnalysisScope) -> List[str]:
        """Determine which analysis components to run"""
        
        scope_mappings = {
            AnalysisScope.COMPREHENSIVE: ['fallacy_detection', 'structure_analysis', 'validation_analysis'],
            AnalysisScope.FALLACY_FOCUSED: ['fallacy_detection'],
            AnalysisScope.STRUCTURE_FOCUSED: ['structure_analysis', 'validation_analysis'],
            AnalysisScope.VALIDITY_FOCUSED: ['validation_analysis'],
            AnalysisScope.EDUCATIONAL: ['fallacy_detection', 'structure_analysis', 'validation_analysis'],
            AnalysisScope.QUICK_ASSESSMENT: ['fallacy_detection', 'structure_analysis']
        }
        
        return scope_mappings.get(scope, ['fallacy_detection', 'structure_analysis', 'validation_analysis'])
    
    def _run_fallacy_analysis(self, text: str) -> str:
        """Run fallacy detection analysis"""
        
        return self.fallacy_detector.analyze_text_for_fallacies({
            'text': text,
            'context': 'Integrated logical reasoning analysis'
        })
    
    def _run_structure_analysis(self, text: str) -> str:
        """Run argument structure analysis"""
        
        return self.structure_analyzer.analyze_argument_structure({
            'text': text,
            'context': 'Integrated logical reasoning analysis'
        })
    
    def _run_validation_analysis(self, text: str) -> str:
        """Run reasoning validation analysis"""
        
        return self.reasoning_validator.validate_reasoning({
            'text': text,
            'context': 'Integrated logical reasoning analysis'
        })
    
    def _generate_reasoning_insights(self, result: ComprehensiveAnalysisResult) -> List[ReasoningInsight]:
        """Generate cross-system reasoning insights"""
        
        insights = []
        
        for generator_name, generator_func in self.insight_generators.items():
            generated_insights = generator_func(result)
            insights.extend(generated_insights)
            
        return insights
    
    def _generate_cross_validation_insights(self, result: ComprehensiveAnalysisResult) -> List[ReasoningInsight]:
        """Generate insights from cross-validation between systems"""
        
        insights = []
        
        # Get component results
        fallacy_result = None
        structure_result = None
        validation_result = None
        
        if result.fallacy_analysis_id:
            fallacy_result = self.fallacy_detector.analysis_results.get(result.fallacy_analysis_id)
        if result.structure_analysis_id:
            structure_result = self.structure_analyzer.analysis_results.get(result.structure_analysis_id)
        if result.validation_analysis_id:
            validation_result = self.reasoning_validator.validation_results.get(result.validation_analysis_id)
        
        # Cross-validate findings
        if fallacy_result and structure_result:
            # Check if fallacies correlate with structural weaknesses
            fallacy_count = fallacy_result.total_fallacies
            if structure_result.identified_arguments:
                weak_arguments = sum(1 for arg in structure_result.identified_arguments 
                                   if arg.strength in [ArgumentStrength.WEAK, ArgumentStrength.VERY_WEAK])
                
                if fallacy_count > 0 and weak_arguments > 0:
                    insight = ReasoningInsight(
                        insight_type="cross_validation",
                        description="Fallacies correlate with weak argument structures",
                        supporting_evidence=[f"{fallacy_count} fallacies detected", 
                                           f"{weak_arguments} weak arguments identified"],
                        confidence=0.8,
                        fallacy_correlation=[result.fallacy_analysis_id],
                        structure_correlation=[result.structure_analysis_id],
                        priority=ImprovementPriority.HIGH
                    )
                    insights.append(insight)
        
        return insights
    
    def _identify_cross_system_correlations(self, result: ComprehensiveAnalysisResult) -> List[CrossSystemCorrelation]:
        """Identify correlations between analysis systems"""
        
        correlations = []
        
        # Analyze correlations based on patterns
        for pattern_name, pattern_data in self.correlation_patterns.items():
            correlation = self._assess_correlation_pattern(pattern_name, pattern_data, result)
            if correlation:
                correlations.append(correlation)
                
        return correlations
    
    def _assess_correlation_pattern(self, pattern_name: str, pattern_data: Dict[str, Any],
                                  result: ComprehensiveAnalysisResult) -> Optional[CrossSystemCorrelation]:
        """Assess a specific correlation pattern"""
        
        # Get results for correlation assessment
        systems_data = self._gather_systems_data(result)
        
        # Look for correlation indicators
        correlation_strength = 0.0
        consistent_findings = []
        
        for indicator in pattern_data.get('strength_indicators', []):
            if self._check_correlation_indicator(indicator, systems_data):
                correlation_strength += 0.2
                consistent_findings.append(f"Found indicator: {indicator}")
                
        if correlation_strength >= 0.4:  # Minimum correlation threshold
            correlation = CrossSystemCorrelation(
                primary_system=pattern_name.split('_')[0],
                secondary_systems=[pattern_name.split('_')[1]],
                correlation_type=pattern_name,
                strength=correlation_strength,
                description=pattern_data['description'],
                consistent_findings=consistent_findings
            )
            return correlation
            
        return None
    
    def _create_unified_assessment(self, result: ComprehensiveAnalysisResult) -> UnifiedAssessment:
        """Create unified assessment across all systems"""
        
        assessment = UnifiedAssessment()
        
        # Get component scores
        scores = self._gather_component_scores(result)
        
        # Determine weights based on analysis scope
        if result.analysis_scope == AnalysisScope.EDUCATIONAL:
            weights = self.educational_weights
        else:
            weights = self.standard_weights
            
        assessment.dimension_weights = weights
        
        # Calculate weighted scores
        assessment.fallacy_score = scores.get('fallacy_score', 0.0)
        assessment.structure_score = scores.get('structure_score', 0.0)
        assessment.validity_score = scores.get('validity_score', 0.0)
        assessment.consistency_score = scores.get('consistency_score', 0.0)
        
        # Calculate composite score
        composite = 0.0
        if assessment.fallacy_score > 0:
            composite += assessment.fallacy_score * weights.get('fallacy_detection', 0)
        if assessment.structure_score > 0:
            composite += assessment.structure_score * weights.get('structure_analysis', 0)
        if assessment.validity_score > 0:
            composite += assessment.validity_score * weights.get('validity_checking', 0)
        if assessment.consistency_score > 0:
            composite += assessment.consistency_score * weights.get('consistency_checking', 0)
            
        assessment.composite_score = composite
        
        # Determine overall quality
        assessment.overall_reasoning_quality = self._determine_reasoning_quality(composite)
        
        # Calculate confidence
        assessment.assessment_confidence = self._calculate_assessment_confidence(result)
        
        return assessment
    
    def _determine_reasoning_quality(self, composite_score: float) -> ReasoningQuality:
        """Determine overall reasoning quality from composite score"""
        
        for quality, threshold in self.quality_thresholds.items():
            if composite_score >= threshold:
                return quality
                
        return ReasoningQuality.UNACCEPTABLE
    
    def _generate_integrated_improvement_plan(self, result: ComprehensiveAnalysisResult) -> IntegratedImprovementPlan:
        """Generate comprehensive improvement plan"""
        
        plan = IntegratedImprovementPlan()
        
        # Gather improvement suggestions from all systems
        all_suggestions = self._gather_all_improvement_suggestions(result)
        
        # Prioritize improvements
        plan.critical_improvements = self._filter_by_priority(all_suggestions, ImprovementPriority.CRITICAL)
        plan.high_priority_improvements = self._filter_by_priority(all_suggestions, ImprovementPriority.HIGH)
        plan.medium_priority_improvements = self._filter_by_priority(all_suggestions, ImprovementPriority.MEDIUM)
        plan.low_priority_improvements = self._filter_by_priority(all_suggestions, ImprovementPriority.LOW)
        
        # Create system-specific plans
        if result.fallacy_analysis_id:
            plan.fallacy_improvement_plan = self._create_fallacy_improvement_plan(result)
        if result.structure_analysis_id:
            plan.structure_improvement_plan = self._create_structure_improvement_plan(result)
        if result.validation_analysis_id:
            plan.validation_improvement_plan = self._create_validation_improvement_plan(result)
            
        # Generate cross-cutting strategies
        plan.cross_cutting_strategies = self._generate_cross_cutting_strategies(result)
        
        # Create sequential steps
        plan.sequential_steps = self._create_sequential_improvement_steps(plan)
        
        return plan
    
    def _gather_component_scores(self, result: ComprehensiveAnalysisResult) -> Dict[str, float]:
        """Gather scores from all component analyses"""
        
        scores = {}
        
        # Fallacy detection scores
        if result.fallacy_analysis_id:
            fallacy_result = self.fallacy_detector.analysis_results.get(result.fallacy_analysis_id)
            if fallacy_result:
                scores['fallacy_score'] = fallacy_result.reasoning_quality_score
                
        # Structure analysis scores
        if result.structure_analysis_id:
            structure_result = self.structure_analyzer.analysis_results.get(result.structure_analysis_id)
            if structure_result:
                scores['structure_score'] = structure_result.overall_argument_quality
                
        # Validation scores
        if result.validation_analysis_id:
            validation_result = self.reasoning_validator.validation_results.get(result.validation_analysis_id)
            if validation_result:
                scores['validity_score'] = validation_result.logical_quality_score
                scores['consistency_score'] = validation_result.reasoning_coherence_score
                
        return scores
    
    def _generate_executive_summary(self, result: ComprehensiveAnalysisResult) -> str:
        """Generate executive summary"""
        
        quality = result.unified_assessment.overall_reasoning_quality.value.replace('_', ' ').title()
        score = result.unified_assessment.composite_score
        
        summary = f"""
COMPREHENSIVE LOGICAL REASONING ANALYSIS SUMMARY

Overall Assessment: {quality} (Score: {score:.3f}/1.0)

Text Analysis: {len(result.analyzed_text.split())} words examined
Analysis Scope: {result.analysis_scope.value.replace('_', ' ').title()}

Key Findings:
• {len(result.key_strengths)} major strengths identified
• {len(result.key_weaknesses)} areas requiring improvement
• {len(result.reasoning_insights)} cross-system insights generated

Primary Recommendations:
• {len(result.integrated_improvement_plan.critical_improvements)} critical improvements needed
• {len(result.integrated_improvement_plan.high_priority_improvements)} high-priority actions identified

Analysis Confidence: {result.unified_assessment.assessment_confidence:.2f}/1.0
        """
        
        return summary.strip()


def main():
    """Demonstration of comprehensive logical reasoning integration system"""
    
    print("=== Logical Reasoning - Comprehensive Integration System ===\n")
    
    # Initialize integrator
    integrator = LogicalReasoningIntegrator()
    
    # Test complex reasoning with multiple issues
    test_reasoning = """
    Everyone knows that climate change is a hoax. Scientists can't be trusted because 
    they're just trying to get funding for their research. All environmental regulations 
    hurt the economy, and we can't afford to damage our economic growth. 
    
    If we implement carbon taxes, then businesses will leave the country. 
    We implemented some environmental policies, and unemployment went up. 
    Therefore, environmental policies cause unemployment.
    
    Either we choose economic growth or environmental protection - we can't have both. 
    Since people need jobs more than polar bears need ice, we should prioritize the economy.
    """
    
    # Perform comprehensive analysis
    analysis_id = integrator.analyze_logical_reasoning({
        'text': test_reasoning,
        'scope': 'comprehensive',
        'context': 'Climate change policy argument analysis'
    })
    
    result = integrator.comprehensive_results[analysis_id]
    
    print(f"Analysis completed: {analysis_id}")
    print(f"Overall reasoning quality: {result.unified_assessment.overall_reasoning_quality.value}")
    print(f"Composite score: {result.unified_assessment.composite_score:.3f}")
    
    print(f"\nDimension Scores:")
    print(f"  Fallacy score: {result.unified_assessment.fallacy_score:.3f}")
    print(f"  Structure score: {result.unified_assessment.structure_score:.3f}")
    print(f"  Validity score: {result.unified_assessment.validity_score:.3f}")
    print(f"  Consistency score: {result.unified_assessment.consistency_score:.3f}")
    
    print(f"\nKey Insights ({len(result.reasoning_insights)}):")
    for insight in result.reasoning_insights[:3]:  # Show first 3
        print(f"  - {insight.description}")
        
    print(f"\nCross-System Correlations ({len(result.cross_system_correlations)}):")
    for correlation in result.cross_system_correlations[:2]:  # Show first 2
        print(f"  - {correlation.description} (strength: {correlation.strength:.2f})")
    
    print(f"\nKey Strengths:")
    for strength in result.key_strengths[:3]:
        print(f"  - {strength}")
        
    print(f"\nKey Weaknesses:")
    for weakness in result.key_weaknesses[:3]:
        print(f"  - {weakness}")
    
    print(f"\nImprovement Priorities:")
    plan = result.integrated_improvement_plan
    print(f"  Critical: {len(plan.critical_improvements)}")
    print(f"  High: {len(plan.high_priority_improvements)}")
    print(f"  Medium: {len(plan.medium_priority_improvements)}")
    print(f"  Low: {len(plan.low_priority_improvements)}")
    
    # Generate comprehensive report
    report = integrator.generate_comprehensive_report(analysis_id, {
        'format': 'detailed',
        'include_technical_details': True
    })
    
    print(f"\nComprehensive report sections: {len(report)} sections")
    
    # Analyze reasoning patterns
    patterns = integrator.analyze_reasoning_patterns(analysis_id)
    print(f"Reasoning patterns identified: {len(patterns)} pattern types")
    
    # Test educational curriculum generation
    curriculum = integrator.generate_educational_curriculum([analysis_id])
    print(f"Educational curriculum modules: {len(curriculum)} components")
    
    print(f"\nLogical Reasoning Integration System demonstration completed")
    print(f"Full analysis available with ID: {analysis_id}")


if __name__ == "__main__":
    main()