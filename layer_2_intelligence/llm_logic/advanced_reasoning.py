"""
Module 29: Advanced Reasoning Orchestration
Extracted from: Building LLMs for Production (Bouchard, 2024)

Key capabilities:
- Chain-of-thought (CoT) prompting with verification
- Self-consistency sampling and ensemble reasoning
- Tree-of-thoughts exploration with backtracking
- Reflection and self-critique loops
- Multi-step reasoning decomposition
- Reasoning path validation and scoring

Integration points:
- PromptEngineering: CoT prompt templates
- AgenticWorkflows: Reasoning as agent actions
- GroundingVerification: Reasoning step validation
- AdvancedMemory: Reasoning path caching
- StructuredQuery: Logical reasoning composition
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Set
from datetime import datetime
from collections import defaultdict
import hashlib
import random

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from base_module import BaseModule
    except ImportError:
        try:
            from core.intelligence.base_module import BaseModule
        except ImportError:
            # Fallback - create a stub that properly inherits from object
            class BaseModule:
                """Fallback BaseModule"""
                def __init__(self, name: str, version: str = "1.0.0", category: str = "general"):
                    self.name = name
                    self.version = version
                    self.category = category


class ReasoningStrategy(Enum):
    """Reasoning strategies for complex problem solving"""
    CHAIN_OF_THOUGHT = "chain_of_thought"
    SELF_CONSISTENCY = "self_consistency"
    TREE_OF_THOUGHTS = "tree_of_thoughts"
    REFLECTION = "reflection"
    DECOMPOSITION = "decomposition"
    DEBATE = "debate"
    VERIFY_THEN_SOLVE = "verify_then_solve"


class ReasoningStepType(Enum):
    """Types of reasoning steps"""
    ANALYSIS = "analysis"
    INFERENCE = "inference"
    CALCULATION = "calculation"
    LOOKUP = "lookup"
    DECOMPOSITION = "decomposition"
    SYNTHESIS = "synthesis"
    VERIFICATION = "verification"
    REFLECTION = "reflection"


class ConfidenceScore(Enum):
    """Confidence levels for reasoning steps"""
    VERY_HIGH = "very_high"  # >0.9
    HIGH = "high"            # 0.7-0.9
    MEDIUM = "medium"        # 0.4-0.7
    LOW = "low"              # 0.2-0.4
    VERY_LOW = "very_low"    # <0.2


class ValidationStatus(Enum):
    """Validation status for reasoning paths"""
    VALID = "valid"
    INVALID = "invalid"
    INCONSISTENT = "inconsistent"
    INCOMPLETE = "incomplete"
    PENDING = "pending"


@dataclass
class ReasoningStep:
    """Single step in reasoning chain"""
    step_id: str
    step_number: int
    step_type: ReasoningStepType
    thought: str
    conclusion: str
    confidence: float
    dependencies: List[str]
    alternatives: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.step_id,
            'number': self.step_number,
            'type': self.step_type.value,
            'thought': self.thought,
            'conclusion': self.conclusion,
            'confidence': round(self.confidence, 3),
            'dependencies': self.dependencies
        }


@dataclass
class ReasoningPath:
    """Complete reasoning path from problem to solution"""
    path_id: str
    problem: str
    steps: List[ReasoningStep]
    final_answer: str
    total_confidence: float
    is_valid: bool
    validation_notes: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.path_id,
            'problem': self.problem,
            'steps': [s.to_dict() for s in self.steps],
            'answer': self.final_answer,
            'confidence': round(self.total_confidence, 3),
            'valid': self.is_valid,
            'validation': self.validation_notes
        }


@dataclass
class ThoughtNode:
    """Node in tree-of-thoughts exploration"""
    node_id: str
    depth: int
    thought: str
    parent_id: Optional[str]
    children_ids: List[str]
    value_score: float
    is_terminal: bool
    is_pruned: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.node_id,
            'depth': self.depth,
            'thought': self.thought,
            'parent': self.parent_id,
            'children': self.children_ids,
            'score': round(self.value_score, 3),
            'terminal': self.is_terminal,
            'pruned': self.is_pruned
        }


@dataclass
class ReflectionCycle:
    """Reflection and critique cycle"""
    cycle_id: str
    cycle_number: int
    initial_answer: str
    critique: str
    improvements: List[str]
    revised_answer: str
    improvement_score: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'cycle': self.cycle_number,
            'initial': self.initial_answer,
            'critique': self.critique,
            'improvements': self.improvements,
            'revised': self.revised_answer,
            'improvement': round(self.improvement_score, 3)
        }


@dataclass
class ConsensusResult:
    """Result from self-consistency ensemble"""
    problem: str
    candidate_answers: List[str]
    reasoning_paths: List[ReasoningPath]
    consensus_answer: str
    agreement_score: float
    majority_count: int
    total_samples: int


class AdvancedReasoningModule(BaseModule):
    """
    Advanced Reasoning Orchestration Module
    
    Implements sophisticated reasoning strategies for complex problem solving:
    - Chain-of-thought with verification
    - Self-consistency sampling
    - Tree-of-thoughts exploration
    - Reflection and self-critique
    - Multi-step decomposition
    
    Pattern from PDF: "Advanced reasoning improves accuracy on complex tasks by 40-60%"
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        config = config or {}
        super().__init__(
            name="AdvancedReasoningModule",
            version=config.get('version', '1.0.0'),
            category="llm_logic"
        )
        self.required_inputs = ["problem"]
        
        # Configuration
        self.default_strategy = ReasoningStrategy[
            config.get('default_strategy', 'CHAIN_OF_THOUGHT')
        ]
        self.max_reasoning_steps = config.get('max_reasoning_steps', 10)
        self.min_confidence = config.get('min_confidence', 0.5)
        self.enable_verification = config.get('enable_verification', True)
        
        # Self-consistency configuration
        self.num_samples = config.get('num_samples', 5)
        self.temperature = config.get('temperature', 0.7)
        
        # Tree-of-thoughts configuration
        self.branching_factor = config.get('branching_factor', 3)
        self.max_depth = config.get('max_depth', 5)
        self.pruning_threshold = config.get('pruning_threshold', 0.3)
        
        # Reflection configuration
        self.max_reflection_cycles = config.get('max_reflection_cycles', 3)
        self.improvement_threshold = config.get('improvement_threshold', 0.1)
        
        # Storage
        self.reasoning_history: List[ReasoningPath] = []
        self.thought_trees: Dict[str, List[ThoughtNode]] = {}
        self.reflection_records: List[ReflectionCycle] = []
        
        # Statistics
        self.stats = {
            'total_problems': 0,
            'total_reasoning_steps': 0,
            'avg_steps_per_problem': 0.0,
            'avg_confidence': 0.0,
            'successful_validations': 0,
            'failed_validations': 0,
            'strategy_usage': defaultdict(int),
            'avg_reflection_cycles': 0.0
        }
    
    # ========================================================================
    # CHAIN-OF-THOUGHT REASONING
    # ========================================================================
    
    def chain_of_thought(
        self,
        problem: str,
        context: Optional[str] = None
    ) -> ReasoningPath:
        """
        Generate chain-of-thought reasoning
        
        Pattern from PDF: "CoT prompting improves reasoning on complex problems"
        """
        steps: List[ReasoningStep] = []
        current_thought = problem
        
        # Generate reasoning steps
        for step_num in range(1, self.max_reasoning_steps + 1):
            step = self._generate_reasoning_step(
                current_thought, step_num, context, steps
            )
            steps.append(step)
            
            # Check if we reached conclusion
            if self._is_conclusive(step.conclusion):
                break
            
            current_thought = step.conclusion
        
        # Extract final answer
        final_answer = steps[-1].conclusion if steps else "No conclusion reached"
        
        # Calculate overall confidence
        if steps:
            total_confidence = sum(s.confidence for s in steps) / len(steps)
        else:
            total_confidence = 0.0
        
        # Validate reasoning path
        is_valid, validation_notes = self._validate_reasoning_path(steps)
        
        path = ReasoningPath(
            path_id=self._generate_path_id(problem),
            problem=problem,
            steps=steps,
            final_answer=final_answer,
            total_confidence=total_confidence,
            is_valid=is_valid,
            validation_notes=validation_notes
        )
        
        self.reasoning_history.append(path)
        self.stats['total_problems'] += 1
        self.stats['total_reasoning_steps'] += len(steps)
        self.stats['strategy_usage'][ReasoningStrategy.CHAIN_OF_THOUGHT.value] += 1
        
        self._update_stats()
        
        return path
    
    def _generate_reasoning_step(
        self,
        thought: str,
        step_num: int,
        context: Optional[str],
        previous_steps: List[ReasoningStep]
    ) -> ReasoningStep:
        """Generate single reasoning step"""
        # Determine step type
        step_type = self._classify_step_type(thought, step_num)
        
        # Generate thought process (simulated - would use LLM in production)
        thought_text = self._simulate_thought_process(thought, step_type, context)
        
        # Generate conclusion
        conclusion = self._simulate_conclusion(thought_text, step_type)
        
        # Estimate confidence
        confidence = self._estimate_step_confidence(
            thought_text, conclusion, step_type, previous_steps
        )
        
        # Identify dependencies
        dependencies = [s.step_id for s in previous_steps[-2:]] if previous_steps else []
        
        step = ReasoningStep(
            step_id=f"step_{step_num}_{hashlib.md5(thought.encode()).hexdigest()[:8]}",
            step_number=step_num,
            step_type=step_type,
            thought=thought_text,
            conclusion=conclusion,
            confidence=confidence,
            dependencies=dependencies
        )
        
        return step
    
    def _classify_step_type(self, thought: str, step_num: int) -> ReasoningStepType:
        """Classify reasoning step type"""
        thought_lower = thought.lower()
        
        if step_num == 1:
            return ReasoningStepType.ANALYSIS
        elif any(word in thought_lower for word in ['calculate', 'compute', 'sum', 'multiply']):
            return ReasoningStepType.CALCULATION
        elif any(word in thought_lower for word in ['break down', 'decompose', 'split']):
            return ReasoningStepType.DECOMPOSITION
        elif any(word in thought_lower for word in ['combine', 'integrate', 'synthesize']):
            return ReasoningStepType.SYNTHESIS
        elif any(word in thought_lower for word in ['verify', 'check', 'validate']):
            return ReasoningStepType.VERIFICATION
        elif any(word in thought_lower for word in ['therefore', 'thus', 'conclude']):
            return ReasoningStepType.INFERENCE
        else:
            return ReasoningStepType.ANALYSIS
    
    def _simulate_thought_process(
        self,
        thought: str,
        step_type: ReasoningStepType,
        context: Optional[str]
    ) -> str:
        """Simulate LLM thought process"""
        templates = {
            ReasoningStepType.ANALYSIS: f"Let me analyze this: {thought[:100]}...",
            ReasoningStepType.CALCULATION: f"Computing: {thought[:80]}...",
            ReasoningStepType.DECOMPOSITION: f"Breaking down into: {thought[:80]}...",
            ReasoningStepType.SYNTHESIS: f"Combining insights: {thought[:80]}...",
            ReasoningStepType.VERIFICATION: f"Verifying: {thought[:80]}...",
            ReasoningStepType.INFERENCE: f"Therefore: {thought[:80]}..."
        }
        return templates.get(step_type, f"Reasoning: {thought[:100]}...")
    
    def _simulate_conclusion(self, thought: str, step_type: ReasoningStepType) -> str:
        """Simulate step conclusion"""
        return f"Step conclusion based on {step_type.value}"
    
    def _estimate_step_confidence(
        self,
        thought: str,
        conclusion: str,
        step_type: ReasoningStepType,
        previous_steps: List[ReasoningStep]
    ) -> float:
        """Estimate confidence in reasoning step"""
        base_confidence = 0.7
        
        # Adjust based on step type
        if step_type == ReasoningStepType.CALCULATION:
            base_confidence = 0.9
        elif step_type == ReasoningStepType.VERIFICATION:
            base_confidence = 0.85
        elif step_type == ReasoningStepType.INFERENCE:
            base_confidence = 0.6
        
        # Adjust based on consistency with previous steps
        if previous_steps:
            avg_prev = sum(s.confidence for s in previous_steps) / len(previous_steps)
            base_confidence = (base_confidence + avg_prev) / 2
        
        return min(0.95, base_confidence)
    
    def _is_conclusive(self, conclusion: str) -> bool:
        """Check if step reaches a conclusion"""
        conclusive_markers = [
            'therefore', 'thus', 'final answer', 'conclusion',
            'result is', 'answer is', 'solution is'
        ]
        return any(marker in conclusion.lower() for marker in conclusive_markers)
    
    def _validate_reasoning_path(
        self,
        steps: List[ReasoningStep]
    ) -> Tuple[bool, List[str]]:
        """Validate coherence of reasoning path"""
        notes = []
        is_valid = True
        
        if not steps:
            return False, ["No reasoning steps generated"]
        
        # Check minimum confidence
        low_confidence_steps = [s for s in steps if s.confidence < self.min_confidence]
        if low_confidence_steps:
            notes.append(f"{len(low_confidence_steps)} steps below confidence threshold")
            is_valid = False
        
        # Check for logical flow
        for i, step in enumerate(steps[1:], 1):
            if not step.dependencies:
                notes.append(f"Step {i} has no dependencies")
        
        # Check for conclusion
        if not self._is_conclusive(steps[-1].conclusion):
            notes.append("Final step does not contain conclusive answer")
            is_valid = False
        
        if is_valid:
            notes.append("Reasoning path is coherent and valid")
        
        return is_valid, notes
    
    # ========================================================================
    # SELF-CONSISTENCY
    # ========================================================================
    
    def self_consistency(
        self,
        problem: str,
        num_samples: Optional[int] = None
    ) -> ConsensusResult:
        """
        Generate multiple reasoning paths and find consensus
        
        Pattern from PDF: "Self-consistency improves accuracy through ensemble reasoning"
        """
        num_samples = num_samples or self.num_samples
        paths: List[ReasoningPath] = []
        answers: List[str] = []
        
        # Generate multiple reasoning paths
        for i in range(num_samples):
            # Add temperature variation (simulated)
            path = self.chain_of_thought(problem)
            paths.append(path)
            answers.append(path.final_answer)
        
        # Find consensus answer
        answer_counts = defaultdict(int)
        for answer in answers:
            normalized = answer.strip().lower()
            answer_counts[normalized] += 1
        
        # Get majority answer
        if answer_counts:
            consensus_answer = max(answer_counts, key=answer_counts.get)
            majority_count = answer_counts[consensus_answer]
            agreement_score = majority_count / num_samples
        else:
            consensus_answer = "No consensus"
            majority_count = 0
            agreement_score = 0.0
        
        result = ConsensusResult(
            problem=problem,
            candidate_answers=list(set(answers)),
            reasoning_paths=paths,
            consensus_answer=consensus_answer,
            agreement_score=agreement_score,
            majority_count=majority_count,
            total_samples=num_samples
        )
        
        self.stats['strategy_usage'][ReasoningStrategy.SELF_CONSISTENCY.value] += 1
        
        return result
    
    # ========================================================================
    # TREE-OF-THOUGHTS
    # ========================================================================
    
    def tree_of_thoughts(
        self,
        problem: str,
        max_depth: Optional[int] = None
    ) -> Tuple[List[ThoughtNode], str]:
        """
        Explore multiple reasoning paths using tree search
        
        Pattern from PDF: "Tree-of-thoughts enables exploration of reasoning alternatives"
        """
        max_depth = max_depth or self.max_depth
        tree_id = self._generate_tree_id(problem)
        
        # Initialize root node
        root = ThoughtNode(
            node_id="root",
            depth=0,
            thought=problem,
            parent_id=None,
            children_ids=[],
            value_score=0.5,
            is_terminal=False
        )
        
        nodes = [root]
        frontier = [root]
        
        # Expand tree breadth-first
        while frontier and len(nodes) < 100:  # Limit total nodes
            current = frontier.pop(0)
            
            # Skip if max depth reached
            if current.depth >= max_depth:
                current.is_terminal = True
                continue
            
            # Skip if pruned
            if current.is_pruned:
                continue
            
            # Generate child thoughts
            children = self._generate_child_thoughts(current, self.branching_factor)
            
            for child in children:
                nodes.append(child)
                current.children_ids.append(child.node_id)
                
                # Prune low-value branches
                if child.value_score < self.pruning_threshold:
                    child.is_pruned = True
                else:
                    frontier.append(child)
        
        # Find best terminal node
        terminal_nodes = [n for n in nodes if n.is_terminal and not n.is_pruned]
        if terminal_nodes:
            best_node = max(terminal_nodes, key=lambda n: n.value_score)
            best_answer = best_node.thought
        else:
            best_answer = "No solution found"
        
        self.thought_trees[tree_id] = nodes
        self.stats['strategy_usage'][ReasoningStrategy.TREE_OF_THOUGHTS.value] += 1
        
        return nodes, best_answer
    
    def _generate_child_thoughts(
        self,
        parent: ThoughtNode,
        num_children: int
    ) -> List[ThoughtNode]:
        """Generate child thought nodes"""
        children = []
        
        for i in range(num_children):
            child_id = f"{parent.node_id}_child_{i}"
            
            # Simulate thought generation
            thought = f"Alternative {i+1} for: {parent.thought[:50]}..."
            
            # Evaluate thought value
            value = self._evaluate_thought_value(thought, parent.depth + 1)
            
            # Check if terminal
            is_terminal = (parent.depth + 1 >= self.max_depth - 1) or random.random() < 0.2
            
            child = ThoughtNode(
                node_id=child_id,
                depth=parent.depth + 1,
                thought=thought,
                parent_id=parent.node_id,
                children_ids=[],
                value_score=value,
                is_terminal=is_terminal
            )
            
            children.append(child)
        
        return children
    
    def _evaluate_thought_value(self, thought: str, depth: int) -> float:
        """Evaluate value/promise of a thought"""
        # Simulated evaluation (would use LLM in production)
        base_value = 0.6
        
        # Penalize deep thoughts slightly
        depth_penalty = depth * 0.05
        
        # Bonus for conclusive language
        if any(word in thought.lower() for word in ['therefore', 'solution', 'answer']):
            base_value += 0.2
        
        return max(0.1, min(1.0, base_value - depth_penalty))
    
    def _generate_tree_id(self, problem: str) -> str:
        """Generate unique tree ID"""
        hash_obj = hashlib.md5(problem.encode())
        return f"tree_{hash_obj.hexdigest()[:12]}"
    
    # ========================================================================
    # REFLECTION
    # ========================================================================
    
    def reflection_loop(
        self,
        problem: str,
        initial_answer: str,
        max_cycles: Optional[int] = None
    ) -> List[ReflectionCycle]:
        """
        Iterative reflection and improvement
        
        Pattern from PDF: "Reflection improves answer quality through self-critique"
        """
        max_cycles = max_cycles or self.max_reflection_cycles
        cycles: List[ReflectionCycle] = []
        
        current_answer = initial_answer
        
        for cycle_num in range(1, max_cycles + 1):
            # Generate critique
            critique = self._generate_critique(problem, current_answer)
            
            # Identify improvements
            improvements = self._identify_improvements(critique)
            
            # Generate revised answer
            revised_answer = self._revise_answer(
                current_answer, improvements
            )
            
            # Score improvement
            improvement_score = self._score_improvement(
                current_answer, revised_answer
            )
            
            cycle = ReflectionCycle(
                cycle_id=f"reflection_{cycle_num}",
                cycle_number=cycle_num,
                initial_answer=current_answer,
                critique=critique,
                improvements=improvements,
                revised_answer=revised_answer,
                improvement_score=improvement_score
            )
            
            cycles.append(cycle)
            self.reflection_records.append(cycle)
            
            # Check if improvement is significant
            if improvement_score < self.improvement_threshold:
                break
            
            current_answer = revised_answer
        
        self.stats['strategy_usage'][ReasoningStrategy.REFLECTION.value] += 1
        
        # Update average reflection cycles
        prev_avg = self.stats['avg_reflection_cycles']
        total = self.stats['strategy_usage'][ReasoningStrategy.REFLECTION.value]
        self.stats['avg_reflection_cycles'] = (
            (prev_avg * (total - 1) + len(cycles)) / total
        )
        
        return cycles
    
    def _generate_critique(self, problem: str, answer: str) -> str:
        """Generate critique of answer"""
        # Simulated critique (would use LLM in production)
        critiques = [
            "Answer lacks specific details",
            "Reasoning could be more explicit",
            "Consider alternative approaches",
            "Verify assumptions made"
        ]
        return random.choice(critiques)
    
    def _identify_improvements(self, critique: str) -> List[str]:
        """Identify specific improvements from critique"""
        improvements = [
            "Add more specific examples",
            "Clarify reasoning steps",
            "Address edge cases",
            "Provide supporting evidence"
        ]
        return improvements[:2]  # Return subset
    
    def _revise_answer(self, answer: str, improvements: List[str]) -> str:
        """Revise answer based on improvements"""
        revision_note = " | ".join(improvements)
        return f"{answer} [Improved: {revision_note}]"
    
    def _score_improvement(self, original: str, revised: str) -> float:
        """Score improvement from original to revised"""
        # Simple heuristic: longer = more detail
        length_ratio = len(revised) / max(len(original), 1)
        return min(0.5, (length_ratio - 1.0) * 2)
    
    # ========================================================================
    # DECOMPOSITION
    # ========================================================================
    
    def decompose_problem(
        self,
        problem: str
    ) -> Tuple[List[str], str]:
        """
        Decompose complex problem into subproblems
        
        Pattern from PDF: "Problem decomposition enables solving complex tasks"
        """
        # Identify if problem is complex enough to decompose
        if len(problem.split()) < 15:
            return [problem], problem
        
        # Decompose into subproblems
        subproblems = self._generate_subproblems(problem)
        
        # Solve each subproblem
        subresults = []
        for subproblem in subproblems:
            path = self.chain_of_thought(subproblem)
            subresults.append(path.final_answer)
        
        # Synthesize final answer
        final_answer = self._synthesize_subresults(problem, subresults)
        
        self.stats['strategy_usage'][ReasoningStrategy.DECOMPOSITION.value] += 1
        
        return subproblems, final_answer
    
    def _generate_subproblems(self, problem: str) -> List[str]:
        """Break problem into subproblems"""
        # Simulated decomposition (would use LLM)
        sentences = problem.split('.')
        subproblems = [s.strip() + '?' for s in sentences if s.strip()]
        return subproblems[:3]  # Limit to 3 subproblems
    
    def _synthesize_subresults(
        self,
        original_problem: str,
        subresults: List[str]
    ) -> str:
        """Combine subproblem results"""
        combined = " | ".join(subresults)
        return f"Synthesis of {len(subresults)} subproblems: {combined}"
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def _generate_path_id(self, problem: str) -> str:
        """Generate unique path ID"""
        timestamp = datetime.now().isoformat()
        hash_input = f"{problem}_{timestamp}"
        hash_obj = hashlib.md5(hash_input.encode())
        return f"path_{hash_obj.hexdigest()[:12]}"
    
    def _update_stats(self):
        """Update aggregate statistics"""
        if self.reasoning_history:
            total_steps = sum(len(p.steps) for p in self.reasoning_history)
            self.stats['avg_steps_per_problem'] = total_steps / len(self.reasoning_history)
            
            total_confidence = sum(p.total_confidence for p in self.reasoning_history)
            self.stats['avg_confidence'] = total_confidence / len(self.reasoning_history)
            
            self.stats['successful_validations'] = sum(
                1 for p in self.reasoning_history if p.is_valid
            )
            self.stats['failed_validations'] = len(self.reasoning_history) - self.stats['successful_validations']
    
    # ========================================================================
    # EXECUTION
    # ========================================================================
    
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute reasoning with selected strategy"""
        strategy = ReasoningStrategy[inputs.get('strategy', self.default_strategy.value).upper()]
        problem = inputs.get('problem', '')
        
        if not problem:
            return self.format_output({'error': 'problem required'}, status='error')
        
        if strategy == ReasoningStrategy.CHAIN_OF_THOUGHT:
            path = self.chain_of_thought(problem)
            return self.format_output({
                'strategy': strategy.value,
                'path': path.to_dict()
            })
        
        elif strategy == ReasoningStrategy.SELF_CONSISTENCY:
            num_samples = inputs.get('num_samples', self.num_samples)
            result = self.self_consistency(problem, num_samples)
            return self.format_output({
                'strategy': strategy.value,
                'consensus_answer': result.consensus_answer,
                'agreement_score': round(result.agreement_score, 3),
                'samples': result.total_samples,
                'candidates': result.candidate_answers
            })
        
        elif strategy == ReasoningStrategy.TREE_OF_THOUGHTS:
            nodes, answer = self.tree_of_thoughts(problem)
            return self.format_output({
                'strategy': strategy.value,
                'answer': answer,
                'nodes_explored': len(nodes),
                'tree': [n.to_dict() for n in nodes[:10]]  # Limit output
            })
        
        elif strategy == ReasoningStrategy.REFLECTION:
            initial_answer = inputs.get('initial_answer', 'Initial attempt')
            cycles = self.reflection_loop(problem, initial_answer)
            return self.format_output({
                'strategy': strategy.value,
                'cycles': [c.to_dict() for c in cycles],
                'final_answer': cycles[-1].revised_answer if cycles else initial_answer
            })
        
        elif strategy == ReasoningStrategy.DECOMPOSITION:
            subproblems, answer = self.decompose_problem(problem)
            return self.format_output({
                'strategy': strategy.value,
                'subproblems': subproblems,
                'answer': answer
            })
        
        else:
            # Default to chain-of-thought
            path = self.chain_of_thought(problem)
            return self.format_output({
                'strategy': 'chain_of_thought',
                'path': path.to_dict()
            })
    
    def get_output_schema(self) -> Dict[str, Any]:
        return {
            'chain_of_thought': {
                'path': 'dict',
                'steps': 'list',
                'answer': 'str'
            },
            'self_consistency': {
                'consensus_answer': 'str',
                'agreement_score': 'float'
            },
            'tree_of_thoughts': {
                'answer': 'str',
                'nodes_explored': 'int'
            }
        }
    
    # ========================================================================
    # CROSS-MODULE INTEGRATIONS
    # ========================================================================
    
    def integrate_with_prompt_engineering(self) -> Dict[str, Any]:
        """Integration with prompt engineering"""
        return {
            'integration': 'prompt_engineering',
            'handoff': 'PromptEngineeringModule provides CoT prompt templates',
            'benefits': [
                'Optimized reasoning prompts',
                'Few-shot CoT examples',
                'Strategy-specific templates'
            ]
        }
    
    def integrate_with_agentic_workflows(self) -> Dict[str, Any]:
        """Integration with agentic workflows"""
        return {
            'integration': 'agentic_workflows',
            'handoff': 'Reasoning steps mapped to agent actions',
            'benefits': [
                'Reasoning-aware planning',
                'Multi-step action orchestration',
                'Reflection in agent loops'
            ]
        }
    
    def integrate_with_grounding_verification(self) -> Dict[str, Any]:
        """Integration with grounding verification"""
        return {
            'integration': 'grounding_verification',
            'handoff': 'GroundingVerificationModule validates reasoning steps',
            'benefits': [
                'Step-level fact checking',
                'Reasoning path validation',
                'Confidence calibration'
            ]
        }
    
    def integrate_with_advanced_memory(self) -> Dict[str, Any]:
        """Integration with advanced memory"""
        return {
            'integration': 'advanced_memory',
            'handoff': 'AdvancedMemoryModule caches reasoning paths',
            'benefits': [
                'Reasoning path reuse',
                'Episodic reasoning memory',
                'Strategy pattern learning'
            ]
        }
    
    def integrate_with_structured_query(self) -> Dict[str, Any]:
        """Integration with structured query"""
        return {
            'integration': 'structured_query',
            'handoff': 'StructuredQueryModule composes logical reasoning',
            'benefits': [
                'Formal logic integration',
                'Query-based reasoning',
                'Structured decomposition'
            ]
        }


__all__ = [
    'AdvancedReasoningModule',
    'ReasoningStrategy',
    'ReasoningStepType',
    'ConfidenceScore',
    'ValidationStatus',
    'ReasoningStep',
    'ReasoningPath',
    'ThoughtNode',
    'ReflectionCycle',
    'ConsensusResult'
]
