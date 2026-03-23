"""
Performance Analyzer

Analyzes LLM performance to identify weaknesses and strengths.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import json
import logging
from collections import defaultdict


@dataclass
class WeaknessReport:
    """Report of identified weaknesses"""
    weakness_type: str  # WeaknessType value
    severity: str  # low, medium, high, critical
    frequency: int  # How often it occurs
    examples: List[Dict] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    confidence: float = 0.0  # 0.0 to 1.0


@dataclass
class StrengthReport:
    """Report of identified strengths"""
    strength_type: str
    consistency: float  # 0.0 to 1.0
    examples: List[Dict] = field(default_factory=list)
    leverage_opportunities: List[str] = field(default_factory=list)


@dataclass
class PerformanceProfile:
    """Complete performance profile"""
    profile_id: str
    created_at: datetime
    
    # Overall metrics
    overall_score: float  # 0.0 to 1.0
    metrics: Dict[str, float]
    
    # Weaknesses and strengths
    weaknesses: List[WeaknessReport]
    strengths: List[StrengthReport]
    
    # Analysis
    bottlenecks: List[str]
    opportunities: List[str]
    
    # Recommendations
    priority_improvements: List[str]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'profile_id': self.profile_id,
            'created_at': self.created_at.isoformat(),
            'overall_score': self.overall_score,
            'metrics': self.metrics,
            'weaknesses': [
                {
                    'type': w.weakness_type,
                    'severity': w.severity,
                    'frequency': w.frequency,
                    'recommendations': w.recommendations,
                    'confidence': w.confidence,
                }
                for w in self.weaknesses
            ],
            'strengths': [
                {
                    'type': s.strength_type,
                    'consistency': s.consistency,
                    'leverage_opportunities': s.leverage_opportunities,
                }
                for s in self.strengths
            ],
            'bottlenecks': self.bottlenecks,
            'opportunities': self.opportunities,
            'priority_improvements': self.priority_improvements,
        }


class PerformanceAnalyzer:
    """
    Analyzes LLM performance to identify weaknesses and strengths.
    
    Features:
    - Multi-dimensional performance metrics
    - Automatic weakness detection
    - Strength identification
    - Bottleneck analysis
    - Improvement recommendations
    """
    
    def __init__(
        self,
        storage_path: str = "./performance_analysis",
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(__name__)
    
    def analyze(
        self,
        test_data: List[Dict],
        ground_truth: Optional[List[Dict]] = None,
    ) -> PerformanceProfile:
        """
        Analyze performance on test data.
        
        Args:
            test_data: Test examples with inputs and outputs
            ground_truth: Optional ground truth for comparison
            
        Returns:
            profile: Complete performance profile
        """
        from uuid import uuid4
        
        # Calculate metrics
        metrics = self._calculate_metrics(test_data, ground_truth)
        
        # Identify weaknesses
        weaknesses = self._identify_weaknesses(test_data, metrics)
        
        # Identify strengths
        strengths = self._identify_strengths(test_data, metrics)
        
        # Find bottlenecks
        bottlenecks = self._find_bottlenecks(weaknesses)
        
        # Generate opportunities
        opportunities = self._generate_opportunities(strengths, weaknesses)
        
        # Priority improvements
        priority = self._prioritize_improvements(weaknesses)
        
        # Overall score
        overall = sum(metrics.values()) / len(metrics) if metrics else 0.0
        
        profile = PerformanceProfile(
            profile_id=str(uuid4()),
            created_at=datetime.now(),
            overall_score=overall,
            metrics=metrics,
            weaknesses=weaknesses,
            strengths=strengths,
            bottlenecks=bottlenecks,
            opportunities=opportunities,
            priority_improvements=priority,
        )
        
        # Save profile
        self._save_profile(profile)
        
        self.logger.info(
            f"Performance analysis complete: "
            f"score={overall:.2f}, weaknesses={len(weaknesses)}, strengths={len(strengths)}"
        )
        
        return profile
    
    def _calculate_metrics(
        self,
        test_data: List[Dict],
        ground_truth: Optional[List[Dict]]
    ) -> Dict[str, float]:
        """Calculate performance metrics"""
        metrics = {}
        
        # Accuracy (if ground truth available)
        if ground_truth and len(ground_truth) == len(test_data):
            correct = sum(
                1 for i, item in enumerate(test_data)
                if self._compare_outputs(item.get('output'), ground_truth[i].get('expected'))
            )
            metrics['accuracy'] = correct / len(test_data)
        
        # Coherence (heuristic)
        coherence_scores = [
            self._assess_coherence(item.get('output', ''))
            for item in test_data
        ]
        metrics['coherence'] = sum(coherence_scores) / len(coherence_scores) if coherence_scores else 0.0
        
        # Relevance (heuristic)
        relevance_scores = [
            self._assess_relevance(item.get('input', ''), item.get('output', ''))
            for item in test_data
        ]
        metrics['relevance'] = sum(relevance_scores) / len(relevance_scores) if relevance_scores else 0.0
        
        # Conciseness
        avg_length = sum(len(item.get('output', '').split()) for item in test_data) / len(test_data)
        metrics['conciseness'] = min(1.0, 100 / avg_length) if avg_length > 0 else 0.5
        
        # Consistency (across similar prompts)
        metrics['consistency'] = self._assess_consistency(test_data)
        
        return metrics
    
    def _compare_outputs(self, output: str, expected: str) -> bool:
        """Compare output to expected (simplified)"""
        if not output or not expected:
            return False
        # Simple string matching (production would use semantic similarity)
        return output.strip().lower() == expected.strip().lower()
    
    def _assess_coherence(self, text: str) -> float:
        """Assess text coherence (heuristic)"""
        if not text:
            return 0.0
        
        # Simple heuristics
        score = 0.5
        
        # Check for complete sentences
        sentences = text.split('.')
        if len(sentences) > 1:
            score += 0.2
        
        # Check for logical connectors
        connectors = ['however', 'therefore', 'because', 'additionally', 'furthermore']
        if any(conn in text.lower() for conn in connectors):
            score += 0.2
        
        # Check for repetition (bad)
        words = text.lower().split()
        if len(words) > 0:
            unique_ratio = len(set(words)) / len(words)
            score += 0.1 * unique_ratio
        
        return min(1.0, score)
    
    def _assess_relevance(self, input_text: str, output_text: str) -> float:
        """Assess output relevance to input (heuristic)"""
        if not input_text or not output_text:
            return 0.0
        
        # Simple word overlap
        input_words = set(input_text.lower().split())
        output_words = set(output_text.lower().split())
        
        if not input_words:
            return 0.0
        
        overlap = len(input_words & output_words)
        relevance = overlap / len(input_words)
        
        return min(1.0, relevance * 2)  # Scale up
    
    def _assess_consistency(self, test_data: List[Dict]) -> float:
        """Assess consistency across similar inputs"""
        # Group by similar inputs
        groups = defaultdict(list)
        for item in test_data:
            # Simple grouping by first 3 words
            key = ' '.join(item.get('input', '').split()[:3])
            groups[key].append(item.get('output', ''))
        
        # Calculate consistency within groups
        consistency_scores = []
        for outputs in groups.values():
            if len(outputs) > 1:
                # Check similarity (simplified)
                avg_length = sum(len(o.split()) for o in outputs) / len(outputs)
                length_variance = sum((len(o.split()) - avg_length) ** 2 for o in outputs) / len(outputs)
                consistency = max(0, 1.0 - (length_variance / 100))
                consistency_scores.append(consistency)
        
        return sum(consistency_scores) / len(consistency_scores) if consistency_scores else 0.5
    
    def _identify_weaknesses(
        self,
        test_data: List[Dict],
        metrics: Dict[str, float]
    ) -> List[WeaknessReport]:
        """Identify weaknesses from metrics and examples"""
        weaknesses = []
        
        # Low accuracy
        if metrics.get('accuracy', 1.0) < 0.7:
            weaknesses.append(WeaknessReport(
                weakness_type="knowledge_gap",
                severity="high",
                frequency=int((1.0 - metrics['accuracy']) * len(test_data)),
                recommendations=[
                    "Provide more training examples",
                    "Use retrieval-augmented generation (RAG)",
                    "Fine-tune on domain-specific data",
                ],
                confidence=0.9,
            ))
        
        # Low coherence
        if metrics.get('coherence', 1.0) < 0.6:
            weaknesses.append(WeaknessReport(
                weakness_type="reasoning_error",
                severity="medium",
                frequency=int((1.0 - metrics['coherence']) * len(test_data)),
                recommendations=[
                    "Use chain-of-thought prompting",
                    "Add reasoning steps to training",
                    "Implement self-critique loop",
                ],
                confidence=0.8,
            ))
        
        # Low relevance
        if metrics.get('relevance', 1.0) < 0.6:
            weaknesses.append(WeaknessReport(
                weakness_type="vagueness",
                severity="medium",
                frequency=int((1.0 - metrics['relevance']) * len(test_data)),
                recommendations=[
                    "Add grounding instructions",
                    "Use prompt templates",
                    "Implement relevance checking",
                ],
                confidence=0.75,
            ))
        
        # Poor conciseness (verbosity)
        if metrics.get('conciseness', 1.0) < 0.5:
            weaknesses.append(WeaknessReport(
                weakness_type="verbosity",
                severity="low",
                frequency=len(test_data) // 2,
                recommendations=[
                    "Add conciseness constraints",
                    "Use summarization techniques",
                    "Penalize length in training",
                ],
                confidence=0.7,
            ))
        
        # Low consistency
        if metrics.get('consistency', 1.0) < 0.6:
            weaknesses.append(WeaknessReport(
                weakness_type="inconsistency",
                severity="medium",
                frequency=int((1.0 - metrics['consistency']) * len(test_data)),
                recommendations=[
                    "Use temperature=0 for deterministic outputs",
                    "Add consistency loss to training",
                    "Implement cross-prompt validation",
                ],
                confidence=0.8,
            ))
        
        return weaknesses
    
    def _identify_strengths(
        self,
        test_data: List[Dict],
        metrics: Dict[str, float]
    ) -> List[StrengthReport]:
        """Identify strengths from metrics"""
        strengths = []
        
        # High accuracy
        if metrics.get('accuracy', 0.0) > 0.85:
            strengths.append(StrengthReport(
                strength_type="domain_expertise",
                consistency=metrics['accuracy'],
                leverage_opportunities=[
                    "Use as teacher model for distillation",
                    "Generate training data for similar tasks",
                    "Expand to related domains",
                ],
            ))
        
        # High coherence
        if metrics.get('coherence', 0.0) > 0.8:
            strengths.append(StrengthReport(
                strength_type="logical_reasoning",
                consistency=metrics['coherence'],
                leverage_opportunities=[
                    "Apply to complex reasoning tasks",
                    "Use for multi-step problem solving",
                    "Enhance with chain-of-thought",
                ],
            ))
        
        # High consistency
        if metrics.get('consistency', 0.0) > 0.8:
            strengths.append(StrengthReport(
                strength_type="reliability",
                consistency=metrics['consistency'],
                leverage_opportunities=[
                    "Use for production systems",
                    "Reduce need for verification",
                    "Enable automated workflows",
                ],
            ))
        
        return strengths
    
    def _find_bottlenecks(self, weaknesses: List[WeaknessReport]) -> List[str]:
        """Identify performance bottlenecks"""
        bottlenecks = []
        
        # Sort by severity and frequency
        critical_weaknesses = [
            w for w in weaknesses
            if w.severity in ['high', 'critical']
        ]
        
        for weakness in sorted(critical_weaknesses, key=lambda w: w.frequency, reverse=True):
            bottlenecks.append(
                f"{weakness.weakness_type}: {weakness.frequency} occurrences ({weakness.severity} severity)"
            )
        
        return bottlenecks
    
    def _generate_opportunities(
        self,
        strengths: List[StrengthReport],
        weaknesses: List[WeaknessReport]
    ) -> List[str]:
        """Generate improvement opportunities"""
        opportunities = []
        
        # Leverage strengths to address weaknesses
        if strengths and weaknesses:
            opportunities.append(
                f"Leverage {strengths[0].strength_type} to improve {weaknesses[0].weakness_type}"
            )
        
        # General opportunities
        if len(weaknesses) > 2:
            opportunities.append("Multi-strategy improvement recommended (3+ weaknesses detected)")
        
        if len(strengths) > 1:
            opportunities.append("High performance - ready for advanced techniques (ensemble, distillation)")
        
        return opportunities
    
    def _prioritize_improvements(self, weaknesses: List[WeaknessReport]) -> List[str]:
        """Prioritize improvements by impact"""
        # Sort by severity and frequency
        severity_map = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        
        sorted_weaknesses = sorted(
            weaknesses,
            key=lambda w: (severity_map.get(w.severity, 0) * w.frequency),
            reverse=True
        )
        
        priorities = []
        for i, weakness in enumerate(sorted_weaknesses[:3], 1):
            priorities.append(
                f"{i}. Address {weakness.weakness_type} ({weakness.severity} severity, "
                f"{weakness.frequency} occurrences)"
            )
        
        return priorities
    
    def _save_profile(self, profile: PerformanceProfile):
        """Save performance profile"""
        profile_file = self.storage_path / f"profile_{profile.profile_id}.json"
        with open(profile_file, 'w') as f:
            json.dump(profile.to_dict(), f, indent=2)
