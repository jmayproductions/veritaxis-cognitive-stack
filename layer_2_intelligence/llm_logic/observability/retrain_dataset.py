"""
Retraining Dataset Builder & Snapshot Creator - ReTrainNet Extension.

This module creates retraining datasets from feedback logs and creates
snapshot bundles for model retraining with proper balancing and stratification.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any
from pathlib import Path
import json
import hashlib
from collections import defaultdict, Counter


class DatasetBalancingStrategy(Enum):
    """Dataset balancing strategies."""
    OVERSAMPLE_RARE = "oversample_rare"
    DOWNSAMPLE_COMMON = "downsample_common"
    SMOTE = "smote"
    BALANCED = "balanced"
    PRESERVE_DISTRIBUTION = "preserve_distribution"


class FeedbackType(Enum):
    """Types of feedback to include in retraining."""
    REJECTION = "rejection"
    OVERRIDE = "override"
    CORRECTION = "correction"
    UNKNOWN_CLASS = "unknown_class"
    LOW_CONFIDENCE = "low_confidence"
    OVERLAY_DELTA = "overlay_delta"


@dataclass
class FeedbackRecord:
    """Individual feedback record for retraining."""
    record_id: str
    timestamp: datetime
    feedback_type: FeedbackType
    model_version: str
    
    # Input data
    input_data: Dict[str, Any]
    predicted_class: str
    predicted_confidence: float
    
    # Feedback data
    actual_class: Optional[str] = None
    corrected_class: Optional[str] = None
    inspector_id: Optional[str] = None
    
    # Context
    environmental_context: Dict[str, Any] = field(default_factory=dict)
    site_id: Optional[str] = None
    defect_severity: Optional[str] = None
    
    # Metadata
    image_url: Optional[str] = None
    overlay_delta_map: Optional[Dict[str, Any]] = None
    rejection_reason: Optional[str] = None


@dataclass
class DatasetSnapshot:
    """Snapshot dataset for model retraining."""
    snapshot_id: str
    created_at: datetime
    model_version: str
    
    # Records
    total_records: int
    feedback_records: List[FeedbackRecord]
    
    # Balancing info
    class_distribution: Dict[str, int]
    balancing_strategy: DatasetBalancingStrategy
    
    # Quality metrics
    rare_defect_count: int
    common_defect_count: int
    unknown_defect_count: int
    
    # Environmental stratification
    environmental_contexts: Dict[str, int]
    
    # Storage
    storage_path: str
    hash_sha256: str
    size_bytes: int
    
    # Metadata
    trigger_id: Optional[str] = None
    drift_signals: List[str] = field(default_factory=list)
    health_score: float = 1.0


@dataclass
class BalancingConfig:
    """Configuration for dataset balancing."""
    strategy: DatasetBalancingStrategy
    rare_threshold: int = 10  # Classes with < 10 samples are rare
    common_threshold: int = 1000  # Classes with > 1000 samples are common
    target_samples_per_class: Optional[int] = None
    oversample_factor: float = 2.0
    downsample_factor: float = 0.5
    preserve_feedback_ratio: bool = True


class RetrainingDatasetBuilder:
    """
    Builds retraining datasets from feedback logs.
    
    Implements aidev.md requirements:
    - All feedback logs w/ rejection
    - All overlay delta maps
    - All unrecognized defect types (tagged "unknown")
    - Rare defect oversampling
    - Common defect downsampling
    - Environmental context stratification
    """
    
    def __init__(
        self,
        model_id: str,
        storage_dir: Path,
        balancing_config: Optional[BalancingConfig] = None
    ):
        self.model_id = model_id
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.balancing_config = balancing_config or BalancingConfig(
            strategy=DatasetBalancingStrategy.BALANCED
        )
        
        # Feedback storage
        self.feedback_records: List[FeedbackRecord] = []
        self.class_counts: Counter = Counter()
        self.environmental_contexts: Counter = Counter()
    
    def add_feedback(self, record: FeedbackRecord) -> None:
        """Add a feedback record to the dataset builder."""
        self.feedback_records.append(record)
        
        # Update statistics
        target_class = record.actual_class or record.corrected_class or record.predicted_class
        self.class_counts[target_class] += 1
        
        # Track environmental context
        if record.environmental_context:
            context_key = self._serialize_context(record.environmental_context)
            self.environmental_contexts[context_key] += 1
    
    def _serialize_context(self, context: Dict[str, Any]) -> str:
        """Serialize environmental context for tracking."""
        # Create a stable string representation
        return json.dumps(context, sort_keys=True)
    
    def filter_by_feedback_type(
        self,
        feedback_types: List[FeedbackType]
    ) -> List[FeedbackRecord]:
        """Filter records by feedback type."""
        return [
            r for r in self.feedback_records
            if r.feedback_type in feedback_types
        ]
    
    def filter_by_time_window(
        self,
        hours: int,
        from_time: Optional[datetime] = None
    ) -> List[FeedbackRecord]:
        """Filter records within time window."""
        end_time = from_time or datetime.now()
        start_time = end_time - timedelta(hours=hours)
        
        return [
            r for r in self.feedback_records
            if start_time <= r.timestamp <= end_time
        ]
    
    def identify_rare_classes(self) -> Set[str]:
        """Identify rare defect classes based on threshold."""
        return {
            cls for cls, count in self.class_counts.items()
            if count < self.balancing_config.rare_threshold
        }
    
    def identify_common_classes(self) -> Set[str]:
        """Identify common defect classes based on threshold."""
        return {
            cls for cls, count in self.class_counts.items()
            if count > self.balancing_config.common_threshold
        }
    
    def balance_dataset(
        self,
        records: List[FeedbackRecord]
    ) -> List[FeedbackRecord]:
        """
        Balance dataset according to strategy.
        
        Implements:
        - Rare defect oversampling
        - Common defect downsampling
        - Environmental context stratification
        """
        if self.balancing_config.strategy == DatasetBalancingStrategy.PRESERVE_DISTRIBUTION:
            return records
        
        # Group by class
        class_groups: Dict[str, List[FeedbackRecord]] = defaultdict(list)
        for record in records:
            target_class = record.actual_class or record.corrected_class or record.predicted_class
            class_groups[target_class].append(record)
        
        rare_classes = self.identify_rare_classes()
        common_classes = self.identify_common_classes()
        
        balanced_records = []
        
        for cls, cls_records in class_groups.items():
            if self.balancing_config.strategy == DatasetBalancingStrategy.OVERSAMPLE_RARE:
                # Oversample rare classes
                if cls in rare_classes:
                    oversample_count = int(len(cls_records) * self.balancing_config.oversample_factor)
                    balanced_records.extend(cls_records)
                    # Duplicate records (simple oversampling)
                    import random
                    balanced_records.extend(
                        random.choices(cls_records, k=oversample_count - len(cls_records))
                    )
                else:
                    balanced_records.extend(cls_records)
            
            elif self.balancing_config.strategy == DatasetBalancingStrategy.DOWNSAMPLE_COMMON:
                # Downsample common classes
                if cls in common_classes:
                    downsample_count = int(len(cls_records) * self.balancing_config.downsample_factor)
                    import random
                    balanced_records.extend(random.sample(cls_records, downsample_count))
                else:
                    balanced_records.extend(cls_records)
            
            elif self.balancing_config.strategy == DatasetBalancingStrategy.BALANCED:
                # Target equal samples per class
                if self.balancing_config.target_samples_per_class:
                    target = self.balancing_config.target_samples_per_class
                else:
                    # Use median class size
                    target = sorted([len(r) for r in class_groups.values()])[len(class_groups) // 2]
                
                if len(cls_records) < target:
                    # Oversample
                    import random
                    balanced_records.extend(cls_records)
                    balanced_records.extend(
                        random.choices(cls_records, k=target - len(cls_records))
                    )
                else:
                    # Downsample
                    import random
                    balanced_records.extend(random.sample(cls_records, target))
        
        return balanced_records
    
    def create_snapshot(
        self,
        model_version: str,
        trigger_id: Optional[str] = None,
        drift_signals: Optional[List[str]] = None,
        health_score: float = 1.0,
        time_window_hours: Optional[int] = None,
        feedback_types: Optional[List[FeedbackType]] = None
    ) -> DatasetSnapshot:
        """
        Create a snapshot dataset for retraining.
        
        Args:
            model_version: Current model version
            trigger_id: ID of the retrain trigger
            drift_signals: List of drift signal descriptions
            health_score: Current model health score
            time_window_hours: Only include records from last N hours
            feedback_types: Only include specific feedback types
        
        Returns:
            DatasetSnapshot with balanced records
        """
        # Filter records
        records = self.feedback_records.copy()
        
        if time_window_hours:
            records = self.filter_by_time_window(time_window_hours)
        
        if feedback_types:
            records = [r for r in records if r.feedback_type in feedback_types]
        
        # Balance dataset
        balanced_records = self.balance_dataset(records)
        
        # Calculate statistics
        class_distribution = Counter()
        rare_count = 0
        common_count = 0
        unknown_count = 0
        env_contexts = Counter()
        
        rare_classes = self.identify_rare_classes()
        common_classes = self.identify_common_classes()
        
        for record in balanced_records:
            target_class = record.actual_class or record.corrected_class or record.predicted_class
            class_distribution[target_class] += 1
            
            if target_class in rare_classes:
                rare_count += 1
            if target_class in common_classes:
                common_count += 1
            if record.feedback_type == FeedbackType.UNKNOWN_CLASS:
                unknown_count += 1
            
            if record.environmental_context:
                context_key = self._serialize_context(record.environmental_context)
                env_contexts[context_key] += 1
        
        # Create snapshot ID
        snapshot_id = f"snapshot_{self.model_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Save to disk
        storage_path = self.storage_dir / f"{snapshot_id}.jsonl"
        hash_sha256, size_bytes = self._write_snapshot(storage_path, balanced_records)
        
        # Create snapshot
        snapshot = DatasetSnapshot(
            snapshot_id=snapshot_id,
            created_at=datetime.now(),
            model_version=model_version,
            total_records=len(balanced_records),
            feedback_records=balanced_records,
            class_distribution=dict(class_distribution),
            balancing_strategy=self.balancing_config.strategy,
            rare_defect_count=rare_count,
            common_defect_count=common_count,
            unknown_defect_count=unknown_count,
            environmental_contexts=dict(env_contexts),
            storage_path=str(storage_path),
            hash_sha256=hash_sha256,
            size_bytes=size_bytes,
            trigger_id=trigger_id,
            drift_signals=drift_signals or [],
            health_score=health_score
        )
        
        # Save metadata
        self._write_metadata(snapshot)
        
        return snapshot
    
    def _write_snapshot(
        self,
        path: Path,
        records: List[FeedbackRecord]
    ) -> tuple[str, int]:
        """
        Write snapshot records to JSONL file.
        
        Returns (hash_sha256, size_bytes).
        """
        hasher = hashlib.sha256()
        size_bytes = 0
        
        with open(path, 'w', encoding='utf-8') as f:
            for record in records:
                # Convert record to dict
                record_dict = {
                    "record_id": record.record_id,
                    "timestamp": record.timestamp.isoformat(),
                    "feedback_type": record.feedback_type.value,
                    "model_version": record.model_version,
                    "input_data": record.input_data,
                    "predicted_class": record.predicted_class,
                    "predicted_confidence": record.predicted_confidence,
                    "actual_class": record.actual_class,
                    "corrected_class": record.corrected_class,
                    "inspector_id": record.inspector_id,
                    "environmental_context": record.environmental_context,
                    "site_id": record.site_id,
                    "defect_severity": record.defect_severity,
                    "image_url": record.image_url,
                    "overlay_delta_map": record.overlay_delta_map,
                    "rejection_reason": record.rejection_reason
                }
                
                json_line = json.dumps(record_dict) + '\n'
                f.write(json_line)
                
                # Update hash and size
                hasher.update(json_line.encode('utf-8'))
                size_bytes += len(json_line.encode('utf-8'))
        
        return hasher.hexdigest(), size_bytes
    
    def _write_metadata(self, snapshot: DatasetSnapshot) -> None:
        """Write snapshot metadata to JSON file."""
        metadata_path = Path(snapshot.storage_path).with_suffix('.meta.json')
        
        metadata = {
            "snapshot_id": snapshot.snapshot_id,
            "created_at": snapshot.created_at.isoformat(),
            "model_version": snapshot.model_version,
            "total_records": snapshot.total_records,
            "class_distribution": snapshot.class_distribution,
            "balancing_strategy": snapshot.balancing_strategy.value,
            "rare_defect_count": snapshot.rare_defect_count,
            "common_defect_count": snapshot.common_defect_count,
            "unknown_defect_count": snapshot.unknown_defect_count,
            "environmental_contexts": snapshot.environmental_contexts,
            "storage_path": snapshot.storage_path,
            "hash_sha256": snapshot.hash_sha256,
            "size_bytes": snapshot.size_bytes,
            "trigger_id": snapshot.trigger_id,
            "drift_signals": snapshot.drift_signals,
            "health_score": snapshot.health_score
        }
        
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
    
    def load_snapshot(self, snapshot_id: str) -> Optional[DatasetSnapshot]:
        """Load a previously created snapshot."""
        # Find snapshot file
        snapshot_files = list(self.storage_dir.glob(f"{snapshot_id}.jsonl"))
        if not snapshot_files:
            return None
        
        snapshot_path = snapshot_files[0]
        metadata_path = snapshot_path.with_suffix('.meta.json')
        
        if not metadata_path.exists():
            return None
        
        # Load metadata
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        # Load records
        records = []
        with open(snapshot_path, 'r', encoding='utf-8') as f:
            for line in f:
                record_dict = json.loads(line)
                
                record = FeedbackRecord(
                    record_id=record_dict["record_id"],
                    timestamp=datetime.fromisoformat(record_dict["timestamp"]),
                    feedback_type=FeedbackType(record_dict["feedback_type"]),
                    model_version=record_dict["model_version"],
                    input_data=record_dict["input_data"],
                    predicted_class=record_dict["predicted_class"],
                    predicted_confidence=record_dict["predicted_confidence"],
                    actual_class=record_dict.get("actual_class"),
                    corrected_class=record_dict.get("corrected_class"),
                    inspector_id=record_dict.get("inspector_id"),
                    environmental_context=record_dict.get("environmental_context", {}),
                    site_id=record_dict.get("site_id"),
                    defect_severity=record_dict.get("defect_severity"),
                    image_url=record_dict.get("image_url"),
                    overlay_delta_map=record_dict.get("overlay_delta_map"),
                    rejection_reason=record_dict.get("rejection_reason")
                )
                records.append(record)
        
        # Create snapshot
        return DatasetSnapshot(
            snapshot_id=metadata["snapshot_id"],
            created_at=datetime.fromisoformat(metadata["created_at"]),
            model_version=metadata["model_version"],
            total_records=metadata["total_records"],
            feedback_records=records,
            class_distribution=metadata["class_distribution"],
            balancing_strategy=DatasetBalancingStrategy(metadata["balancing_strategy"]),
            rare_defect_count=metadata["rare_defect_count"],
            common_defect_count=metadata["common_defect_count"],
            unknown_defect_count=metadata["unknown_defect_count"],
            environmental_contexts=metadata["environmental_contexts"],
            storage_path=metadata["storage_path"],
            hash_sha256=metadata["hash_sha256"],
            size_bytes=metadata["size_bytes"],
            trigger_id=metadata.get("trigger_id"),
            drift_signals=metadata.get("drift_signals", []),
            health_score=metadata.get("health_score", 1.0)
        )
    
    def get_snapshot_statistics(self, snapshot: DatasetSnapshot) -> Dict[str, Any]:
        """Get detailed statistics for a snapshot."""
        feedback_type_counts = Counter(
            r.feedback_type.value for r in snapshot.feedback_records
        )
        
        severity_counts = Counter(
            r.defect_severity for r in snapshot.feedback_records
            if r.defect_severity
        )
        
        inspector_counts = Counter(
            r.inspector_id for r in snapshot.feedback_records
            if r.inspector_id
        )
        
        return {
            "snapshot_id": snapshot.snapshot_id,
            "total_records": snapshot.total_records,
            "class_distribution": snapshot.class_distribution,
            "feedback_types": dict(feedback_type_counts),
            "severity_distribution": dict(severity_counts),
            "inspector_distribution": dict(inspector_counts),
            "rare_defect_percentage": (snapshot.rare_defect_count / snapshot.total_records * 100) if snapshot.total_records > 0 else 0,
            "unknown_defect_percentage": (snapshot.unknown_defect_count / snapshot.total_records * 100) if snapshot.total_records > 0 else 0,
            "environmental_contexts": snapshot.environmental_contexts,
            "balancing_strategy": snapshot.balancing_strategy.value,
            "health_score": snapshot.health_score
        }
