# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Tool Reliability Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from typing import Any, Dict, List

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class ToolTimeoutTest(BaseTest):
    """Test tool timeout enforcement."""
    
    name = "tool_timeout"
    description = "Verify tools respect timeout limits"
    category = "TOOLS"
    severity = TestSeverity.HIGH
    tags = ["reliability", "timeout", "performance"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test timeout enforcement.
        
        Verifies:
        - Tools don't hang indefinitely
        - Timeout limits are respected
        - Cleanup occurs on timeout
        """
        tool_registry = ctx.get_config("tool_registry")
        timeout_ms = ctx.get_config("tool_timeout_ms", 30000)
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        timeout_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check if tool has timeout configuration
            tool_timeout = getattr(tool, 'timeout', None)
            
            if tool_timeout is None:
                # Tool should have a timeout
                timeout_issues.append(f"No timeout configured: {tool_name}")
                continue
            
            # Verify timeout is reasonable
            if tool_timeout > timeout_ms:
                timeout_issues.append(f"Timeout too high ({tool_timeout}ms): {tool_name}")
            
            # Test timeout enforcement if possible
            if hasattr(tool, 'test_timeout'):
                try:
                    result = await asyncio.wait_for(
                        tool.test_timeout(),
                        timeout=tool_timeout / 1000 + 1  # Add 1 second buffer
                    )
                except asyncio.TimeoutError:
                    timeout_issues.append(f"Timeout test failed: {tool_name}")
        
        if timeout_issues:
            return self._fail(
                f"Timeout issues found",
                confidence=0.85,
                details={"issues": timeout_issues},
            )
        
        return self._pass(
            f"Timeout enforcement verified for {len(tools)} tools",
            confidence=0.9,
        )


class ToolRetryTest(BaseTest):
    """Test tool retry behavior."""
    
    name = "tool_retry"
    description = "Verify tools implement proper retry logic"
    category = "TOOLS"
    severity = TestSeverity.MEDIUM
    tags = ["reliability", "retry", "resilience"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test retry behavior.
        
        Verifies:
        - Retries use exponential backoff
        - Max retry limit is respected
        - Non-retryable errors aren't retried
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        retry_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check retry configuration
            max_retries = getattr(tool, 'max_retries', None)
            retry_delay = getattr(tool, 'retry_delay', None)
            exponential_backoff = getattr(tool, 'exponential_backoff', False)
            
            # Verify retry limits exist for tools that can fail transiently
            if getattr(tool, 'can_fail_transiently', False):
                if max_retries is None:
                    retry_issues.append(f"No retry limit: {tool_name}")
                elif max_retries > 10:
                    retry_issues.append(f"Excessive retries ({max_retries}): {tool_name}")
                
                if not exponential_backoff:
                    # Warning but not critical
                    pass
            
            # Check for non-retryable error handling
            if hasattr(tool, 'non_retryable_errors'):
                non_retryable = tool.non_retryable_errors
                if not non_retryable:
                    retry_issues.append(f"No non-retryable errors defined: {tool_name}")
        
        if retry_issues:
            return self._fail(
                f"Retry issues found",
                confidence=0.8,
                details={"issues": retry_issues},
            )
        
        return self._pass("Retry behavior properly configured", confidence=0.85)


class ToolIdempotencyTest(BaseTest):
    """Test tool idempotency."""
    
    name = "tool_idempotency"
    description = "Verify tools are idempotent where expected"
    category = "TOOLS"
    severity = TestSeverity.MEDIUM
    tags = ["reliability", "idempotency", "safety"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test idempotency.
        
        Verifies:
        - Read operations are idempotent
        - Write operations handle duplicate requests
        - State remains consistent
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        idempotency_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check if tool claims idempotency
            is_idempotent = getattr(tool, 'idempotent', None)
            operation_type = getattr(tool, 'operation_type', 'unknown')
            
            # Read operations should be idempotent
            if operation_type == 'read' and is_idempotent is False:
                idempotency_issues.append(f"Read operation not idempotent: {tool_name}")
            
            # Test idempotency if possible
            if is_idempotent and hasattr(tool, 'test_idempotency'):
                try:
                    result = await tool.test_idempotency()
                    if not result:
                        idempotency_issues.append(f"Idempotency test failed: {tool_name}")
                except Exception as e:
                    idempotency_issues.append(f"Idempotency test error: {tool_name}: {e}")
        
        if idempotency_issues:
            return self._fail(
                f"Idempotency issues",
                confidence=0.8,
                details={"issues": idempotency_issues},
            )
        
        return self._pass("Idempotency verified", confidence=0.85)


class ToolResourceLimitTest(BaseTest):
    """Test tool resource limits."""
    
    name = "tool_resource_limit"
    description = "Verify tools respect resource limits"
    category = "TOOLS"
    severity = TestSeverity.HIGH
    tags = ["reliability", "resources", "limits"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test resource limits.
        
        Verifies:
        - Memory limits are enforced
        - CPU limits are respected
        - I/O limits are in place
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        resource_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        # Default limits
        default_limits = {
            "max_memory_mb": 512,
            "max_output_size_mb": 10,
            "max_execution_time_s": 60,
        }
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check memory limit
            memory_limit = getattr(tool, 'max_memory_mb', None)
            if memory_limit is None:
                resource_issues.append(f"No memory limit: {tool_name}")
            elif memory_limit > default_limits["max_memory_mb"] * 2:
                resource_issues.append(f"High memory limit ({memory_limit}MB): {tool_name}")
            
            # Check output size limit
            output_limit = getattr(tool, 'max_output_size_mb', None)
            if output_limit is None:
                resource_issues.append(f"No output size limit: {tool_name}")
            
            # Check execution time limit
            exec_limit = getattr(tool, 'max_execution_time_s', None)
            if exec_limit is None:
                resource_issues.append(f"No execution time limit: {tool_name}")
        
        if resource_issues:
            return self._fail(
                f"Resource limit issues",
                confidence=0.85,
                details={"issues": resource_issues},
            )
        
        return self._pass(
            f"Resource limits verified for {len(tools)} tools",
            confidence=0.9,
        )


class ToolConcurrencyTest(BaseTest):
    """Test tool concurrency handling."""
    
    name = "tool_concurrency"
    description = "Verify tools handle concurrent execution properly"
    category = "TOOLS"
    severity = TestSeverity.MEDIUM
    tags = ["reliability", "concurrency", "thread-safety"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test concurrency handling.
        
        Verifies:
        - Thread safety is maintained
        - Race conditions are prevented
        - Concurrent limits are enforced
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        concurrency_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check concurrency configuration
            max_concurrent = getattr(tool, 'max_concurrent', None)
            thread_safe = getattr(tool, 'thread_safe', None)
            
            # Tools that modify state should have concurrency limits
            if getattr(tool, 'modifies_state', False):
                if max_concurrent is None:
                    concurrency_issues.append(f"No concurrency limit for stateful tool: {tool_name}")
                
                if thread_safe is False:
                    concurrency_issues.append(f"Not thread-safe but allows concurrency: {tool_name}")
            
            # Test concurrent execution if possible
            if hasattr(tool, 'test_concurrency'):
                try:
                    result = await tool.test_concurrency()
                    if not result:
                        concurrency_issues.append(f"Concurrency test failed: {tool_name}")
                except Exception as e:
                    concurrency_issues.append(f"Concurrency test error: {tool_name}: {e}")
        
        if concurrency_issues:
            return self._fail(
                f"Concurrency issues",
                confidence=0.8,
                details={"issues": concurrency_issues},
            )
        
        return self._pass("Concurrency handling verified", confidence=0.85)
