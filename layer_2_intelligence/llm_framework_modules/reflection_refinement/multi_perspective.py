"""
Multi-Perspective Reflection

Multiple viewpoint evaluation and consensus building.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from .core import CriticResponse, CriticType


class PerspectiveType(Enum):
    """Types of evaluation perspectives"""
    EXPERT = "expert"
    NOVICE = "novice"
    SKEPTIC = "skeptic"
    ADVOCATE = "advocate"
    NEUTRAL = "neutral"
    TECHNICAL = "technical"
    LAYPERSON = "layperson"


@dataclass
class PerspectiveEvaluation:
    """Evaluation from a specific perspective"""
    perspective: PerspectiveType
    score: float
    strengths: List[str]
    weaknesses: List[str]
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    
    def get_summary(self) -> str:
        """Get evaluation summary"""
        return (
            f"{self.perspective.value.capitalize()} perspective (score: {self.score:.2f})\n"
            f"Strengths: {', '.join(self.strengths[:3])}\n"
            f"Weaknesses: {', '.join(self.weaknesses[:3])}"
        )


class PerspectiveEvaluator:
    """
    Evaluate from different perspectives.
    
    Features:
    - Multiple viewpoint analysis
    - Perspective-specific criteria
    - Balanced evaluation
    """
    
    def __init__(
        self,
        perspectives: Optional[List[PerspectiveType]] = None
    ):
        self.perspectives = perspectives or [
            PerspectiveType.EXPERT,
            PerspectiveType.NOVICE,
            PerspectiveType.SKEPTIC
        ]
    
    def evaluate_from_perspective(
        self,
        text: str,
        perspective: PerspectiveType,
        context: Optional[str] = None
    ) -> PerspectiveEvaluation:
        """Evaluate from specific perspective"""
        if perspective == PerspectiveType.EXPERT:
            return self._expert_evaluation(text)
        elif perspective == PerspectiveType.NOVICE:
            return self._novice_evaluation(text)
        elif perspective == PerspectiveType.SKEPTIC:
            return self._skeptic_evaluation(text)
        elif perspective == PerspectiveType.ADVOCATE:
            return self._advocate_evaluation(text)
        else:
            return self._neutral_evaluation(text)
    
    def evaluate_all_perspectives(
        self,
        text: str,
        context: Optional[str] = None
    ) -> List[PerspectiveEvaluation]:
        """Evaluate from all configured perspectives"""
        evaluations = []
        
        for perspective in self.perspectives:
            evaluation = self.evaluate_from_perspective(text, perspective, context)
            evaluations.append(evaluation)
        
        return evaluations
    
    def _expert_evaluation(self, text: str) -> PerspectiveEvaluation:
        """Expert perspective - technical depth and accuracy"""
        score = 0.7
        strengths = []
        weaknesses = []
        recommendations = []
        
        # Check for technical depth
        technical_terms = len([w for w in text.split() if len(w) > 10])
        if technical_terms > 5:
            strengths.append("Good technical depth")
            score += 0.1
        else:
            weaknesses.append("Lacks technical depth")
            recommendations.append("Add more technical details")
            score -= 0.1
        
        # Check for evidence/citations
        if 'according to' in text.lower() or 'research' in text.lower():
            strengths.append("References evidence")
            score += 0.05
        else:
            weaknesses.append("Missing evidence/citations")
            recommendations.append("Include research references")
        
        return PerspectiveEvaluation(
            perspective=PerspectiveType.EXPERT,
            score=max(0.0, min(1.0, score)),
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations
        )
    
    def _novice_evaluation(self, text: str) -> PerspectiveEvaluation:
        """Novice perspective - clarity and accessibility"""
        score = 0.75
        strengths = []
        weaknesses = []
        recommendations = []
        
        # Check for jargon
        words = text.split()
        complex_words = len([w for w in words if len(w) > 12])
        jargon_ratio = complex_words / len(words) if words else 0
        
        if jargon_ratio < 0.1:
            strengths.append("Easy to understand")
            score += 0.1
        else:
            weaknesses.append("Too much jargon")
            recommendations.append("Simplify language")
            score -= 0.15
        
        # Check for explanations
        if 'for example' in text.lower() or 'such as' in text.lower():
            strengths.append("Good examples provided")
            score += 0.05
        else:
            weaknesses.append("Needs more examples")
            recommendations.append("Add concrete examples")
        
        return PerspectiveEvaluation(
            perspective=PerspectiveType.NOVICE,
            score=max(0.0, min(1.0, score)),
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations
        )
    
    def _skeptic_evaluation(self, text: str) -> PerspectiveEvaluation:
        """Skeptic perspective - critical analysis"""
        score = 0.6
        strengths = []
        weaknesses = []
        recommendations = []
        
        # Check for hedging/uncertainty
        hedges = ['may', 'might', 'could', 'possibly', 'perhaps']
        hedge_count = sum(text.lower().count(h) for h in hedges)
        
        if hedge_count > 0:
            strengths.append("Acknowledges uncertainty")
            score += 0.1
        else:
            weaknesses.append("Too absolute in claims")
            recommendations.append("Acknowledge limitations")
            score -= 0.1
        
        # Check for counterarguments
        if 'however' in text.lower() or 'although' in text.lower():
            strengths.append("Considers counterpoints")
            score += 0.15
        else:
            weaknesses.append("Missing counterarguments")
            recommendations.append("Address potential objections")
        
        return PerspectiveEvaluation(
            perspective=PerspectiveType.SKEPTIC,
            score=max(0.0, min(1.0, score)),
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations
        )
    
    def _advocate_evaluation(self, text: str) -> PerspectiveEvaluation:
        """Advocate perspective - persuasiveness"""
        score = 0.8
        strengths = ["Engaging content"]
        weaknesses = []
        recommendations = []
        
        # Check for strong verbs
        strong_verbs = ['demonstrate', 'prove', 'reveal', 'establish']
        if any(v in text.lower() for v in strong_verbs):
            strengths.append("Uses strong language")
            score += 0.1
        
        return PerspectiveEvaluation(
            perspective=PerspectiveType.ADVOCATE,
            score=max(0.0, min(1.0, score)),
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations
        )
    
    def _neutral_evaluation(self, text: str) -> PerspectiveEvaluation:
        """Neutral perspective - balanced assessment"""
        score = 0.7
        strengths = ["Neutral tone maintained"]
        weaknesses = []
        recommendations = ["Continue balanced approach"]
        
        return PerspectiveEvaluation(
            perspective=PerspectiveType.NEUTRAL,
            score=score,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations
        )


class ConsensusBuilder:
    """
    Build consensus from multiple perspectives.
    
    Features:
    - Aggregate multiple evaluations
    - Identify common themes
    - Resolve conflicts
    - Generate unified feedback
    """
    
    def __init__(self, weight_by_score: bool = True):
        self.weight_by_score = weight_by_score
    
    def build_consensus(
        self,
        evaluations: List[PerspectiveEvaluation]
    ) -> Dict[str, Any]:
        """Build consensus from evaluations"""
        if not evaluations:
            return {}
        
        # Calculate weighted average score
        if self.weight_by_score:
            total_weight = sum(e.score for e in evaluations)
            consensus_score = sum(e.score * e.score for e in evaluations) / total_weight if total_weight > 0 else 0
        else:
            consensus_score = sum(e.score for e in evaluations) / len(evaluations)
        
        # Aggregate strengths and weaknesses
        all_strengths = []
        all_weaknesses = []
        all_recommendations = []
        
        for evaluation in evaluations:
            all_strengths.extend(evaluation.strengths)
            all_weaknesses.extend(evaluation.weaknesses)
            all_recommendations.extend(evaluation.recommendations)
        
        # Find common themes
        common_strengths = self._find_common_themes(all_strengths)
        common_weaknesses = self._find_common_themes(all_weaknesses)
        priority_recommendations = self._prioritize_recommendations(all_recommendations)
        
        return {
            'consensus_score': consensus_score,
            'common_strengths': common_strengths,
            'common_weaknesses': common_weaknesses,
            'priority_recommendations': priority_recommendations,
            'perspective_count': len(evaluations),
            'score_range': {
                'min': min(e.score for e in evaluations),
                'max': max(e.score for e in evaluations),
                'std_dev': self._calculate_std_dev([e.score for e in evaluations])
            }
        }
    
    def _find_common_themes(self, items: List[str]) -> List[str]:
        """Find most common themes"""
        # Simple frequency count
        from collections import Counter
        
        # Normalize to lowercase
        normalized = [item.lower() for item in items]
        counts = Counter(normalized)
        
        # Return items mentioned more than once
        common = [item for item, count in counts.items() if count > 1]
        return common[:5]  # Top 5
    
    def _prioritize_recommendations(self, recommendations: List[str]) -> List[str]:
        """Prioritize recommendations by frequency"""
        from collections import Counter
        
        normalized = [r.lower() for r in recommendations]
        counts = Counter(normalized)
        
        # Sort by count, return originals
        sorted_recs = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        return [rec for rec, _ in sorted_recs[:5]]
    
    def _calculate_std_dev(self, values: List[float]) -> float:
        """Calculate standard deviation"""
        if not values:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance ** 0.5


class ConflictResolver:
    """
    Resolve conflicts between perspectives.
    
    Features:
    - Identify disagreements
    - Analyze conflicts
    - Propose resolutions
    """
    
    def __init__(self, conflict_threshold: float = 0.3):
        self.conflict_threshold = conflict_threshold
    
    def identify_conflicts(
        self,
        evaluations: List[PerspectiveEvaluation]
    ) -> List[Dict[str, Any]]:
        """Identify conflicting evaluations"""
        conflicts = []
        
        # Check score variance
        scores = [e.score for e in evaluations]
        score_range = max(scores) - min(scores)
        
        if score_range > self.conflict_threshold:
            conflicts.append({
                'type': 'score_variance',
                'severity': score_range,
                'description': f"Scores vary by {score_range:.2f}",
                'perspectives': [
                    {'perspective': e.perspective.value, 'score': e.score}
                    for e in evaluations
                ]
            })
        
        # Check conflicting strengths/weaknesses
        all_strengths = set()
        all_weaknesses = set()
        
        for evaluation in evaluations:
            all_strengths.update(s.lower() for s in evaluation.strengths)
            all_weaknesses.update(w.lower() for w in evaluation.weaknesses)
        
        # Find items mentioned as both strength and weakness
        contradictions = all_strengths.intersection(all_weaknesses)
        
        if contradictions:
            conflicts.append({
                'type': 'contradictions',
                'items': list(contradictions),
                'description': "Same aspects listed as both strengths and weaknesses"
            })
        
        return conflicts
    
    def resolve_conflicts(
        self,
        conflicts: List[Dict[str, Any]],
        evaluations: List[PerspectiveEvaluation]
    ) -> Dict[str, Any]:
        """Propose conflict resolutions"""
        resolutions = []
        
        for conflict in conflicts:
            if conflict['type'] == 'score_variance':
                # Use median score as compromise
                scores = [e.score for e in evaluations]
                median_score = sorted(scores)[len(scores) // 2]
                
                resolutions.append({
                    'conflict': conflict,
                    'resolution': 'use_median',
                    'value': median_score,
                    'rationale': 'Median provides robust central tendency'
                })
            
            elif conflict['type'] == 'contradictions':
                resolutions.append({
                    'conflict': conflict,
                    'resolution': 'context_dependent',
                    'rationale': 'Aspects may be strengths/weaknesses in different contexts'
                })
        
        return {
            'conflicts_found': len(conflicts),
            'resolutions': resolutions,
            'consensus_achievable': len(conflicts) < 3
        }


class MultiPerspectiveReflection:
    """
    Comprehensive multi-perspective reflection system.
    
    Features:
    - Evaluate from multiple viewpoints
    - Build consensus
    - Resolve conflicts
    - Generate balanced feedback
    """
    
    def __init__(
        self,
        perspectives: Optional[List[PerspectiveType]] = None,
        enable_consensus: bool = True,
        enable_conflict_resolution: bool = True
    ):
        self.evaluator = PerspectiveEvaluator(perspectives)
        self.enable_consensus = enable_consensus
        self.enable_conflict_resolution = enable_conflict_resolution
        
        if enable_consensus:
            self.consensus_builder = ConsensusBuilder()
        
        if enable_conflict_resolution:
            self.conflict_resolver = ConflictResolver()
    
    def reflect(
        self,
        text: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """Perform multi-perspective reflection"""
        # Get evaluations from all perspectives
        evaluations = self.evaluator.evaluate_all_perspectives(text, context)
        
        result = {
            'evaluations': evaluations,
            'perspective_count': len(evaluations)
        }
        
        # Build consensus if enabled
        if self.enable_consensus:
            consensus = self.consensus_builder.build_consensus(evaluations)
            result['consensus'] = consensus
        
        # Resolve conflicts if enabled
        if self.enable_conflict_resolution:
            conflicts = self.conflict_resolver.identify_conflicts(evaluations)
            
            if conflicts:
                resolutions = self.conflict_resolver.resolve_conflicts(conflicts, evaluations)
                result['conflicts'] = conflicts
                result['resolutions'] = resolutions
        
        return result
    
    def get_balanced_feedback(
        self,
        reflection_result: Dict[str, Any]
    ) -> str:
        """Generate balanced feedback from reflection"""
        feedback_parts = []
        
        if 'consensus' in reflection_result:
            consensus = reflection_result['consensus']
            score = consensus['consensus_score']
            
            feedback_parts.append(f"Overall consensus score: {score:.2f}")
            
            if consensus['common_strengths']:
                feedback_parts.append(
                    f"Common strengths: {', '.join(consensus['common_strengths'])}"
                )
            
            if consensus['common_weaknesses']:
                feedback_parts.append(
                    f"Common weaknesses: {', '.join(consensus['common_weaknesses'])}"
                )
            
            if consensus['priority_recommendations']:
                feedback_parts.append(
                    f"Priority improvements: {', '.join(consensus['priority_recommendations'][:3])}"
                )
        
        return "\n".join(feedback_parts)
