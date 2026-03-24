"""
Logical Reasoning - Reasoning Validator
Advanced logical consistency and soundness evaluation system.

This module provides comprehensive reasoning validation capabilities including:
- Logical consistency checking and contradiction detection
- Soundness evaluation with truth value assessment
- Inference rule validation and logical form verification
- Reasoning strength measurement and quality scoring
- Educational feedback for logical improvement
- Academic and professional reasoning assessment
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union, Set
from datetime import datetime
from enum import Enum
import re
import uuid
import math
from collections import Counter, defaultdict


class LogicalRule(Enum):
    """Logical inference rules"""
    MODUS_PONENS = "modus_ponens"
    MODUS_TOLLENS = "modus_tollens"
    HYPOTHETICAL_SYLLOGISM = "hypothetical_syllogism"
    DISJUNCTIVE_SYLLOGISM = "disjunctive_syllogism"
    CONJUNCTION_INTRODUCTION = "conjunction_introduction"
    CONJUNCTION_ELIMINATION = "conjunction_elimination"
    DISJUNCTION_INTRODUCTION = "disjunction_introduction"
    UNIVERSAL_INSTANTIATION = "universal_instantiation"
    EXISTENTIAL_GENERALIZATION = "existential_generalization"
    UNIVERSAL_GENERALIZATION = "universal_generalization"
    EXISTENTIAL_INSTANTIATION = "existential_instantiation"


class ConsistencyLevel(Enum):
    """Levels of logical consistency"""
    PERFECTLY_CONSISTENT = "perfectly_consistent"
    MOSTLY_CONSISTENT = "mostly_consistent"
    MODERATELY_CONSISTENT = "moderately_consistent"
    SOMEWHAT_INCONSISTENT = "somewhat_inconsistent"
    HIGHLY_INCONSISTENT = "highly_inconsistent"
    CONTRADICTORY = "contradictory"


class SoundnessLevel(Enum):
    """Levels of argument soundness"""
    PERFECTLY_SOUND = "perfectly_sound"
    HIGHLY_SOUND = "highly_sound"
    MODERATELY_SOUND = "moderately_sound"
    QUESTIONABLY_SOUND = "questionably_sound"
    UNSOUND = "unsound"
    INVALID = "invalid"


class ReasoningStrength(Enum):
    """Overall reasoning strength levels"""
    EXCELLENT = "excellent"
    STRONG = "strong"
    ADEQUATE = "adequate"
    WEAK = "weak"
    POOR = "poor"
    INVALID = "invalid"


class LogicalError(Enum):
    """Types of logical errors"""
    CONTRADICTION = "contradiction"
    NON_SEQUITUR = "non_sequitur"
    CIRCULAR_REASONING = "circular_reasoning"
    INVALID_INFERENCE = "invalid_inference"
    FALSE_PREMISE = "false_premise"
    MISSING_PREMISE = "missing_premise"
    IRRELEVANT_PREMISE = "irrelevant_premise"
    EQUIVOCATION = "equivocation"
    AMBIGUITY = "ambiguity"
    INCONSISTENT_DEFINITION = "inconsistent_definition"


@dataclass
class LogicalStatement:
    """Individual logical statement for analysis"""
    statement_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Content
    text: str = ""
    normalized_form: str = ""
    logical_form: str = ""
    position: Tuple[int, int] = (0, 0)
    
    # Logical properties
    statement_type: str = ""  # universal, particular, conditional, etc.
    logical_variables: Set[str] = field(default_factory=set)
    predicates: Set[str] = field(default_factory=set)
    quantifiers: List[str] = field(default_factory=list)
    
    # Truth evaluation
    truth_value: Optional[bool] = None
    truth_conditions: List[str] = field(default_factory=list)
    empirical_basis: str = ""
    verification_method: str = ""
    
    # Consistency analysis
    consistent_with: List[str] = field(default_factory=list)
    contradicts: List[str] = field(default_factory=list)
    depends_on: List[str] = field(default_factory=list)
    
    # Quality metrics
    clarity_score: float = 0.0
    precision_score: float = 0.0
    testability_score: float = 0.0


@dataclass
class InferenceValidation:
    """Validation of a logical inference"""
    validation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Inference details
    premise_ids: List[str] = field(default_factory=list)
    conclusion_id: str = ""
    inference_rule: Optional[LogicalRule] = None
    
    # Validity assessment
    is_valid: bool = False
    validity_score: float = 0.0
    validity_explanation: str = ""
    
    # Rule application
    rule_correctly_applied: bool = False
    rule_application_notes: str = ""
    
    # Alternative inferences
    possible_valid_inferences: List[str] = field(default_factory=list)
    common_errors: List[str] = field(default_factory=list)
    
    # Improvement suggestions
    correction_suggestions: List[str] = field(default_factory=list)


@dataclass
class ConsistencyCheck:
    """Logical consistency analysis"""
    check_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Statements being checked
    statement_ids: List[str] = field(default_factory=list)
    
    # Consistency results
    is_consistent: bool = True
    consistency_level: ConsistencyLevel = ConsistencyLevel.PERFECTLY_CONSISTENT
    consistency_score: float = 1.0
    
    # Contradictions found
    contradictions: List[Tuple[str, str]] = field(default_factory=list)
    contradiction_explanations: List[str] = field(default_factory=list)
    
    # Resolution suggestions
    resolution_strategies: List[str] = field(default_factory=list)
    priority_contradictions: List[str] = field(default_factory=list)


@dataclass
class SoundnessEvaluation:
    """Soundness evaluation of reasoning"""
    evaluation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Validity component
    is_valid: bool = False
    validity_score: float = 0.0
    validity_issues: List[str] = field(default_factory=list)
    
    # Truth component
    premise_truth_values: Dict[str, Optional[bool]] = field(default_factory=dict)
    uncertain_premises: List[str] = field(default_factory=list)
    false_premises: List[str] = field(default_factory=list)
    
    # Overall soundness
    is_sound: Optional[bool] = None
    soundness_level: SoundnessLevel = SoundnessLevel.QUESTIONABLY_SOUND
    soundness_score: float = 0.0
    
    # Detailed analysis
    soundness_explanation: str = ""
    evidence_requirements: List[str] = field(default_factory=list)
    verification_steps: List[str] = field(default_factory=list)


@dataclass
class ReasoningValidationResult:
    """Comprehensive reasoning validation result"""
    validation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    analyzed_text: str = ""
    validation_timestamp: datetime = field(default_factory=datetime.now)
    
    # Logical statements
    logical_statements: List[LogicalStatement] = field(default_factory=list)
    total_statements: int = 0
    
    # Inference validations
    inference_validations: List[InferenceValidation] = field(default_factory=list)
    valid_inferences: int = 0
    invalid_inferences: int = 0
    
    # Consistency analysis
    consistency_checks: List[ConsistencyCheck] = field(default_factory=list)
    overall_consistency: ConsistencyLevel = ConsistencyLevel.PERFECTLY_CONSISTENT
    total_contradictions: int = 0
    
    # Soundness evaluation
    soundness_evaluations: List[SoundnessEvaluation] = field(default_factory=list)
    overall_soundness: SoundnessLevel = SoundnessLevel.QUESTIONABLY_SOUND
    
    # Overall assessment
    reasoning_strength: ReasoningStrength = ReasoningStrength.ADEQUATE
    logical_quality_score: float = 0.0
    reasoning_coherence_score: float = 0.0
    evidence_adequacy_score: float = 0.0
    
    # Errors and issues
    logical_errors: List[LogicalError] = field(default_factory=list)
    critical_issues: List[str] = field(default_factory=list)
    minor_issues: List[str] = field(default_factory=list)
    
    # Improvement recommendations
    validity_improvements: List[str] = field(default_factory=list)
    consistency_improvements: List[str] = field(default_factory=list)
    soundness_improvements: List[str] = field(default_factory=list)
    evidence_improvements: List[str] = field(default_factory=list)
    
    # Educational content
    logical_principles: List[str] = field(default_factory=list)
    reasoning_tips: List[str] = field(default_factory=list)
    
    # Analysis metadata
    confidence_metrics: Dict[str, float] = field(default_factory=dict)
    validation_limitations: List[str] = field(default_factory=list)
    methodology_notes: str = ""


class ReasoningValidator:
    """
    Advanced logical consistency and soundness evaluation system
    """
    
    def __init__(self):
        self.validator_name = "LogicalReasoningValidator"
        self.version = "1.0.0"
        
        # Validation results storage
        self.validation_results: Dict[str, ReasoningValidationResult] = {}
        
        # Logical knowledge base
        self.inference_rules = self._initialize_inference_rules()
        self.logical_patterns = self._initialize_logical_patterns()
        self.consistency_rules = self._initialize_consistency_rules()
        self.truth_evaluation_methods = self._initialize_truth_evaluation()
        
        # Educational content
        self.logical_principles = self._initialize_logical_principles()
        self.reasoning_guidelines = self._initialize_reasoning_guidelines()
        
        # Validation thresholds
        self.validity_threshold = 0.7
        self.consistency_threshold = 0.8
        self.soundness_threshold = 0.75
        
        # Quality standards
        self.minimum_evidence_threshold = 0.6
        self.clarity_requirement = 0.5
        
    def validate_reasoning(self, validation_request: Dict[str, Any]) -> str:
        """
        Perform comprehensive reasoning validation
        
        Args:
            validation_request: Text and validation parameters
            
        Returns:
            str: Validation result ID
        """
        # Create validation result
        result = ReasoningValidationResult(
            analyzed_text=validation_request.get('text', ''),
            methodology_notes=validation_request.get('context', '')
        )
        
        # Parse logical statements
        result.logical_statements = self._parse_logical_statements(result.analyzed_text)
        result.total_statements = len(result.logical_statements)
        
        # Validate inferences
        result.inference_validations = self._validate_inferences(result.logical_statements)
        result.valid_inferences = sum(1 for v in result.inference_validations if v.is_valid)
        result.invalid_inferences = len(result.inference_validations) - result.valid_inferences
        
        # Check consistency
        result.consistency_checks = self._check_consistency(result.logical_statements)
        result.overall_consistency = self._determine_overall_consistency(result.consistency_checks)
        result.total_contradictions = sum(len(c.contradictions) for c in result.consistency_checks)
        
        # Evaluate soundness
        result.soundness_evaluations = self._evaluate_soundness(result.logical_statements, 
                                                               result.inference_validations)
        result.overall_soundness = self._determine_overall_soundness(result.soundness_evaluations)
        
        # Assess overall reasoning strength
        result.reasoning_strength = self._assess_reasoning_strength(result)
        
        # Calculate quality scores
        result = self._calculate_quality_scores(result)
        
        # Identify logical errors
        result.logical_errors = self._identify_logical_errors(result)
        
        # Generate improvement recommendations
        result = self._generate_improvement_recommendations(result)
        
        # Add educational content
        result = self._add_educational_content(result)
        
        # Calculate confidence metrics
        result.confidence_metrics = self._calculate_confidence_metrics(result)
        
        self.validation_results[result.validation_id] = result
        return result.validation_id
    
    def check_logical_consistency(self, statements: List[str]) -> Dict[str, Any]:
        """
        Check logical consistency of a set of statements
        
        Args:
            statements: List of statements to check
            
        Returns:
            Dict: Consistency analysis
        """
        logical_statements = []
        for i, stmt in enumerate(statements):
            logical_stmt = LogicalStatement(
                text=stmt,
                normalized_form=self._normalize_statement(stmt),
                position=(0, len(stmt))
            )
            logical_statements.append(logical_stmt)
            
        consistency_checks = self._check_consistency(logical_statements)
        
        return {
            'is_consistent': all(check.is_consistent for check in consistency_checks),
            'consistency_level': self._determine_overall_consistency(consistency_checks),
            'contradictions': [check.contradictions for check in consistency_checks],
            'resolution_strategies': [check.resolution_strategies for check in consistency_checks],
            'detailed_analysis': consistency_checks
        }
    
    def validate_inference(self, premises: List[str], conclusion: str, 
                         claimed_rule: Optional[str] = None) -> Dict[str, Any]:
        """
        Validate a specific logical inference
        
        Args:
            premises: List of premise statements
            conclusion: Conclusion statement
            claimed_rule: Claimed inference rule (optional)
            
        Returns:
            Dict: Inference validation
        """
        # Create logical statements
        premise_statements = []
        for premise in premises:
            stmt = LogicalStatement(
                text=premise,
                normalized_form=self._normalize_statement(premise)
            )
            premise_statements.append(stmt)
            
        conclusion_statement = LogicalStatement(
            text=conclusion,
            normalized_form=self._normalize_statement(conclusion)
        )
        
        # Validate the inference
        validation = self._validate_single_inference(premise_statements, conclusion_statement, claimed_rule)
        
        return {
            'is_valid': validation.is_valid,
            'validity_score': validation.validity_score,
            'explanation': validation.validity_explanation,
            'rule_used': validation.inference_rule,
            'rule_correctly_applied': validation.rule_correctly_applied,
            'suggestions': validation.correction_suggestions,
            'alternatives': validation.possible_valid_inferences
        }
    
    def evaluate_argument_soundness(self, premises: List[str], conclusion: str,
                                  evidence: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Evaluate the soundness of an argument
        
        Args:
            premises: List of premise statements
            conclusion: Conclusion statement
            evidence: Evidence for premise truth (optional)
            
        Returns:
            Dict: Soundness evaluation
        """
        # Create logical statements
        logical_statements = []
        for premise in premises:
            stmt = LogicalStatement(
                text=premise,
                normalized_form=self._normalize_statement(premise)
            )
            logical_statements.append(stmt)
            
        conclusion_stmt = LogicalStatement(
            text=conclusion,
            normalized_form=self._normalize_statement(conclusion)
        )
        logical_statements.append(conclusion_stmt)
        
        # Evaluate soundness
        soundness_eval = self._evaluate_single_soundness(logical_statements, evidence or {})
        
        return {
            'is_sound': soundness_eval.is_sound,
            'soundness_level': soundness_eval.soundness_level,
            'soundness_score': soundness_eval.soundness_score,
            'validity_assessment': {
                'is_valid': soundness_eval.is_valid,
                'validity_score': soundness_eval.validity_score,
                'issues': soundness_eval.validity_issues
            },
            'truth_assessment': {
                'premise_truth_values': soundness_eval.premise_truth_values,
                'uncertain_premises': soundness_eval.uncertain_premises,
                'false_premises': soundness_eval.false_premises
            },
            'explanation': soundness_eval.soundness_explanation,
            'evidence_requirements': soundness_eval.evidence_requirements
        }
    
    def identify_logical_errors(self, validation_id: str) -> List[Dict[str, Any]]:
        """
        Identify specific logical errors in validated reasoning
        
        Args:
            validation_id: Validation to examine
            
        Returns:
            List: Detailed error analysis
        """
        if validation_id not in self.validation_results:
            raise ValueError(f"Validation {validation_id} not found")
            
        result = self.validation_results[validation_id]
        errors = []
        
        for error_type in result.logical_errors:
            error_details = {
                'error_type': error_type,
                'description': self._describe_logical_error(error_type),
                'instances': self._find_error_instances(error_type, result),
                'severity': self._assess_error_severity(error_type),
                'correction_method': self._get_error_correction_method(error_type),
                'examples': self._provide_error_examples(error_type)
            }
            errors.append(error_details)
            
        return errors
    
    def generate_reasoning_improvement_plan(self, validation_id: str) -> Dict[str, Any]:
        """
        Generate comprehensive reasoning improvement plan
        
        Args:
            validation_id: Validation to improve
            
        Returns:
            Dict: Detailed improvement plan
        """
        if validation_id not in self.validation_results:
            raise ValueError(f"Validation {validation_id} not found")
            
        result = self.validation_results[validation_id]
        
        improvement_plan = {
            'overall_assessment': self._generate_reasoning_assessment(result),
            'priority_areas': self._identify_priority_improvement_areas(result),
            'validity_improvements': self._create_validity_improvement_plan(result),
            'consistency_improvements': self._create_consistency_improvement_plan(result),
            'soundness_improvements': self._create_soundness_improvement_plan(result),
            'evidence_improvements': self._create_evidence_improvement_plan(result),
            'logical_skill_development': self._recommend_skill_development(result),
            'practice_exercises': self._generate_practice_exercises(result),
            'learning_resources': self._recommend_learning_resources(result)
        }
        
        return improvement_plan
    
    def generate_validation_report(self, validation_id: str,
                                 report_specifications: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive reasoning validation report
        
        Args:
            validation_id: Validation to report on
            report_specifications: Report requirements
            
        Returns:
            Dict: Comprehensive validation report
        """
        if validation_id not in self.validation_results:
            raise ValueError(f"Validation {validation_id} not found")
            
        result = self.validation_results[validation_id]
        
        report = {
            'executive_summary': self._generate_validation_summary(result),
            'logical_analysis': self._generate_logical_analysis(result),
            'consistency_assessment': self._generate_consistency_assessment(result),
            'soundness_evaluation': self._generate_soundness_evaluation_report(result),
            'error_analysis': self._generate_error_analysis(result),
            'quality_metrics': self._generate_quality_metrics_report(result),
            'improvement_recommendations': self._generate_improvement_report(result),
            'educational_insights': self._generate_educational_insights(result),
            'methodology_appendix': self._generate_methodology_appendix()
        }
        
        return report
    
    # Private validation methods
    def _initialize_inference_rules(self) -> Dict[LogicalRule, Dict[str, Any]]:
        """Initialize logical inference rules"""
        
        return {
            LogicalRule.MODUS_PONENS: {
                'pattern': ['If P then Q', 'P', 'Therefore Q'],
                'conditions': ['conditional_premise', 'antecedent_affirmation'],
                'validity': True,
                'common_errors': ['affirming_consequent']
            },
            LogicalRule.MODUS_TOLLENS: {
                'pattern': ['If P then Q', 'Not Q', 'Therefore not P'],
                'conditions': ['conditional_premise', 'consequent_denial'],
                'validity': True,
                'common_errors': ['denying_antecedent']
            },
            LogicalRule.HYPOTHETICAL_SYLLOGISM: {
                'pattern': ['If P then Q', 'If Q then R', 'Therefore if P then R'],
                'conditions': ['chain_conditionals', 'valid_linkage'],
                'validity': True,
                'common_errors': ['broken_chain']
            },
            LogicalRule.DISJUNCTIVE_SYLLOGISM: {
                'pattern': ['P or Q', 'Not P', 'Therefore Q'],
                'conditions': ['disjunctive_premise', 'elimination'],
                'validity': True,
                'common_errors': ['affirming_disjunct']
            },
            LogicalRule.UNIVERSAL_INSTANTIATION: {
                'pattern': ['All X are Y', 'a is X', 'Therefore a is Y'],
                'conditions': ['universal_premise', 'instance_identification'],
                'validity': True,
                'common_errors': ['hasty_generalization']
            }
        }
    
    def _initialize_logical_patterns(self) -> Dict[str, List[str]]:
        """Initialize logical statement patterns"""
        
        return {
            'universal_statements': [
                r'\ball\s+\w+\s+are\b', r'\bevery\s+\w+\s+is\b',
                r'\bwhenever\b', r'\balways\b'
            ],
            'particular_statements': [
                r'\bsome\s+\w+\s+are\b', r'\bthere\s+exists?\b',
                r'\bat\s+least\s+one\b', r'\bsometimes\b'
            ],
            'conditional_statements': [
                r'\bif\s+.*\s+then\b', r'\bwhenever\s+.*\s+then\b',
                r'\bimplies\b', r'\bonly\s+if\b'
            ],
            'negative_statements': [
                r'\bnot?\s+\w+', r'\bno\s+\w+\s+are\b',
                r'\bnever\b', r'\bnothing\b'
            ]
        }
    
    def _initialize_consistency_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize logical consistency rules"""
        
        return {
            'non_contradiction': {
                'rule': 'A statement cannot be both true and false',
                'patterns': ['direct_contradiction', 'implicit_contradiction'],
                'severity': 'critical'
            },
            'transitivity': {
                'rule': 'If A implies B and B implies C, then A implies C',
                'patterns': ['transitive_chain', 'circular_implication'],
                'severity': 'major'
            },
            'consistency_of_definitions': {
                'rule': 'Terms must be used consistently throughout',
                'patterns': ['term_equivocation', 'definition_drift'],
                'severity': 'moderate'
            }
        }
    
    def _initialize_truth_evaluation(self) -> Dict[str, Dict[str, Any]]:
        """Initialize truth evaluation methods"""
        
        return {
            'empirical_verification': {
                'method': 'Check against observable evidence',
                'applicability': ['factual_claims', 'causal_claims'],
                'confidence': 'high'
            },
            'logical_necessity': {
                'method': 'Check logical entailment',
                'applicability': ['definitional_claims', 'logical_truths'],
                'confidence': 'very_high'
            },
            'expert_consensus': {
                'method': 'Check against expert opinion',
                'applicability': ['specialized_claims', 'normative_claims'],
                'confidence': 'moderate'
            },
            'coherence_test': {
                'method': 'Check consistency with accepted beliefs',
                'applicability': ['theoretical_claims', 'interpretive_claims'],
                'confidence': 'moderate'
            }
        }
    
    def _initialize_logical_principles(self) -> List[str]:
        """Initialize logical principles for education"""
        
        return [
            "Law of Identity: A = A (everything is identical to itself)",
            "Law of Non-Contradiction: ¬(P ∧ ¬P) (no contradiction can be true)",
            "Law of Excluded Middle: P ∨ ¬P (every proposition is either true or false)",
            "Principle of Sufficient Reason: every fact has an explanation",
            "Principle of Parsimony: simpler explanations are preferable",
            "Principle of Charity: interpret arguments in their strongest form"
        ]
    
    def _initialize_reasoning_guidelines(self) -> List[str]:
        """Initialize reasoning guidelines"""
        
        return [
            "Clearly state your premises and conclusion",
            "Use valid inference rules",
            "Ensure premises are true or well-supported",
            "Check for consistency throughout your reasoning",
            "Consider alternative explanations and counterarguments",
            "Define terms clearly and use them consistently"
        ]
    
    def _parse_logical_statements(self, text: str) -> List[LogicalStatement]:
        """Parse text into logical statements"""
        
        statements = []
        sentences = self._split_into_sentences(text)
        
        for i, sentence in enumerate(sentences):
            statement = LogicalStatement(
                text=sentence,
                normalized_form=self._normalize_statement(sentence),
                position=self._find_sentence_position(sentence, text)
            )
            
            # Analyze logical properties
            statement.statement_type = self._identify_statement_type(sentence)
            statement.logical_variables = self._extract_logical_variables(sentence)
            statement.predicates = self._extract_predicates(sentence)
            statement.quantifiers = self._extract_quantifiers(sentence)
            
            # Calculate quality scores
            statement.clarity_score = self._calculate_statement_clarity(sentence)
            statement.precision_score = self._calculate_statement_precision(sentence)
            statement.testability_score = self._calculate_statement_testability(sentence)
            
            statements.append(statement)
            
        return statements
    
    def _normalize_statement(self, statement: str) -> str:
        """Normalize statement for logical analysis"""
        
        # Remove extra whitespace and punctuation
        normalized = re.sub(r'\s+', ' ', statement.strip())
        normalized = re.sub(r'[^\w\s]', '', normalized)
        return normalized.lower()
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _find_sentence_position(self, sentence: str, full_text: str) -> Tuple[int, int]:
        """Find position of sentence in full text"""
        
        start = full_text.find(sentence)
        if start == -1:
            return (0, 0)
        return (start, start + len(sentence))
    
    def _identify_statement_type(self, statement: str) -> str:
        """Identify the type of logical statement"""
        
        statement_lower = statement.lower()
        
        # Check for universal statements
        for pattern in self.logical_patterns['universal_statements']:
            if re.search(pattern, statement_lower):
                return 'universal'
                
        # Check for particular statements
        for pattern in self.logical_patterns['particular_statements']:
            if re.search(pattern, statement_lower):
                return 'particular'
                
        # Check for conditional statements
        for pattern in self.logical_patterns['conditional_statements']:
            if re.search(pattern, statement_lower):
                return 'conditional'
                
        # Check for negative statements
        for pattern in self.logical_patterns['negative_statements']:
            if re.search(pattern, statement_lower):
                return 'negative'
                
        return 'simple'
    
    def _extract_logical_variables(self, statement: str) -> Set[str]:
        """Extract logical variables from statement"""
        
        # Simple variable extraction (would be more sophisticated in practice)
        variables = set()
        
        # Look for terms that could be variables
        words = re.findall(r'\b[a-zA-Z]+\b', statement)
        
        # Filter for potential variables (simplified)
        logical_terms = {'all', 'some', 'every', 'no', 'if', 'then', 'and', 'or', 'not'}
        variables.update(word.lower() for word in words 
                        if word.lower() not in logical_terms and len(word) > 2)
        
        return variables
    
    def _extract_predicates(self, statement: str) -> Set[str]:
        """Extract predicates from statement"""
        
        predicates = set()
        
        # Look for verb phrases and adjectives
        verbs_adjectives = re.findall(r'\b(?:is|are|was|were)\s+(\w+)', statement.lower())
        predicates.update(verbs_adjectives)
        
        return predicates
    
    def _extract_quantifiers(self, statement: str) -> List[str]:
        """Extract quantifiers from statement"""
        
        quantifiers = []
        quantifier_words = ['all', 'every', 'some', 'many', 'few', 'most', 'no', 'none']
        
        for word in quantifier_words:
            if word in statement.lower():
                quantifiers.append(word)
                
        return quantifiers
    
    def _calculate_statement_clarity(self, statement: str) -> float:
        """Calculate clarity score for statement"""
        
        score = 0.7  # Base score
        
        # Adjust based on length and complexity
        word_count = len(statement.split())
        if 5 <= word_count <= 20:
            score += 0.1
        elif word_count > 30:
            score -= 0.2
            
        # Adjust based on ambiguous terms
        ambiguous_terms = ['thing', 'stuff', 'it', 'this', 'that']
        ambiguity_penalty = sum(0.05 for term in ambiguous_terms if term in statement.lower())
        score -= ambiguity_penalty
        
        return max(0.0, min(1.0, score))
    
    def _calculate_statement_precision(self, statement: str) -> float:
        """Calculate precision score for statement"""
        
        score = 0.6  # Base score
        
        # Look for specific, measurable terms
        precise_indicators = ['exactly', 'precisely', 'specifically', 'measured', 'defined']
        vague_indicators = ['somewhat', 'rather', 'kind of', 'sort of', 'generally']
        
        precision_boost = sum(0.1 for indicator in precise_indicators 
                            if indicator in statement.lower())
        vagueness_penalty = sum(0.1 for indicator in vague_indicators 
                              if indicator in statement.lower())
        
        score += precision_boost - vagueness_penalty
        
        return max(0.0, min(1.0, score))
    
    def _calculate_statement_testability(self, statement: str) -> float:
        """Calculate testability score for statement"""
        
        score = 0.5  # Base score
        
        # Look for empirically testable claims
        testable_indicators = ['observe', 'measure', 'test', 'verify', 'evidence']
        untestable_indicators = ['believe', 'feel', 'think', 'opinion', 'prefer']
        
        testability_boost = sum(0.15 for indicator in testable_indicators 
                              if indicator in statement.lower())
        untestability_penalty = sum(0.1 for indicator in untestable_indicators 
                                  if indicator in statement.lower())
        
        score += testability_boost - untestability_penalty
        
        return max(0.0, min(1.0, score))


def main():
    """Demonstration of reasoning validator"""
    
    print("=== Logical Reasoning - Reasoning Validator ===\n")
    
    # Initialize validator
    validator = ReasoningValidator()
    
    # Test reasoning
    test_reasoning = """
    All humans are mortal. Socrates is a human. Therefore, Socrates is mortal.
    If it rains, then the streets will be wet. It is raining. Thus, the streets are wet.
    All birds can fly. Penguins are birds. Therefore, penguins can fly.
    """
    
    # Validate reasoning
    validation_id = validator.validate_reasoning({
        'text': test_reasoning,
        'context': 'Mixed valid and invalid arguments'
    })
    
    result = validator.validation_results[validation_id]
    
    print(f"Validation completed: {validation_id}")
    print(f"Statements analyzed: {result.total_statements}")
    print(f"Valid inferences: {result.valid_inferences}")
    print(f"Invalid inferences: {result.invalid_inferences}")
    print(f"Overall consistency: {result.overall_consistency.value}")
    print(f"Overall soundness: {result.overall_soundness.value}")
    print(f"Reasoning strength: {result.reasoning_strength.value}")
    print(f"Logical quality score: {result.logical_quality_score:.3f}")
    
    print(f"\nLogical errors found:")
    for error in result.logical_errors:
        print(f"- {error.value.replace('_', ' ').title()}")
    
    # Test specific inference validation
    premises = ["If it rains, then the ground gets wet", "It is raining"]
    conclusion = "The ground gets wet"
    
    inference_validation = validator.validate_inference(premises, conclusion, "modus_ponens")
    
    print(f"\nInference Validation:")
    print(f"Valid: {inference_validation['is_valid']}")
    print(f"Score: {inference_validation['validity_score']:.3f}")
    print(f"Rule: {inference_validation['rule_used']}")
    print(f"Explanation: {inference_validation['explanation']}")
    
    # Test consistency checking
    statements = [
        "All cats are mammals",
        "Some cats are not mammals",
        "Fluffy is a cat"
    ]
    
    consistency_check = validator.check_logical_consistency(statements)
    
    print(f"\nConsistency Check:")
    print(f"Consistent: {consistency_check['is_consistent']}")
    print(f"Level: {consistency_check['consistency_level'].value}")
    
    # Test soundness evaluation
    soundness_eval = validator.evaluate_argument_soundness(
        ["All men are mortal", "Socrates is a man"],
        "Socrates is mortal"
    )
    
    print(f"\nSoundness Evaluation:")
    print(f"Sound: {soundness_eval['is_sound']}")
    print(f"Level: {soundness_eval['soundness_level'].value}")
    print(f"Score: {soundness_eval['soundness_score']:.3f}")
    
    # Generate improvement plan
    improvement_plan = validator.generate_reasoning_improvement_plan(validation_id)
    print(f"\nImprovement plan sections: {len(improvement_plan)} areas")
    
    # Generate comprehensive report
    report = validator.generate_validation_report(validation_id, {
        'format': 'detailed',
        'include_examples': True
    })
    
    print(f"Comprehensive report sections: {len(report)} sections")
    
    print(f"\nReasoning Validator demonstration completed")


if __name__ == "__main__":
    main()