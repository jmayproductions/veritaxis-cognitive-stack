"""
A/B Tester
===========

Compare model or prompt variants with statistical rigor.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple
import random
import json
import time
from pathlib import Path


@dataclass
class ABResult:
    """Result from a single A/B trial."""
    variant: str  # "A" or "B"
    prompt: str
    output: str
    latency_ms: float
    quality_score: Optional[float] = None
    user_preference: Optional[str] = None  # "A", "B", or "tie"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ABTestSummary:
    """Summary statistics for an A/B test."""
    test_id: str
    variant_a: str
    variant_b: str
    total_trials: int
    
    # Win rates
    a_wins: int = 0
    b_wins: int = 0
    ties: int = 0
    
    # Metrics
    a_avg_latency: float = 0
    b_avg_latency: float = 0
    a_avg_quality: float = 0
    b_avg_quality: float = 0
    
    # Statistical significance
    p_value: Optional[float] = None
    is_significant: bool = False
    confidence_level: float = 0.95
    
    # Winner
    winner: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "test_id": self.test_id,
            "variant_a": self.variant_a,
            "variant_b": self.variant_b,
            "total_trials": self.total_trials,
            "a_wins": self.a_wins,
            "b_wins": self.b_wins,
            "ties": self.ties,
            "a_win_rate": self.a_wins / self.total_trials if self.total_trials > 0 else 0,
            "b_win_rate": self.b_wins / self.total_trials if self.total_trials > 0 else 0,
            "a_avg_latency": self.a_avg_latency,
            "b_avg_latency": self.b_avg_latency,
            "a_avg_quality": self.a_avg_quality,
            "b_avg_quality": self.b_avg_quality,
            "p_value": self.p_value,
            "is_significant": self.is_significant,
            "winner": self.winner,
        }


class ABTester:
    """
    Run A/B tests between models or prompts.
    
    Usage:
        tester = ABTester()
        
        # Model A/B test
        summary = tester.compare_models(
            model_a="gpt-4o",
            model_b="llama3:70b",
            prompts=["Explain quantum computing", "Write a haiku"],
            score_fn=lambda output: len(output) / 100  # Simple scorer
        )
        
        print(f"Winner: {summary.winner}")
        
        # Prompt A/B test
        summary = tester.compare_prompts(
            prompt_a="You are a helpful assistant. {query}",
            prompt_b="Think step by step. {query}",
            model="gpt-4o",
            queries=["Solve 2+2*3"],
        )
    """
    
    def __init__(self, random_seed: Optional[int] = None):
        self.results: List[ABResult] = []
        self.tests: Dict[str, ABTestSummary] = {}
        
        if random_seed is not None:
            random.seed(random_seed)
    
    def compare_models(
        self,
        model_a: str,
        model_b: str,
        prompts: List[str],
        runtime_a: str = "auto",
        runtime_b: str = "auto",
        score_fn: Optional[Callable[[str], float]] = None,
        **generate_kwargs
    ) -> ABTestSummary:
        """
        Compare two models on the same prompts.
        
        Args:
            model_a: First model ID
            model_b: Second model ID
            prompts: List of test prompts
            runtime_a: Runtime for model A
            runtime_b: Runtime for model B
            score_fn: Optional scoring function
            **generate_kwargs: Passed to generate()
        """
        from ..runtime import get_runtime
        
        # Get runtimes
        rt_a = get_runtime(runtime_a, model_id=model_a) if runtime_a != "auto" else get_runtime("ollama", model_id=model_a)
        rt_b = get_runtime(runtime_b, model_id=model_b) if runtime_b != "auto" else get_runtime("ollama", model_id=model_b)
        
        test_id = f"model_{model_a}_vs_{model_b}_{int(time.time())}"
        results_a: List[ABResult] = []
        results_b: List[ABResult] = []
        
        for prompt in prompts:
            # Run both
            start = time.perf_counter()
            result_a = rt_a.generate(prompt, **generate_kwargs)
            latency_a = (time.perf_counter() - start) * 1000
            
            start = time.perf_counter()
            result_b = rt_b.generate(prompt, **generate_kwargs)
            latency_b = (time.perf_counter() - start) * 1000
            
            # Score if function provided
            score_a = score_fn(result_a.text) if score_fn else None
            score_b = score_fn(result_b.text) if score_fn else None
            
            results_a.append(ABResult(
                variant="A",
                prompt=prompt,
                output=result_a.text,
                latency_ms=latency_a,
                quality_score=score_a,
            ))
            
            results_b.append(ABResult(
                variant="B",
                prompt=prompt,
                output=result_b.text,
                latency_ms=latency_b,
                quality_score=score_b,
            ))
        
        # Compute summary
        summary = self._compute_summary(
            test_id=test_id,
            variant_a=model_a,
            variant_b=model_b,
            results_a=results_a,
            results_b=results_b,
        )
        
        self.tests[test_id] = summary
        self.results.extend(results_a + results_b)
        
        return summary
    
    def compare_prompts(
        self,
        prompt_a: str,
        prompt_b: str,
        model: str,
        queries: List[str],
        runtime: str = "ollama",
        score_fn: Optional[Callable[[str], float]] = None,
        **generate_kwargs
    ) -> ABTestSummary:
        """
        Compare two prompt templates on the same queries.
        
        Args:
            prompt_a: First prompt template (use {query} for substitution)
            prompt_b: Second prompt template
            model: Model to use
            queries: List of queries to test
            score_fn: Optional scoring function
        """
        from ..runtime import get_runtime
        
        rt = get_runtime(runtime, model_id=model)
        
        test_id = f"prompt_{hash(prompt_a)}_{hash(prompt_b)}_{int(time.time())}"
        results_a: List[ABResult] = []
        results_b: List[ABResult] = []
        
        for query in queries:
            # Format prompts
            full_a = prompt_a.replace("{query}", query)
            full_b = prompt_b.replace("{query}", query)
            
            # Run both
            start = time.perf_counter()
            result_a = rt.generate(full_a, **generate_kwargs)
            latency_a = (time.perf_counter() - start) * 1000
            
            start = time.perf_counter()
            result_b = rt.generate(full_b, **generate_kwargs)
            latency_b = (time.perf_counter() - start) * 1000
            
            score_a = score_fn(result_a.text) if score_fn else None
            score_b = score_fn(result_b.text) if score_fn else None
            
            results_a.append(ABResult(
                variant="A",
                prompt=full_a,
                output=result_a.text,
                latency_ms=latency_a,
                quality_score=score_a,
            ))
            
            results_b.append(ABResult(
                variant="B",
                prompt=full_b,
                output=result_b.text,
                latency_ms=latency_b,
                quality_score=score_b,
            ))
        
        summary = self._compute_summary(
            test_id=test_id,
            variant_a=f"prompt_a",
            variant_b=f"prompt_b",
            results_a=results_a,
            results_b=results_b,
        )
        
        self.tests[test_id] = summary
        return summary
    
    def _compute_summary(
        self,
        test_id: str,
        variant_a: str,
        variant_b: str,
        results_a: List[ABResult],
        results_b: List[ABResult],
    ) -> ABTestSummary:
        """Compute summary statistics."""
        n = len(results_a)
        
        # Count wins based on quality scores
        a_wins = 0
        b_wins = 0
        ties = 0
        
        for ra, rb in zip(results_a, results_b):
            if ra.quality_score is not None and rb.quality_score is not None:
                if ra.quality_score > rb.quality_score:
                    a_wins += 1
                elif rb.quality_score > ra.quality_score:
                    b_wins += 1
                else:
                    ties += 1
        
        # Compute averages
        a_latencies = [r.latency_ms for r in results_a]
        b_latencies = [r.latency_ms for r in results_b]
        a_scores = [r.quality_score for r in results_a if r.quality_score is not None]
        b_scores = [r.quality_score for r in results_b if r.quality_score is not None]
        
        # Simple significance test (binomial)
        p_value = self._binomial_test(a_wins, b_wins)
        is_significant = p_value < 0.05 if p_value else False
        
        # Determine winner
        winner = None
        if is_significant:
            winner = variant_a if a_wins > b_wins else variant_b
        
        return ABTestSummary(
            test_id=test_id,
            variant_a=variant_a,
            variant_b=variant_b,
            total_trials=n,
            a_wins=a_wins,
            b_wins=b_wins,
            ties=ties,
            a_avg_latency=sum(a_latencies) / len(a_latencies) if a_latencies else 0,
            b_avg_latency=sum(b_latencies) / len(b_latencies) if b_latencies else 0,
            a_avg_quality=sum(a_scores) / len(a_scores) if a_scores else 0,
            b_avg_quality=sum(b_scores) / len(b_scores) if b_scores else 0,
            p_value=p_value,
            is_significant=is_significant,
            winner=winner,
        )
    
    def _binomial_test(self, a_wins: int, b_wins: int) -> Optional[float]:
        """Simple binomial test for significance."""
        total = a_wins + b_wins
        if total == 0:
            return None
        
        # Two-tailed binomial test
        # Under null hypothesis, p(win) = 0.5
        k = min(a_wins, b_wins)
        
        # Compute p-value using normal approximation for large n
        if total >= 20:
            import math
            z = abs(a_wins - b_wins) / math.sqrt(total)
            # Approximate p-value
            p_value = 2 * (1 - 0.5 * (1 + math.erf(z / math.sqrt(2))))
            return p_value
        
        # For small n, use exact calculation
        # This is simplified - production should use scipy.stats.binom_test
        return None
    
    def save_results(self, path: str):
        """Save all test results."""
        data = {
            "tests": {k: v.to_dict() for k, v in self.tests.items()},
            "results": [
                {
                    "variant": r.variant,
                    "prompt": r.prompt[:200],
                    "output": r.output[:200],
                    "latency_ms": r.latency_ms,
                    "quality_score": r.quality_score,
                }
                for r in self.results
            ]
        }
        
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
