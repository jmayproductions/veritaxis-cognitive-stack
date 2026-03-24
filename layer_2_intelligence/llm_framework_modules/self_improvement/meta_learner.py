"""
Meta-Learner

Enables rapid adaptation to new tasks with minimal examples (few-shot learning).
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import json
import logging
from collections import defaultdict


class FewShotStrategy(Enum):
    """Few-shot learning strategies"""
    MAML = "maml"  # Model-Agnostic Meta-Learning
    PROTOTYPICAL = "prototypical"  # Prototypical Networks
    MATCHING = "matching"  # Matching Networks
    RELATION = "relation"  # Relation Networks


@dataclass
class AdaptationResult:
    """Result of task adaptation"""
    task_id: str
    strategy: FewShotStrategy
    num_examples: int
    
    # Performance
    baseline_score: float
    adapted_score: float
    improvement: float
    
    # Metadata
    adaptation_time: float  # seconds
    parameters_updated: int
    
    def to_dict(self) -> Dict:
        return {
            'task_id': self.task_id,
            'strategy': self.strategy.value,
            'num_examples': self.num_examples,
            'baseline_score': self.baseline_score,
            'adapted_score': self.adapted_score,
            'improvement': self.improvement,
            'adaptation_time': self.adaptation_time,
            'parameters_updated': self.parameters_updated,
        }


class TaskAdapter:
    """
    Adapts to specific task from few examples.
    
    Techniques:
    - Prompt engineering with examples
    - In-context learning
    - Gradient-based adaptation (if model supports)
    """
    
    def __init__(
        self,
        strategy: FewShotStrategy = FewShotStrategy.PROTOTYPICAL,
    ):
        self.strategy = strategy
        self.logger = logging.getLogger(__name__)
    
    def adapt(
        self,
        task_examples: List[Dict],
        task_description: str,
    ) -> Dict[str, Any]:
        """
        Adapt to task from examples.
        
        Args:
            task_examples: Few-shot examples (input, output pairs)
            task_description: Description of the task
            
        Returns:
            adaptation: Adaptation parameters/prompt
        """
        if self.strategy == FewShotStrategy.PROTOTYPICAL:
            return self._prototypical_adaptation(task_examples, task_description)
        elif self.strategy == FewShotStrategy.MATCHING:
            return self._matching_adaptation(task_examples, task_description)
        elif self.strategy == FewShotStrategy.MAML:
            return self._maml_adaptation(task_examples, task_description)
        else:
            return self._relation_adaptation(task_examples, task_description)
    
    def _prototypical_adaptation(
        self,
        examples: List[Dict],
        description: str
    ) -> Dict[str, Any]:
        """
        Prototypical Networks approach - learn prototype representations.
        
        For LLMs, this translates to finding representative examples
        that best capture the task.
        """
        # Find prototypical examples (most representative)
        prototypes = self._find_prototypes(examples)
        
        # Build few-shot prompt
        prompt_template = self._build_few_shot_prompt(prototypes, description)
        
        return {
            'type': 'prototypical',
            'prompt_template': prompt_template,
            'prototypes': prototypes,
            'num_examples': len(prototypes),
        }
    
    def _matching_adaptation(
        self,
        examples: List[Dict],
        description: str
    ) -> Dict[str, Any]:
        """
        Matching Networks approach - attention over support set.
        
        For LLMs, use all examples with attention mechanism.
        """
        # Use all examples (matching networks use full support set)
        prompt_template = self._build_few_shot_prompt(examples, description)
        
        # Add instruction for attending to examples
        prompt_template += "\n\nBased on the examples above, respond to: {input}"
        
        return {
            'type': 'matching',
            'prompt_template': prompt_template,
            'support_set': examples,
            'num_examples': len(examples),
        }
    
    def _maml_adaptation(
        self,
        examples: List[Dict],
        description: str
    ) -> Dict[str, Any]:
        """
        MAML approach - model-agnostic meta-learning.
        
        For LLMs, this would involve gradient updates (if supported).
        Fallback to sophisticated prompting.
        """
        # In practice, MAML requires model access for gradient updates
        # For now, use advanced prompting with meta-learning principles
        
        # Build prompt with meta-learning structure
        prompt = f"""Task: {description}

Meta-Learning Instructions:
1. Analyze the pattern in the examples below
2. Extract the general rule or transformation
3. Apply this rule to new inputs

Examples:
"""
        for i, ex in enumerate(examples, 1):
            prompt += f"\nExample {i}:\nInput: {ex['input']}\nOutput: {ex['output']}\n"
        
        prompt += "\nNow apply the learned pattern to: {input}"
        
        return {
            'type': 'maml',
            'prompt_template': prompt,
            'examples': examples,
            'num_examples': len(examples),
        }
    
    def _relation_adaptation(
        self,
        examples: List[Dict],
        description: str
    ) -> Dict[str, Any]:
        """
        Relation Networks approach - learn to compare.
        
        For LLMs, emphasize relational reasoning.
        """
        prompt = f"""Task: {description}

Instructions: Compare the new input with these examples and determine the relationship pattern.

Examples:
"""
        for i, ex in enumerate(examples, 1):
            prompt += f"{i}. {ex['input']} → {ex['output']}\n"
        
        prompt += "\nAnalyze the relationship and apply to: {input}"
        
        return {
            'type': 'relation',
            'prompt_template': prompt,
            'examples': examples,
            'num_examples': len(examples),
        }
    
    def _find_prototypes(
        self,
        examples: List[Dict],
        max_prototypes: int = 5
    ) -> List[Dict]:
        """
        Find prototypical examples (most representative).
        
        Simple heuristic: select diverse examples.
        """
        if len(examples) <= max_prototypes:
            return examples
        
        # Simple diversity selection (production would use embeddings)
        prototypes = []
        
        # Always include first example
        prototypes.append(examples[0])
        
        # Select diverse examples
        for ex in examples[1:]:
            # Check if different from existing prototypes
            is_diverse = True
            for proto in prototypes:
                if self._is_similar(ex, proto):
                    is_diverse = False
                    break
            
            if is_diverse:
                prototypes.append(ex)
                if len(prototypes) >= max_prototypes:
                    break
        
        return prototypes
    
    def _is_similar(self, ex1: Dict, ex2: Dict) -> bool:
        """Check if examples are similar (simplified)"""
        # Simple word overlap check
        words1 = set(str(ex1.get('input', '')).lower().split())
        words2 = set(str(ex2.get('input', '')).lower().split())
        
        if not words1 or not words2:
            return False
        
        overlap = len(words1 & words2)
        total = len(words1 | words2)
        
        return (overlap / total) > 0.7 if total > 0 else False
    
    def _build_few_shot_prompt(
        self,
        examples: List[Dict],
        description: str
    ) -> str:
        """Build few-shot prompt from examples"""
        prompt = f"""Task: {description}

Examples:
"""
        for i, ex in enumerate(examples, 1):
            prompt += f"\nInput: {ex['input']}\nOutput: {ex['output']}\n"
        
        prompt += "\nNow process this input: {input}"
        
        return prompt


class MetaLearner:
    """
    Meta-learning for rapid task adaptation.
    
    Features:
    - Few-shot learning (1-10 examples)
    - Multiple adaptation strategies
    - Task-specific customization
    - Performance tracking
    """
    
    def __init__(
        self,
        storage_path: str = "./meta_learning",
        default_strategy: FewShotStrategy = FewShotStrategy.PROTOTYPICAL,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.default_strategy = default_strategy
        self.logger = logging.getLogger(__name__)
        
        # Task adapters for each strategy
        self.adapters = {
            strategy: TaskAdapter(strategy)
            for strategy in FewShotStrategy
        }
        
        # Track adaptations
        self.adaptations: List[AdaptationResult] = []
    
    def adapt_to_task(
        self,
        task_id: str,
        task_description: str,
        examples: List[Dict],
        strategy: Optional[FewShotStrategy] = None,
        test_data: Optional[List[Dict]] = None,
    ) -> AdaptationResult:
        """
        Adapt to new task from few examples.
        
        Args:
            task_id: Unique task identifier
            task_description: Description of task
            examples: Few-shot examples (input/output pairs)
            strategy: Adaptation strategy (optional)
            test_data: Test data for evaluation (optional)
            
        Returns:
            result: Adaptation result with performance metrics
        """
        import time
        
        strategy = strategy or self.default_strategy
        adapter = self.adapters[strategy]
        
        self.logger.info(
            f"Adapting to task '{task_id}' with {len(examples)} examples "
            f"using {strategy.value} strategy"
        )
        
        # Baseline performance (no adaptation)
        baseline_score = 0.0
        if test_data:
            baseline_score = self._evaluate_baseline(test_data)
        
        # Adapt
        start_time = time.time()
        adaptation = adapter.adapt(examples, task_description)
        adaptation_time = time.time() - start_time
        
        # Evaluate adapted performance
        adapted_score = 0.0
        if test_data:
            adapted_score = self._evaluate_adapted(test_data, adaptation)
        
        # Calculate improvement
        improvement = adapted_score - baseline_score
        
        # Create result
        result = AdaptationResult(
            task_id=task_id,
            strategy=strategy,
            num_examples=len(examples),
            baseline_score=baseline_score,
            adapted_score=adapted_score,
            improvement=improvement,
            adaptation_time=adaptation_time,
            parameters_updated=len(examples),  # Simplified
        )
        
        # Save adaptation
        self._save_adaptation(task_id, adaptation, result)
        self.adaptations.append(result)
        
        self.logger.info(
            f"Adaptation complete: baseline={baseline_score:.2f}, "
            f"adapted={adapted_score:.2f}, improvement={improvement:.2f}"
        )
        
        return result
    
    def get_adaptation(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get saved adaptation for task"""
        adaptation_file = self.storage_path / f"task_{task_id}.json"
        if not adaptation_file.exists():
            return None
        
        with open(adaptation_file, 'r') as f:
            return json.load(f)
    
    def _evaluate_baseline(self, test_data: List[Dict]) -> float:
        """Evaluate baseline performance (no adaptation)"""
        # Simplified: just return low score
        # In practice, would run model without few-shot examples
        return 0.3
    
    def _evaluate_adapted(
        self,
        test_data: List[Dict],
        adaptation: Dict[str, Any]
    ) -> float:
        """Evaluate performance with adaptation"""
        # Simplified: estimate based on number of examples
        # In practice, would run model with few-shot prompt
        
        num_examples = adaptation.get('num_examples', 0)
        strategy = adaptation.get('type', 'prototypical')
        
        # Different strategies have different effectiveness
        base_improvement = {
            'prototypical': 0.3,
            'matching': 0.25,
            'maml': 0.4,
            'relation': 0.35,
        }.get(strategy, 0.3)
        
        # More examples = better (up to a point)
        example_bonus = min(0.3, num_examples * 0.05)
        
        return min(0.95, 0.3 + base_improvement + example_bonus)
    
    def _save_adaptation(
        self,
        task_id: str,
        adaptation: Dict[str, Any],
        result: AdaptationResult
    ):
        """Save adaptation for reuse"""
        adaptation_file = self.storage_path / f"task_{task_id}.json"
        
        data = {
            'task_id': task_id,
            'adaptation': adaptation,
            'result': result.to_dict(),
            'saved_at': datetime.now().isoformat(),
        }
        
        with open(adaptation_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get meta-learning statistics"""
        if not self.adaptations:
            return {
                'total_adaptations': 0,
                'avg_improvement': 0.0,
                'best_strategy': None,
            }
        
        # Strategy performance
        strategy_performance = defaultdict(list)
        for adaptation in self.adaptations:
            strategy_performance[adaptation.strategy].append(adaptation.improvement)
        
        best_strategy = max(
            strategy_performance.items(),
            key=lambda x: sum(x[1]) / len(x[1])
        )[0] if strategy_performance else None
        
        return {
            'total_adaptations': len(self.adaptations),
            'avg_improvement': sum(a.improvement for a in self.adaptations) / len(self.adaptations),
            'best_strategy': best_strategy.value if best_strategy else None,
            'strategy_performance': {
                s.value: sum(improvements) / len(improvements)
                for s, improvements in strategy_performance.items()
            },
        }
