"""
Unit Testing Framework

Component-level testing with assertion framework.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class AssertionType(Enum):
    """Types of test assertions"""
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    IS_TRUE = "is_true"
    IS_FALSE = "is_false"
    IS_NONE = "is_none"
    IS_NOT_NONE = "is_not_none"
    RAISES_EXCEPTION = "raises_exception"
    TYPE_CHECK = "type_check"


@dataclass
class TestAssertion:
    """Test assertion definition"""
    assertion_id: str
    assertion_type: AssertionType
    expected: Any
    actual: Any = None
    passed: bool = False
    error_message: Optional[str] = None
    
    def evaluate(self) -> bool:
        """Evaluate the assertion"""
        try:
            if self.assertion_type == AssertionType.EQUALS:
                self.passed = self.actual == self.expected
            elif self.assertion_type == AssertionType.NOT_EQUALS:
                self.passed = self.actual != self.expected
            elif self.assertion_type == AssertionType.GREATER_THAN:
                self.passed = self.actual > self.expected
            elif self.assertion_type == AssertionType.LESS_THAN:
                self.passed = self.actual < self.expected
            elif self.assertion_type == AssertionType.CONTAINS:
                self.passed = self.expected in self.actual
            elif self.assertion_type == AssertionType.NOT_CONTAINS:
                self.passed = self.expected not in self.actual
            elif self.assertion_type == AssertionType.IS_TRUE:
                self.passed = self.actual is True
            elif self.assertion_type == AssertionType.IS_FALSE:
                self.passed = self.actual is False
            elif self.assertion_type == AssertionType.IS_NONE:
                self.passed = self.actual is None
            elif self.assertion_type == AssertionType.IS_NOT_NONE:
                self.passed = self.actual is not None
            elif self.assertion_type == AssertionType.TYPE_CHECK:
                self.passed = isinstance(self.actual, self.expected)
            else:
                self.passed = False
            
            if not self.passed:
                self.error_message = f"Assertion failed: expected {self.expected}, got {self.actual}"
            
            return self.passed
        
        except Exception as e:
            self.passed = False
            self.error_message = f"Assertion error: {str(e)}"
            return False


@dataclass
class ComponentTest:
    """Unit test for a single component"""
    component_name: str
    test_name: str
    test_function: Callable
    assertions: List[TestAssertion] = field(default_factory=list)
    setup: Optional[Callable] = None
    teardown: Optional[Callable] = None
    passed: bool = False
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class UnitTestFramework:
    """
    Unit testing framework for individual components.
    
    Features:
    - Component isolation testing
    - Rich assertion library
    - Setup/teardown hooks
    - Mock and stub support
    - Test fixtures
    """
    
    def __init__(self):
        self.tests: Dict[str, ComponentTest] = {}
        self.fixtures: Dict[str, Any] = {}
        self.mocks: Dict[str, Any] = {}
    
    def register_test(
        self,
        component_name: str,
        test_name: str,
        test_function: Callable,
        setup: Optional[Callable] = None,
        teardown: Optional[Callable] = None
    ) -> ComponentTest:
        """Register a component test"""
        test = ComponentTest(
            component_name=component_name,
            test_name=test_name,
            test_function=test_function,
            setup=setup,
            teardown=teardown
        )
        
        test_id = f"{component_name}::{test_name}"
        self.tests[test_id] = test
        
        return test
    
    def add_assertion(
        self,
        test_id: str,
        assertion_type: AssertionType,
        expected: Any,
        actual: Any = None
    ) -> TestAssertion:
        """Add assertion to test"""
        assertion = TestAssertion(
            assertion_id=f"{test_id}_assertion_{len(self.tests[test_id].assertions)}",
            assertion_type=assertion_type,
            expected=expected,
            actual=actual
        )
        
        if test_id in self.tests:
            self.tests[test_id].assertions.append(assertion)
        
        return assertion
    
    def create_fixture(self, name: str, fixture_data: Any) -> None:
        """Create test fixture"""
        self.fixtures[name] = fixture_data
    
    def create_mock(self, name: str, mock_object: Any) -> None:
        """Create mock object"""
        self.mocks[name] = mock_object
    
    def run_test(self, test_id: str, **kwargs) -> bool:
        """Execute a single component test"""
        if test_id not in self.tests:
            return False
        
        test = self.tests[test_id]
        
        try:
            # Setup
            if test.setup:
                test.setup()
            
            # Run test
            import time
            start = time.time()
            
            result = test.test_function(**kwargs)
            
            # Evaluate assertions
            all_passed = True
            for assertion in test.assertions:
                if assertion.actual is None:
                    assertion.actual = result
                
                if not assertion.evaluate():
                    all_passed = False
            
            test.passed = all_passed
            test.execution_time = time.time() - start
            
            return test.passed
        
        except Exception as e:
            test.passed = False
            print(f"Test error: {str(e)}")
            return False
        
        finally:
            # Teardown
            if test.teardown:
                test.teardown()
    
    def run_component_tests(self, component_name: str) -> Dict[str, bool]:
        """Run all tests for a component"""
        results = {}
        
        for test_id, test in self.tests.items():
            if test.component_name == component_name:
                results[test_id] = self.run_test(test_id)
        
        return results
    
    def assert_equals(self, expected: Any, actual: Any, message: str = "") -> bool:
        """Assert equality"""
        assertion = TestAssertion(
            assertion_id=f"assert_{id(expected)}",
            assertion_type=AssertionType.EQUALS,
            expected=expected,
            actual=actual,
            error_message=message
        )
        return assertion.evaluate()
    
    def assert_contains(self, container: Any, item: Any, message: str = "") -> bool:
        """Assert containment"""
        assertion = TestAssertion(
            assertion_id=f"assert_{id(container)}",
            assertion_type=AssertionType.CONTAINS,
            expected=item,
            actual=container,
            error_message=message
        )
        return assertion.evaluate()
    
    def assert_type(self, obj: Any, expected_type: type, message: str = "") -> bool:
        """Assert type check"""
        assertion = TestAssertion(
            assertion_id=f"assert_{id(obj)}",
            assertion_type=AssertionType.TYPE_CHECK,
            expected=expected_type,
            actual=obj,
            error_message=message
        )
        return assertion.evaluate()
