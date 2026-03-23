"""
Core Reflection & Refinement Module

Iterative self-improvement through critique and refinement.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for reflection_refinement"""
            def __init__(self):
                pass


class ReflectionStrategy(Enum):
    """Reflection strategies"""
    SELF_CRITIQUE = "self_critique"
    MULTI_PERSPECTIVE = "multi_perspective"
    TARGETED_IMPROVEMENT = "targeted_improvement"
    ITERATIVE_REFINEMENT = "iterative_refinement"
    CONSENSUS_BUILDING = "consensus_building"


class CriticType(Enum):
    """Types of critics"""
    ACCURACY = "accuracy"
    COMPLETENESS = "completeness"
    CLARITY = "clarity"
    STYLE = "style"
    COHERENCE = "coherence"
    FACTUALITY = "factuality"
    RELEVANCE = "relevance"


@dataclass
class CriticResponse:
    """Response from a critic"""
    critic_type: CriticType
    score: float  # 0-1
    feedback: str
    suggestions: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_acceptable(self, threshold: float = 0.7) -> bool:
        """Check if response meets threshold"""
        return self.score >= threshold


@dataclass
class RefinementCycle:
    """Single refinement iteration"""
    cycle_number: int
    original_output: str
    critiques: List[CriticResponse]
    refined_output: str
    improvement_score: float
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def get_average_score(self) -> float:
        """Get average critique score"""
        if not self.critiques:
            return 0.0
        return sum(c.score for c in self.critiques) / len(self.critiques)


@dataclass
class ReflectionResult:
    """Result of reflection process"""
    original_output: str
    final_output: str
    cycles: List[RefinementCycle]
    total_iterations: int
    converged: bool
    final_score: float
    improvements: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    
    def get_improvement_delta(self) -> float:
        """Calculate improvement from first to last"""
        if not self.cycles:
            return 0.0
        
        first_score = self.cycles[0].get_average_score()
        return self.final_score - first_score


class ReflectionRefinementModule(BaseModule):
    """
    Reflection and refinement framework for iterative improvement.
    
    Features:
    - Self-critique mechanisms
    - Multi-perspective evaluation
    - Iterative refinement cycles
    - Convergence detection
    - Improvement tracking
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Configuration
        self.max_iterations = config.get('max_iterations', 3) if config else 3
        self.convergence_threshold = config.get('convergence_threshold', 0.85) if config else 0.85
        self.min_improvement = config.get('min_improvement', 0.05) if config else 0.05
        self.enable_multi_perspective = config.get('enable_multi_perspective', True) if config else True
        
        # Critics
        self.critics: Dict[CriticType, callable] = {}
        self._register_default_critics()
        
        # Statistics
        self.stats = {
            'total_reflections': 0,
            'total_cycles': 0,
            'convergence_rate': 0.0,
            'average_iterations': 0.0,
            'by_strategy': {}
        }
    
    def reflect_and_refine(
        self,
        output: str,
        context: Optional[str] = None,
        strategy: ReflectionStrategy = ReflectionStrategy.ITERATIVE_REFINEMENT,
        max_iterations: Optional[int] = None
    ) -> ReflectionResult:
        """
        Perform reflection and refinement on output.
        
        Args:
            output: Initial output to refine
            context: Optional context for evaluation
            strategy: Reflection strategy to use
            max_iterations: Override max iterations
        
        Returns:
            ReflectionResult with refinement history
        """
        max_iter = max_iterations or self.max_iterations
        cycles = []
        current_output = output
        
        for i in range(max_iter):
            # Generate critiques
            critiques = self._generate_critiques(current_output, context)
            
            # Check if acceptable
            avg_score = sum(c.score for c in critiques) / len(critiques) if critiques else 0.0
            
            if avg_score >= self.convergence_threshold:
                # Converged
                cycles.append(RefinementCycle(
                    cycle_number=i + 1,
                    original_output=current_output,
                    critiques=critiques,
                    refined_output=current_output,
                    improvement_score=avg_score
                ))
                
                result = ReflectionResult(
                    original_output=output,
                    final_output=current_output,
                    cycles=cycles,
                    total_iterations=i + 1,
                    converged=True,
                    final_score=avg_score,
                    improvements=self._extract_improvements(cycles)
                )
                
                self._update_stats(result, strategy)
                return result
            
            # Refine based on critiques
            refined_output = self._apply_refinements(current_output, critiques, context)
            
            # Calculate improvement
            new_critiques = self._generate_critiques(refined_output, context)
            new_score = sum(c.score for c in new_critiques) / len(new_critiques) if new_critiques else 0.0
            improvement = new_score - avg_score
            
            cycles.append(RefinementCycle(
                cycle_number=i + 1,
                original_output=current_output,
                critiques=critiques,
                refined_output=refined_output,
                improvement_score=improvement
            ))
            
            # Check for minimal improvement
            if improvement < self.min_improvement:
                # Plateaued
                result = ReflectionResult(
                    original_output=output,
                    final_output=refined_output,
                    cycles=cycles,
                    total_iterations=i + 1,
                    converged=False,
                    final_score=new_score,
                    improvements=self._extract_improvements(cycles)
                )
                
                self._update_stats(result, strategy)
                return result
            
            current_output = refined_output
        
        # Max iterations reached
        final_critiques = self._generate_critiques(current_output, context)
        final_score = sum(c.score for c in final_critiques) / len(final_critiques) if final_critiques else 0.0
        
        result = ReflectionResult(
            original_output=output,
            final_output=current_output,
            cycles=cycles,
            total_iterations=max_iter,
            converged=False,
            final_score=final_score,
            improvements=self._extract_improvements(cycles)
        )
        
        self._update_stats(result, strategy)
        return result
    
    def critique(
        self,
        output: str,
        critic_types: Optional[List[CriticType]] = None,
        context: Optional[str] = None
    ) -> List[CriticResponse]:
        """Generate critiques for output"""
        types = critic_types or list(CriticType)
        critiques = []
        
        for critic_type in types:
            if critic_type in self.critics:
                critique = self.critics[critic_type](output, context)
                critiques.append(critique)
        
        return critiques
    
    def register_critic(
        self,
        critic_type: CriticType,
        critic_fn: callable
    ) -> None:
        """Register custom critic function"""
        self.critics[critic_type] = critic_fn
    
    def _register_default_critics(self) -> None:
        """Register default critic functions"""
        self.critics[CriticType.ACCURACY] = self._accuracy_critic
        self.critics[CriticType.COMPLETENESS] = self._completeness_critic
        self.critics[CriticType.CLARITY] = self._clarity_critic
        self.critics[CriticType.COHERENCE] = self._coherence_critic
    
    def _generate_critiques(
        self,
        output: str,
        context: Optional[str] = None
    ) -> List[CriticResponse]:
        """Generate critiques from all critics"""
        critiques = []
        
        for critic_type, critic_fn in self.critics.items():
            try:
                critique = critic_fn(output, context)
                critiques.append(critique)
            except Exception as e:
                # Log error but continue
                print(f"Error in {critic_type.value} critic: {e}")
        
        return critiques
    
    def _apply_refinements(
        self,
        output: str,
        critiques: List[CriticResponse],
        context: Optional[str] = None
    ) -> str:
        """Apply refinements based on critiques"""
        # Collect all suggestions
        all_suggestions = []
        for critique in critiques:
            all_suggestions.extend(critique.suggestions)
        
        if not all_suggestions:
            return output
        
        # Mock refinement (in production, use LLM)
        refinement_prompt = f"Improve this output:\n{output}\n\nSuggestions:\n"
        refinement_prompt += "\n".join(f"- {s}" for s in all_suggestions[:5])
        
        # Simplified: return with note
        refined = f"{output}\n[Refined based on: {', '.join(all_suggestions[:3])}]"
        return refined
    
    def _extract_improvements(self, cycles: List[RefinementCycle]) -> List[str]:
        """Extract improvements from cycles"""
        improvements = []
        
        for cycle in cycles:
            for critique in cycle.critiques:
                improvements.extend(critique.suggestions)
        
        return list(set(improvements))  # Unique improvements
    
    def _update_stats(
        self,
        result: ReflectionResult,
        strategy: ReflectionStrategy
    ) -> None:
        """Update statistics"""
        self.stats['total_reflections'] += 1
        self.stats['total_cycles'] += result.total_iterations
        
        # Update convergence rate
        if result.converged:
            current_rate = self.stats['convergence_rate']
            total = self.stats['total_reflections']
            self.stats['convergence_rate'] = (current_rate * (total - 1) + 1) / total
        
        # Update average iterations
        self.stats['average_iterations'] = (
            self.stats['total_cycles'] / self.stats['total_reflections']
        )
        
        # Track by strategy
        strategy_key = strategy.value
        if strategy_key not in self.stats['by_strategy']:
            self.stats['by_strategy'][strategy_key] = {
                'count': 0,
                'converged': 0,
                'avg_iterations': 0.0
            }
        
        self.stats['by_strategy'][strategy_key]['count'] += 1
        if result.converged:
            self.stats['by_strategy'][strategy_key]['converged'] += 1
        
        # Update avg iterations for strategy
        strategy_stats = self.stats['by_strategy'][strategy_key]
        strategy_stats['avg_iterations'] = (
            (strategy_stats['avg_iterations'] * (strategy_stats['count'] - 1) +
             result.total_iterations) / strategy_stats['count']
        )
    
    # Default critic implementations
    
    def _accuracy_critic(
        self,
        output: str,
        context: Optional[str] = None
    ) -> CriticResponse:
        """Critique accuracy"""
        # Simplified scoring
        score = 0.75  # Mock score
        
        suggestions = []
        if len(output) < 50:
            suggestions.append("Provide more detailed explanation")
            score -= 0.1
        
        return CriticResponse(
            critic_type=CriticType.ACCURACY,
            score=max(0.0, min(1.0, score)),
            feedback="Output appears generally accurate",
            suggestions=suggestions
        )
    
    def _completeness_critic(
        self,
        output: str,
        context: Optional[str] = None
    ) -> CriticResponse:
        """Critique completeness"""
        score = 0.7
        suggestions = []
        
        # Check for common completeness indicators
        if '...' in output or 'etc' in output.lower():
            suggestions.append("Expand abbreviated sections")
            score -= 0.15
        
        if len(output) < 100:
            suggestions.append("Provide more comprehensive response")
            score -= 0.1
        
        return CriticResponse(
            critic_type=CriticType.COMPLETENESS,
            score=max(0.0, min(1.0, score)),
            feedback="Output completeness evaluation",
            suggestions=suggestions
        )
    
    def _clarity_critic(
        self,
        output: str,
        context: Optional[str] = None
    ) -> CriticResponse:
        """Critique clarity"""
        score = 0.8
        suggestions = []
        
        # Check sentence length
        sentences = output.split('.')
        avg_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
        
        if avg_length > 30:
            suggestions.append("Break down complex sentences")
            score -= 0.1
        
        return CriticResponse(
            critic_type=CriticType.CLARITY,
            score=max(0.0, min(1.0, score)),
            feedback="Clarity assessment",
            suggestions=suggestions
        )
    
    def _coherence_critic(
        self,
        output: str,
        context: Optional[str] = None
    ) -> CriticResponse:
        """Critique coherence"""
        score = 0.75
        suggestions = []
        
        # Check for basic structure
        paragraphs = output.split('\n\n')
        if len(paragraphs) < 2 and len(output) > 200:
            suggestions.append("Structure into paragraphs")
            score -= 0.1
        
        return CriticResponse(
            critic_type=CriticType.COHERENCE,
            score=max(0.0, min(1.0, score)),
            feedback="Coherence evaluation",
            suggestions=suggestions
        )
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute reflection and refinement"""
        action = inputs.get('action', 'reflect_and_refine')
        
        if action == 'reflect_and_refine':
            output = inputs.get('output', '')
            context = inputs.get('context')
            strategy = ReflectionStrategy[inputs.get('strategy', 'ITERATIVE_REFINEMENT')]
            
            result = self.reflect_and_refine(output, context, strategy)
            return {
                'result': result,
                'final_output': result.final_output,
                'converged': result.converged
            }
        
        elif action == 'critique':
            output = inputs.get('output', '')
            context = inputs.get('context')
            critiques = self.critique(output, context=context)
            
            return {
                'critiques': critiques,
                'average_score': sum(c.score for c in critiques) / len(critiques) if critiques else 0.0
            }
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'result': 'ReflectionResult',
            'final_output': 'str',
            'converged': 'bool',
            'critiques': 'List[CriticResponse]',
            'average_score': 'float',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_prompt_engineering(self, prompt_module) -> Dict[str, Any]:
        """Integration with Prompt Engineering"""
        return {
            'refine_prompt': lambda prompt: self.reflect_and_refine(
                prompt,
                context="Prompt quality improvement"
            ).final_output,
            'critique_prompt': lambda prompt: self.critique(prompt),
            'iterative_prompt_improvement': lambda prompt, iterations: self.reflect_and_refine(
                prompt,
                max_iterations=iterations
            ),
            'extract_prompt_suggestions': lambda result: result.improvements
        }
    
    def integrate_with_advanced_reasoning(self, reasoning_module) -> Dict[str, Any]:
        """Integration with Advanced Reasoning"""
        return {
            'refine_reasoning_chain': lambda chain: self.reflect_and_refine(
                str(chain),
                context="Reasoning chain quality"
            ),
            'validate_reasoning_steps': lambda steps: [
                self.critique(str(step)) for step in steps
            ],
            'improve_reasoning_quality': lambda reasoning: self.reflect_and_refine(
                reasoning,
                strategy=ReflectionStrategy.TARGETED_IMPROVEMENT
            ),
            'critique_logic': lambda logic: self.critique(
                logic,
                critic_types=[CriticType.COHERENCE, CriticType.ACCURACY]
            )
        }
    
    def integrate_with_agentic_workflows(self, agentic_module) -> Dict[str, Any]:
        """Integration with Agentic Workflows"""
        return {
            'refine_agent_output': lambda output: self.reflect_and_refine(output),
            'multi_perspective_review': lambda output: self.reflect_and_refine(
                output,
                strategy=ReflectionStrategy.MULTI_PERSPECTIVE
            ),
            'iterative_agent_improvement': lambda output, context: self.reflect_and_refine(
                output,
                context=context
            ),
            'track_agent_refinements': lambda result: result.cycles
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability"""
        return {
            'trace_refinement_cycles': lambda result: [
                observability_module.create_trace(f"cycle_{c.cycle_number}")
                for c in result.cycles
            ],
            'log_critiques': lambda critiques: [
                observability_module.log_event({
                    'type': 'critique',
                    'critic': c.critic_type.value,
                    'score': c.score
                })
                for c in critiques
            ],
            'track_convergence': lambda result: observability_module.record_metrics({
                'converged': result.converged,
                'iterations': result.total_iterations,
                'final_score': result.final_score
            }),
            'monitor_improvement': lambda: observability_module.record_metrics(self.stats)
        }
    
    def integrate_with_testing_evaluation(self, testing_module) -> Dict[str, Any]:
        """Integration with Testing & Evaluation"""
        return {
            'evaluate_refinement_quality': lambda result: {
                'improvement_delta': result.get_improvement_delta(),
                'converged': result.converged,
                'cycles': len(result.cycles)
            },
            'benchmark_critics': lambda outputs: [
                self.critique(output) for output in outputs
            ],
            'test_convergence_rate': lambda: self.stats['convergence_rate'],
            'validate_improvements': lambda result: len(result.improvements) > 0
        }
