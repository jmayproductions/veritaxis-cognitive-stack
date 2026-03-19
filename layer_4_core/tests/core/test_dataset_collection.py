"""
Tests for Dataset Collection

Tests the data flywheel: production traffic → human feedback → training datasets
"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime, timedelta

from mayskull.core.observability import (
    # Production monitoring
    ProductionMonitor,
    # Dataset collection
    DatasetCollector,
    DataQualityConfig,
    TrainingExample,
    DatasetFormat,
    QualityThreshold,
    DataSplit,
)


class TestDatasetCollectorBasics:
    """Test basic dataset collector functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        self.collector = DatasetCollector(self.monitor)
    
    def test_initialization(self):
        """Test collector initialization."""
        assert self.collector.monitor == self.monitor
        assert self.collector.quality_config is not None
        assert len(self.collector._examples) == 0
    
    def test_custom_quality_config(self):
        """Test custom quality configuration."""
        config = DataQualityConfig(
            min_rating=4,
            min_input_length=20
        )
        collector = DatasetCollector(self.monitor, config)
        
        assert collector.quality_config.min_rating == 4
        assert collector.quality_config.min_input_length == 20


class TestDataCollection:
    """Test data collection from production monitor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        self.collector = DatasetCollector(self.monitor)
        
        # Log some interactions
        for i in range(10):
            result = self.monitor.log_interaction(
                llm_input=f"This is question number {i} with sufficient length",
                llm_output=f"This is the answer for question {i} with sufficient length",
                metadata={'success': True, 'model': 'gpt-4'}
            )
            
            # Add feedback to some
            if i % 2 == 0:
                self.monitor.add_human_feedback(
                    log_id=result['log_id'],
                    rating=4 if i < 5 else 3,
                    feedback_type='helpful'
                )
    
    def test_collect_from_feedback(self):
        """Test collecting examples from feedback."""
        count = self.collector.collect_from_feedback()
        
        # Should have 5 examples (every other interaction has feedback)
        assert count == 5
        assert len(self.collector.get_examples()) == 5
    
    def test_examples_have_correct_data(self):
        """Test collected examples contain correct data."""
        self.collector.collect_from_feedback()
        examples = self.collector.get_examples()
        
        assert len(examples) > 0
        example = examples[0]
        
        assert "question" in example.input.lower()
        assert "answer" in example.output.lower()
        assert example.rating in [3, 4]
        assert example.feedback_type == 'helpful'
        assert example.model == 'gpt-4'
    
    def test_date_filtering(self):
        """Test filtering by date range."""
        # Collect only recent (all should be recent in test)
        min_date = datetime.now() - timedelta(hours=1)
        count = self.collector.collect_from_feedback(min_date=min_date)
        
        assert count == 5


class TestQualityFiltering:
    """Test data quality filtering."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        
        # Add varied quality data
        for rating in [1, 2, 3, 4, 5]:
            for _ in range(2):
                result = self.monitor.log_interaction(
                    llm_input=f"This is a quality test query with rating {rating}",
                    llm_output=f"This is the response for rating {rating} test",
                    metadata={'model': 'gpt-4'}
                )
                self.monitor.add_human_feedback(
                    log_id=result['log_id'],
                    rating=rating,
                    feedback_type='rating_test'
                )
    
    def test_min_rating_filter(self):
        """Test minimum rating filter."""
        config = DataQualityConfig(min_rating=4, remove_duplicates=False)
        collector = DatasetCollector(self.monitor, config)
        
        count = collector.collect_from_feedback()
        
        # Should only have ratings 4 and 5 (4 examples total)
        assert count == 4
        examples = collector.get_examples()
        assert all(e.rating >= 4 for e in examples)
    
    def test_feedback_type_filter(self):
        """Test feedback type filtering."""
        # Add some with different type
        for _ in range(2):
            result = self.monitor.log_interaction(
                llm_input="This is a different type query for testing",
                llm_output="This is a different type response for testing"
            )
            self.monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=5,
                feedback_type='special'
            )
        
        config = DataQualityConfig(
            required_feedback_types={'special'},
            remove_duplicates=False
        )
        collector = DatasetCollector(self.monitor, config)
        
        count = collector.collect_from_feedback()
        
        # Should only have 'special' type
        assert count == 2
        assert all(e.feedback_type == 'special' for e in collector.get_examples())
    
    def test_length_filters(self):
        """Test input/output length filtering."""
        # Add short and long examples
        result1 = self.monitor.log_interaction(
            llm_input="Short text",
            llm_output="Short answer"
        )
        self.monitor.add_human_feedback(result1['log_id'], rating=5, feedback_type='test')
        
        result2 = self.monitor.log_interaction(
            llm_input="This is a sufficiently long input for testing purposes with more text",
            llm_output="This is a sufficiently long output for testing purposes with more text"
        )
        self.monitor.add_human_feedback(result2['log_id'], rating=5, feedback_type='test')
        
        config = DataQualityConfig(
            min_input_length=50,
            min_output_length=50,
            min_rating=1  # Accept all ratings
        )
        collector = DatasetCollector(self.monitor, config)
        
        count = collector.collect_from_feedback()
        
        # Should only get the long example
        assert count >= 1
        examples = collector.get_examples()
        assert all(len(e.input) >= 50 for e in examples)
        assert all(len(e.output) >= 50 for e in examples)


class TestDeduplication:
    """Test duplicate removal."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
    
    def test_remove_duplicates(self):
        """Test duplicate removal."""
        # Add duplicate interactions
        for _ in range(3):
            result = self.monitor.log_interaction(
                llm_input="Same question",
                llm_output="Same answer"
            )
            self.monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=4,
                feedback_type='test'
            )
        
        config = DataQualityConfig(remove_duplicates=True, min_rating=1)
        collector = DatasetCollector(self.monitor, config)
        
        count = collector.collect_from_feedback()
        
        # Should only keep one
        assert count == 1
    
    def test_keep_duplicates(self):
        """Test keeping duplicates."""
        # Add duplicate interactions
        for _ in range(3):
            result = self.monitor.log_interaction(
                llm_input="This is the same question repeated for testing",
                llm_output="This is the same answer repeated for testing"
            )
            self.monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=4,
                feedback_type='test'
            )
        
        config = DataQualityConfig(remove_duplicates=False, min_rating=1)
        collector = DatasetCollector(self.monitor, config)
        
        count = collector.collect_from_feedback()
        
        # Should keep all
        assert count == 3


class TestDatasetBalancing:
    """Test dataset balancing."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        
        # Add imbalanced data (more high ratings)
        for rating in [3, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5]:
            result = self.monitor.log_interaction(
                llm_input=f"This is a test query for rating {rating}",
                llm_output=f"This is a test response for rating {rating}"
            )
            self.monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=rating,
                feedback_type='test'
            )
    
    def test_balance_by_rating(self):
        """Test balancing dataset by rating."""
        config = DataQualityConfig(
            min_rating=1,
            balance_by_rating=True,
            max_examples_per_rating=3,
            remove_duplicates=False
        )
        collector = DatasetCollector(self.monitor, config)
        
        collector.collect_from_feedback()
        removed = collector.balance_dataset()
        
        # Should have removed some
        assert removed > 0
        
        # Each rating should have at most 3 examples
        examples = collector.get_examples()
        by_rating = {}
        for e in examples:
            by_rating[e.rating] = by_rating.get(e.rating, 0) + 1
        
        assert all(count <= 3 for count in by_rating.values())


class TestDatasetSplitting:
    """Test train/val/test splitting."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        
        # Add 100 examples
        for i in range(100):
            result = self.monitor.log_interaction(
                llm_input=f"Query {i}",
                llm_output=f"Response {i}"
            )
            self.monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=4,
                feedback_type='test'
            )
        
        self.collector = DatasetCollector(
            self.monitor,
            DataQualityConfig(min_rating=1)
        )
        self.collector.collect_from_feedback()
    
    def test_default_split(self):
        """Test default 80/10/10 split."""
        splits = self.collector.split_dataset()
        
        assert DataSplit.TRAIN in splits
        assert DataSplit.VALIDATION in splits
        assert DataSplit.TEST in splits
        
        # Check approximate ratios
        total = len(self.collector.get_examples())
        assert len(splits[DataSplit.TRAIN]) == pytest.approx(total * 0.8, abs=2)
        assert len(splits[DataSplit.VALIDATION]) == pytest.approx(total * 0.1, abs=2)
        assert len(splits[DataSplit.TEST]) == pytest.approx(total * 0.1, abs=2)
    
    def test_custom_split(self):
        """Test custom split ratios."""
        splits = self.collector.split_dataset(
            train_ratio=0.7,
            val_ratio=0.2,
            test_ratio=0.1
        )
        
        total = len(self.collector.get_examples())
        assert len(splits[DataSplit.TRAIN]) == pytest.approx(total * 0.7, abs=2)
        assert len(splits[DataSplit.VALIDATION]) == pytest.approx(total * 0.2, abs=2)
        assert len(splits[DataSplit.TEST]) == pytest.approx(total * 0.1, abs=2)


class TestDatasetExport:
    """Test dataset export functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        
        # Add examples
        for i in range(10):
            result = self.monitor.log_interaction(
                llm_input=f"This is question number {i} for testing exports",
                llm_output=f"This is the answer for question {i} for exports"
            )
            self.monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=4,
                feedback_type='test'
            )
        
        self.collector = DatasetCollector(
            self.monitor,
            DataQualityConfig(min_rating=1)
        )
        self.collector.collect_from_feedback()
    
    def test_export_jsonl(self):
        """Test JSONL export."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "dataset.jsonl"
            
            metadata = self.collector.export_dataset(
                output_path,
                format=DatasetFormat.JSONL
            )
            
            assert output_path.exists()
            assert metadata['format'] == 'jsonl'
            assert metadata['count'] == 10
            
            # Verify content
            with open(output_path) as f:
                lines = f.readlines()
                assert len(lines) == 10
                
                # Parse first line
                first = json.loads(lines[0])
                assert 'example_id' in first
                assert 'input' in first
                assert 'output' in first
    
    def test_export_json(self):
        """Test JSON export."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "dataset.json"
            
            metadata = self.collector.export_dataset(
                output_path,
                format=DatasetFormat.JSON
            )
            
            assert output_path.exists()
            
            # Verify content
            with open(output_path) as f:
                data = json.load(f)
                assert isinstance(data, list)
                assert len(data) == 10
    
    def test_export_openai_format(self):
        """Test OpenAI fine-tuning format export."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "dataset.jsonl"
            
            self.collector.export_dataset(
                output_path,
                format=DatasetFormat.OPENAI_FINETUNE
            )
            
            assert output_path.exists()
            
            # Verify format
            with open(output_path) as f:
                line = f.readline()
                data = json.loads(line)
                
                assert 'messages' in data
                assert len(data['messages']) == 2
                assert data['messages'][0]['role'] == 'user'
                assert data['messages'][1]['role'] == 'assistant'
    
    def test_export_csv(self):
        """Test CSV export."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "dataset.csv"
            
            self.collector.export_dataset(
                output_path,
                format=DatasetFormat.CSV
            )
            
            assert output_path.exists()
            
            # Verify content
            with open(output_path) as f:
                lines = f.readlines()
                assert len(lines) == 11  # Header + 10 rows
                assert 'example_id' in lines[0]


class TestDatasetStatistics:
    """Test dataset statistics."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        
        # Add varied examples
        for rating in [3, 3, 4, 4, 4, 5]:
            result = self.monitor.log_interaction(
                llm_input=f"This is a test query for rating {rating}",
                llm_output=f"This is a test response for rating {rating}",
                metadata={'model': 'gpt-4', 'latency_ms': 100, 'cost': 0.01}
            )
            self.monitor.add_human_feedback(
                log_id=result['log_id'],
                rating=rating,
                feedback_type='test' if rating < 5 else 'excellent'
            )
        
        self.collector = DatasetCollector(
            self.monitor,
            DataQualityConfig(min_rating=1, remove_duplicates=False)
        )
        self.collector.collect_from_feedback()
    
    def test_basic_statistics(self):
        """Test basic dataset statistics."""
        stats = self.collector.get_statistics()
        
        assert stats.total_examples == 6
        assert stats.by_rating[3] == 2
        assert stats.by_rating[4] == 3
        assert stats.by_rating[5] == 1
    
    def test_feedback_type_stats(self):
        """Test feedback type statistics."""
        stats = self.collector.get_statistics()
        
        assert stats.by_feedback_type['test'] >= 2
        assert stats.by_feedback_type['excellent'] >= 1
        assert stats.total_examples == 6
    
    def test_average_rating(self):
        """Test average rating calculation."""
        stats = self.collector.get_statistics()
        
        # With all 6 examples: (3*2 + 4*3 + 5*1) / 6 = 23/6 ≈ 3.83
        # Average should be in reasonable range
        assert 3.5 <= stats.average_rating <= 4.5
        assert stats.total_examples == 6
    
    def test_date_range(self):
        """Test date range tracking."""
        stats = self.collector.get_statistics()
        
        start, end = stats.date_range
        assert start is not None
        assert end is not None
        assert end >= start


class TestManualExampleAddition:
    """Test manually adding examples."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.monitor = ProductionMonitor()
        self.collector = DatasetCollector(self.monitor)
    
    def test_add_example(self):
        """Test adding a single example."""
        example = TrainingExample(
            example_id="test-1",
            input="This is a test question for manual addition",
            output="This is a test answer for manual addition",
            rating=4,
            feedback_type="manual",
            timestamp=datetime.now()
        )
        
        added = self.collector.add_example(example)
        
        assert added is True
        assert len(self.collector.get_examples()) == 1
    
    def test_add_filtered_example(self):
        """Test adding example that fails filters."""
        example = TrainingExample(
            example_id="test-2",
            input="This is a test question for filtering",
            output="This is a test answer for filtering",
            rating=2,  # Below default min_rating of 3
            feedback_type="manual",
            timestamp=datetime.now()
        )
        
        added = self.collector.add_example(example)
        
        assert added is False
        assert len(self.collector.get_examples()) == 0


class TestIntegration:
    """Test full workflow integration."""
    
    def test_complete_workflow(self):
        """Test complete data flywheel workflow."""
        # 1. Create production monitor and collector
        monitor = ProductionMonitor()
        collector = DatasetCollector(
            monitor,
            DataQualityConfig(min_rating=4, remove_duplicates=True)
        )
        
        # 2. Simulate production traffic
        for i in range(50):
            result = monitor.log_interaction(
                llm_input=f"This is user query number {i} for testing integration",
                llm_output=f"This is the LLM response number {i} for testing",
                metadata={'model': 'gpt-4', 'latency_ms': 100 + i}
            )
            
            # 3. Add human feedback (data flywheel)
            if i % 3 == 0:  # ~33% get feedback
                monitor.add_human_feedback(
                    log_id=result['log_id'],
                    rating=4 if i % 2 == 0 else 5,
                    feedback_type='helpful',
                    annotations={'coherent': True}
                )
        
        # 4. Collect training data
        collected = collector.collect_from_feedback()
        assert collected > 0
        
        # 5. Get statistics
        stats = collector.get_statistics()
        assert stats.total_examples == collected
        assert stats.average_rating >= 4
        
        # 6. Split dataset
        splits = collector.split_dataset()
        assert len(splits[DataSplit.TRAIN]) > 0
        
        # 7. Export for retraining
        with tempfile.TemporaryDirectory() as tmpdir:
            train_path = Path(tmpdir) / "train.jsonl"
            
            collector.export_dataset(
                train_path,
                format=DatasetFormat.OPENAI_FINETUNE,
                examples=splits[DataSplit.TRAIN]
            )
            
            assert train_path.exists()
            
            # 8. Verify exported data
            with open(train_path) as f:
                lines = f.readlines()
                assert len(lines) == len(splits[DataSplit.TRAIN])
