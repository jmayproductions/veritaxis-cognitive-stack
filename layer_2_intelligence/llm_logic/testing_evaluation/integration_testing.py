"""
Integration Testing Framework

End-to-end workflow testing and system integration validation.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time


class IntegrationPoint(Enum):
    """Points of integration between components"""
    API_ENDPOINT = "api_endpoint"
    MESSAGE_QUEUE = "message_queue"
    DATABASE = "database"
    FILE_SYSTEM = "file_system"
    EXTERNAL_SERVICE = "external_service"
    CACHE = "cache"
    MODULE_INTERFACE = "module_interface"


@dataclass
class WorkflowTest:
    """Test for multi-component workflow"""
    workflow_id: str
    name: str
    steps: List[Dict[str, Any]] = field(default_factory=list)
    integration_points: List[IntegrationPoint] = field(default_factory=list)
    expected_flow: List[str] = field(default_factory=list)
    actual_flow: List[str] = field(default_factory=list)
    passed: bool = False
    execution_time: float = 0.0
    error_message: Optional[str] = None


@dataclass
class EndToEndTest:
    """Complete end-to-end system test"""
    test_id: str
    name: str
    initial_state: Dict[str, Any]
    actions: List[Callable]
    expected_final_state: Dict[str, Any]
    actual_final_state: Dict[str, Any] = field(default_factory=dict)
    passed: bool = False
    execution_time: float = 0.0


class IntegrationTestFramework:
    """
    Integration testing for multi-component workflows.
    
    Features:
    - Workflow testing across modules
    - Integration point validation
    - End-to-end scenario testing
    - State verification
    - Dependency injection for testing
    """
    
    def __init__(self):
        self.workflow_tests: Dict[str, WorkflowTest] = {}
        self.e2e_tests: Dict[str, EndToEndTest] = {}
        self.test_results: List[Dict[str, Any]] = []
    
    def register_workflow_test(
        self,
        workflow_id: str,
        name: str,
        steps: List[Dict[str, Any]],
        integration_points: List[IntegrationPoint]
    ) -> WorkflowTest:
        """Register workflow integration test"""
        test = WorkflowTest(
            workflow_id=workflow_id,
            name=name,
            steps=steps,
            integration_points=integration_points
        )
        
        self.workflow_tests[workflow_id] = test
        return test
    
    def register_e2e_test(
        self,
        test_id: str,
        name: str,
        initial_state: Dict[str, Any],
        actions: List[Callable],
        expected_final_state: Dict[str, Any]
    ) -> EndToEndTest:
        """Register end-to-end test"""
        test = EndToEndTest(
            test_id=test_id,
            name=name,
            initial_state=initial_state,
            actions=actions,
            expected_final_state=expected_final_state
        )
        
        self.e2e_tests[test_id] = test
        return test
    
    def run_workflow_test(
        self,
        workflow_id: str,
        context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Execute workflow integration test"""
        if workflow_id not in self.workflow_tests:
            return False
        
        test = self.workflow_tests[workflow_id]
        start_time = time.time()
        
        try:
            current_state = context or {}
            
            # Execute workflow steps
            for step in test.steps:
                step_name = step.get('name', 'unknown')
                step_function = step.get('function')
                step_input = step.get('input', {})
                
                # Merge current state with step input
                step_input.update(current_state)
                
                # Execute step
                if step_function:
                    result = step_function(step_input)
                    current_state.update(result if isinstance(result, dict) else {})
                    test.actual_flow.append(step_name)
                else:
                    test.actual_flow.append(f"{step_name}_skipped")
            
            # Verify flow matches expected
            if test.expected_flow:
                test.passed = test.actual_flow == test.expected_flow
            else:
                test.passed = len(test.actual_flow) == len(test.steps)
            
            test.execution_time = time.time() - start_time
            
            # Record result
            self.test_results.append({
                'workflow_id': workflow_id,
                'passed': test.passed,
                'execution_time': test.execution_time,
                'timestamp': datetime.now()
            })
            
            return test.passed
        
        except Exception as e:
            test.passed = False
            test.error_message = str(e)
            test.execution_time = time.time() - start_time
            return False
    
    def run_e2e_test(self, test_id: str) -> bool:
        """Execute end-to-end test"""
        if test_id not in self.e2e_tests:
            return False
        
        test = self.e2e_tests[test_id]
        start_time = time.time()
        
        try:
            # Initialize state
            current_state = test.initial_state.copy()
            
            # Execute actions
            for action in test.actions:
                result = action(current_state)
                if isinstance(result, dict):
                    current_state.update(result)
            
            # Store final state
            test.actual_final_state = current_state
            
            # Verify final state
            test.passed = self._states_match(
                test.expected_final_state,
                test.actual_final_state
            )
            
            test.execution_time = time.time() - start_time
            
            # Record result
            self.test_results.append({
                'test_id': test_id,
                'passed': test.passed,
                'execution_time': test.execution_time,
                'timestamp': datetime.now()
            })
            
            return test.passed
        
        except Exception as e:
            test.passed = False
            test.execution_time = time.time() - start_time
            print(f"E2E test error: {str(e)}")
            return False
    
    def validate_integration_point(
        self,
        point: IntegrationPoint,
        source_output: Any,
        target_input: Any
    ) -> bool:
        """Validate data compatibility at integration point"""
        try:
            # Type compatibility check
            if type(source_output) != type(target_input):
                return False
            
            # Schema validation for dicts
            if isinstance(source_output, dict) and isinstance(target_input, dict):
                required_keys = set(target_input.keys())
                provided_keys = set(source_output.keys())
                return required_keys.issubset(provided_keys)
            
            return True
        
        except Exception:
            return False
    
    def _states_match(
        self,
        expected: Dict[str, Any],
        actual: Dict[str, Any],
        tolerance: float = 0.01
    ) -> bool:
        """Compare states with tolerance for numeric values"""
        if set(expected.keys()) != set(actual.keys()):
            return False
        
        for key in expected.keys():
            expected_val = expected[key]
            actual_val = actual.get(key)
            
            # Numeric comparison with tolerance
            if isinstance(expected_val, (int, float)) and isinstance(actual_val, (int, float)):
                if abs(expected_val - actual_val) > tolerance:
                    return False
            # Exact comparison for other types
            elif expected_val != actual_val:
                return False
        
        return True
    
    def run_all_integration_tests(self) -> Dict[str, bool]:
        """Run all registered integration tests"""
        results = {}
        
        # Run workflow tests
        for workflow_id in self.workflow_tests:
            results[workflow_id] = self.run_workflow_test(workflow_id)
        
        # Run E2E tests
        for test_id in self.e2e_tests:
            results[test_id] = self.run_e2e_test(test_id)
        
        return results
