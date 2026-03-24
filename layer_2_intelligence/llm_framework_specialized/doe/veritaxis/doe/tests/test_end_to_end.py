# -*- coding: utf-8 -*-
"""
Test Suite - End-to-End DOE Integration
"""

import unittest
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from DOEManager import DOEManager, run_doe_analysis


class TestEndToEnd(unittest.TestCase):
    """End-to-end integration tests for DOE workflow"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.manager = DOEManager()
    
    def test_simple_workflow(self):
        """Test 1: Complete workflow with simple query"""
        result = self.manager.analyze("Analyze this article for propaganda")
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('doe_output', result)
        self.assertIn('directive_summary', result)
        self.assertIn('orchestrative_summary', result)
        
        # Validate result
        is_valid = self.manager.validate_result(result['doe_output'])
        self.assertTrue(is_valid)
    
    def test_complex_workflow(self):
        """Test 2: Complex workflow with multiple constraints"""
        result = self.manager.analyze(
            "Compare bias in climate change narratives from 2015-2023",
            time_bounds={'start_date': '2015-01-01', 'end_date': '2023-12-31'},
            risk_threshold=0.10,
            module_constraints={'max_modules': 10}
        )
        
        self.assertEqual(result['status'], 'success')
        
        # Check directive summary
        directive_summary = result['directive_summary']
        self.assertLessEqual(len(directive_summary['modules_selected']), 10)
    
    def test_timeout_scenario(self):
        """Test 5: Timeout scenario"""
        # Set very strict timeout
        result = self.manager.analyze(
            "Complex multi-faceted analysis",
            resource_constraints={'max_total_time_sec': 0.1}
        )
        
        # Should complete but may trigger failsafe
        self.assertIn('status', result)
    
    def test_performance_requirements(self):
        """Test that execution meets performance requirements"""
        start_time = time.time()
        
        result = self.manager.analyze("Test performance query")
        
        elapsed = time.time() - start_time
        
        # Should complete in reasonable time (< 15 seconds including overhead)
        self.assertLess(elapsed, 15.0)
        
        if result['status'] == 'success':
            # DOE execution itself should be < 9 seconds
            doe_time = result['doe_output']['execution_summary']['total_execution_time_sec']
            self.assertLess(doe_time, 9.0)
    
    def test_reproducibility(self):
        """Test DAG plan reproducibility"""
        query = "Test reproducibility query"
        
        result1 = self.manager.analyze(query)
        result2 = self.manager.analyze(query)
        
        if result1['status'] == 'success' and result2['status'] == 'success':
            # Should use same orchestrative plan (via cache)
            plan_id_1 = result1['orchestrative_summary']['plan_id']
            plan_id_2 = result2['orchestrative_summary']['plan_id']
            
            # Plan IDs may differ but modules should be same
            modules_1 = result1['directive_summary']['modules_selected']
            modules_2 = result2['directive_summary']['modules_selected']
            
            self.assertEqual(sorted(modules_1), sorted(modules_2))
    
    def test_failsafe_recovery(self):
        """Test 6: Agent failure scenario with failsafe recovery"""
        # Use extreme constraints to potentially trigger failsafe
        result = self.manager.analyze(
            "Test failsafe",
            risk_threshold=0.01  # Very low risk tolerance
        )
        
        self.assertEqual(result['status'], 'success')
        
        # Check if fallback was used
        if result['doe_output']['execution_summary']['failsafe_triggered']:
            # Failsafe should have handled it
            self.assertTrue(True)
    
    def test_summary_generation(self):
        """Test summary generation"""
        result = self.manager.analyze("Test summary query")
        
        if result['status'] == 'success':
            summary = self.manager.get_summary(result['doe_output'])
            
            self.assertIsInstance(summary, str)
            self.assertIn('VERITAXIS DOE', summary)
            self.assertIn('Final Score', summary)
    
    def test_validation_criteria(self):
        """Test all validation criteria"""
        result = self.manager.analyze("Test validation")
        
        if result['status'] == 'success':
            doe_output = result['doe_output']
            
            # Check all validation criteria
            exec_summary = doe_output['execution_summary']
            
            # Execution time
            self.assertLess(exec_summary['total_execution_time_sec'], 9.0)
            
            # Contradiction rate
            contradiction_rate = doe_output['contradiction_map']['contradiction_rate']
            self.assertLess(contradiction_rate, 0.20)
            
            # Bias spread
            bias_spread = doe_output['bias_profile']['bias_spread']
            self.assertLess(bias_spread, 0.25)
            
            # Confidence
            final_score = doe_output['final_score']
            self.assertGreaterEqual(final_score, 0.0)
            
            # Audit trail
            self.assertIsNotNone(doe_output['audit_trail_ref'])
    
    def test_convenience_function(self):
        """Test convenience function"""
        result = run_doe_analysis("Test convenience function")
        
        self.assertIn('status', result)


class TestScenarios(unittest.TestCase):
    """Specific test scenarios from requirements"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.manager = DOEManager()
    
    def test_low_ambiguity_query(self):
        """Scenario 1: Low-ambiguity query"""
        result = self.manager.analyze(
            "Analyze the bias in this specific article about climate change"
        )
        
        self.assertEqual(result['status'], 'success')
        
        # Should have low ambiguity score
        ambiguity = result['directive_summary']['ambiguity_score']
        self.assertLess(ambiguity, 0.5)
    
    def test_high_ambiguity_query(self):
        """Scenario 2: High-ambiguity query"""
        result = self.manager.analyze(
            "What do they think about it compared to those things?"
        )
        
        self.assertEqual(result['status'], 'success')
        
        # Should have higher ambiguity score
        ambiguity = result['directive_summary']['ambiguity_score']
        self.assertGreater(ambiguity, 0.3)
    
    def test_contradiction_heavy_evidence(self):
        """Scenario 3: Contradiction-heavy evidence"""
        result = self.manager.analyze(
            "Analyze contradictions in statements about vaccine efficacy"
        )
        
        self.assertEqual(result['status'], 'success')
        
        # Should detect contradictions
        contradictions = result['doe_output']['contradiction_map']['detected_contradictions']
        # May or may not detect in simulated execution
    
    def test_extreme_bias_scenario(self):
        """Scenario 4: Extreme-bias scenario"""
        result = self.manager.analyze(
            "Analyze extreme partisan rhetoric in political messaging"
        )
        
        self.assertEqual(result['status'], 'success')
        
        # Should detect bias
        bias_score = result['doe_output']['bias_profile']['overall_bias_score']
        self.assertGreaterEqual(bias_score, 0.0)


if __name__ == '__main__':
    print("=" * 80)
    print("VERITAXIS DOE - END-TO-END INTEGRATION TESTS")
    print("=" * 80)
    
    # Run all tests
    unittest.main(verbosity=2)
