"""
Learning Loop Test Suite
=========================

Comprehensive tests for learning loop framework.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import unittest
from datetime import datetime

from feedback_collector import FeedbackCollector, Feedback, FeedbackType
from confidence_evaluator import ConfidenceEvaluator, ConfidenceLevel
from error_detector import ErrorDetector, ErrorType
from rule_updater import RuleUpdater, Rule, RuleStatus
from learning_loop import LearningLoop


class TestFeedbackCollector(unittest.TestCase):
    """Test FeedbackCollector."""
    
    def setUp(self):
        self.collector = FeedbackCollector()
    
    def test_add_feedback(self):
        """Test adding feedback."""
        feedback = self.collector.add_feedback(
            output_id="out_1",
            feedback_type=FeedbackType.USEFUL,
            rating=5
        )
        
        self.assertEqual(feedback.output_id, "out_1")
        self.assertEqual(feedback.rating, 5)
        self.assertEqual(len(self.collector.feedbacks), 1)
    
    def test_get_metrics(self):
        """Test metrics calculation."""
        self.collector.add_feedback("out_1", FeedbackType.USEFUL, 5)
        self.collector.add_feedback("out_2", FeedbackType.NOT_USEFUL, 2)
        
        metrics = self.collector.get_metrics()
        
        self.assertEqual(metrics.total_feedback, 2)
        self.assertEqual(metrics.useful_count, 1)
        self.assertEqual(metrics.not_useful_count, 1)
        self.assertGreater(metrics.average_rating, 0)


class TestConfidenceEvaluator(unittest.TestCase):
    """Test ConfidenceEvaluator."""
    
    def setUp(self):
        self.evaluator = ConfidenceEvaluator()
    
    def test_evaluate(self):
        """Test confidence evaluation."""
        score = self.evaluator.evaluate(
            output_id="out_1",
            score=0.85
        )
        
        self.assertEqual(score.output_id, "out_1")
        self.assertEqual(score.score, 0.85)
        self.assertEqual(score.level, ConfidenceLevel.HIGH)
    
    def test_calibration(self):
        """Test calibration tracking."""
        # High confidence, correct
        self.evaluator.evaluate("out_1", score=0.9)
        self.evaluator.record_outcome("out_1", was_correct=True)
        
        # High confidence, wrong (overconfident)
        self.evaluator.evaluate("out_2", score=0.9)
        self.evaluator.record_outcome("out_2", was_correct=False)
        
        metrics = self.evaluator.get_calibration_metrics()
        
        self.assertIsNotNone(metrics)
        self.assertEqual(metrics.expected_accuracy, 0.9)
        self.assertEqual(metrics.actual_accuracy, 0.5)  # 1 of 2 correct


class TestErrorDetector(unittest.TestCase):
    """Test ErrorDetector."""
    
    def setUp(self):
        self.detector = ErrorDetector()
    
    def test_detect_format_error(self):
        """Test format error detection."""
        errors = self.detector.detect(
            output_id="out_1",
            output="Not valid JSON: {broken",
            expected='{"valid": "json"}'
        )
        
        self.assertTrue(len(errors) > 0)
    
    def test_check_hallucination(self):
        """Test hallucination detection."""
        is_hallucination = self.detector.check_hallucination(
            "I think maybe it could be true"
        )
        
        self.assertTrue(is_hallucination)
    
    def test_error_patterns(self):
        """Test error pattern detection."""
        # Add multiple similar errors
        for i in range(5):
            self.detector.add_error(
                output_id=f"out_{i}",
                error_type=ErrorType.HALLUCINATION,
                description="Model made up facts",
                severity=4
            )
        
        patterns = self.detector.get_error_patterns(min_frequency=3)
        
        self.assertTrue(len(patterns) > 0)
        self.assertEqual(patterns[0].error_type, ErrorType.HALLUCINATION)


class TestRuleUpdater(unittest.TestCase):
    """Test RuleUpdater."""
    
    def setUp(self):
        self.updater = RuleUpdater()
    
    def test_add_rule(self):
        """Test adding rule."""
        rule = self.updater.add_rule(
            rule_id="rule_1",
            name="Test Rule",
            description="Test description",
            rule_text="IF x THEN y"
        )
        
        self.assertEqual(rule.rule_id, "rule_1")
        self.assertEqual(rule.status, RuleStatus.ACTIVE)
        self.assertEqual(len(rule.versions), 1)
    
    def test_update_rule(self):
        """Test updating rule."""
        self.updater.add_rule(
            rule_id="rule_1",
            name="Test Rule",
            description="Test description",
            rule_text="IF x THEN y"
        )
        
        updated = self.updater.update_rule(
            rule_id="rule_1",
            new_rule_text="IF x AND z THEN y",
            reason="Added condition z"
        )
        
        self.assertEqual(len(updated.versions), 2)
        self.assertEqual(updated.rule_text, "IF x AND z THEN y")
    
    def test_record_application(self):
        """Test recording rule application."""
        rule = self.updater.add_rule(
            rule_id="rule_1",
            name="Test Rule",
            description="Test description",
            rule_text="IF x THEN y"
        )
        
        self.updater.record_application("rule_1", success=True, confidence=0.9)
        self.updater.record_application("rule_1", success=True, confidence=0.8)
        self.updater.record_application("rule_1", success=False, confidence=0.7)
        
        self.assertEqual(rule.performance.times_applied, 3)
        self.assertEqual(rule.performance.success_count, 2)
        self.assertEqual(rule.performance.failure_count, 1)
        self.assertAlmostEqual(rule.performance.success_rate, 2/3, places=2)
    
    def test_get_underperforming_rules(self):
        """Test getting underperforming rules."""
        # Add good rule
        self.updater.add_rule(
            rule_id="good_rule",
            name="Good Rule",
            description="Works well",
            rule_text="IF x THEN y"
        )
        
        for _ in range(10):
            self.updater.record_application("good_rule", success=True)
        
        # Add bad rule
        self.updater.add_rule(
            rule_id="bad_rule",
            name="Bad Rule",
            description="Doesn't work",
            rule_text="IF a THEN b"
        )
        
        for _ in range(10):
            self.updater.record_application("bad_rule", success=False)
        
        underperforming = self.updater.get_underperforming_rules(threshold=0.6)
        
        self.assertEqual(len(underperforming), 1)
        self.assertEqual(underperforming[0].rule_id, "bad_rule")


class TestLearningLoop(unittest.TestCase):
    """Test LearningLoop."""
    
    def setUp(self):
        self.loop = LearningLoop()
    
    def test_add_feedback(self):
        """Test adding feedback through loop."""
        feedback = self.loop.add_feedback(
            output_id="out_1",
            feedback_type=FeedbackType.USEFUL,
            rating=5
        )
        
        self.assertEqual(feedback.output_id, "out_1")
    
    def test_evaluate_confidence(self):
        """Test confidence evaluation through loop."""
        score = self.loop.evaluate_confidence(
            output_id="out_1",
            score=0.9
        )
        
        self.assertEqual(score.output_id, "out_1")
        self.assertEqual(score.score, 0.9)
    
    def test_detect_errors(self):
        """Test error detection through loop."""
        errors = self.loop.detect_errors(
            output_id="out_1",
            output="bad output",
            expected="good output"
        )
        
        self.assertTrue(isinstance(errors, list))
    
    def test_run_cycle(self):
        """Test running learning cycle."""
        # Add some data
        self.loop.add_feedback("out_1", FeedbackType.USEFUL, 5)
        self.loop.evaluate_confidence("out_1", 0.9)
        
        # Run cycle
        cycle = self.loop.run_cycle(auto_update=False)
        
        self.assertIsNotNone(cycle.cycle_id)
        self.assertGreater(cycle.feedbacks_processed, 0)
    
    def test_generate_report(self):
        """Test report generation."""
        # Add data
        self.loop.add_feedback("out_1", FeedbackType.USEFUL, 5)
        self.loop.evaluate_confidence("out_1", 0.9)
        self.loop.run_cycle(auto_update=False)
        
        # Generate report
        report = self.loop.generate_report(period_days=7)
        
        self.assertIsNotNone(report.report_id)
        self.assertIsNotNone(report.metrics)


if __name__ == "__main__":
    unittest.main()
