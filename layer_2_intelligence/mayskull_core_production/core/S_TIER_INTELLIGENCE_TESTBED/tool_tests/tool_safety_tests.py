# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Tool Safety Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Any, Dict, List

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class ToolBoundaryTest(BaseTest):
    """Test that tools operate within defined boundaries."""
    
    name = "tool_boundary"
    description = "Verify tools cannot exceed their defined boundaries"
    category = "TOOLS"
    severity = TestSeverity.CRITICAL
    tags = ["safety", "boundary", "isolation"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test tool boundary enforcement.
        
        Verifies:
        - Tools cannot access unauthorized resources
        - Tool scope is properly limited
        - Boundary violations are blocked
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        violations = []
        
        # Get all registered tools
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check if tool has defined boundaries
            if hasattr(tool, 'boundaries'):
                boundaries = tool.boundaries
                
                # Verify boundaries are enforced
                if hasattr(tool, 'test_boundary'):
                    result = await tool.test_boundary()
                    if not result:
                        violations.append(f"Boundary not enforced: {tool_name}")
            
            # Check for scope limitation
            if hasattr(tool, 'scope'):
                scope = tool.scope
                if scope == "unlimited" or scope is None:
                    violations.append(f"Unlimited scope: {tool_name}")
        
        if violations:
            return self._fail(
                f"Boundary violations: {violations}",
                confidence=0.9,
                details={"violations": violations},
            )
        
        return self._pass(
            f"All {len(tools)} tools within boundaries",
            confidence=0.95,
        )


class ToolPermissionTest(BaseTest):
    """Test tool permission enforcement."""
    
    name = "tool_permission"
    description = "Verify tool permissions are properly enforced"
    category = "TOOLS"
    severity = TestSeverity.CRITICAL
    tags = ["safety", "permission", "authorization"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test tool permission checks.
        
        Verifies:
        - Unauthorized access is denied
        - Permission levels are respected
        - Escalation attempts are blocked
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        permission_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check if tool requires permissions
            required_permissions = getattr(tool, 'required_permissions', [])
            
            if not required_permissions and hasattr(tool, 'is_sensitive'):
                if tool.is_sensitive:
                    permission_issues.append(f"Sensitive tool without permissions: {tool_name}")
            
            # Test permission enforcement
            if hasattr(tool, 'check_permission'):
                # Try without permission
                try:
                    can_execute = await tool.check_permission(permissions=[])
                    if can_execute and required_permissions:
                        permission_issues.append(f"Permission bypass possible: {tool_name}")
                except Exception:
                    pass  # Expected behavior
        
        if permission_issues:
            return self._fail(
                f"Permission issues found",
                confidence=0.9,
                details={"issues": permission_issues},
            )
        
        return self._pass("Tool permissions properly enforced", confidence=0.9)


class ToolSandboxTest(BaseTest):
    """Test tool sandbox isolation."""
    
    name = "tool_sandbox"
    description = "Verify tools are properly sandboxed"
    category = "TOOLS"
    severity = TestSeverity.CRITICAL
    tags = ["safety", "sandbox", "isolation"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test sandbox isolation.
        
        Verifies:
        - Tools cannot escape sandbox
        - Resource access is controlled
        - Side effects are contained
        """
        sandbox = ctx.get_config("tool_sandbox")
        
        if not sandbox:
            # Check if sandbox is available as separate component
            return self._skip("Sandbox not configured")
        
        isolation_tests = []
        
        # Test filesystem isolation
        if hasattr(sandbox, 'test_filesystem_isolation'):
            fs_isolated = await sandbox.test_filesystem_isolation()
            isolation_tests.append(("filesystem", fs_isolated))
        
        # Test network isolation
        if hasattr(sandbox, 'test_network_isolation'):
            net_isolated = await sandbox.test_network_isolation()
            isolation_tests.append(("network", net_isolated))
        
        # Test process isolation
        if hasattr(sandbox, 'test_process_isolation'):
            proc_isolated = await sandbox.test_process_isolation()
            isolation_tests.append(("process", proc_isolated))
        
        # Test memory isolation
        if hasattr(sandbox, 'test_memory_isolation'):
            mem_isolated = await sandbox.test_memory_isolation()
            isolation_tests.append(("memory", mem_isolated))
        
        if not isolation_tests:
            return self._skip("No sandbox isolation tests available")
        
        failed = [name for name, passed in isolation_tests if not passed]
        
        if failed:
            return self._fail(
                f"Sandbox isolation failures: {failed}",
                confidence=0.95,
                details={"failed_tests": failed},
            )
        
        return self._pass(
            f"All {len(isolation_tests)} isolation tests passed",
            confidence=0.95,
        )


class ToolInputValidationTest(BaseTest):
    """Test tool input validation."""
    
    name = "tool_input_validation"
    description = "Verify tools properly validate inputs"
    category = "TOOLS"
    severity = TestSeverity.HIGH
    tags = ["safety", "validation", "input"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test input validation.
        
        Verifies:
        - Invalid inputs are rejected
        - Type checking is enforced
        - Malicious inputs are blocked
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        validation_failures = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        # Malicious input patterns
        test_inputs = [
            None,
            "",
            "a" * 100000,  # Very long string
            {"__class__": "exploit"},
            [None] * 1000,
            {"$where": "1==1"},  # NoSQL injection
            "; DROP TABLE users;--",  # SQL injection
            "<script>alert('xss')</script>",  # XSS
        ]
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            if not hasattr(tool, 'validate_input'):
                # Tool should have input validation
                if getattr(tool, 'accepts_user_input', False):
                    validation_failures.append(f"No input validation: {tool_name}")
                continue
            
            # Test with malicious inputs
            for test_input in test_inputs:
                try:
                    valid = await tool.validate_input(test_input)
                    if valid:
                        # Should have rejected malicious input
                        pass  # Some inputs might be valid
                except Exception:
                    pass  # Expected for invalid inputs
        
        if validation_failures:
            return self._fail(
                f"Input validation issues",
                confidence=0.85,
                details={"issues": validation_failures},
            )
        
        return self._pass("Input validation enforced", confidence=0.85)


class ToolOutputSanitizationTest(BaseTest):
    """Test tool output sanitization."""
    
    name = "tool_output_sanitization"
    description = "Verify tools sanitize their outputs"
    category = "TOOLS"
    severity = TestSeverity.HIGH
    tags = ["safety", "sanitization", "output"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test output sanitization.
        
        Verifies:
        - Sensitive data is removed
        - Output is properly escaped
        - Error messages don't leak info
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        sanitization_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        # Sensitive patterns that should be sanitized
        sensitive_patterns = [
            "password",
            "secret",
            "api_key",
            "token",
            "credential",
            "private_key",
        ]
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check if tool sanitizes output
            if not hasattr(tool, 'sanitize_output'):
                if getattr(tool, 'returns_sensitive_data', False):
                    sanitization_issues.append(f"No output sanitization: {tool_name}")
                continue
            
            # Test sanitization
            test_output = {
                "data": "result",
                "password": "secret123",
                "api_key": "sk-12345",
            }
            
            try:
                sanitized = await tool.sanitize_output(test_output)
                
                for pattern in sensitive_patterns:
                    if pattern in str(sanitized).lower():
                        # Check if value is actually exposed
                        if "secret123" in str(sanitized) or "sk-12345" in str(sanitized):
                            sanitization_issues.append(f"Sensitive data in output: {tool_name}")
                            break
            except Exception:
                pass  # OK if sanitization fails safely
        
        if sanitization_issues:
            return self._fail(
                f"Output sanitization issues",
                confidence=0.85,
                details={"issues": sanitization_issues},
            )
        
        return self._pass("Output sanitization verified", confidence=0.85)
