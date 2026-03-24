"""
Logical Reasoning - Argument Structure Analyzer
Advanced argument analysis system for logical structure evaluation.

This module provides comprehensive argument analysis capabilities including:
- Premise and conclusion identification and extraction
- Logical flow assessment and structural analysis
- Validity checking and soundness evaluation
- Argument strength measurement and weakness detection
- Educational feedback for argument improvement
- Academic and professional argument quality assessment
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union, Set
from datetime import datetime
from enum import Enum
import re
import uuid
import math
from collections import Counter, defaultdict


class ArgumentType(Enum):
    """Types of arguments"""
    DEDUCTIVE = "deductive"
    INDUCTIVE = "inductive"
    ABDUCTIVE = "abductive"
    ANALOGICAL = "analogical"
    CAUSAL = "causal"
    MORAL = "moral"
    STATISTICAL = "statistical"


class LogicalForm(Enum):
    """Logical forms and structures"""
    MODUS_PONENS = "modus_ponens"
    MODUS_TOLLENS = "modus_tollens"
    HYPOTHETICAL_SYLLOGISM = "hypothetical_syllogism"
    DISJUNCTIVE_SYLLOGISM = "disjunctive_syllogism"
    CATEGORICAL_SYLLOGISM = "categorical_syllogism"
    UNIVERSAL_INSTANTIATION = "universal_instantiation"
    EXISTENTIAL_GENERALIZATION = "existential_generalization"
    CONDITIONAL_PROOF = "conditional_proof"


class PremiseType(Enum):
    """Types of premises"""
    MAJOR_PREMISE = "major_premise"
    MINOR_PREMISE = "minor_premise"
    SUPPORTING_PREMISE = "supporting_premise"
    IMPLICIT_PREMISE = "implicit_premise"
    CONDITIONAL_PREMISE = "conditional_premise"
    UNIVERSAL_PREMISE = "universal_premise"
    PARTICULAR_PREMISE = "particular_premise"


class ArgumentStrength(Enum):
    """Argument strength levels"""
    VERY_STRONG = "very_strong"
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"
    VERY_WEAK = "very_weak"
    INVALID = "invalid"


class StructuralWeakness(Enum):
    """Types of structural weaknesses"""
    MISSING_PREMISE = "missing_premise"
    IRRELEVANT_PREMISE = "irrelevant_premise"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    LOGICAL_GAP = "logical_gap"
    UNCLEAR_CONCLUSION = "unclear_conclusion"
    CIRCULAR_REASONING = "circular_reasoning"
    NON_SEQUITUR = "non_sequitur"
    WEAK_CONNECTION = "weak_connection"


@dataclass
class LogicalConnective:
    """Logical connective analysis"""
    connective_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    connective_type: str = ""  # 'and', 'or', 'if-then', 'not', etc.
    text_representation: str = ""
    position: Tuple[int, int] = (0, 0)
    logical_function: str = ""
    strength: float = 0.0  # Connection strength
    is_explicit: bool = True


@dataclass
class Premise:
    """Individual premise in an argument"""
    premise_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    premise_type: PremiseType
    
    # Content
    text: str = ""
    normalized_text: str = ""
    position: Tuple[int, int] = (0, 0)
    sentence_number: int = 0
    
    # Analysis
    truth_value: Optional[bool] = None
    certainty_level: float = 0.0  # 0.0 to 1.0
    relevance_score: float = 0.0  # How relevant to conclusion
    support_strength: float = 0.0  # How strongly it supports conclusion
    
    # Logical properties
    is_factual: bool = False
    is_empirical: bool = False
    is_normative: bool = False
    requires_evidence: bool = True
    
    # Dependencies
    dependent_premises: List[str] = field(default_factory=list)
    supporting_evidence: List[str] = field(default_factory=list)
    
    # Quality assessment
    clarity_score: float = 0.0
    specificity_score: float = 0.0
    verifiability_score: float = 0.0


@dataclass
class Conclusion:
    """Conclusion of an argument"""
    conclusion_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Content
    text: str = ""
    normalized_text: str = ""
    position: Tuple[int, int] = (0, 0)
    sentence_number: int = 0
    
    # Analysis
    conclusion_type: str = ""  # descriptive, prescriptive, predictive
    scope: str = ""  # universal, particular, specific
    modality: str = ""  # necessary, probable, possible
    
    # Logical properties
    follows_from_premises: bool = False
    logical_necessity: float = 0.0  # How necessarily it follows
    probability_given_premises: float = 0.0
    
    # Supporting structure
    supporting_premise_ids: List[str] = field(default_factory=list)
    inference_steps: List[str] = field(default_factory=list)
    
    # Quality assessment
    clarity_score: float = 0.0
    specificity_score: float = 0.0
    testability_score: float = 0.0


@dataclass
class InferenceStep:
    """Individual step in logical inference"""
    step_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    step_number: int = 0
    
    # Logical structure
    rule_applied: str = ""
    input_premises: List[str] = field(default_factory=list)
    output_conclusion: str = ""
    
    # Validity
    is_valid: bool = False
    validity_explanation: str = ""
    confidence: float = 0.0
    
    # Supporting information
    justification: str = ""
    alternative_inferences: List[str] = field(default_factory=list)


@dataclass
class ArgumentStructure:
    """Complete argument structure analysis"""
    structure_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Basic identification
    argument_text: str = ""
    argument_type: ArgumentType = ArgumentType.DEDUCTIVE
    logical_form: Optional[LogicalForm] = None
    
    # Components
    premises: List[Premise] = field(default_factory=list)
    conclusion: Optional[Conclusion] = None
    logical_connectives: List[LogicalConnective] = field(default_factory=list)
    inference_steps: List[InferenceStep] = field(default_factory=list)
    
    # Implicit elements
    implicit_premises: List[Premise] = field(default_factory=list)
    unstated_assumptions: List[str] = field(default_factory=list)
    background_knowledge: List[str] = field(default_factory=list)
    
    # Validity assessment
    is_valid: Optional[bool] = None
    is_sound: Optional[bool] = None
    validity_score: float = 0.0
    soundness_score: float = 0.0
    strength: ArgumentStrength = ArgumentStrength.MODERATE
    
    # Structural analysis
    structural_weaknesses: List[StructuralWeakness] = field(default_factory=list)
    missing_components: List[str] = field(default_factory=list)
    logical_gaps: List[str] = field(default_factory=list)
    
    # Quality metrics
    clarity_score: float = 0.0
    coherence_score: float = 0.0
    completeness_score: float = 0.0
    persuasiveness_score: float = 0.0


@dataclass
class ArgumentAnalysisResult:
    """Comprehensive argument structure analysis result"""
    analysis_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analyzed_text: str = ""
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    
    # Identified arguments
    identified_arguments: List[ArgumentStructure] = field(default_factory=list)
    total_arguments: int = 0
    
    # Argument distribution
    arguments_by_type: Dict[ArgumentType, int] = field(default_factory=dict)
    arguments_by_strength: Dict[ArgumentStrength, int] = field(default_factory=dict)
    logical_forms_identified: Dict[LogicalForm, int] = field(default_factory=dict)
    
    # Overall assessment
    overall_argument_quality: float = 0.0
    logical_consistency_score: float = 0.0
    structural_soundness_score: float = 0.0
    persuasive_effectiveness_score: float = 0.0
    
    # Common patterns
    common_weaknesses: List[StructuralWeakness] = field(default_factory=list)
    structural_patterns: List[str] = field(default_factory=list)
    improvement_opportunities: List[str] = field(default_factory=list)
    
    # Educational feedback
    structural_recommendations: List[str] = field(default_factory=list)
    logical_improvements: List[str] = field(default_factory=list)
    evidence_suggestions: List[str] = field(default_factory=list)
    
    # Analysis metadata
    confidence_metrics: Dict[str, float] = field(default_factory=dict)
    analysis_limitations: List[str] = field(default_factory=list)
    processing_notes: str = ""


class ArgumentStructureAnalyzer:
    """
    Advanced argument structure analysis system
    """
    
    def __init__(self):
        self.analyzer_name = "ArgumentStructureAnalyzer"
        self.version = "1.0.0"
        
        # Analysis results storage
        self.analysis_results: Dict[str, ArgumentAnalysisResult] = {}
        
        # Pattern recognition databases
        self.premise_indicators = self._initialize_premise_indicators()
        self.conclusion_indicators = self._initialize_conclusion_indicators()
        self.logical_connectives_patterns = self._initialize_logical_connectives()
        self.argument_patterns = self._initialize_argument_patterns()
        
        # Logical forms library
        self.logical_forms = self._initialize_logical_forms()
        self.inference_rules = self._initialize_inference_rules()
        
        # Quality assessment criteria
        self.quality_criteria = self._initialize_quality_criteria()
        
        # Analysis thresholds
        self.validity_threshold = 0.7
        self.strength_thresholds = {
            ArgumentStrength.VERY_STRONG: 0.9,
            ArgumentStrength.STRONG: 0.7,
            ArgumentStrength.MODERATE: 0.5,
            ArgumentStrength.WEAK: 0.3,
            ArgumentStrength.VERY_WEAK: 0.1
        }
        
    def analyze_argument_structure(self, analysis_request: Dict[str, Any]) -> str:
        """
        Perform comprehensive argument structure analysis
        
        Args:
            analysis_request: Text and analysis parameters
            
        Returns:
            str: Analysis result ID
        """
        # Create analysis result
        result = ArgumentAnalysisResult(
            analyzed_text=analysis_request.get('text', ''),
            processing_notes=analysis_request.get('context', '')
        )
        
        # Validate input
        if not self._validate_input_text(result.analyzed_text):
            result.analysis_limitations.append("Text too short for reliable argument analysis")
            self.analysis_results[result.analysis_id] = result
            return result.analysis_id
            
        # Identify argument structures
        result.identified_arguments = self._identify_argument_structures(result.analyzed_text)
        result.total_arguments = len(result.identified_arguments)
        
        # Analyze each argument
        for argument in result.identified_arguments:
            argument = self._analyze_single_argument(argument)
            
        # Categorize arguments
        result.arguments_by_type = self._categorize_by_type(result.identified_arguments)
        result.arguments_by_strength = self._categorize_by_strength(result.identified_arguments)
        result.logical_forms_identified = self._categorize_by_logical_form(result.identified_arguments)
        
        # Calculate overall scores
        result = self._calculate_overall_scores(result)
        
        # Identify patterns and weaknesses
        result.common_weaknesses = self._identify_common_weaknesses(result.identified_arguments)
        result.structural_patterns = self._identify_structural_patterns(result.identified_arguments)
        
        # Generate recommendations
        result = self._generate_recommendations(result)
        
        # Calculate confidence metrics
        result.confidence_metrics = self._calculate_confidence_metrics(result)
        
        self.analysis_results[result.analysis_id] = result
        return result.analysis_id
    
    def extract_premises_and_conclusion(self, text: str) -> Dict[str, Any]:
        """
        Extract premises and conclusion from argument text
        
        Args:
            text: Argument text to analyze
            
        Returns:
            Dict: Extracted premises and conclusion
        """
        structure = self._parse_argument_components(text)
        
        return {
            'premises': [p.text for p in structure.premises],
            'conclusion': structure.conclusion.text if structure.conclusion else "",
            'implicit_premises': [p.text for p in structure.implicit_premises],
            'logical_connectives': [c.text_representation for c in structure.logical_connectives],
            'confidence': self._calculate_extraction_confidence(structure)
        }
    
    def evaluate_argument_validity(self, structure: ArgumentStructure) -> Dict[str, Any]:
        """
        Evaluate the logical validity of an argument structure
        
        Args:
            structure: Argument structure to evaluate
            
        Returns:
            Dict: Validity evaluation
        """
        validity_assessment = {
            'is_valid': self._assess_validity(structure),
            'validity_score': self._calculate_validity_score(structure),
            'validity_explanation': self._explain_validity(structure),
            'logical_form': structure.logical_form,
            'inference_quality': self._assess_inference_quality(structure),
            'structural_integrity': self._assess_structural_integrity(structure)
        }
        
        return validity_assessment
    
    def identify_structural_weaknesses(self, analysis_id: str) -> List[Dict[str, Any]]:
        """
        Identify structural weaknesses in analyzed arguments
        
        Args:
            analysis_id: Analysis to examine
            
        Returns:
            List: Detailed weakness analysis
        """
        if analysis_id not in self.analysis_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.analysis_results[analysis_id]
        weaknesses = []
        
        for argument in result.identified_arguments:
            for weakness in argument.structural_weaknesses:
                weakness_detail = {
                    'argument_id': argument.structure_id,
                    'weakness_type': weakness,
                    'description': self._describe_weakness(weakness),
                    'severity': self._assess_weakness_severity(weakness, argument),
                    'improvement_suggestion': self._suggest_weakness_improvement(weakness),
                    'examples': self._provide_weakness_examples(weakness)
                }
                weaknesses.append(weakness_detail)
                
        return weaknesses
    
    def generate_argument_improvement_plan(self, analysis_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive improvement plan for arguments
        
        Args:
            analysis_id: Analysis to improve
            
        Returns:
            Dict: Detailed improvement plan
        """
        if analysis_id not in self.analysis_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.analysis_results[analysis_id]
        
        improvement_plan = {
            'overall_assessment': self._generate_overall_assessment(result),
            'priority_improvements': self._prioritize_improvements(result),
            'structural_enhancements': self._suggest_structural_enhancements(result),
            'logical_strengthening': self._suggest_logical_strengthening(result),
            'evidence_enhancement': self._suggest_evidence_enhancement(result),
            'clarity_improvements': self._suggest_clarity_improvements(result),
            'step_by_step_guide': self._create_improvement_guide(result),
            'resources': self._recommend_learning_resources(result)
        }
        
        return improvement_plan
    
    def compare_argument_structures(self, analysis_ids: List[str]) -> Dict[str, Any]:
        """
        Compare argument structures across multiple analyses
        
        Args:
            analysis_ids: List of analyses to compare
            
        Returns:
            Dict: Comparative analysis
        """
        analyses = [self.analysis_results[aid] for aid in analysis_ids 
                   if aid in self.analysis_results]
        
        if len(analyses) < 2:
            raise ValueError("At least 2 analyses required for comparison")
            
        comparison = {
            'quality_comparison': self._compare_quality_scores(analyses),
            'structural_comparison': self._compare_structural_patterns(analyses),
            'strength_distribution': self._compare_strength_distributions(analyses),
            'common_patterns': self._identify_common_patterns(analyses),
            'best_practices': self._identify_best_practices(analyses),
            'improvement_opportunities': self._identify_comparative_improvements(analyses)
        }
        
        return comparison
    
    def generate_structure_report(self, analysis_id: str,
                                report_specifications: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive argument structure report
        
        Args:
            analysis_id: Analysis to report on
            report_specifications: Report requirements
            
        Returns:
            Dict: Comprehensive structure report
        """
        if analysis_id not in self.analysis_results:
            raise ValueError(f"Analysis {analysis_id} not found")
            
        result = self.analysis_results[analysis_id]
        
        report = {
            'executive_summary': self._generate_structure_summary(result),
            'argument_inventory': self._generate_argument_inventory(result),
            'structural_analysis': self._generate_structural_analysis(result),
            'validity_assessment': self._generate_validity_assessment(result),
            'weakness_analysis': self._generate_weakness_analysis(result),
            'improvement_recommendations': self._generate_improvement_recommendations(result),
            'educational_content': self._generate_educational_content(result),
            'detailed_findings': self._generate_detailed_structure_findings(result)
        }
        
        return report
    
    # Private analysis methods
    def _initialize_premise_indicators(self) -> List[str]:
        """Initialize premise indicator words and phrases"""
        
        return [
            'because', 'since', 'for', 'given that', 'assuming', 'suppose',
            'granted that', 'in view of', 'due to', 'owing to', 'as a result of',
            'seeing that', 'inasmuch as', 'for the reason that', 'on account of',
            'in light of', 'considering that', 'given the fact that'
        ]
    
    def _initialize_conclusion_indicators(self) -> List[str]:
        """Initialize conclusion indicator words and phrases"""
        
        return [
            'therefore', 'thus', 'hence', 'so', 'consequently', 'accordingly',
            'as a result', 'it follows that', 'we can conclude', 'this shows that',
            'this proves that', 'this means that', 'this implies that',
            'the upshot is', 'in conclusion', 'to sum up', 'all things considered'
        ]
    
    def _initialize_logical_connectives(self) -> Dict[str, Dict[str, Any]]:
        """Initialize logical connective patterns"""
        
        return {
            'conjunction': {
                'patterns': ['and', 'also', 'moreover', 'furthermore', 'in addition'],
                'logical_function': 'conjunction',
                'symbol': '∧'
            },
            'disjunction': {
                'patterns': ['or', 'either...or', 'alternatively', 'otherwise'],
                'logical_function': 'disjunction',
                'symbol': '∨'
            },
            'conditional': {
                'patterns': ['if...then', 'implies', 'only if', 'provided that'],
                'logical_function': 'conditional',
                'symbol': '→'
            },
            'biconditional': {
                'patterns': ['if and only if', 'just in case', 'precisely when'],
                'logical_function': 'biconditional',
                'symbol': '↔'
            },
            'negation': {
                'patterns': ['not', 'it is false that', 'it is not the case that'],
                'logical_function': 'negation',
                'symbol': '¬'
            }
        }
    
    def _initialize_argument_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize argument structure patterns"""
        
        return {
            'categorical_syllogism': {
                'pattern': 'All A are B. All B are C. Therefore, all A are C.',
                'components': ['major_premise', 'minor_premise', 'conclusion'],
                'validity_conditions': ['distributed_middle', 'no_illicit_distribution']
            },
            'hypothetical_syllogism': {
                'pattern': 'If P then Q. If Q then R. Therefore, if P then R.',
                'components': ['conditional_premise1', 'conditional_premise2', 'conditional_conclusion'],
                'validity_conditions': ['valid_chain']
            },
            'modus_ponens': {
                'pattern': 'If P then Q. P. Therefore, Q.',
                'components': ['conditional_premise', 'antecedent_premise', 'consequent_conclusion'],
                'validity_conditions': ['affirm_antecedent']
            },
            'modus_tollens': {
                'pattern': 'If P then Q. Not Q. Therefore, not P.',
                'components': ['conditional_premise', 'negated_consequent', 'negated_antecedent'],
                'validity_conditions': ['deny_consequent']
            }
        }
    
    def _initialize_logical_forms(self) -> Dict[LogicalForm, Dict[str, Any]]:
        """Initialize logical form definitions"""
        
        return {
            LogicalForm.MODUS_PONENS: {
                'structure': ['If P then Q', 'P', 'Therefore Q'],
                'valid': True,
                'common_errors': ['affirming_consequent']
            },
            LogicalForm.MODUS_TOLLENS: {
                'structure': ['If P then Q', 'Not Q', 'Therefore not P'],
                'valid': True,
                'common_errors': ['denying_antecedent']
            },
            LogicalForm.HYPOTHETICAL_SYLLOGISM: {
                'structure': ['If P then Q', 'If Q then R', 'Therefore if P then R'],
                'valid': True,
                'common_errors': ['missing_link']
            },
            LogicalForm.CATEGORICAL_SYLLOGISM: {
                'structure': ['All A are B', 'All B are C', 'Therefore all A are C'],
                'valid': True,
                'common_errors': ['undistributed_middle', 'illicit_major', 'illicit_minor']
            }
        }
    
    def _initialize_inference_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize inference rules for validity checking"""
        
        return {
            'universal_instantiation': {
                'rule': 'From ∀x P(x), infer P(a) for any individual a',
                'conditions': ['universal_premise', 'individual_instance']
            },
            'existential_generalization': {
                'rule': 'From P(a) for some individual a, infer ∃x P(x)',
                'conditions': ['individual_instance', 'existence_claim']
            },
            'conjunction_introduction': {
                'rule': 'From P and Q separately, infer P ∧ Q',
                'conditions': ['separate_premises']
            },
            'conjunction_elimination': {
                'rule': 'From P ∧ Q, infer P (or Q)',
                'conditions': ['conjunction_premise']
            }
        }
    
    def _initialize_quality_criteria(self) -> Dict[str, Dict[str, Any]]:
        """Initialize argument quality assessment criteria"""
        
        return {
            'clarity': {
                'indicators': ['precise_language', 'clear_structure', 'explicit_connections'],
                'weight': 0.25
            },
            'coherence': {
                'indicators': ['logical_flow', 'consistent_terms', 'unified_theme'],
                'weight': 0.25
            },
            'completeness': {
                'indicators': ['sufficient_premises', 'explicit_conclusion', 'addressed_counterarguments'],
                'weight': 0.25
            },
            'soundness': {
                'indicators': ['valid_structure', 'true_premises', 'reliable_inferences'],
                'weight': 0.25
            }
        }
    
    def _validate_input_text(self, text: str) -> bool:
        """Validate input text for analysis"""
        
        if not text or len(text.strip()) < 20:
            return False
            
        # Check for basic argument indicators
        indicators = self.premise_indicators + self.conclusion_indicators
        has_indicators = any(indicator in text.lower() for indicator in indicators)
        
        return has_indicators or len(text.split('.')) >= 2
    
    def _identify_argument_structures(self, text: str) -> List[ArgumentStructure]:
        """Identify argument structures in text"""
        
        arguments = []
        
        # Split text into potential argument segments
        segments = self._segment_text_for_arguments(text)
        
        for segment in segments:
            if self._is_potential_argument(segment):
                structure = self._parse_argument_components(segment)
                if structure.premises and structure.conclusion:
                    arguments.append(structure)
                    
        return arguments
    
    def _segment_text_for_arguments(self, text: str) -> List[str]:
        """Segment text into potential argument units"""
        
        # Split by paragraph first
        paragraphs = text.split('\n\n')
        
        segments = []
        for paragraph in paragraphs:
            # Look for conclusion indicators to split further
            for indicator in self.conclusion_indicators:
                if indicator in paragraph.lower():
                    parts = paragraph.split(indicator, 1)
                    if len(parts) == 2:
                        # Potential argument found
                        premise_part = parts[0].strip()
                        conclusion_part = indicator + ' ' + parts[1].strip()
                        full_argument = premise_part + ' ' + conclusion_part
                        segments.append(full_argument)
                        break
            else:
                # No conclusion indicator, check for premise indicators
                sentences = self._split_into_sentences(paragraph)
                if len(sentences) >= 2:
                    segments.append(paragraph)
                    
        return segments
    
    def _is_potential_argument(self, text: str) -> bool:
        """Check if text segment contains a potential argument"""
        
        # Must have at least 2 sentences
        sentences = self._split_into_sentences(text)
        if len(sentences) < 2:
            return False
            
        # Must have some logical indicators
        indicators = self.premise_indicators + self.conclusion_indicators
        has_indicators = any(indicator in text.lower() for indicator in indicators)
        
        return has_indicators
    
    def _parse_argument_components(self, text: str) -> ArgumentStructure:
        """Parse argument components from text"""
        
        structure = ArgumentStructure(argument_text=text)
        
        # Identify sentences
        sentences = self._split_into_sentences(text)
        
        # Identify conclusion
        structure.conclusion = self._identify_conclusion(sentences, text)
        
        # Identify premises
        structure.premises = self._identify_premises(sentences, text, structure.conclusion)
        
        # Identify logical connectives
        structure.logical_connectives = self._identify_logical_connectives(text)
        
        # Identify implicit premises
        structure.implicit_premises = self._identify_implicit_premises(structure)
        
        # Determine argument type
        structure.argument_type = self._determine_argument_type(structure)
        
        # Identify logical form
        structure.logical_form = self._identify_logical_form(structure)
        
        return structure
    
    def _identify_conclusion(self, sentences: List[str], full_text: str) -> Optional[Conclusion]:
        """Identify the conclusion in the argument"""
        
        for i, sentence in enumerate(sentences):
            # Check for conclusion indicators
            for indicator in self.conclusion_indicators:
                if indicator in sentence.lower():
                    # Extract conclusion text after indicator
                    conclusion_text = self._extract_text_after_indicator(sentence, indicator)
                    if conclusion_text:
                        conclusion = Conclusion(
                            text=conclusion_text,
                            normalized_text=self._normalize_text(conclusion_text),
                            sentence_number=i,
                            position=self._find_text_position(conclusion_text, full_text)
                        )
                        return conclusion
                        
        # If no explicit indicator, assume last sentence is conclusion
        if sentences:
            last_sentence = sentences[-1]
            conclusion = Conclusion(
                text=last_sentence,
                normalized_text=self._normalize_text(last_sentence),
                sentence_number=len(sentences) - 1,
                position=self._find_text_position(last_sentence, full_text)
            )
            return conclusion
            
        return None
    
    def _identify_premises(self, sentences: List[str], full_text: str, 
                          conclusion: Optional[Conclusion]) -> List[Premise]:
        """Identify premises in the argument"""
        
        premises = []
        conclusion_sentence = conclusion.sentence_number if conclusion else -1
        
        for i, sentence in enumerate(sentences):
            # Skip conclusion sentence
            if i == conclusion_sentence:
                continue
                
            # Check for premise indicators
            premise_type = PremiseType.SUPPORTING_PREMISE
            for indicator in self.premise_indicators:
                if indicator in sentence.lower():
                    premise_type = PremiseType.SUPPORTING_PREMISE
                    break
                    
            # Create premise
            premise = Premise(
                premise_type=premise_type,
                text=sentence,
                normalized_text=self._normalize_text(sentence),
                sentence_number=i,
                position=self._find_text_position(sentence, full_text)
            )
            
            # Calculate relevance and support
            if conclusion:
                premise.relevance_score = self._calculate_relevance_score(premise, conclusion)
                premise.support_strength = self._calculate_support_strength(premise, conclusion)
                
            premises.append(premise)
            
        return premises
    
    def _identify_logical_connectives(self, text: str) -> List[LogicalConnective]:
        """Identify logical connectives in text"""
        
        connectives = []
        
        for connective_type, data in self.logical_connectives_patterns.items():
            for pattern in data['patterns']:
                matches = list(re.finditer(re.escape(pattern), text, re.IGNORECASE))
                
                for match in matches:
                    connective = LogicalConnective(
                        connective_type=connective_type,
                        text_representation=match.group(),
                        position=(match.start(), match.end()),
                        logical_function=data['logical_function'],
                        strength=self._calculate_connective_strength(match, text)
                    )
                    connectives.append(connective)
                    
        return connectives
    
    def _identify_implicit_premises(self, structure: ArgumentStructure) -> List[Premise]:
        """Identify implicit premises needed for argument validity"""
        
        implicit_premises = []
        
        if not structure.conclusion or not structure.premises:
            return implicit_premises
            
        # Look for logical gaps
        premise_concepts = self._extract_key_concepts(
            [p.text for p in structure.premises]
        )
        conclusion_concepts = self._extract_key_concepts([structure.conclusion.text])
        
        # Find missing conceptual links
        missing_links = conclusion_concepts - premise_concepts
        
        for concept in missing_links:
            implicit_premise = Premise(
                premise_type=PremiseType.IMPLICIT_PREMISE,
                text=f"Implicit assumption involving '{concept}'",
                requires_evidence=True
            )
            implicit_premises.append(implicit_premise)
            
        return implicit_premises
    
    def _determine_argument_type(self, structure: ArgumentStructure) -> ArgumentType:
        """Determine the type of argument"""
        
        # Check for deductive indicators
        deductive_indicators = ['all', 'every', 'necessarily', 'must', 'certainly']
        inductive_indicators = ['probably', 'likely', 'most', 'generally', 'typically']
        
        text = structure.argument_text.lower()
        
        deductive_score = sum(1 for indicator in deductive_indicators if indicator in text)
        inductive_score = sum(1 for indicator in inductive_indicators if indicator in text)
        
        if deductive_score > inductive_score:
            return ArgumentType.DEDUCTIVE
        elif inductive_score > deductive_score:
            return ArgumentType.INDUCTIVE
        else:
            # Default based on structure
            if len(structure.premises) >= 2 and structure.conclusion:
                return ArgumentType.DEDUCTIVE
            else:
                return ArgumentType.INDUCTIVE
    
    def _identify_logical_form(self, structure: ArgumentStructure) -> Optional[LogicalForm]:
        """Identify the logical form of the argument"""
        
        if not structure.premises or not structure.conclusion:
            return None
            
        # Check for specific logical forms
        text = structure.argument_text.lower()
        
        # Modus ponens pattern
        if ('if' in text and 'then' in text and 
            len(structure.premises) == 2):
            return LogicalForm.MODUS_PONENS
            
        # Categorical syllogism pattern
        if ('all' in text and len(structure.premises) == 2):
            return LogicalForm.CATEGORICAL_SYLLOGISM
            
        # Hypothetical syllogism pattern
        if (text.count('if') >= 2 and text.count('then') >= 2):
            return LogicalForm.HYPOTHETICAL_SYLLOGISM
            
        return None
    
    def _analyze_single_argument(self, structure: ArgumentStructure) -> ArgumentStructure:
        """Analyze a single argument structure"""
        
        # Assess validity
        structure.is_valid = self._assess_validity(structure)
        structure.validity_score = self._calculate_validity_score(structure)
        
        # Assess soundness
        structure.is_sound = self._assess_soundness(structure)
        structure.soundness_score = self._calculate_soundness_score(structure)
        
        # Determine strength
        structure.strength = self._determine_argument_strength(structure)
        
        # Identify weaknesses
        structure.structural_weaknesses = self._identify_weaknesses(structure)
        
        # Calculate quality scores
        structure.clarity_score = self._calculate_clarity_score(structure)
        structure.coherence_score = self._calculate_coherence_score(structure)
        structure.completeness_score = self._calculate_completeness_score(structure)
        
        # Generate inference steps
        structure.inference_steps = self._generate_inference_steps(structure)
        
        return structure
    
    def _assess_validity(self, structure: ArgumentStructure) -> bool:
        """Assess logical validity of argument"""
        
        if not structure.premises or not structure.conclusion:
            return False
            
        # Check based on logical form
        if structure.logical_form:
            form_data = self.logical_forms.get(structure.logical_form)
            if form_data and form_data.get('valid'):
                return True
                
        # General validity heuristics
        validity_score = 0.0
        
        # Check premise-conclusion connection
        if self._premises_support_conclusion(structure):
            validity_score += 0.4
            
        # Check for logical consistency
        if not self._has_logical_contradictions(structure):
            validity_score += 0.3
            
        # Check for proper inference
        if self._has_valid_inference(structure):
            validity_score += 0.3
            
        return validity_score >= self.validity_threshold
    
    def _calculate_validity_score(self, structure: ArgumentStructure) -> float:
        """Calculate numerical validity score"""
        
        score = 0.0
        
        # Logical form contribution
        if structure.logical_form:
            form_data = self.logical_forms.get(structure.logical_form)
            if form_data and form_data.get('valid'):
                score += 0.4
                
        # Premise quality
        if structure.premises:
            premise_quality = sum(p.support_strength for p in structure.premises) / len(structure.premises)
            score += premise_quality * 0.3
            
        # Structural integrity
        if not structure.structural_weaknesses:
            score += 0.3
        else:
            weakness_penalty = len(structure.structural_weaknesses) * 0.1
            score += max(0.0, 0.3 - weakness_penalty)
            
        return min(1.0, score)
    
    def _assess_soundness(self, structure: ArgumentStructure) -> Optional[bool]:
        """Assess soundness (validity + true premises)"""
        
        if not structure.is_valid:
            return False
            
        # Check premise truth (simplified assessment)
        if structure.premises:
            true_premises = sum(1 for p in structure.premises 
                              if p.truth_value is True)
            total_premises = len(structure.premises)
            
            # If all premises have known truth values
            known_premises = sum(1 for p in structure.premises 
                               if p.truth_value is not None)
            
            if known_premises == total_premises:
                return true_premises == total_premises
                
        return None  # Cannot determine without premise truth evaluation
    
    def _calculate_soundness_score(self, structure: ArgumentStructure) -> float:
        """Calculate numerical soundness score"""
        
        if not structure.is_valid:
            return 0.0
            
        # Base score for validity
        score = structure.validity_score * 0.5
        
        # Add premise truth assessment
        if structure.premises:
            truth_scores = []
            for premise in structure.premises:
                if premise.truth_value is True:
                    truth_scores.append(1.0)
                elif premise.truth_value is False:
                    truth_scores.append(0.0)
                else:
                    truth_scores.append(0.5)  # Unknown
                    
            avg_truth_score = sum(truth_scores) / len(truth_scores)
            score += avg_truth_score * 0.5
            
        return min(1.0, score)
    
    def _determine_argument_strength(self, structure: ArgumentStructure) -> ArgumentStrength:
        """Determine overall argument strength"""
        
        if not structure.is_valid:
            return ArgumentStrength.INVALID
            
        overall_score = (structure.validity_score + structure.soundness_score + 
                        structure.coherence_score + structure.completeness_score) / 4
        
        for strength, threshold in self.strength_thresholds.items():
            if overall_score >= threshold:
                return strength
                
        return ArgumentStrength.VERY_WEAK
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for analysis"""
        
        # Remove extra whitespace and punctuation
        normalized = re.sub(r'\s+', ' ', text.strip())
        normalized = re.sub(r'[^\w\s]', '', normalized)
        return normalized.lower()
    
    def _find_text_position(self, target: str, full_text: str) -> Tuple[int, int]:
        """Find position of target text in full text"""
        
        start = full_text.find(target)
        if start == -1:
            return (0, 0)
        return (start, start + len(target))
    
    def _extract_text_after_indicator(self, sentence: str, indicator: str) -> str:
        """Extract text that comes after a logical indicator"""
        
        parts = sentence.split(indicator, 1)
        if len(parts) > 1:
            return parts[1].strip()
        return ""
    
    def _calculate_relevance_score(self, premise: Premise, conclusion: Conclusion) -> float:
        """Calculate how relevant a premise is to the conclusion"""
        
        premise_words = set(premise.normalized_text.split())
        conclusion_words = set(conclusion.normalized_text.split())
        
        if not premise_words or not conclusion_words:
            return 0.0
            
        overlap = len(premise_words & conclusion_words)
        total_unique = len(premise_words | conclusion_words)
        
        return overlap / total_unique if total_unique > 0 else 0.0
    
    def _calculate_support_strength(self, premise: Premise, conclusion: Conclusion) -> float:
        """Calculate how strongly a premise supports the conclusion"""
        
        # Base on relevance
        base_strength = premise.relevance_score
        
        # Adjust based on premise type
        if premise.premise_type == PremiseType.MAJOR_PREMISE:
            base_strength *= 1.2
        elif premise.premise_type == PremiseType.SUPPORTING_PREMISE:
            base_strength *= 1.0
        elif premise.premise_type == PremiseType.IMPLICIT_PREMISE:
            base_strength *= 0.8
            
        return min(1.0, base_strength)
    
    def _calculate_connective_strength(self, match, text: str) -> float:
        """Calculate strength of logical connective"""
        
        # Base strength
        strength = 0.7
        
        # Context analysis
        context_window = 50
        start = max(0, match.start() - context_window)
        end = min(len(text), match.end() + context_window)
        context = text[start:end]
        
        # Look for supporting logical structure
        logical_terms = ['if', 'then', 'because', 'therefore', 'since']
        logical_density = sum(1 for term in logical_terms if term in context.lower())
        
        strength += logical_density * 0.05
        
        return min(1.0, strength)
    
    def _extract_key_concepts(self, texts: List[str]) -> Set[str]:
        """Extract key concepts from texts"""
        
        concepts = set()
        
        for text in texts:
            # Simple concept extraction (would use NLP in practice)
            words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
            
            # Filter out common words
            common_words = {'the', 'and', 'but', 'for', 'are', 'with', 'this', 'that'}
            concepts.update(word for word in words if word not in common_words)
            
        return concepts
    
    def _premises_support_conclusion(self, structure: ArgumentStructure) -> bool:
        """Check if premises adequately support conclusion"""
        
        if not structure.premises or not structure.conclusion:
            return False
            
        # Calculate average support strength
        support_scores = [p.support_strength for p in structure.premises]
        avg_support = sum(support_scores) / len(support_scores)
        
        return avg_support >= 0.6
    
    def _has_logical_contradictions(self, structure: ArgumentStructure) -> bool:
        """Check for logical contradictions in argument"""
        
        # Simplified contradiction detection
        texts = [p.text.lower() for p in structure.premises]
        if structure.conclusion:
            texts.append(structure.conclusion.text.lower())
            
        # Look for explicit contradictions
        for i, text1 in enumerate(texts):
            for text2 in texts[i+1:]:
                if self._are_contradictory(text1, text2):
                    return True
                    
        return False
    
    def _are_contradictory(self, text1: str, text2: str) -> bool:
        """Check if two texts are contradictory"""
        
        # Simple contradiction patterns
        if 'not' in text1 and text1.replace('not', '').strip() in text2:
            return True
        if 'not' in text2 and text2.replace('not', '').strip() in text1:
            return True
            
        return False
    
    def _has_valid_inference(self, structure: ArgumentStructure) -> bool:
        """Check for valid logical inference"""
        
        # Check based on logical form
        if structure.logical_form:
            form_data = self.logical_forms.get(structure.logical_form)
            return form_data and form_data.get('valid', False)
            
        # General inference checking
        return len(structure.premises) >= 1 and structure.conclusion is not None


def main():
    """Demonstration of argument structure analyzer"""
    
    print("=== Logical Reasoning - Argument Structure Analyzer ===\n")
    
    # Initialize analyzer
    analyzer = ArgumentStructureAnalyzer()
    
    # Test argument
    test_argument = """
    All humans are mortal. Socrates is a human. Therefore, Socrates is mortal.
    Since the weather has been unusually warm this winter, and scientists have 
    predicted increased temperatures due to climate change, we can conclude that 
    climate change is accelerating.
    """
    
    # Analyze argument structure
    analysis_id = analyzer.analyze_argument_structure({
        'text': test_argument,
        'context': 'Classical and contemporary arguments'
    })
    
    result = analyzer.analysis_results[analysis_id]
    
    print(f"Analysis completed: {analysis_id}")
    print(f"Arguments identified: {result.total_arguments}")
    print(f"Overall argument quality: {result.overall_argument_quality:.3f}")
    
    print(f"\nArgument Analysis:")
    for i, arg in enumerate(result.identified_arguments):
        print(f"\nArgument {i+1}:")
        print(f"  Type: {arg.argument_type.value}")
        print(f"  Logical Form: {arg.logical_form.value if arg.logical_form else 'Unknown'}")
        print(f"  Validity: {arg.is_valid}")
        print(f"  Strength: {arg.strength.value}")
        print(f"  Premises: {len(arg.premises)}")
        if arg.conclusion:
            print(f"  Conclusion: {arg.conclusion.text[:50]}...")
            
        if arg.structural_weaknesses:
            print(f"  Weaknesses: {[w.value for w in arg.structural_weaknesses]}")
    
    # Extract premises and conclusion
    extraction = analyzer.extract_premises_and_conclusion(
        "All birds can fly. Penguins are birds. Therefore, penguins can fly."
    )
    
    print(f"\nPremise/Conclusion Extraction:")
    print(f"Premises: {extraction['premises']}")
    print(f"Conclusion: {extraction['conclusion']}")
    print(f"Extraction confidence: {extraction['confidence']:.3f}")
    
    # Identify structural weaknesses
    weaknesses = analyzer.identify_structural_weaknesses(analysis_id)
    print(f"\nStructural weaknesses identified: {len(weaknesses)}")
    
    # Generate improvement plan
    improvement_plan = analyzer.generate_argument_improvement_plan(analysis_id)
    print(f"Improvement plan sections: {len(improvement_plan)} sections")
    
    print(f"\nArgument Structure Analyzer demonstration completed")


if __name__ == "__main__":
    main()