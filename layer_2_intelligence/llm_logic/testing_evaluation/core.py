"""
Core Testing & Evaluation Module

Orchestrates comprehensive testing framework for LLM systems.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for testing_evaluation"""
            def __init__(self):
                pass


class TestStatus(Enum):
    """Test execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"


class TestType(Enum):
    """Types of tests"""
    UNIT = "unit"
    INTEGRATION = "integration"
    PERFORMANCE = "performance"
    REGRESSION = "regression"
    ACCEPTANCE = "acceptance"
    SMOKE = "smoke"
    LOAD = "load"
    STRESS = "stress"


@dataclass
class TestCase:
    """Individual test case"""
    test_id: str
    name: str
    test_type: TestType
    test_function: Optional[Callable] = None
    expected_output: Any = None
    actual_output: Any = None
    status: TestStatus = TestStatus.PENDING
    error_message: Optional[str] = None
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TestSuite:
    """Collection of related tests"""
    suite_id: str
    name: str
    test_cases: List[TestCase] = field(default_factory=list)
    setup_function: Optional[Callable] = None
    teardown_function: Optional[Callable] = None
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    skipped_tests: int = 0
    total_time: float = 0.0


@dataclass
class TestResult:
    """Results from test execution"""
    result_id: str
    suite_name: str
    timestamp: datetime
    total_tests: int
    passed: int
    failed: int
    skipped: int
    errors: int
    success_rate: float
    execution_time: float
    failed_tests: List[str] = field(default_factory=list)
    coverage: Optional[float] = None


@dataclass
class CoverageReport:
    """Code coverage analysis"""
    report_id: str
    timestamp: datetime
    total_modules: int
    covered_modules: int
    total_functions: int
    covered_functions: int
    total_lines: int
    covered_lines: int
    line_coverage: float
    branch_coverage: float
    function_coverage: float
    uncovered_areas: List[str] = field(default_factory=list)


class TestingEvaluationModule(BaseModule):
    """
    Comprehensive testing and evaluation framework for LLM systems.
    
    Features:
    - Multi-type test execution (unit, integration, performance, regression)
    - Test suite orchestration with setup/teardown
    - Automated test discovery and execution
    - Coverage tracking and reporting
    - Performance benchmarking and regression detection
    - Continuous testing support
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.test_suites: Dict[str, TestSuite] = {}
        self.test_results: List[TestResult] = []
        self.coverage_reports: List[CoverageReport] = []
        
        # Configuration
        self.auto_discovery = config.get('auto_discovery', True) if config else True
        self.parallel_execution = config.get('parallel_execution', False) if config else False
        self.coverage_threshold = config.get('coverage_threshold', 0.8) if config else 0.8
        self.fail_fast = config.get('fail_fast', False) if config else False
        
        # Statistics
        self.stats = {
            'total_suites_run': 0,
            'total_tests_executed': 0,
            'total_tests_passed': 0,
            'total_tests_failed': 0,
            'average_success_rate': 0.0,
            'total_execution_time': 0.0,
            'by_test_type': {},
            'regression_count': 0
        }
    
    def create_test_suite(
        self,
        suite_id: str,
        name: str,
        test_cases: Optional[List[TestCase]] = None,
        setup: Optional[Callable] = None,
        teardown: Optional[Callable] = None
    ) -> TestSuite:
        """Create a new test suite"""
        suite = TestSuite(
            suite_id=suite_id,
            name=name,
            test_cases=test_cases or [],
            setup_function=setup,
            teardown_function=teardown
        )
        
        self.test_suites[suite_id] = suite
        return suite
    
    def add_test_case(
        self,
        suite_id: str,
        test_case: TestCase
    ) -> None:
        """Add test case to suite"""
        if suite_id in self.test_suites:
            self.test_suites[suite_id].test_cases.append(test_case)
            self.test_suites[suite_id].total_tests += 1
    
    def run_test_suite(
        self,
        suite_id: str,
        test_input: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        """Execute all tests in a suite"""
        if suite_id not in self.test_suites:
            raise ValueError(f"Test suite {suite_id} not found")
        
        suite = self.test_suites[suite_id]
        start_time = time.time()
        
        # Run setup
        if suite.setup_function:
            try:
                suite.setup_function()
            except Exception as e:
                return self._create_error_result(suite, f"Setup failed: {str(e)}")
        
        passed = 0
        failed = 0
        skipped = 0
        errors = 0
        failed_test_names = []
        
        # Execute tests
        for test_case in suite.test_cases:
            test_start = time.time()
            
            try:
                test_case.status = TestStatus.RUNNING
                
                # Execute test function
                if test_case.test_function:
                    test_case.actual_output = test_case.test_function(test_input)
                    
                    # Verify output
                    if test_case.expected_output is not None:
                        if test_case.actual_output == test_case.expected_output:
                            test_case.status = TestStatus.PASSED
                            passed += 1
                        else:
                            test_case.status = TestStatus.FAILED
                            test_case.error_message = f"Expected {test_case.expected_output}, got {test_case.actual_output}"
                            failed += 1
                            failed_test_names.append(test_case.name)
                    else:
                        # No expected output - just check execution
                        test_case.status = TestStatus.PASSED
                        passed += 1
                else:
                    test_case.status = TestStatus.SKIPPED
                    skipped += 1
                
            except Exception as e:
                test_case.status = TestStatus.ERROR
                test_case.error_message = str(e)
                errors += 1
                failed_test_names.append(test_case.name)
            
            test_case.execution_time = time.time() - test_start
            
            # Fail fast if enabled
            if self.fail_fast and test_case.status in [TestStatus.FAILED, TestStatus.ERROR]:
                break
        
        # Run teardown
        if suite.teardown_function:
            try:
                suite.teardown_function()
            except Exception as e:
                print(f"Teardown warning: {str(e)}")
        
        # Update suite stats
        suite.passed_tests = passed
        suite.failed_tests = failed
        suite.skipped_tests = skipped
        suite.total_time = time.time() - start_time
        
        # Create result
        total_tests = passed + failed + skipped + errors
        success_rate = passed / total_tests if total_tests > 0 else 0.0
        
        result = TestResult(
            result_id=f"result_{suite_id}_{int(time.time())}",
            suite_name=suite.name,
            timestamp=datetime.now(),
            total_tests=total_tests,
            passed=passed,
            failed=failed,
            skipped=skipped,
            errors=errors,
            success_rate=success_rate,
            execution_time=suite.total_time,
            failed_tests=failed_test_names
        )
        
        self.test_results.append(result)
        
        # Update stats
        self._update_stats(result, suite)
        
        return result
    
    def run_all_tests(
        self,
        test_input: Optional[Dict[str, Any]] = None
    ) -> List[TestResult]:
        """Execute all test suites"""
        results = []
        
        for suite_id in self.test_suites:
            result = self.run_test_suite(suite_id, test_input)
            results.append(result)
            
            # Fail fast across suites if enabled
            if self.fail_fast and result.failed > 0:
                break
        
        return results
    
    def generate_coverage_report(
        self,
        modules_tested: List[str],
        total_modules: int,
        functions_tested: List[str],
        total_functions: int,
        lines_covered: int,
        total_lines: int
    ) -> CoverageReport:
        """Generate code coverage report"""
        line_coverage = lines_covered / total_lines if total_lines > 0 else 0.0
        function_coverage = len(functions_tested) / total_functions if total_functions > 0 else 0.0
        module_coverage = len(modules_tested) / total_modules if total_modules > 0 else 0.0
        
        # Estimate branch coverage (simplified)
        branch_coverage = line_coverage * 0.85  # Typically lower than line coverage
        
        report = CoverageReport(
            report_id=f"coverage_{int(time.time())}",
            timestamp=datetime.now(),
            total_modules=total_modules,
            covered_modules=len(modules_tested),
            total_functions=total_functions,
            covered_functions=len(functions_tested),
            total_lines=total_lines,
            covered_lines=lines_covered,
            line_coverage=line_coverage,
            branch_coverage=branch_coverage,
            function_coverage=function_coverage
        )
        
        self.coverage_reports.append(report)
        return report
    
    def _create_error_result(self, suite: TestSuite, error_msg: str) -> TestResult:
        """Create result for suite-level errors"""
        return TestResult(
            result_id=f"error_{suite.suite_id}_{int(time.time())}",
            suite_name=suite.name,
            timestamp=datetime.now(),
            total_tests=0,
            passed=0,
            failed=0,
            skipped=0,
            errors=1,
            success_rate=0.0,
            execution_time=0.0,
            failed_tests=[error_msg]
        )
    
    def _update_stats(self, result: TestResult, suite: TestSuite) -> None:
        """Update module statistics"""
        self.stats['total_suites_run'] += 1
        self.stats['total_tests_executed'] += result.total_tests
        self.stats['total_tests_passed'] += result.passed
        self.stats['total_tests_failed'] += result.failed
        self.stats['total_execution_time'] += result.execution_time
        
        # Update average success rate
        if self.stats['total_tests_executed'] > 0:
            self.stats['average_success_rate'] = (
                self.stats['total_tests_passed'] / self.stats['total_tests_executed']
            )
        
        # Track by test type
        for test_case in suite.test_cases:
            test_type = test_case.test_type.value
            if test_type not in self.stats['by_test_type']:
                self.stats['by_test_type'][test_type] = {
                    'total': 0,
                    'passed': 0,
                    'failed': 0
                }
            
            self.stats['by_test_type'][test_type]['total'] += 1
            if test_case.status == TestStatus.PASSED:
                self.stats['by_test_type'][test_type]['passed'] += 1
            elif test_case.status == TestStatus.FAILED:
                self.stats['by_test_type'][test_type]['failed'] += 1
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute testing framework"""
        action = inputs.get('action', 'run_tests')
        
        if action == 'run_tests':
            suite_id = inputs.get('suite_id')
            test_input = inputs.get('test_input')
            
            if suite_id:
                result = self.run_test_suite(suite_id, test_input)
                return {'results': [result]}
            else:
                results = self.run_all_tests(test_input)
                return {'results': results}
        
        elif action == 'generate_coverage':
            report = self.generate_coverage_report(
                modules_tested=inputs.get('modules_tested', []),
                total_modules=inputs.get('total_modules', 0),
                functions_tested=inputs.get('functions_tested', []),
                total_functions=inputs.get('total_functions', 0),
                lines_covered=inputs.get('lines_covered', 0),
                total_lines=inputs.get('total_lines', 0)
            )
            return {'coverage_report': report}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'results': 'List[TestResult]',
            'coverage_report': 'CoverageReport',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_continuous_integration(self, ci_module) -> Dict[str, Any]:
        """Integration with CI/CD Module"""
        return {
            'auto_run_on_commit': lambda commit: self.run_all_tests({'commit': commit}),
            'register_test_hooks': lambda pipeline: ci_module.add_test_stage(self),
            'report_to_pipeline': lambda results: ci_module.update_test_status(results),
            'block_on_failure': lambda: self.stats['total_tests_failed'] > 0
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_test_execution': lambda suite_id: observability_module.create_trace(
                f"test_suite_{suite_id}",
                metadata={'type': 'testing'}
            ),
            'log_test_results': lambda result: observability_module.log_event({
                'event_type': 'test_completed',
                'suite': result.suite_name,
                'success_rate': result.success_rate
            }),
            'track_test_metrics': lambda: observability_module.record_metrics({
                'test_success_rate': self.stats['average_success_rate'],
                'total_tests': self.stats['total_tests_executed']
            }),
            'alert_on_failure': lambda result: observability_module.create_alert(
                f"Test suite failed: {result.suite_name}"
            ) if result.failed > 0 else None
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """Integration with Production Monitor"""
        return {
            'monitor_test_health': lambda: monitor_module.track_metric(
                'test_health',
                self.stats['average_success_rate']
            ),
            'regression_detection': lambda baseline: self._detect_regression(baseline),
            'quality_gates': lambda threshold: self.stats['average_success_rate'] >= threshold,
            'test_trend_analysis': lambda: monitor_module.analyze_trends(self.test_results)
        }
    
    def integrate_with_model_versioning(self, versioning_module) -> Dict[str, Any]:
        """Integration with Model Versioning"""
        return {
            'test_before_release': lambda model_version: self.run_all_tests({
                'model_version': model_version
            }),
            'version_test_results': lambda version: versioning_module.attach_metadata(
                version,
                {'test_results': self.test_results[-1] if self.test_results else None}
            ),
            'require_passing_tests': lambda version: all(
                r.success_rate >= 0.95 for r in self.test_results[-5:]
            ),
            'tag_tested_versions': lambda version: versioning_module.add_tag(
                version,
                'tested'
            )
        }
    
    def integrate_with_data_quality(self, quality_module) -> Dict[str, Any]:
        """Integration with Data Quality Module"""
        return {
            'validate_test_data': lambda test_data: quality_module.validate_dataset(test_data),
            'generate_test_fixtures': lambda schema: quality_module.generate_samples(schema),
            'detect_data_drift_in_tests': lambda baseline, current: quality_module.detect_drift(
                baseline,
                current
            ),
            'quality_check_test_outputs': lambda outputs: quality_module.assess_quality(outputs)
        }
    
    def _detect_regression(self, baseline: TestResult) -> bool:
        """Detect performance regression"""
        if not self.test_results:
            return False
        
        latest = self.test_results[-1]
        
        # Check if success rate dropped significantly
        if latest.success_rate < baseline.success_rate * 0.95:
            self.stats['regression_count'] += 1
            return True
        
        return False
