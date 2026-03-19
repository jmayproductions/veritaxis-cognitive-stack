"""
Evaluation Loop
================

Continuous evaluation against golden outputs.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from pathlib import Path
import json
import time


@dataclass
class EvalPrompt:
    """A prompt with expected output for evaluation."""
    id: str
    prompt: str
    expected_output: str
    category: str = "general"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EvalScore:
    """Score for a single evaluation."""
    prompt_id: str
    actual_output: str
    expected_output: str
    score: float  # 0-1
    latency_ms: float
    passed: bool
    details: Dict[str, Any] = field(default_factory=dict)


class EvalLoop:
    """
    Continuous evaluation against golden outputs.
    
    Usage:
        loop = EvalLoop()
        
        # Load prompts
        loop.load_prompts("eval/prompts.yaml")
        loop.load_expected("eval/expected.json")
        
        # Run evaluation
        results = loop.run(model=model)
        
        # Check results
        if results["pass_rate"] < 0.9:
            print("REGRESSION DETECTED!")
    """
    
    def __init__(
        self,
        pass_threshold: float = 0.7,  # Score threshold for passing
        similarity_fn: Optional[Callable[[str, str], float]] = None,
    ):
        self.prompts: Dict[str, EvalPrompt] = {}
        self.pass_threshold = pass_threshold
        self.similarity_fn = similarity_fn or self._default_similarity
        
        self.history: List[Dict[str, Any]] = []
    
    def add_prompt(
        self,
        id: str,
        prompt: str,
        expected: str,
        category: str = "general",
    ):
        """Add an evaluation prompt."""
        self.prompts[id] = EvalPrompt(
            id=id,
            prompt=prompt,
            expected_output=expected,
            category=category,
        )
    
    def load_prompts(self, path: str):
        """Load prompts from YAML or JSON file."""
        path = Path(path)
        
        if path.suffix in (".yaml", ".yml"):
            try:
                import yaml
                with open(path) as f:
                    data = yaml.safe_load(f)
            except ImportError:
                raise ImportError("PyYAML required: pip install pyyaml")
        else:
            with open(path) as f:
                data = json.load(f)
        
        for item in data.get("prompts", []):
            self.add_prompt(
                id=item["id"],
                prompt=item["prompt"],
                expected=item.get("expected", ""),
                category=item.get("category", "general"),
            )
    
    def load_expected(self, path: str):
        """Load expected outputs from JSON file."""
        with open(path) as f:
            expected = json.load(f)
        
        for prompt_id, data in expected.items():
            if prompt_id in self.prompts:
                self.prompts[prompt_id].expected_output = data.get("output", "")
    
    def run(
        self,
        model: Any,  # BaseRuntime
        prompts: Optional[List[str]] = None,  # Specific prompt IDs
        **generate_kwargs
    ) -> Dict[str, Any]:
        """
        Run evaluation loop.
        
        Returns:
            Dictionary with pass_rate, scores, failures, etc.
        """
        target_prompts = (
            [self.prompts[p] for p in prompts if p in self.prompts]
            if prompts else list(self.prompts.values())
        )
        
        scores: List[EvalScore] = []
        
        for prompt in target_prompts:
            # Generate
            start = time.perf_counter()
            result = model.generate(prompt.prompt, **generate_kwargs)
            latency = (time.perf_counter() - start) * 1000
            
            # Score
            score = self.similarity_fn(result.text, prompt.expected_output)
            passed = score >= self.pass_threshold
            
            scores.append(EvalScore(
                prompt_id=prompt.id,
                actual_output=result.text,
                expected_output=prompt.expected_output,
                score=score,
                latency_ms=latency,
                passed=passed,
            ))
        
        # Aggregate
        passed_count = sum(1 for s in scores if s.passed)
        total = len(scores)
        
        result = {
            "timestamp": time.time(),
            "total": total,
            "passed": passed_count,
            "failed": total - passed_count,
            "pass_rate": passed_count / total if total > 0 else 0,
            "avg_score": sum(s.score for s in scores) / total if total else 0,
            "avg_latency_ms": sum(s.latency_ms for s in scores) / total if total else 0,
            "scores": [
                {
                    "id": s.prompt_id,
                    "score": s.score,
                    "passed": s.passed,
                    "latency_ms": s.latency_ms,
                }
                for s in scores
            ],
            "failures": [
                {
                    "id": s.prompt_id,
                    "expected": s.expected_output[:200],
                    "actual": s.actual_output[:200],
                    "score": s.score,
                }
                for s in scores if not s.passed
            ],
        }
        
        self.history.append(result)
        return result
    
    def _default_similarity(self, actual: str, expected: str) -> float:
        """Simple word overlap similarity."""
        if not expected:
            return 1.0  # No expectation = pass
        
        actual_words = set(actual.lower().split())
        expected_words = set(expected.lower().split())
        
        if not expected_words:
            return 1.0
        
        overlap = len(actual_words & expected_words)
        return overlap / len(expected_words)
    
    def check_regression(
        self,
        current: Dict[str, Any],
        baseline: Optional[Dict[str, Any]] = None,
        pass_rate_threshold: float = 0.05,  # Max 5% drop
    ) -> bool:
        """Check if current results show regression from baseline."""
        if baseline is None:
            # Use most recent history as baseline
            if len(self.history) < 2:
                return False
            baseline = self.history[-2]
        
        current_rate = current.get("pass_rate", 0)
        baseline_rate = baseline.get("pass_rate", 0)
        
        return (baseline_rate - current_rate) > pass_rate_threshold
    
    def save_results(self, path: str):
        """Save evaluation history."""
        with open(path, "w") as f:
            json.dump(self.history, f, indent=2)
    
    def save_prompts(self, path: str):
        """Save prompts and expected outputs."""
        data = {
            "prompts": [
                {
                    "id": p.id,
                    "prompt": p.prompt,
                    "expected": p.expected_output,
                    "category": p.category,
                }
                for p in self.prompts.values()
            ]
        }
        
        with open(path, "w") as f:
            if path.endswith((".yaml", ".yml")):
                try:
                    import yaml
                    yaml.dump(data, f, default_flow_style=False)
                except ImportError:
                    json.dump(data, f, indent=2)
            else:
                json.dump(data, f, indent=2)
