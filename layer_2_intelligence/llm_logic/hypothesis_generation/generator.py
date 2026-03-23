"""
Hypothesis Generator
====================

Generates hypotheses from observations, patterns, and anomalies.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import re


class GenerationStrategy(Enum):
    """Hypothesis generation strategies"""
    INDUCTIVE = "inductive"  # From specific observations to general
    DEDUCTIVE = "deductive"  # From general principles to specific
    ABDUCTIVE = "abductive"  # Best explanation for observations
    ANALOGICAL = "analogical"  # From similar cases
    EXPLORATORY = "exploratory"  # Systematic exploration


@dataclass
class HypothesisTemplate:
    """Template for generating hypotheses"""
    template_id: str
    name: str
    pattern: str  # Template pattern with placeholders
    domain: str
    strategy: GenerationStrategy
    variables: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)


class ObservationAnalyzer:
    """
    Analyzes observations to identify patterns
    that can lead to hypotheses
    """
    
    def __init__(self):
        self.observations: List[Dict[str, Any]] = []
    
    def add_observation(
        self,
        observation: str,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Add an observation"""
        self.observations.append({
            'observation': observation,
            'context': context or {},
            'metadata': metadata or {},
            'timestamp': None  # Would use datetime.now()
        })
    
    def identify_patterns(self) -> List[Dict[str, Any]]:
        """Identify patterns in observations"""
        patterns = []
        
        # Simple frequency analysis
        observation_texts = [obs['observation'] for obs in self.observations]
        
        # Count word frequencies
        word_freq = {}
        for text in observation_texts:
            words = text.lower().split()
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Identify frequent terms (potential patterns)
        frequent_terms = {
            word: count for word, count in word_freq.items()
            if count >= 2 and len(word) > 3  # Simple filtering
        }
        
        if frequent_terms:
            patterns.append({
                'type': 'frequent_terms',
                'terms': frequent_terms,
                'observation_count': len(self.observations)
            })
        
        # Look for correlation patterns
        if len(self.observations) >= 3:
            patterns.append({
                'type': 'temporal_sequence',
                'count': len(self.observations),
                'description': 'Multiple observations suggest a pattern'
            })
        
        return patterns
    
    def extract_variables(self, observation: str) -> List[str]:
        """Extract potential variables from observation"""
        # Simple extraction: look for numbers, capitalized terms
        variables = []
        
        # Extract numbers
        numbers = re.findall(r'\d+\.?\d*', observation)
        if numbers:
            variables.extend([f"numeric_value_{i}" for i in range(len(numbers))])
        
        # Extract capitalized terms (potential entities)
        capitalized = re.findall(r'\b[A-Z][a-z]+\b', observation)
        if capitalized:
            variables.extend([f"entity_{term.lower()}" for term in set(capitalized)])
        
        return variables


class PatternRecognizer:
    """
    Recognizes patterns that suggest hypotheses
    """
    
    def __init__(self):
        self.known_patterns: List[Dict[str, Any]] = []
    
    def register_pattern(
        self,
        pattern_name: str,
        pattern_type: str,
        description: str,
        detection_rule: Optional[callable] = None
    ):
        """Register a known pattern"""
        self.known_patterns.append({
            'name': pattern_name,
            'type': pattern_type,
            'description': description,
            'detection_rule': detection_rule
        })
    
    def recognize(self, data: List[Any]) -> List[Dict[str, Any]]:
        """Recognize patterns in data"""
        recognized = []
        
        for pattern in self.known_patterns:
            if pattern['detection_rule']:
                try:
                    if pattern['detection_rule'](data):
                        recognized.append({
                            'pattern_name': pattern['name'],
                            'pattern_type': pattern['type'],
                            'description': pattern['description'],
                            'confidence': 0.8  # Placeholder
                        })
                except Exception:
                    pass  # Detection failed
        
        return recognized


class AnomalyHypothesizer:
    """
    Generates hypotheses to explain anomalies
    """
    
    def __init__(self):
        self.anomaly_types = {
            'outlier': 'Value significantly different from expected range',
            'spike': 'Sudden increase in frequency or magnitude',
            'drop': 'Sudden decrease in frequency or magnitude',
            'pattern_break': 'Deviation from established pattern',
            'unexpected_correlation': 'Correlation where none was expected'
        }
    
    def hypothesize_anomaly_cause(
        self,
        anomaly_type: str,
        anomaly_description: str,
        context: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Generate hypotheses to explain an anomaly
        
        Returns list of hypothesis statements
        """
        hypotheses = []
        
        context = context or {}
        
        if anomaly_type == 'outlier':
            hypotheses.extend([
                f"The outlier in {anomaly_description} may be due to a measurement error",
                f"The outlier in {anomaly_description} could indicate a rare but valid event",
                f"The outlier in {anomaly_description} might be caused by external intervention"
            ])
        
        elif anomaly_type == 'spike':
            hypotheses.extend([
                f"The spike in {anomaly_description} may be due to increased load or demand",
                f"The spike in {anomaly_description} could indicate a system malfunction",
                f"The spike in {anomaly_description} might be caused by a coordinated attack"
            ])
        
        elif anomaly_type == 'drop':
            hypotheses.extend([
                f"The drop in {anomaly_description} may indicate a system failure",
                f"The drop in {anomaly_description} could be due to throttling or rate limiting",
                f"The drop in {anomaly_description} might reflect decreased legitimate usage"
            ])
        
        elif anomaly_type == 'pattern_break':
            hypotheses.extend([
                f"The pattern break in {anomaly_description} may signal a change in underlying process",
                f"The pattern break in {anomaly_description} could indicate adaptation or learning",
                f"The pattern break in {anomaly_description} might be temporary variation"
            ])
        
        else:
            hypotheses.append(f"The anomaly in {anomaly_description} requires further investigation")
        
        return hypotheses


class HypothesisGenerator:
    """
    Main hypothesis generation engine
    
    Generates hypotheses using multiple strategies
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        self.templates: Dict[str, HypothesisTemplate] = {}
        self.observation_analyzer = ObservationAnalyzer()
        self.pattern_recognizer = PatternRecognizer()
        self.anomaly_hypothesizer = AnomalyHypothesizer()
        
        # Load default templates
        self._load_default_templates()
    
    def _load_default_templates(self):
        """Load default hypothesis templates"""
        
        # Causal template
        self.add_template(HypothesisTemplate(
            template_id="TMPL-CAUSAL-001",
            name="Simple Causation",
            pattern="{cause} causes {effect}",
            domain="general",
            strategy=GenerationStrategy.ABDUCTIVE,
            variables=["cause", "effect"],
            examples=[
                "Increased traffic causes higher latency",
                "Model temperature setting causes output randomness"
            ]
        ))
        
        # Correlation template
        self.add_template(HypothesisTemplate(
            template_id="TMPL-CORR-001",
            name="Correlation",
            pattern="{variable_a} is correlated with {variable_b}",
            domain="general",
            strategy=GenerationStrategy.INDUCTIVE,
            variables=["variable_a", "variable_b"],
            examples=[
                "Error rate is correlated with request volume",
                "User satisfaction is correlated with response time"
            ]
        ))
        
        # Threshold template
        self.add_template(HypothesisTemplate(
            template_id="TMPL-THRESH-001",
            name="Threshold Effect",
            pattern="When {variable} exceeds {threshold}, {outcome} occurs",
            domain="general",
            strategy=GenerationStrategy.DEDUCTIVE,
            variables=["variable", "threshold", "outcome"],
            examples=[
                "When latency exceeds 1000ms, users abandon requests",
                "When temperature exceeds 0.9, model produces gibberish"
            ]
        ))
    
    def add_template(self, template: HypothesisTemplate):
        """Add hypothesis template"""
        self.templates[template.template_id] = template
    
    def generate_from_observations(
        self,
        observations: List[str],
        domain: str = "general",
        max_hypotheses: int = 5
    ) -> List[str]:
        """
        Generate hypotheses from observations
        
        Returns list of hypothesis statements
        """
        hypotheses = []
        
        # Add observations to analyzer
        for obs in observations:
            self.observation_analyzer.add_observation(obs)
        
        # Identify patterns
        patterns = self.observation_analyzer.identify_patterns()
        
        # Generate hypotheses from patterns
        for pattern in patterns:
            if pattern['type'] == 'frequent_terms':
                terms = list(pattern['terms'].keys())[:3]
                if len(terms) >= 2:
                    hypotheses.append(
                        f"There is a relationship between {terms[0]} and {terms[1]}"
                    )
            
            elif pattern['type'] == 'temporal_sequence':
                hypotheses.append(
                    f"The observed sequence of {pattern['count']} events follows a systematic pattern"
                )
        
        # Limit to max hypotheses
        return hypotheses[:max_hypotheses]
    
    def generate_from_template(
        self,
        template_id: str,
        variables: Dict[str, str]
    ) -> str:
        """Generate hypothesis from template"""
        if template_id not in self.templates:
            raise ValueError(f"Template {template_id} not found")
        
        template = self.templates[template_id]
        hypothesis = template.pattern
        
        # Replace variables
        for var_name, var_value in variables.items():
            hypothesis = hypothesis.replace(f"{{{var_name}}}", var_value)
        
        return hypothesis
    
    def generate_from_anomaly(
        self,
        anomaly_type: str,
        anomaly_description: str,
        context: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """Generate hypotheses to explain an anomaly"""
        return self.anomaly_hypothesizer.hypothesize_anomaly_cause(
            anomaly_type,
            anomaly_description,
            context
        )
    
    def generate_alternatives(
        self,
        base_hypothesis: str,
        num_alternatives: int = 3
    ) -> List[str]:
        """
        Generate alternative hypotheses
        
        Creates competing explanations
        """
        alternatives = []
        
        # Generate negation
        if "causes" in base_hypothesis.lower():
            negation = base_hypothesis.replace("causes", "does not cause")
            alternatives.append(negation)
        
        # Generate reverse causation
        if " causes " in base_hypothesis:
            parts = base_hypothesis.split(" causes ")
            if len(parts) == 2:
                reverse = f"{parts[1]} causes {parts[0]}"
                alternatives.append(reverse)
        
        # Generate confounding variable hypothesis
        alternatives.append(
            f"A confounding variable explains the relationship observed in: {base_hypothesis}"
        )
        
        return alternatives[:num_alternatives]
    
    def rank_hypotheses(
        self,
        hypotheses: List[str],
        criteria: Optional[Dict[str, float]] = None
    ) -> List[tuple]:
        """
        Rank hypotheses by quality criteria
        
        Returns list of (hypothesis, score) tuples
        """
        criteria = criteria or {
            'testability': 1.0,
            'simplicity': 0.8,
            'scope': 0.6
        }
        
        scored = []
        
        for hypothesis in hypotheses:
            score = 0.0
            
            # Testability: contains measurable terms
            if any(word in hypothesis.lower() for word in ['exceeds', 'increases', 'decreases', 'correlates']):
                score += criteria.get('testability', 0)
            
            # Simplicity: shorter is simpler
            if len(hypothesis.split()) < 15:
                score += criteria.get('simplicity', 0)
            
            # Scope: specific is better
            if any(char.isdigit() for char in hypothesis):
                score += criteria.get('scope', 0)
            
            scored.append((hypothesis, score))
        
        # Sort by score descending
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return scored
