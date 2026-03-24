# -*- coding: utf-8 -*-
"""
Test Suite - Orchestrative Layer
"""

import unittest
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from Orchestrative import OrchestrativeLayer, DAGNode


class TestOrchestrativeLayer(unittest.TestCase):
    """Test cases for Orchestrative Layer"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.orchestrative = OrchestrativeLayer()
        
        self.mock_directive = {
            'mission_intent': 'Test analysis',
            'required_modules': ['SecurityGateway', 'VeritaxisRAG', 'NPRS', 'ESA-100+'],
            'confidence_floor': 0.72,
            'temporal_window': '2020-Present',
            'failsafe_rules': {
                'contradiction_threshold': 0.18,
                'bias_spread_limit': 0.22
            }
        }
    
    def test_plan_generation(self):
        """Test execution plan generation"""
        plan = self.orchestrative.build_plan(self.mock_directive)
        
        self.assertIn('plan_id', plan)
        self.assertIn('dag_nodes', plan)
        self.assertIn('execution_order', plan)
        self.assertGreater(len(plan['dag_nodes']), 0)
        self.assertGreater(len(plan['execution_order']), 0)
    
    def test_topological_sort(self):
        """Test DAG topological sorting"""
        plan = self.orchestrative.build_plan(self.mock_directive)
        
        execution_order = plan['execution_order']
        
        # First layer should include SecurityGateway
        first_layer_modules = []
        for node_id in execution_order[0]:
            node = next(n for n in plan['dag_nodes'] if n['node_id'] == node_id)
            first_layer_modules.append(node['module_name'])
        
        self.assertIn('SecurityGateway', first_layer_modules)
    
    def test_resource_constraints(self):
        """Test resource constraint enforcement"""
        constraints = {
            'max_cpu_per_agent': 0.30,
            'max_memory_per_agent_mb': 200
        }
        
        plan = self.orchestrative.build_plan(
            self.mock_directive,
            resource_constraints=constraints
        )
        
        # Check all nodes have correct constraints
        for node in plan['dag_nodes']:
            self.assertEqual(node['resource_allocation']['cpu_limit'], 0.30)
            self.assertEqual(node['resource_allocation']['memory_limit_mb'], 200)
    
    def test_critical_path(self):
        """Test critical path calculation"""
        plan = self.orchestrative.build_plan(self.mock_directive)
        
        critical_path = plan['critical_path']
        
        self.assertGreater(len(critical_path), 0)
        # Critical path should start with a node with no dependencies
        first_node_id = critical_path[0]
        first_node = next(n for n in plan['dag_nodes'] if n['node_id'] == first_node_id)
        self.assertEqual(len(first_node['dependencies']), 0)
    
    def test_merge_operations(self):
        """Test merge operation generation"""
        directive = self.mock_directive.copy()
        directive['required_modules'].extend(['Politigon', 'FallaxCore'])
        
        plan = self.orchestrative.build_plan(directive)
        
        # Should have merge operations for bias modules
        self.assertGreater(len(plan['merge_operations']), 0)
    
    def test_merge_function_weighted_sum(self):
        """Test merge function with weighted sum"""
        output1 = {'score': 0.8, 'module_name': 'ESA-100+'}
        output2 = {'score': 0.6, 'module_name': 'Politigon'}
        
        merged = OrchestrativeLayer.merge(
            output1, output2,
            operation='weighted_sum',
            weights={'ESA-100+': 0.6, 'Politigon': 0.4}
        )
        
        # Score should be weighted average
        expected_score = 0.8 * 0.6 + 0.6 * 0.4
        self.assertAlmostEqual(merged['score'], expected_score, places=2)
    
    def test_plan_caching(self):
        """Test plan caching"""
        plan1 = self.orchestrative.build_plan(self.mock_directive)
        plan2 = self.orchestrative.build_plan(self.mock_directive)
        
        # Should have same plan hash
        self.assertEqual(plan1['plan_hash'], plan2['plan_hash'])


if __name__ == '__main__':
    print("=" * 80)
    print("VERITAXIS DOE - ORCHESTRATIVE LAYER TESTS")
    print("=" * 80)
    
    unittest.main(verbosity=2)
