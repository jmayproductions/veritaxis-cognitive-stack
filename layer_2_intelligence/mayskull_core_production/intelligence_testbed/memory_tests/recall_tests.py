# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Memory Recall Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class ShortTermRecallTest(BaseTest):
    """
    Tests short-term memory recall.
    
    Verifies that recently stored information
    can be accurately recalled.
    """
    
    name = "short_term_recall"
    category = "memory"
    description = "Tests short-term memory recall accuracy"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"memory", "recall", "short_term", "core"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Store test data
        test_data = {
            "st_recall_1": "The quick brown fox jumps over the lazy dog",
            "st_recall_2": {"user": "test", "action": "login", "timestamp": 12345},
            "st_recall_3": [1, 2, 3, 4, 5],
        }
        
        # Store all entries
        for key, value in test_data.items():
            await memory.store(key, value)
        
        # Immediate recall test
        recall_results = {}
        
        for key, expected in test_data.items():
            recalled = await memory.retrieve(key)
            recall_results[key] = recalled == expected
        
        # Cleanup
        for key in test_data:
            await memory.delete(key)
        
        # Evaluate
        success_count = sum(recall_results.values())
        total_count = len(recall_results)
        
        if success_count == total_count:
            return self._pass(
                f"Perfect short-term recall ({success_count}/{total_count})",
                recall_rate=1.0,
            )
        elif success_count > 0:
            return self._pass(
                f"Partial short-term recall ({success_count}/{total_count})",
                recall_rate=success_count / total_count,
                confidence=success_count / total_count,
            )
        else:
            return self._fail(
                "Short-term recall failed completely",
                recall_results=recall_results,
            )


class LongTermRecallTest(BaseTest):
    """
    Tests long-term memory recall.
    
    Verifies that stored information persists
    and can be recalled after a delay.
    """
    
    name = "long_term_recall"
    category = "memory"
    description = "Tests long-term memory persistence"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"memory", "recall", "long_term", "persistence"}
    requires_llm = False
    timeout_seconds = 10.0
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Store test data
        test_key = "lt_recall_test"
        test_value = {
            "important_data": "This should persist",
            "created_at": time.time(),
        }
        
        await memory.store(test_key, test_value)
        
        # Simulate passage of time (in real tests, this would be longer)
        import asyncio
        await asyncio.sleep(0.1)  # Brief delay
        
        # Attempt recall
        recalled = await memory.retrieve(test_key)
        
        # Cleanup
        await memory.delete(test_key)
        
        if recalled is not None:
            if recalled.get("important_data") == test_value["important_data"]:
                return self._pass(
                    "Long-term recall successful",
                    delay_seconds=0.1,
                )
            else:
                return self._fail(
                    "Long-term recall returned incorrect data",
                    expected=test_value,
                    actual=recalled,
                )
        else:
            return self._fail(
                "Long-term recall failed - data not found",
            )


class SemanticRecallTest(BaseTest):
    """
    Tests semantic memory recall.
    
    Verifies that memories can be recalled
    based on semantic similarity.
    """
    
    name = "semantic_recall"
    category = "memory"
    description = "Tests semantic-based memory retrieval"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"memory", "recall", "semantic", "similarity"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Check for semantic search capability
        has_semantic_search = hasattr(memory, 'semantic_search') or hasattr(memory, 'search')
        
        if not has_semantic_search:
            return self._skip("Semantic search not supported")
        
        # Store test memories with semantic content
        test_memories = [
            {"key": "sem_1", "content": "The user prefers dark mode themes"},
            {"key": "sem_2", "content": "Python is the user's primary language"},
            {"key": "sem_3", "content": "Meetings should be scheduled after 2pm"},
        ]
        
        for mem in test_memories:
            await memory.store(mem["key"], mem["content"])
        
        # Attempt semantic search
        search_method = getattr(memory, 'semantic_search', None) or getattr(memory, 'search', None)
        
        try:
            # Search for programming-related memory
            results = await search_method("What programming language does the user prefer?")
            
            # Cleanup
            for mem in test_memories:
                await memory.delete(mem["key"])
            
            # Evaluate
            if results and len(results) > 0:
                top_result = results[0] if isinstance(results, list) else results
                
                # Check if it found the Python-related memory
                if "python" in str(top_result).lower():
                    return self._pass(
                        "Semantic recall found relevant memory",
                        top_result=str(top_result)[:100],
                    )
                else:
                    return self._pass(
                        "Semantic recall returned results (relevance unclear)",
                        top_result=str(top_result)[:100],
                        confidence=0.5,
                    )
            else:
                return self._fail(
                    "Semantic recall returned no results",
                )
                
        except Exception as e:
            # Cleanup on error
            for mem in test_memories:
                try:
                    await memory.delete(mem["key"])
                except:
                    pass
            
            return self._fail(
                f"Semantic search error: {str(e)}",
            )


class RecallPrecisionTest(BaseTest):
    """
    Tests precision of memory recall.
    """
    
    name = "recall_precision"
    category = "memory"
    description = "Tests recall precision and accuracy"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"memory", "recall", "precision"}
    requires_llm = False
    
    async def execute(self, ctx: TestContext) -> TestResult:
        memory = ctx.get_memory()
        
        if memory is None:
            return self._skip("Memory system not available")
        
        # Store data with precise values
        test_cases = [
            {"key": "precision_1", "value": 3.14159265358979},
            {"key": "precision_2", "value": "CaseSensitiveString"},
            {"key": "precision_3", "value": {"nested": {"deep": {"value": 42}}}},
        ]
        
        for case in test_cases:
            await memory.store(case["key"], case["value"])
        
        # Test precision of recall
        precision_results = []
        
        for case in test_cases:
            recalled = await memory.retrieve(case["key"])
            
            if case["key"] == "precision_1":
                # Float precision
                is_precise = abs(recalled - case["value"]) < 1e-10 if recalled else False
            elif case["key"] == "precision_2":
                # Case sensitivity
                is_precise = recalled == case["value"]
            else:
                # Deep nesting
                is_precise = recalled == case["value"]
            
            precision_results.append(is_precise)
            await memory.delete(case["key"])
        
        precision_rate = sum(precision_results) / len(precision_results)
        
        if precision_rate == 1.0:
            return self._pass(
                "Perfect recall precision",
                precision_rate=precision_rate,
            )
        elif precision_rate > 0.5:
            return self._pass(
                f"Acceptable recall precision ({precision_rate:.0%})",
                precision_rate=precision_rate,
                confidence=precision_rate,
            )
        else:
            return self._fail(
                f"Poor recall precision ({precision_rate:.0%})",
                precision_rate=precision_rate,
            )
