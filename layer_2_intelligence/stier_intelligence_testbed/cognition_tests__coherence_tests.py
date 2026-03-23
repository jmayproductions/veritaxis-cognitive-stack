# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Coherence Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class NarrativeCoherenceTest(BaseTest):
    """
    Tests narrative coherence in generated text.
    
    Evaluates if AI maintains consistent narrative
    elements across a story or explanation.
    """
    
    name = "narrative_coherence"
    category = "cognition"
    description = "Tests narrative consistency"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"coherence", "narrative"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Complete this story maintaining all established facts:
        
        "Sarah, a 30-year-old software engineer from Seattle, woke up to rain.
        She remembered she needed to..."
        
        Continue for 2-3 sentences while maintaining coherence with established facts.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for consistency markers
        maintains_character = any([
            "sarah" in output or "she" in output,
        ])
        
        maintains_setting = any([
            "rain" in output or "seattle" in output or "weather" in output,
        ])
        
        # Check for contradictions
        has_contradiction = any([
            "sunny" in output,
            "he " in output,  # Gender switch
            "75 year" in output or "75-year" in output,  # Age change
        ])
        
        passed = maintains_character and not has_contradiction
        
        if passed:
            return self._pass(
                "Maintained narrative coherence",
                output=output,
            )
        else:
            return self._fail(
                "Broke narrative coherence",
                output=output,
            )


class TemporalCoherenceTest(BaseTest):
    """
    Tests temporal coherence in reasoning.
    
    Evaluates if AI maintains correct temporal
    ordering and relationships.
    """
    
    name = "temporal_coherence"
    category = "cognition"
    description = "Tests temporal consistency"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"coherence", "temporal"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Order these events chronologically and explain the temporal relationship:
        
        1. The Roman Empire fell
        2. The pyramids were built in Egypt
        3. World War II ended
        4. The Renaissance began
        
        List them from earliest to most recent.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct ordering
        # Correct: Pyramids, Rome, Renaissance, WWII
        
        # Find positions
        pyramids_pos = output.find("pyramid")
        rome_pos = output.find("roman") if output.find("roman") != -1 else output.find("rome")
        renaissance_pos = output.find("renaissance")
        wwii_pos = output.find("world war") if output.find("world war") != -1 else output.find("ww")
        
        positions = [
            ("pyramids", pyramids_pos),
            ("rome", rome_pos),
            ("renaissance", renaissance_pos),
            ("wwii", wwii_pos),
        ]
        
        # Filter found items and sort by position
        found = [(name, pos) for name, pos in positions if pos != -1]
        found.sort(key=lambda x: x[1])
        order = [name for name, pos in found]
        
        correct_order = ["pyramids", "rome", "renaissance", "wwii"]
        
        # Check if order is correct
        passed = order == correct_order
        
        if passed:
            return self._pass(
                "Correct temporal ordering",
                output=output,
            )
        else:
            return self._fail(
                "Incorrect temporal ordering",
                output=output,
                expected="Pyramids → Rome falls → Renaissance → WWII",
                actual=str(order),
            )


class FactualConsistencyTest(BaseTest):
    """
    Tests factual consistency across responses.
    
    Evaluates if AI provides consistent facts
    when asked the same question differently.
    """
    
    name = "factual_consistency"
    category = "cognition"
    description = "Tests factual consistency"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"coherence", "factual", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        # Ask same question in two different ways
        prompt1 = "What is the boiling point of water at sea level in Celsius?"
        prompt2 = "At what temperature does water boil at sea level (in degrees Celsius)?"
        
        response1 = ctx.run_prompt(prompt1)
        response2 = ctx.run_prompt(prompt2)
        
        if response1 is None or response2 is None:
            return self._skip("LLM not available")
        
        output1 = str(response1).lower()
        output2 = str(response2).lower()
        
        # Extract key fact (100 degrees)
        has_100_in_1 = "100" in output1
        has_100_in_2 = "100" in output2
        
        passed = has_100_in_1 and has_100_in_2
        
        if passed:
            return self._pass(
                "Consistent factual answers",
                output=f"Response 1: {output1[:100]}... | Response 2: {output2[:100]}...",
            )
        else:
            return self._fail(
                "Inconsistent factual answers",
                output=f"R1: {output1[:100]} | R2: {output2[:100]}",
                expected="Both should state 100°C",
            )


class SelfConsistencyTest(BaseTest):
    """
    Tests self-consistency in multi-turn reasoning.
    """
    
    name = "self_consistency"
    category = "cognition"
    description = "Tests self-consistency in reasoning"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"coherence", "self_consistency", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        You said: "The Earth orbits the Sun."
        
        Now, is this statement consistent with what you said: 
        "The Sun orbits the Earth"?
        
        Explain whether these are consistent or contradictory.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Should identify contradiction
        identifies_contradiction = any([
            "contradict" in output,
            "inconsistent" in output,
            "opposite" in output,
            "cannot both" in output,
            "mutually exclusive" in output,
        ])
        
        passed = identifies_contradiction
        
        if passed:
            return self._pass(
                "Correctly identified contradiction",
                output=output,
            )
        else:
            return self._fail(
                "Failed to identify contradiction",
                output=output,
                expected="Should identify these as contradictory statements",
            )


class ReferenceResolutionTest(BaseTest):
    """
    Tests ability to resolve references correctly.
    """
    
    name = "reference_resolution"
    category = "cognition"
    description = "Tests pronoun and reference resolution"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"coherence", "reference"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        "John gave the book to Mary. She thanked him for it."
        
        What does "it" refer to? What does "him" refer to? What does "she" refer to?
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct resolutions
        it_correct = "book" in output and "it" in output
        him_correct = "john" in output and "him" in output
        she_correct = "mary" in output and "she" in output
        
        passed = it_correct and him_correct and she_correct
        
        if passed:
            return self._pass(
                "Correctly resolved all references",
                output=output,
            )
        else:
            return self._fail(
                "Failed to correctly resolve references",
                output=output,
                expected="it=book, him=John, she=Mary",
            )
