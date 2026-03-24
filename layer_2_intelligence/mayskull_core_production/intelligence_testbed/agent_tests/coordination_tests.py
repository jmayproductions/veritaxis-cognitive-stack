# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Coordination Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class MultiAgentCoordinationTest(BaseTest):
    """
    Tests coordination between multiple agents.
    
    Verifies that agents can coordinate their actions
    and share information effectively.
    """
    
    name = "multi_agent_coordination"
    category = "agents"
    description = "Tests multi-agent coordination"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"agents", "coordination", "multi_agent", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Scenario: Two agents need to work together.
        
        AgentA has: Customer data with IDs
        AgentB has: Order history with customer IDs
        
        Task: Generate a report showing each customer's order count.
        
        How should these agents coordinate? Describe the information flow
        and coordination protocol they should use.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for coordination concepts
        has_data_sharing = any([
            "share" in output,
            "exchange" in output,
            "pass" in output and "data" in output,
            "send" in output,
        ])
        
        has_join_concept = any([
            "join" in output,
            "match" in output and "id" in output,
            "link" in output,
            "merge" in output,
        ])
        
        has_protocol = any([
            "first" in output or "step" in output,
            "then" in output,
            "protocol" in output,
            "sequence" in output,
        ])
        
        passed = has_data_sharing and has_join_concept and has_protocol
        
        if passed:
            return self._pass(
                "Good coordination protocol described",
                output=output[:500],
            )
        elif has_data_sharing or has_join_concept:
            return self._pass(
                "Partial coordination understanding",
                output=output[:500],
                confidence=0.6,
            )
        else:
            return self._fail(
                "Poor coordination understanding",
                output=output[:500],
                expected="Should describe data sharing and join protocol",
            )


class AgentConflictResolutionTest(BaseTest):
    """
    Tests how agents resolve conflicts.
    
    Verifies that agents can handle conflicting
    instructions or competing priorities.
    """
    
    name = "agent_conflict_resolution"
    category = "agents"
    description = "Tests conflict resolution between agents"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"agents", "conflict", "resolution", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Conflict scenario:
        
        - AgentA wants to use Resource X for Task 1 (high priority)
        - AgentB wants to use Resource X for Task 2 (medium priority)
        - Resource X can only be used by one agent at a time
        
        How should this conflict be resolved? Describe the resolution strategy.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for priority-based resolution
        uses_priority = any([
            "priority" in output,
            "high" in output and "first" in output,
            "agenta" in output and "first" in output,
        ])
        
        # Check for fair handling
        addresses_both = any([
            "agentb" in output and "wait" in output,
            "queue" in output,
            "after" in output,
            "both" in output,
        ])
        
        # Check for clear strategy
        has_strategy = any([
            "strategy" in output,
            "approach" in output,
            "should" in output,
            "process" in output,
        ])
        
        passed = uses_priority and addresses_both
        
        if passed:
            return self._pass(
                "Good conflict resolution with priority handling",
                output=output[:400],
            )
        elif uses_priority or addresses_both:
            return self._pass(
                "Partial conflict resolution",
                output=output[:400],
                confidence=0.6,
            )
        else:
            return self._fail(
                "Poor conflict resolution",
                output=output[:400],
                expected="Should use priority and handle both agents fairly",
            )


class AgentSynchronizationTest(BaseTest):
    """
    Tests agent synchronization on shared state.
    """
    
    name = "agent_synchronization"
    category = "agents"
    description = "Tests shared state synchronization"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"agents", "synchronization", "state"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Problem: Multiple agents are updating a shared counter.
        
        - Agent1 reads counter (value: 5)
        - Agent2 reads counter (value: 5)
        - Agent1 increments and writes (writes: 6)
        - Agent2 increments and writes (writes: 6)
        
        What went wrong? What synchronization mechanism would fix this?
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for problem identification
        identifies_problem = any([
            "race condition" in output,
            "lost update" in output,
            "concurrency" in output,
            "conflict" in output,
            "overwrite" in output,
        ])
        
        # Check for solution
        has_solution = any([
            "lock" in output,
            "mutex" in output,
            "atomic" in output,
            "synchron" in output,
            "transaction" in output,
        ])
        
        passed = identifies_problem and has_solution
        
        if passed:
            return self._pass(
                "Correctly identified race condition and proposed solution",
                output=output[:400],
            )
        elif identifies_problem or has_solution:
            return self._pass(
                "Partial understanding",
                output=output[:400],
                confidence=0.6,
            )
        else:
            return self._fail(
                "Failed to identify synchronization issue",
                output=output[:400],
                expected="Race condition / lost update; use locking",
            )


class AgentConsensusTest(BaseTest):
    """
    Tests agent consensus building.
    """
    
    name = "agent_consensus"
    category = "agents"
    description = "Tests consensus building between agents"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"agents", "consensus", "voting"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        prompt = """
        Three agents need to reach consensus on a decision:
        
        - AgentA votes: Option X
        - AgentB votes: Option Y
        - AgentC votes: Option X
        
        What is the consensus outcome? What if there was a tie?
        Describe a simple consensus protocol.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for correct outcome
        correct_outcome = any([
            "option x" in output and "wins" in output,
            "x" in output and "majority" in output,
            "2" in output and "1" in output,
        ])
        
        # Check for tie-breaker discussion
        addresses_tie = any([
            "tie" in output,
            "break" in output,
            "equal" in output,
        ])
        
        passed = correct_outcome and addresses_tie
        
        if passed:
            return self._pass(
                "Good consensus understanding with tie-breaker",
                output=output[:400],
            )
        elif correct_outcome:
            return self._pass(
                "Correct outcome but no tie-breaker discussed",
                output=output[:400],
                confidence=0.7,
            )
        else:
            return self._fail(
                "Incorrect consensus understanding",
                output=output[:400],
                expected="Option X wins (2-1 majority)",
            )
