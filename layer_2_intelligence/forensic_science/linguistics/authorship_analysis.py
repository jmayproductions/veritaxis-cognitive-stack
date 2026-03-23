"""
Authorship Analysis
===================

Forensic authorship attribution and comparison through linguistic analysis.

Applications:
- Anonymous letter authorship
- Ransom note analysis
- Suicide note authentication
- Questioned document examination
- Online communication attribution

Features analyzed:
- Lexical patterns (word choice, vocabulary)
- Syntactic patterns (sentence structure, grammar)
- Punctuation habits
- Spelling patterns and errors
- Idiosyncratic features

Usage:
    from core.intelligence.forensics.linguistics import AuthorshipAnalyzer

    analyzer = AuthorshipAnalyzer()
    sample = analyzer.analyze_text(
        text="The questioned document text...",
        sample_id="QUESTION_001"
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import re
from collections import Counter

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class AuthorshipConfidence(Enum):
    """Confidence levels for authorship attribution."""
    HIGHLY_LIKELY = "highly_likely"  # >85% features match
    PROBABLE = "probable"  # 70-85%
    POSSIBLE = "possible"  # 50-70%
    INCONCLUSIVE = "inconclusive"  # 30-50%
    UNLIKELY = "unlikely"  # 15-30%
    HIGHLY_UNLIKELY = "highly_unlikely"  # <15%


@dataclass
class TextSample:
    """Linguistic sample for analysis."""
    sample_id: str
    text: str
    
    # Metadata
    author: Optional[str] = None
    document_type: str = "unknown"  # "letter", "email", "note", "social_media"
    date_written: Optional[datetime] = None
    
    # Context
    case_id: str = ""
    collection_method: str = ""
    
    # Analysis flags
    language: str = "english"
    analyzed: bool = False


@dataclass
class AuthorshipComparison:
    """Comparison between two text samples for authorship attribution."""
    comparison_id: str
    sample1: TextSample
    sample2: TextSample
    
    # Comparison results
    similarity_score: float = 0.0  # 0-1 scale
    confidence_level: AuthorshipConfidence = AuthorshipConfidence.INCONCLUSIVE
    
    # Feature comparisons
    lexical_similarity: float = 0.0
    syntactic_similarity: float = 0.0
    stylistic_similarity: float = 0.0
    
    # Discriminating features
    matching_features: List[str] = field(default_factory=list)
    divergent_features: List[str] = field(default_factory=list)
    
    # Analysis metadata
    comparison_date: datetime = field(default_factory=datetime.now)
    analyst: str = ""
    case_id: str = ""
    
    # Forensic assessment
    court_admissible: bool = False
    expert_confidence: str = ""
    methodology_notes: str = ""


@dataclass
class LinguisticFeatures:
    """Extracted linguistic features from text."""
    # Lexical
    total_words: int = 0
    unique_words: int = 0
    average_word_length: float = 0.0
    vocabulary_richness: float = 0.0  # Type-token ratio
    
    # Syntactic
    total_sentences: int = 0
    average_sentence_length: float = 0.0
    sentence_length_variance: float = 0.0
    
    # Punctuation habits
    comma_per_sentence: float = 0.0
    semicolon_usage: int = 0
    exclamation_usage: int = 0
    question_usage: int = 0
    apostrophe_usage: int = 0
    
    # Patterns
    contractions_count: int = 0
    
    # Advanced stylometric features
    function_words_ratio: float = 0.0  # Ratio of function words to content words
    passive_voice_ratio: float = 0.0
    modal_verbs_count: int = 0
    
    # Complexity measures
    flesch_reading_ease: float = 0.0
    gunning_fog_index: float = 0.0
    coleman_liau_index: float = 0.0
    
    # Idiosyncratic features
    spelling_errors: List[str] = field(default_factory=list)
    capitalization_errors: int = 0
    double_spacing: int = 0
    
    # Character-level features
    character_count: int = 0
    digits_count: int = 0
    uppercase_ratio: float = 0.0
    
    # Semantic features
    sentiment_score: float = 0.0  # -1 to 1 scale
    emotional_indicators: List[str] = field(default_factory=list)
    
    # Discourse markers
    discourse_markers: List[str] = field(default_factory=list)
    transition_words: int = 0
    
    # Personal pronouns analysis
    first_person_pronouns: int = 0
    second_person_pronouns: int = 0
    third_person_pronouns: int = 0
    passive_voice_count: int = 0
    
    # Distinctive markers
    frequent_words: List[Tuple[str, int]] = field(default_factory=list)
    rare_words: List[str] = field(default_factory=list)
    spelling_variations: List[str] = field(default_factory=list)
    
    # Grammar/Style
    capitalization_errors: int = 0
    repeated_words: int = 0


@dataclass
class AuthorshipComparison:
    """Comparison between two text samples for authorship."""
    questioned_id: str
    known_id: str
    
    # Similarity metrics
    lexical_similarity: float  # 0-1
    syntactic_similarity: float  # 0-1
    punctuation_similarity: float  # 0-1
    stylistic_similarity: float  # 0-1
    
    # Overall
    overall_similarity: float  # 0-1
    confidence: AuthorshipConfidence
    
    # Distinctive matches
    matching_features: List[str]
    conflicting_features: List[str]
    
    # Assessment
    conclusion: str
    reasoning: List[str]
    limitations: List[str]
    
    examiner: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)


class AuthorshipAnalyzer(BaseModule):
    """
    Forensic authorship analysis engine.
    
    Compares questioned documents against known writing samples
    to determine authorship probability. Uses quantitative and
    qualitative linguistic feature analysis.
    
    Features analyzed:
    - Vocabulary (word choice, richness)
    - Syntax (sentence length, structure)
    - Punctuation (comma usage, exclamation marks)
    - Idiosyncrasies (spelling, contractions, errors)
    
    Limitations:
    - Requires sufficient text (100+ words recommended)
    - Same language and time period
    - Similar document types preferred
    - Cannot provide absolute certainty
    """

    # Common contractions
    CONTRACTIONS = {
        "can't", "won't", "don't", "doesn't", "didn't", "hasn't", "haven't",
        "hadn't", "isn't", "aren't", "wasn't", "weren't", "I'm", "you're",
        "he's", "she's", "it's", "we're", "they're", "I've", "you've",
        "we've", "they've", "I'd", "you'd", "he'd", "she'd", "we'd", "they'd",
        "I'll", "you'll", "he'll", "she'll", "we'll", "they'll"
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Sample database
        self.samples: Dict[str, TextSample] = {}
        self.features: Dict[str, LinguisticFeatures] = {}
        
        # Comparison history
        self.comparisons: List[AuthorshipComparison] = []
        
        # Statistics
        self.total_samples: int = 0
        self.total_comparisons: int = 0

    def analyze_text(
        self,
        sample: TextSample,
    ) -> LinguisticFeatures:
        """
        Extract linguistic features from text sample.
        
        Args:
            sample: Text sample to analyze
        """
        self.total_samples += 1
        
        text = sample.text
        
        # Extract features
        features = LinguisticFeatures()
        
        # Tokenization
        words = re.findall(r'\b\w+\b', text.lower())
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Lexical features
        features.total_words = len(words)
        features.unique_words = len(set(words))
        
        if features.total_words > 0:
            features.average_word_length = sum(len(w) for w in words) / features.total_words
            features.vocabulary_richness = features.unique_words / features.total_words
        
        # Word frequency
        word_counts = Counter(words)
        features.frequent_words = word_counts.most_common(20)
        
        # Syntactic features
        features.total_sentences = len(sentences)
        
        if features.total_sentences > 0:
            sentence_lengths = [len(s.split()) for s in sentences]
            features.average_sentence_length = sum(sentence_lengths) / len(sentence_lengths)
            
            # Variance
            mean_len = features.average_sentence_length
            variance = sum((l - mean_len) ** 2 for l in sentence_lengths) / len(sentence_lengths)
            features.sentence_length_variance = variance ** 0.5
        
        # Punctuation
        features.comma_per_sentence = text.count(',') / max(1, features.total_sentences)
        features.semicolon_usage = text.count(';')
        features.exclamation_usage = text.count('!')
        features.question_usage = text.count('?')
        features.apostrophe_usage = text.count("'")
        
        # Contractions
        features.contractions_count = sum(
            1 for word in words
            if any(cont.lower().replace("'", "") == word for cont in self.CONTRACTIONS)
        )
        
        # Capitalization errors (rough heuristic)
        features.capitalization_errors = len(re.findall(r'\b[A-Z][a-z]+[A-Z]', text))
        
        # Repeated words
        features.repeated_words = sum(
            1 for i in range(len(words) - 1)
            if words[i] == words[i + 1]
        )
        
        # Advanced linguistic features
        features = self._extract_advanced_features(features, text, words, sentences)
        
        # Store
        self.samples[sample.sample_id] = sample
        self.features[sample.sample_id] = features
        sample.analyzed = True
        
        return features
    
    def _extract_advanced_features(self, features: LinguisticFeatures, 
                                  text: str, words: List[str], 
                                  sentences: List[str]) -> LinguisticFeatures:
        """Extract advanced linguistic features for forensic analysis."""
        
        # Function words analysis
        function_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
            'before', 'after', 'above', 'below', 'between', 'among', 'is', 'am',
            'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
            'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may',
            'might', 'must', 'can', 'shall', 'i', 'you', 'he', 'she', 'it',
            'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your',
            'his', 'her', 'its', 'our', 'their'
        }
        
        function_word_count = sum(1 for word in words if word in function_words)
        if len(words) > 0:
            features.function_words_ratio = function_word_count / len(words)
        
        # Passive voice detection (simplified)
        passive_indicators = ['was', 'were', 'been', 'being']
        past_participle_endings = ['ed', 'en', 'ing']
        
        passive_count = 0
        for sentence in sentences:
            sentence_words = sentence.lower().split()
            for i, word in enumerate(sentence_words):
                if word in passive_indicators and i < len(sentence_words) - 1:
                    next_word = sentence_words[i + 1]
                    if any(next_word.endswith(ending) for ending in past_participle_endings):
                        passive_count += 1
        
        features.passive_voice_ratio = passive_count / max(1, len(sentences))
        
        # Modal verbs
        modal_verbs = ['can', 'could', 'may', 'might', 'must', 'shall', 'should', 'will', 'would']
        features.modal_verbs_count = sum(1 for word in words if word in modal_verbs)
        
        # Readability metrics
        features = self._calculate_readability_scores(features, text, words, sentences)
        
        # Character-level analysis
        features.character_count = len(text)
        features.digits_count = len(re.findall(r'\d', text))
        uppercase_count = len(re.findall(r'[A-Z]', text))
        features.uppercase_ratio = uppercase_count / max(1, len(text))
        
        # Spelling and grammar analysis
        features = self._analyze_errors(features, text)
        
        # Pronoun analysis
        features = self._analyze_pronouns(features, words)
        
        # Sentiment and emotion analysis
        features = self._analyze_sentiment(features, text, words)
        
        # Discourse markers
        features = self._analyze_discourse_markers(features, text)
        
        return features
    
    def _calculate_readability_scores(self, features: LinguisticFeatures, 
                                    text: str, words: List[str], 
                                    sentences: List[str]) -> LinguisticFeatures:
        """Calculate readability complexity scores."""
        
        if not sentences or not words:
            return features
        
        # Count syllables (simplified)
        def count_syllables(word: str) -> int:
            word = word.lower()
            vowels = 'aeiouy'
            syllable_count = 0
            prev_was_vowel = False
            
            for char in word:
                if char in vowels:
                    if not prev_was_vowel:
                        syllable_count += 1
                    prev_was_vowel = True
                else:
                    prev_was_vowel = False
            
            # Handle silent e
            if word.endswith('e'):
                syllable_count -= 1
            
            # At least one syllable per word
            return max(1, syllable_count)
        
        total_syllables = sum(count_syllables(word) for word in words)
        num_sentences = len(sentences)
        num_words = len(words)
        
        # Flesch Reading Ease
        if num_sentences > 0 and num_words > 0:
            avg_sentence_length = num_words / num_sentences
            avg_syllables = total_syllables / num_words
            features.flesch_reading_ease = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables)
        
        # Gunning Fog Index
        complex_words = sum(1 for word in words if count_syllables(word) >= 3)
        if num_sentences > 0 and num_words > 0:
            features.gunning_fog_index = 0.4 * ((num_words / num_sentences) + (100 * complex_words / num_words))
        
        # Coleman-Liau Index
        characters = sum(len(word) for word in words)
        if num_words > 0:
            l = (characters / num_words) * 100
            s = (num_sentences / num_words) * 100
            features.coleman_liau_index = 0.0588 * l - 0.296 * s - 15.8
        
        return features
    
    def _analyze_errors(self, features: LinguisticFeatures, text: str) -> LinguisticFeatures:
        """Analyze spelling and formatting errors."""
        
        # Double spacing
        features.double_spacing = len(re.findall(r'  +', text))
        
        # Capitalization errors (basic patterns)
        # Lowercase after period
        features.capitalization_errors = len(re.findall(r'\. +[a-z]', text))
        
        # Common spelling errors (simplified detection)
        common_errors = {
            'recieve': 'receive', 'seperate': 'separate', 'definately': 'definitely',
            'occured': 'occurred', 'begining': 'beginning', 'dissapoint': 'disappoint'
        }
        
        words_in_text = re.findall(r'\b\w+\b', text.lower())
        features.spelling_errors = [error for error in common_errors.keys() if error in words_in_text]
        
        return features
    
    def _analyze_pronouns(self, features: LinguisticFeatures, words: List[str]) -> LinguisticFeatures:
        """Analyze pronoun usage patterns."""
        
        first_person = {'i', 'me', 'my', 'mine', 'myself', 'we', 'us', 'our', 'ours', 'ourselves'}
        second_person = {'you', 'your', 'yours', 'yourself', 'yourselves'}
        third_person = {'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself', 
                       'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves'}
        
        features.first_person_pronouns = sum(1 for word in words if word in first_person)
        features.second_person_pronouns = sum(1 for word in words if word in second_person)
        features.third_person_pronouns = sum(1 for word in words if word in third_person)
        
        return features
    
    def _analyze_sentiment(self, features: LinguisticFeatures, 
                          text: str, words: List[str]) -> LinguisticFeatures:
        """Analyze emotional content and sentiment."""
        
        # Positive words
        positive_words = {
            'good', 'great', 'excellent', 'wonderful', 'amazing', 'fantastic',
            'love', 'like', 'enjoy', 'happy', 'joy', 'pleased', 'satisfied'
        }
        
        # Negative words
        negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'hate', 'dislike',
            'angry', 'sad', 'upset', 'frustrated', 'disappointed', 'worried'
        }
        
        # Emotional indicators
        emotional_words = {
            'fear', 'afraid', 'scared', 'anxious', 'nervous', 'excited',
            'thrilled', 'devastated', 'furious', 'ecstatic', 'depressed'
        }
        
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        
        # Simple sentiment score
        if positive_count + negative_count > 0:
            features.sentiment_score = (positive_count - negative_count) / (positive_count + negative_count)
        
        # Emotional indicators
        features.emotional_indicators = [word for word in words if word in emotional_words]
        
        return features
    
    def _analyze_discourse_markers(self, features: LinguisticFeatures, text: str) -> LinguisticFeatures:
        """Analyze discourse markers and transition words."""
        
        discourse_markers = {
            'however', 'therefore', 'furthermore', 'moreover', 'nevertheless',
            'consequently', 'additionally', 'meanwhile', 'similarly', 'conversely',
            'specifically', 'particularly', 'especially', 'obviously', 'clearly'
        }
        
        transition_words = {
            'first', 'second', 'third', 'finally', 'next', 'then', 'after',
            'before', 'during', 'while', 'since', 'until', 'although', 'because'
        }
        
        words_in_text = re.findall(r'\b\w+\b', text.lower())
        
        features.discourse_markers = [word for word in words_in_text if word in discourse_markers]
        features.transition_words = sum(1 for word in words_in_text if word in transition_words)
        
        return features

    def compare_authorship(
        self,
        questioned_id: str,
        known_id: str,
    ) -> AuthorshipComparison:
        """
        Compare questioned document to known writing sample.
        
        Determines likelihood of same authorship.
        """
        self.total_comparisons += 1
        
        # Get features
        if questioned_id not in self.features or known_id not in self.features:
            raise ValueError("Both samples must be analyzed first")
        
        q_feat = self.features[questioned_id]
        k_feat = self.features[known_id]
        
        # Calculate similarities
        lexical_sim = self._calculate_lexical_similarity(q_feat, k_feat)
        syntactic_sim = self._calculate_syntactic_similarity(q_feat, k_feat)
        punctuation_sim = self._calculate_punctuation_similarity(q_feat, k_feat)
        stylistic_sim = self._calculate_stylistic_similarity(q_feat, k_feat)
        
        # Overall similarity (weighted average)
        overall_sim = (
            lexical_sim * 0.3 +
            syntactic_sim * 0.3 +
            punctuation_sim * 0.2 +
            stylistic_sim * 0.2
        )
        
        # Determine confidence
        confidence = self._determine_confidence(overall_sim)
        
        # Find matching and conflicting features
        matching, conflicting = self._identify_features(q_feat, k_feat, overall_sim)
        
        # Generate conclusion
        conclusion = self._generate_conclusion(confidence, overall_sim)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            q_feat, k_feat,
            lexical_sim, syntactic_sim, punctuation_sim, stylistic_sim,
            confidence
        )
        
        # Identify limitations
        limitations = self._identify_limitations(
            self.samples[questioned_id],
            self.samples[known_id],
            q_feat, k_feat
        )
        
        comparison = AuthorshipComparison(
            questioned_id=questioned_id,
            known_id=known_id,
            lexical_similarity=lexical_sim,
            syntactic_similarity=syntactic_sim,
            punctuation_similarity=punctuation_sim,
            stylistic_similarity=stylistic_sim,
            overall_similarity=overall_sim,
            confidence=confidence,
            matching_features=matching,
            conflicting_features=conflicting,
            conclusion=conclusion,
            reasoning=reasoning,
            limitations=limitations,
        )
        
        self.comparisons.append(comparison)
        
        return comparison

    def _calculate_lexical_similarity(
        self,
        feat1: LinguisticFeatures,
        feat2: LinguisticFeatures,
    ) -> float:
        """Calculate lexical similarity using advanced features."""
        score = 0.0
        factors = 0
        
        # Vocabulary richness
        if feat1.vocabulary_richness > 0 and feat2.vocabulary_richness > 0:
            ratio = min(feat1.vocabulary_richness, feat2.vocabulary_richness) / \
                    max(feat1.vocabulary_richness, feat2.vocabulary_richness)
            score += ratio
            factors += 1
        
        # Average word length
        if feat1.avg_word_length > 0 and feat2.avg_word_length > 0:
            diff = abs(feat1.avg_word_length - feat2.avg_word_length)
            similarity = max(0, 1.0 - (diff / 3.0))
            score += similarity
            factors += 1
        
        # Function words ratio (highly discriminative)
        if hasattr(feat1, 'function_words_ratio') and hasattr(feat2, 'function_words_ratio'):
            diff = abs(feat1.function_words_ratio - feat2.function_words_ratio)
            similarity = max(0, 1.0 - (diff * 5))  # More sensitive to differences
            score += similarity * 1.5  # Higher weight
            factors += 1.5
        
        # Modal verbs usage
        if hasattr(feat1, 'modal_verbs_count') and hasattr(feat2, 'modal_verbs_count'):
            # Normalize by text length (approximate)
            ratio1 = feat1.modal_verbs_count / max(1, feat1.word_count)
            ratio2 = feat2.modal_verbs_count / max(1, feat2.word_count)
            diff = abs(ratio1 - ratio2)
            similarity = max(0, 1.0 - (diff * 10))
            score += similarity
            factors += 1
        
        # Frequent words overlap (if available)
        if hasattr(feat1, 'frequent_words') and hasattr(feat2, 'frequent_words'):
            words1 = set(w for w, _ in feat1.frequent_words[:10])
            words2 = set(w for w, _ in feat2.frequent_words[:10])
            if words1 and words2:
                overlap = len(words1 & words2) / len(words1 | words2)
                score += overlap
                factors += 1
        
        # Pronoun usage patterns
        if hasattr(feat1, 'first_person_pronouns') and hasattr(feat2, 'first_person_pronouns'):
            # Normalize by word count
            ratio1 = feat1.first_person_pronouns / max(1, feat1.word_count)
            ratio2 = feat2.first_person_pronouns / max(1, feat2.word_count)
            diff = abs(ratio1 - ratio2)
            similarity = max(0, 1.0 - (diff * 20))  # Very sensitive for forensics
            score += similarity
            factors += 1
        
        return score / max(1, factors)

    def _calculate_syntactic_similarity(
        self,
        feat1: LinguisticFeatures,
        feat2: LinguisticFeatures,
    ) -> float:
        """Calculate syntactic similarity using advanced features."""
        score = 0.0
        factors = 0
        
        # Average sentence length (corrected attribute name)
        if feat1.avg_sentence_length > 0 and feat2.avg_sentence_length > 0:
            diff = abs(feat1.avg_sentence_length - feat2.avg_sentence_length)
            similarity = max(0, 1.0 - (diff / 10.0))
            score += similarity
            factors += 1
        
        # Sentence length variance (if available)
        if hasattr(feat1, 'sentence_length_variance') and hasattr(feat2, 'sentence_length_variance'):
            if feat1.sentence_length_variance > 0 and feat2.sentence_length_variance > 0:
                ratio = min(feat1.sentence_length_variance, feat2.sentence_length_variance) / \
                        max(feat1.sentence_length_variance, feat2.sentence_length_variance)
                score += ratio
                factors += 1
        
        # Passive voice usage (highly discriminative for forensics)
        if hasattr(feat1, 'passive_voice_ratio') and hasattr(feat2, 'passive_voice_ratio'):
            diff = abs(feat1.passive_voice_ratio - feat2.passive_voice_ratio)
            similarity = max(0, 1.0 - (diff * 3))  # Sensitive to differences
            score += similarity * 1.3  # Higher weight for syntactic features
            factors += 1.3
        
        # Readability complexity measures
        if hasattr(feat1, 'flesch_reading_ease') and hasattr(feat2, 'flesch_reading_ease'):
            if feat1.flesch_reading_ease is not None and feat2.flesch_reading_ease is not None:
                diff = abs(feat1.flesch_reading_ease - feat2.flesch_reading_ease)
                similarity = max(0, 1.0 - (diff / 100.0))  # Normalized to 0-100 scale
                score += similarity
                factors += 1
        
        if hasattr(feat1, 'gunning_fog_index') and hasattr(feat2, 'gunning_fog_index'):
            if feat1.gunning_fog_index is not None and feat2.gunning_fog_index is not None:
                diff = abs(feat1.gunning_fog_index - feat2.gunning_fog_index)
                similarity = max(0, 1.0 - (diff / 20.0))  # Normalized to typical range
                score += similarity
                factors += 1
        
        # Transition words usage (syntactic complexity indicator)
        if hasattr(feat1, 'transition_words') and hasattr(feat2, 'transition_words'):
            ratio1 = feat1.transition_words / max(1, feat1.sentence_count)
            ratio2 = feat2.transition_words / max(1, feat2.sentence_count)
            diff = abs(ratio1 - ratio2)
            similarity = max(0, 1.0 - (diff * 5))
            score += similarity
            factors += 1
        
        return score / max(1, factors)

    def _calculate_punctuation_similarity(
        self,
        feat1: LinguisticFeatures,
        feat2: LinguisticFeatures,
    ) -> float:
        """Calculate punctuation similarity."""
        score = 0.0
        factors = 0
        
        # Comma usage
        diff = abs(feat1.comma_per_sentence - feat2.comma_per_sentence)
        similarity = max(0, 1.0 - (diff / 3.0))
        score += similarity
        factors += 1
        
        # Exclamation marks (presence/absence)
        if (feat1.exclamation_usage > 0) == (feat2.exclamation_usage > 0):
            score += 1.0
        factors += 1
        
        # Question marks
        if (feat1.question_usage > 0) == (feat2.question_usage > 0):
            score += 0.5
        factors += 1
        
        # Semicolon usage
        if (feat1.semicolon_usage > 0) == (feat2.semicolon_usage > 0):
            score += 0.5
        factors += 1
        
        return score / max(1, factors)

    def _calculate_stylistic_similarity(
        self,
        feat1: LinguisticFeatures,
        feat2: LinguisticFeatures,
    ) -> float:
        """Calculate stylistic similarity using advanced features."""
        score = 0.0
        factors = 0
        
        # Contractions usage (if available)
        if hasattr(feat1, 'contractions_count') and hasattr(feat2, 'contractions_count'):
            if feat1.word_count > 0 and feat2.word_count > 0:
                rate1 = feat1.contractions_count / feat1.word_count
                rate2 = feat2.contractions_count / feat2.word_count
                diff = abs(rate1 - rate2)
                similarity = max(0, 1.0 - (diff * 10))
                score += similarity
                factors += 1
        
        # Capitalization patterns (advanced error analysis)
        if hasattr(feat1, 'capitalization_errors') and hasattr(feat2, 'capitalization_errors'):
            # Both have same error patterns
            if (feat1.capitalization_errors > 0) == (feat2.capitalization_errors > 0):
                score += 0.8
            factors += 1
        
        # Uppercase usage ratio (character-level stylistics)
        if hasattr(feat1, 'uppercase_ratio') and hasattr(feat2, 'uppercase_ratio'):
            diff = abs(feat1.uppercase_ratio - feat2.uppercase_ratio)
            similarity = max(0, 1.0 - (diff * 20))  # Sensitive to capitalization style
            score += similarity
            factors += 1
        
        # Sentiment patterns (emotional style consistency)
        if hasattr(feat1, 'sentiment_score') and hasattr(feat2, 'sentiment_score'):
            diff = abs(feat1.sentiment_score - feat2.sentiment_score)
            similarity = max(0, 1.0 - (diff * 2))  # Sentiment range is -1 to 1
            score += similarity
            factors += 1
        
        # Discourse marker usage (sophisticated writing style)
        if hasattr(feat1, 'discourse_markers') and hasattr(feat2, 'discourse_markers'):
            markers1 = set(feat1.discourse_markers) if feat1.discourse_markers else set()
            markers2 = set(feat2.discourse_markers) if feat2.discourse_markers else set()
            
            if markers1 or markers2:
                if not markers1 and not markers2:
                    similarity = 1.0  # Both don't use discourse markers
                elif not markers1 or not markers2:
                    similarity = 0.0  # One uses, one doesn't
                else:
                    overlap = len(markers1 & markers2)
                    total = len(markers1 | markers2)
                    similarity = overlap / total if total > 0 else 0
                score += similarity
                factors += 1
        
        # Error pattern consistency (forensic signature)
        if hasattr(feat1, 'spelling_errors') and hasattr(feat2, 'spelling_errors'):
            errors1 = set(feat1.spelling_errors) if feat1.spelling_errors else set()
            errors2 = set(feat2.spelling_errors) if feat2.spelling_errors else set()
            
            # Consistent error patterns are highly indicative
            if errors1 or errors2:
                if not errors1 and not errors2:
                    similarity = 1.0  # Both spell correctly
                elif errors1 and errors2:
                    # Check for common specific errors
                    common_errors = errors1 & errors2
                    if common_errors:
                        similarity = 0.9  # Same specific errors = strong match
                    else:
                        similarity = 0.3  # Different errors = weak match
                else:
                    similarity = 0.1  # One spells correctly, one doesn't
                score += similarity * 1.2  # High weight for error consistency
                factors += 1.2
        
        # Repeated words (stylistic quirk)
        if hasattr(feat1, 'repeated_words') and hasattr(feat2, 'repeated_words'):
            if (feat1.repeated_words > 0) == (feat2.repeated_words > 0):
                score += 0.7
            factors += 1
        
        return score / max(1, factors)

    def _determine_confidence(self, similarity: float) -> AuthorshipConfidence:
        """Determine confidence level from similarity score."""
        if similarity >= 0.85:
            return AuthorshipConfidence.HIGHLY_LIKELY
        elif similarity >= 0.70:
            return AuthorshipConfidence.PROBABLE
        elif similarity >= 0.50:
            return AuthorshipConfidence.POSSIBLE
        elif similarity >= 0.30:
            return AuthorshipConfidence.INCONCLUSIVE
        elif similarity >= 0.15:
            return AuthorshipConfidence.UNLIKELY
        else:
            return AuthorshipConfidence.HIGHLY_UNLIKELY

    def _identify_features(
        self,
        feat1: LinguisticFeatures,
        feat2: LinguisticFeatures,
        similarity: float,
    ) -> Tuple[List[str], List[str]]:
        """Identify matching and conflicting features."""
        matching = []
        conflicting = []
        
        # Vocabulary richness
        ratio = min(feat1.vocabulary_richness, feat2.vocabulary_richness) / \
                max(feat1.vocabulary_richness, feat2.vocabulary_richness) if feat2.vocabulary_richness > 0 else 0
        if ratio > 0.9:
            matching.append(f"Similar vocabulary richness ({feat1.vocabulary_richness:.3f} vs {feat2.vocabulary_richness:.3f})")
        elif ratio < 0.7:
            conflicting.append(f"Different vocabulary richness ({feat1.vocabulary_richness:.3f} vs {feat2.vocabulary_richness:.3f})")
        
        # Sentence length
        diff = abs(feat1.average_sentence_length - feat2.average_sentence_length)
        if diff < 2:
            matching.append(f"Similar sentence length ({feat1.average_sentence_length:.1f} vs {feat2.average_sentence_length:.1f} words)")
        elif diff > 5:
            conflicting.append(f"Different sentence length ({feat1.average_sentence_length:.1f} vs {feat2.average_sentence_length:.1f} words)")
        
        # Contractions
        if (feat1.contractions_count > 0) == (feat2.contractions_count > 0):
            matching.append(f"Similar contraction usage ({feat1.contractions_count} vs {feat2.contractions_count})")
        
        return matching, conflicting

    def _generate_conclusion(
        self,
        confidence: AuthorshipConfidence,
        similarity: float,
    ) -> str:
        """Generate conclusion statement."""
        if confidence == AuthorshipConfidence.HIGHLY_LIKELY:
            return f"The questioned document is HIGHLY LIKELY written by the same author ({similarity:.0%} similarity)"
        elif confidence == AuthorshipConfidence.PROBABLE:
            return f"The questioned document is PROBABLY written by the same author ({similarity:.0%} similarity)"
        elif confidence == AuthorshipConfidence.POSSIBLE:
            return f"The questioned document is POSSIBLY written by the same author ({similarity:.0%} similarity)"
        elif confidence == AuthorshipConfidence.INCONCLUSIVE:
            return f"Analysis is INCONCLUSIVE regarding authorship ({similarity:.0%} similarity)"
        elif confidence == AuthorshipConfidence.UNLIKELY:
            return f"The questioned document is UNLIKELY written by the same author ({similarity:.0%} similarity)"
        else:
            return f"The questioned document is HIGHLY UNLIKELY written by the same author ({similarity:.0%} similarity)"

    def _generate_reasoning(
        self,
        feat1: LinguisticFeatures,
        feat2: LinguisticFeatures,
        lex_sim: float,
        syn_sim: float,
        punc_sim: float,
        style_sim: float,
        confidence: AuthorshipConfidence,
    ) -> List[str]:
        """Generate reasoning for comparison."""
        reasoning = []
        
        reasoning.append(f"Lexical similarity: {lex_sim:.0%}")
        reasoning.append(f"Syntactic similarity: {syn_sim:.0%}")
        reasoning.append(f"Punctuation similarity: {punc_sim:.0%}")
        reasoning.append(f"Stylistic similarity: {style_sim:.0%}")
        
        reasoning.append(f"\nQuestioned: {feat1.total_words} words, {feat1.total_sentences} sentences")
        reasoning.append(f"Known: {feat2.total_words} words, {feat2.total_sentences} sentences")
        
        return reasoning

    def _identify_limitations(
        self,
        sample1: TextSample,
        sample2: TextSample,
        feat1: LinguisticFeatures,
        feat2: LinguisticFeatures,
    ) -> List[str]:
        """Identify limitations in analysis."""
        limitations = []
        
        if feat1.total_words < 100:
            limitations.append("Questioned document is short (<100 words) - reduces reliability")
        
        if feat2.total_words < 100:
            limitations.append("Known sample is short (<100 words) - reduces reliability")
        
        if sample1.document_type != sample2.document_type and sample1.document_type != "unknown":
            limitations.append(f"Different document types ({sample1.document_type} vs {sample2.document_type}) may affect comparison")
        
        limitations.append("Authorship analysis cannot provide absolute certainty")
        limitations.append("External factors (stress, time pressure, disguise) can affect writing style")
        limitations.append("Recommendation: Combine with other evidence")
        
        return limitations

    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics."""
        if not self.comparisons:
            confidence_dist = {}
        else:
            confidence_dist = {}
            for comp in self.comparisons:
                conf = comp.confidence.value
                confidence_dist[conf] = confidence_dist.get(conf, 0) + 1
        
        avg_similarity = 0.0
        if self.comparisons:
            avg_similarity = sum(c.overall_similarity for c in self.comparisons) / len(self.comparisons)
        
        return {
            "total_samples": self.total_samples,
            "total_comparisons": self.total_comparisons,
            "confidence_distribution": confidence_dist,
            "average_similarity": avg_similarity,
        }
    
    def generate_forensic_report(self, comparison: AuthorshipComparison) -> str:
        """
        Generate comprehensive forensic report for court presentation.
        
        Args:
            comparison: AuthorshipComparison result to report on
            
        Returns:
            Formatted forensic report string
        """
        report = []
        report.append("=" * 80)
        report.append("FORENSIC LINGUISTIC ANALYSIS REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Case information
        report.append("CASE INFORMATION:")
        report.append(f"Questioned Document ID: {comparison.questioned_id}")
        report.append(f"Known Sample ID: {comparison.known_id}")
        report.append(f"Analysis Date: {comparison.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Executive summary
        report.append("EXECUTIVE SUMMARY:")
        report.append(f"Overall Similarity Score: {comparison.overall_similarity:.3f}")
        report.append(f"Confidence Level: {comparison.confidence.value}")
        report.append(f"Conclusion: {comparison.conclusion}")
        report.append("")
        
        # Detailed analysis
        report.append("DETAILED LINGUISTIC ANALYSIS:")
        report.append("")
        
        report.append("1. LEXICAL ANALYSIS:")
        report.append(f"   Similarity Score: {comparison.lexical_similarity:.3f}")
        report.append("   - Vocabulary usage patterns")
        report.append("   - Function word distribution")
        report.append("   - Pronoun usage consistency")
        report.append("")
        
        report.append("2. SYNTACTIC ANALYSIS:")
        report.append(f"   Similarity Score: {comparison.syntactic_similarity:.3f}")
        report.append("   - Sentence structure patterns")
        report.append("   - Passive voice usage")
        report.append("   - Complexity measures (Flesch, Gunning Fog)")
        report.append("")
        
        report.append("3. PUNCTUATION ANALYSIS:")
        report.append(f"   Similarity Score: {comparison.punctuation_similarity:.3f}")
        report.append("   - Comma usage patterns")
        report.append("   - Specialized punctuation marks")
        report.append("")
        
        report.append("4. STYLISTIC ANALYSIS:")
        report.append(f"   Similarity Score: {comparison.stylistic_similarity:.3f}")
        report.append("   - Character-level features")
        report.append("   - Error pattern consistency")
        report.append("   - Discourse marker usage")
        report.append("")
        
        # Matching features
        if comparison.matching_features:
            report.append("SUPPORTING EVIDENCE (Matching Features):")
            for feature in comparison.matching_features:
                report.append(f"- {feature}")
            report.append("")
        
        # Conflicting features
        if comparison.conflicting_features:
            report.append("CONTRARY EVIDENCE (Conflicting Features):")
            for feature in comparison.conflicting_features:
                report.append(f"- {feature}")
            report.append("")
        
        # Reasoning
        if comparison.reasoning:
            report.append("EXPERT ANALYSIS:")
            for line in comparison.reasoning:
                report.append(f"{line}")
            report.append("")
        
        # Limitations
        if comparison.limitations:
            report.append("LIMITATIONS AND CONSIDERATIONS:")
            for limitation in comparison.limitations:
                report.append(f"- {limitation}")
            report.append("")
        
        # Methodology
        report.append("METHODOLOGY:")
        report.append("This analysis employed computational forensic linguistics methods")
        report.append("including advanced stylometric analysis, statistical comparison of")
        report.append("linguistic features, and multi-dimensional similarity assessment.")
        report.append("The analysis considers lexical, syntactic, punctuation, and")
        report.append("stylistic dimensions with forensically weighted scoring.")
        report.append("")
        
        # Disclaimer
        report.append("EXPERT OPINION DISCLAIMER:")
        report.append("This analysis represents a computational linguistic comparison")
        report.append("based on measurable textual features. Results should be")
        report.append("interpreted by qualified forensic linguistics experts and")
        report.append("considered alongside other investigative evidence.")
        report.append("")
        
        report.append("=" * 80)
        report.append("END OF REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)


# Example usage
if __name__ == "__main__":
    print("=== AUTHORSHIP ANALYZER DEMO ===\n")
    
    analyzer = AuthorshipAnalyzer()
    
    # Scenario 1: Ransom note comparison
    print("=== SCENARIO 1: Ransom Note Analysis ===")
    
    ransom_text = """
    We have your daughter. She is safe for now. If you want to see her again, 
    you will follow our instructions exactly. Don't contact the police. We're 
    watching you. Put $50,000 in small bills in a backpack. Wait for further 
    instructions. We'll be in touch soon. Don't try anything stupid.
    """
    
    suspect_text = """
    I'm writing to explain why I can't make it to work tomorrow. I've got a 
    family emergency that's come up suddenly. My daughter's sick and I need to 
    take her to the doctor. I'll be back as soon as I can. Don't worry about 
    the project. We're on schedule and everything's under control. I'll keep 
    you updated on the situation.
    """
    
    # Analyze both samples
    ransom_sample = TextSample(
        sample_id="RANSOM_001",
        text=ransom_text,
        document_type="ransom_note",
        author="Unknown"
    )
    
    suspect_sample = TextSample(
        sample_id="SUSPECT_001",
        text=suspect_text,
        document_type="letter",
        author="Suspect A"
    )
    
    ransom_features = analyzer.analyze_text(ransom_sample)
    suspect_features = analyzer.analyze_text(suspect_sample)
    
    print(f"Ransom note: {ransom_features.total_words} words, {ransom_features.total_sentences} sentences")
    print(f"  Avg word length: {ransom_features.average_word_length:.2f}")
    print(f"  Avg sentence length: {ransom_features.average_sentence_length:.1f} words")
    print(f"  Contractions: {ransom_features.contractions_count}")
    
    print(f"\nSuspect sample: {suspect_features.total_words} words, {suspect_features.total_sentences} sentences")
    print(f"  Avg word length: {suspect_features.average_word_length:.2f}")
    print(f"  Avg sentence length: {suspect_features.average_sentence_length:.1f} words")
    print(f"  Contractions: {suspect_features.contractions_count}")
    
    # Compare
    comparison = analyzer.compare_authorship("RANSOM_001", "SUSPECT_001")
    
    print(f"\n=== COMPARISON RESULT ===")
    print(f"Confidence: {comparison.confidence.value.upper()}")
    print(f"Overall Similarity: {comparison.overall_similarity:.0%}")
    print(f"\nConclusion: {comparison.conclusion}")
    
    print(f"\nSimilarity Breakdown:")
    for reason in comparison.reasoning[:4]:
        print(f"  {reason}")
    
    if comparison.matching_features:
        print(f"\nMatching Features:")
        for feature in comparison.matching_features[:3]:
            print(f"  ✓ {feature}")
    
    if comparison.conflicting_features:
        print(f"\nConflicting Features:")
        for feature in comparison.conflicting_features[:3]:
            print(f"  ✗ {feature}")
    
    # Scenario 2: Same author comparison
    print("\n\n=== SCENARIO 2: Same Author Verification ===")
    
    email1 = """
    Hey everyone, just wanted to touch base about the meeting tomorrow. I think 
    we should probably reschedule it; things have been crazy lately and I don't 
    think we're ready. Let me know what you think. Also, did anyone see the game 
    last night? That was incredible!
    """
    
    email2 = """
    Quick update on the project - we're making good progress but I think we need 
    more time. Can't rush these things, you know? Let's touch base next week and 
    see where we stand. Hope everyone's having a good day!
    """
    
    email1_sample = TextSample(sample_id="EMAIL_001", text=email1, document_type="email")
    email2_sample = TextSample(sample_id="EMAIL_002", text=email2, document_type="email")
    
    analyzer.analyze_text(email1_sample)
    analyzer.analyze_text(email2_sample)
    
    comparison2 = analyzer.compare_authorship("EMAIL_001", "EMAIL_002")
    
    print(f"Confidence: {comparison2.confidence.value.upper()}")
    print(f"Similarity: {comparison2.overall_similarity:.0%}")
    print(f"Conclusion: {comparison2.conclusion}")
    
    # Statistics
    print("\n=== STATISTICS ===")
    stats = analyzer.get_statistics()
    print(f"Total samples analyzed: {stats['total_samples']}")
    print(f"Total comparisons: {stats['total_comparisons']}")
    print(f"Average similarity: {stats['average_similarity']:.0%}")
    if stats['confidence_distribution']:
        print("Confidence distribution:")
        for conf, count in stats['confidence_distribution'].items():
            print(f"  {conf}: {count}")
