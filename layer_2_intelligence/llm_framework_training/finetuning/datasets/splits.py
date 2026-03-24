"""
Dataset Splitting - Train/Val/Test with Stratification

Supports multiple splitting strategies:
- Random split
- Stratified split (by label/category)
- Temporal split (by timestamp)
- K-fold cross-validation
"""

import random
import numpy as np
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple, Callable


class SplitStrategy(Enum):
    """Dataset splitting strategy"""
    RANDOM = "random"
    STRATIFIED = "stratified"
    TEMPORAL = "temporal"
    K_FOLD = "k_fold"
    MANUAL = "manual"


@dataclass
class SplitConfig:
    """Configuration for dataset splitting"""
    
    strategy: SplitStrategy = SplitStrategy.RANDOM
    
    # Split ratios (must sum to 1.0)
    train_ratio: float = 0.8
    val_ratio: float = 0.1
    test_ratio: float = 0.1
    
    # Random seed for reproducibility
    seed: int = 42
    
    # Stratification config
    stratify_by: Optional[str] = None  # Field name to stratify by
    min_samples_per_class: int = 1
    
    # Temporal config
    temporal_field: Optional[str] = None  # Timestamp field
    
    # K-fold config
    k_folds: int = 5
    
    # Validation
    shuffle: bool = True
    validate_splits: bool = True
    
    def __post_init__(self):
        """Validate configuration"""
        total = self.train_ratio + self.val_ratio + self.test_ratio
        if not (0.99 <= total <= 1.01):  # Allow small float errors
            raise ValueError(
                f"Split ratios must sum to 1.0, got {total}"
            )
        
        if self.strategy == SplitStrategy.STRATIFIED and not self.stratify_by:
            raise ValueError("stratify_by must be set for STRATIFIED strategy")
        
        if self.strategy == SplitStrategy.TEMPORAL and not self.temporal_field:
            raise ValueError("temporal_field must be set for TEMPORAL strategy")


@dataclass
class SplitResult:
    """Result of dataset splitting"""
    
    train_indices: List[int]
    val_indices: List[int]
    test_indices: List[int]
    
    # Split metadata
    strategy: SplitStrategy
    config: SplitConfig
    
    # Statistics
    train_size: int = 0
    val_size: int = 0
    test_size: int = 0
    total_size: int = 0
    
    # Stratification statistics (if applicable)
    class_distribution: Dict[str, Dict[str, int]] = field(default_factory=dict)
    
    # Hashes for versioning
    train_hash: Optional[str] = None
    val_hash: Optional[str] = None
    test_hash: Optional[str] = None
    
    def __post_init__(self):
        self.train_size = len(self.train_indices)
        self.val_size = len(self.val_indices)
        self.test_size = len(self.test_indices)
        self.total_size = self.train_size + self.val_size + self.test_size
    
    def summary(self) -> str:
        """Human-readable summary"""
        return (
            f"Split Summary ({self.strategy.value}):\n"
            f"  Train: {self.train_size} ({self.train_size/self.total_size*100:.1f}%)\n"
            f"  Val:   {self.val_size} ({self.val_size/self.total_size*100:.1f}%)\n"
            f"  Test:  {self.test_size} ({self.test_size/self.total_size*100:.1f}%)\n"
            f"  Total: {self.total_size}"
        )


class DatasetSplitter:
    """
    Dataset splitting with multiple strategies.
    
    Ensures:
    - Reproducibility (via seeding)
    - No data leakage between splits
    - Proper stratification when needed
    - Validation of split quality
    """
    
    def __init__(self, config: SplitConfig):
        self.config = config
        
        # Set random seed
        random.seed(config.seed)
        np.random.seed(config.seed)
    
    def split(
        self,
        samples: List[Dict[str, Any]]
    ) -> SplitResult:
        """
        Split dataset according to configuration.
        
        Args:
            samples: List of dataset samples
            
        Returns:
            SplitResult with train/val/test indices
        """
        n_samples = len(samples)
        
        if n_samples == 0:
            raise ValueError("Cannot split empty dataset")
        
        # Select strategy
        if self.config.strategy == SplitStrategy.RANDOM:
            result = self._random_split(samples)
        elif self.config.strategy == SplitStrategy.STRATIFIED:
            result = self._stratified_split(samples)
        elif self.config.strategy == SplitStrategy.TEMPORAL:
            result = self._temporal_split(samples)
        elif self.config.strategy == SplitStrategy.K_FOLD:
            result = self._k_fold_split(samples)
        else:
            raise ValueError(f"Unknown strategy: {self.config.strategy}")
        
        # Validate splits
        if self.config.validate_splits:
            self._validate_splits(result, samples)
        
        # Compute class distributions for stratified splits
        if self.config.stratify_by:
            result.class_distribution = self._compute_class_distribution(
                samples, result
            )
        
        return result
    
    def _random_split(
        self,
        samples: List[Dict[str, Any]]
    ) -> SplitResult:
        """Random split"""
        n_samples = len(samples)
        indices = list(range(n_samples))
        
        if self.config.shuffle:
            random.shuffle(indices)
        
        # Calculate split points
        n_train = int(n_samples * self.config.train_ratio)
        n_val = int(n_samples * self.config.val_ratio)
        
        train_indices = indices[:n_train]
        val_indices = indices[n_train:n_train + n_val]
        test_indices = indices[n_train + n_val:]
        
        return SplitResult(
            train_indices=train_indices,
            val_indices=val_indices,
            test_indices=test_indices,
            strategy=SplitStrategy.RANDOM,
            config=self.config
        )
    
    def _stratified_split(
        self,
        samples: List[Dict[str, Any]]
    ) -> SplitResult:
        """
        Stratified split - maintains class distribution across splits.
        
        Critical for imbalanced datasets.
        """
        stratify_field = self.config.stratify_by
        
        # Group samples by class
        class_indices = defaultdict(list)
        for idx, sample in enumerate(samples):
            if stratify_field not in sample:
                raise ValueError(
                    f"Sample {idx} missing stratify field: {stratify_field}"
                )
            
            class_label = sample[stratify_field]
            class_indices[class_label].append(idx)
        
        # Validate minimum samples per class
        for class_label, indices in class_indices.items():
            if len(indices) < self.config.min_samples_per_class:
                raise ValueError(
                    f"Class '{class_label}' has only {len(indices)} samples, "
                    f"minimum required: {self.config.min_samples_per_class}"
                )
        
        # Split each class separately
        train_indices = []
        val_indices = []
        test_indices = []
        
        for class_label, indices in class_indices.items():
            if self.config.shuffle:
                random.shuffle(indices)
            
            n_class = len(indices)
            n_train = max(1, int(n_class * self.config.train_ratio))
            n_val = max(1, int(n_class * self.config.val_ratio))
            
            train_indices.extend(indices[:n_train])
            val_indices.extend(indices[n_train:n_train + n_val])
            test_indices.extend(indices[n_train + n_val:])
        
        # Shuffle combined splits
        if self.config.shuffle:
            random.shuffle(train_indices)
            random.shuffle(val_indices)
            random.shuffle(test_indices)
        
        return SplitResult(
            train_indices=train_indices,
            val_indices=val_indices,
            test_indices=test_indices,
            strategy=SplitStrategy.STRATIFIED,
            config=self.config
        )
    
    def _temporal_split(
        self,
        samples: List[Dict[str, Any]]
    ) -> SplitResult:
        """
        Temporal split - preserves time ordering.
        
        Critical for time-series data to prevent data leakage.
        No shuffling - maintains chronological order.
        """
        temporal_field = self.config.temporal_field
        
        # Extract timestamps
        timestamped = []
        for idx, sample in enumerate(samples):
            if temporal_field not in sample:
                raise ValueError(
                    f"Sample {idx} missing temporal field: {temporal_field}"
                )
            
            timestamp = sample[temporal_field]
            timestamped.append((timestamp, idx))
        
        # Sort by timestamp (ascending)
        timestamped.sort(key=lambda x: x[0])
        sorted_indices = [idx for _, idx in timestamped]
        
        # Split chronologically (NO shuffle)
        n_samples = len(sorted_indices)
        n_train = int(n_samples * self.config.train_ratio)
        n_val = int(n_samples * self.config.val_ratio)
        
        train_indices = sorted_indices[:n_train]
        val_indices = sorted_indices[n_train:n_train + n_val]
        test_indices = sorted_indices[n_train + n_val:]
        
        return SplitResult(
            train_indices=train_indices,
            val_indices=val_indices,
            test_indices=test_indices,
            strategy=SplitStrategy.TEMPORAL,
            config=self.config
        )
    
    def _k_fold_split(
        self,
        samples: List[Dict[str, Any]]
    ) -> List[SplitResult]:
        """
        K-fold cross-validation split.
        
        Returns list of K split results.
        """
        n_samples = len(samples)
        indices = list(range(n_samples))
        
        if self.config.shuffle:
            random.shuffle(indices)
        
        # Calculate fold size
        fold_size = n_samples // self.config.k_folds
        
        results = []
        for k in range(self.config.k_folds):
            # k-th fold is validation
            val_start = k * fold_size
            val_end = (k + 1) * fold_size if k < self.config.k_folds - 1 else n_samples
            
            val_indices = indices[val_start:val_end]
            train_indices = indices[:val_start] + indices[val_end:]
            
            # No test set in k-fold
            results.append(SplitResult(
                train_indices=train_indices,
                val_indices=val_indices,
                test_indices=[],
                strategy=SplitStrategy.K_FOLD,
                config=self.config
            ))
        
        return results
    
    def _validate_splits(
        self,
        result: SplitResult,
        samples: List[Dict[str, Any]]
    ):
        """
        Validate split quality.
        
        Checks:
        1. No overlap between splits
        2. All samples accounted for
        3. Split ratios approximately correct
        """
        train_set = set(result.train_indices)
        val_set = set(result.val_indices)
        test_set = set(result.test_indices)
        
        # Check no overlap
        if train_set & val_set:
            raise ValueError("Train and val splits overlap!")
        if train_set & test_set:
            raise ValueError("Train and test splits overlap!")
        if val_set & test_set:
            raise ValueError("Val and test splits overlap!")
        
        # Check all samples accounted for
        all_indices = train_set | val_set | test_set
        expected_indices = set(range(len(samples)))
        
        if all_indices != expected_indices:
            missing = expected_indices - all_indices
            extra = all_indices - expected_indices
            raise ValueError(
                f"Split validation failed. Missing: {missing}, Extra: {extra}"
            )
        
        # Check ratios (allow 5% tolerance)
        n_total = len(samples)
        actual_train_ratio = len(train_set) / n_total
        actual_val_ratio = len(val_set) / n_total
        actual_test_ratio = len(test_set) / n_total
        
        def check_ratio(actual, expected, name):
            if abs(actual - expected) > 0.05:
                print(
                    f"Warning: {name} ratio {actual:.3f} differs from "
                    f"expected {expected:.3f} (tolerance: 0.05)"
                )
        
        check_ratio(actual_train_ratio, self.config.train_ratio, "Train")
        check_ratio(actual_val_ratio, self.config.val_ratio, "Val")
        check_ratio(actual_test_ratio, self.config.test_ratio, "Test")
    
    def _compute_class_distribution(
        self,
        samples: List[Dict[str, Any]],
        result: SplitResult
    ) -> Dict[str, Dict[str, int]]:
        """Compute class distribution for each split"""
        stratify_field = self.config.stratify_by
        
        def count_classes(indices: List[int]) -> Dict[str, int]:
            counts = defaultdict(int)
            for idx in indices:
                class_label = samples[idx][stratify_field]
                counts[class_label] += 1
            return dict(counts)
        
        return {
            'train': count_classes(result.train_indices),
            'val': count_classes(result.val_indices),
            'test': count_classes(result.test_indices)
        }


def validate_split_quality(
    samples: List[Dict[str, Any]],
    result: SplitResult,
    stratify_by: Optional[str] = None,
    max_imbalance: float = 0.10  # 10% max difference
) -> Tuple[bool, List[str]]:
    """
    Validate split quality metrics.
    
    Returns:
        (is_valid, warnings)
    """
    warnings = []
    
    # Check minimum sizes
    if result.val_size < 10:
        warnings.append(f"Val set very small: {result.val_size} samples")
    
    if result.test_size < 10:
        warnings.append(f"Test set very small: {result.test_size} samples")
    
    # Check class balance if stratifying
    if stratify_by and result.class_distribution:
        for split_name, class_counts in result.class_distribution.items():
            total = sum(class_counts.values())
            
            for class_label, count in class_counts.items():
                ratio = count / total
                
                # Compare to overall distribution
                overall_count = sum(
                    result.class_distribution[s].get(class_label, 0)
                    for s in ['train', 'val', 'test']
                )
                overall_total = result.total_size
                overall_ratio = overall_count / overall_total
                
                imbalance = abs(ratio - overall_ratio)
                if imbalance > max_imbalance:
                    warnings.append(
                        f"{split_name} split: class '{class_label}' imbalance "
                        f"{imbalance:.2%} (ratio: {ratio:.2%} vs overall: {overall_ratio:.2%})"
                    )
    
    is_valid = len(warnings) == 0
    return is_valid, warnings
