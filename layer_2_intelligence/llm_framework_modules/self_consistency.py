"""
ðŸŒ³ Module 192: Self-Consistency & Tree of Thoughts
Advanced multi-path reasoning with voting and exploration

Based on: 
- Singh B. "Building Applications with Large Language Models" (2024) - Chapter 6
- "Tree of Thoughts: Deliberate Problem Solving with Large Language Models" (Yao et al.)

Key Capabilities:
- Self-consistency CoT with majority voting
- Tree of Thoughts branching and exploration
- Multi-path reasoning generation
- Branch evaluation and pruning
- Best-path selection and answer synthesis
- Confidence aggregation across paths
- Reasoning diversity scoring

Techniques:
1. Self-Consistency CoT: Generate N reasoning paths, vote on answer
2. Tree of Thoughts: Explore reasoning tree, evaluate branches, select best
3. Beam Search: Keep top-K branches at each step
4. Monte Carlo Sampling: Random exploration with backtracking
5. Majority Voting: Aggregate across multiple reasoning paths

Integration Points:
- PromptEngineering: CoT prompt augmentation
- QueryDecomposition: Sub-question exploration
- AdvancedEval: Path quality evaluation
- AgenticWorkflows: Multi-step reasoning orchestration
"""

from __future__ import annotations

import asyncio
import logging
import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Set, Callable
from collections import Counter, defaultdict
import statistics

try:
    from core.base_module import BaseModule
except ImportError:
    # Standalone testing
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}

logger = logging.getLogger(__name__)


class ReasoningStrategy(Enum):
    """Reasoning exploration strategies"""
    SELF_CONSISTENCY = "self_consistency"  # Generate N paths, vote
    TREE_OF_THOUGHTS = "tree_of_thoughts"  # Explore reasoning tree
    BEAM_SEARCH = "beam_search"  # Keep top-K branches
    MONTE_CARLO = "monte_carlo"  # Random sampling
    BEST_OF_N = "best_of_n"  # Generate N, pick best


class BranchQuality(Enum):
    """Quality assessment of reasoning branch"""
    EXCELLENT = "excellent"  # >0.9 confidence
    GOOD = "good"  # 0.7-0.9
    FAIR = "fair"  # 0.5-0.7
    POOR = "poor"  # <0.5


@dataclass
class ReasoningPath:
    """A single reasoning path/chain"""
    id: str
    steps: List[str]  # Reasoning steps
    answer: str  # Final answer
    confidence: float  # Path confidence
    quality: BranchQuality
    tokens_used: int = 0
    generation_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self):
        # Hash based on answer for deduplication
        return hash(self.answer)


@dataclass
class ThoughtBranch:
    """A branch in the tree of thoughts"""
    id: str
    depth: int  # Level in tree
    parent_id: Optional[str]  # Parent branch ID
    thought: str  # Current thought/step
    children: List[str] = field(default_factory=list)  # Child branch IDs
    score: float = 0.0  # Branch evaluation score
    is_terminal: bool = False  # Reached conclusion
    is_pruned: bool = False  # Pruned from exploration
    path: List[str] = field(default_factory=list)  # Path from root


@dataclass
class ConsistencyResult:
    """Result of self-consistency reasoning"""
    question: str
    final_answer: str
    confidence: float
    paths: List[ReasoningPath]
    vote_distribution: Dict[str, int]  # Answer -> vote count
    diversity_score: float  # How diverse were the paths
    consensus_ratio: float  # Winner votes / total votes
    strategy_used: ReasoningStrategy
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TreeOfThoughtsResult:
    """Result of tree exploration"""
    question: str
    best_path: List[str]  # Best reasoning path
    final_answer: str
    confidence: float
    tree_size: int  # Number of branches explored
    max_depth: int  # Maximum depth reached
    branches: List[ThoughtBranch]
    pruned_count: int  # Branches pruned
    metadata: Dict[str, Any] = field(default_factory=dict)


class SelfConsistencyModule(BaseModule):
    """
    Self-consistency and Tree of Thoughts reasoning
    
    Explores multiple reasoning paths to find most consistent answer.
    
    Self-Consistency Example:
    Question: "If it takes 5 machines 5 minutes to make 5 widgets, 
               how long does it take 100 machines to make 100 widgets?"
    
    Path 1: "5 machines â†’ 5 widgets in 5 min. 1 machine â†’ 1 widget in 5 min.
             100 machines â†’ 100 widgets in 5 min. Answer: 5 minutes" âœ“
    
    Path 2: "Rate: 5 widgets / 5 min / 5 machines = 0.2 widgets/min/machine.
             100 machines Ã— 0.2 = 20 widgets/min. 100/20 = 5 min. Answer: 5 minutes" âœ“
    
    Path 3: "5 machines make 5 widgets in 5 min, so 100 machines make
             100 widgets in 100 min. Answer: 100 minutes" âœ—
    
    Vote: 5 minutes (2 votes), 100 minutes (1 vote) â†’ Answer: 5 minutes
    
    Tree of Thoughts Example:
    Question: "Use 4, 6, 8, 10 to make 24"
    
    Root: "Available: 4, 6, 8, 10. Target: 24"
    â”œâ”€ Branch 1: "Try (10 - 4) Ã— 6 - 8"
    â”‚  â”œâ”€ "= 6 Ã— 6 - 8 = 36 - 8 = 28" âœ— (Score: 0.3)
    â”‚  â””â”€ [Pruned]
    â”œâ”€ Branch 2: "Try (10 - 6) Ã— 4 + 8"
    â”‚  â”œâ”€ "= 4 Ã— 4 + 8 = 16 + 8 = 24" âœ“ (Score: 1.0)
    â”‚  â””â”€ [Selected as best]
    â””â”€ Branch 3: "Try 10 Ã— (8 - 4) - 6"
       â””â”€ "= 10 Ã— 4 - 6 = 40 - 6 = 34" âœ— (Score: 0.4)
    
    Best path: Branch 2 â†’ Answer: "(10 - 6) Ã— 4 + 8 = 24"
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config or {})
        self.name = "SelfConsistencyModule"
        self.version = "1.0.0"
        self.description = "Multi-path reasoning with self-consistency and tree exploration"
        
        # Configuration
        self.num_paths_default = self.config.get('num_paths', 5)  # N in self-consistency
        self.min_consensus_ratio = self.config.get('min_consensus_ratio', 0.4)
        self.beam_width = self.config.get('beam_width', 3)  # Top-K branches in beam search
        self.max_tree_depth = self.config.get('max_tree_depth', 5)
        self.branch_expansion_limit = self.config.get('branch_expansion_limit', 4)  # Children per node
        self.prune_threshold = self.config.get('prune_threshold', 0.3)  # Score below = prune
        
        # State
        self._consistency_history: List[ConsistencyResult] = []
        self._tree_history: List[TreeOfThoughtsResult] = []
        self._path_cache: Dict[str, List[ReasoningPath]] = {}
        
        # Metrics
        self.metrics = {
            'consistency_queries': 0,
            'tree_explorations': 0,
            'avg_paths_generated': 0.0,
            'avg_consensus_ratio': 0.0,
            'avg_diversity_score': 0.0,
            'cache_hit_rate': 0.0
        }
    
    async def self_consistency_cot(
        self,
        question: str,
        num_paths: Optional[int] = None,
        generation_fn: Optional[Callable] = None
    ) -> ConsistencyResult:
        """
        Self-consistency Chain of Thought reasoning
        
        Generate multiple reasoning paths, then vote on most consistent answer.
        
        Args:
            question: Question to reason about
            num_paths: Number of reasoning paths to generate
            generation_fn: Async function to generate reasoning path
                          Signature: async def gen_fn(q: str, cot: bool) -> str
        
        Returns:
            ConsistencyResult with final answer and voting details
        """
        num_paths = num_paths or self.num_paths_default
        
        # Check cache
        cache_key = hashlib.md5(f"{question}:{num_paths}".encode()).hexdigest()
        if cache_key in self._path_cache:
            paths = self._path_cache[cache_key]
            self.metrics['cache_hit_rate'] = (self.metrics['cache_hit_rate'] * 0.9 + 0.1)
            logger.info(f"Cache hit for question: {question[:50]}...")
        else:
            # Generate N reasoning paths
            if generation_fn is None:
                # Use dummy generator for testing
                paths = await self._generate_dummy_paths(question, num_paths)
            else:
                paths = await self._generate_reasoning_paths(
                    question, num_paths, generation_fn
                )
            
            self._path_cache[cache_key] = paths
        
        # Extract answers from paths
        answers = [path.answer for path in paths]
        
        # Vote on answers (exact match)
        vote_counts = Counter(answers)
        most_common_answer, vote_count = vote_counts.most_common(1)[0]
        
        # Calculate metrics
        total_votes = len(answers)
        consensus_ratio = vote_count / total_votes
        diversity_score = self._calculate_diversity(paths)
        
        # Calculate overall confidence (weighted by votes and path confidences)
        answer_confidence = sum(
            path.confidence for path in paths if path.answer == most_common_answer
        ) / vote_count
        
        result = ConsistencyResult(
            question=question,
            final_answer=most_common_answer,
            confidence=answer_confidence * consensus_ratio,  # Adjust by consensus
            paths=paths,
            vote_distribution=dict(vote_counts),
            diversity_score=diversity_score,
            consensus_ratio=consensus_ratio,
            strategy_used=ReasoningStrategy.SELF_CONSISTENCY,
            metadata={
                'num_paths': num_paths,
                'unique_answers': len(vote_counts),
                'winner_votes': vote_count,
                'total_votes': total_votes
            }
        )
        
        # Update metrics
        self._consistency_history.append(result)
        self.metrics['consistency_queries'] += 1
        self.metrics['avg_paths_generated'] = (
            (self.metrics['avg_paths_generated'] * (self.metrics['consistency_queries'] - 1) +
             num_paths) / self.metrics['consistency_queries']
        )
        self.metrics['avg_consensus_ratio'] = statistics.mean([
            r.consensus_ratio for r in self._consistency_history
        ])
        self.metrics['avg_diversity_score'] = statistics.mean([
            r.diversity_score for r in self._consistency_history
        ])
        
        logger.info(
            f"Self-consistency: {most_common_answer[:50]} "
            f"(votes: {vote_count}/{total_votes}, confidence: {result.confidence:.2f})"
        )
        
        return result
    
    async def tree_of_thoughts(
        self,
        question: str,
        strategy: ReasoningStrategy = ReasoningStrategy.BEAM_SEARCH,
        generation_fn: Optional[Callable] = None,
        evaluation_fn: Optional[Callable] = None
    ) -> TreeOfThoughtsResult:
        """
        Tree of Thoughts exploration
        
        Explore reasoning tree by generating and evaluating branches.
        
        Args:
            question: Question to reason about
            strategy: Exploration strategy (beam_search, monte_carlo, etc.)
            generation_fn: Function to generate child thoughts
            evaluation_fn: Function to evaluate branch quality
        
        Returns:
            TreeOfThoughtsResult with best path and exploration details
        """
        # Initialize tree with root
        branches: Dict[str, ThoughtBranch] = {}
        root = ThoughtBranch(
            id="root",
            depth=0,
            parent_id=None,
            thought=f"Question: {question}",
            path=[question]
        )
        branches["root"] = root
        
        # Exploration based on strategy
        if strategy == ReasoningStrategy.BEAM_SEARCH:
            active_branches = await self._beam_search_exploration(
                question, root, branches, generation_fn, evaluation_fn
            )
        elif strategy == ReasoningStrategy.MONTE_CARLO:
            active_branches = await self._monte_carlo_exploration(
                question, root, branches, generation_fn, evaluation_fn
            )
        else:
            # Default to beam search
            active_branches = await self._beam_search_exploration(
                question, root, branches, generation_fn, evaluation_fn
            )
        
        # Find best terminal branch
        terminal_branches = [b for b in branches.values() if b.is_terminal and not b.is_pruned]
        if terminal_branches:
            best_branch = max(terminal_branches, key=lambda b: b.score)
        else:
            # Fallback to best scoring branch
            best_branch = max(branches.values(), key=lambda b: b.score)
        
        # Extract best path and answer
        best_path = best_branch.path
        final_answer = best_branch.thought if best_branch.is_terminal else "No conclusive answer"
        
        # Calculate tree stats
        pruned_count = sum(1 for b in branches.values() if b.is_pruned)
        max_depth = max(b.depth for b in branches.values())
        
        result = TreeOfThoughtsResult(
            question=question,
            best_path=best_path,
            final_answer=final_answer,
            confidence=best_branch.score,
            tree_size=len(branches),
            max_depth=max_depth,
            branches=list(branches.values()),
            pruned_count=pruned_count,
            metadata={
                'strategy': strategy.value,
                'terminal_branches': len(terminal_branches),
                'avg_branch_score': statistics.mean([b.score for b in branches.values()])
            }
        )
        
        # Update metrics
        self._tree_history.append(result)
        self.metrics['tree_explorations'] += 1
        
        logger.info(
            f"Tree exploration: {len(branches)} branches, "
            f"{pruned_count} pruned, best score: {best_branch.score:.2f}"
        )
        
        return result
    
    async def _generate_reasoning_paths(
        self,
        question: str,
        num_paths: int,
        generation_fn: Callable
    ) -> List[ReasoningPath]:
        """Generate multiple reasoning paths using generation function"""
        import time
        
        tasks = []
        for i in range(num_paths):
            # Each path uses CoT prompting
            task = generation_fn(question, cot=True)
            tasks.append(task)
        
        start_time = time.time()
        responses = await asyncio.gather(*tasks)
        generation_time = time.time() - start_time
        
        paths = []
        for i, response in enumerate(responses):
            # Parse response into steps and answer
            steps, answer = self._parse_cot_response(response)
            
            # Assess quality
            quality = self._assess_path_quality(steps, answer)
            confidence = self._calculate_path_confidence(steps, answer, quality)
            
            path = ReasoningPath(
                id=f"path_{i}",
                steps=steps,
                answer=answer,
                confidence=confidence,
                quality=quality,
                tokens_used=len(response.split()),
                generation_time=generation_time / num_paths
            )
            paths.append(path)
        
        return paths
    
    async def _generate_dummy_paths(self, question: str, num_paths: int) -> List[ReasoningPath]:
        """Generate dummy paths for testing (no real LLM)"""
        paths = []
        
        # Simulate different answers with varying quality
        dummy_answers = [
            "Answer: 42",
            "Answer: 42",  # Duplicate for consensus
            "Answer: 42",  # Another duplicate
            "Answer: 24",
            "Answer: 100"
        ]
        
        for i in range(num_paths):
            answer = dummy_answers[i % len(dummy_answers)]
            quality = BranchQuality.GOOD if answer == "Answer: 42" else BranchQuality.FAIR
            
            path = ReasoningPath(
                id=f"path_{i}",
                steps=[
                    f"Step 1: Analyze the question: {question}",
                    f"Step 2: Reason through the problem",
                    f"Step 3: Arrive at conclusion"
                ],
                answer=answer,
                confidence=0.8 if quality == BranchQuality.GOOD else 0.6,
                quality=quality,
                tokens_used=50
            )
            paths.append(path)
        
        await asyncio.sleep(0.1)  # Simulate generation time
        return paths
    
    def _parse_cot_response(self, response: str) -> Tuple[List[str], str]:
        """Parse CoT response into reasoning steps and final answer"""
        lines = response.strip().split('\n')
        
        steps = []
        answer = ""
        
        for line in lines:
            if line.startswith("Step") or line.startswith("-"):
                steps.append(line)
            elif "answer:" in line.lower():
                answer = line
        
        if not answer and lines:
            answer = lines[-1]  # Last line is answer
        
        return steps, answer
    
    def _assess_path_quality(self, steps: List[str], answer: str) -> BranchQuality:
        """Assess quality of reasoning path"""
        # Simple heuristics (in production, use LLM evaluation)
        
        if not steps or not answer:
            return BranchQuality.POOR
        
        # Check step count
        if len(steps) < 2:
            return BranchQuality.FAIR
        
        # Check answer specificity
        if len(answer) < 10:
            return BranchQuality.FAIR
        
        # Check reasoning coherence (simplified)
        keywords = ["because", "therefore", "thus", "so", "since"]
        has_reasoning = any(kw in " ".join(steps).lower() for kw in keywords)
        
        if has_reasoning and len(steps) >= 3:
            return BranchQuality.EXCELLENT
        elif has_reasoning:
            return BranchQuality.GOOD
        else:
            return BranchQuality.FAIR
    
    def _calculate_path_confidence(
        self,
        steps: List[str],
        answer: str,
        quality: BranchQuality
    ) -> float:
        """Calculate confidence score for reasoning path"""
        base_confidence = {
            BranchQuality.EXCELLENT: 0.95,
            BranchQuality.GOOD: 0.80,
            BranchQuality.FAIR: 0.60,
            BranchQuality.POOR: 0.40
        }[quality]
        
        # Adjust by step count (more steps = more thorough)
        step_bonus = min(len(steps) * 0.02, 0.1)
        
        # Adjust by answer specificity
        answer_bonus = min(len(answer) / 100, 0.05)
        
        confidence = base_confidence + step_bonus + answer_bonus
        return min(confidence, 1.0)
    
    def _calculate_diversity(self, paths: List[ReasoningPath]) -> float:
        """
        Calculate diversity of reasoning paths
        
        Higher diversity = more varied reasoning approaches
        """
        if len(paths) <= 1:
            return 0.0
        
        # Count unique answers
        unique_answers = len(set(path.answer for path in paths))
        
        # Count unique reasoning patterns (simplified)
        unique_patterns = len(set(
            tuple(step[:20] for step in path.steps)  # First 20 chars of each step
            for path in paths
        ))
        
        # Diversity is ratio of unique to total
        answer_diversity = unique_answers / len(paths)
        pattern_diversity = unique_patterns / len(paths)
        
        # Combined diversity
        diversity = (answer_diversity + pattern_diversity) / 2
        
        return diversity
    
    async def _beam_search_exploration(
        self,
        question: str,
        root: ThoughtBranch,
        branches: Dict[str, ThoughtBranch],
        generation_fn: Optional[Callable],
        evaluation_fn: Optional[Callable]
    ) -> List[ThoughtBranch]:
        """
        Beam search: Keep top-K branches at each level
        """
        # Start with root
        active_branches = [root]
        
        for depth in range(self.max_tree_depth):
            next_branches = []
            
            # Expand each active branch
            for branch in active_branches:
                # Generate child thoughts
                children = await self._generate_child_thoughts(
                    branch, question, generation_fn
                )
                
                # Evaluate each child
                for child in children:
                    child.score = await self._evaluate_branch(child, evaluation_fn)
                    branches[child.id] = child
                    branch.children.append(child.id)
                    
                    # Check if terminal
                    if self._is_terminal_thought(child.thought):
                        child.is_terminal = True
                    else:
                        next_branches.append(child)
            
            # Keep top-K branches (beam search)
            if next_branches:
                next_branches.sort(key=lambda b: b.score, reverse=True)
                active_branches = next_branches[:self.beam_width]
                
                # Prune low-scoring branches
                for branch in next_branches[self.beam_width:]:
                    branch.is_pruned = True
            else:
                break  # No more branches to explore
        
        return active_branches
    
    async def _monte_carlo_exploration(
        self,
        question: str,
        root: ThoughtBranch,
        branches: Dict[str, ThoughtBranch],
        generation_fn: Optional[Callable],
        evaluation_fn: Optional[Callable]
    ) -> List[ThoughtBranch]:
        """
        Monte Carlo sampling: Random exploration with evaluation
        """
        import random
        
        active_branches = [root]
        
        for depth in range(self.max_tree_depth):
            next_branches = []
            
            for branch in active_branches:
                # Generate children
                children = await self._generate_child_thoughts(
                    branch, question, generation_fn
                )
                
                # Evaluate and add to tree
                for child in children:
                    child.score = await self._evaluate_branch(child, evaluation_fn)
                    branches[child.id] = child
                    branch.children.append(child.id)
                    
                    if self._is_terminal_thought(child.thought):
                        child.is_terminal = True
                    else:
                        next_branches.append(child)
            
            # Random sampling of branches (Monte Carlo)
            if next_branches:
                # Sample proportional to scores
                weights = [b.score for b in next_branches]
                sampled = random.choices(
                    next_branches,
                    weights=weights,
                    k=min(self.beam_width, len(next_branches))
                )
                active_branches = sampled
            else:
                break
        
        return active_branches
    
    async def _generate_child_thoughts(
        self,
        parent: ThoughtBranch,
        question: str,
        generation_fn: Optional[Callable]
    ) -> List[ThoughtBranch]:
        """Generate child thought branches"""
        if generation_fn is None:
            # Dummy generation
            return self._generate_dummy_children(parent, question)
        
        # Use generation_fn to create child thoughts
        children = []
        prompt = f"Given: {parent.thought}\nGenerate next reasoning steps (max {self.branch_expansion_limit}):"
        
        response = await generation_fn(prompt, cot=False)
        child_thoughts = self._parse_child_thoughts(response)
        
        for i, thought in enumerate(child_thoughts[:self.branch_expansion_limit]):
            child = ThoughtBranch(
                id=f"{parent.id}_child_{i}",
                depth=parent.depth + 1,
                parent_id=parent.id,
                thought=thought,
                path=parent.path + [thought]
            )
            children.append(child)
        
        return children
    
    def _generate_dummy_children(self, parent: ThoughtBranch, question: str) -> List[ThoughtBranch]:
        """Generate dummy child branches for testing"""
        dummy_thoughts = [
            "Try approach A: Calculate directly",
            "Try approach B: Break into sub-problems",
            "Try approach C: Use formula"
        ]
        
        children = []
        for i, thought in enumerate(dummy_thoughts[:self.branch_expansion_limit]):
            child = ThoughtBranch(
                id=f"{parent.id}_child_{i}",
                depth=parent.depth + 1,
                parent_id=parent.id,
                thought=thought,
                path=parent.path + [thought]
            )
            children.append(child)
        
        return children
    
    def _parse_child_thoughts(self, response: str) -> List[str]:
        """Parse response into child thought options"""
        lines = [line.strip() for line in response.split('\n') if line.strip()]
        return [line for line in lines if len(line) > 10]
    
    async def _evaluate_branch(
        self,
        branch: ThoughtBranch,
        evaluation_fn: Optional[Callable]
    ) -> float:
        """Evaluate quality/promise of a branch"""
        if evaluation_fn is None:
            # Simple heuristic evaluation
            return self._heuristic_evaluation(branch)
        
        # Use LLM evaluation
        prompt = f"Evaluate reasoning quality (0-1):\n{branch.thought}"
        score_text = await evaluation_fn(prompt)
        
        try:
            score = float(score_text.strip())
            return max(0.0, min(1.0, score))
        except ValueError:
            return 0.5  # Default
    
    def _heuristic_evaluation(self, branch: ThoughtBranch) -> float:
        """Simple heuristic branch evaluation"""
        import random
        
        # Base score
        score = 0.5
        
        # Depth penalty (deeper = slightly lower)
        score -= branch.depth * 0.05
        
        # Thought specificity bonus
        if len(branch.thought) > 50:
            score += 0.1
        
        # Keywords indicating good reasoning
        good_keywords = ["because", "therefore", "calculate", "analyze", "solve"]
        if any(kw in branch.thought.lower() for kw in good_keywords):
            score += 0.15
        
        # Add some randomness (simulate evaluation uncertainty)
        score += random.uniform(-0.1, 0.1)
        
        return max(0.0, min(1.0, score))
    
    def _is_terminal_thought(self, thought: str) -> bool:
        """Check if thought represents a final answer"""
        terminal_indicators = [
            "answer:",
            "conclusion:",
            "therefore the answer is",
            "final result:",
            "solution:"
        ]
        return any(ind in thought.lower() for ind in terminal_indicators)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Return module metrics"""
        return {
            **self.metrics,
            'consistency_history_size': len(self._consistency_history),
            'tree_history_size': len(self._tree_history),
            'cache_size': len(self._path_cache)
        }
    
    def clear_cache(self):
        """Clear path cache"""
        self._path_cache.clear()
        logger.info("Path cache cleared")


# Example usage
if __name__ == "__main__":
    import asyncio
    
    async def main():
        module = SelfConsistencyModule()
        
        # Test 1: Self-consistency CoT
        question1 = "If it takes 5 machines 5 minutes to make 5 widgets, how long for 100 machines to make 100 widgets?"
        
        print(f"âœ… Self-Consistency CoT Test")
        print(f"Question: {question1}\n")
        
        result1 = await module.self_consistency_cot(question1, num_paths=5)
        
        print(f"Final Answer: {result1.final_answer}")
        print(f"Confidence: {result1.confidence:.2f}")
        print(f"Consensus: {result1.consensus_ratio:.1%}")
        print(f"Vote Distribution: {result1.vote_distribution}")
        print(f"Diversity Score: {result1.diversity_score:.2f}\n")
        
        # Test 2: Tree of Thoughts
        question2 = "Use numbers 4, 6, 8, 10 to make 24"
        
        print(f"âœ… Tree of Thoughts Test")
        print(f"Question: {question2}\n")
        
        result2 = await module.tree_of_thoughts(
            question2,
            strategy=ReasoningStrategy.BEAM_SEARCH
        )
        
        print(f"Final Answer: {result2.final_answer}")
        print(f"Confidence: {result2.confidence:.2f}")
        print(f"Tree Size: {result2.tree_size} branches")
        print(f"Max Depth: {result2.max_depth}")
        print(f"Pruned: {result2.pruned_count}")
        print(f"Best Path: {' â†’ '.join(result2.best_path)}\n")
        
        # Show metrics
        print(f"ðŸ“Š Metrics:")
        for key, value in module.get_metrics().items():
            print(f"  {key}: {value}")
    
    asyncio.run(main())

