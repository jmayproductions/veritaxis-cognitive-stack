"""
Runtime Router
===============

Intelligent routing between multiple runtimes based on:
- Model capabilities
- Cost
- Latency requirements
- Availability
- Task requirements (vision, tools, etc.)
"""

from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
import time

from .base import BaseRuntime, GenerateResult


@dataclass
class RoutingPolicy:
    """Configuration for routing decisions."""
    prefer_local: bool = True
    max_latency_ms: Optional[float] = None
    max_cost_per_1k: Optional[float] = None
    require_vision: bool = False
    require_tools: bool = False
    require_structured: bool = False
    fallback_order: List[str] = None  # e.g., ["ollama", "openai", "vllm"]
    
    def __post_init__(self):
        if self.fallback_order is None:
            self.fallback_order = ["ollama", "transformers", "openai"]


class RuntimeRouter:
    """
    Routes requests to optimal runtime based on policy and model capabilities.
    
    Usage:
        from runtime import OllamaRuntime, OpenAIRuntime, RuntimeRouter
        
        router = RuntimeRouter()
        router.register("local", OllamaRuntime(model_id="llama3:8b"))
        router.register("cloud", OpenAIRuntime(model_id="gpt-4o"))
        
        # Route based on requirements
        result = router.generate(
            "Analyze this image",
            policy=RoutingPolicy(require_vision=True)
        )
    """
    
    def __init__(self):
        self.runtimes: Dict[str, BaseRuntime] = {}
        self.capabilities: Dict[str, Dict[str, Any]] = {}
        self.stats: Dict[str, Dict[str, float]] = {}
    
    def register(
        self,
        name: str,
        runtime: BaseRuntime,
        capabilities: Optional[Dict[str, Any]] = None
    ):
        """Register a runtime with its capabilities."""
        self.runtimes[name] = runtime
        self.capabilities[name] = capabilities or {}
        self.stats[name] = {
            "calls": 0,
            "failures": 0,
            "total_latency_ms": 0,
            "avg_latency_ms": 0,
        }
    
    def _select_runtime(self, policy: RoutingPolicy) -> Optional[str]:
        """Select best runtime based on policy."""
        candidates = []
        
        for name, caps in self.capabilities.items():
            # Check requirements
            if policy.require_vision and not caps.get("vision", False):
                continue
            if policy.require_tools and not caps.get("tools", False):
                continue
            if policy.require_structured and not caps.get("structured", False):
                continue
            
            # Check latency constraint
            if policy.max_latency_ms:
                avg_latency = self.stats[name].get("avg_latency_ms", 0)
                if avg_latency > policy.max_latency_ms:
                    continue
            
            # Check cost constraint
            if policy.max_cost_per_1k:
                cost = caps.get("cost_per_1k", 0)
                if cost > policy.max_cost_per_1k:
                    continue
            
            # Check availability
            runtime = self.runtimes[name]
            if not runtime.health_check():
                continue
            
            candidates.append(name)
        
        if not candidates:
            return None
        
        # Sort by preference
        if policy.prefer_local:
            # Local runtimes first
            local_names = ["ollama", "transformers", "vllm", "local"]
            candidates.sort(key=lambda x: (
                0 if any(l in x.lower() for l in local_names) else 1,
                self.stats[x].get("avg_latency_ms", float("inf"))
            ))
        else:
            # Sort by latency
            candidates.sort(key=lambda x: self.stats[x].get("avg_latency_ms", float("inf")))
        
        return candidates[0] if candidates else None
    
    def generate(
        self,
        prompt: str,
        *,
        policy: Optional[RoutingPolicy] = None,
        **kwargs
    ) -> GenerateResult:
        """Route and generate with automatic fallback."""
        policy = policy or RoutingPolicy()
        
        # Try to select optimal runtime
        runtime_name = self._select_runtime(policy)
        
        if not runtime_name:
            # Try fallback order
            for fallback in policy.fallback_order:
                for name in self.runtimes:
                    if fallback in name.lower():
                        runtime_name = name
                        break
                if runtime_name:
                    break
        
        if not runtime_name:
            return GenerateResult(
                text="No available runtime",
                model="none",
                tokens_used=0,
                latency_ms=0,
                finish_reason="error",
                metadata={"error": "No runtime available matching policy"}
            )
        
        # Execute
        runtime = self.runtimes[runtime_name]
        start_time = time.perf_counter()
        
        try:
            result = runtime.generate(prompt, **kwargs)
            latency_ms = (time.perf_counter() - start_time) * 1000
            
            # Update stats
            stats = self.stats[runtime_name]
            stats["calls"] += 1
            stats["total_latency_ms"] += latency_ms
            stats["avg_latency_ms"] = stats["total_latency_ms"] / stats["calls"]
            
            result.metadata["routed_to"] = runtime_name
            return result
            
        except Exception as e:
            # Update failure stats
            self.stats[runtime_name]["failures"] += 1
            
            # Try fallback
            for fallback_name in policy.fallback_order:
                for name, fb_runtime in self.runtimes.items():
                    if fallback_name in name.lower() and name != runtime_name:
                        try:
                            result = fb_runtime.generate(prompt, **kwargs)
                            result.metadata["routed_to"] = name
                            result.metadata["fallback_from"] = runtime_name
                            return result
                        except Exception:
                            continue
            
            return GenerateResult(
                text=f"Error: {e}",
                model=runtime_name,
                tokens_used=0,
                latency_ms=0,
                finish_reason="error",
                metadata={"error": str(e), "routed_to": runtime_name}
            )
    
    def get_stats(self) -> Dict[str, Dict[str, float]]:
        """Get statistics for all runtimes."""
        return self.stats.copy()
    
    def health_check_all(self) -> Dict[str, bool]:
        """Check health of all registered runtimes."""
        return {name: runtime.health_check() for name, runtime in self.runtimes.items()}
