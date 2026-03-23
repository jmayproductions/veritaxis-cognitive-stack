"""
Forensic Linguistics - Linguistic Profiling Module
Advanced demographic and behavioral analysis through linguistic patterns.

This module provides comprehensive linguistic profiling capabilities including:
- Demographic analysis (age, gender, education, socioeconomic status)
- Geographic origin and dialect identification
- Behavioral characteristics and personality assessment
- Native language detection and proficiency evaluation
- FBI-standard methodologies for forensic linguistic investigation
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime
from enum import Enum
import re
import math
import statistics
from collections import Counter, defaultdict
import uuid


class DemographicCategory(Enum):
    """Demographic analysis categories"""
    AGE_GROUP = "age_group"
    GENDER = "gender"
    EDUCATION_LEVEL = "education_level"
    SOCIOECONOMIC_STATUS = "socioeconomic_status"
    OCCUPATION_TYPE = "occupation_type"
    NATIVE_LANGUAGE = "native_language"
    GEOGRAPHIC_ORIGIN = "geographic_origin"


class AgeGroup(Enum):
    """Age group classifications"""
    TEENAGER = "teenager"  # 13-19
    YOUNG_ADULT = "young_adult"  # 20-35
    MIDDLE_AGED = "middle_aged"  # 36-55
    OLDER_ADULT = "older_adult"  # 56+
    INSUFFICIENT_DATA = "insufficient_data"


class EducationLevel(Enum):
    """Education level classifications"""
    HIGH_SCHOOL = "high_school"
    SOME_COLLEGE = "some_college"
    COLLEGE_GRADUATE = "college_graduate"
    ADVANCED_DEGREE = "advanced_degree"
    INSUFFICIENT_DATA = "insufficient_data"


class GeographicRegion(Enum):
    """Geographic origin classifications"""
    NORTHEAST_US = "northeast_us"
    SOUTHEAST_US = "southeast_us"
    MIDWEST_US = "midwest_us"
    SOUTHWEST_US = "southwest_us"
    WEST_COAST_US = "west_coast_us"
    CANADA = "canada"
    UK_IRELAND = "uk_ireland"
    AUSTRALIA_NZ = "australia_nz"
    NON_NATIVE_ENGLISH = "non_native_english"
    INSUFFICIENT_DATA = "insufficient_data"


class PersonalityTrait(Enum):
    """Personality trait classifications"""
    EXTROVERSION = "extroversion"
    CONSCIENTIOUSNESS = "conscientiousness"
    AGREEABLENESS = "agreeableness"
    NEUROTICISM = "neuroticism"
    OPENNESS = "openness"
    ASSERTIVENESS = "assertiveness"
    ANALYTICAL_THINKING = "analytical_thinking"


@dataclass
class LinguisticFeature:
    """Individual linguistic feature for profiling"""
    feature_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    feature_type: str = ""
    feature_name: str = ""
    
    # Feature measurements
    frequency: float = 0.0
    intensity: float = 0.0
    context_pattern: str = ""
    
    # Statistical data
    z_score: float = 0.0
    percentile: float = 0.0
    significance: float = 0.0
    
    # Demographic correlations
    age_correlation: float = 0.0
    gender_correlation: float = 0.0
    education_correlation: float = 0.0
    region_correlation: float = 0.0


@dataclass
class DemographicAssessment:
    """Assessment for specific demographic category"""
    category: DemographicCategory
    
    # Primary prediction
    predicted_value: str = ""
    confidence: float = 0.0
    
    # Alternative possibilities
    alternative_predictions: List[Tuple[str, float]] = field(default_factory=list)
    
    # Supporting evidence
    supporting_features: List[str] = field(default_factory=list)
    contradicting_features: List[str] = field(default_factory=list)
    
    # Statistical measures
    statistical_significance: float = 0.0
    margin_of_error: float = 0.0


@dataclass
class BehavioralProfile:
    """Behavioral and personality assessment"""
    profile_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Personality traits
    trait_scores: Dict[PersonalityTrait, float] = field(default_factory=dict)
    dominant_traits: List[PersonalityTrait] = field(default_factory=list)
    
    # Communication style
    communication_style: str = "neutral"
    formality_level: float = 0.5
    emotional_expression: float = 0.5
    assertiveness_level: float = 0.5
    
    # Cognitive patterns
    analytical_tendency: float = 0.5
    abstract_thinking: float = 0.5
    detail_orientation: float = 0.5
    
    # Social indicators
    social_engagement: float = 0.5
    authority_relationship: str = "neutral"
    group_orientation: float = 0.5


@dataclass
class LanguageProficiencyAssessment:
    """Native language and proficiency assessment"""
    assessment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Native language prediction
    predicted_native_language: str = "English"
    native_confidence: float = 0.0
    
    # Proficiency measures
    grammar_proficiency: float = 0.0
    vocabulary_sophistication: float = 0.0
    syntax_complexity: float = 0.0
    idiomatic_usage: float = 0.0
    
    # Error patterns
    common_errors: List[str] = field(default_factory=list)
    interference_patterns: List[str] = field(default_factory=list)
    
    # Overall assessment
    proficiency_level: str = "native"
    learning_indicators: List[str] = field(default_factory=list)


@dataclass
class LinguisticProfileResult:
    """Comprehensive linguistic profiling result"""
    profile_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    subject_id: str = ""
    
    # Input data
    analyzed_text: str = ""
    text_word_count: int = 0
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    
    # Linguistic features
    extracted_features: List[LinguisticFeature] = field(default_factory=list)
    feature_summary: Dict[str, float] = field(default_factory=dict)
    
    # Demographic assessments
    demographic_assessments: Dict[DemographicCategory, DemographicAssessment] = field(default_factory=dict)
    
    # Behavioral profile
    behavioral_profile: Optional[BehavioralProfile] = None
    
    # Language proficiency
    language_assessment: Optional[LanguageProficiencyAssessment] = None
    
    # Overall profile summary
    profile_summary: str = ""
    confidence_indicators: Dict[str, float] = field(default_factory=dict)
    
    # Limitations and caveats
    analysis_limitations: List[str] = field(default_factory=list)
    reliability_factors: Dict[str, str] = field(default_factory=dict)
    
    # Expert assessment
    analyst_notes: str = ""
    requires_verification: bool = False
    recommended_follow_up: List[str] = field(default_factory=list)


class LinguisticProfiler:
    """
    Advanced linguistic profiling system for demographic and behavioral analysis
    """
    
    def __init__(self):
        self.profiler_name = "ForensicLinguisticProfiler"
        self.version = "1.0.0"
        
        # Analysis results storage
        self.profile_results: Dict[str, LinguisticProfileResult] = {}
        
        # Feature databases
        self.demographic_features = self._initialize_demographic_features()
        self.behavioral_features = self._initialize_behavioral_features()
        self.linguistic_patterns = self._initialize_linguistic_patterns()
        
        # Statistical models (simplified for demonstration)
        self.age_model = self._initialize_age_model()
        self.gender_model = self._initialize_gender_model()
        self.education_model = self._initialize_education_model()
        self.region_model = self._initialize_region_model()
        
        # Reliability thresholds
        self.minimum_text_length = 200  # Words
        self.confidence_threshold = 0.6
        
    def create_linguistic_profile(self, profile_data: Dict[str, Any]) -> str:
        """
        Create comprehensive linguistic profile
        
        Args:
            profile_data: Text and subject information
            
        Returns:
            str: Profile result ID
        """
        # Create profile result
        result = LinguisticProfileResult(
            subject_id=profile_data.get('subject_id', 'SUBJ_' + str(uuid.uuid4())[:8]),
            analyzed_text=profile_data.get('text', ''),
            analyst_notes=profile_data.get('analyst_notes', '')
        )
        
        result.text_word_count = len(result.analyzed_text.split())
        
        # Validate input
        if not self._validate_input(result.analyzed_text):
            result.analysis_limitations.append("Insufficient text length for reliable profiling")
            result.reliability_factors['text_length'] = 'insufficient'
            self.profile_results[result.profile_id] = result
            return result.profile_id
            
        # Extract linguistic features
        result.extracted_features = self._extract_linguistic_features(result.analyzed_text)
        result.feature_summary = self._summarize_features(result.extracted_features)
        
        # Perform demographic assessments
        result.demographic_assessments = self._perform_demographic_assessments(result)
        
        # Create behavioral profile
        result.behavioral_profile = self._create_behavioral_profile(result)
        
        # Assess language proficiency
        result.language_assessment = self._assess_language_proficiency(result)
        
        # Generate profile summary
        result.profile_summary = self._generate_profile_summary(result)
        
        # Calculate confidence indicators
        result.confidence_indicators = self._calculate_confidence_indicators(result)
        
        # Assess reliability factors
        result.reliability_factors = self._assess_reliability_factors(result)
        
        # Generate recommendations
        result = self._generate_recommendations(result)
        
        self.profile_results[result.profile_id] = result
        return result.profile_id
    
    def analyze_demographic_category(self, text: str, 
                                   category: DemographicCategory) -> DemographicAssessment:
        """
        Focus analysis on specific demographic category
        
        Args:
            text: Text to analyze
            category: Specific demographic category
            
        Returns:
            DemographicAssessment: Category-specific assessment
        """
        features = self._extract_linguistic_features(text)
        
        if category == DemographicCategory.AGE_GROUP:
            return self._assess_age_group(features, text)
        elif category == DemographicCategory.GENDER:
            return self._assess_gender(features, text)
        elif category == DemographicCategory.EDUCATION_LEVEL:
            return self._assess_education_level(features, text)
        elif category == DemographicCategory.GEOGRAPHIC_ORIGIN:
            return self._assess_geographic_origin(features, text)
        else:
            # Default assessment
            return DemographicAssessment(
                category=category,
                predicted_value="insufficient_data",
                confidence=0.0
            )
    
    def compare_profiles(self, profile_ids: List[str]) -> Dict[str, Any]:
        """
        Compare multiple linguistic profiles
        
        Args:
            profile_ids: List of profile IDs to compare
            
        Returns:
            Dict: Comparison analysis
        """
        if len(profile_ids) < 2:
            raise ValueError("At least 2 profiles required for comparison")
            
        profiles = [self.profile_results[pid] for pid in profile_ids if pid in self.profile_results]
        
        comparison = {
            'profile_count': len(profiles),
            'demographic_similarities': self._compare_demographics(profiles),
            'behavioral_similarities': self._compare_behavioral_profiles(profiles),
            'language_similarities': self._compare_language_assessments(profiles),
            'feature_correlations': self._calculate_feature_correlations(profiles),
            'authorship_likelihood': self._assess_common_authorship(profiles)
        }
        
        return comparison
    
    def generate_profile_report(self, profile_id: str,
                              report_specifications: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive profile report
        
        Args:
            profile_id: Profile to report on
            report_specifications: Report formatting requirements
            
        Returns:
            Dict: Profile report
        """
        if profile_id not in self.profile_results:
            raise ValueError(f"Profile {profile_id} not found")
            
        result = self.profile_results[profile_id]
        
        report = {
            'report_header': self._generate_profile_report_header(result, report_specifications),
            'executive_summary': self._generate_profile_executive_summary(result),
            'methodology_section': self._generate_profile_methodology_section(),
            'feature_analysis': self._generate_feature_analysis_section(result),
            'demographic_analysis': self._generate_demographic_analysis_section(result),
            'behavioral_analysis': self._generate_behavioral_analysis_section(result),
            'language_analysis': self._generate_language_analysis_section(result),
            'confidence_assessment': self._generate_confidence_assessment_section(result),
            'limitations_section': self._generate_profile_limitations_section(result),
            'expert_conclusions': self._generate_profile_expert_conclusions(result),
            'appendices': self._generate_profile_appendices(result)
        }
        
        return report
    
    def export_investigative_leads(self, profile_id: str) -> Dict[str, Any]:
        """
        Export investigative leads based on profile
        
        Args:
            profile_id: Profile to export leads from
            
        Returns:
            Dict: Investigative leads and recommendations
        """
        if profile_id not in self.profile_results:
            raise ValueError(f"Profile {profile_id} not found")
            
        result = self.profile_results[profile_id]
        
        leads = {
            'demographic_leads': self._generate_demographic_leads(result),
            'behavioral_leads': self._generate_behavioral_leads(result),
            'geographic_leads': self._generate_geographic_leads(result),
            'language_leads': self._generate_language_leads(result),
            'database_search_parameters': self._generate_search_parameters(result),
            'interview_strategies': self._generate_interview_strategies(result)
        }
        
        return leads
    
    # Private analysis methods
    def _initialize_demographic_features(self) -> Dict[str, Dict[str, Any]]:
        """Initialize demographic feature patterns"""
        
        return {
            'age_indicators': {
                'teenager': ['like', 'literally', 'omg', 'lol', 'tbh', 'ngl'],
                'young_adult': ['awesome', 'definitely', 'totally', 'honestly'],
                'middle_aged': ['certainly', 'obviously', 'furthermore', 'moreover'],
                'older_adult': ['indeed', 'nevertheless', 'consequently', 'henceforth']
            },
            'gender_indicators': {
                'masculine': ['damn', 'hell', 'dude', 'bro', 'man'],
                'feminine': ['lovely', 'wonderful', 'adorable', 'cute', 'sweet']
            },
            'education_indicators': {
                'high_school': ['gonna', 'wanna', 'kinda', 'sorta'],
                'college': ['however', 'therefore', 'consequently'],
                'advanced': ['furthermore', 'nevertheless', 'notwithstanding']
            }
        }
    
    def _initialize_behavioral_features(self) -> Dict[str, List[str]]:
        """Initialize behavioral feature patterns"""
        
        return {
            'assertiveness': ['definitely', 'absolutely', 'certainly', 'obviously'],
            'analytical': ['because', 'therefore', 'consequently', 'furthermore'],
            'emotional': ['feel', 'believe', 'hope', 'wish', 'love', 'hate'],
            'social': ['we', 'us', 'together', 'everyone', 'people'],
            'formal': ['regarding', 'concerning', 'pursuant', 'aforementioned']
        }
    
    def _initialize_linguistic_patterns(self) -> Dict[str, List[str]]:
        """Initialize linguistic pattern databases"""
        
        return {
            'regional_dialects': {
                'northeast': ['wicked', 'coffee', 'pahk'],
                'southeast': ['y\'all', 'fixin\'', 'reckon'],
                'midwest': ['pop', 'ope', 'you betcha'],
                'west': ['dude', 'gnarly', 'stoked']
            },
            'non_native_errors': [
                'article_errors', 'preposition_errors', 'verb_tense_errors',
                'word_order_errors', 'plural_errors'
            ]
        }
    
    def _initialize_age_model(self) -> Dict[str, float]:
        """Initialize age prediction model weights"""
        
        return {
            'slang_frequency': -0.8,  # More slang = younger
            'formal_language': 0.6,   # More formal = older
            'technology_terms': -0.4,  # More tech terms = younger
            'complex_syntax': 0.5     # More complex = older
        }
    
    def _initialize_gender_model(self) -> Dict[str, float]:
        """Initialize gender prediction model weights"""
        
        return {
            'emotional_expression': 0.3,
            'assertive_language': -0.2,
            'collaborative_language': 0.4,
            'certainty_expressions': -0.3
        }
    
    def _initialize_education_model(self) -> Dict[str, float]:
        """Initialize education prediction model weights"""
        
        return {
            'vocabulary_sophistication': 0.8,
            'sentence_complexity': 0.6,
            'grammatical_accuracy': 0.7,
            'abstract_concepts': 0.5
        }
    
    def _initialize_region_model(self) -> Dict[str, float]:
        """Initialize geographic region model weights"""
        
        return {
            'dialect_markers': 0.9,
            'regional_vocabulary': 0.8,
            'spelling_patterns': 0.6,
            'cultural_references': 0.7
        }
    
    def _validate_input(self, text: str) -> bool:
        """Validate input text for profiling"""
        
        if not text or len(text.strip()) < 10:
            return False
            
        word_count = len(text.split())
        return word_count >= self.minimum_text_length
    
    def _extract_linguistic_features(self, text: str) -> List[LinguisticFeature]:
        """Extract linguistic features from text"""
        
        features = []
        words = text.lower().split()
        sentences = self._split_into_sentences(text)
        
        # Vocabulary sophistication
        unique_words = set(words)
        vocab_sophistication = len(unique_words) / len(words) if words else 0
        
        feature = LinguisticFeature(
            feature_type="vocabulary",
            feature_name="vocabulary_sophistication",
            frequency=vocab_sophistication,
            intensity=vocab_sophistication
        )
        features.append(feature)
        
        # Sentence complexity
        if sentences:
            avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
            complexity_score = min(1.0, avg_sentence_length / 20.0)
            
            feature = LinguisticFeature(
                feature_type="syntax",
                feature_name="sentence_complexity",
                frequency=complexity_score,
                intensity=complexity_score
            )
            features.append(feature)
            
        # Age-related language patterns
        for age_group, indicators in self.demographic_features['age_indicators'].items():
            count = sum(1 for word in words if word in indicators)
            frequency = count / len(words) if words else 0
            
            if frequency > 0:
                feature = LinguisticFeature(
                    feature_type="age_indicator",
                    feature_name=f"{age_group}_language",
                    frequency=frequency,
                    intensity=frequency * 5  # Amplify for significance
                )
                features.append(feature)
                
        # Emotional expression
        emotional_words = ['feel', 'love', 'hate', 'happy', 'sad', 'angry', 'excited']
        emotional_count = sum(1 for word in words if word in emotional_words)
        emotional_frequency = emotional_count / len(words) if words else 0
        
        feature = LinguisticFeature(
            feature_type="emotional",
            feature_name="emotional_expression",
            frequency=emotional_frequency,
            intensity=emotional_frequency * 10
        )
        features.append(feature)
        
        # Formality level
        formal_words = ['regarding', 'concerning', 'therefore', 'furthermore', 'consequently']
        formal_count = sum(1 for word in words if word in formal_words)
        formality_frequency = formal_count / len(words) if words else 0
        
        feature = LinguisticFeature(
            feature_type="formality",
            feature_name="formal_language",
            frequency=formality_frequency,
            intensity=formality_frequency * 8
        )
        features.append(feature)
        
        return features
    
    def _summarize_features(self, features: List[LinguisticFeature]) -> Dict[str, float]:
        """Summarize extracted features"""
        
        summary = {}
        
        for feature in features:
            if feature.feature_type not in summary:
                summary[feature.feature_type] = []
            summary[feature.feature_type].append(feature.frequency)
            
        # Calculate averages
        for feature_type, values in summary.items():
            summary[feature_type] = sum(values) / len(values) if values else 0.0
            
        return summary
    
    def _perform_demographic_assessments(self, result: LinguisticProfileResult) -> Dict[DemographicCategory, DemographicAssessment]:
        """Perform all demographic assessments"""
        
        assessments = {}
        
        # Age group assessment
        assessments[DemographicCategory.AGE_GROUP] = self._assess_age_group(
            result.extracted_features, result.analyzed_text
        )
        
        # Gender assessment
        assessments[DemographicCategory.GENDER] = self._assess_gender(
            result.extracted_features, result.analyzed_text
        )
        
        # Education level assessment
        assessments[DemographicCategory.EDUCATION_LEVEL] = self._assess_education_level(
            result.extracted_features, result.analyzed_text
        )
        
        # Geographic origin assessment
        assessments[DemographicCategory.GEOGRAPHIC_ORIGIN] = self._assess_geographic_origin(
            result.extracted_features, result.analyzed_text
        )
        
        return assessments
    
    def _assess_age_group(self, features: List[LinguisticFeature], text: str) -> DemographicAssessment:
        """Assess age group based on linguistic features"""
        
        assessment = DemographicAssessment(category=DemographicCategory.AGE_GROUP)
        
        # Calculate age indicators
        age_scores = {
            'teenager': 0.0,
            'young_adult': 0.0,
            'middle_aged': 0.0,
            'older_adult': 0.0
        }
        
        # Score based on age-related features
        for feature in features:
            if feature.feature_type == "age_indicator":
                for age_group in age_scores:
                    if age_group in feature.feature_name:
                        age_scores[age_group] += feature.intensity
                        
        # Additional scoring factors
        vocab_sophistication = next(
            (f.frequency for f in features if f.feature_name == "vocabulary_sophistication"), 
            0.5
        )
        sentence_complexity = next(
            (f.frequency for f in features if f.feature_name == "sentence_complexity"), 
            0.5
        )
        formal_language = next(
            (f.frequency for f in features if f.feature_name == "formal_language"), 
            0.5
        )
        
        # Adjust scores based on sophistication
        age_scores['older_adult'] += (vocab_sophistication + sentence_complexity + formal_language) / 3
        age_scores['middle_aged'] += (vocab_sophistication + formal_language) / 2
        age_scores['teenager'] += max(0, 0.5 - vocab_sophistication)
        
        # Determine prediction
        predicted_age = max(age_scores, key=age_scores.get)
        confidence = age_scores[predicted_age] / sum(age_scores.values()) if sum(age_scores.values()) > 0 else 0
        
        assessment.predicted_value = predicted_age
        assessment.confidence = min(1.0, confidence)
        
        # Alternative predictions
        sorted_scores = sorted(age_scores.items(), key=lambda x: x[1], reverse=True)
        assessment.alternative_predictions = [(age, score/sum(age_scores.values())) 
                                           for age, score in sorted_scores[1:3] 
                                           if sum(age_scores.values()) > 0]
        
        return assessment
    
    def _assess_gender(self, features: List[LinguisticFeature], text: str) -> DemographicAssessment:
        """Assess gender based on linguistic features"""
        
        assessment = DemographicAssessment(category=DemographicCategory.GENDER)
        
        # Note: This is a simplified demonstration. Real implementation would use
        # more sophisticated and validated models, with appropriate caveats about
        # the limitations of linguistic gender prediction
        
        emotional_expression = next(
            (f.frequency for f in features if f.feature_name == "emotional_expression"), 
            0.0
        )
        
        # Very basic scoring (this would be much more sophisticated in practice)
        if emotional_expression > 0.02:
            assessment.predicted_value = "feminine_language_patterns"
            assessment.confidence = min(0.6, emotional_expression * 10)
        else:
            assessment.predicted_value = "masculine_language_patterns"
            assessment.confidence = 0.4
            
        # Add important limitation
        assessment.contradicting_features.append(
            "Gender prediction from text has significant limitations and should be used with caution"
        )
        
        return assessment
    
    def _assess_education_level(self, features: List[LinguisticFeature], text: str) -> DemographicAssessment:
        """Assess education level based on linguistic features"""
        
        assessment = DemographicAssessment(category=DemographicCategory.EDUCATION_LEVEL)
        
        vocab_sophistication = next(
            (f.frequency for f in features if f.feature_name == "vocabulary_sophistication"), 
            0.5
        )
        sentence_complexity = next(
            (f.frequency for f in features if f.feature_name == "sentence_complexity"), 
            0.5
        )
        formal_language = next(
            (f.frequency for f in features if f.feature_name == "formal_language"), 
            0.5
        )
        
        # Calculate education score
        education_score = (vocab_sophistication + sentence_complexity + formal_language) / 3
        
        if education_score > 0.7:
            assessment.predicted_value = "advanced_degree"
            assessment.confidence = min(0.8, education_score)
        elif education_score > 0.5:
            assessment.predicted_value = "college_graduate"
            assessment.confidence = 0.6
        elif education_score > 0.3:
            assessment.predicted_value = "some_college"
            assessment.confidence = 0.5
        else:
            assessment.predicted_value = "high_school"
            assessment.confidence = 0.4
            
        assessment.supporting_features = [
            f"Vocabulary sophistication: {vocab_sophistication:.3f}",
            f"Sentence complexity: {sentence_complexity:.3f}",
            f"Formal language usage: {formal_language:.3f}"
        ]
        
        return assessment
    
    def _assess_geographic_origin(self, features: List[LinguisticFeature], text: str) -> DemographicAssessment:
        """Assess geographic origin based on linguistic features"""
        
        assessment = DemographicAssessment(category=DemographicCategory.GEOGRAPHIC_ORIGIN)
        
        # Check for regional dialect markers (simplified)
        text_lower = text.lower()
        region_scores = {}
        
        for region, markers in self.linguistic_patterns['regional_dialects'].items():
            score = sum(1 for marker in markers if marker in text_lower)
            if score > 0:
                region_scores[region] = score
                
        if region_scores:
            predicted_region = max(region_scores, key=region_scores.get)
            total_markers = sum(region_scores.values())
            confidence = region_scores[predicted_region] / total_markers
            
            assessment.predicted_value = f"{predicted_region}_us"
            assessment.confidence = min(0.7, confidence)
            assessment.supporting_features = [
                f"Regional markers detected: {region_scores[predicted_region]}"
            ]
        else:
            assessment.predicted_value = "insufficient_data"
            assessment.confidence = 0.0
            
        return assessment
    
    def _create_behavioral_profile(self, result: LinguisticProfileResult) -> BehavioralProfile:
        """Create behavioral profile from linguistic features"""
        
        profile = BehavioralProfile()
        
        # Extract relevant features
        emotional_expression = next(
            (f.frequency for f in result.extracted_features if f.feature_name == "emotional_expression"), 
            0.5
        )
        formal_language = next(
            (f.frequency for f in result.extracted_features if f.feature_name == "formal_language"), 
            0.5
        )
        
        # Set behavioral characteristics
        profile.communication_style = "formal" if formal_language > 0.02 else "casual"
        profile.formality_level = min(1.0, formal_language * 20)
        profile.emotional_expression = min(1.0, emotional_expression * 10)
        
        # Calculate personality trait scores (simplified)
        profile.trait_scores[PersonalityTrait.EXTROVERSION] = emotional_expression + 0.3
        profile.trait_scores[PersonalityTrait.CONSCIENTIOUSNESS] = formal_language + 0.4
        profile.trait_scores[PersonalityTrait.AGREEABLENESS] = emotional_expression + 0.2
        
        # Normalize scores
        for trait in profile.trait_scores:
            profile.trait_scores[trait] = min(1.0, max(0.0, profile.trait_scores[trait]))
            
        # Identify dominant traits
        profile.dominant_traits = [
            trait for trait, score in profile.trait_scores.items() 
            if score > 0.6
        ]
        
        return profile
    
    def _assess_language_proficiency(self, result: LinguisticProfileResult) -> LanguageProficiencyAssessment:
        """Assess language proficiency and native language"""
        
        assessment = LanguageProficiencyAssessment()
        
        # Basic grammar and syntax analysis
        vocab_sophistication = next(
            (f.frequency for f in result.extracted_features if f.feature_name == "vocabulary_sophistication"), 
            0.5
        )
        sentence_complexity = next(
            (f.frequency for f in result.extracted_features if f.feature_name == "sentence_complexity"), 
            0.5
        )
        
        # Proficiency scoring
        assessment.grammar_proficiency = vocab_sophistication
        assessment.vocabulary_sophistication = vocab_sophistication
        assessment.syntax_complexity = sentence_complexity
        
        # Overall proficiency assessment
        overall_proficiency = (vocab_sophistication + sentence_complexity) / 2
        
        if overall_proficiency > 0.7:
            assessment.proficiency_level = "native"
            assessment.native_confidence = 0.8
        elif overall_proficiency > 0.5:
            assessment.proficiency_level = "advanced"
            assessment.native_confidence = 0.6
        else:
            assessment.proficiency_level = "intermediate"
            assessment.native_confidence = 0.3
            
        assessment.predicted_native_language = "English"
        
        return assessment
    
    def _generate_profile_summary(self, result: LinguisticProfileResult) -> str:
        """Generate profile summary"""
        
        age_assessment = result.demographic_assessments.get(DemographicCategory.AGE_GROUP)
        education_assessment = result.demographic_assessments.get(DemographicCategory.EDUCATION_LEVEL)
        
        summary = f"""
LINGUISTIC PROFILE SUMMARY

Subject ID: {result.subject_id}
Text Analysis: {result.text_word_count} words analyzed

Demographic Indicators:
- Age Group: {age_assessment.predicted_value.replace('_', ' ').title() if age_assessment else 'Unknown'} (Confidence: {age_assessment.confidence:.2f} if age_assessment else 'N/A')
- Education Level: {education_assessment.predicted_value.replace('_', ' ').title() if education_assessment else 'Unknown'} (Confidence: {education_assessment.confidence:.2f} if education_assessment else 'N/A')

Communication Style: {result.behavioral_profile.communication_style.title() if result.behavioral_profile else 'Unknown'}
Language Proficiency: {result.language_assessment.proficiency_level.title() if result.language_assessment else 'Unknown'}
"""
        
        return summary.strip()
    
    def _calculate_confidence_indicators(self, result: LinguisticProfileResult) -> Dict[str, float]:
        """Calculate overall confidence indicators"""
        
        indicators = {}
        
        # Text length confidence
        length_confidence = min(1.0, result.text_word_count / 500)
        indicators['text_length'] = length_confidence
        
        # Feature extraction confidence
        feature_confidence = min(1.0, len(result.extracted_features) / 10)
        indicators['feature_extraction'] = feature_confidence
        
        # Demographic assessment confidence
        demo_confidences = [
            assessment.confidence for assessment in result.demographic_assessments.values()
        ]
        indicators['demographic_assessment'] = statistics.mean(demo_confidences) if demo_confidences else 0.0
        
        # Overall confidence
        indicators['overall'] = statistics.mean(list(indicators.values()))
        
        return indicators
    
    def _assess_reliability_factors(self, result: LinguisticProfileResult) -> Dict[str, str]:
        """Assess reliability factors"""
        
        factors = {}
        
        if result.text_word_count < 200:
            factors['text_length'] = 'insufficient'
        elif result.text_word_count < 500:
            factors['text_length'] = 'marginal'
        else:
            factors['text_length'] = 'adequate'
            
        if len(result.extracted_features) < 5:
            factors['feature_diversity'] = 'limited'
        else:
            factors['feature_diversity'] = 'adequate'
            
        return factors
    
    def _generate_recommendations(self, result: LinguisticProfileResult) -> LinguisticProfileResult:
        """Generate analysis recommendations"""
        
        if result.confidence_indicators.get('overall', 0) < 0.6:
            result.requires_verification = True
            result.recommended_follow_up.append("Obtain additional text samples for analysis")
            
        if result.text_word_count < 300:
            result.recommended_follow_up.append("Request longer writing samples")
            
        return result
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _compare_demographics(self, profiles: List[LinguisticProfileResult]) -> Dict[str, Any]:
        """Compare demographic assessments across profiles"""
        
        comparison = {
            'age_consistency': 0.0,
            'education_consistency': 0.0,
            'common_demographics': [],
            'conflicting_demographics': []
        }
        
        # This would implement detailed demographic comparison
        # For demonstration, returning simplified structure
        
        return comparison
    
    def _compare_behavioral_profiles(self, profiles: List[LinguisticProfileResult]) -> Dict[str, Any]:
        """Compare behavioral profiles"""
        
        return {
            'communication_style_consistency': 0.0,
            'trait_correlations': {},
            'behavioral_similarities': []
        }
    
    def _compare_language_assessments(self, profiles: List[LinguisticProfileResult]) -> Dict[str, Any]:
        """Compare language proficiency assessments"""
        
        return {
            'proficiency_consistency': 0.0,
            'native_language_consistency': 0.0,
            'error_pattern_similarities': []
        }
    
    def _calculate_feature_correlations(self, profiles: List[LinguisticProfileResult]) -> Dict[str, float]:
        """Calculate feature correlations between profiles"""
        
        correlations = {}
        
        # This would implement statistical correlation analysis
        # For demonstration, returning simplified structure
        
        return correlations
    
    def _assess_common_authorship(self, profiles: List[LinguisticProfileResult]) -> Dict[str, Any]:
        """Assess likelihood of common authorship"""
        
        return {
            'authorship_likelihood': 0.0,
            'supporting_evidence': [],
            'contradicting_evidence': [],
            'confidence': 0.0
        }
    
    def _generate_profile_report_header(self, result: LinguisticProfileResult,
                                      specifications: Dict[str, Any]) -> str:
        """Generate profile report header"""
        
        return f"""
FORENSIC LINGUISTIC PROFILING ANALYSIS

Subject ID: {result.subject_id}
Profile ID: {result.profile_id}
Analysis Date: {result.analysis_timestamp.strftime('%Y-%m-%d %H:%M')}
Analyst: {specifications.get('analyst', 'Senior Linguistic Profiler')}
Text Word Count: {result.text_word_count}

Overall Confidence: {result.confidence_indicators.get('overall', 0):.3f}
"""
    
    def _generate_profile_executive_summary(self, result: LinguisticProfileResult) -> str:
        """Generate profile executive summary"""
        
        return f"""
EXECUTIVE SUMMARY

This forensic linguistic profiling analysis examined {result.text_word_count} words
to develop demographic and behavioral assessments of the author.

Profile Summary:
{result.profile_summary}

Analysis Confidence: {result.confidence_indicators.get('overall', 0):.3f}
Reliability Factors: {', '.join(f"{k}: {v}" for k, v in result.reliability_factors.items())}
"""


def main():
    """Demonstration of linguistic profiling system"""
    
    print("=== Forensic Linguistics - Linguistic Profiling System ===\n")
    
    # Initialize profiler
    profiler = LinguisticProfiler()
    
    # Test text for profiling
    test_text = """
    I am writing to express my concerns regarding the recent policy changes. 
    Furthermore, I believe that these modifications will have significant 
    consequences for our organization. The implementation process, while 
    well-intentioned, appears to lack sufficient consideration of the practical 
    implications. Nevertheless, I remain optimistic that we can develop 
    solutions that address these challenges effectively. In my professional 
    opinion, a more collaborative approach would yield better results.
    """
    
    # Create linguistic profile
    profile_id = profiler.create_linguistic_profile({
        'subject_id': 'SUBJ_001',
        'text': test_text,
        'analyst_notes': 'Written statement analysis for profiling'
    })
    
    result = profiler.profile_results[profile_id]
    
    print(f"Profile created: {profile_id}")
    print(f"Text word count: {result.text_word_count}")
    print(f"Features extracted: {len(result.extracted_features)}")
    print(f"Overall confidence: {result.confidence_indicators.get('overall', 0):.3f}")
    
    # Display demographic assessments
    print(f"\nDemographic Assessments:")
    for category, assessment in result.demographic_assessments.items():
        print(f"- {category.value.replace('_', ' ').title()}: {assessment.predicted_value} (Confidence: {assessment.confidence:.3f})")
        
    # Display behavioral profile
    if result.behavioral_profile:
        print(f"\nBehavioral Profile:")
        print(f"- Communication Style: {result.behavioral_profile.communication_style}")
        print(f"- Formality Level: {result.behavioral_profile.formality_level:.3f}")
        print(f"- Emotional Expression: {result.behavioral_profile.emotional_expression:.3f}")
        
    # Test specific demographic analysis
    age_assessment = profiler.analyze_demographic_category(
        test_text, 
        DemographicCategory.AGE_GROUP
    )
    
    print(f"\nSpecific Age Analysis:")
    print(f"Predicted Age Group: {age_assessment.predicted_value}")
    print(f"Confidence: {age_assessment.confidence:.3f}")
    
    # Generate report
    report = profiler.generate_profile_report(profile_id, {
        'format': 'comprehensive',
        'analyst': 'Dr. Jennifer Martinez'
    })
    
    print(f"\nReport sections generated: {len(report)} sections")
    
    # Export investigative leads
    leads = profiler.export_investigative_leads(profile_id)
    print(f"Investigative leads generated: {len(leads)} categories")
    
    print(f"\nLinguistic Profiling Analysis demonstration completed")


if __name__ == "__main__":
    main()