# -*- coding: utf-8 -*-
"""
Test Suite - Directive Layer
"""

import unittest
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from Directive import DirectiveLayer, create_directive


class TestDirectiveLayer(unittest.TestCase):
    """Test cases for Directive Layer"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.directive = DirectiveLayer()
    
    def test_simple_query(self):
        """Test 1: Low-ambiguity query"""
        result = self.directive.process("Analyze this article for propaganda techniques")
        
        self.assertIn('mission_intent', result)
        self.assertIn('required_modules', result)
        self.assertIn('NPRS', result['required_modules'])
        self.assertGreater(result['confidence_floor'], 0.5)
        self.assertLess(result['ambiguity_score'], 0.5)
    
    def test_complex_query(self):
        """Test 2: High-ambiguity query"""
        result = self.directive.process(
            "What do they think about this and that compared to those things?"
        )
        
        # Should have higher ambiguity score
        self.assertGreater(result['ambiguity_score'], 0.3)
        # Should require higher confidence floor
        self.assertGreater(result['confidence_floor'], 0.72)
    
    def test_module_constraints(self):
        """Test module constraint enforcement"""
        result = self.directive.process(
            "Analyze bias",
            module_constraints={
                'allowed_modules': ['ESA-100+', 'Politigon'],
                'max_modules': 3
            }
        )
        
        # Should only include allowed modules (plus core)
        for module in result['required_modules']:
            self.assertIn(module, ['ESA-100+', 'Politigon', 'SecurityGateway', 'VeritaxisRAG'])
    
    def test_temporal_bounds(self):
        """Test temporal window construction"""
        result = self.directive.process(
            "Analyze narratives",
            time_bounds={'start_date': '2020-01-01', 'end_date': '2023-12-31'}
        )
        
        self.assertEqual(result['temporal_window'], '2020-2023')
    
    def test_risk_threshold(self):
        """Test risk threshold impact on confidence floor"""
        result_low_risk = self.directive.process(
            "Test query",
            risk_threshold=0.05
        )
        
        result_high_risk = self.directive.process(
            "Test query",
            risk_threshold=0.25
        )
        
        # Lower risk tolerance should require higher confidence
        self.assertGreater(
            result_low_risk['confidence_floor'],
            result_high_risk['confidence_floor']
        )
    
    def test_cache_functionality(self):
        """Test directive caching"""
        query = "Test cache query"
        
        result1 = self.directive.process(query)
        result2 = self.directive.process(query)
        
        # Should have same cache key
        self.assertEqual(result1['cache_key'], result2['cache_key'])


if __name__ == '__main__':
    print("=" * 80)
    print("VERITAXIS DOE - DIRECTIVE LAYER TESTS")
    print("=" * 80)
    
    unittest.main(verbosity=2)
