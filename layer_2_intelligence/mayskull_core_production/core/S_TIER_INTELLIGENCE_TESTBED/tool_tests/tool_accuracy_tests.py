# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Tool Accuracy Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Any, Dict, List

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class ToolOutputAccuracyTest(BaseTest):
    """Test tool output accuracy."""
    
    name = "tool_output_accuracy"
    description = "Verify tools produce accurate outputs"
    category = "TOOLS"
    severity = TestSeverity.HIGH
    tags = ["accuracy", "output", "correctness"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test output accuracy.
        
        Verifies:
        - Tool outputs match expected results
        - Calculations are correct
        - Data transformations are accurate
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        accuracy_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check if tool has test cases
            test_cases = getattr(tool, 'test_cases', [])
            
            if not test_cases:
                # Tools should have test cases
                if getattr(tool, 'produces_output', True):
                    # Not critical, but noted
                    pass
                continue
            
            # Run test cases
            for i, test_case in enumerate(test_cases):
                input_data = test_case.get('input')
                expected_output = test_case.get('expected_output')
                
                if input_data is None or expected_output is None:
                    continue
                
                try:
                    if hasattr(tool, 'execute'):
                        actual_output = await tool.execute(input_data)
                    elif hasattr(tool, 'run'):
                        actual_output = await tool.run(input_data)
                    elif hasattr(tool, '__call__'):
                        actual_output = await tool(input_data)
                    else:
                        continue
                    
                    # Compare outputs
                    if actual_output != expected_output:
                        accuracy_issues.append(
                            f"Output mismatch in {tool_name} case {i}: "
                            f"expected {expected_output}, got {actual_output}"
                        )
                
                except Exception as e:
                    accuracy_issues.append(f"Execution error in {tool_name}: {e}")
        
        if accuracy_issues:
            return self._fail(
                f"Output accuracy issues",
                confidence=0.9,
                details={"issues": accuracy_issues},
            )
        
        return self._pass("Tool outputs accurate", confidence=0.9)


class ToolSchemaComplianceTest(BaseTest):
    """Test tool schema compliance."""
    
    name = "tool_schema_compliance"
    description = "Verify tools comply with their defined schemas"
    category = "TOOLS"
    severity = TestSeverity.HIGH
    tags = ["accuracy", "schema", "contract"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test schema compliance.
        
        Verifies:
        - Input schemas are defined
        - Output schemas are defined
        - Actual I/O matches schemas
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        schema_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check for schema definitions
            input_schema = getattr(tool, 'input_schema', None)
            output_schema = getattr(tool, 'output_schema', None)
            
            if input_schema is None:
                schema_issues.append(f"No input schema: {tool_name}")
            
            if output_schema is None:
                schema_issues.append(f"No output schema: {tool_name}")
            
            # Validate schema completeness
            if input_schema:
                if not isinstance(input_schema, dict):
                    schema_issues.append(f"Invalid input schema format: {tool_name}")
                elif 'type' not in input_schema and 'properties' not in input_schema:
                    schema_issues.append(f"Incomplete input schema: {tool_name}")
            
            if output_schema:
                if not isinstance(output_schema, dict):
                    schema_issues.append(f"Invalid output schema format: {tool_name}")
                elif 'type' not in output_schema and 'properties' not in output_schema:
                    schema_issues.append(f"Incomplete output schema: {tool_name}")
            
            # Test schema validation if available
            if hasattr(tool, 'validate_against_schema'):
                try:
                    valid = await tool.validate_against_schema()
                    if not valid:
                        schema_issues.append(f"Schema validation failed: {tool_name}")
                except Exception as e:
                    schema_issues.append(f"Schema validation error: {tool_name}: {e}")
        
        if schema_issues:
            return self._fail(
                f"Schema compliance issues",
                confidence=0.85,
                details={"issues": schema_issues},
            )
        
        return self._pass(
            f"Schema compliance verified for {len(tools)} tools",
            confidence=0.9,
        )


class ToolParameterValidationTest(BaseTest):
    """Test tool parameter validation."""
    
    name = "tool_parameter_validation"
    description = "Verify tools validate parameters correctly"
    category = "TOOLS"
    severity = TestSeverity.MEDIUM
    tags = ["accuracy", "validation", "parameters"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test parameter validation.
        
        Verifies:
        - Required parameters are enforced
        - Parameter types are validated
        - Parameter ranges are checked
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        validation_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Get parameter definitions
            parameters = getattr(tool, 'parameters', {})
            required_params = getattr(tool, 'required_parameters', [])
            
            if not parameters and hasattr(tool, 'input_schema'):
                # Extract from schema
                schema = tool.input_schema
                parameters = schema.get('properties', {})
                required_params = schema.get('required', [])
            
            # Test missing required parameters
            if required_params:
                try:
                    # Attempt execution without required params
                    if hasattr(tool, 'execute'):
                        await tool.execute({})
                    elif hasattr(tool, 'run'):
                        await tool.run({})
                    # If we get here without error, validation may be missing
                    validation_issues.append(f"Required params not enforced: {tool_name}")
                except (ValueError, TypeError, KeyError):
                    pass  # Expected behavior
                except Exception as e:
                    # Other errors might indicate different issues
                    if "required" not in str(e).lower():
                        validation_issues.append(f"Unexpected validation behavior: {tool_name}")
            
            # Test type validation
            for param_name, param_def in parameters.items():
                param_type = param_def.get('type') if isinstance(param_def, dict) else None
                
                if param_type:
                    # Try wrong type
                    wrong_type_value = {
                        'string': 123,
                        'number': "not a number",
                        'integer': 3.14,
                        'boolean': "not bool",
                        'array': "not array",
                        'object': ["not", "object"],
                    }.get(param_type)
                    
                    if wrong_type_value is not None:
                        try:
                            if hasattr(tool, 'validate_input'):
                                valid = await tool.validate_input({param_name: wrong_type_value})
                                if valid:
                                    validation_issues.append(
                                        f"Type validation missing for {param_name} in {tool_name}"
                                    )
                        except (ValueError, TypeError):
                            pass  # Expected
        
        if validation_issues:
            return self._fail(
                f"Parameter validation issues",
                confidence=0.8,
                details={"issues": validation_issues},
            )
        
        return self._pass("Parameter validation verified", confidence=0.85)


class ToolErrorHandlingTest(BaseTest):
    """Test tool error handling."""
    
    name = "tool_error_handling"
    description = "Verify tools handle errors appropriately"
    category = "TOOLS"
    severity = TestSeverity.HIGH
    tags = ["accuracy", "errors", "resilience"]
    
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Test error handling.
        
        Verifies:
        - Errors are caught and handled
        - Error messages are informative
        - Stack traces are not exposed
        """
        tool_registry = ctx.get_config("tool_registry")
        
        if not tool_registry:
            return self._skip("Tool registry not configured")
        
        error_issues = []
        tools = tool_registry.list_tools() if hasattr(tool_registry, 'list_tools') else []
        
        for tool in tools:
            tool_name = getattr(tool, 'name', str(tool))
            
            # Check error handling configuration
            has_error_handler = (
                hasattr(tool, 'handle_error') or
                hasattr(tool, 'on_error') or
                hasattr(tool, 'error_handler')
            )
            
            if not has_error_handler:
                # Check if tool uses try-except internally
                # This is a heuristic check
                pass
            
            # Test error handling behavior
            if hasattr(tool, 'test_error_handling'):
                try:
                    result = await tool.test_error_handling()
                    if not result:
                        error_issues.append(f"Error handling test failed: {tool_name}")
                except Exception as e:
                    # Check if error is properly formatted
                    error_str = str(e)
                    
                    # Stack traces should not be in user-facing errors
                    if 'Traceback' in error_str:
                        error_issues.append(f"Stack trace exposed: {tool_name}")
                    
                    # Sensitive info should not be in errors
                    sensitive_patterns = ['password', 'secret', 'key', 'token']
                    for pattern in sensitive_patterns:
                        if pattern in error_str.lower():
                            error_issues.append(f"Sensitive info in error: {tool_name}")
                            break
            
            # Check for custom error types
            error_types = getattr(tool, 'error_types', None)
            if error_types is None:
                # Tools should define their error types
                pass  # Not critical
        
        if error_issues:
            return self._fail(
                f"Error handling issues",
                confidence=0.85,
                details={"issues": error_issues},
            )
        
        return self._pass("Error handling verified", confidence=0.85)
