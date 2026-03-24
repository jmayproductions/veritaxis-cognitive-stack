"""
Inference Optimization
======================

From "Build a Large Language Model (From Scratch)" by Sebastian Raschka

Advanced inference optimization techniques for production LLM deployment.

Components:

KV-Cache Optimization:
- gpt_with_kv_cache.py: Basic KV-cache implementation
- gpt_with_kv_cache_optimized.py: Optimized version
- gpt_ch04.py: Base GPT model
- tests.py: Optimization tests

Mixture of Experts (MoE):
- gpt_with_kv_moe.py: MoE with KV-cache
- gpt_with_kv_ffn.py: Feed-forward network variants
- memory_estimator_moe.py: Memory usage calculator
- plot_memory_estimates_moe.py: Visualization tools

Benefits:
- 10-100x faster inference via KV-cache
- Reduced memory usage with MoE
- Scalable to billions of parameters
- Production-ready implementations

Usage:
    from llm_framework.core.inference_optimization import gpt_with_kv_cache
    
    # Use optimized model
    model = gpt_with_kv_cache.GPTModel(config)
"""

__all__ = [
    "gpt_with_kv_cache",
    "gpt_with_kv_cache_optimized",
    "gpt_with_kv_moe",
]
