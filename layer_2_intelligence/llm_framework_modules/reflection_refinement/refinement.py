"""
Refinement Engine

Iterative improvement and convergence detection.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from .core import CriticResponse, RefinementCycle


class RefinementStrategy(Enum):
    """Refinement strategies"""
    INCREMENTAL = "incremental"
    AGGRESSIVE = "aggressive"
    CONSERVATIVE = "conservative"
    ADAPTIVE = "adaptive"


class ConvergenceCriteria(Enum):
    """Criteria for convergence"""
    SCORE_THRESHOLD = "score_threshold"
    MINIMAL_IMPROVEMENT = "minimal_improvement"
    MAX_ITERATIONS = "max_iterations"
    PLATEAU_DETECTION = "plateau_detection"


@dataclass
class RefinementIteration:
    """Single refinement iteration"""
    iteration: int
    input_text: str
    output_text: str
    applied_changes: List[str]
    score_before: float
    score_after: float
    timestamp: datetime = field(default_factory=datetime.now)
    
    def get_improvement(self) -> float:
        """Calculate improvement"""
        return self.score_after - self.score_before


class ImprovementTracker:
    """
    Track improvements across refinement iterations.
    
    Features:
    - Score history tracking
    - Plateau detection
    - Improvement rate calculation
    - Convergence prediction
    """
    
    def __init__(
        self,
        window_size: int = 3,
        plateau_threshold: float = 0.01
    ):
        self.window_size = window_size
        self.plateau_threshold = plateau_threshold
        self.scores: List[float] = []
        self.improvements: List[float] = []
    
    def add_score(self, score: float) -> None:
        """Add score to history"""
        if self.scores:
            improvement = score - self.scores[-1]
            self.improvements.append(improvement)
        
        self.scores.append(score)
    
    def is_plateau(self) -> bool:
        """Check if improvement has plateaued"""
        if len(self.improvements) < self.window_size:
            return False
        
        recent_improvements = self.improvements[-self.window_size:]
        avg_improvement = sum(recent_improvements) / len(recent_improvements)
        
        return avg_improvement < self.plateau_threshold
    
    def get_trend(self) -> str:
        """Get improvement trend"""
        if len(self.improvements) < 2:
            return 'insufficient_data'
        
        recent = self.improvements[-2:]
        
        if all(i > 0 for i in recent):
            return 'improving'
        elif all(i < 0 for i in recent):
            return 'degrading'
        else:
            return 'fluctuating'
    
    def predict_convergence(self, target_score: float) -> Optional[int]:
        """Predict iterations to convergence"""
        if len(self.scores) < 2:
            return None
        
        current_score = self.scores[-1]
        if current_score >= target_score:
            return 0
        
        # Calculate average improvement rate
        avg_improvement = sum(self.improvements) / len(self.improvements) if self.improvements else 0
        
        if avg_improvement <= 0:
            return None  # Not converging
        
        remaining = target_score - current_score
        estimated_iterations = int(remaining / avg_improvement) + 1
        
        return estimated_iterations
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get tracking statistics"""
        return {
            'total_iterations': len(self.scores),
            'current_score': self.scores[-1] if self.scores else 0.0,
            'best_score': max(self.scores) if self.scores else 0.0,
            'total_improvement': self.scores[-1] - self.scores[0] if len(self.scores) > 1 else 0.0,
            'average_improvement_rate': sum(self.improvements) / len(self.improvements) if self.improvements else 0.0,
            'is_plateau': self.is_plateau(),
            'trend': self.get_trend()
        }


class RefinementEngine:
    """
    Iterative refinement engine.
    
    Features:
    - Multiple refinement strategies
    - Adaptive refinement based on progress
    - Convergence detection
    - Change tracking
    """
    
    def __init__(
        self,
        strategy: RefinementStrategy = RefinementStrategy.ADAPTIVE,
        convergence_threshold: float = 0.85,
        max_iterations: int = 5
    ):
        self.strategy = strategy
        self.convergence_threshold = convergence_threshold
        self.max_iterations = max_iterations
        self.tracker = ImprovementTracker()
        
        # Refinement history
        self.iterations: List[RefinementIteration] = []
    
    def refine(
        self,
        text: str,
        critiques: List[CriticResponse],
        iteration: int = 0
    ) -> str:
        """
        Apply refinements to text.
        
        Args:
            text: Text to refine
            critiques: Critiques to address
            iteration: Current iteration number
        
        Returns:
            Refined text
        """
        if self.strategy == RefinementStrategy.INCREMENTAL:
            return self._incremental_refine(text, critiques)
        elif self.strategy == RefinementStrategy.AGGRESSIVE:
            return self._aggressive_refine(text, critiques)
        elif self.strategy == RefinementStrategy.CONSERVATIVE:
            return self._conservative_refine(text, critiques)
        else:  # ADAPTIVE
            return self._adaptive_refine(text, critiques, iteration)
    
    def _incremental_refine(
        self,
        text: str,
        critiques: List[CriticResponse]
    ) -> str:
        """Apply one improvement at a time"""
        if not critiques:
            return text
        
        # Find lowest scoring critique
        lowest_critique = min(critiques, key=lambda c: c.score)
        
        # Apply first suggestion from lowest scoring
        if lowest_critique.suggestions:
            suggestion = lowest_critique.suggestions[0]
            refined = f"{text}\n[Applied: {suggestion}]"
            return refined
        
        return text
    
    def _aggressive_refine(
        self,
        text: str,
        critiques: List[CriticResponse]
    ) -> str:
        """Apply all improvements at once"""
        all_suggestions = []
        
        for critique in critiques:
            all_suggestions.extend(critique.suggestions)
        
        if not all_suggestions:
            return text
        
        # Apply all suggestions
        refined = f"{text}\n[Applied all: {', '.join(all_suggestions[:5])}]"
        return refined
    
    def _conservative_refine(
        self,
        text: str,
        critiques: List[CriticResponse]
    ) -> str:
        """Only apply high-confidence improvements"""
        high_confidence = [
            c for c in critiques
            if c.score < 0.6  # Low score = needs improvement
        ]
        
        if not high_confidence:
            return text
        
        # Apply suggestions from lowest score only
        lowest = min(high_confidence, key=lambda c: c.score)
        if lowest.suggestions:
            refined = f"{text}\n[Conservative fix: {lowest.suggestions[0]}]"
            return refined
        
        return text
    
    def _adaptive_refine(
        self,
        text: str,
        critiques: List[CriticResponse],
        iteration: int
    ) -> str:
        """Adapt strategy based on progress"""
        # Check current trend
        trend = self.tracker.get_trend()
        
        if trend == 'improving':
            # Continue with aggressive approach
            return self._aggressive_refine(text, critiques)
        elif trend == 'degrading':
            # Fall back to conservative
            return self._conservative_refine(text, critiques)
        else:
            # Use incremental for stability
            return self._incremental_refine(text, critiques)
    
    def check_convergence(
        self,
        current_score: float,
        criteria: ConvergenceCriteria = ConvergenceCriteria.SCORE_THRESHOLD
    ) -> bool:
        """Check if refinement has converged"""
        if criteria == ConvergenceCriteria.SCORE_THRESHOLD:
            return current_score >= self.convergence_threshold
        
        elif criteria == ConvergenceCriteria.MINIMAL_IMPROVEMENT:
            return self.tracker.is_plateau()
        
        elif criteria == ConvergenceCriteria.MAX_ITERATIONS:
            return len(self.iterations) >= self.max_iterations
        
        elif criteria == ConvergenceCriteria.PLATEAU_DETECTION:
            return self.tracker.is_plateau()
        
        return False
    
    def add_iteration(
        self,
        input_text: str,
        output_text: str,
        applied_changes: List[str],
        score_before: float,
        score_after: float
    ) -> None:
        """Record refinement iteration"""
        iteration = RefinementIteration(
            iteration=len(self.iterations) + 1,
            input_text=input_text,
            output_text=output_text,
            applied_changes=applied_changes,
            score_before=score_before,
            score_after=score_after
        )
        
        self.iterations.append(iteration)
        self.tracker.add_score(score_after)
    
    def get_refinement_summary(self) -> Dict[str, Any]:
        """Get summary of refinement process"""
        if not self.iterations:
            return {'total_iterations': 0}
        
        total_improvement = (
            self.iterations[-1].score_after - self.iterations[0].score_before
        )
        
        all_changes = []
        for iteration in self.iterations:
            all_changes.extend(iteration.applied_changes)
        
        return {
            'total_iterations': len(self.iterations),
            'total_improvement': total_improvement,
            'final_score': self.iterations[-1].score_after,
            'all_changes': list(set(all_changes)),
            'tracker_stats': self.tracker.get_statistics()
        }
    
    def reset(self) -> None:
        """Reset refinement state"""
        self.iterations = []
        self.tracker = ImprovementTracker()


class MultiStageRefinement:
    """
    Multi-stage refinement with different focus areas.
    
    Features:
    - Stage-based refinement
    - Progressive improvement
    - Stage-specific critics
    """
    
    def __init__(self):
        self.stages = [
            'content',      # Stage 1: Content quality
            'structure',    # Stage 2: Structure and organization
            'style',        # Stage 3: Style and clarity
            'polish'        # Stage 4: Final polish
        ]
        self.current_stage = 0
        self.stage_results: Dict[str, Any] = {}
    
    def refine_stage(
        self,
        text: str,
        stage: Optional[str] = None
    ) -> Dict[str, Any]:
        """Refine at specific stage"""
        stage = stage or self.stages[self.current_stage]
        
        # Stage-specific refinement logic
        if stage == 'content':
            result = self._refine_content(text)
        elif stage == 'structure':
            result = self._refine_structure(text)
        elif stage == 'style':
            result = self._refine_style(text)
        else:  # polish
            result = self._refine_polish(text)
        
        self.stage_results[stage] = result
        return result
    
    def _refine_content(self, text: str) -> Dict[str, Any]:
        """Refine content quality"""
        improvements = []
        
        if len(text) < 150:
            improvements.append("Expand content depth")
        
        refined = f"{text}\n[Content refined]"
        
        return {
            'stage': 'content',
            'refined_text': refined,
            'improvements': improvements,
            'score': 0.75
        }
    
    def _refine_structure(self, text: str) -> Dict[str, Any]:
        """Refine structure"""
        improvements = []
        
        if '\n\n' not in text:
            improvements.append("Add paragraph breaks")
        
        refined = f"{text}\n[Structure refined]"
        
        return {
            'stage': 'structure',
            'refined_text': refined,
            'improvements': improvements,
            'score': 0.8
        }
    
    def _refine_style(self, text: str) -> Dict[str, Any]:
        """Refine style and clarity"""
        improvements = ["Improve clarity", "Enhance readability"]
        refined = f"{text}\n[Style refined]"
        
        return {
            'stage': 'style',
            'refined_text': refined,
            'improvements': improvements,
            'score': 0.85
        }
    
    def _refine_polish(self, text: str) -> Dict[str, Any]:
        """Final polish"""
        improvements = ["Final touches applied"]
        refined = f"{text}\n[Polished]"
        
        return {
            'stage': 'polish',
            'refined_text': refined,
            'improvements': improvements,
            'score': 0.9
        }
    
    def advance_stage(self) -> bool:
        """Move to next stage"""
        if self.current_stage < len(self.stages) - 1:
            self.current_stage += 1
            return True
        return False
    
    def get_current_stage(self) -> str:
        """Get current stage name"""
        return self.stages[self.current_stage]
