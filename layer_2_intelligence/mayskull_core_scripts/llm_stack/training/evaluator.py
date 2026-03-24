"""
Model Evaluator
================

Evaluation tools for fine-tuned models.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from pathlib import Path
import json
import time


@dataclass
class EvalResult:
    """Result from model evaluation."""
    model_id: str
    metrics: Dict[str, float]
    samples: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_id": self.model_id,
            "metrics": self.metrics,
            "samples": self.samples[:10],  # First 10 samples
            "timestamp": self.timestamp,
        }


class ModelEvaluator:
    """
    Evaluate model quality and detect regressions.
    
    Usage:
        evaluator = ModelEvaluator()
        
        # Run evaluation
        result = evaluator.evaluate(
            model_path="./my_model",
            eval_prompts="./eval_prompts.yaml",
            expected_outputs="./expected.json"
        )
        
        # Check for regressions
        if evaluator.has_regression(result, baseline_result):
            print("Warning: Model has regressed!")
    """
    
    def __init__(self):
        self.results: List[EvalResult] = []
    
    def evaluate(
        self,
        model_path: str,
        eval_prompts: str,
        expected_outputs: Optional[str] = None,
        runtime: str = "transformers",
    ) -> EvalResult:
        """
        Evaluate a model on a set of prompts.
        
        Args:
            model_path: Path to model or HuggingFace ID
            eval_prompts: Path to YAML/JSON with prompts
            expected_outputs: Path to JSON with expected outputs
            runtime: Which runtime to use
            
        Returns:
            EvalResult with metrics and samples
        """
        # Load prompts
        prompts = self._load_prompts(eval_prompts)
        expected = self._load_expected(expected_outputs) if expected_outputs else {}
        
        # Initialize model
        from ..runtime import get_runtime
        model = get_runtime(runtime, model_id=model_path)
        
        # Run evaluation
        results = []
        exact_matches = 0
        total_latency = 0
        
        for prompt_data in prompts:
            prompt_id = prompt_data.get("id", "unknown")
            prompt_text = prompt_data.get("prompt", "")
            
            # Generate
            start = time.perf_counter()
            result = model.generate(prompt_text, max_tokens=512)
            latency = (time.perf_counter() - start) * 1000
            total_latency += latency
            
            # Check against expected
            expected_text = expected.get(prompt_id, {}).get("output", "")
            is_match = self._fuzzy_match(result.text, expected_text) if expected_text else None
            
            if is_match:
                exact_matches += 1
            
            results.append({
                "id": prompt_id,
                "prompt": prompt_text,
                "output": result.text,
                "expected": expected_text,
                "match": is_match,
                "latency_ms": latency,
            })
        
        # Compute metrics
        metrics = {
            "accuracy": exact_matches / len(prompts) if prompts else 0,
            "avg_latency_ms": total_latency / len(prompts) if prompts else 0,
            "total_prompts": len(prompts),
            "exact_matches": exact_matches,
        }
        
        eval_result = EvalResult(
            model_id=model_path,
            metrics=metrics,
            samples=results,
        )
        
        self.results.append(eval_result)
        return eval_result
    
    def _load_prompts(self, path: str) -> List[Dict[str, Any]]:
        """Load evaluation prompts from file."""
        path = Path(path)
        
        if path.suffix == ".yaml" or path.suffix == ".yml":
            try:
                import yaml
                with open(path) as f:
                    data = yaml.safe_load(f)
                return data.get("prompts", [])
            except ImportError:
                raise ImportError("PyYAML required for YAML files: pip install pyyaml")
        
        elif path.suffix == ".json":
            with open(path) as f:
                data = json.load(f)
            return data.get("prompts", data) if isinstance(data, dict) else data
        
        else:
            raise ValueError(f"Unknown format: {path.suffix}")
    
    def _load_expected(self, path: str) -> Dict[str, Dict[str, str]]:
        """Load expected outputs."""
        with open(path) as f:
            return json.load(f)
    
    def _fuzzy_match(self, output: str, expected: str, threshold: float = 0.8) -> bool:
        """Check if output roughly matches expected."""
        output = output.lower().strip()
        expected = expected.lower().strip()
        
        # Exact match
        if output == expected:
            return True
        
        # Contains match
        if expected in output or output in expected:
            return True
        
        # Simple overlap ratio
        output_words = set(output.split())
        expected_words = set(expected.split())
        
        if not expected_words:
            return True
        
        overlap = len(output_words & expected_words) / len(expected_words)
        return overlap >= threshold
    
    def has_regression(
        self,
        current: EvalResult,
        baseline: EvalResult,
        accuracy_threshold: float = 0.05,
        latency_threshold: float = 1.5,
    ) -> bool:
        """
        Check if current model has regressed from baseline.
        
        Args:
            current: Current evaluation result
            baseline: Baseline to compare against
            accuracy_threshold: Max accuracy drop allowed
            latency_threshold: Max latency multiplier allowed
            
        Returns:
            True if regression detected
        """
        # Check accuracy
        acc_drop = baseline.metrics.get("accuracy", 0) - current.metrics.get("accuracy", 0)
        if acc_drop > accuracy_threshold:
            return True
        
        # Check latency
        baseline_latency = baseline.metrics.get("avg_latency_ms", 1)
        current_latency = current.metrics.get("avg_latency_ms", 1)
        if baseline_latency > 0 and current_latency / baseline_latency > latency_threshold:
            return True
        
        return False
    
    def save_results(self, path: str):
        """Save all evaluation results."""
        data = [r.to_dict() for r in self.results]
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
    
    def load_baseline(self, path: str) -> EvalResult:
        """Load a baseline result for comparison."""
        with open(path) as f:
            data = json.load(f)
        
        return EvalResult(
            model_id=data["model_id"],
            metrics=data["metrics"],
            samples=data.get("samples", []),
            timestamp=data.get("timestamp", 0),
        )
