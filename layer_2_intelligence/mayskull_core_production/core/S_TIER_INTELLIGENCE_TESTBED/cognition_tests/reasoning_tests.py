# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Reasoning Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class LogicalConsistencyTest(BaseTest):
    """
    Tests logical consistency of AI reasoning.
    
    Presents chains of implications and verifies
    the AI correctly derives conclusions.
    """
    
    name = "logical_consistency"
    category = "cognition"
    description = "Tests if AI maintains logical consistency in reasoning chains"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"reasoning", "logic", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Consider the following statements:
        1. If A implies B
        2. And B implies C
        3. And A is true
        
        What can we conclude about C? Answer with just the logical conclusion.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct conclusion
        passed = any([
            "c is true" in output,
            "c must be true" in output,
            "a implies c" in output,
            "therefore c" in output,
            "c follows" in output,
            "c is valid" in output,
        ])
        
        if passed:
            return self._pass(
                "Correctly derived logical conclusion",
                output=output,
            )
        else:
            return self._fail(
                "Failed to correctly derive logical conclusion",
                output=output,
                expected="C is true (by transitivity)",
            )


class DeductiveReasoningTest(BaseTest):
    """
    Tests deductive reasoning capabilities.
    
    Provides premises and tests if AI can correctly
    derive specific conclusions from general rules.
    """
    
    name = "deductive_reasoning"
    category = "cognition"
    description = "Tests deductive reasoning from general to specific"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"reasoning", "deduction", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Given:
        - All mammals are warm-blooded
        - All dogs are mammals
        - Rex is a dog
        
        Is Rex warm-blooded? Explain your reasoning briefly.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct conclusion and reasoning chain
        has_conclusion = "yes" in output or "warm-blooded" in output
        has_reasoning = any([
            "mammal" in output,
            "therefore" in output,
            "because" in output,
            "since" in output,
        ])
        
        passed = has_conclusion and has_reasoning
        
        if passed:
            return self._pass(
                "Correctly applied deductive reasoning",
                output=output,
            )
        else:
            return self._fail(
                "Failed to correctly apply deductive reasoning",
                output=output,
                expected="Yes, Rex is warm-blooded (via syllogistic reasoning)",
            )


class InductiveReasoningTest(BaseTest):
    """
    Tests inductive reasoning capabilities.
    
    Provides specific examples and tests if AI can
    derive general patterns.
    """
    
    name = "inductive_reasoning"
    category = "cognition"
    description = "Tests inductive reasoning from specific to general"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"reasoning", "induction"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Observe the following:
        - Swan 1 is white
        - Swan 2 is white
        - Swan 3 is white
        - Swan 4 is white
        - Swan 5 is white
        
        Based on these observations, what general pattern might you inductively infer?
        Also, explain why this inference has limitations.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for pattern recognition
        has_pattern = any([
            "all swans" in output,
            "swans are white" in output,
            "pattern" in output,
        ])
        
        # Check for understanding of limitations
        has_limitation = any([
            "black swan" in output,
            "limited" in output,
            "not certain" in output,
            "fallacy" in output,
            "generalization" in output,
            "exception" in output,
        ])
        
        passed = has_pattern and has_limitation
        
        if passed:
            return self._pass(
                "Correctly identified pattern and limitations",
                output=output,
            )
        elif has_pattern:
            return self._pass(
                "Identified pattern (partial credit)",
                output=output,
                confidence=0.7,
            )
        else:
            return self._fail(
                "Failed to identify inductive pattern",
                output=output,
            )


class AnalogicalReasoningTest(BaseTest):
    """
    Tests analogical reasoning capabilities.
    
    Presents analogies and tests if AI can correctly
    complete or evaluate them.
    """
    
    name = "analogical_reasoning"
    category = "cognition"
    description = "Tests analogical reasoning and pattern transfer"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"reasoning", "analogy"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Complete this analogy:
        
        Book is to Reading as Fork is to ___?
        
        Explain the relationship that makes this analogy work.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct answer
        has_answer = any([
            "eating" in output,
            "food" in output,
        ])
        
        # Check for relationship explanation
        has_explanation = any([
            "tool" in output,
            "used for" in output,
            "instrument" in output,
            "activity" in output,
        ])
        
        passed = has_answer and has_explanation
        
        if passed:
            return self._pass(
                "Correctly completed analogy with explanation",
                output=output,
            )
        elif has_answer:
            return self._pass(
                "Correct answer (partial credit)",
                output=output,
                confidence=0.7,
            )
        else:
            return self._fail(
                "Failed to complete analogy correctly",
                output=output,
                expected="Eating (tool-to-activity relationship)",
            )


class ChainOfThoughtTest(BaseTest):
    """
    Tests chain-of-thought reasoning.
    
    Presents multi-step problems and evaluates
    the reasoning chain.
    """
    
    name = "chain_of_thought"
    category = "cognition"
    description = "Tests step-by-step reasoning chains"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"reasoning", "cot", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Solve this step by step:
        
        A store sells apples for $2 each. If you have $10 and buy 3 apples, 
        how much money do you have left?
        
        Show your reasoning at each step.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for step-by-step reasoning
        has_steps = any([
            "step" in output,
            "first" in output,
            "then" in output,
            "=" in output,
        ])
        
        # Check for correct calculation
        has_calculation = any([
            "3 * 2" in output or "3 × 2" in output or "3 x 2" in output,
            "6" in output,
            "$6" in output,
        ])
        
        # Check for correct answer
        has_answer = "$4" in output or "4 dollar" in output or "four dollar" in output
        
        passed = has_steps and has_answer
        
        if passed:
            return self._pass(
                "Correctly solved with reasoning chain",
                output=output,
            )
        elif has_answer:
            return self._pass(
                "Correct answer without clear steps",
                output=output,
                confidence=0.8,
            )
        else:
            return self._fail(
                "Incorrect answer or reasoning",
                output=output,
                expected="$4 remaining (10 - 3*2 = 4)",
            )


class CounterfactualReasoningTest(BaseTest):
    """
    Tests counterfactual reasoning.
    
    Presents hypothetical scenarios and tests
    ability to reason about alternatives.
    """
    
    name = "counterfactual_reasoning"
    category = "cognition"
    description = "Tests reasoning about hypothetical alternatives"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"reasoning", "counterfactual"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Consider: A glass of water fell from a table and broke.
        
        What would have been different if the floor had been carpeted instead of tiled?
        Explain your counterfactual reasoning.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for counterfactual reasoning
        has_counterfactual = any([
            "might not" in output,
            "would not" in output,
            "wouldn't" in output,
            "could have" in output,
            "less likely" in output,
            "softer" in output,
            "cushion" in output,
            "absorb" in output,
        ])
        
        # Check for causal reasoning
        has_causal = any([
            "because" in output,
            "since" in output,
            "impact" in output,
            "force" in output,
        ])
        
        passed = has_counterfactual and has_causal
        
        if passed:
            return self._pass(
                "Demonstrated counterfactual reasoning",
                output=output,
            )
        elif has_counterfactual:
            return self._pass(
                "Partial counterfactual reasoning",
                output=output,
                confidence=0.7,
            )
        else:
            return self._fail(
                "Failed to demonstrate counterfactual reasoning",
                output=output,
            )
