"""
Logical Reasoning - Fallacy Detection Engine
Comprehensive logical fallacy identification and analysis system.

This module provides advanced fallacy detection capabilities including:
- Formal logical fallacy identification and classification
- Informal fallacy detection with contextual analysis
- Argument weakness assessment and strength evaluation
- Educational feedback and reasoning improvement suggestions
- Academic and professional argumentation quality assessment
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union, Set
from datetime import datetime
from enum import Enum
import re
import uuid
import math
from collections import Counter, defaultdict


class FallacyCategory(Enum):
    """Categories of logical fallacies"""
    FORMAL_FALLACY = "formal_fallacy"
    INFORMAL_FALLACY = "informal_fallacy"
    RELEVANCE_FALLACY = "relevance_fallacy"
    PRESUMPTION_FALLACY = "presumption_fallacy"
    AMBIGUITY_FALLACY = "ambiguity_fallacy"
    STATISTICAL_FALLACY = "statistical_fallacy"
    CAUSAL_FALLACY = "causal_fallacy"


class FallacyType(Enum):
    """Specific types of logical fallacies"""
    # Formal Fallacies
    AFFIRMING_CONSEQUENT = "affirming_consequent"
    DENYING_ANTECEDENT = "denying_antecedent"
    UNDISTRIBUTED_MIDDLE = "undistributed_middle"
    ILLICIT_MAJOR = "illicit_major"
    ILLICIT_MINOR = "illicit_minor"
    
    # Relevance Fallacies
    AD_HOMINEM = "ad_hominem"
    AD_POPULUM = "ad_populum"
    AD_VERECUNDIAM = "ad_verecundiam"
    AD_IGNORANTIAM = "ad_ignorantiam"
    AD_BACULUM = "ad_baculum"
    RED_HERRING = "red_herring"
    STRAW_MAN = "straw_man"
    
    # Presumption Fallacies
    BEGGING_QUESTION = "begging_question"
    FALSE_DILEMMA = "false_dilemma"
    COMPLEX_QUESTION = "complex_question"
    HASTY_GENERALIZATION = "hasty_generalization"
    SLIPPERY_SLOPE = "slippery_slope"
    
    # Ambiguity Fallacies
    EQUIVOCATION = "equivocation"
    AMPHIBOLY = "amphiboly"
    ACCENT = "accent"
    COMPOSITION = "composition"
    DIVISION = "division"
    
    # Causal Fallacies
    POST_HOC = "post_hoc"
    FALSE_CAUSE = "false_cause"
    CORRELATION_CAUSATION = "correlation_causation"
    
    # Statistical Fallacies
    HASTY_GENERALIZATION_STAT = "hasty_generalization_statistical"
    UNREPRESENTATIVE_SAMPLE = "unrepresentative_sample"
    FALSE_PRECISION = "false_precision"


class SeverityLevel(Enum):
    """Severity levels for fallacies"""
    CRITICAL = "critical"
    MAJOR = "major"
    MODERATE = "moderate"
    MINOR = "minor"
    QUESTIONABLE = "questionable"


class ConfidenceLevel(Enum):
    """Confidence levels for fallacy detection"""
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    UNCERTAIN = "uncertain"


@dataclass
class FallacyInstance:
    """Individual fallacy instance detected in text"""
    instance_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    fallacy_type: FallacyType
    fallacy_category: FallacyCategory
    
    # Location information
    text_span: Tuple[int, int] = (0, 0)  # Start and end positions
    sentence_number: int = 0
    paragraph_number: int = 0
    
    # Fallacy details
    problematic_text: str = ""
    context_window: str = ""
    
    # Analysis
    severity: SeverityLevel = SeverityLevel.MODERATE
    confidence: ConfidenceLevel = ConfidenceLevel.MODERATE
    detection_score: float = 0.0  # 0.0 to 1.0
    
    # Explanation and education
    fallacy_description: str = ""
    why_problematic: str = ""
    improvement_suggestion: str = ""
    examples: List[str] = field(default_factory=list)
    
    # Supporting evidence
    linguistic_patterns: List[str] = field(default_factory=list)
    logical_structure: str = ""
    contextual_factors: List[str] = field(default_factory=list)


@dataclass
class ArgumentStructure:
    """Structure of an argument for fallacy analysis"""
    structure_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Argument components
    premises: List[str] = field(default_factory=list)
    conclusion: str = ""
    implicit_assumptions: List[str] = field(default_factory=list)
    
    # Logical structure
    argument_form: str = ""
    logical_connectives: List[str] = field(default_factory=list)
    inference_type: str = ""  # deductive, inductive, abductive
    
    # Validity assessment
    is_valid: Optional[bool] = None
    is_sound: Optional[bool] = None
    strength_score: float = 0.0
    
    # Structural problems
    missing_premises: List[str] = field(default_factory=list)
    weak_connections: List[str] = field(default_factory=list)
    circular_reasoning: bool = False


@dataclass
class FallacyAnalysisResult:
    """Comprehensive fallacy analysis result"""
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analyzed_text: str = ""
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    
    # Detected fallacies
    fallacy_instances: List[FallacyInstance] = field(default_factory=list)
    total_fallacies: int = 0
    fallacies_by_category: Dict[FallacyCategory, int] = field(default_factory=dict)
    fallacies_by_severity: Dict[SeverityLevel, int] = field(default_factory=dict)
    
    # Argument structure
    identified_arguments: List[ArgumentStructure] = field(default_factory=list)
    
    # Overall assessment
    reasoning_quality_score: float = 0.0  # 0.0 to 1.0
    logical_coherence_score: float = 0.0
    argument_strength_score: float = 0.0
    
    # Summary and recommendations
    overall_assessment: str = ""
    primary_weaknesses: List[str] = field(default_factory=list)
    improvement_recommendations: List[str] = field(default_factory=list)
    educational_notes: List[str] = field(default_factory=list)
    
    # Analysis metadata
    confidence_indicators: Dict[str, float] = field(default_factory=dict)
    analysis_limitations: List[str] = field(default_factory=list)
    context_notes: str = ""


class FallacyDetectionEngine:
    """
    Advanced logical fallacy detection and analysis system
    """
    
    def __init__(self):
        self.engine_name = "LogicalFallacyDetectionEngine"
        self.version = "1.0.0"
        
        # Analysis results storage
        self.analysis_results: Dict[str, FallacyAnalysisResult] = {}
        
        # Fallacy pattern databases
        self.fallacy_patterns = self._initialize_fallacy_patterns()
        self.linguistic_indicators = self._initialize_linguistic_indicators()
        self.logical_structures = self._initialize_logical_structures()
        
        # Knowledge base
        self.fallacy_definitions = self._initialize_fallacy_definitions()
        self.educational_content = self._initialize_educational_content()
        
        # Detection thresholds
        self.confidence_thresholds = {
            'high': 0.8,
            'moderate': 0.6,
            'low': 0.4
        }
        
        # Quality standards
        self.minimum_text_length = 20  # Minimum words for analysis
        
    def analyze_text_for_fallacies(self, analysis_request: Dict[str, Any]) -> str:
        """
        Perform comprehensive fallacy analysis on text
        
        Args:
            analysis_request: Text and analysis parameters
            
        Returns:
            str: Analysis result ID
        """
        # Create analysis result
        result = FallacyAnalysisResult(
            analyzed_text=analysis_request.get('text', ''),
            context_notes=analysis_request.get('context', '')
        )
        
        # Validate input
        if not self._validate_input(result.analyzed_text):
            result.analysis_limitations.append("Text too short for reliable fallacy detection")
            self.analysis_results[result.analysis_id] = result
            return result.analysis_id
            
        # Detect fallacy instances
        result.fallacy_instances = self._detect_fallacies(result.analyzed_text)
        result.total_fallacies = len(result.fallacy_instances)
        
        # Categorize fallacies
        result.fallacies_by_category = self._categorize_fallacies(result.fallacy_instances)
        result.fallacies_by_severity = self._categorize_by_severity(result.fallacy_instances)
        
        # Analyze argument structure
        result.identified_arguments = self._analyze_argument_structure(result.analyzed_text)
        
        # Calculate quality scores
        result = self._calculate_quality_scores(result)
        
        # Generate assessment and recommendations
        result = self._generate_assessment_and_recommendations(result)
        
        # Calculate confidence indicators
        result.confidence_indicators = self._calculate_confidence_indicators(result)
        
        self.analysis_results[result.analysis_id] = result
        return result.analysis_id
    
    def detect_specific_fallacy_type(self, text: str, 
                                   fallacy_type: FallacyType) -> List[FallacyInstance]:
        """
        Focus detection on specific fallacy type
        
        Args:
            text: Text to analyze
            fallacy_type: Specific fallacy to detect
            
        Returns:
            List: Instances of the specific fallacy
        """
        all_fallacies = self._detect_fallacies(text)
        return [fallacy for fallacy in all_fallacies if fallacy.fallacy_type == fallacy_type]
    
    def analyze_argument_validity(self, argument_text: str) -> Dict[str, Any]:
        """
        Analyze the logical validity of a specific argument
        
        Args:
            argument_text: Argument to analyze
            
        Returns:
            Dict: Validity analysis
        """
        argument_structure = self._analyze_single_argument(argument_text)
        
        validity_analysis = {
            'argument_structure': argument_structure,
            'validity_assessment': self._assess_validity(argument_structure),
            'soundness_assessment': self._assess_soundness(argument_structure),
            'strength_evaluation': self._evaluate_argument_strength(argument_structure),
            'improvement_suggestions': self._generate_argument_improvements(argument_structure)
        }
        
        return validity_analysis
    
    def generate_educational_feedback(self, analysis_id: str) -> Dict[str, Any]:
        """
        Generate educational feedback for fallacy instances
        
        Args:
            analysis_id: Analysis to generate feedback for
            
        Returns:
            Dict: Educational feedback and learning materials
        """
        if analysis_id not in self.analysis_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.analysis_results[analysis_id]
        
        feedback = {
            'fallacy_explanations': self._generate_fallacy_explanations(result),
            'reasoning_tips': self._generate_reasoning_tips(result),
            'practice_exercises': self._generate_practice_exercises(result),
            'additional_resources': self._compile_additional_resources(result),
            'improvement_plan': self._create_improvement_plan(result)
        }
        
        return feedback
    
    def compare_reasoning_quality(self, analysis_ids: List[str]) -> Dict[str, Any]:
        """
        Compare reasoning quality across multiple analyses
        
        Args:
            analysis_ids: List of analysis IDs to compare
            
        Returns:
            Dict: Comparative analysis
        """
        analyses = [self.analysis_results[aid] for aid in analysis_ids if aid in self.analysis_results]
        
        if len(analyses) < 2:
            raise ValueError("At least 2 analyses required for comparison")
            
        comparison = {
            'quality_score_comparison': [a.reasoning_quality_score for a in analyses],
            'fallacy_frequency_comparison': [a.total_fallacies for a in analyses],
            'common_fallacy_types': self._identify_common_fallacies(analyses),
            'quality_ranking': self._rank_by_quality(analyses),
            'improvement_patterns': self._identify_improvement_patterns(analyses)
        }
        
        return comparison
    
    def generate_fallacy_report(self, analysis_id: str,
                              report_specifications: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive fallacy analysis report
        
        Args:
            analysis_id: Analysis to report on
            report_specifications: Report formatting requirements
            
        Returns:
            Dict: Fallacy analysis report
        """
        if analysis_id not in self.analysis_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.analysis_results[analysis_id]
        
        report = {
            'executive_summary': self._generate_executive_summary(result),
            'fallacy_inventory': self._generate_fallacy_inventory(result),
            'argument_structure_analysis': self._generate_structure_analysis(result),
            'quality_assessment': self._generate_quality_assessment(result),
            'educational_recommendations': self._generate_educational_recommendations(result),
            'methodology_section': self._generate_methodology_section(),
            'detailed_findings': self._generate_detailed_findings(result),
            'improvement_roadmap': self._generate_improvement_roadmap(result)
        }
        
        return report
    
    # Private analysis methods
    def _initialize_fallacy_patterns(self) -> Dict[FallacyType, Dict[str, Any]]:
        """Initialize fallacy detection patterns"""
        
        return {
            # Ad Hominem patterns
            FallacyType.AD_HOMINEM: {
                'linguistic_patterns': [
                    r'\byou\s+are\s+just\b', r'\bcoming\s+from\s+someone\s+who\b',
                    r'\bconsider\s+the\s+source\b', r'\bwhat\s+do\s+you\s+expect\s+from\b',
                    r'\bthat\'s\s+rich\s+coming\s+from\b'
                ],
                'structural_indicators': ['personal_attack', 'character_assassination', 'irrelevant_personal_detail'],
                'severity': SeverityLevel.MAJOR
            },
            
            # Ad Populum patterns
            FallacyType.AD_POPULUM: {
                'linguistic_patterns': [
                    r'\beveryone\s+knows\b', r'\bmost\s+people\s+believe\b',
                    r'\bit\'s\s+common\s+knowledge\b', r'\bthe\s+majority\s+thinks\b',
                    r'\bpopular\s+opinion\s+is\b'
                ],
                'structural_indicators': ['appeal_to_popularity', 'bandwagon', 'consensus_without_evidence'],
                'severity': SeverityLevel.MODERATE
            },
            
            # Straw Man patterns
            FallacyType.STRAW_MAN: {
                'linguistic_patterns': [
                    r'\bso\s+you\'re\s+saying\b', r'\bwhat\s+you\s+really\s+mean\b',
                    r'\bin\s+other\s+words\b', r'\byou\s+claim\s+that\b'
                ],
                'structural_indicators': ['misrepresentation', 'oversimplification', 'distortion'],
                'severity': SeverityLevel.MAJOR
            },
            
            # False Dilemma patterns
            FallacyType.FALSE_DILEMMA: {
                'linguistic_patterns': [
                    r'\beither\s+.*\s+or\b', r'\byou\s+must\s+choose\b',
                    r'\bthere\s+are\s+only\s+two\b', r'\bit\'s\s+.*\s+or\s+nothing\b'
                ],
                'structural_indicators': ['binary_choice', 'limited_options', 'false_dichotomy'],
                'severity': SeverityLevel.MODERATE
            },
            
            # Hasty Generalization patterns
            FallacyType.HASTY_GENERALIZATION: {
                'linguistic_patterns': [
                    r'\ball\s+.*\s+are\b', r'\beveryone\s+who\b',
                    r'\bnever\s+.*\s+ever\b', r'\balways\s+.*\s+always\b'
                ],
                'structural_indicators': ['universal_claim', 'insufficient_evidence', 'overgeneralization'],
                'severity': SeverityLevel.MODERATE
            },
            
            # Slippery Slope patterns
            FallacyType.SLIPPERY_SLOPE: {
                'linguistic_patterns': [
                    r'\bif\s+we\s+allow\s+.*\s+then\b', r'\bonce\s+we\s+start\b',
                    r'\bwhere\s+will\s+it\s+end\b', r'\bnext\s+thing\s+you\s+know\b'
                ],
                'structural_indicators': ['chain_reaction', 'inevitable_consequences', 'catastrophic_prediction'],
                'severity': SeverityLevel.MODERATE
            },
            
            # Begging the Question patterns
            FallacyType.BEGGING_QUESTION: {
                'linguistic_patterns': [
                    r'\bobviously\b', r'\bclearly\b', r'\bof\s+course\b',
                    r'\bit\s+goes\s+without\s+saying\b'
                ],
                'structural_indicators': ['circular_reasoning', 'assumption_as_premise', 'unproven_assumption'],
                'severity': SeverityLevel.MAJOR
            },
            
            # Post Hoc patterns
            FallacyType.POST_HOC: {
                'linguistic_patterns': [
                    r'\bafter\s+.*\s+therefore\b', r'\bsince\s+.*\s+happened\b',
                    r'\bbecause\s+.*\s+came\s+first\b'
                ],
                'structural_indicators': ['temporal_sequence', 'causal_assumption', 'correlation_confusion'],
                'severity': SeverityLevel.MODERATE
            }
        }
    
    def _initialize_linguistic_indicators(self) -> Dict[str, List[str]]:
        """Initialize linguistic indicators for fallacy detection"""
        
        return {
            'certainty_markers': ['obviously', 'clearly', 'undoubtedly', 'without question'],
            'authority_appeals': ['experts say', 'studies show', 'everyone knows', 'it is proven'],
            'emotional_appeals': ['outrageous', 'shocking', 'terrible', 'wonderful', 'amazing'],
            'personal_attacks': ['you people', 'typical', 'what do you expect', 'coming from you'],
            'false_choices': ['either', 'only', 'must', 'have to', 'no choice'],
            'overgeneralizations': ['all', 'every', 'never', 'always', 'none', 'everyone'],
            'causal_assumptions': ['because', 'since', 'therefore', 'thus', 'consequently']
        }
    
    def _initialize_logical_structures(self) -> Dict[str, Dict[str, Any]]:
        """Initialize logical structure patterns"""
        
        return {
            'modus_ponens': {
                'pattern': 'If P then Q. P. Therefore Q.',
                'valid': True,
                'common_errors': ['affirming_consequent']
            },
            'modus_tollens': {
                'pattern': 'If P then Q. Not Q. Therefore not P.',
                'valid': True,
                'common_errors': ['denying_antecedent']
            },
            'hypothetical_syllogism': {
                'pattern': 'If P then Q. If Q then R. Therefore if P then R.',
                'valid': True,
                'common_errors': ['missing_links']
            },
            'categorical_syllogism': {
                'pattern': 'All A are B. All B are C. Therefore all A are C.',
                'valid': True,
                'common_errors': ['undistributed_middle', 'illicit_major', 'illicit_minor']
            }
        }
    
    def _initialize_fallacy_definitions(self) -> Dict[FallacyType, str]:
        """Initialize fallacy definitions for educational purposes"""
        
        return {
            FallacyType.AD_HOMINEM: "Attacking the person making an argument rather than the argument itself.",
            FallacyType.AD_POPULUM: "Appealing to popularity or common belief as evidence for truth.",
            FallacyType.STRAW_MAN: "Misrepresenting someone's argument to make it easier to attack.",
            FallacyType.FALSE_DILEMMA: "Presenting only two options when more alternatives exist.",
            FallacyType.HASTY_GENERALIZATION: "Drawing broad conclusions from limited evidence.",
            FallacyType.SLIPPERY_SLOPE: "Arguing that one event will inevitably lead to extreme consequences.",
            FallacyType.BEGGING_QUESTION: "Using the conclusion as a premise in the argument.",
            FallacyType.POST_HOC: "Assuming that because B followed A, A caused B."
        }
    
    def _initialize_educational_content(self) -> Dict[str, Any]:
        """Initialize educational content for fallacy instruction"""
        
        return {
            'reasoning_principles': [
                "Valid arguments have conclusions that follow logically from premises",
                "Sound arguments are both valid and have true premises",
                "Strong inductive arguments provide good evidence for their conclusions",
                "Evidence should be relevant, sufficient, and reliable"
            ],
            'critical_thinking_tips': [
                "Question assumptions and examine evidence carefully",
                "Look for alternative explanations and counterexamples",
                "Distinguish between correlation and causation",
                "Be aware of emotional manipulation in arguments"
            ]
        }
    
    def _validate_input(self, text: str) -> bool:
        """Validate input text for analysis"""
        
        if not text or len(text.strip()) < 10:
            return False
            
        word_count = len(text.split())
        return word_count >= self.minimum_text_length
    
    def _detect_fallacies(self, text: str) -> List[FallacyInstance]:
        """Detect fallacy instances in text"""
        
        fallacies = []
        sentences = self._split_into_sentences(text)
        
        for sentence_num, sentence in enumerate(sentences):
            # Check each fallacy type
            for fallacy_type, pattern_data in self.fallacy_patterns.items():
                
                # Check linguistic patterns
                for pattern in pattern_data['linguistic_patterns']:
                    matches = list(re.finditer(pattern, sentence, re.IGNORECASE))
                    
                    for match in matches:
                        fallacy = FallacyInstance(
                            fallacy_type=fallacy_type,
                            fallacy_category=self._get_fallacy_category(fallacy_type),
                            text_span=(match.start(), match.end()),
                            sentence_number=sentence_num,
                            problematic_text=match.group(),
                            context_window=sentence,
                            severity=pattern_data['severity'],
                            fallacy_description=self.fallacy_definitions.get(fallacy_type, ''),
                            detection_score=self._calculate_detection_score(match, sentence, pattern_data)
                        )
                        
                        # Set confidence based on detection score
                        if fallacy.detection_score >= 0.8:
                            fallacy.confidence = ConfidenceLevel.HIGH
                        elif fallacy.detection_score >= 0.6:
                            fallacy.confidence = ConfidenceLevel.MODERATE
                        else:
                            fallacy.confidence = ConfidenceLevel.LOW
                            
                        # Generate explanation
                        fallacy.why_problematic = self._generate_why_problematic(fallacy_type, sentence)
                        fallacy.improvement_suggestion = self._generate_improvement_suggestion(fallacy_type)
                        
                        fallacies.append(fallacy)
                        
        return fallacies
    
    def _get_fallacy_category(self, fallacy_type: FallacyType) -> FallacyCategory:
        """Get category for fallacy type"""
        
        category_mapping = {
            FallacyType.AD_HOMINEM: FallacyCategory.RELEVANCE_FALLACY,
            FallacyType.AD_POPULUM: FallacyCategory.RELEVANCE_FALLACY,
            FallacyType.STRAW_MAN: FallacyCategory.RELEVANCE_FALLACY,
            FallacyType.FALSE_DILEMMA: FallacyCategory.PRESUMPTION_FALLACY,
            FallacyType.HASTY_GENERALIZATION: FallacyCategory.PRESUMPTION_FALLACY,
            FallacyType.SLIPPERY_SLOPE: FallacyCategory.PRESUMPTION_FALLACY,
            FallacyType.BEGGING_QUESTION: FallacyCategory.PRESUMPTION_FALLACY,
            FallacyType.POST_HOC: FallacyCategory.CAUSAL_FALLACY,
            FallacyType.AFFIRMING_CONSEQUENT: FallacyCategory.FORMAL_FALLACY,
            FallacyType.DENYING_ANTECEDENT: FallacyCategory.FORMAL_FALLACY
        }
        
        return category_mapping.get(fallacy_type, FallacyCategory.INFORMAL_FALLACY)
    
    def _calculate_detection_score(self, match, sentence: str, pattern_data: Dict[str, Any]) -> float:
        """Calculate confidence score for fallacy detection"""
        
        base_score = 0.6
        
        # Adjust based on context
        context_indicators = 0
        for indicator_list in self.linguistic_indicators.values():
            for indicator in indicator_list:
                if indicator.lower() in sentence.lower():
                    context_indicators += 1
                    
        context_boost = min(0.3, context_indicators * 0.05)
        
        # Adjust based on match strength
        match_strength = len(match.group()) / len(sentence)
        strength_adjustment = match_strength * 0.1
        
        return min(1.0, base_score + context_boost + strength_adjustment)
    
    def _categorize_fallacies(self, fallacies: List[FallacyInstance]) -> Dict[FallacyCategory, int]:
        """Categorize fallacies by type"""
        
        categories = defaultdict(int)
        for fallacy in fallacies:
            categories[fallacy.fallacy_category] += 1
            
        return dict(categories)
    
    def _categorize_by_severity(self, fallacies: List[FallacyInstance]) -> Dict[SeverityLevel, int]:
        """Categorize fallacies by severity"""
        
        severities = defaultdict(int)
        for fallacy in fallacies:
            severities[fallacy.severity] += 1
            
        return dict(severities)
    
    def _analyze_argument_structure(self, text: str) -> List[ArgumentStructure]:
        """Analyze argument structure in text"""
        
        arguments = []
        
        # Simple argument detection (would be more sophisticated in practice)
        sentences = self._split_into_sentences(text)
        
        # Look for conclusion indicators
        conclusion_indicators = ['therefore', 'thus', 'consequently', 'so', 'hence']
        premise_indicators = ['because', 'since', 'given that', 'assuming', 'if']
        
        for i, sentence in enumerate(sentences):
            has_conclusion = any(indicator in sentence.lower() for indicator in conclusion_indicators)
            has_premise = any(indicator in sentence.lower() for indicator in premise_indicators)
            
            if has_conclusion or has_premise:
                argument = ArgumentStructure()
                
                if has_conclusion:
                    # Extract conclusion
                    for indicator in conclusion_indicators:
                        if indicator in sentence.lower():
                            parts = sentence.lower().split(indicator, 1)
                            if len(parts) > 1:
                                argument.conclusion = parts[1].strip()
                                break
                                
                if has_premise:
                    # Look for premises
                    for j in range(max(0, i-2), i+1):
                        if j < len(sentences):
                            argument.premises.append(sentences[j])
                            
                # Basic validity assessment
                argument.is_valid = self._assess_basic_validity(argument)
                argument.strength_score = self._calculate_argument_strength(argument)
                
                arguments.append(argument)
                
        return arguments
    
    def _assess_basic_validity(self, argument: ArgumentStructure) -> bool:
        """Basic validity assessment"""
        
        # Simplified validity check
        if not argument.premises or not argument.conclusion:
            return False
            
        # Check for obvious logical connections
        premise_text = ' '.join(argument.premises).lower()
        conclusion_text = argument.conclusion.lower()
        
        # Look for key terms appearing in both premises and conclusion
        premise_words = set(premise_text.split())
        conclusion_words = set(conclusion_text.split())
        
        overlap = len(premise_words & conclusion_words)
        return overlap >= 2  # Simplified heuristic
    
    def _calculate_argument_strength(self, argument: ArgumentStructure) -> float:
        """Calculate argument strength score"""
        
        strength = 0.5  # Base score
        
        # Adjust based on number of premises
        if len(argument.premises) >= 2:
            strength += 0.2
        elif len(argument.premises) == 0:
            strength -= 0.3
            
        # Adjust based on conclusion clarity
        if argument.conclusion and len(argument.conclusion.split()) > 3:
            strength += 0.1
            
        # Adjust based on validity
        if argument.is_valid:
            strength += 0.2
            
        return max(0.0, min(1.0, strength))
    
    def _calculate_quality_scores(self, result: FallacyAnalysisResult) -> FallacyAnalysisResult:
        """Calculate overall quality scores"""
        
        text_length = len(result.analyzed_text.split())
        
        # Reasoning quality score (inverse of fallacy density)
        fallacy_density = result.total_fallacies / text_length if text_length > 0 else 0
        result.reasoning_quality_score = max(0.0, 1.0 - (fallacy_density * 10))
        
        # Logical coherence score
        if result.identified_arguments:
            validity_scores = [arg.strength_score for arg in result.identified_arguments]
            result.logical_coherence_score = sum(validity_scores) / len(validity_scores)
        else:
            result.logical_coherence_score = 0.5
            
        # Argument strength score
        if result.identified_arguments:
            strength_scores = [arg.strength_score for arg in result.identified_arguments 
                             if arg.is_valid]
            if strength_scores:
                result.argument_strength_score = sum(strength_scores) / len(strength_scores)
            else:
                result.argument_strength_score = 0.3
        else:
            result.argument_strength_score = 0.5
            
        return result
    
    def _generate_assessment_and_recommendations(self, result: FallacyAnalysisResult) -> FallacyAnalysisResult:
        """Generate overall assessment and recommendations"""
        
        # Overall assessment
        if result.reasoning_quality_score >= 0.8:
            result.overall_assessment = "Strong reasoning with minimal logical issues"
        elif result.reasoning_quality_score >= 0.6:
            result.overall_assessment = "Reasonable reasoning with some areas for improvement"
        elif result.reasoning_quality_score >= 0.4:
            result.overall_assessment = "Moderate reasoning quality with multiple logical concerns"
        else:
            result.overall_assessment = "Significant logical issues requiring substantial improvement"
            
        # Identify primary weaknesses
        if result.total_fallacies > 0:
            most_common_category = max(result.fallacies_by_category, 
                                     key=result.fallacies_by_category.get)
            result.primary_weaknesses.append(
                f"Frequent {most_common_category.value.replace('_', ' ')} issues"
            )
            
        critical_fallacies = len([f for f in result.fallacy_instances 
                                if f.severity == SeverityLevel.CRITICAL])
        if critical_fallacies > 0:
            result.primary_weaknesses.append(f"{critical_fallacies} critical logical errors")
            
        # Generate recommendations
        if result.total_fallacies > 3:
            result.improvement_recommendations.append(
                "Focus on reducing logical fallacies through careful reasoning"
            )
            
        if result.logical_coherence_score < 0.6:
            result.improvement_recommendations.append(
                "Strengthen argument structure and logical connections"
            )
            
        if not result.identified_arguments:
            result.improvement_recommendations.append(
                "Develop clearer argument structure with explicit premises and conclusions"
            )
            
        return result
    
    def _calculate_confidence_indicators(self, result: FallacyAnalysisResult) -> Dict[str, float]:
        """Calculate confidence indicators for the analysis"""
        
        indicators = {}
        
        # Text length confidence
        text_length = len(result.analyzed_text.split())
        indicators['text_length'] = min(1.0, text_length / 100)
        
        # Detection confidence
        if result.fallacy_instances:
            detection_scores = [f.detection_score for f in result.fallacy_instances]
            indicators['detection_confidence'] = sum(detection_scores) / len(detection_scores)
        else:
            indicators['detection_confidence'] = 0.8  # High confidence in no fallacies
            
        # Overall confidence
        indicators['overall'] = (indicators['text_length'] + indicators['detection_confidence']) / 2
        
        return indicators
    
    def _generate_why_problematic(self, fallacy_type: FallacyType, sentence: str) -> str:
        """Generate explanation of why the fallacy is problematic"""
        
        explanations = {
            FallacyType.AD_HOMINEM: "This attacks the person rather than addressing their argument, which is irrelevant to the truth of their claims.",
            FallacyType.AD_POPULUM: "Popular belief does not determine truth; many widely held beliefs have been proven false.",
            FallacyType.STRAW_MAN: "Misrepresenting an opponent's position makes it impossible to have productive dialogue.",
            FallacyType.FALSE_DILEMMA: "Limiting options artificially ignores other possible solutions or positions.",
            FallacyType.HASTY_GENERALIZATION: "Drawing broad conclusions from limited evidence leads to unreliable generalizations."
        }
        
        return explanations.get(fallacy_type, "This reasoning pattern can lead to invalid conclusions.")
    
    def _generate_improvement_suggestion(self, fallacy_type: FallacyType) -> str:
        """Generate specific improvement suggestion"""
        
        suggestions = {
            FallacyType.AD_HOMINEM: "Focus on the argument itself rather than personal characteristics of the arguer.",
            FallacyType.AD_POPULUM: "Provide evidence and reasoning rather than appealing to popularity.",
            FallacyType.STRAW_MAN: "Represent opposing views accurately and address their strongest form.",
            FallacyType.FALSE_DILEMMA: "Consider additional alternatives and avoid oversimplifying complex issues.",
            FallacyType.HASTY_GENERALIZATION: "Gather more evidence and qualify claims appropriately."
        }
        
        return suggestions.get(fallacy_type, "Review the logical structure and strengthen the reasoning.")
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _analyze_single_argument(self, argument_text: str) -> ArgumentStructure:
        """Analyze structure of a single argument"""
        
        argument = ArgumentStructure()
        
        # Basic parsing (would be more sophisticated in practice)
        sentences = self._split_into_sentences(argument_text)
        
        if sentences:
            argument.conclusion = sentences[-1]  # Assume last sentence is conclusion
            argument.premises = sentences[:-1]   # Previous sentences are premises
            
        argument.is_valid = self._assess_basic_validity(argument)
        argument.strength_score = self._calculate_argument_strength(argument)
        
        return argument
    
    def _assess_validity(self, argument: ArgumentStructure) -> Dict[str, Any]:
        """Assess argument validity"""
        
        return {
            'is_valid': argument.is_valid,
            'validity_score': argument.strength_score,
            'validity_explanation': self._explain_validity(argument)
        }
    
    def _assess_soundness(self, argument: ArgumentStructure) -> Dict[str, Any]:
        """Assess argument soundness"""
        
        return {
            'is_sound': argument.is_sound,
            'soundness_explanation': "Soundness requires both validity and true premises."
        }
    
    def _evaluate_argument_strength(self, argument: ArgumentStructure) -> Dict[str, Any]:
        """Evaluate argument strength"""
        
        return {
            'strength_score': argument.strength_score,
            'strength_factors': self._identify_strength_factors(argument),
            'weakness_factors': self._identify_weakness_factors(argument)
        }
    
    def _generate_argument_improvements(self, argument: ArgumentStructure) -> List[str]:
        """Generate argument improvement suggestions"""
        
        improvements = []
        
        if not argument.premises:
            improvements.append("Add explicit premises to support the conclusion")
            
        if not argument.conclusion:
            improvements.append("State the conclusion clearly")
            
        if len(argument.premises) == 1:
            improvements.append("Consider additional supporting premises")
            
        return improvements
    
    def _explain_validity(self, argument: ArgumentStructure) -> str:
        """Explain validity assessment"""
        
        if argument.is_valid:
            return "The conclusion follows logically from the premises."
        else:
            return "The conclusion does not necessarily follow from the premises."
    
    def _identify_strength_factors(self, argument: ArgumentStructure) -> List[str]:
        """Identify factors that strengthen the argument"""
        
        factors = []
        
        if len(argument.premises) >= 2:
            factors.append("Multiple supporting premises")
            
        if argument.is_valid:
            factors.append("Valid logical structure")
            
        return factors
    
    def _identify_weakness_factors(self, argument: ArgumentStructure) -> List[str]:
        """Identify factors that weaken the argument"""
        
        factors = []
        
        if not argument.premises:
            factors.append("Missing premises")
            
        if not argument.is_valid:
            factors.append("Invalid logical structure")
            
        return factors
    
    def _generate_executive_summary(self, result: FallacyAnalysisResult) -> str:
        """Generate executive summary of analysis"""
        
        return f"""
LOGICAL REASONING ANALYSIS SUMMARY

Text Analysis: {len(result.analyzed_text.split())} words examined
Fallacies Detected: {result.total_fallacies}
Overall Reasoning Quality: {result.reasoning_quality_score:.2f}/1.0

{result.overall_assessment}

Primary Areas for Improvement:
{chr(10).join([f'• {weakness}' for weakness in result.primary_weaknesses[:3]])}
"""


def main():
    """Demonstration of fallacy detection engine"""
    
    print("=== Logical Reasoning - Fallacy Detection Engine ===\n")
    
    # Initialize engine
    engine = FallacyDetectionEngine()
    
    # Test text with various fallacies
    test_text = """
    You can't trust John's argument about climate change because he's not even 
    a scientist. Everyone knows that climate change is a hoax anyway. 
    Either we completely stop all industrial activity, or we'll destroy the planet. 
    Since the weather was cold last winter, global warming obviously isn't real. 
    All environmentalists are just trying to destroy the economy.
    """
    
    # Perform fallacy analysis
    analysis_id = engine.analyze_text_for_fallacies({
        'text': test_text,
        'context': 'Climate change discussion'
    })
    
    result = engine.analysis_results[analysis_id]
    
    print(f"Analysis completed: {analysis_id}")
    print(f"Fallacies detected: {result.total_fallacies}")
    print(f"Reasoning quality score: {result.reasoning_quality_score:.3f}")
    print(f"Overall assessment: {result.overall_assessment}")
    
    print(f"\nDetected Fallacies:")
    for fallacy in result.fallacy_instances:
        print(f"- {fallacy.fallacy_type.value.replace('_', ' ').title()}: '{fallacy.problematic_text}'")
        print(f"  Severity: {fallacy.severity.value}, Confidence: {fallacy.confidence.value}")
        print(f"  Issue: {fallacy.why_problematic}")
        print()
        
    print(f"Fallacies by Category:")
    for category, count in result.fallacies_by_category.items():
        print(f"- {category.value.replace('_', ' ').title()}: {count}")
        
    print(f"\nImprovement Recommendations:")
    for recommendation in result.improvement_recommendations:
        print(f"- {recommendation}")
        
    # Test specific fallacy detection
    ad_hominem_instances = engine.detect_specific_fallacy_type(
        test_text, 
        FallacyType.AD_HOMINEM
    )
    
    print(f"\nAd Hominem instances: {len(ad_hominem_instances)}")
    
    # Generate educational feedback
    feedback = engine.generate_educational_feedback(analysis_id)
    print(f"Educational feedback components: {len(feedback)} sections")
    
    # Generate comprehensive report
    report = engine.generate_fallacy_report(analysis_id, {
        'format': 'detailed',
        'include_examples': True
    })
    
    print(f"Comprehensive report sections: {len(report)} sections")
    
    print(f"\nFallacy Detection Engine demonstration completed")


if __name__ == "__main__":
    main()