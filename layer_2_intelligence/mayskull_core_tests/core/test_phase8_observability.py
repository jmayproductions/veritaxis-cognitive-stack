"""
Phase 8 Integration Tests: Observability Layer

Tests the complete observability stack integration:
- Cost tracking
- Drift detection  
- Production monitoring
- Cost-aware routing
- Dataset collection

Validates end-to-end workflows.
"""

import pytest
import tempfile
from pathlib import Path
from datetime import datetime

from mayskull.core.observability import (
    # Cost tracking
    CostTracker,
    ModelProvider,
    TokenUsage,
    
    # Drift detection
    DriftDetector,
    ModelHealthMonitor,
    
    # Production monitoring
    ProductionMonitor,
    
    # Dataset collection
    DatasetCollector,
    DataQualityConfig,
    DatasetFormat,
)


class TestPhase8Integration:
    """Test complete observability workflow integration."""
    
    def test_production_monitor_with_cost_tracking(self):
        """Test production monitor integration with cost tracking."""
        monitor = ProductionMonitor()
        cost_tracker = CostTracker()
        
        # Log interaction
        result = monitor.log_interaction(
            llm_input="Test query for cost tracking integration",
            llm_output="Test response for cost tracking integration",
            metadata={'model': 'gpt-4', 'latency_ms': 200, 'cost': 0.01}
        )
        
        assert result['logged'] is True
        
        # Record cost
        cost_tracker.record_usage(
            operation_id=result['log_id'],
            model_name='gpt-4',
            input_tokens=50,
            output_tokens=100
        )
        
        # Verify tracking
        cost = cost_tracker.get_current_period_cost()
        assert cost > 0
    
    def test_production_monitor_with_dataset_collection(self):
        """Test production monitor integration with dataset collection."""
        monitor = ProductionMonitor()
        collector = DatasetCollector(
            monitor,
            DataQualityConfig(min_rating=3, remove_duplicates=False)
        )
        
        # Log interactions
        log_ids = []
        for i in range(10):
            result = monitor.log_interaction(
                llm_input=f"This is question number {i} for production testing",
                llm_output=f"This is the answer for question {i} for production",
                metadata={'model': 'gpt-4', 'latency_ms': 200 + i * 10}
            )
            log_ids.append(result['log_id'])
        
        # Add feedback to some
        for i, log_id in enumerate(log_ids[:7]):
            monitor.add_human_feedback(
                log_id=log_id,
                rating=3 + (i % 3),  # Ratings: 3, 4, 5, 3, 4, 5, 3
                feedback_type='helpful'
            )
        
        # Collect training data
        collected = collector.collect_from_feedback()
        assert collected == 7
        
        # Verify statistics
        stats = collector.get_statistics()
        assert stats.total_examples == 7
        assert 3 <= stats.average_rating <= 5
        assert stats.unique_models == {'gpt-4'}
    
    def test_data_quality_affects_collection(self):
        """Test that data quality filters affect dataset collection."""
        monitor = ProductionMonitor()
        
        # Log varied quality interactions
        for i in range(20):
            result = monitor.log_interaction(
                llm_input=f"Quality test query number {i} for filtering",
                llm_output=f"Quality test response number {i} for filtering",
                metadata={'model': 'gpt-4'}
            )
            
            # Add feedback with varied ratings
            monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=1 + (i % 5),  # Ratings 1-5
                feedback_type='quality_test'
            )
        
        # Collect with different quality thresholds
        collector_low = DatasetCollector(
            monitor,
            DataQualityConfig(min_rating=1, remove_duplicates=False)
        )
        collector_high = DatasetCollector(
            monitor,
            DataQualityConfig(min_rating=4, remove_duplicates=False)
        )
        
        count_low = collector_low.collect_from_feedback()
        count_high = collector_high.collect_from_feedback()
        
        # High threshold should collect fewer examples
        assert count_low >= count_high
        assert count_high > 0  # Should still have some high-quality examples
    
    def test_cost_tracker_with_multiple_operations(self):
        """Test cost tracker with multiple operations."""
        cost_tracker = CostTracker()
        
        # Record multiple usages
        for i in range(10):
            cost_tracker.record_usage(
                operation_id=f"op_{i}",
                model_name='gpt-4',
                input_tokens=50 + i * 10,
                output_tokens=100 + i * 20,
                user_id=f"user_{i % 3}"
            )
        
        # Verify tracking
        total_cost = cost_tracker.get_current_period_cost()
        assert total_cost > 0
        
        # Get breakdown by user
        by_user = cost_tracker.get_cost_by_user()
        assert len(by_user) == 3  # 3 unique users


class TestObservabilityScenarios:
    """Test realistic observability scenarios."""
    
    def test_feedback_driven_improvement_workflow(self):
        """Test complete feedback-driven improvement workflow."""
        monitor = ProductionMonitor()
        collector = DatasetCollector(
            monitor,
            DataQualityConfig(min_rating=4)
        )
        
        # Phase 1: Initial deployment (mixed quality)
        for i in range(20):
            result = monitor.log_interaction(
                llm_input=f"Initial deployment query {i} for feedback testing",
                llm_output=f"Initial model response {i} for feedback",
                metadata={'model': 'v1.0', 'phase': 'initial'}
            )
            
            # Mixed feedback
            rating = 3 if i < 10 else 5
            monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=rating,
                feedback_type='production_feedback'
            )
        
        # Collect training data from high-quality examples
        initial_count = collector.collect_from_feedback()
        assert initial_count >= 10  # At least 10 high-rated (5) examples
        
        # Export for retraining
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "retrain.jsonl"
            collector.export_dataset(
                output_path,
                format=DatasetFormat.OPENAI_FINETUNE
            )
            assert output_path.exists()
        
        # Phase 2: After retraining (improved quality)
        collector.clear()
        
        for i in range(20):
            result = monitor.log_interaction(
                llm_input=f"Post-retrain query {i} for feedback testing",
                llm_output=f"Improved model response {i} after retraining",
                metadata={'model': 'v2.0', 'phase': 'post-retrain'}
            )
            
            # Better feedback after retraining
            rating = 5 if i < 15 else 4
            monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=rating,
                feedback_type='production_feedback'
            )
        
        # Collect again
        improved_count = collector.collect_from_feedback()
        assert improved_count >= 15  # Most examples meet quality threshold
        
        # Verify improvement in statistics
        stats = collector.get_statistics()
        assert stats.average_rating >= 4.5
    
    def test_multi_model_cost_comparison(self):
        """Test cost tracking across multiple models."""
        cost_tracker = CostTracker()
        
        models = ['gpt-4', 'gpt-3.5-turbo', 'claude-3-opus']
        
        # Track usage for each model
        for model in models:
            for i in range(5):
                cost_tracker.record_usage(
                    operation_id=f"{model}_op_{i}",
                    model_name=model,
                    input_tokens=100,
                    output_tokens=200
                )
        
        # Get cost breakdown by model
        by_model = cost_tracker.get_cost_by_model()
        assert len(by_model) == 3  # 3 models tracked
        
        # Verify total cost
        total = cost_tracker.get_current_period_cost()
        assert total > 0
    
    def test_production_monitoring_with_failure_tracking(self):
        """Test production monitoring tracks failures."""
        monitor = ProductionMonitor()
        
        # Log successful and failed interactions
        for i in range(10):
            success = i % 3 != 0  # Fail every 3rd request
            result = monitor.log_interaction(
                llm_input=f"Query {i} for failure tracking testing",
                llm_output=f"Response {i} for failure tracking",
                metadata={
                    'model': 'gpt-4',
                    'success': success,
                    'failure_mode': 'timeout' if not success else None
                }
            )
        
        # Monitor should have tracked failures
        assert len(monitor._logs) == 10
        failed = [log for log in monitor._logs if not log['success']]
        assert len(failed) > 0
    
    def test_dataset_export_formats(self):
        """Test exporting datasets in multiple formats."""
        monitor = ProductionMonitor()
        collector = DatasetCollector(monitor)
        
        # Log and rate some interactions
        for i in range(5):
            result = monitor.log_interaction(
                llm_input=f"Export test query number {i} for format testing",
                llm_output=f"Export test response number {i} for formats",
                metadata={'model': 'gpt-4'}
            )
            monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=4,
                feedback_type='test'
            )
        
        collector.collect_from_feedback()
        
        # Test multiple export formats
        with tempfile.TemporaryDirectory() as tmpdir:
            # JSONL
            jsonl_path = Path(tmpdir) / "data.jsonl"
            collector.export_dataset(jsonl_path, format=DatasetFormat.JSONL)
            assert jsonl_path.exists()
            
            # JSON
            json_path = Path(tmpdir) / "data.json"
            collector.export_dataset(json_path, format=DatasetFormat.JSON)
            assert json_path.exists()
            
            # CSV
            csv_path = Path(tmpdir) / "data.csv"
            collector.export_dataset(csv_path, format=DatasetFormat.CSV)
            assert csv_path.exists()
            
            # OpenAI format
            openai_path = Path(tmpdir) / "openai.jsonl"
            collector.export_dataset(openai_path, format=DatasetFormat.OPENAI_FINETUNE)
            assert openai_path.exists()


