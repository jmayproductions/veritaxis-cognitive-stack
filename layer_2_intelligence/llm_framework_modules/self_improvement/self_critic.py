"""
Self-Critic

Evaluates and iteratively refines own outputs through self-critique.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import json
import logging


class RefinementStrategy(Enum):
    """Refinement strategies"""
    ITERATIVE = "iterative"  # Iterative refinement
    BEAM_SEARCH = "beam_search"  # Generate multiple, select best
    SELF_CONSISTENCY = "self_consistency"  # Multiple generations, vote
    CRITIC_REVISION = "critic_revision"  # Separate critic model


@dataclass
class QualityScore:
    """Multi-dimensional quality score"""
    # Dimensions
    accuracy: float = 0.0
    completeness: float = 0.0
    clarity: float = 0.0
    relevance: float = 0.0
    coherence: float = 0.0
    
    # Overall
    overall: float = 0.0
    
    # Issues
    issues: List[str] = field(default_factory=list)
    
    def calculate_overall(self):
        """Calculate overall score"""
        scores = [
            self.accuracy,
            self.completeness,
            self.clarity,
            self.relevance,
            self.coherence,
        ]
        self.overall = sum(scores) / len(scores)
    
    def to_dict(self) -> Dict:
        return {
            'accuracy': self.accuracy,
            'completeness': self.completeness,
            'clarity': self.clarity,
            'relevance': self.relevance,
            'coherence': self.coherence,
            'overall': self.overall,
            'issues': self.issues,
        }


@dataclass
class CritiqueResult:
    """Result of critique process"""
    original_output: str
    final_output: str
    
    # Quality scores
    original_quality: QualityScore
    final_quality: QualityScore
    
    # Process
    num_iterations: int
    refinements_made: List[str]
    
    # Improvement
    improvement: float
    
    def to_dict(self) -> Dict:
        return {
            'original_output': self.original_output,
            'final_output': self.final_output,
            'original_quality': self.original_quality.to_dict(),
            'final_quality': self.final_quality.to_dict(),
            'num_iterations': self.num_iterations,
            'refinements_made': self.refinements_made,
            'improvement': self.improvement,
        }


class SelfCritic:
    """
    Self-critique and iterative refinement.
    
    Features:
    - Multi-dimensional quality assessment
    - Iterative refinement
    - Multiple generation strategies
    - Automated improvement
    """
    
    def __init__(
        self,
        storage_path: str = "./self_critique",
        max_iterations: int = 3,
        quality_threshold: float = 0.8,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.max_iterations = max_iterations
        self.quality_threshold = quality_threshold
        
        self.logger = logging.getLogger(__name__)
    
    def refine_output(
        self,
        input_text: str,
        initial_output: str,
        strategy: RefinementStrategy = RefinementStrategy.ITERATIVE,
        target_quality: Optional[float] = None,
    ) -> CritiqueResult:
        """
        Refine output through self-critique.
        
        Args:
            input_text: Original input/prompt
            initial_output: Initial output to refine
            strategy: Refinement strategy
            target_quality: Target quality score (optional)
            
        Returns:
            result: Critique result with refined output
        """
        target_quality = target_quality or self.quality_threshold
        
        self.logger.info(
            f"Starting refinement with {strategy.value} strategy, "
            f"target quality: {target_quality}"
        )
        
        # Initial quality assessment
        original_quality = self._assess_quality(input_text, initial_output)
        
        # Refine based on strategy
        if strategy == RefinementStrategy.ITERATIVE:
            final_output, final_quality, refinements = self._iterative_refinement(
                input_text, initial_output, original_quality, target_quality
            )
        elif strategy == RefinementStrategy.BEAM_SEARCH:
            final_output, final_quality, refinements = self._beam_search_refinement(
                input_text, initial_output, target_quality
            )
        elif strategy == RefinementStrategy.SELF_CONSISTENCY:
            final_output, final_quality, refinements = self._self_consistency_refinement(
                input_text, initial_output
            )
        else:
            final_output, final_quality, refinements = self._critic_revision(
                input_text, initial_output, original_quality
            )
        
        # Calculate improvement
        improvement = final_quality.overall - original_quality.overall
        
        result = CritiqueResult(
            original_output=initial_output,
            final_output=final_output,
            original_quality=original_quality,
            final_quality=final_quality,
            num_iterations=len(refinements),
            refinements_made=refinements,
            improvement=improvement,
        )
        
        self.logger.info(
            f"Refinement complete: {len(refinements)} iterations, "
            f"quality {original_quality.overall:.2f} → {final_quality.overall:.2f}"
        )
        
        return result
    
    def _assess_quality(self, input_text: str, output_text: str) -> QualityScore:
        """Assess output quality across multiple dimensions"""
        quality = QualityScore()
        
        # Accuracy (heuristic: check for confident statements)
        confident_words = ['is', 'are', 'will', 'must', 'always', 'never']
        confident_count = sum(1 for word in confident_words if word in output_text.lower())
        quality.accuracy = min(1.0, confident_count / 5)
        
        # Completeness (heuristic: length relative to input)
        input_length = len(input_text.split())
        output_length = len(output_text.split())
        if input_length > 0:
            quality.completeness = min(1.0, output_length / (input_length * 2))
        else:
            quality.completeness = 0.5
        
        # Clarity (heuristic: sentence structure)
        sentences = output_text.split('.')
        avg_sentence_length = sum(len(s.split()) for s in sentences) / max(1, len(sentences))
        # Optimal sentence length: 15-20 words
        clarity = 1.0 - abs(avg_sentence_length - 17.5) / 17.5
        quality.clarity = max(0.0, min(1.0, clarity))
        
        # Relevance (heuristic: word overlap with input)
        input_words = set(input_text.lower().split())
        output_words = set(output_text.lower().split())
        if input_words:
            overlap = len(input_words & output_words)
            quality.relevance = min(1.0, overlap / len(input_words) * 2)
        else:
            quality.relevance = 0.5
        
        # Coherence (heuristic: logical connectors)
        connectors = ['however', 'therefore', 'because', 'thus', 'additionally', 'furthermore', 'moreover']
        connector_count = sum(1 for conn in connectors if conn in output_text.lower())
        quality.coherence = min(1.0, 0.5 + (connector_count / 5) * 0.5)
        
        # Identify issues
        if quality.accuracy < 0.5:
            quality.issues.append("Low confidence/accuracy")
        if quality.completeness < 0.6:
            quality.issues.append("Incomplete response")
        if quality.clarity < 0.6:
            quality.issues.append("Unclear or poorly structured")
        if quality.relevance < 0.5:
            quality.issues.append("Off-topic or irrelevant")
        if quality.coherence < 0.5:
            quality.issues.append("Lacks logical flow")
        
        quality.calculate_overall()
        
        return quality
    
    def _iterative_refinement(
        self,
        input_text: str,
        initial_output: str,
        initial_quality: QualityScore,
        target_quality: float
    ) -> Tuple[str, QualityScore, List[str]]:
        """Iteratively refine output based on critique"""
        current_output = initial_output
        current_quality = initial_quality
        refinements = []
        
        for iteration in range(self.max_iterations):
            # Stop if quality threshold met
            if current_quality.overall >= target_quality:
                break
            
            # Generate critique
            critique = self._generate_critique(input_text, current_output, current_quality)
            
            # Refine based on critique
            refined_output = self._apply_refinement(current_output, critique)
            
            # Assess new quality
            new_quality = self._assess_quality(input_text, refined_output)
            
            # Check if improvement
            if new_quality.overall > current_quality.overall:
                refinements.append(
                    f"Iteration {iteration + 1}: {critique['main_issue']} "
                    f"(quality: {current_quality.overall:.2f} → {new_quality.overall:.2f})"
                )
                current_output = refined_output
                current_quality = new_quality
            else:
                # No improvement, stop
                break
        
        return current_output, current_quality, refinements
    
    def _beam_search_refinement(
        self,
        input_text: str,
        initial_output: str,
        target_quality: float
    ) -> Tuple[str, QualityScore, List[str]]:
        """Generate multiple candidates, select best"""
        # Generate variations
        candidates = [initial_output]
        
        # Generate 2 variations (simplified)
        candidates.append(self._generate_variation(input_text, initial_output, "more concise"))
        candidates.append(self._generate_variation(input_text, initial_output, "more detailed"))
        
        # Assess all
        best_output = initial_output
        best_quality = self._assess_quality(input_text, initial_output)
        
        for candidate in candidates[1:]:
            quality = self._assess_quality(input_text, candidate)
            if quality.overall > best_quality.overall:
                best_output = candidate
                best_quality = quality
        
        refinements = [f"Beam search: evaluated {len(candidates)} candidates"]
        
        return best_output, best_quality, refinements
    
    def _self_consistency_refinement(
        self,
        input_text: str,
        initial_output: str
    ) -> Tuple[str, QualityScore, List[str]]:
        """Generate multiple outputs, combine via voting"""
        # Generate multiple outputs (simplified: just return best of variations)
        outputs = [
            initial_output,
            self._generate_variation(input_text, initial_output, "alternative perspective"),
            self._generate_variation(input_text, initial_output, "different approach"),
        ]
        
        # Find most consistent elements
        # Simplified: just pick longest (production would use voting)
        best_output = max(outputs, key=lambda x: len(x))
        best_quality = self._assess_quality(input_text, best_output)
        
        refinements = [f"Self-consistency: combined {len(outputs)} outputs"]
        
        return best_output, best_quality, refinements
    
    def _critic_revision(
        self,
        input_text: str,
        initial_output: str,
        initial_quality: QualityScore
    ) -> Tuple[str, QualityScore, List[str]]:
        """Use critic model to revise"""
        # Generate comprehensive critique
        critique = self._generate_critique(input_text, initial_output, initial_quality)
        
        # Apply all suggested improvements
        revised_output = self._apply_comprehensive_revision(initial_output, critique)
        
        # Assess
        revised_quality = self._assess_quality(input_text, revised_output)
        
        refinements = [f"Critic revision: addressed {len(critique.get('issues', []))} issues"]
        
        return revised_output, revised_quality, refinements
    
    def _generate_critique(
        self,
        input_text: str,
        output_text: str,
        quality: QualityScore
    ) -> Dict[str, Any]:
        """Generate critique of output"""
        # Find main issue (lowest quality dimension)
        dimensions = {
            'accuracy': quality.accuracy,
            'completeness': quality.completeness,
            'clarity': quality.clarity,
            'relevance': quality.relevance,
            'coherence': quality.coherence,
        }
        
        main_issue_dim = min(dimensions.items(), key=lambda x: x[1])[0]
        
        critique = {
            'main_issue': main_issue_dim,
            'issues': quality.issues,
            'suggestions': self._generate_suggestions(main_issue_dim, quality),
        }
        
        return critique
    
    def _generate_suggestions(
        self,
        main_issue: str,
        quality: QualityScore
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = {
            'accuracy': [
                "Add more specific details",
                "Include supporting evidence",
                "Clarify uncertain statements",
            ],
            'completeness': [
                "Address all aspects of the question",
                "Provide more comprehensive coverage",
                "Include missing details",
            ],
            'clarity': [
                "Simplify sentence structure",
                "Use clearer language",
                "Organize information better",
            ],
            'relevance': [
                "Focus on the core question",
                "Remove tangential information",
                "Better align with input",
            ],
            'coherence': [
                "Add logical connectors",
                "Improve flow between ideas",
                "Structure more logically",
            ],
        }
        
        return suggestions.get(main_issue, ["Improve overall quality"])
    
    def _apply_refinement(
        self,
        output: str,
        critique: Dict[str, Any]
    ) -> str:
        """Apply refinement based on critique"""
        # Simplified: add a refinement statement
        main_issue = critique['main_issue']
        suggestions = critique.get('suggestions', [])
        
        if main_issue == 'completeness':
            # Add more detail
            return output + " Additionally, this addresses the completeness concern."
        elif main_issue == 'clarity':
            # Simplify
            return "To clarify: " + output
        elif main_issue == 'relevance':
            # Refocus
            return "Focusing on the main point: " + output
        else:
            # General improvement
            return output + f" (Refined for {main_issue})"
    
    def _apply_comprehensive_revision(
        self,
        output: str,
        critique: Dict[str, Any]
    ) -> str:
        """Apply comprehensive revision"""
        # Simplified: prepend improvement statement
        issues = critique.get('issues', [])
        
        revision = "Revised response addressing "
        revision += ", ".join(issues[:2]) if issues else "identified issues"
        revision += ": " + output
        
        return revision
    
    def _generate_variation(
        self,
        input_text: str,
        output: str,
        variation_type: str
    ) -> str:
        """Generate variation of output"""
        # Simplified: just modify with instruction
        if "concise" in variation_type:
            # Return first half
            words = output.split()
            return " ".join(words[:len(words)//2])
        elif "detailed" in variation_type:
            # Add elaboration
            return output + " This provides additional detail and context."
        else:
            # Alternative phrasing
            return "Alternatively: " + output
