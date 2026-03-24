"""
Reflection Engine

Self-critique mechanisms for output evaluation.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from .core import CriticResponse, CriticType


class CritiqueAspect(Enum):
    """Aspects to critique"""
    CONTENT_QUALITY = "content_quality"
    LOGICAL_FLOW = "logical_flow"
    EVIDENCE_SUPPORT = "evidence_support"
    LANGUAGE_STYLE = "language_style"
    STRUCTURE = "structure"
    ORIGINALITY = "originality"
    DEPTH = "depth"
    BREADTH = "breadth"


@dataclass
class ReflectionPrompt:
    """Prompt template for reflection"""
    aspect: CritiqueAspect
    template: str
    variables: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    
    def format(self, **kwargs) -> str:
        """Format prompt with variables"""
        return self.template.format(**kwargs)


class SelfCritique:
    """
    Self-critique mechanism.
    
    Features:
    - Invert perspective for self-review
    - Generate constructive feedback
    - Identify weaknesses
    - Suggest improvements
    """
    
    def __init__(
        self,
        critique_aspects: Optional[List[CritiqueAspect]] = None,
        severity_threshold: float = 0.5
    ):
        self.critique_aspects = critique_aspects or [
            CritiqueAspect.CONTENT_QUALITY,
            CritiqueAspect.LOGICAL_FLOW,
            CritiqueAspect.STRUCTURE
        ]
        self.severity_threshold = severity_threshold
        self.prompts: Dict[CritiqueAspect, ReflectionPrompt] = {}
        self._initialize_prompts()
    
    def critique_self(
        self,
        output: str,
        context: Optional[str] = None
    ) -> Dict[CritiqueAspect, CriticResponse]:
        """Generate self-critique"""
        critiques = {}
        
        for aspect in self.critique_aspects:
            critique = self._critique_aspect(output, aspect, context)
            critiques[aspect] = critique
        
        return critiques
    
    def _critique_aspect(
        self,
        output: str,
        aspect: CritiqueAspect,
        context: Optional[str] = None
    ) -> CriticResponse:
        """Critique specific aspect"""
        if aspect == CritiqueAspect.CONTENT_QUALITY:
            return self._critique_content_quality(output)
        elif aspect == CritiqueAspect.LOGICAL_FLOW:
            return self._critique_logical_flow(output)
        elif aspect == CritiqueAspect.STRUCTURE:
            return self._critique_structure(output)
        elif aspect == CritiqueAspect.DEPTH:
            return self._critique_depth(output)
        else:
            # Generic critique
            return CriticResponse(
                critic_type=CriticType.ACCURACY,
                score=0.7,
                feedback=f"Generic critique for {aspect.value}",
                suggestions=["Consider reviewing this aspect"]
            )
    
    def _critique_content_quality(self, output: str) -> CriticResponse:
        """Critique content quality"""
        score = 0.7
        suggestions = []
        
        # Check length
        if len(output) < 100:
            suggestions.append("Expand content with more details")
            score -= 0.15
        
        # Check for hedging language
        hedges = ['maybe', 'perhaps', 'might', 'could']
        hedge_count = sum(output.lower().count(h) for h in hedges)
        if hedge_count > 3:
            suggestions.append("Reduce hedging language for stronger claims")
            score -= 0.1
        
        return CriticResponse(
            critic_type=CriticType.ACCURACY,
            score=max(0.0, min(1.0, score)),
            feedback="Content quality assessment",
            suggestions=suggestions
        )
    
    def _critique_logical_flow(self, output: str) -> CriticResponse:
        """Critique logical flow"""
        score = 0.75
        suggestions = []
        
        # Check for transition words
        transitions = ['however', 'therefore', 'furthermore', 'moreover']
        has_transitions = any(t in output.lower() for t in transitions)
        
        if not has_transitions and len(output) > 200:
            suggestions.append("Add transition words to improve flow")
            score -= 0.1
        
        # Check paragraph structure
        paragraphs = output.split('\n\n')
        if len(paragraphs) == 1 and len(output) > 300:
            suggestions.append("Break into paragraphs for better flow")
            score -= 0.15
        
        return CriticResponse(
            critic_type=CriticType.COHERENCE,
            score=max(0.0, min(1.0, score)),
            feedback="Logical flow evaluation",
            suggestions=suggestions
        )
    
    def _critique_structure(self, output: str) -> CriticResponse:
        """Critique structure"""
        score = 0.8
        suggestions = []
        
        # Check for headings/sections
        has_structure = any(c in output for c in ['#', '1.', '2.', '-'])
        
        if not has_structure and len(output) > 500:
            suggestions.append("Add headings or bullet points for structure")
            score -= 0.2
        
        return CriticResponse(
            critic_type=CriticType.COHERENCE,
            score=max(0.0, min(1.0, score)),
            feedback="Structure assessment",
            suggestions=suggestions
        )
    
    def _critique_depth(self, output: str) -> CriticResponse:
        """Critique depth of analysis"""
        score = 0.65
        suggestions = []
        
        # Simple depth heuristics
        words = output.split()
        unique_words = set(w.lower() for w in words)
        vocabulary_diversity = len(unique_words) / len(words) if words else 0
        
        if vocabulary_diversity < 0.4:
            suggestions.append("Increase vocabulary diversity for deeper analysis")
            score -= 0.1
        
        if len(words) < 150:
            suggestions.append("Provide more in-depth analysis")
            score -= 0.15
        
        return CriticResponse(
            critic_type=CriticType.COMPLETENESS,
            score=max(0.0, min(1.0, score)),
            feedback="Depth analysis",
            suggestions=suggestions
        )
    
    def _initialize_prompts(self) -> None:
        """Initialize reflection prompts"""
        self.prompts[CritiqueAspect.CONTENT_QUALITY] = ReflectionPrompt(
            aspect=CritiqueAspect.CONTENT_QUALITY,
            template="Evaluate the quality of this content:\n{output}\n\nProvide specific feedback.",
            variables=['output']
        )
        
        self.prompts[CritiqueAspect.LOGICAL_FLOW] = ReflectionPrompt(
            aspect=CritiqueAspect.LOGICAL_FLOW,
            template="Assess the logical flow of:\n{output}\n\nIdentify gaps or jumps in logic.",
            variables=['output']
        )


class ReflectionEngine:
    """
    Comprehensive reflection engine.
    
    Features:
    - Multi-aspect critique
    - Severity classification
    - Actionable feedback
    - Critique aggregation
    """
    
    def __init__(
        self,
        enable_self_critique: bool = True,
        critique_aspects: Optional[List[CritiqueAspect]] = None
    ):
        self.enable_self_critique = enable_self_critique
        self.critique_aspects = critique_aspects or list(CritiqueAspect)
        
        if enable_self_critique:
            self.self_critique = SelfCritique(critique_aspects)
        
        # Critique history
        self.history: List[Dict[str, Any]] = []
    
    def reflect(
        self,
        output: str,
        context: Optional[str] = None,
        aspects: Optional[List[CritiqueAspect]] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive reflection.
        
        Returns dict with:
        - critiques: Per-aspect critiques
        - overall_score: Aggregate score
        - action_items: Prioritized improvements
        """
        aspects = aspects or self.critique_aspects
        
        # Generate critiques
        critiques = {}
        if self.enable_self_critique:
            critiques = self.self_critique.critique_self(output, context)
        
        # Calculate overall score
        scores = [c.score for c in critiques.values()]
        overall_score = sum(scores) / len(scores) if scores else 0.0
        
        # Extract action items
        action_items = self._prioritize_actions(critiques)
        
        result = {
            'critiques': critiques,
            'overall_score': overall_score,
            'action_items': action_items,
            'timestamp': datetime.now()
        }
        
        self.history.append(result)
        return result
    
    def _prioritize_actions(
        self,
        critiques: Dict[CritiqueAspect, CriticResponse]
    ) -> List[Dict[str, Any]]:
        """Prioritize improvement actions"""
        actions = []
        
        for aspect, critique in critiques.items():
            for suggestion in critique.suggestions:
                actions.append({
                    'aspect': aspect.value,
                    'suggestion': suggestion,
                    'priority': 1.0 - critique.score,  # Lower score = higher priority
                    'current_score': critique.score
                })
        
        # Sort by priority
        actions.sort(key=lambda x: x['priority'], reverse=True)
        return actions
    
    def get_reflection_summary(self) -> Dict[str, Any]:
        """Get summary of reflection history"""
        if not self.history:
            return {'total_reflections': 0}
        
        total = len(self.history)
        avg_score = sum(r['overall_score'] for r in self.history) / total
        
        return {
            'total_reflections': total,
            'average_score': avg_score,
            'latest_score': self.history[-1]['overall_score'],
            'improvement_trend': self._calculate_trend()
        }
    
    def _calculate_trend(self) -> str:
        """Calculate improvement trend"""
        if len(self.history) < 2:
            return 'insufficient_data'
        
        recent_avg = sum(r['overall_score'] for r in self.history[-3:]) / min(3, len(self.history[-3:]))
        older_avg = sum(r['overall_score'] for r in self.history[:3]) / min(3, len(self.history[:3]))
        
        if recent_avg > older_avg + 0.1:
            return 'improving'
        elif recent_avg < older_avg - 0.1:
            return 'declining'
        else:
            return 'stable'
