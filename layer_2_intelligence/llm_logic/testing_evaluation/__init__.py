"""
Testing & Evaluation Module

Comprehensive testing framework for LLM systems including:
- Unit testing for components and modules
- Integration testing for workflows
- Performance benchmarking and regression testing
- Quality assurance with automated test suites
"""

from .core import (
    TestingEvaluationModule,
    TestSuite,
    TestCase,
    TestResult,
    TestStatus,
    TestType,
    CoverageReport
)
from .unit_testing import (
    UnitTestFramework,
    ComponentTest,
    TestAssertion,
    AssertionType
)
from .integration_testing import (
    IntegrationTestFramework,
    WorkflowTest,
    IntegrationPoint,
    EndToEndTest
)
from .benchmarking import (
    BenchmarkFramework,
    Benchmark,
    BenchmarkMetric,
    PerformanceBaseline,
    RegressionDetection
)

__all__ = [
    'TestingEvaluationModule',
    'TestSuite',
    'TestCase',
    'TestResult',
    'TestStatus',
    'TestType',
    'CoverageReport',
    'UnitTestFramework',
    'ComponentTest',
    'TestAssertion',
    'AssertionType',
    'IntegrationTestFramework',
    'WorkflowTest',
    'IntegrationPoint',
    'EndToEndTest',
    'BenchmarkFramework',
    'Benchmark',
    'BenchmarkMetric',
    'PerformanceBaseline',
    'RegressionDetection'
]
