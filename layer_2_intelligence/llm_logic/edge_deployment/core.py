"""
Edge Deployment Core Module
===========================

Core infrastructure for edge device deployment with offline-first architecture.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime


class DeviceType(Enum):
    """Types of edge devices."""
    FIELD_TABLET = "field_tablet"
    DRONE = "drone"
    HEADSET_AR = "headset_ar"
    HANDHELD_CAMERA = "handheld_camera"
    SENSOR_GATEWAY = "sensor_gateway"
    ROBOT = "robot"


class DeviceStatus(Enum):
    """Device operational status."""
    ACTIVE = "active"
    OFFLINE = "offline"
    SYNCING = "syncing"
    DEGRADED = "degraded"
    FAILED = "failed"
    MAINTENANCE = "maintenance"


class SyncStatus(Enum):
    """Data synchronization status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CONFLICT = "conflict"


class ModelFormat(Enum):
    """Supported model formats for edge deployment."""
    GGUF = "gguf"  # GPT-Generated Unified Format
    ONNX = "onnx"  # Open Neural Network Exchange
    TENSORRT = "tensorrt"  # NVIDIA TensorRT
    TFLITE = "tflite"  # TensorFlow Lite
    COREML = "coreml"  # Apple Core ML
    PYTORCH_MOBILE = "pytorch_mobile"


@dataclass
class DeploymentConfig:
    """Configuration for edge deployment."""
    device_id: str
    device_type: DeviceType
    model_format: ModelFormat
    
    # Resource limits
    max_memory_mb: int = 2048
    max_storage_mb: int = 10240
    target_latency_ms: int = 500
    
    # Sync settings
    sync_interval_seconds: int = 300
    offline_buffer_size: int = 10000
    max_retry_attempts: int = 5
    
    # Security
    encryption_enabled: bool = True
    require_authentication: bool = True
    
    # Performance
    enable_quantization: bool = True
    enable_compression: bool = True
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EdgeDevice:
    """Represents an edge device in the field."""
    device_id: str
    device_type: DeviceType
    status: DeviceStatus
    
    # Hardware specs
    cpu_cores: int
    total_memory_mb: int
    available_storage_mb: int
    
    # Network
    network_available: bool
    last_sync_time: Optional[datetime] = None
    
    # Current deployment
    deployed_model_version: Optional[str] = None
    model_format: Optional[ModelFormat] = None
    
    # Metrics
    uptime_seconds: int = 0
    inference_count: int = 0
    sync_pending_count: int = 0
    
    # Location (for field deployment)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    site_id: Optional[str] = None
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_online(self) -> bool:
        """Check if device is online."""
        return self.network_available and self.status != DeviceStatus.OFFLINE
    
    def needs_sync(self) -> bool:
        """Check if device needs synchronization."""
        if self.sync_pending_count > 0:
            return True
        if self.last_sync_time is None:
            return True
        return False
    
    def can_accept_model(self, model_size_mb: int) -> bool:
        """Check if device has capacity for model."""
        return self.available_storage_mb >= model_size_mb


class EdgeDeploymentModule:
    """
    Main module for edge deployment management.
    
    Orchestrates deployment of AI models to field devices with:
    - Offline-first architecture
    - Automatic sync when connectivity returns
    - Health monitoring
    - Failover support
    """
    
    def __init__(self, config: Optional[DeploymentConfig] = None):
        """Initialize edge deployment module."""
        self.config = config or DeploymentConfig(
            device_id="default",
            device_type=DeviceType.FIELD_TABLET,
            model_format=ModelFormat.ONNX
        )
        self.devices: Dict[str, EdgeDevice] = {}
        self.active_deployments: Dict[str, str] = {}  # device_id -> model_version
    
    def register_device(self, device: EdgeDevice) -> bool:
        """Register a new edge device."""
        if device.device_id in self.devices:
            return False
        self.devices[device.device_id] = device
        return True
    
    def get_device(self, device_id: str) -> Optional[EdgeDevice]:
        """Get device by ID."""
        return self.devices.get(device_id)
    
    def list_devices(
        self,
        device_type: Optional[DeviceType] = None,
        status: Optional[DeviceStatus] = None
    ) -> List[EdgeDevice]:
        """List devices with optional filtering."""
        devices = list(self.devices.values())
        
        if device_type:
            devices = [d for d in devices if d.device_type == device_type]
        if status:
            devices = [d for d in devices if d.status == status]
        
        return devices
    
    def update_device_status(self, device_id: str, status: DeviceStatus) -> bool:
        """Update device operational status."""
        device = self.get_device(device_id)
        if not device:
            return False
        device.status = status
        return True
    
    def check_deployment_readiness(self, device_id: str, model_size_mb: int) -> Dict[str, Any]:
        """Check if device is ready for model deployment."""
        device = self.get_device(device_id)
        if not device:
            return {
                "ready": False,
                "reason": "Device not found"
            }
        
        checks = {
            "device_active": device.status == DeviceStatus.ACTIVE,
            "sufficient_storage": device.can_accept_model(model_size_mb),
            "compatible_format": device.model_format in [
                ModelFormat.GGUF, ModelFormat.ONNX, ModelFormat.TENSORRT
            ]
        }
        
        ready = all(checks.values())
        
        return {
            "ready": ready,
            "checks": checks,
            "device": device
        }
    
    def deploy_model(
        self,
        device_id: str,
        model_version: str,
        model_path: str
    ) -> bool:
        """Deploy model to edge device."""
        readiness = self.check_deployment_readiness(device_id, 100)  # Simplified
        if not readiness["ready"]:
            return False
        
        device = self.get_device(device_id)
        if device:
            device.deployed_model_version = model_version
            self.active_deployments[device_id] = model_version
            return True
        
        return False
    
    def get_deployment_status(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Get current deployment status for device."""
        device = self.get_device(device_id)
        if not device:
            return None
        
        return {
            "device_id": device_id,
            "status": device.status.value,
            "model_version": device.deployed_model_version,
            "network_available": device.network_available,
            "sync_pending": device.sync_pending_count,
            "last_sync": device.last_sync_time,
            "uptime_seconds": device.uptime_seconds,
            "inference_count": device.inference_count
        }
