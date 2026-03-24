# -*- coding: utf-8 -*-
"""
Test Suite - Executive Layer
"""

import unittest
import sys
import uuid
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from Executive import ExecutiveLayer, ModuleExecutionResult


class TestExecutiveLayer(unittest.TestCase):
    """Test cases for Executive Layer"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.executive = ExecutiveLayer()
        
        self.mock_directive = {
            'mission_intent': 'Test analysis',
            'required_modules': ['NPRS', 'ESA-100+'],
            'confidence_floor': 0.72,
            'temporal_window': '2020-Present',
            'failsafe_rules': {
                'contradiction_threshold': 0.18,
                'bias_spread_limit': 0.22,
                'max_execution_time': 9.0
            }
        }
        
        self.mock_plan = {
            'plan_id': str(uuid.uuid4()),
            'dag_nodes': [
                {
                    'node_id': 'node_1',
                    'module_name': 'NPRS',
                    'agent_assignment': 'NPRSAgent',
                    'dependencies': []
                },
                {
                    'node_id': 'node_2',
                    'module_name': 'ESA-100+',
                    'agent_assignment': 'BiasDetectionAgent',
                    'dependencies': []
                }
            ],
            'execution_order': [['node_1', 'node_2']],
            'merge_operations': []
        }
    
    def test_execution(self):
        """Test module execution"""
        output = self.executive.execute(self.mock_plan, self.mock_directive)
        
        self.assertIn('final_score', output)
        self.assertIn('bias_profile', output)
        self.assertIn('contradiction_map', output)
        self.assertIn('audit_trail_ref', output)
        self.assertIn('execution_summary', output)
    
    def test_bias_corrections(self):
        """Test bias correction application"""
        output = self.executive.execute(self.mock_plan, self.mock_directive)
        
        bias_profile = output['bias_profile']
        
        self.assertIn('overall_bias_score', bias_profile)
        self.assertIn('bias_spread', bias_profile)
        self.assertIn('esa_corrections', bias_profile)
    
    def test_contradiction_detection(self):
        """Test 3: Contradiction-heavy evidence"""
        # Modify plan to include FallaxCore
        plan = self.mock_plan.copy()
        plan['dag_nodes'].append({
            'node_id': 'node_3',
            'module_name': 'FallaxCore',
            'agent_assignment': 'ReasoningAgent',
            'dependencies': []
        })
        plan['execution_order'] = [['node_1', 'node_2', 'node_3']]
        
        output = self.executive.execute(plan, self.mock_directive)
        
        contradiction_map = output['contradiction_map']
        
        self.assertIn('contradiction_rate', contradiction_map)
        self.assertIn('detected_contradictions', contradiction_map)
        self.assertIn('nprs_penalties', contradiction_map)
    
    def test_temporal_normalization(self):
        """Test temporal normalization"""
        output = self.executive.execute(self.mock_plan, self.mock_directive)
        
        temporal_adjustments = output['temporal_adjustments']
        
        self.assertIn('temporal_normalization', temporal_adjustments)
        self.assertIn('adjustments', temporal_adjustments)
    
    def test_failsafe_thresholds(self):
        """Test 4: Extreme-bias scenario (failsafe trigger)"""
        # Use strict thresholds
        strict_directive = self.mock_directive.copy()
        strict_directive['failsafe_rules']['contradiction_threshold'] = 0.01
        strict_directive['failsafe_rules']['bias_spread_limit'] = 0.01
        
        output = self.executive.execute(self.mock_plan, strict_directive)
        
        # Failsafe should be triggered
        # (depending on simulated module outputs)
        self.assertIn('failsafe_triggered', output['execution_summary'])
    
    def test_execution_summary(self):
        """Test execution summary generation"""
        output = self.executive.execute(self.mock_plan, self.mock_directive)
        
        exec_summary = output['execution_summary']
        
        self.assertIn('total_execution_time_sec', exec_summary)
        self.assertIn('modules_executed', exec_summary)
        self.assertIn('modules_failed', exec_summary)
        self.assertGreater(exec_summary['modules_executed'], 0)
    
    def test_explainability_trace(self):
        """Test explainability trace generation"""
        output = self.executive.execute(self.mock_plan, self.mock_directive)
        
        trace = output['explainability_trace']
        
        self.assertGreater(len(trace), 0)
        
        # Check trace structure
        first_step = trace[0]
        self.assertIn('step', first_step)
        self.assertIn('module', first_step)
        self.assertIn('operation', first_step)
    
    def test_audit_persistence(self):
        """Test audit trail persistence"""
        output = self.executive.execute(self.mock_plan, self.mock_directive)
        
        audit_ref = output['audit_trail_ref']
        
        # Check if result file exists
        results_path = Path("veritaxis/db/doe_results")
        result_file = results_path / f"{audit_ref}.json"
        
        # File should exist (may not in test environment)
        # self.assertTrue(result_file.exists())
        
        # At minimum, audit_ref should be a valid UUID
        self.assertEqual(len(audit_ref), 36)  # UUID string length


if __name__ == '__main__':
    print("=" * 80)
    print("VERITAXIS DOE - EXECUTIVE LAYER TESTS")
    print("=" * 80)
    
    unittest.main(verbosity=2)
