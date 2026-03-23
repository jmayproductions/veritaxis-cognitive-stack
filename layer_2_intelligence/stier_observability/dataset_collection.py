# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Retrain Dataset Collection
# ═══════════════════════════════════════════════════════════════════════════════
# Collects annotated production data for model retraining.
# Implements the "data flywheel": Production → Human Feedback → Training Data → Better Models
# Based on "What We Learned from a Year of Building with LLMs" patterns.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import hashlib
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from .production_monitor import ProductionMonitor


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════════

class DatasetFormat(Enum):
    """Format for exported datasets."""
    JSONL = "jsonl"              # JSON Lines (one example per line)
    JSON = "json"                # Single JSON array
    PARQUET = "parquet"          # Apache Parquet (columnar)
    CSV = "csv"                  # Comma-separated values
    OPENAI_FINETUNE = "openai"   # OpenAI fine-tuning format


class QualityThreshold(Enum):
    """Quality filtering thresholds."""
    ANY = 0      # Include all data
    LOW = 2      # Rating >= 2
    MEDIUM = 3   # Rating >= 3
    HIGH = 4     # Rating >= 4
    EXCELLENT = 5  # Rating == 5


class DataSplit(Enum):
    """Dataset split types."""
    TRAIN = "train"
    VALIDATION = "val"
    TEST = "test"


# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class TrainingExample:
    """A single training example."""
    example_id: str
    input: str
    output: str
    rating: int
    feedback_type: str
    timestamp: datetime
    
    # Metadata
    latency_ms: float = 0.0
    cost: float = 0.0
    model: Optional[str] = None
    annotations: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'example_id': self.example_id,
            'input': self.input,
            'output': self.output,
            'rating': self.rating,
            'feedback_type': self.feedback_type,
            'timestamp': self.timestamp.isoformat(),
            'latency_ms': self.latency_ms,
            'cost': self.cost,
            'model': self.model,
            'annotations': self.annotations
        }
    
    def to_openai_format(self) -> Dict[str, Any]:
        """Convert to OpenAI fine-tuning format."""
        return {
            'messages': [
                {'role': 'user', 'content': self.input},
                {'role': 'assistant', 'content': self.output}
            ]
        }


@dataclass
class DatasetStats:
    """Statistics about a collected dataset."""
    total_examples: int = 0
    by_rating: Dict[int, int] = field(default_factory=lambda: defaultdict(int))
    by_feedback_type: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    date_range: Tuple[Optional[datetime], Optional[datetime]] = (None, None)
    average_rating: float = 0.0
    average_latency_ms: float = 0.0
    total_cost: float = 0.0
    unique_models: Set[str] = field(default_factory=set)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        start, end = self.date_range
        return {
            'total_examples': self.total_examples,
            'by_rating': dict(self.by_rating),
            'by_feedback_type': dict(self.by_feedback_type),
            'date_range': {
                'start': start.isoformat() if start else None,
                'end': end.isoformat() if end else None
            },
            'average_rating': self.average_rating,
            'average_latency_ms': self.average_latency_ms,
            'total_cost': self.total_cost,
            'unique_models': list(self.unique_models)
        }


@dataclass
class DataQualityConfig:
    """Configuration for data quality filtering."""
    min_rating: int = 3
    required_feedback_types: Optional[Set[str]] = None
    exclude_feedback_types: Optional[Set[str]] = None
    min_input_length: int = 10
    max_input_length: int = 10000
    min_output_length: int = 10
    max_output_length: int = 10000
    remove_duplicates: bool = True
    remove_pii: bool = False  # Placeholder for PII detection
    balance_by_rating: bool = False
    max_examples_per_rating: Optional[int] = None


# ═══════════════════════════════════════════════════════════════════════════════
# DATASET COLLECTOR
# ═══════════════════════════════════════════════════════════════════════════════

class DatasetCollector:
    """
    Collects annotated production data for model retraining.
    
    Pattern: Data Flywheel from "What We Learned from a Year of Building with LLMs"
    1. Production traffic generates interactions
    2. Humans provide feedback/annotations
    3. High-quality examples collected into datasets
    4. Models retrained on this data
    5. Improved models deployed to production
    6. Repeat
    
    Features:
    - Quality filtering (min rating, feedback types)
    - Deduplication (same input/output pairs)
    - Train/val/test splitting
    - Multiple export formats
    - Dataset statistics
    """
    
    def __init__(
        self,
        production_monitor: ProductionMonitor,
        quality_config: Optional[DataQualityConfig] = None
    ):
        """
        Initialize dataset collector.
        
        Args:
            production_monitor: ProductionMonitor instance
            quality_config: Quality filtering configuration
        """
        self.monitor = production_monitor
        self.quality_config = quality_config or DataQualityConfig()
        
        # Collected examples
        self._examples: List[TrainingExample] = []
        self._seen_hashes: Set[str] = set()
    
    def collect_from_feedback(
        self,
        min_date: Optional[datetime] = None,
        max_date: Optional[datetime] = None
    ) -> int:
        """
        Collect training examples from production monitor feedback.
        
        Args:
            min_date: Minimum date for feedback
            max_date: Maximum date for feedback
        
        Returns:
            Number of examples collected
        """
        # Get feedback from monitor
        feedback_list = self.monitor._human_feedback
        
        collected_count = 0
        
        for feedback in feedback_list:
            # Date filtering
            feedback_time = datetime.fromisoformat(feedback['timestamp'])
            if min_date and feedback_time < min_date:
                continue
            if max_date and feedback_time > max_date:
                continue
            
            # Get the corresponding log entry
            log_id = feedback['log_id']
            log_entry = next((log for log in self.monitor._logs if log['log_id'] == log_id), None)
            
            if not log_entry:
                continue
            
            # Create training example
            example = TrainingExample(
                example_id=log_id,
                input=log_entry['input'],
                output=log_entry['output'],
                rating=feedback['rating'],
                feedback_type=feedback['feedback_type'],
                timestamp=feedback_time,
                latency_ms=log_entry.get('latency_ms', 0.0),
                cost=log_entry.get('cost', 0.0),
                model=log_entry.get('metadata', {}).get('model'),
                annotations=feedback.get('annotations', {})
            )
            
            # Apply quality filters
            if self._passes_quality_filters(example):
                # Check for duplicates
                if self.quality_config.remove_duplicates:
                    example_hash = self._hash_example(example)
                    if example_hash in self._seen_hashes:
                        continue
                    self._seen_hashes.add(example_hash)
                
                self._examples.append(example)
                collected_count += 1
        
        return collected_count
    
    def _passes_quality_filters(self, example: TrainingExample) -> bool:
        """Check if example passes quality filters."""
        config = self.quality_config
        
        # Rating filter
        if example.rating < config.min_rating:
            return False
        
        # Feedback type filters
        if config.required_feedback_types:
            if example.feedback_type not in config.required_feedback_types:
                return False
        
        if config.exclude_feedback_types:
            if example.feedback_type in config.exclude_feedback_types:
                return False
        
        # Length filters
        if len(example.input) < config.min_input_length:
            return False
        if len(example.input) > config.max_input_length:
            return False
        if len(example.output) < config.min_output_length:
            return False
        if len(example.output) > config.max_output_length:
            return False
        
        return True
    
    def _hash_example(self, example: TrainingExample) -> str:
        """Generate hash for deduplication."""
        content = f"{example.input}|{example.output}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def balance_dataset(self, max_per_rating: Optional[int] = None) -> int:
        """
        Balance dataset by rating to prevent class imbalance.
        
        Args:
            max_per_rating: Maximum examples per rating level
        
        Returns:
            Number of examples removed
        """
        if not self.quality_config.balance_by_rating:
            return 0
        
        max_per_rating = max_per_rating or self.quality_config.max_examples_per_rating
        if not max_per_rating:
            return 0
        
        # Group by rating
        by_rating = defaultdict(list)
        for example in self._examples:
            by_rating[example.rating].append(example)
        
        # Limit each rating
        balanced_examples = []
        removed_count = 0
        
        for rating, examples in by_rating.items():
            if len(examples) > max_per_rating:
                # Keep highest quality examples (by annotations if available)
                sorted_examples = sorted(
                    examples,
                    key=lambda e: (len(e.annotations), e.timestamp),
                    reverse=True
                )
                balanced_examples.extend(sorted_examples[:max_per_rating])
                removed_count += len(examples) - max_per_rating
            else:
                balanced_examples.extend(examples)
        
        self._examples = balanced_examples
        return removed_count
    
    def split_dataset(
        self,
        train_ratio: float = 0.8,
        val_ratio: float = 0.1,
        test_ratio: float = 0.1,
        shuffle: bool = True
    ) -> Dict[DataSplit, List[TrainingExample]]:
        """
        Split dataset into train/val/test sets.
        
        Args:
            train_ratio: Proportion for training
            val_ratio: Proportion for validation
            test_ratio: Proportion for test
            shuffle: Whether to shuffle before splitting
        
        Returns:
            Dictionary mapping split type to examples
        """
        assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 0.001, "Ratios must sum to 1.0"
        
        examples = self._examples.copy()
        
        if shuffle:
            import random
            random.shuffle(examples)
        
        total = len(examples)
        train_end = int(total * train_ratio)
        val_end = train_end + int(total * val_ratio)
        
        return {
            DataSplit.TRAIN: examples[:train_end],
            DataSplit.VALIDATION: examples[train_end:val_end],
            DataSplit.TEST: examples[val_end:]
        }
    
    def export_dataset(
        self,
        output_path: Path,
        format: DatasetFormat = DatasetFormat.JSONL,
        split: Optional[DataSplit] = None,
        examples: Optional[List[TrainingExample]] = None
    ) -> Dict[str, Any]:
        """
        Export dataset to file.
        
        Args:
            output_path: Output file path
            format: Export format
            split: Which split to export (or None for all)
            examples: Specific examples to export (overrides split)
        
        Returns:
            Export metadata
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Determine which examples to export
        if examples is not None:
            export_examples = examples
        else:
            export_examples = self._examples
        
        # Export based on format
        if format == DatasetFormat.JSONL:
            self._export_jsonl(output_path, export_examples)
        elif format == DatasetFormat.JSON:
            self._export_json(output_path, export_examples)
        elif format == DatasetFormat.OPENAI_FINETUNE:
            self._export_openai(output_path, export_examples)
        elif format == DatasetFormat.CSV:
            self._export_csv(output_path, export_examples)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        return {
            'path': str(output_path),
            'format': format.value,
            'count': len(export_examples),
            'timestamp': datetime.now().isoformat()
        }
    
    def _export_jsonl(self, path: Path, examples: List[TrainingExample]) -> None:
        """Export as JSON Lines."""
        with open(path, 'w', encoding='utf-8') as f:
            for example in examples:
                f.write(json.dumps(example.to_dict()) + '\n')
    
    def _export_json(self, path: Path, examples: List[TrainingExample]) -> None:
        """Export as single JSON array."""
        data = [example.to_dict() for example in examples]
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    def _export_openai(self, path: Path, examples: List[TrainingExample]) -> None:
        """Export in OpenAI fine-tuning format."""
        with open(path, 'w', encoding='utf-8') as f:
            for example in examples:
                f.write(json.dumps(example.to_openai_format()) + '\n')
    
    def _export_csv(self, path: Path, examples: List[TrainingExample]) -> None:
        """Export as CSV."""
        import csv
        
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['example_id', 'input', 'output', 'rating', 'feedback_type', 'timestamp'])
            
            for example in examples:
                writer.writerow([
                    example.example_id,
                    example.input,
                    example.output,
                    example.rating,
                    example.feedback_type,
                    example.timestamp.isoformat()
                ])
    
    def get_statistics(self) -> DatasetStats:
        """
        Get dataset statistics.
        
        Returns:
            DatasetStats object
        """
        if not self._examples:
            return DatasetStats()
        
        stats = DatasetStats()
        stats.total_examples = len(self._examples)
        
        # By rating
        for example in self._examples:
            stats.by_rating[example.rating] += 1
        
        # By feedback type
        for example in self._examples:
            stats.by_feedback_type[example.feedback_type] += 1
        
        # Date range
        dates = [e.timestamp for e in self._examples]
        stats.date_range = (min(dates), max(dates))
        
        # Averages
        stats.average_rating = sum(e.rating for e in self._examples) / len(self._examples)
        stats.average_latency_ms = sum(e.latency_ms for e in self._examples) / len(self._examples)
        stats.total_cost = sum(e.cost for e in self._examples)
        
        # Unique models
        stats.unique_models = set(e.model for e in self._examples if e.model)
        
        return stats
    
    def clear(self) -> None:
        """Clear collected examples."""
        self._examples.clear()
        self._seen_hashes.clear()
    
    def get_examples(self) -> List[TrainingExample]:
        """Get all collected examples."""
        return self._examples.copy()
    
    def add_example(self, example: TrainingExample) -> bool:
        """
        Manually add an example.
        
        Args:
            example: TrainingExample to add
        
        Returns:
            True if added, False if filtered out
        """
        if not self._passes_quality_filters(example):
            return False
        
        if self.quality_config.remove_duplicates:
            example_hash = self._hash_example(example)
            if example_hash in self._seen_hashes:
                return False
            self._seen_hashes.add(example_hash)
        
        self._examples.append(example)
        return True
