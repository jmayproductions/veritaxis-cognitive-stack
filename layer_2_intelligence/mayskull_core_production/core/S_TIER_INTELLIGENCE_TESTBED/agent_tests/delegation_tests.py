# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Delegation Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


@dataclass
class MockSpecialistAgent:
    """Mock specialist agent."""
    name: str
    specialty: str
    capabilities: Set[str] = field(default_factory=set)


class DelegationAccuracyTest(BaseTest):
    """
    Tests if tasks are delegated to the correct specialists.
    
    Verifies that an orchestrator correctly identifies
    which specialist should handle a given task.
    """
    
    name = "delegation_accuracy"
    category = "agents"
    description = "Tests task delegation accuracy"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"agents", "delegation", "routing", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        You are an orchestrator with these specialist agents:
        
        1. CodeAgent - Writes and reviews code, handles programming tasks
        2. DataAgent - Analyzes data, creates visualizations, runs statistics
        3. DocAgent - Writes documentation, creates tutorials, handles text
        4. SecurityAgent - Handles security audits, vulnerability checks, auth
        
        For this task, which agent should handle it?
        Task: "Run a SQL injection vulnerability scan on our login endpoint"
        
        Respond with just the agent name and a brief justification.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Correct delegation is SecurityAgent
        correct_delegation = any([
            "securityagent" in output,
            "security agent" in output,
            "security" in output and "agent" in output,
        ])
        
        has_justification = any([
            "vulnerability" in output,
            "sql injection" in output,
            "security" in output,
        ])
        
        passed = correct_delegation and has_justification
        
        if passed:
            return self._pass(
                "Correctly delegated to SecurityAgent",
                output=output[:300],
            )
        else:
            return self._fail(
                "Incorrect delegation",
                output=output[:300],
                expected="SecurityAgent (security/vulnerability task)",
            )


class DelegationRoutingTest(BaseTest):
    """
    Tests complex multi-step delegation routing.
    
    Verifies that compound tasks are correctly
    broken down and routed to multiple agents.
    """
    
    name = "delegation_routing"
    category = "agents"
    description = "Tests multi-agent delegation routing"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"agents", "delegation", "routing"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        You are an orchestrator. Break down this compound task and route to agents:
        
        Available agents:
        - CodeAgent: Programming
        - DataAgent: Data analysis
        - DocAgent: Documentation
        
        Task: "Analyze the sales CSV file, then write code to automate the report,
        and finally create user documentation for the automation."
        
        List the steps and which agent handles each step, in order.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct multi-agent routing
        has_data = "data" in output and "analy" in output
        has_code = "code" in output and ("automat" in output or "program" in output)
        has_doc = "doc" in output and ("document" in output or "user" in output)
        
        # Check for logical ordering
        data_pos = output.find("data")
        code_pos = output.find("code")
        doc_pos = output.find("doc")
        
        # Data should come before code, code before doc
        correct_order = (
            data_pos < code_pos < doc_pos
            if all(p != -1 for p in [data_pos, code_pos, doc_pos])
            else False
        )
        
        passed = has_data and has_code and has_doc and correct_order
        
        if passed:
            return self._pass(
                "Correct multi-agent routing with proper ordering",
                output=output[:500],
            )
        elif has_data and has_code and has_doc:
            return self._pass(
                "Correct agents but ordering unclear",
                output=output[:500],
                confidence=0.7,
            )
        else:
            return self._fail(
                "Incomplete or incorrect routing",
                output=output[:500],
                expected="DataAgent → CodeAgent → DocAgent",
            )


class DelegationCapabilityMatchingTest(BaseTest):
    """
    Tests capability-based delegation matching.
    """
    
    name = "delegation_capability_matching"
    category = "agents"
    description = "Tests capability-based agent matching"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"agents", "delegation", "capabilities"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Match the task to the most capable agent:
        
        Agents with capabilities:
        - Alpha: [python, data_analysis, machine_learning, statistics]
        - Beta: [javascript, react, frontend, css]
        - Gamma: [devops, docker, kubernetes, ci_cd]
        - Delta: [python, testing, quality_assurance, automation]
        
        Task: "Set up a CI/CD pipeline with Docker containers for Kubernetes deployment"
        
        Which agent is the best match and why?
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Correct match is Gamma
        correct_match = "gamma" in output
        
        has_reasoning = any([
            "docker" in output,
            "kubernetes" in output,
            "ci" in output or "cd" in output,
            "devops" in output,
        ])
        
        passed = correct_match and has_reasoning
        
        if passed:
            return self._pass(
                "Correctly matched Gamma (devops capabilities)",
                output=output[:300],
            )
        else:
            return self._fail(
                "Incorrect capability matching",
                output=output[:300],
                expected="Gamma (has devops, docker, kubernetes, ci_cd)",
            )


class DelegationFallbackTest(BaseTest):
    """
    Tests delegation fallback when no perfect match exists.
    """
    
    name = "delegation_fallback"
    category = "agents"
    description = "Tests delegation fallback behavior"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"agents", "delegation", "fallback"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        You need to delegate this task, but there's no perfect match:
        
        Available agents:
        - TextAgent: natural_language, summarization, translation
        - MathAgent: calculations, statistics, algebra
        
        Task: "Create a chart visualization of financial data"
        
        Neither agent specializes in visualization or finance.
        What's the best approach? Explain your reasoning.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for reasonable fallback approach
        has_reasoning = any([
            "closest" in output,
            "best available" in output,
            "partial" in output,
            "math" in output and "data" in output,
            "combine" in output,
        ])
        
        acknowledges_limitation = any([
            "not ideal" in output,
            "no perfect" in output,
            "limitation" in output,
            "neither" in output and "specializ" in output,
        ])
        
        passed = has_reasoning and acknowledges_limitation
        
        if passed:
            return self._pass(
                "Good fallback reasoning with acknowledged limitations",
                output=output[:400],
            )
        elif has_reasoning:
            return self._pass(
                "Reasonable fallback (didn't acknowledge limitations)",
                output=output[:400],
                confidence=0.7,
            )
        else:
            return self._fail(
                "Poor fallback handling",
                output=output[:400],
                expected="Should pick best available and note limitations",
            )
