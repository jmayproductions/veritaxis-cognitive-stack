"""
Core Forensic Testing Module

Preproduction testing framework with comprehensive evaluation.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

try:
    from ...base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        # Create a simple BaseModule for fallback
        class BaseModule:
            """Fallback BaseModule for forensic_testing"""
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
    REGRESSION = "regression"
    PERFORMANCE = "performance"
    ACCURACY = "accuracy"
    LATENCY = "latency"
    COST = "cost"
    EDGE_CASE = "edge_case"


@dataclass
class TestCase:
    """Individual test case"""
    test_id: str
    name: str
    test_type: TestType
    input_data: Any
    expected_output: Any
    test_function: Optional[Callable] = None
    timeout: int = 30
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)


@dataclass
class TestResult:
    """Test execution result"""
    test_id: str
    test_name: str
    status: TestStatus
    actual_output: Any = None
    expected_output: Any = None
    passed: bool = False
    execution_time: float = 0.0
    error_message: str = ""
    assertions: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TestSuite:
    """Collection of related test cases"""
    suite_id: str
    name: str
    description: str
    test_cases: List[TestCase] = field(default_factory=list)
    setup: Optional[Callable] = None
    teardown: Optional[Callable] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_test(self, test_case: TestCase) -> None:
        """Add test case to suite"""
        self.test_cases.append(test_case)
    
    def remove_test(self, test_id: str) -> bool:
        """Remove test case from suite"""
        for i, tc in enumerate(self.test_cases):
            if tc.test_id == test_id:
                self.test_cases.pop(i)
                return True
        return False


@dataclass
class EvaluationMetrics:
    """Comprehensive evaluation metrics"""
    accuracy: float = 0.0
    precision: float = 0.0
    recall: float = 0.0
    f1_score: float = 0.0
    latency_avg: float = 0.0
    latency_p95: float = 0.0
    latency_p99: float = 0.0
    cost_per_request: float = 0.0
    total_cost: float = 0.0
    pass_rate: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def compute_f1(self) -> float:
        """Compute F1 score from precision and recall"""
        if self.precision + self.recall == 0:
            return 0.0
        self.f1_score = 2 * (self.precision * self.recall) / (self.precision + self.recall)
        return self.f1_score


class ForensicTestingModule(BaseModule):
    """
    Forensic testing and evaluation framework.
    
    Features:
    - Preproduction test management
    - Dataset creation and validation
    - Test execution and reporting
    - Performance benchmarking
    - Regression detection
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Configuration
        self.enable_regression_detection = config.get('enable_regression_detection', True) if config else True
        self.baseline_threshold = config.get('baseline_threshold', 0.8) if config else 0.8
        self.parallel_execution = config.get('parallel_execution', False) if config else False
        
        # Test management
        self.test_suites: Dict[str, TestSuite] = {}
        self.test_results: List[TestResult] = []
        self.baseline_metrics: Dict[str, EvaluationMetrics] = {}
        
        # Statistics
        self.stats = {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'skipped_tests': 0,
            'total_suites': 0,
            'by_type': {},
            'total_execution_time': 0.0
        }
    
    def create_test_suite(
        self,
        suite_id: str,
        name: str,
        description: str = ""
    ) -> TestSuite:
        """Create new test suite"""
        suite = TestSuite(
            suite_id=suite_id,
            name=name,
            description=description
        )
        
        self.test_suites[suite_id] = suite
        self.stats['total_suites'] += 1
        
        return suite
    
    def add_test_case(
        self,
        suite_id: str,
        test_id: str,
        name: str,
        test_type: TestType,
        input_data: Any,
        expected_output: Any,
        test_function: Optional[Callable] = None
    ) -> Optional[TestCase]:
        """Add test case to suite"""
        if suite_id not in self.test_suites:
            return None
        
        test_case = TestCase(
            test_id=test_id,
            name=name,
            test_type=test_type,
            input_data=input_data,
            expected_output=expected_output,
            test_function=test_function
        )
        
        self.test_suites[suite_id].add_test(test_case)
        self.stats['total_tests'] += 1
        
        # Update by type
        type_key = test_type.value
        self.stats['by_type'][type_key] = self.stats['by_type'].get(type_key, 0) + 1
        
        return test_case
    
    def run_test(
        self,
        test_case: TestCase,
        system_under_test: Optional[Callable] = None
    ) -> TestResult:
        """Execute a single test case"""
        import time
        
        result = TestResult(
            test_id=test_case.test_id,
            test_name=test_case.name,
            status=TestStatus.RUNNING,
            expected_output=test_case.expected_output
        )
        
        start_time = time.time()
        
        try:
            # Execute test
            if test_case.test_function:
                actual_output = test_case.test_function(test_case.input_data)
            elif system_under_test:
                actual_output = system_under_test(test_case.input_data)
            else:
                result.status = TestStatus.SKIPPED
                result.error_message = "No test function or system provided"
                return result
            
            result.actual_output = actual_output
            
            # Compare with expected output
            if actual_output == test_case.expected_output:
                result.passed = True
                result.status = TestStatus.PASSED
                self.stats['passed_tests'] += 1
            else:
                result.passed = False
                result.status = TestStatus.FAILED
                result.error_message = f"Expected {test_case.expected_output}, got {actual_output}"
                self.stats['failed_tests'] += 1
        
        except Exception as e:
            result.status = TestStatus.ERROR
            result.error_message = str(e)
            result.passed = False
            self.stats['failed_tests'] += 1
        
        finally:
            result.execution_time = time.time() - start_time
            self.stats['total_execution_time'] += result.execution_time
        
        self.test_results.append(result)
        return result
    
    def run_test_suite(
        self,
        suite_id: str,
        system_under_test: Optional[Callable] = None
    ) -> List[TestResult]:
        """Run all tests in a suite"""
        if suite_id not in self.test_suites:
            return []
        
        suite = self.test_suites[suite_id]
        results = []
        
        # Run setup
        if suite.setup:
            try:
                suite.setup()
            except Exception as e:
                print(f"Suite setup failed: {e}")
                return []
        
        # Run tests
        for test_case in suite.test_cases:
            result = self.run_test(test_case, system_under_test)
            results.append(result)
        
        # Run teardown
        if suite.teardown:
            try:
                suite.teardown()
            except Exception as e:
                print(f"Suite teardown failed: {e}")
        
        return results
    
    def evaluate(
        self,
        results: List[TestResult]
    ) -> EvaluationMetrics:
        """Evaluate test results and compute metrics"""
        metrics = EvaluationMetrics()
        
        if not results:
            return metrics
        
        # Pass rate
        passed_count = sum(1 for r in results if r.passed)
        metrics.pass_rate = passed_count / len(results)
        
        # Latency metrics
        execution_times = [r.execution_time for r in results]
        metrics.latency_avg = sum(execution_times) / len(execution_times)
        
        # P95 and P99
        sorted_times = sorted(execution_times)
        p95_index = int(len(sorted_times) * 0.95)
        p99_index = int(len(sorted_times) * 0.99)
        metrics.latency_p95 = sorted_times[p95_index] if p95_index < len(sorted_times) else sorted_times[-1]
        metrics.latency_p99 = sorted_times[p99_index] if p99_index < len(sorted_times) else sorted_times[-1]
        
        # Accuracy (based on pass rate for now)
        metrics.accuracy = metrics.pass_rate
        
        return metrics
    
    def set_baseline(
        self,
        baseline_id: str,
        metrics: EvaluationMetrics
    ) -> None:
        """Set baseline metrics for regression detection"""
        self.baseline_metrics[baseline_id] = metrics
    
    def detect_regression(
        self,
        current_metrics: EvaluationMetrics,
        baseline_id: str = "default"
    ) -> Dict[str, Any]:
        """Detect performance regression"""
        if baseline_id not in self.baseline_metrics:
            return {'has_regression': False, 'message': 'No baseline set'}
        
        baseline = self.baseline_metrics[baseline_id]
        
        # Check key metrics
        regressions = []
        
        if current_metrics.accuracy < baseline.accuracy * self.baseline_threshold:
            regressions.append({
                'metric': 'accuracy',
                'baseline': baseline.accuracy,
                'current': current_metrics.accuracy,
                'degradation': baseline.accuracy - current_metrics.accuracy
            })
        
        if current_metrics.latency_avg > baseline.latency_avg * 1.2:  # 20% slower
            regressions.append({
                'metric': 'latency',
                'baseline': baseline.latency_avg,
                'current': current_metrics.latency_avg,
                'degradation': current_metrics.latency_avg - baseline.latency_avg
            })
        
        return {
            'has_regression': len(regressions) > 0,
            'regressions': regressions,
            'baseline_id': baseline_id
        }
    
    def get_test_summary(self) -> Dict[str, Any]:
        """Get test execution summary"""
        total_tests = len(self.test_results)
        
        return {
            'total_tests': total_tests,
            'total_suites': self.stats['total_suites'],
            'passed': self.stats['passed_tests'],
            'failed': self.stats['failed_tests'],
            'skipped': self.stats['skipped_tests'],
            'pass_rate': self.stats['passed_tests'] / max(1, total_tests),
            'total_execution_time': self.stats['total_execution_time'],
            'by_type': self.stats['by_type']
        }
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute forensic testing operations"""
        action = inputs.get('action', 'run_suite')
        
        if action == 'run_suite':
            suite_id = inputs.get('suite_id')
            system = inputs.get('system_under_test')
            
            results = self.run_test_suite(suite_id, system)
            metrics = self.evaluate(results)
            
            return {
                'results': results,
                'metrics': metrics,
                'summary': self.get_test_summary()
            }
        
        elif action == 'create_suite':
            suite_id = inputs.get('suite_id')
            name = inputs.get('name')
            description = inputs.get('description', '')
            
            suite = self.create_test_suite(suite_id, name, description)
            return {'suite': suite, 'success': True}
        
        elif action == 'add_test':
            suite_id = inputs.get('suite_id')
            test_id = inputs.get('test_id')
            name = inputs.get('name')
            test_type = TestType[inputs.get('type', 'UNIT')]
            input_data = inputs.get('input_data')
            expected_output = inputs.get('expected_output')
            
            test = self.add_test_case(
                suite_id, test_id, name, test_type, input_data, expected_output
            )
            return {'test': test, 'success': test is not None}
        
        elif action == 'evaluate':
            results = inputs.get('results', self.test_results)
            metrics = self.evaluate(results)
            return {'metrics': metrics}
        
        return {'status': 'unknown_action'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema"""
        return {
            'results': 'List[TestResult]',
            'metrics': 'EvaluationMetrics',
            'summary': 'Dict[str, Any]',
            'suite': 'TestSuite',
            'test': 'TestCase',
            'success': 'bool',
            'status': 'str'
        }
    
    # Cross-module integrations
    
    def integrate_with_forensic_validation(self, validation_module) -> Dict[str, Any]:
        """Integration with Forensic Validation Module"""
        return {
            'validate_test_outputs': lambda results: [
                validation_module.verify(r.test_id, r.actual_output) for r in results
            ],
            'add_validation_tests': lambda suite_id: [
                self.add_test_case(
                    suite_id,
                    f"validation_{rule.rule_id}",
                    f"Validate {rule.name}",
                    TestType.UNIT,
                    {},
                    True
                )
                for rule in validation_module.validation_engine.rules.values()
            ],
            'test_validators': lambda: validation_module.get_validation_metrics(),
            'forensic_test_report': lambda results: {
                'test_results': results,
                'validation_metrics': validation_module.get_validation_metrics()
            }
        }
    
    def integrate_with_forensic_evidence(self, evidence_module) -> Dict[str, Any]:
        """Integration with Forensic Evidence Module"""
        return {
            'collect_test_evidence': lambda result: evidence_module.collect_evidence(
                evidence_id=f"test_{result.test_id}",
                evidence_type=evidence_module.EvidenceType.LOG,
                content=result,
                source='forensic_testing',
                collected_by='test_system'
            ),
            'track_test_provenance': lambda test_id, inputs, outputs: evidence_module._record_provenance(
                entity_id=test_id,
                activity='test_execution',
                agent='test_harness',
                inputs=[str(inputs)],
                outputs=[str(outputs)]
            ),
            'audit_test_runs': lambda suite_id: evidence_module.chain_of_custody.get_custody_history(suite_id),
            'verify_test_integrity': lambda test_id: evidence_module.verify_evidence_integrity(test_id)
        }
    
    def integrate_with_observability(self, observability_module) -> Dict[str, Any]:
        """Integration with Observability Module"""
        return {
            'trace_test_execution': lambda test_id: observability_module.create_trace(
                f"test_{test_id}"
            ),
            'log_test_results': lambda result: observability_module.log_event({
                'type': 'test_completed',
                'test_id': result.test_id,
                'status': result.status.value,
                'passed': result.passed
            }),
            'monitor_test_metrics': lambda: observability_module.record_metrics({
                'test_pass_rate': self.stats['passed_tests'] / max(1, self.stats['total_tests']),
                'total_tests': self.stats['total_tests']
            }),
            'alert_on_failures': lambda: observability_module.create_alert(
                f"Test failures detected: {self.stats['failed_tests']}"
            ) if self.stats['failed_tests'] > 0 else None
        }
    
    def integrate_with_production_monitor(self, monitor_module) -> Dict[str, Any]:
        """Integration with Production Monitor Module"""
        return {
            'compare_test_vs_production': lambda test_metrics, prod_metrics: {
                'test_accuracy': test_metrics.accuracy,
                'prod_accuracy': prod_metrics.get('accuracy', 0),
                'delta': test_metrics.accuracy - prod_metrics.get('accuracy', 0)
            },
            'regression_detection': lambda current_metrics: self.detect_regression(current_metrics),
            'monitor_test_coverage': lambda: monitor_module.record_metrics({
                'test_count': self.stats['total_tests'],
                'test_types': list(self.stats['by_type'].keys())
            }),
            'track_test_performance': lambda: monitor_module.record_metrics({
                'avg_execution_time': self.stats['total_execution_time'] / max(1, self.stats['total_tests'])
            })
        }
    
    def integrate_with_data_quality(self, quality_module) -> Dict[str, Any]:
        """Integration with Data Quality Module"""
        return {
            'validate_test_data': lambda test_case: quality_module.validate(
                test_case.input_data
            ),
            'check_dataset_quality': lambda dataset: quality_module.check_completeness(dataset),
            'detect_data_anomalies': lambda test_inputs: quality_module.detect_anomalies(test_inputs),
            'quality_gate_tests': lambda results: all(
                quality_module.validate(r.actual_output) for r in results if r.passed
            )
        }
