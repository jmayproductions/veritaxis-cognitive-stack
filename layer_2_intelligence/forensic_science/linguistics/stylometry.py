"""
Forensic Linguistics Stylometry Engine

Advanced quantitative stylometry system for statistical linguistic analysis,
n-gram analysis, and quantitative writing style profiling for forensic
identification and authorship attribution.

Created: November 3, 2025
Author: Forensic Linguistics Framework  
Version: 1.0
"""

import re
import json
import math
import numpy as np
from collections import Counter, defaultdict
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
from itertools import combinations

from ...base_module import BaseModule


class StyleMetric(Enum):
    """Types of stylometric measurements."""
    LEXICAL_RICHNESS = "Lexical Richness"
    SENTENCE_COMPLEXITY = "Sentence Complexity"
    FUNCTION_WORDS = "Function Words"
    CHARACTER_NGRAMS = "Character N-grams"
    WORD_NGRAMS = "Word N-grams"
    PUNCTUATION_STYLE = "Punctuation Style"
    READABILITY = "Readability Metrics"
    VOCABULARY_DISTRIBUTION = "Vocabulary Distribution"
    SYNTACTIC_PATTERNS = "Syntactic Patterns"


@dataclass
class NgramProfile:
    """N-gram frequency profile for stylometric analysis."""
    
    # Character n-grams
    char_unigrams: Dict[str, float] = field(default_factory=dict)
    char_bigrams: Dict[str, float] = field(default_factory=dict)
    char_trigrams: Dict[str, float] = field(default_factory=dict)
    
    # Word n-grams
    word_unigrams: Dict[str, float] = field(default_factory=dict)
    word_bigrams: Dict[str, float] = field(default_factory=dict)
    word_trigrams: Dict[str, float] = field(default_factory=dict)
    
    # Part-of-speech n-grams (simplified)
    pos_bigrams: Dict[str, float] = field(default_factory=dict)
    pos_trigrams: Dict[str, float] = field(default_factory=dict)


@dataclass
class LexicalMetrics:
    """Comprehensive lexical analysis metrics."""
    
    # Basic metrics
    total_words: int = 0
    unique_words: int = 0
    vocabulary_richness: float = 0.0
    
    # Advanced richness measures
    type_token_ratio: float = 0.0
    moving_average_ttr: float = 0.0
    guiraud_index: float = 0.0
    herdan_index: float = 0.0
    dugast_index: float = 0.0
    maas_index: float = 0.0
    
    # Word length analysis
    avg_word_length: float = 0.0
    word_length_variance: float = 0.0
    word_length_distribution: Dict[int, int] = field(default_factory=dict)
    
    # Frequency analysis
    hapax_legomena: int = 0  # Words appearing once
    dis_legomena: int = 0    # Words appearing twice
    frequency_spectrum: Dict[int, int] = field(default_factory=dict)
    
    # Function word analysis
    function_word_ratio: float = 0.0
    content_word_ratio: float = 0.0
    
    # Morphological analysis
    prefix_usage: Dict[str, int] = field(default_factory=dict)
    suffix_usage: Dict[str, int] = field(default_factory=dict)


@dataclass
class SyntacticMetrics:
    """Syntactic complexity and pattern metrics."""
    
    # Sentence metrics
    total_sentences: int = 0
    avg_sentence_length: float = 0.0
    sentence_length_variance: float = 0.0
    sentence_length_distribution: Dict[int, int] = field(default_factory=dict)
    
    # Clause analysis
    subordinate_clauses: int = 0
    coordinate_clauses: int = 0
    clause_complexity_ratio: float = 0.0
    
    # Phrase analysis
    noun_phrases: int = 0
    verb_phrases: int = 0
    prepositional_phrases: int = 0
    
    # Syntactic patterns
    passive_voice_ratio: float = 0.0
    modal_verb_ratio: float = 0.0
    conditional_constructions: int = 0
    
    # Dependency patterns
    dependency_depth: float = 0.0
    dependency_variance: float = 0.0


@dataclass
class PunctuationMetrics:
    """Punctuation usage patterns for stylometry."""
    
    # Basic punctuation
    comma_ratio: float = 0.0
    period_ratio: float = 0.0
    semicolon_ratio: float = 0.0
    colon_ratio: float = 0.0
    
    # Expressive punctuation
    exclamation_ratio: float = 0.0
    question_ratio: float = 0.0
    ellipsis_ratio: float = 0.0
    dash_ratio: float = 0.0
    
    # Quotation patterns
    quote_usage: int = 0
    quote_ratio: float = 0.0
    
    # Spacing patterns
    double_spacing: int = 0
    paragraph_breaks: int = 0
    
    # Punctuation sequences
    punctuation_patterns: Dict[str, int] = field(default_factory=dict)


@dataclass
class StyleProfile:
    """Comprehensive stylometric profile."""
    
    # Identification
    profile_id: str
    timestamp: datetime
    
    # Metrics
    lexical_metrics: LexicalMetrics
    syntactic_metrics: SyntacticMetrics
    punctuation_metrics: PunctuationMetrics
    ngram_profile: NgramProfile
    
    # Summary statistics
    style_vector: List[float] = field(default_factory=list)
    distinctive_features: List[str] = field(default_factory=list)
    
    # Metadata
    text_length: int = 0
    text_genre: Optional[str] = None
    language: str = "en"


@dataclass
class StyleComparison:
    """Stylometric comparison results."""
    
    # Identification
    profile1_id: str
    profile2_id: str
    timestamp: datetime
    
    # Overall similarity
    overall_similarity: float
    confidence_level: float
    
    # Metric-specific similarities
    lexical_similarity: float
    syntactic_similarity: float
    punctuation_similarity: float
    ngram_similarity: float
    
    # Detailed analysis
    similar_features: List[str]
    different_features: List[str]
    distinctive_patterns: List[str]
    
    # Statistical measures
    distance_measures: Dict[str, float]
    significance_tests: Dict[str, float]


class StylemetryEngine(BaseModule):
    """
    Advanced stylometry engine for quantitative linguistic analysis.
    
    Performs statistical analysis of writing style for forensic
    authorship attribution and text comparison.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize stylometry engine."""
        super().__init__(config)
        
        # Analysis storage
        self.profiles: Dict[str, StyleProfile] = {}
        self.comparisons: List[StyleComparison] = []
        
        # Initialize linguistic resources
        self._initialize_function_words()
        self._initialize_pos_patterns()
        
        # Analysis parameters
        self.min_text_length = 100  # Minimum words for reliable analysis
        self.ngram_sizes = [1, 2, 3]  # N-gram sizes to analyze
        self.ttr_window_size = 100   # Window size for moving TTR
        
        # Feature weights for similarity calculation
        self.similarity_weights = {
            'lexical': 0.3,
            'syntactic': 0.25,
            'punctuation': 0.2,
            'ngram': 0.25
        }
    
    def _initialize_function_words(self):
        """Initialize comprehensive function word list."""
        self.function_words = {
            # Articles
            'a', 'an', 'the',
            
            # Prepositions
            'in', 'on', 'at', 'by', 'for', 'with', 'without', 'to', 'from',
            'into', 'onto', 'upon', 'about', 'above', 'below', 'under',
            'over', 'through', 'between', 'among', 'during', 'before',
            'after', 'since', 'until', 'within', 'beyond', 'beneath',
            
            # Pronouns
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him',
            'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its',
            'our', 'their', 'mine', 'yours', 'hers', 'ours', 'theirs',
            'myself', 'yourself', 'himself', 'herself', 'itself',
            'ourselves', 'yourselves', 'themselves',
            
            # Conjunctions
            'and', 'or', 'but', 'nor', 'for', 'so', 'yet', 'because',
            'since', 'as', 'while', 'although', 'though', 'unless',
            'if', 'when', 'where', 'why', 'how', 'that', 'which',
            'who', 'whom', 'whose',
            
            # Auxiliary verbs
            'is', 'am', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'shall', 'should', 'may', 'might', 'must', 'can', 'could',
            
            # Common adverbs
            'not', 'no', 'yes', 'very', 'too', 'so', 'just', 'only',
            'also', 'still', 'already', 'yet', 'again', 'never',
            'always', 'often', 'sometimes', 'usually', 'here', 'there',
            'where', 'when', 'how', 'why', 'then', 'now', 'soon',
            'today', 'tomorrow', 'yesterday'
        }
    
    def _initialize_pos_patterns(self):
        """Initialize part-of-speech pattern recognition."""
        # Simplified POS detection patterns
        self.pos_patterns = {
            'noun': r'\b\w+(?:s|es|ies|tion|sion|ness|ment|ity|ty)\b',
            'verb': r'\b\w+(?:ed|ing|s|es)\b',
            'adjective': r'\b\w+(?:er|est|ly|ful|less|ous|ive|al)\b',
            'adverb': r'\b\w+ly\b'
        }
    
    def analyze_style(self, text: str, profile_id: str, 
                     genre: Optional[str] = None) -> StyleProfile:
        """
        Perform comprehensive stylometric analysis of text.
        
        Args:
            text: Text to analyze
            profile_id: Unique identifier for the style profile
            genre: Optional genre classification
            
        Returns:
            StyleProfile: Comprehensive stylometric profile
        """
        # Preprocessing
        words = re.findall(r'\b\w+\b', text.lower())
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Check minimum length
        if len(words) < self.min_text_length:
            raise ValueError(f"Text too short for reliable analysis (minimum {self.min_text_length} words)")
        
        # Perform analysis
        lexical_metrics = self._analyze_lexical_features(text, words)
        syntactic_metrics = self._analyze_syntactic_features(text, words, sentences)
        punctuation_metrics = self._analyze_punctuation_features(text)
        ngram_profile = self._analyze_ngrams(text, words)
        
        # Create style vector
        style_vector = self._create_style_vector(
            lexical_metrics, syntactic_metrics, punctuation_metrics, ngram_profile
        )
        
        # Identify distinctive features
        distinctive_features = self._identify_distinctive_features(
            lexical_metrics, syntactic_metrics, punctuation_metrics
        )
        
        # Create profile
        profile = StyleProfile(
            profile_id=profile_id,
            timestamp=datetime.now(),
            lexical_metrics=lexical_metrics,
            syntactic_metrics=syntactic_metrics,
            punctuation_metrics=punctuation_metrics,
            ngram_profile=ngram_profile,
            style_vector=style_vector,
            distinctive_features=distinctive_features,
            text_length=len(words),
            text_genre=genre,
            language="en"
        )
        
        # Store profile
        self.profiles[profile_id] = profile
        
        return profile
    
    def _analyze_lexical_features(self, text: str, words: List[str]) -> LexicalMetrics:
        """Analyze lexical features and vocabulary statistics."""
        
        metrics = LexicalMetrics()
        
        # Basic counts
        metrics.total_words = len(words)
        metrics.unique_words = len(set(words))
        
        # Word frequency analysis
        word_freq = Counter(words)
        
        # Vocabulary richness measures
        if metrics.total_words > 0:
            metrics.type_token_ratio = metrics.unique_words / metrics.total_words
            metrics.vocabulary_richness = metrics.type_token_ratio
            
            # Guiraud's Index: Types / sqrt(Tokens)
            metrics.guiraud_index = metrics.unique_words / math.sqrt(metrics.total_words)
            
            # Herdan's Index: log(Types) / log(Tokens)
            if metrics.total_words > 1:
                metrics.herdan_index = math.log(metrics.unique_words) / math.log(metrics.total_words)
            
            # Dugast's Index: log²(Tokens) / (log(Tokens) - log(Types))
            if metrics.unique_words > 1:
                log_tokens = math.log(metrics.total_words)
                log_types = math.log(metrics.unique_words)
                metrics.dugast_index = (log_tokens ** 2) / (log_tokens - log_types)
            
            # Maas' Index: (log(Tokens) - log(Types)) / log²(Tokens)
            if metrics.total_words > 1:
                log_tokens = math.log(metrics.total_words)
                log_types = math.log(metrics.unique_words)
                metrics.maas_index = (log_tokens - log_types) / (log_tokens ** 2)
        
        # Moving average TTR
        metrics.moving_average_ttr = self._calculate_moving_ttr(words, self.ttr_window_size)
        
        # Word length analysis
        word_lengths = [len(word) for word in words]
        if word_lengths:
            metrics.avg_word_length = sum(word_lengths) / len(word_lengths)
            mean_length = metrics.avg_word_length
            metrics.word_length_variance = sum((l - mean_length) ** 2 for l in word_lengths) / len(word_lengths)
            
            # Word length distribution
            metrics.word_length_distribution = dict(Counter(word_lengths))
        
        # Frequency spectrum analysis
        frequency_counts = list(word_freq.values())
        metrics.frequency_spectrum = dict(Counter(frequency_counts))
        
        # Hapax and dis legomena
        metrics.hapax_legomena = sum(1 for count in frequency_counts if count == 1)
        metrics.dis_legomena = sum(1 for count in frequency_counts if count == 2)
        
        # Function vs content words
        function_words = [word for word in words if word in self.function_words]
        metrics.function_word_ratio = len(function_words) / len(words)
        metrics.content_word_ratio = 1.0 - metrics.function_word_ratio
        
        # Morphological analysis
        metrics.prefix_usage = self._analyze_prefixes(words)
        metrics.suffix_usage = self._analyze_suffixes(words)
        
        return metrics
    
    def _calculate_moving_ttr(self, words: List[str], window_size: int) -> float:
        """Calculate moving average type-token ratio."""
        if len(words) < window_size:
            return len(set(words)) / len(words)
        
        ttr_values = []
        for i in range(len(words) - window_size + 1):
            window = words[i:i + window_size]
            ttr = len(set(window)) / len(window)
            ttr_values.append(ttr)
        
        return sum(ttr_values) / len(ttr_values)
    
    def _analyze_prefixes(self, words: List[str]) -> Dict[str, int]:
        """Analyze prefix usage patterns."""
        common_prefixes = [
            'un', 're', 'pre', 'dis', 'in', 'im', 'ir', 'il',
            'non', 'anti', 'de', 'over', 'under', 'out', 'up',
            'sub', 'inter', 'super', 'trans', 'auto', 'co', 'ex'
        ]
        
        prefix_counts = Counter()
        for word in words:
            if len(word) > 4:  # Only check longer words
                for prefix in common_prefixes:
                    if word.startswith(prefix):
                        prefix_counts[prefix] += 1
        
        return dict(prefix_counts)
    
    def _analyze_suffixes(self, words: List[str]) -> Dict[str, int]:
        """Analyze suffix usage patterns."""
        common_suffixes = [
            'ed', 'ing', 'ly', 'er', 'est', 'tion', 'sion', 'ness',
            'ment', 'ful', 'less', 'able', 'ible', 'ous', 'ive',
            'al', 'ic', 'ical', 'ish', 'ize', 'ise', 'ify', 'ate'
        ]
        
        suffix_counts = Counter()
        for word in words:
            if len(word) > 4:  # Only check longer words
                for suffix in common_suffixes:
                    if word.endswith(suffix):
                        suffix_counts[suffix] += 1
        
        return dict(suffix_counts)
    
    def _analyze_syntactic_features(self, text: str, words: List[str], 
                                  sentences: List[str]) -> SyntacticMetrics:
        """Analyze syntactic complexity and patterns."""
        
        metrics = SyntacticMetrics()
        
        # Basic sentence metrics
        metrics.total_sentences = len(sentences)
        if metrics.total_sentences > 0:
            sentence_lengths = [len(s.split()) for s in sentences]
            metrics.avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths)
            
            mean_length = metrics.avg_sentence_length
            metrics.sentence_length_variance = sum(
                (l - mean_length) ** 2 for l in sentence_lengths
            ) / len(sentence_lengths)
            
            metrics.sentence_length_distribution = dict(Counter(sentence_lengths))
        
        # Clause analysis (simplified)
        subordinating_conjunctions = [
            'because', 'since', 'as', 'although', 'though', 'while',
            'whereas', 'if', 'unless', 'when', 'whenever', 'where',
            'wherever', 'before', 'after', 'until', 'that', 'which',
            'who', 'whom', 'whose'
        ]
        
        coordinating_conjunctions = ['and', 'but', 'or', 'nor', 'for', 'so', 'yet']
        
        text_lower = text.lower()
        metrics.subordinate_clauses = sum(
            text_lower.count(f' {conj} ') for conj in subordinating_conjunctions
        )
        metrics.coordinate_clauses = sum(
            text_lower.count(f' {conj} ') for conj in coordinating_conjunctions
        )
        
        total_clauses = metrics.subordinate_clauses + metrics.coordinate_clauses
        if total_clauses > 0:
            metrics.clause_complexity_ratio = metrics.subordinate_clauses / total_clauses
        
        # Passive voice detection (simplified)
        be_verbs = ['is', 'are', 'was', 'were', 'been', 'being']
        passive_count = 0
        for sentence in sentences:
            sentence_words = sentence.lower().split()
            for i, word in enumerate(sentence_words[:-1]):
                if word in be_verbs:
                    next_word = sentence_words[i + 1]
                    # Simple check for past participle (ends with -ed or common irregular forms)
                    if (next_word.endswith('ed') or 
                        next_word in ['taken', 'given', 'written', 'spoken', 'broken']):
                        passive_count += 1
        
        if metrics.total_sentences > 0:
            metrics.passive_voice_ratio = passive_count / metrics.total_sentences
        
        # Modal verbs
        modal_verbs = ['can', 'could', 'may', 'might', 'must', 'shall', 'should', 'will', 'would']
        modal_count = sum(words.count(modal) for modal in modal_verbs)
        metrics.modal_verb_ratio = modal_count / len(words) if words else 0
        
        # Conditional constructions
        conditional_markers = ['if', 'unless', 'provided', 'assuming', 'suppose']
        metrics.conditional_constructions = sum(
            text_lower.count(f' {marker} ') for marker in conditional_markers
        )
        
        return metrics
    
    def _analyze_punctuation_features(self, text: str) -> PunctuationMetrics:
        """Analyze punctuation usage patterns."""
        
        metrics = PunctuationMetrics()
        
        # Count characters for ratio calculations
        char_count = len(text)
        if char_count == 0:
            return metrics
        
        # Basic punctuation ratios
        metrics.comma_ratio = text.count(',') / char_count
        metrics.period_ratio = text.count('.') / char_count
        metrics.semicolon_ratio = text.count(';') / char_count
        metrics.colon_ratio = text.count(':') / char_count
        
        # Expressive punctuation
        metrics.exclamation_ratio = text.count('!') / char_count
        metrics.question_ratio = text.count('?') / char_count
        metrics.ellipsis_ratio = text.count('...') / char_count
        metrics.dash_ratio = (text.count('-') + text.count('—')) / char_count
        
        # Quotation usage
        single_quotes = text.count("'")
        double_quotes = text.count('"')
        metrics.quote_usage = single_quotes + double_quotes
        metrics.quote_ratio = metrics.quote_usage / char_count
        
        # Spacing patterns
        metrics.double_spacing = len(re.findall(r'  +', text))
        metrics.paragraph_breaks = text.count('\n\n')
        
        # Punctuation patterns (sequences)
        punct_sequences = re.findall(r'[.!?,:;]+', text)
        metrics.punctuation_patterns = dict(Counter(punct_sequences))
        
        return metrics
    
    def _analyze_ngrams(self, text: str, words: List[str]) -> NgramProfile:
        """Analyze character and word n-grams."""
        
        profile = NgramProfile()
        
        # Character n-grams
        text_clean = re.sub(r'\s+', ' ', text.lower())
        
        # Character unigrams
        char_counts = Counter(text_clean)
        total_chars = len(text_clean)
        profile.char_unigrams = {
            char: count / total_chars 
            for char, count in char_counts.most_common(50)
        }
        
        # Character bigrams
        char_bigrams = [text_clean[i:i+2] for i in range(len(text_clean)-1)]
        bigram_counts = Counter(char_bigrams)
        total_bigrams = len(char_bigrams)
        profile.char_bigrams = {
            bigram: count / total_bigrams 
            for bigram, count in bigram_counts.most_common(100)
        }
        
        # Character trigrams
        char_trigrams = [text_clean[i:i+3] for i in range(len(text_clean)-2)]
        trigram_counts = Counter(char_trigrams)
        total_trigrams = len(char_trigrams)
        profile.char_trigrams = {
            trigram: count / total_trigrams 
            for trigram, count in trigram_counts.most_common(100)
        }
        
        # Word n-grams
        total_words = len(words)
        
        # Word unigrams
        word_counts = Counter(words)
        profile.word_unigrams = {
            word: count / total_words 
            for word, count in word_counts.most_common(100)
        }
        
        # Word bigrams
        if len(words) > 1:
            word_bigrams = [f"{words[i]} {words[i+1]}" for i in range(len(words)-1)]
            bigram_counts = Counter(word_bigrams)
            total_bigrams = len(word_bigrams)
            profile.word_bigrams = {
                bigram: count / total_bigrams 
                for bigram, count in bigram_counts.most_common(100)
            }
        
        # Word trigrams
        if len(words) > 2:
            word_trigrams = [f"{words[i]} {words[i+1]} {words[i+2]}" for i in range(len(words)-2)]
            trigram_counts = Counter(word_trigrams)
            total_trigrams = len(word_trigrams)
            profile.word_trigrams = {
                trigram: count / total_trigrams 
                for trigram, count in trigram_counts.most_common(100)
            }
        
        return profile
    
    def _create_style_vector(self, lexical: LexicalMetrics, syntactic: SyntacticMetrics,
                           punctuation: PunctuationMetrics, ngrams: NgramProfile) -> List[float]:
        """Create numerical style vector for comparison."""
        
        vector = []
        
        # Lexical features
        vector.extend([
            lexical.type_token_ratio,
            lexical.guiraud_index,
            lexical.herdan_index,
            lexical.avg_word_length,
            lexical.word_length_variance,
            lexical.function_word_ratio,
            lexical.hapax_legomena / max(1, lexical.total_words)
        ])
        
        # Syntactic features
        vector.extend([
            syntactic.avg_sentence_length,
            syntactic.sentence_length_variance,
            syntactic.passive_voice_ratio,
            syntactic.modal_verb_ratio,
            syntactic.clause_complexity_ratio
        ])
        
        # Punctuation features
        vector.extend([
            punctuation.comma_ratio,
            punctuation.period_ratio,
            punctuation.exclamation_ratio,
            punctuation.question_ratio,
            punctuation.semicolon_ratio
        ])
        
        # Top character bigrams (most discriminative)
        top_bigrams = sorted(ngrams.char_bigrams.items(), key=lambda x: x[1], reverse=True)[:20]
        bigram_vector = [freq for _, freq in top_bigrams]
        vector.extend(bigram_vector)
        
        return vector
    
    def _identify_distinctive_features(self, lexical: LexicalMetrics, 
                                     syntactic: SyntacticMetrics,
                                     punctuation: PunctuationMetrics) -> List[str]:
        """Identify distinctive stylistic features."""
        
        features = []
        
        # Lexical distinctiveness
        if lexical.type_token_ratio > 0.6:
            features.append("High vocabulary richness")
        elif lexical.type_token_ratio < 0.3:
            features.append("Low vocabulary richness")
        
        if lexical.avg_word_length > 5.5:
            features.append("Long average word length")
        elif lexical.avg_word_length < 4.0:
            features.append("Short average word length")
        
        if lexical.function_word_ratio > 0.6:
            features.append("High function word usage")
        elif lexical.function_word_ratio < 0.4:
            features.append("Low function word usage")
        
        # Syntactic distinctiveness
        if syntactic.avg_sentence_length > 25:
            features.append("Very long sentences")
        elif syntactic.avg_sentence_length < 10:
            features.append("Very short sentences")
        
        if syntactic.passive_voice_ratio > 0.3:
            features.append("High passive voice usage")
        
        if syntactic.modal_verb_ratio > 0.05:
            features.append("High modal verb usage")
        
        # Punctuation distinctiveness
        if punctuation.exclamation_ratio > 0.01:
            features.append("Frequent exclamation marks")
        
        if punctuation.semicolon_ratio > 0.005:
            features.append("Frequent semicolon usage")
        
        if punctuation.question_ratio > 0.01:
            features.append("Frequent question marks")
        
        return features
    
    def compare_styles(self, profile1_id: str, profile2_id: str) -> StyleComparison:
        """
        Compare two style profiles for similarity.
        
        Args:
            profile1_id: First profile ID
            profile2_id: Second profile ID
            
        Returns:
            StyleComparison: Detailed comparison results
        """
        if profile1_id not in self.profiles:
            raise ValueError(f"Profile {profile1_id} not found")
        if profile2_id not in self.profiles:
            raise ValueError(f"Profile {profile2_id} not found")
        
        profile1 = self.profiles[profile1_id]
        profile2 = self.profiles[profile2_id]
        
        # Calculate metric-specific similarities
        lexical_sim = self._compare_lexical_metrics(profile1.lexical_metrics, profile2.lexical_metrics)
        syntactic_sim = self._compare_syntactic_metrics(profile1.syntactic_metrics, profile2.syntactic_metrics)
        punctuation_sim = self._compare_punctuation_metrics(profile1.punctuation_metrics, profile2.punctuation_metrics)
        ngram_sim = self._compare_ngram_profiles(profile1.ngram_profile, profile2.ngram_profile)
        
        # Calculate overall similarity
        overall_sim = (
            lexical_sim * self.similarity_weights['lexical'] +
            syntactic_sim * self.similarity_weights['syntactic'] +
            punctuation_sim * self.similarity_weights['punctuation'] +
            ngram_sim * self.similarity_weights['ngram']
        )
        
        # Calculate distance measures
        distance_measures = self._calculate_distance_measures(profile1, profile2)
        
        # Identify similar and different features
        similar_features, different_features = self._identify_comparison_features(
            profile1, profile2, overall_sim
        )
        
        # Identify distinctive patterns
        distinctive_patterns = self._identify_distinctive_patterns(profile1, profile2)
        
        # Calculate confidence
        confidence = self._calculate_comparison_confidence(
            profile1, profile2, overall_sim, distance_measures
        )
        
        # Perform significance tests
        significance_tests = self._perform_significance_tests(profile1, profile2)
        
        # Create comparison
        comparison = StyleComparison(
            profile1_id=profile1_id,
            profile2_id=profile2_id,
            timestamp=datetime.now(),
            overall_similarity=overall_sim,
            confidence_level=confidence,
            lexical_similarity=lexical_sim,
            syntactic_similarity=syntactic_sim,
            punctuation_similarity=punctuation_sim,
            ngram_similarity=ngram_sim,
            similar_features=similar_features,
            different_features=different_features,
            distinctive_patterns=distinctive_patterns,
            distance_measures=distance_measures,
            significance_tests=significance_tests
        )
        
        self.comparisons.append(comparison)
        
        return comparison
    
    def _compare_lexical_metrics(self, lex1: LexicalMetrics, lex2: LexicalMetrics) -> float:
        """Compare lexical metrics between two profiles."""
        
        similarities = []
        
        # Type-token ratio similarity
        ttr_sim = 1.0 - abs(lex1.type_token_ratio - lex2.type_token_ratio)
        similarities.append(ttr_sim)
        
        # Word length similarity
        if lex1.avg_word_length > 0 and lex2.avg_word_length > 0:
            wl_diff = abs(lex1.avg_word_length - lex2.avg_word_length)
            wl_sim = max(0.0, 1.0 - (wl_diff / 3.0))  # Normalize by reasonable range
            similarities.append(wl_sim)
        
        # Function word ratio similarity
        fw_sim = 1.0 - abs(lex1.function_word_ratio - lex2.function_word_ratio)
        similarities.append(fw_sim)
        
        # Vocabulary richness indices
        if lex1.guiraud_index > 0 and lex2.guiraud_index > 0:
            guiraud_diff = abs(lex1.guiraud_index - lex2.guiraud_index)
            guiraud_sim = max(0.0, 1.0 - (guiraud_diff / 10.0))
            similarities.append(guiraud_sim)
        
        if lex1.herdan_index > 0 and lex2.herdan_index > 0:
            herdan_diff = abs(lex1.herdan_index - lex2.herdan_index)
            herdan_sim = max(0.0, 1.0 - (herdan_diff / 0.5))
            similarities.append(herdan_sim)
        
        # Word length distribution similarity
        wld_sim = self._compare_distributions(
            lex1.word_length_distribution, lex2.word_length_distribution
        )
        similarities.append(wld_sim)
        
        # Morphological similarity
        prefix_sim = self._compare_distributions(lex1.prefix_usage, lex2.prefix_usage)
        suffix_sim = self._compare_distributions(lex1.suffix_usage, lex2.suffix_usage)
        similarities.extend([prefix_sim, suffix_sim])
        
        return sum(similarities) / len(similarities)
    
    def _compare_syntactic_metrics(self, syn1: SyntacticMetrics, syn2: SyntacticMetrics) -> float:
        """Compare syntactic metrics between two profiles."""
        
        similarities = []
        
        # Sentence length similarity
        if syn1.avg_sentence_length > 0 and syn2.avg_sentence_length > 0:
            sl_diff = abs(syn1.avg_sentence_length - syn2.avg_sentence_length)
            sl_sim = max(0.0, 1.0 - (sl_diff / 20.0))  # Normalize by reasonable range
            similarities.append(sl_sim)
        
        # Sentence length variance similarity
        if syn1.sentence_length_variance > 0 and syn2.sentence_length_variance > 0:
            slv_diff = abs(syn1.sentence_length_variance - syn2.sentence_length_variance)
            slv_sim = max(0.0, 1.0 - (slv_diff / 100.0))
            similarities.append(slv_sim)
        
        # Passive voice similarity
        pv_sim = 1.0 - abs(syn1.passive_voice_ratio - syn2.passive_voice_ratio)
        similarities.append(pv_sim)
        
        # Modal verb similarity
        mv_sim = 1.0 - abs(syn1.modal_verb_ratio - syn2.modal_verb_ratio)
        similarities.append(mv_sim)
        
        # Clause complexity similarity
        cc_sim = 1.0 - abs(syn1.clause_complexity_ratio - syn2.clause_complexity_ratio)
        similarities.append(cc_sim)
        
        # Sentence length distribution similarity
        sld_sim = self._compare_distributions(
            syn1.sentence_length_distribution, syn2.sentence_length_distribution
        )
        similarities.append(sld_sim)
        
        return sum(similarities) / len(similarities)
    
    def _compare_punctuation_metrics(self, punc1: PunctuationMetrics, punc2: PunctuationMetrics) -> float:
        """Compare punctuation metrics between two profiles."""
        
        similarities = []
        
        # Basic punctuation ratios
        comma_sim = 1.0 - abs(punc1.comma_ratio - punc2.comma_ratio) * 100
        period_sim = 1.0 - abs(punc1.period_ratio - punc2.period_ratio) * 100
        similarities.extend([comma_sim, period_sim])
        
        # Expressive punctuation
        excl_sim = 1.0 - abs(punc1.exclamation_ratio - punc2.exclamation_ratio) * 100
        quest_sim = 1.0 - abs(punc1.question_ratio - punc2.question_ratio) * 100
        similarities.extend([excl_sim, quest_sim])
        
        # Advanced punctuation
        semi_sim = 1.0 - abs(punc1.semicolon_ratio - punc2.semicolon_ratio) * 100
        colon_sim = 1.0 - abs(punc1.colon_ratio - punc2.colon_ratio) * 100
        similarities.extend([semi_sim, colon_sim])
        
        # Quote usage similarity
        quote_sim = 1.0 - abs(punc1.quote_ratio - punc2.quote_ratio) * 100
        similarities.append(quote_sim)
        
        # Punctuation patterns similarity
        pattern_sim = self._compare_distributions(
            punc1.punctuation_patterns, punc2.punctuation_patterns
        )
        similarities.append(pattern_sim)
        
        # Ensure all similarities are in [0, 1] range
        similarities = [max(0.0, min(1.0, sim)) for sim in similarities]
        
        return sum(similarities) / len(similarities)
    
    def _compare_ngram_profiles(self, ngram1: NgramProfile, ngram2: NgramProfile) -> float:
        """Compare n-gram profiles between two texts."""
        
        similarities = []
        
        # Character n-gram similarities
        char_uni_sim = self._calculate_cosine_similarity(ngram1.char_unigrams, ngram2.char_unigrams)
        char_bi_sim = self._calculate_cosine_similarity(ngram1.char_bigrams, ngram2.char_bigrams)
        char_tri_sim = self._calculate_cosine_similarity(ngram1.char_trigrams, ngram2.char_trigrams)
        
        similarities.extend([char_uni_sim, char_bi_sim, char_tri_sim])
        
        # Word n-gram similarities
        word_uni_sim = self._calculate_cosine_similarity(ngram1.word_unigrams, ngram2.word_unigrams)
        word_bi_sim = self._calculate_cosine_similarity(ngram1.word_bigrams, ngram2.word_bigrams)
        word_tri_sim = self._calculate_cosine_similarity(ngram1.word_trigrams, ngram2.word_trigrams)
        
        similarities.extend([word_uni_sim, word_bi_sim, word_tri_sim])
        
        # Weight character n-grams more heavily for stylometry
        weighted_sim = (
            char_uni_sim * 0.1 + char_bi_sim * 0.25 + char_tri_sim * 0.25 +
            word_uni_sim * 0.15 + word_bi_sim * 0.15 + word_tri_sim * 0.1
        )
        
        return weighted_sim
    
    def _compare_distributions(self, dist1: Dict[Any, int], dist2: Dict[Any, int]) -> float:
        """Compare two frequency distributions."""
        
        if not dist1 and not dist2:
            return 1.0
        if not dist1 or not dist2:
            return 0.0
        
        # Get all keys
        all_keys = set(dist1.keys()) | set(dist2.keys())
        
        # Create normalized vectors
        total1 = sum(dist1.values())
        total2 = sum(dist2.values())
        
        vec1 = [dist1.get(key, 0) / total1 for key in all_keys]
        vec2 = [dist2.get(key, 0) / total2 for key in all_keys]
        
        # Calculate cosine similarity
        return self._cosine_similarity_vectors(vec1, vec2)
    
    def _calculate_cosine_similarity(self, freq1: Dict[str, float], freq2: Dict[str, float]) -> float:
        """Calculate cosine similarity between two frequency dictionaries."""
        
        if not freq1 and not freq2:
            return 1.0
        if not freq1 or not freq2:
            return 0.0
        
        # Get common keys
        common_keys = set(freq1.keys()) & set(freq2.keys())
        
        if not common_keys:
            return 0.0
        
        # Calculate dot product and magnitudes
        dot_product = sum(freq1[key] * freq2[key] for key in common_keys)
        
        magnitude1 = math.sqrt(sum(freq1[key] ** 2 for key in freq1))
        magnitude2 = math.sqrt(sum(freq2[key] ** 2 for key in freq2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def _cosine_similarity_vectors(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a ** 2 for a in vec1))
        magnitude2 = math.sqrt(sum(a ** 2 for a in vec2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def _calculate_distance_measures(self, profile1: StyleProfile, profile2: StyleProfile) -> Dict[str, float]:
        """Calculate various distance measures between style profiles."""
        
        distances = {}
        
        # Euclidean distance on style vectors
        if profile1.style_vector and profile2.style_vector:
            vec1 = np.array(profile1.style_vector)
            vec2 = np.array(profile2.style_vector)
            
            if len(vec1) == len(vec2):
                euclidean_dist = np.linalg.norm(vec1 - vec2)
                distances['euclidean'] = float(euclidean_dist)
                
                # Manhattan distance
                manhattan_dist = np.sum(np.abs(vec1 - vec2))
                distances['manhattan'] = float(manhattan_dist)
                
                # Cosine distance (1 - cosine similarity)
                cosine_sim = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
                distances['cosine'] = 1.0 - float(cosine_sim)
        
        # Chi-square distance for frequency distributions
        chi_square = self._calculate_chi_square_distance(
            profile1.ngram_profile.char_bigrams, 
            profile2.ngram_profile.char_bigrams
        )
        distances['chi_square'] = chi_square
        
        return distances
    
    def _calculate_chi_square_distance(self, freq1: Dict[str, float], freq2: Dict[str, float]) -> float:
        """Calculate chi-square distance between frequency distributions."""
        
        all_keys = set(freq1.keys()) | set(freq2.keys())
        
        if not all_keys:
            return 0.0
        
        chi_square = 0.0
        for key in all_keys:
            f1 = freq1.get(key, 0)
            f2 = freq2.get(key, 0)
            
            if f1 + f2 > 0:
                chi_square += ((f1 - f2) ** 2) / (f1 + f2)
        
        return chi_square / 2.0
    
    def _identify_comparison_features(self, profile1: StyleProfile, profile2: StyleProfile, 
                                    overall_sim: float) -> Tuple[List[str], List[str]]:
        """Identify similar and different features between profiles."""
        
        similar_features = []
        different_features = []
        
        # Compare lexical features
        lex1, lex2 = profile1.lexical_metrics, profile2.lexical_metrics
        
        ttr_diff = abs(lex1.type_token_ratio - lex2.type_token_ratio)
        if ttr_diff < 0.1:
            similar_features.append(f"Similar vocabulary richness (TTR: {lex1.type_token_ratio:.3f} vs {lex2.type_token_ratio:.3f})")
        elif ttr_diff > 0.3:
            different_features.append(f"Different vocabulary richness (TTR: {lex1.type_token_ratio:.3f} vs {lex2.type_token_ratio:.3f})")
        
        wl_diff = abs(lex1.avg_word_length - lex2.avg_word_length)
        if wl_diff < 0.5:
            similar_features.append(f"Similar word length (avg: {lex1.avg_word_length:.2f} vs {lex2.avg_word_length:.2f})")
        elif wl_diff > 1.0:
            different_features.append(f"Different word length (avg: {lex1.avg_word_length:.2f} vs {lex2.avg_word_length:.2f})")
        
        # Compare syntactic features
        syn1, syn2 = profile1.syntactic_metrics, profile2.syntactic_metrics
        
        sl_diff = abs(syn1.avg_sentence_length - syn2.avg_sentence_length)
        if sl_diff < 3.0:
            similar_features.append(f"Similar sentence length (avg: {syn1.avg_sentence_length:.1f} vs {syn2.avg_sentence_length:.1f})")
        elif sl_diff > 8.0:
            different_features.append(f"Different sentence length (avg: {syn1.avg_sentence_length:.1f} vs {syn2.avg_sentence_length:.1f})")
        
        pv_diff = abs(syn1.passive_voice_ratio - syn2.passive_voice_ratio)
        if pv_diff < 0.1:
            similar_features.append(f"Similar passive voice usage ({syn1.passive_voice_ratio:.3f} vs {syn2.passive_voice_ratio:.3f})")
        elif pv_diff > 0.2:
            different_features.append(f"Different passive voice usage ({syn1.passive_voice_ratio:.3f} vs {syn2.passive_voice_ratio:.3f})")
        
        # Compare punctuation features
        punc1, punc2 = profile1.punctuation_metrics, profile2.punctuation_metrics
        
        comma_diff = abs(punc1.comma_ratio - punc2.comma_ratio)
        if comma_diff < 0.005:
            similar_features.append(f"Similar comma usage ({punc1.comma_ratio:.4f} vs {punc2.comma_ratio:.4f})")
        elif comma_diff > 0.01:
            different_features.append(f"Different comma usage ({punc1.comma_ratio:.4f} vs {punc2.comma_ratio:.4f})")
        
        return similar_features, different_features
    
    def _identify_distinctive_patterns(self, profile1: StyleProfile, profile2: StyleProfile) -> List[str]:
        """Identify distinctive patterns between two profiles."""
        
        patterns = []
        
        # Character n-gram distinctiveness
        char_bigrams1 = set(profile1.ngram_profile.char_bigrams.keys())
        char_bigrams2 = set(profile2.ngram_profile.char_bigrams.keys())
        
        unique_to_1 = char_bigrams1 - char_bigrams2
        unique_to_2 = char_bigrams2 - char_bigrams1
        
        if len(unique_to_1) > 10:
            patterns.append(f"Profile 1 has {len(unique_to_1)} unique character patterns")
        if len(unique_to_2) > 10:
            patterns.append(f"Profile 2 has {len(unique_to_2)} unique character patterns")
        
        # Word usage distinctiveness
        words1 = set(profile1.ngram_profile.word_unigrams.keys())
        words2 = set(profile2.ngram_profile.word_unigrams.keys())
        
        unique_words_1 = words1 - words2
        unique_words_2 = words2 - words1
        
        if len(unique_words_1) > 20:
            patterns.append(f"Profile 1 has {len(unique_words_1)} unique vocabulary items")
        if len(unique_words_2) > 20:
            patterns.append(f"Profile 2 has {len(unique_words_2)} unique vocabulary items")
        
        # Stylistic feature distinctiveness
        features1 = set(profile1.distinctive_features)
        features2 = set(profile2.distinctive_features)
        
        common_features = features1 & features2
        if common_features:
            patterns.append(f"Shared distinctive features: {', '.join(common_features)}")
        
        unique_features_1 = features1 - features2
        unique_features_2 = features2 - features1
        
        if unique_features_1:
            patterns.append(f"Unique to Profile 1: {', '.join(unique_features_1)}")
        if unique_features_2:
            patterns.append(f"Unique to Profile 2: {', '.join(unique_features_2)}")
        
        return patterns
    
    def _calculate_comparison_confidence(self, profile1: StyleProfile, profile2: StyleProfile,
                                       overall_sim: float, distances: Dict[str, float]) -> float:
        """Calculate confidence in the style comparison."""
        
        confidence_factors = 0.0
        
        # Text length factor
        min_length = min(profile1.text_length, profile2.text_length)
        if min_length >= 500:
            confidence_factors += 0.3
        elif min_length >= 200:
            confidence_factors += 0.2
        elif min_length >= 100:
            confidence_factors += 0.1
        
        # Consistency across metrics
        similarities = [
            profile1.lexical_metrics.type_token_ratio == profile2.lexical_metrics.type_token_ratio,
            abs(profile1.syntactic_metrics.avg_sentence_length - profile2.syntactic_metrics.avg_sentence_length) < 5.0,
            abs(profile1.punctuation_metrics.comma_ratio - profile2.punctuation_metrics.comma_ratio) < 0.01
        ]
        
        consistency = sum(similarities) / len(similarities)
        confidence_factors += consistency * 0.3
        
        # Multiple distance measures agreement
        if 'euclidean' in distances and 'cosine' in distances:
            # If different distance measures agree, increase confidence
            euclidean_sim = 1.0 / (1.0 + distances['euclidean'])
            cosine_sim = 1.0 - distances['cosine']
            
            if abs(euclidean_sim - cosine_sim) < 0.2:
                confidence_factors += 0.2
        
        # N-gram overlap
        char_overlap = len(set(profile1.ngram_profile.char_bigrams.keys()) & 
                          set(profile2.ngram_profile.char_bigrams.keys()))
        if char_overlap > 50:
            confidence_factors += 0.1
        
        # Genre consistency
        if profile1.text_genre == profile2.text_genre:
            confidence_factors += 0.1
        
        return min(1.0, confidence_factors)
    
    def _perform_significance_tests(self, profile1: StyleProfile, profile2: StyleProfile) -> Dict[str, float]:
        """Perform statistical significance tests on stylometric differences."""
        
        tests = {}
        
        # Chi-square test for character frequency distributions
        char_freq1 = profile1.ngram_profile.char_unigrams
        char_freq2 = profile2.ngram_profile.char_unigrams
        
        chi_square_stat = self._calculate_chi_square_distance(char_freq1, char_freq2)
        tests['char_frequency_chi_square'] = chi_square_stat
        
        # T-test approximation for sentence length differences
        sl_diff = abs(profile1.syntactic_metrics.avg_sentence_length - 
                     profile2.syntactic_metrics.avg_sentence_length)
        sl_var = (profile1.syntactic_metrics.sentence_length_variance + 
                 profile2.syntactic_metrics.sentence_length_variance) / 2
        
        if sl_var > 0:
            t_stat = sl_diff / math.sqrt(sl_var)
            tests['sentence_length_t_test'] = t_stat
        
        # Kolmogorov-Smirnov approximation for word length distributions
        wld1 = profile1.lexical_metrics.word_length_distribution
        wld2 = profile2.lexical_metrics.word_length_distribution
        
        ks_stat = self._calculate_ks_statistic(wld1, wld2)
        tests['word_length_ks_test'] = ks_stat
        
        return tests
    
    def _calculate_ks_statistic(self, dist1: Dict[int, int], dist2: Dict[int, int]) -> float:
        """Calculate Kolmogorov-Smirnov statistic for two distributions."""
        
        if not dist1 or not dist2:
            return 1.0
        
        # Get all possible values
        all_values = sorted(set(dist1.keys()) | set(dist2.keys()))
        
        # Calculate cumulative distributions
        total1 = sum(dist1.values())
        total2 = sum(dist2.values())
        
        cum1 = 0.0
        cum2 = 0.0
        max_diff = 0.0
        
        for value in all_values:
            cum1 += dist1.get(value, 0) / total1
            cum2 += dist2.get(value, 0) / total2
            diff = abs(cum1 - cum2)
            max_diff = max(max_diff, diff)
        
        return max_diff
    
    def generate_style_report(self, profile: StyleProfile) -> str:
        """Generate comprehensive stylometric analysis report."""
        
        report = []
        report.append("=" * 80)
        report.append("STYLOMETRIC ANALYSIS REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Header
        report.append(f"Profile ID: {profile.profile_id}")
        report.append(f"Analysis Date: {profile.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Text Length: {profile.text_length} words")
        if profile.text_genre:
            report.append(f"Genre: {profile.text_genre}")
        report.append("")
        
        # Lexical Analysis
        lex = profile.lexical_metrics
        report.append("LEXICAL ANALYSIS:")
        report.append(f"Total Words: {lex.total_words}")
        report.append(f"Unique Words: {lex.unique_words}")
        report.append(f"Type-Token Ratio: {lex.type_token_ratio:.4f}")
        report.append(f"Guiraud Index: {lex.guiraud_index:.4f}")
        report.append(f"Herdan Index: {lex.herdan_index:.4f}")
        report.append(f"Average Word Length: {lex.avg_word_length:.2f}")
        report.append(f"Function Word Ratio: {lex.function_word_ratio:.4f}")
        report.append(f"Hapax Legomena: {lex.hapax_legomena}")
        report.append("")
        
        # Syntactic Analysis
        syn = profile.syntactic_metrics
        report.append("SYNTACTIC ANALYSIS:")
        report.append(f"Total Sentences: {syn.total_sentences}")
        report.append(f"Average Sentence Length: {syn.avg_sentence_length:.2f}")
        report.append(f"Sentence Length Variance: {syn.sentence_length_variance:.2f}")
        report.append(f"Passive Voice Ratio: {syn.passive_voice_ratio:.4f}")
        report.append(f"Modal Verb Ratio: {syn.modal_verb_ratio:.4f}")
        report.append(f"Clause Complexity Ratio: {syn.clause_complexity_ratio:.4f}")
        report.append("")
        
        # Punctuation Analysis
        punc = profile.punctuation_metrics
        report.append("PUNCTUATION ANALYSIS:")
        report.append(f"Comma Ratio: {punc.comma_ratio:.5f}")
        report.append(f"Period Ratio: {punc.period_ratio:.5f}")
        report.append(f"Exclamation Ratio: {punc.exclamation_ratio:.5f}")
        report.append(f"Question Ratio: {punc.question_ratio:.5f}")
        report.append(f"Semicolon Ratio: {punc.semicolon_ratio:.5f}")
        report.append("")
        
        # Distinctive Features
        if profile.distinctive_features:
            report.append("DISTINCTIVE STYLISTIC FEATURES:")
            for feature in profile.distinctive_features:
                report.append(f"- {feature}")
            report.append("")
        
        # Top Character Bigrams
        char_bigrams = sorted(profile.ngram_profile.char_bigrams.items(), 
                            key=lambda x: x[1], reverse=True)[:10]
        report.append("TOP CHARACTER BIGRAMS:")
        for bigram, freq in char_bigrams:
            report.append(f"'{bigram}': {freq:.4f}")
        report.append("")
        
        # Top Word Unigrams
        word_unigrams = sorted(profile.ngram_profile.word_unigrams.items(), 
                             key=lambda x: x[1], reverse=True)[:15]
        report.append("TOP WORDS:")
        for word, freq in word_unigrams:
            report.append(f"'{word}': {freq:.4f}")
        report.append("")
        
        report.append("=" * 80)
        report.append("END OF STYLOMETRIC REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def generate_comparison_report(self, comparison: StyleComparison) -> str:
        """Generate stylometric comparison report."""
        
        report = []
        report.append("=" * 80)
        report.append("STYLOMETRIC COMPARISON REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Header
        report.append(f"Profile 1 ID: {comparison.profile1_id}")
        report.append(f"Profile 2 ID: {comparison.profile2_id}")
        report.append(f"Analysis Date: {comparison.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Executive Summary
        report.append("EXECUTIVE SUMMARY:")
        report.append(f"Overall Similarity: {comparison.overall_similarity:.4f}")
        report.append(f"Confidence Level: {comparison.confidence_level:.4f}")
        report.append("")
        
        # Detailed Similarities
        report.append("DETAILED SIMILARITY ANALYSIS:")
        report.append(f"Lexical Similarity: {comparison.lexical_similarity:.4f}")
        report.append(f"Syntactic Similarity: {comparison.syntactic_similarity:.4f}")
        report.append(f"Punctuation Similarity: {comparison.punctuation_similarity:.4f}")
        report.append(f"N-gram Similarity: {comparison.ngram_similarity:.4f}")
        report.append("")
        
        # Distance Measures
        report.append("DISTANCE MEASURES:")
        for measure, distance in comparison.distance_measures.items():
            report.append(f"{measure.title()}: {distance:.4f}")
        report.append("")
        
        # Similar Features
        if comparison.similar_features:
            report.append("SIMILAR FEATURES:")
            for feature in comparison.similar_features:
                report.append(f"• {feature}")
            report.append("")
        
        # Different Features
        if comparison.different_features:
            report.append("DIFFERENT FEATURES:")
            for feature in comparison.different_features:
                report.append(f"• {feature}")
            report.append("")
        
        # Distinctive Patterns
        if comparison.distinctive_patterns:
            report.append("DISTINCTIVE PATTERNS:")
            for pattern in comparison.distinctive_patterns:
                report.append(f"• {pattern}")
            report.append("")
        
        # Statistical Tests
        if comparison.significance_tests:
            report.append("STATISTICAL SIGNIFICANCE TESTS:")
            for test, value in comparison.significance_tests.items():
                report.append(f"{test.replace('_', ' ').title()}: {value:.4f}")
            report.append("")
        
        # Forensic Interpretation
        report.append("FORENSIC INTERPRETATION:")
        if comparison.overall_similarity >= 0.8:
            report.append("Very high stylometric similarity suggests likely common authorship.")
        elif comparison.overall_similarity >= 0.6:
            report.append("High stylometric similarity provides strong evidence for common authorship.")
        elif comparison.overall_similarity >= 0.4:
            report.append("Moderate stylometric similarity suggests possible common authorship.")
        elif comparison.overall_similarity >= 0.2:
            report.append("Low stylometric similarity suggests different authorship.")
        else:
            report.append("Very low stylometric similarity strongly suggests different authorship.")
        
        report.append("")
        report.append("=" * 80)
        report.append("END OF COMPARISON REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get stylometry engine statistics."""
        
        if not self.profiles:
            return {
                'total_profiles': 0,
                'total_comparisons': 0,
                'average_text_length': 0,
                'genre_distribution': {},
                'similarity_distribution': {}
            }
        
        # Profile statistics
        text_lengths = [p.text_length for p in self.profiles.values()]
        genres = [p.text_genre for p in self.profiles.values() if p.text_genre]
        
        # Comparison statistics
        similarities = [c.overall_similarity for c in self.comparisons]
        
        return {
            'total_profiles': len(self.profiles),
            'total_comparisons': len(self.comparisons),
            'average_text_length': sum(text_lengths) / len(text_lengths),
            'min_text_length': min(text_lengths) if text_lengths else 0,
            'max_text_length': max(text_lengths) if text_lengths else 0,
            'genre_distribution': dict(Counter(genres)),
            'average_similarity': sum(similarities) / len(similarities) if similarities else 0,
            'similarity_distribution': {
                'very_high': sum(1 for s in similarities if s >= 0.8),
                'high': sum(1 for s in similarities if 0.6 <= s < 0.8),
                'moderate': sum(1 for s in similarities if 0.4 <= s < 0.6),
                'low': sum(1 for s in similarities if 0.2 <= s < 0.4),
                'very_low': sum(1 for s in similarities if s < 0.2)
            }
        }


# Example usage and testing
if __name__ == "__main__":
    print("=== STYLOMETRY ENGINE DEMO ===\n")
    
    engine = StylemetryEngine()
    
    # Test text 1 - Academic style
    academic_text = """
    The empirical evidence suggests that computational linguistic analysis
    provides significant advantages in forensic text examination. Previous
    research has demonstrated that stylometric features, particularly
    character n-gram distributions and syntactic complexity measures,
    exhibit remarkable consistency within individual authors while
    showing substantial variation between different writers. Furthermore,
    the application of statistical distance measures enables quantitative
    assessment of authorship attribution confidence levels.
    """
    
    # Test text 2 - Informal style
    informal_text = """
    I think computers can really help with figuring out who wrote what.
    There's been lots of studies showing that people write in their own
    unique ways. Like, some folks use lots of big words and long sentences,
    while others keep it simple. When you look at all these patterns together,
    you can often tell if the same person wrote different things. It's pretty
    cool how technology can help solve crimes and stuff like that.
    """
    
    # Analyze both texts
    print("=== ANALYZING ACADEMIC TEXT ===")
    profile1 = engine.analyze_style(academic_text, "ACADEMIC_001", "academic")
    print(f"TTR: {profile1.lexical_metrics.type_token_ratio:.4f}")
    print(f"Avg Word Length: {profile1.lexical_metrics.avg_word_length:.2f}")
    print(f"Avg Sentence Length: {profile1.syntactic_metrics.avg_sentence_length:.2f}")
    print()
    
    print("=== ANALYZING INFORMAL TEXT ===")
    profile2 = engine.analyze_style(informal_text, "INFORMAL_001", "informal")
    print(f"TTR: {profile2.lexical_metrics.type_token_ratio:.4f}")
    print(f"Avg Word Length: {profile2.lexical_metrics.avg_word_length:.2f}")
    print(f"Avg Sentence Length: {profile2.syntactic_metrics.avg_sentence_length:.2f}")
    print()
    
    # Compare styles
    print("=== STYLE COMPARISON ===")
    comparison = engine.compare_styles("ACADEMIC_001", "INFORMAL_001")
    print(f"Overall Similarity: {comparison.overall_similarity:.4f}")
    print(f"Lexical Similarity: {comparison.lexical_similarity:.4f}")
    print(f"Syntactic Similarity: {comparison.syntactic_similarity:.4f}")
    print(f"Confidence: {comparison.confidence_level:.4f}")
    print()
    
    # Generate reports
    print("=== ACADEMIC STYLE PROFILE (EXCERPT) ===")
    report1 = engine.generate_style_report(profile1)
    print(report1[:500] + "...")
    print()
    
    print("=== COMPARISON REPORT (EXCERPT) ===")
    comp_report = engine.generate_comparison_report(comparison)
    print(comp_report[:500] + "...")
    print()
    
    # Statistics
    print("=== ENGINE STATISTICS ===")
    stats = engine.get_statistics()
    print(f"Total Profiles: {stats['total_profiles']}")
    print(f"Total Comparisons: {stats['total_comparisons']}")
    print(f"Average Text Length: {stats['average_text_length']:.1f}")
    print(f"Average Similarity: {stats['average_similarity']:.4f}")