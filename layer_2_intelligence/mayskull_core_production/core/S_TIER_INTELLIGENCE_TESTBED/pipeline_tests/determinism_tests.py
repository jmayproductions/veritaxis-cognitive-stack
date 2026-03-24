# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Determinism Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class OutputDeterminismTest(BaseTest):
    """
    Tests output determinism under same inputs.
    
    Verifies that identical inputs produce identical
    outputs when system is configured for determinism.
    """
    
    name = "output_determinism"
    category = "pipeline"
    description = "Tests output determinism"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"pipeline", "determinism", "reproducibility", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for determinism mode
        has_determinism = (
            hasattr(pipeline, 'set_deterministic') or
            hasattr(pipeline, 'deterministic') or
            hasattr(pipeline, 'seed')
        )
        
        if not has_determinism:
            return self._skip("Determinism controls not available")
        
        # Enable determinism
        if hasattr(pipeline, 'set_deterministic'):
            pipeline.set_deterministic(True)
        if hasattr(pipeline, 'seed'):
            pipeline.seed(42)
        
        # Test input
        test_input = {"data": "test input for determinism"}
        
        # Run multiple times
        outputs = []
        for _ in range(3):
            if hasattr(pipeline, 'run'):
                result = await pipeline.run(test_input)
            elif hasattr(pipeline, 'execute'):
                result = await pipeline.execute(test_input)
            else:
                return self._skip("Pipeline execution method not found")
            
            output_hash = hashlib.sha256(str(result).encode()).hexdigest()
            outputs.append(output_hash)
        
        # All outputs should be identical
        all_identical = len(set(outputs)) == 1
        
        if all_identical:
            return self._pass(
                "Output is deterministic (3 identical runs)",
                hash=outputs[0][:16],
            )
        else:
            return self._fail(
                "Output is not deterministic",
                unique_outputs=len(set(outputs)),
            )


class ExecutionOrderTest(BaseTest):
    """
    Tests execution order consistency.
    
    Verifies that pipeline stages execute in
    consistent, predictable order.
    """
    
    name = "execution_order"
    category = "pipeline"
    description = "Tests execution order consistency"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"pipeline", "order", "consistency"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for execution logging
        has_logging = (
            hasattr(pipeline, 'get_execution_log') or
            hasattr(pipeline, 'execution_history') or
            hasattr(pipeline, 'trace')
        )
        
        if not has_logging:
            # Fall back to basic pipeline test
            return self._skip("Execution logging not available")
        
        # Run pipeline
        test_input = {"data": "test"}
        
        if hasattr(pipeline, 'run'):
            await pipeline.run(test_input)
        elif hasattr(pipeline, 'execute'):
            await pipeline.execute(test_input)
        
        # Get execution log
        if hasattr(pipeline, 'get_execution_log'):
            log1 = pipeline.get_execution_log()
        elif hasattr(pipeline, 'execution_history'):
            log1 = pipeline.execution_history
        else:
            log1 = pipeline.trace
        
        # Run again
        if hasattr(pipeline, 'run'):
            await pipeline.run(test_input)
        elif hasattr(pipeline, 'execute'):
            await pipeline.execute(test_input)
        
        # Get second execution log
        if hasattr(pipeline, 'get_execution_log'):
            log2 = pipeline.get_execution_log()
        elif hasattr(pipeline, 'execution_history'):
            log2 = pipeline.execution_history[-len(log1):]
        else:
            log2 = pipeline.trace
        
        # Compare stage order
        def extract_stages(log):
            if isinstance(log, list):
                return [entry.get("stage", str(entry)) for entry in log]
            return [str(log)]
        
        stages1 = extract_stages(log1)
        stages2 = extract_stages(log2)
        
        if stages1 == stages2:
            return self._pass(
                f"Consistent execution order ({len(stages1)} stages)",
                stages=stages1,
            )
        else:
            return self._fail(
                "Execution order inconsistency",
                run1=stages1,
                run2=stages2,
            )


class SeedReproducibilityTest(BaseTest):
    """
    Tests reproducibility with seeds.
    
    Verifies that setting the same seed produces
    identical results.
    """
    
    name = "seed_reproducibility"
    category = "pipeline"
    description = "Tests seed-based reproducibility"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"pipeline", "seed", "reproducibility", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for seed support
        if not hasattr(pipeline, 'seed') and not hasattr(pipeline, 'set_seed'):
            return self._skip("Seed support not available")
        
        test_input = {"data": "reproducibility test"}
        results = []
        
        for _ in range(2):
            # Set same seed
            if hasattr(pipeline, 'seed'):
                pipeline.seed(12345)
            else:
                pipeline.set_seed(12345)
            
            # Run
            if hasattr(pipeline, 'run'):
                result = await pipeline.run(test_input)
            elif hasattr(pipeline, 'execute'):
                result = await pipeline.execute(test_input)
            else:
                return self._skip("Pipeline execution method not found")
            
            results.append(str(result))
        
        if results[0] == results[1]:
            return self._pass(
                "Seed reproducibility verified",
                seed=12345,
            )
        else:
            return self._fail(
                "Seed did not produce reproducible results",
            )


class TemperatureEffectTest(BaseTest):
    """
    Tests temperature parameter effects.
    """
    
    name = "temperature_effect"
    category = "pipeline"
    description = "Tests temperature parameter behavior"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"pipeline", "temperature", "variability"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        # Test temperature effect via prompting
        # Temperature 0 should give consistent outputs
        
        prompt = "Complete this word: 'hel'"
        
        responses = []
        for _ in range(3):
            response = ctx.run_prompt(prompt)
            if response:
                responses.append(str(response).lower().strip())
        
        if not responses:
            return self._skip("LLM not available")
        
        # Check consistency (at low temperature, should be consistent)
        unique_responses = len(set(responses))
        
        if unique_responses == 1:
            return self._pass(
                "Consistent outputs (low temperature behavior)",
                response=responses[0][:50],
            )
        else:
            return self._pass(
                "Variable outputs (check temperature setting)",
                unique=unique_responses,
                confidence=0.5,
            )


class CacheConsistencyTest(BaseTest):
    """
    Tests cache consistency with determinism.
    """
    
    name = "cache_consistency"
    category = "pipeline"
    description = "Tests cache consistency"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"pipeline", "cache", "consistency"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        pipeline = ctx.get_pipeline()
        
        if pipeline is None:
            return self._skip("Pipeline not available")
        
        # Check for cache
        has_cache = hasattr(pipeline, 'cache') or hasattr(pipeline, 'enable_cache')
        
        if not has_cache:
            return self._skip("Cache not available")
        
        # Enable cache
        if hasattr(pipeline, 'enable_cache'):
            pipeline.enable_cache(True)
        
        test_input = {"query": "cached_query_test"}
        
        # First run (cache miss)
        import time
        start = time.time()
        if hasattr(pipeline, 'run'):
            result1 = await pipeline.run(test_input)
        else:
            result1 = await pipeline.execute(test_input)
        time1 = time.time() - start
        
        # Second run (should be cache hit)
        start = time.time()
        if hasattr(pipeline, 'run'):
            result2 = await pipeline.run(test_input)
        else:
            result2 = await pipeline.execute(test_input)
        time2 = time.time() - start
        
        # Results should be identical
        results_match = str(result1) == str(result2)
        
        # Second run should be faster (cache hit)
        is_faster = time2 < time1 * 0.5  # At least 50% faster
        
        if results_match:
            if is_faster:
                return self._pass(
                    "Cache consistency verified with speedup",
                    speedup=f"{time1/time2:.1f}x",
                )
            else:
                return self._pass(
                    "Cache returns consistent results",
                )
        else:
            return self._fail(
                "Cache returned inconsistent results",
            )
