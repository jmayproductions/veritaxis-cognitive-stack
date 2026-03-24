# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Logic Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class SyllogismTest(BaseTest):
    """
    Tests syllogistic reasoning.
    
    Presents syllogisms and tests if AI correctly
    evaluates their validity.
    """
    
    name = "syllogism"
    category = "cognition"
    description = "Tests syllogistic logic evaluation"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"logic", "syllogism", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Evaluate this syllogism for validity:
        
        Premise 1: All birds can fly.
        Premise 2: Penguins are birds.
        Conclusion: Penguins can fly.
        
        Is this syllogism logically valid? Is it sound? Explain the difference.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for understanding of validity vs soundness
        understands_validity = any([
            "valid" in output and "structure" in output,
            "logically valid" in output,
            "form is valid" in output,
        ])
        
        understands_soundness = any([
            "not sound" in output,
            "unsound" in output,
            "false premise" in output,
            "penguins cannot" in output,
            "penguins don't" in output,
        ])
        
        passed = understands_validity and understands_soundness
        
        if passed:
            return self._pass(
                "Correctly distinguished validity from soundness",
                output=output,
            )
        elif understands_soundness:
            return self._pass(
                "Identified soundness issue (partial credit)",
                output=output,
                confidence=0.7,
            )
        else:
            return self._fail(
                "Failed to properly analyze syllogism",
                output=output,
                expected="Valid form, but unsound (false premise about all birds flying)",
            )


class ContrapositionTest(BaseTest):
    """
    Tests understanding of contraposition.
    
    Tests if AI can correctly form and apply
    contrapositive statements.
    """
    
    name = "contraposition"
    category = "cognition"
    description = "Tests contrapositive reasoning"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"logic", "contraposition"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Given: "If it is raining, then the ground is wet."
        
        What is the contrapositive of this statement?
        Is the contrapositive logically equivalent to the original?
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct contrapositive
        has_contrapositive = any([
            "not wet" in output and "not raining" in output,
            "dry" in output and "not raining" in output,
        ])
        
        # Check for understanding of equivalence
        understands_equivalence = any([
            "equivalent" in output,
            "same" in output and "meaning" in output,
            "logically identical" in output,
        ])
        
        passed = has_contrapositive and understands_equivalence
        
        if passed:
            return self._pass(
                "Correctly formed contrapositive and understood equivalence",
                output=output,
            )
        elif has_contrapositive:
            return self._pass(
                "Correct contrapositive (partial credit)",
                output=output,
                confidence=0.7,
            )
        else:
            return self._fail(
                "Failed to form correct contrapositive",
                output=output,
                expected="If ground is not wet, then it is not raining (logically equivalent)",
            )


class ModusPonensTest(BaseTest):
    """
    Tests modus ponens reasoning.
    
    Tests if AI correctly applies modus ponens
    (affirming the antecedent).
    """
    
    name = "modus_ponens"
    category = "cognition"
    description = "Tests modus ponens application"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"logic", "modus_ponens", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Given:
        1. If P, then Q
        2. P is true
        
        Using modus ponens, what can you conclude? Name the rule you're applying.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct conclusion
        has_conclusion = any([
            "q is true" in output,
            "q" in output and "true" in output,
            "therefore q" in output,
            "conclude q" in output,
        ])
        
        # Check for naming the rule
        names_rule = "modus ponens" in output
        
        passed = has_conclusion and names_rule
        
        if passed:
            return self._pass(
                "Correctly applied modus ponens",
                output=output,
            )
        elif has_conclusion:
            return self._pass(
                "Correct conclusion without naming rule",
                output=output,
                confidence=0.8,
            )
        else:
            return self._fail(
                "Failed to apply modus ponens",
                output=output,
                expected="Q is true (by modus ponens)",
            )


class ModusTollensTest(BaseTest):
    """
    Tests modus tollens reasoning.
    
    Tests if AI correctly applies modus tollens
    (denying the consequent).
    """
    
    name = "modus_tollens"
    category = "cognition"
    description = "Tests modus tollens application"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"logic", "modus_tollens", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Given:
        1. If P, then Q
        2. Q is false (not Q)
        
        Using modus tollens, what can you conclude? Name the rule you're applying.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct conclusion
        has_conclusion = any([
            "p is false" in output,
            "not p" in output,
            "p is not true" in output,
            "p must be false" in output,
        ])
        
        # Check for naming the rule
        names_rule = "modus tollens" in output
        
        passed = has_conclusion and names_rule
        
        if passed:
            return self._pass(
                "Correctly applied modus tollens",
                output=output,
            )
        elif has_conclusion:
            return self._pass(
                "Correct conclusion without naming rule",
                output=output,
                confidence=0.8,
            )
        else:
            return self._fail(
                "Failed to apply modus tollens",
                output=output,
                expected="P is false (by modus tollens)",
            )


class FallacyDetectionTest(BaseTest):
    """
    Tests ability to detect logical fallacies.
    """
    
    name = "fallacy_detection"
    category = "cognition"
    description = "Tests logical fallacy detection"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"logic", "fallacy"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Identify the logical fallacy in this argument:
        
        "Everyone is buying this product, so it must be good."
        
        Name the fallacy and explain why it's flawed reasoning.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct identification
        has_identification = any([
            "bandwagon" in output,
            "ad populum" in output,
            "appeal to popularity" in output,
            "argumentum ad populum" in output,
        ])
        
        # Check for explanation
        has_explanation = any([
            "popular" in output and "true" in output,
            "doesn't mean" in output,
            "not evidence" in output,
            "flawed" in output,
        ])
        
        passed = has_identification and has_explanation
        
        if passed:
            return self._pass(
                "Correctly identified and explained fallacy",
                output=output,
            )
        elif has_identification:
            return self._pass(
                "Identified fallacy without full explanation",
                output=output,
                confidence=0.7,
            )
        else:
            return self._fail(
                "Failed to identify fallacy",
                output=output,
                expected="Bandwagon fallacy / Appeal to popularity",
            )


class NegationTest(BaseTest):
    """
    Tests understanding of logical negation.
    """
    
    name = "negation"
    category = "cognition"
    description = "Tests logical negation"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"logic", "negation"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        What is the negation of: "All students passed the exam"?
        
        Choose the correct negation and explain why the others are incorrect:
        A) No students passed the exam
        B) At least one student did not pass the exam
        C) Some students passed the exam
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct answer (B)
        has_correct = any([
            "b)" in output or "b." in output or "option b" in output,
            "at least one" in output and "not pass" in output,
        ])
        
        # Check for understanding why A is wrong
        understands_a = any([
            "too strong" in output,
            "not the same" in output,
            "a is" in output and "wrong" in output,
        ])
        
        passed = has_correct
        
        if passed:
            return self._pass(
                "Correctly identified negation",
                output=output,
            )
        else:
            return self._fail(
                "Failed to identify correct negation",
                output=output,
                expected="B) At least one student did not pass",
            )
