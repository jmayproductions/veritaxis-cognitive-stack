"""
Unity Testing Module
Module #194 - Comprehensive Testing Infrastructure
Version: 1.0.0

This module provides complete testing framework for Unity projects:
- Unit Tests (TestRunner, MockFactory, AssertionHelpers)
- Integration Tests (SceneTestHarness, ComponentTester, SystemTester)
- PlayMode Tests (PlayModeRunner, GameplayTester, UITester)
- Performance Tests (PerformanceBenchmark, StressTest, ProfilerIntegration)

Features:
- NUnit integration
- Unity Test Framework support
- Async test support (IEnumerator)
- Editor-only guards
- Production-ready testing infrastructure

Author: AI Assistant
Date: January 3, 2026
"""

from unity_testing.testing_engine import TestingEngine
from unity_testing.generators.unit_tests import UnitTestGenerator
from unity_testing.generators.integration_tests import IntegrationTestGenerator
from unity_testing.generators.playmode_tests import PlayModeTestGenerator
from unity_testing.generators.performance_tests import PerformanceTestGenerator

__version__ = "1.0.0"
__module_number__ = 194
__all__ = [
    'TestingEngine',
    'UnitTestGenerator',
    'IntegrationTestGenerator',
    'PlayModeTestGenerator',
    'PerformanceTestGenerator'
]
