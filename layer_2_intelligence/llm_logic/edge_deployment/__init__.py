"""
Module 101: Edge Deployment
===========================

Offline-first AI deployment for field devices with:
- Store-and-forward sync logic
- Model quantization (.gguf, ONNX, TensorRT)
- Encrypted local storage
- Health monitoring and failover

Based on aidev.md requirements for construction QAQC field deployment.
"""

from .core import (
    EdgeDeploymentModule,
    EdgeDevice,
    DeviceType,
    DeviceStatus,
    SyncStatus,
    ModelFormat,
    DeploymentConfig,
)

from .offline_sync import (
    OfflineSyncManager,
    SyncQueue,
    SyncStrategy,
    SyncEvent,
    ConflictResolution,
    ExponentialBackoff,
)

from .model_quantization import (
    ModelQuantizer,
    QuantizationFormat,
    QuantizationLevel,
    GGUFConverter,
    ONNXConverter,
    TensorRTConverter,
    QuantizationMetrics,
)

from .local_storage import (
    EncryptedStorage,
    StorageBackend,
    EncryptionAlgorithm,
    DataRecord,
    StorageTransaction,
    CompactionStrategy,
)

from .health_monitor import (
    HealthMonitor,
    HealthStatus,
    HealthMetric,
    HeartbeatManager,
    FailoverPolicy,
    DeviceHealthReport,
)

from .model_distribution import (
    ModelDistributor,
    DistributionStrategy,
    VersionCheck,
    IntegrityVerifier,
    ModelPackage,
    DeploymentPipeline,
)

__all__ = [
    # Core
    'EdgeDeploymentModule',
    'EdgeDevice',
    'DeviceType',
    'DeviceStatus',
    'SyncStatus',
    'ModelFormat',
    'DeploymentConfig',
    
    # Offline Sync
    'OfflineSyncManager',
    'SyncQueue',
    'SyncStrategy',
    'SyncEvent',
    'ConflictResolution',
    'ExponentialBackoff',
    
    # Model Quantization
    'ModelQuantizer',
    'QuantizationFormat',
    'QuantizationLevel',
    'GGUFConverter',
    'ONNXConverter',
    'TensorRTConverter',
    'QuantizationMetrics',
    
    # Local Storage
    'EncryptedStorage',
    'StorageBackend',
    'EncryptionAlgorithm',
    'DataRecord',
    'StorageTransaction',
    'CompactionStrategy',
    
    # Health Monitor
    'HealthMonitor',
    'HealthStatus',
    'HealthMetric',
    'HeartbeatManager',
    'FailoverPolicy',
    'DeviceHealthReport',
    
    # Model Distribution
    'ModelDistributor',
    'DistributionStrategy',
    'VersionCheck',
    'IntegrityVerifier',
    'ModelPackage',
    'DeploymentPipeline',
]
