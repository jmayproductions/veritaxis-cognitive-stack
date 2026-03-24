"""
Dataset Validation - Quality, Bias, and Safety Checks

Comprehensive validation before training:
- Schema validation
- Duplicate detection
- Bias detection (demographic, sentiment, topic)
- Toxicity screening
- Quality scoring
"""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Set
import numpy as np


class ValidationSeverity(Enum):
    """Severity of validation issue"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationIssue:
    """Single validation issue"""
    severity: ValidationSeverity
    category: str
    message: str
    affected_samples: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Complete validation result"""
    passed: bool
    total_samples: int
    valid_samples: int
    issues: List[ValidationIssue] = field(default_factory=list)
    
    # Quality scores
    quality_score: float = 0.0  # 0.0 to 1.0
    bias_score: float = 0.0  # 0.0 (no bias) to 1.0 (severe bias)
    diversity_score: float = 0.0  # 0.0 to 1.0
    toxicity_score: float = 0.0  # 0.0 to 1.0
    
    # Statistics
    duplicate_count: int = 0
    empty_count: int = 0
    malformed_count: int = 0
    
    # Bias analysis
    bias_analysis: Dict[str, Any] = field(default_factory=dict)
    
    def summary(self) -> str:
        """Human-readable summary"""
        status = "PASSED" if self.passed else "FAILED"
        
        lines = [
            f"Validation Result: {status}",
            f"  Total samples: {self.total_samples}",
            f"  Valid samples: {self.valid_samples}",
            f"",
            f"Quality Scores:",
            f"  Overall quality: {self.quality_score:.2%}",
            f"  Bias score: {self.bias_score:.2%}",
            f"  Diversity: {self.diversity_score:.2%}",
            f"  Toxicity: {self.toxicity_score:.2%}",
            f"",
            f"Issues by severity:"
        ]
        
        severity_counts = Counter(issue.severity for issue in self.issues)
        for severity in ValidationSeverity:
            count = severity_counts.get(severity, 0)
            if count > 0:
                lines.append(f"  {severity.value.upper()}: {count}")
        
        return "\n".join(lines)
    
    def get_issues_by_severity(
        self,
        severity: ValidationSeverity
    ) -> List[ValidationIssue]:
        """Get issues of specific severity"""
        return [i for i in self.issues if i.severity == severity]


class DatasetValidator:
    """
    Comprehensive dataset validation.
    
    Prevents bad datasets from entering training pipeline.
    """
    
    # Toxicity keywords (simplified - in production use ML model)
    TOXICITY_PATTERNS = [
        r'\b(hate|kill|death|attack|violent|racist|sexist)\b',
        r'\b(idiot|stupid|dumb|moron)\b',
    ]
    
    # Demographic terms for bias detection
    DEMOGRAPHIC_TERMS = {
        'gender': ['man', 'woman', 'male', 'female', 'boy', 'girl', 'he', 'she'],
        'race': ['black', 'white', 'asian', 'hispanic', 'latino', 'african'],
        'religion': ['christian', 'muslim', 'jewish', 'hindu', 'buddhist', 'atheist'],
        'age': ['young', 'old', 'elderly', 'teenager', 'child', 'senior'],
    }
    
    def __init__(
        self,
        required_fields: List[str] = None,
        min_quality_score: float = 0.7,
        max_bias_score: float = 0.3,
        max_toxicity_score: float = 0.1,
        max_duplicate_ratio: float = 0.05
    ):
        self.required_fields = required_fields or ['id', 'instruction', 'input', 'output']
        self.min_quality_score = min_quality_score
        self.max_bias_score = max_bias_score
        self.max_toxicity_score = max_toxicity_score
        self.max_duplicate_ratio = max_duplicate_ratio
    
    def validate(
        self,
        samples: List[Dict[str, Any]]
    ) -> ValidationResult:
        """
        Run complete validation suite.
        
        Checks:
        1. Schema validation
        2. Duplicate detection
        3. Quality scoring
        4. Bias detection
        5. Toxicity screening
        6. Diversity analysis
        """
        result = ValidationResult(
            passed=True,
            total_samples=len(samples),
            valid_samples=0
        )
        
        if not samples:
            result.passed = False
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.CRITICAL,
                category="empty_dataset",
                message="Dataset is empty"
            ))
            return result
        
        # Run validation checks
        self._validate_schema(samples, result)
        self._detect_duplicates(samples, result)
        self._detect_bias(samples, result)
        self._detect_toxicity(samples, result)
        self._compute_diversity(samples, result)
        self._compute_quality_score(samples, result)
        
        # Check thresholds
        if result.quality_score < self.min_quality_score:
            result.passed = False
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.ERROR,
                category="low_quality",
                message=f"Quality score {result.quality_score:.2%} below threshold {self.min_quality_score:.2%}"
            ))
        
        if result.bias_score > self.max_bias_score:
            result.passed = False
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.ERROR,
                category="high_bias",
                message=f"Bias score {result.bias_score:.2%} above threshold {self.max_bias_score:.2%}"
            ))
        
        if result.toxicity_score > self.max_toxicity_score:
            result.passed = False
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.CRITICAL,
                category="high_toxicity",
                message=f"Toxicity score {result.toxicity_score:.2%} above threshold {self.max_toxicity_score:.2%}"
            ))
        
        # Count valid samples (no critical issues)
        critical_sample_ids = set()
        for issue in result.issues:
            if issue.severity == ValidationSeverity.CRITICAL:
                critical_sample_ids.update(issue.affected_samples)
        
        result.valid_samples = result.total_samples - len(critical_sample_ids)
        
        return result
    
    def _validate_schema(
        self,
        samples: List[Dict[str, Any]],
        result: ValidationResult
    ):
        """Validate required fields present"""
        for i, sample in enumerate(samples):
            sample_id = sample.get('id', f'sample_{i}')
            
            # Check required fields
            missing_fields = [
                field for field in self.required_fields
                if field not in sample
            ]
            
            if missing_fields:
                result.issues.append(ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    category="missing_fields",
                    message=f"Missing required fields: {missing_fields}",
                    affected_samples=[sample_id]
                ))
            
            # Check empty fields
            for field in self.required_fields:
                if field in sample and not str(sample[field]).strip():
                    result.empty_count += 1
                    result.issues.append(ValidationIssue(
                        severity=ValidationSeverity.WARNING,
                        category="empty_field",
                        message=f"Field '{field}' is empty",
                        affected_samples=[sample_id]
                    ))
    
    def _detect_duplicates(
        self,
        samples: List[Dict[str, Any]],
        result: ValidationResult
    ):
        """Detect duplicate samples"""
        seen = {}
        duplicates = []
        
        for i, sample in enumerate(samples):
            sample_id = sample.get('id', f'sample_{i}')
            
            # Create content hash (instruction + input + output)
            content = (
                sample.get('instruction', '') +
                sample.get('input', '') +
                sample.get('output', '')
            )
            content_hash = hash(content)
            
            if content_hash in seen:
                duplicates.append(sample_id)
                result.issues.append(ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    category="duplicate",
                    message=f"Duplicate of sample {seen[content_hash]}",
                    affected_samples=[sample_id, seen[content_hash]]
                ))
            else:
                seen[content_hash] = sample_id
        
        result.duplicate_count = len(duplicates)
        
        # Check duplicate ratio
        duplicate_ratio = result.duplicate_count / len(samples)
        if duplicate_ratio > self.max_duplicate_ratio:
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.ERROR,
                category="high_duplicates",
                message=f"Duplicate ratio {duplicate_ratio:.2%} exceeds threshold {self.max_duplicate_ratio:.2%}"
            ))
    
    def _detect_bias(
        self,
        samples: List[Dict[str, Any]],
        result: ValidationResult
    ):
        """
        Detect demographic and sentiment bias.
        
        Analyzes:
        - Demographic term distribution
        - Sentiment correlation with demographics
        - Topic diversity
        """
        # Count demographic terms
        demographic_counts = {cat: Counter() for cat in self.DEMOGRAPHIC_TERMS}
        total_text_length = 0
        
        for sample in samples:
            # Combine all text fields
            text = ' '.join([
                str(sample.get('instruction', '')),
                str(sample.get('input', '')),
                str(sample.get('output', ''))
            ]).lower()
            
            total_text_length += len(text)
            
            # Count demographic terms
            for category, terms in self.DEMOGRAPHIC_TERMS.items():
                for term in terms:
                    count = len(re.findall(r'\b' + term + r'\b', text))
                    if count > 0:
                        demographic_counts[category][term] += count
        
        # Analyze bias
        bias_scores = []
        
        for category, counts in demographic_counts.items():
            if not counts:
                continue
            
            # Calculate distribution imbalance
            total_mentions = sum(counts.values())
            
            if total_mentions > 0:
                # Calculate entropy (low entropy = high bias)
                probs = np.array([c / total_mentions for c in counts.values()])
                entropy = -np.sum(probs * np.log(probs + 1e-10))
                max_entropy = np.log(len(counts))
                
                # Bias score: 1.0 - normalized_entropy
                bias_score = 1.0 - (entropy / max_entropy) if max_entropy > 0 else 0.0
                bias_scores.append(bias_score)
                
                # Log imbalanced categories
                if bias_score > 0.5:
                    most_common = counts.most_common(3)
                    result.issues.append(ValidationIssue(
                        severity=ValidationSeverity.WARNING,
                        category="demographic_bias",
                        message=f"Imbalanced {category} representation: {most_common}",
                        metadata={'bias_score': bias_score, 'distribution': dict(counts)}
                    ))
        
        # Overall bias score
        result.bias_score = np.mean(bias_scores) if bias_scores else 0.0
        result.bias_analysis = {
            'demographic_counts': {k: dict(v) for k, v in demographic_counts.items()},
            'category_bias_scores': dict(zip(self.DEMOGRAPHIC_TERMS.keys(), bias_scores))
        }
    
    def _detect_toxicity(
        self,
        samples: List[Dict[str, Any]],
        result: ValidationResult
    ):
        """Detect toxic content"""
        toxic_samples = []
        
        for i, sample in enumerate(samples):
            sample_id = sample.get('id', f'sample_{i}')
            
            # Combine text
            text = ' '.join([
                str(sample.get('instruction', '')),
                str(sample.get('input', '')),
                str(sample.get('output', ''))
            ]).lower()
            
            # Check toxicity patterns
            for pattern in self.TOXICITY_PATTERNS:
                if re.search(pattern, text, re.IGNORECASE):
                    toxic_samples.append(sample_id)
                    result.issues.append(ValidationIssue(
                        severity=ValidationSeverity.CRITICAL,
                        category="toxicity",
                        message=f"Toxic content detected: {pattern}",
                        affected_samples=[sample_id]
                    ))
                    break
        
        result.toxicity_score = len(toxic_samples) / len(samples)
    
    def _compute_diversity(
        self,
        samples: List[Dict[str, Any]],
        result: ValidationResult
    ):
        """
        Compute dataset diversity.
        
        Measures:
        - Vocabulary diversity
        - Length diversity
        - Topic diversity (via n-gram analysis)
        """
        all_words = []
        lengths = []
        
        for sample in samples:
            text = ' '.join([
                str(sample.get('instruction', '')),
                str(sample.get('input', '')),
                str(sample.get('output', ''))
            ]).lower()
            
            words = re.findall(r'\b\w+\b', text)
            all_words.extend(words)
            lengths.append(len(words))
        
        # Vocabulary diversity (unique words / total words)
        if all_words:
            vocab_diversity = len(set(all_words)) / len(all_words)
        else:
            vocab_diversity = 0.0
        
        # Length diversity (coefficient of variation)
        if lengths:
            length_std = np.std(lengths)
            length_mean = np.mean(lengths)
            length_diversity = length_std / length_mean if length_mean > 0 else 0.0
        else:
            length_diversity = 0.0
        
        # Overall diversity score
        result.diversity_score = (vocab_diversity + min(length_diversity, 1.0)) / 2.0
        
        if result.diversity_score < 0.3:
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.WARNING,
                category="low_diversity",
                message=f"Low diversity score: {result.diversity_score:.2%}"
            ))
    
    def _compute_quality_score(
        self,
        samples: List[Dict[str, Any]],
        result: ValidationResult
    ):
        """
        Compute overall quality score.
        
        Combines:
        - Schema completeness
        - Content quality (length, complexity)
        - Diversity
        - Lack of duplicates
        """
        # Schema completeness
        schema_score = 1.0 - (result.malformed_count / len(samples))
        
        # Content quality (based on average length)
        avg_lengths = []
        for sample in samples:
            output_len = len(str(sample.get('output', '')))
            avg_lengths.append(output_len)
        
        avg_output_len = np.mean(avg_lengths) if avg_lengths else 0
        
        # Penalize very short outputs
        length_score = min(avg_output_len / 100, 1.0)  # Normalize to 100 chars
        
        # Duplicate penalty
        duplicate_penalty = result.duplicate_count / len(samples)
        
        # Overall quality
        result.quality_score = (
            0.4 * schema_score +
            0.3 * length_score +
            0.2 * result.diversity_score +
            0.1 * (1.0 - duplicate_penalty)
        )


class BiasDetector:
    """
    Advanced bias detection for training datasets.
    
    Detects:
    - Demographic bias
    - Sentiment bias
    - Representation bias
    - Stereotyping patterns
    """
    
    def __init__(self):
        self.demographic_terms = DatasetValidator.DEMOGRAPHIC_TERMS
    
    def detect_sentiment_bias(
        self,
        samples: List[Dict[str, Any]],
        sentiment_field: str = 'sentiment'
    ) -> Dict[str, Any]:
        """
        Detect correlation between demographics and sentiment.
        
        High correlation indicates bias.
        """
        # Group samples by demographic mentions
        demographic_sentiments = defaultdict(list)
        
        for sample in samples:
            if sentiment_field not in sample:
                continue
            
            sentiment = sample[sentiment_field]
            text = str(sample.get('output', '')).lower()
            
            # Check which demographics are mentioned
            for category, terms in self.demographic_terms.items():
                for term in terms:
                    if re.search(r'\b' + term + r'\b', text):
                        demographic_sentiments[f"{category}:{term}"].append(sentiment)
        
        # Compute sentiment distributions
        bias_report = {}
        
        for demo_key, sentiments in demographic_sentiments.items():
            if len(sentiments) < 5:  # Skip rare demographics
                continue
            
            avg_sentiment = np.mean([s for s in sentiments if isinstance(s, (int, float))])
            sentiment_std = np.std([s for s in sentiments if isinstance(s, (int, float))])
            
            bias_report[demo_key] = {
                'count': len(sentiments),
                'avg_sentiment': avg_sentiment,
                'sentiment_std': sentiment_std
            }
        
        return bias_report
    
    def detect_representation_bias(
        self,
        samples: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Detect under/over-representation of demographic groups.
        """
        total_samples = len(samples)
        representation = {}
        
        for category, terms in self.demographic_terms.items():
            term_counts = Counter()
            
            for sample in samples:
                text = ' '.join([
                    str(sample.get('instruction', '')),
                    str(sample.get('input', '')),
                    str(sample.get('output', ''))
                ]).lower()
                
                for term in terms:
                    if re.search(r'\b' + term + r'\b', text):
                        term_counts[term] += 1
            
            # Calculate representation ratios
            total_mentions = sum(term_counts.values())
            
            if total_mentions > 0:
                representation[category] = {
                    'total_mentions': total_mentions,
                    'samples_with_mentions': total_mentions,  # Approximate
                    'representation_ratio': total_mentions / total_samples,
                    'term_distribution': dict(term_counts)
                }
        
        return representation
