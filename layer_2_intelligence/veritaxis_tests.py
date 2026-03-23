"""
Veritaxis Testing Framework

This module provides comprehensive testing for all Veritaxis subsystems,
including unit tests, integration tests, performance benchmarks, and
security validation.

Author: Veritaxis Logic Framework
Version: 1.0
Domain: Testing / Quality Assurance / Validation
"""

import unittest
import time
import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import sys
import os

# Import all Veritaxis modules for testing
try:
    import osint_exploitation
    import social_engineering
    import asset_cultivation
    import counter_surveillance
    import psychological_warfare
    import narrative_psychology
    import geopolitical_analysis
    import financial_psychology
    import advanced_architecture
    import veritaxis_integration
except ImportError as e:
    print(f"Warning: Could not import module for testing: {e}")


class VeritaxisTestSuite(unittest.TestCase):
    """Main test suite for Veritaxis framework"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_start_time = time.time()
        self.test_data = self._create_test_data()
        
    def tearDown(self):
        """Clean up after tests"""
        execution_time = time.time() - self.test_start_time
        print(f"Test execution time: {execution_time:.3f}s")
    
    def _create_test_data(self) -> Dict[str, Any]:
        """Create standardized test data"""
        return {
            'test_target_profile': {
                'identifier': 'test_target_001',
                'type': 'individual',
                'attributes': {
                    'profession': 'analyst',
                    'security_clearance': 'confidential',
                    'psychological_profile': 'analytical',
                    'social_connections': ['colleagues', 'supervisors']
                }
            },
            'test_operation_context': {
                'priority': 'medium',
                'stealth_required': True,
                'timeline': 30,
                'resource_budget': 10000
            },
            'test_intelligence_data': {
                'osint_sources': ['social_media', 'public_records'],
                'confidence_level': 0.75,
                'data_freshness': 'recent'
            }
        }


class IntelligenceSystemsTests(VeritaxisTestSuite):
    """Test suite for intelligence subsystems"""
    
    def test_osint_exploitation_initialization(self):
        """Test OSINT exploitation system initialization"""
        system = osint_exploitation.OSINTExploitationCycle()
        self.assertIsNotNone(system)
        self.assertIsInstance(system.exploitation_log, list)
        
    def test_osint_target_identification(self):
        """Test OSINT target identification"""
        system = osint_exploitation.OSINTExploitationCycle()
        target_data = self.test_data['test_target_profile']
        
        # Test target identification
        identified_targets = system.identify_target_ecosystem(
            primary_target=target_data['identifier'],
            context=self.test_data['test_operation_context']
        )
        
        self.assertIsInstance(identified_targets, dict)
        self.assertIn('primary_target', identified_targets)
        
    def test_social_engineering_vulnerability_assessment(self):
        """Test social engineering vulnerability assessment"""
        system = social_engineering.SocialEngineeringFramework()
        
        vulnerability_assessment = system.assess_vulnerability_surface(
            target_profile=self.test_data['test_target_profile'],
            attack_objectives=['information_gathering', 'trust_building']
        )
        
        self.assertIsInstance(vulnerability_assessment, dict)
        self.assertIn('vulnerability_matrix', vulnerability_assessment)
        self.assertIn('attack_surface_score', vulnerability_assessment)
        
    def test_asset_cultivation_opportunity_identification(self):
        """Test asset cultivation opportunity identification"""
        system = asset_cultivation.AssetCultivationSystem()
        
        opportunities = system.identify_cultivation_opportunities(
            target_environment=self.test_data['test_operation_context'],
            operational_requirements=['intelligence_access', 'long_term_placement']
        )
        
        self.assertIsInstance(opportunities, dict)
        self.assertIn('cultivation_opportunities', opportunities)
        
    def test_counter_surveillance_environment_assessment(self):
        """Test counter-surveillance environment assessment"""
        system = counter_surveillance.CounterSurveillanceSystem()
        
        assessment = system.assess_surveillance_environment(
            operational_area='urban_sophisticated',
            threat_level='medium'
        )
        
        self.assertIsInstance(assessment, dict)
        self.assertIn('threat_assessment', assessment)
        self.assertIn('surveillance_indicators', assessment)


class PsychologicalOperationsTests(VeritaxisTestSuite):
    """Test suite for psychological operations subsystems"""
    
    def test_psychological_warfare_system_initialization(self):
        """Test psychological warfare system initialization"""
        system = psychological_warfare.PsychologicalWarfareSystem()
        self.assertIsNotNone(system)
        self.assertIsInstance(system.operation_log, list)
        
    def test_psychological_target_analysis(self):
        """Test psychological target analysis"""
        system = psychological_warfare.PsychologicalWarfareSystem()
        
        analysis = system.analyze_target_psychology(
            target_profile=self.test_data['test_target_profile'],
            intelligence_data=self.test_data['test_intelligence_data'],
            operation_objectives=['psychological_assessment', 'vulnerability_mapping']
        )
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('psychological_profile', analysis)
        self.assertIn('manipulation_vectors', analysis)
        
    def test_narrative_psychology_environment_analysis(self):
        """Test narrative psychology environment analysis"""
        system = narrative_psychology.NarrativePsychologySystem()
        
        analysis = system.analyze_narrative_environment(
            target_identity=self.test_data['test_target_profile'],
            environmental_context=self.test_data['test_operation_context']
        )
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('narrative_vectors', analysis)
        self.assertIn('identity_anchors', analysis)


class StrategicAnalysisTests(VeritaxisTestSuite):
    """Test suite for strategic analysis subsystems"""
    
    def test_geopolitical_analysis_initialization(self):
        """Test geopolitical analysis system initialization"""
        system = geopolitical_analysis.GeopoliticalAnalysisSystem()
        self.assertIsNotNone(system)
        self.assertIsInstance(system.analysis_cache, dict)
        
    def test_geopolitical_context_analysis(self):
        """Test geopolitical context analysis"""
        system = geopolitical_analysis.GeopoliticalAnalysisSystem()
        
        analysis = system.analyze_geopolitical_context(
            target_entity='test_entity',
            analysis_scope='regional'
        )
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('geopolitical_factors', analysis)
        self.assertIn('strategic_assessment', analysis)
        
    def test_financial_psychology_analysis(self):
        """Test financial psychology analysis"""
        system = financial_psychology.FinancialPsychologySystem()
        
        analysis = system.analyze_financial_psychology(
            target_profile=self.test_data['test_target_profile'],
            market_context={'market_type': 'equity', 'volatility': 'medium'}
        )
        
        self.assertIsInstance(analysis, dict)
        self.assertIn('financial_behavioral_profile', analysis)
        self.assertIn('market_manipulation_susceptibility', analysis)


class MetaArchitectureTests(VeritaxisTestSuite):
    """Test suite for meta-architecture subsystems"""
    
    def test_meta_orchestrator_initialization(self):
        """Test meta-system orchestrator initialization"""
        orchestrator = advanced_architecture.MetaSystemOrchestrator()
        self.assertIsNotNone(orchestrator)
        self.assertIsInstance(orchestrator.system_interfaces, dict)
        
    def test_system_registration(self):
        """Test system registration with meta-orchestrator"""
        orchestrator = advanced_architecture.MetaSystemOrchestrator()
        
        # Create mock system
        mock_system = type('MockSystem', (), {'process': lambda data: {'result': 'success'}})()
        
        interface = orchestrator.register_system(
            system_id='test_system',
            domain=advanced_architecture.SystemDomain.INTELLIGENCE,
            system_instance=mock_system,
            capabilities=['test_capability'],
            input_schema={'input': str},
            output_schema={'output': str}
        )
        
        self.assertIsInstance(interface, advanced_architecture.SystemInterface)
        self.assertEqual(interface.system_id, 'test_system')
        
    def test_cross_domain_operation_creation(self):
        """Test cross-domain operation creation"""
        orchestrator = advanced_architecture.MetaSystemOrchestrator()
        
        # Register mock systems first
        mock_system1 = type('MockSystem1', (), {'process': lambda data: {'result': 'success1'}})()
        mock_system2 = type('MockSystem2', (), {'process': lambda data: {'result': 'success2'}})()
        
        orchestrator.register_system('system1', advanced_architecture.SystemDomain.INTELLIGENCE, 
                                   mock_system1, ['cap1'], {'in': str}, {'out': str})
        orchestrator.register_system('system2', advanced_architecture.SystemDomain.PSYCHOLOGICAL_WARFARE, 
                                   mock_system2, ['cap2'], {'in': str}, {'out': str})
        
        operation = orchestrator.create_cross_domain_operation(
            operation_name='test_operation',
            participating_systems=['system1', 'system2'],
            orchestration_pattern=advanced_architecture.IntegrationType.PIPELINE_CHAIN,
            data_flow_spec={'system1': ['system2'], 'system2': []}
        )
        
        self.assertIsInstance(operation, advanced_architecture.CrossDomainOperation)
        self.assertEqual(operation.name, 'test_operation')


class IntegrationTests(VeritaxisTestSuite):
    """Test suite for integration framework"""
    
    def test_integration_framework_initialization(self):
        """Test integration framework initialization"""
        framework = veritaxis_integration.VeritaxisIntegrationFramework()
        self.assertIsNotNone(framework)
        self.assertIsInstance(framework.subsystems, dict)
        self.assertGreater(len(framework.subsystems), 0)
        
    def test_operation_request_creation(self):
        """Test operation request creation"""
        request = veritaxis_integration.OperationRequest(
            operation_id='test_op_001',
            name='Test Operation',
            scope=veritaxis_integration.OperationScope.SINGLE_DOMAIN,
            priority=veritaxis_integration.OperationPriority.MEDIUM,
            security_level=veritaxis_integration.SecurityLevel.CONFIDENTIAL,
            target_identifier='test_target',
            target_type='individual',
            primary_objectives=['test_objective']
        )
        
        self.assertEqual(request.operation_id, 'test_op_001')
        self.assertEqual(request.name, 'Test Operation')
        self.assertIsInstance(request.created_timestamp, datetime)


class PerformanceTests(VeritaxisTestSuite):
    """Performance and benchmark tests"""
    
    def test_osint_performance(self):
        """Test OSINT system performance"""
        system = osint_exploitation.OSINTExploitationCycle()
        
        start_time = time.time()
        result = system.execute_full_cycle(
            target_identifier='performance_test_target',
            operation_context={'benchmark': True}
        )
        execution_time = time.time() - start_time
        
        self.assertLess(execution_time, 10.0)  # Should complete within 10 seconds
        self.assertIsInstance(result, dict)
        
    def test_integration_framework_performance(self):
        """Test integration framework performance"""
        framework = veritaxis_integration.VeritaxisIntegrationFramework()
        
        request = veritaxis_integration.OperationRequest(
            operation_id=f'perf_test_{uuid.uuid4().hex[:8]}',
            name='Performance Test Operation',
            scope=veritaxis_integration.OperationScope.CROSS_DOMAIN,
            priority=veritaxis_integration.OperationPriority.LOW,
            security_level=veritaxis_integration.SecurityLevel.UNCLASSIFIED,
            target_identifier='performance_target',
            target_type='test',
            primary_objectives=['performance_benchmark']
        )
        
        start_time = time.time()
        result = framework.execute_unified_operation(request)
        execution_time = time.time() - start_time
        
        self.assertLess(execution_time, 30.0)  # Should complete within 30 seconds
        self.assertTrue(result.success)
        
    def test_memory_usage(self):
        """Test memory usage patterns"""
        import psutil
        import gc
        
        # Get initial memory usage
        process = psutil.Process()
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create and run multiple systems
        systems = []
        for i in range(5):
            system = osint_exploitation.OSINTExploitationCycle()
            systems.append(system)
            
        # Force garbage collection
        gc.collect()
        
        # Get peak memory usage
        peak_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = peak_memory - initial_memory
        
        self.assertLess(memory_increase, 500)  # Should not increase by more than 500MB


class SecurityTests(VeritaxisTestSuite):
    """Security and validation tests"""
    
    def test_input_validation(self):
        """Test input validation and sanitization"""
        system = osint_exploitation.OSINTExploitationCycle()
        
        # Test with malicious input
        malicious_inputs = [
            "<script>alert('xss')</script>",
            "'; DROP TABLE users; --",
            "../../../etc/passwd",
            "exec('import os; os.system(\"rm -rf /\")')"
        ]
        
        for malicious_input in malicious_inputs:
            try:
                result = system.execute_full_cycle(
                    target_identifier=malicious_input,
                    operation_context={'security_test': True}
                )
                # Should handle malicious input gracefully
                self.assertIsInstance(result, dict)
            except Exception as e:
                # Should not crash the system
                self.assertIsInstance(e, (ValueError, TypeError))
                
    def test_data_sanitization(self):
        """Test data sanitization in results"""
        framework = veritaxis_integration.VeritaxisIntegrationFramework()
        
        request = veritaxis_integration.OperationRequest(
            operation_id='security_test',
            name='Security Test Operation',
            scope=veritaxis_integration.OperationScope.SINGLE_DOMAIN,
            priority=veritaxis_integration.OperationPriority.LOW,
            security_level=veritaxis_integration.SecurityLevel.UNCLASSIFIED,
            target_identifier='<script>alert("test")</script>',
            target_type='test',
            primary_objectives=['security_validation']
        )
        
        result = framework.execute_unified_operation(request)
        
        # Results should not contain raw malicious input
        result_str = str(result)
        self.assertNotIn('<script>', result_str)
        self.assertNotIn('alert(', result_str)
        
    def test_classification_handling(self):
        """Test proper handling of classification levels"""
        request = veritaxis_integration.OperationRequest(
            operation_id='classification_test',
            name='Classification Test',
            scope=veritaxis_integration.OperationScope.SINGLE_DOMAIN,
            priority=veritaxis_integration.OperationPriority.LOW,
            security_level=veritaxis_integration.SecurityLevel.TOP_SECRET,
            target_identifier='classified_target',
            target_type='test',
            primary_objectives=['classification_test']
        )
        
        self.assertEqual(request.security_level, veritaxis_integration.SecurityLevel.TOP_SECRET)
        self.assertIn('top_secret', request.security_level.value)


def run_test_suite():
    """Run the complete Veritaxis test suite"""
    print("=" * 60)
    print("VERITAXIS FRAMEWORK TEST SUITE")
    print("=" * 60)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    test_classes = [
        IntelligenceSystemsTests,
        PsychologicalOperationsTests,
        StrategicAnalysisTests,
        MetaArchitectureTests,
        IntegrationTests,
        PerformanceTests,
        SecurityTests
    ]
    
    for test_class in test_classes:
        tests = loader.loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    print("\n" + "=" * 60)
    
    return result.wasSuccessful()


def run_performance_benchmarks():
    """Run performance benchmarks for all systems"""
    print("\n" + "=" * 60)
    print("PERFORMANCE BENCHMARKS")
    print("=" * 60)
    
    benchmarks = {
        'OSINT System': lambda: osint_exploitation.OSINTExploitationCycle().execute_full_cycle('benchmark_target', {}),
        'Social Engineering': lambda: social_engineering.SocialEngineeringFramework().assess_vulnerability_surface({}, []),
        'Psychological Warfare': lambda: psychological_warfare.PsychologicalWarfareSystem().analyze_target_psychology({}, {}, []),
        'Narrative Psychology': lambda: narrative_psychology.NarrativePsychologySystem().analyze_narrative_environment({}, {}),
        'Geopolitical Analysis': lambda: geopolitical_analysis.GeopoliticalAnalysisSystem().analyze_geopolitical_context('test', 'local'),
        'Financial Psychology': lambda: financial_psychology.FinancialPsychologySystem().analyze_financial_psychology({}, {})
    }
    
    for system_name, benchmark_func in benchmarks.items():
        try:
            start_time = time.time()
            result = benchmark_func()
            execution_time = time.time() - start_time
            
            print(f"{system_name:25} | {execution_time:8.3f}s | {'✓' if execution_time < 10 else '⚠'}")
        except Exception as e:
            print(f"{system_name:25} | {'ERROR':>8} | ✗ ({str(e)[:30]})")
    
    print("=" * 60)


if __name__ == "__main__":
    # Run full test suite
    success = run_test_suite()
    
    # Run performance benchmarks
    run_performance_benchmarks()
    
    # Final status
    if success:
        print("\n🎉 ALL TESTS PASSED - Veritaxis Framework is ready for deployment!")
    else:
        print("\n⚠️  Some tests failed - Review output above for details")
    
    sys.exit(0 if success else 1)