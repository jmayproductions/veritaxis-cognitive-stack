"""
Forensic Testing & Dataset Management Module

Preproduction testing, dataset creation, and forensic evaluation.
"""

from .core import (
    ForensicTestingModule,
    TestCase,
    TestResult,
    TestSuite,
    TestStatus,
    EvaluationMetrics
)

from .dataset_manager import (
    DatasetManager,
    Dataset,
    DatasetType,
    DataExample,
    DatasetSplit,
    SyntheticDataGenerator
)

from .test_harness import (
    TestHarness,
    TestRunner,
    TestOrchestrator,
    TestReport,
    CoverageAnalyzer,
    EdgeCaseDetector
)

from .evaluation_framework import (
    EvaluationFramework,
    Evaluator,
    MetricCalculator,
    BenchmarkSuite,
    PerformanceAnalyzer,
    ComparisonReport
)

__all__ = [
    # Core
    'ForensicTestingModule',
    'TestCase',
    'TestResult',
    'TestSuite',
    'TestStatus',
    'EvaluationMetrics',
    # Dataset Management
    'DatasetManager',
    'Dataset',
    'DatasetType',
    'DataExample',
    'DatasetSplit',
    'SyntheticDataGenerator',
    # Test Harness
    'TestHarness',
    'TestRunner',
    'TestOrchestrator',
    'TestReport',
    'CoverageAnalyzer',
    'EdgeCaseDetector',
    # Evaluation Framework
    'EvaluationFramework',
    'Evaluator',
    'MetricCalculator',
    'BenchmarkSuite',
    'PerformanceAnalyzer',
    'ComparisonReport'
]
