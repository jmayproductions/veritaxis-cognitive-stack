"""
Local Model Manager
===================

Manages quantized models for edge inference.
Supports model selection based on device capabilities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
import hashlib
import json
import logging
import os
import threading

from edge.exceptions import (
    ModelNotAvailableError,
    InsufficientResourcesError,
    ModelQuantizationError,
    StorageQuotaExceededError,
)

logger = logging.getLogger(__name__)


class QuantizationLevel(Enum):
    """Quantization levels for edge models."""
    
    FULL = "full"           # FP32, no quantization
    FP16 = "fp16"           # Half precision
    INT8 = "int8"           # 8-bit quantization
    INT4 = "int4"           # 4-bit quantization
    GGML_Q4 = "ggml_q4"     # GGML 4-bit (llama.cpp)
    GGML_Q5 = "ggml_q5"     # GGML 5-bit
    GGML_Q8 = "ggml_q8"     # GGML 8-bit


class ModelCapability(Enum):
    """Capabilities a model can provide."""
    
    TEXT_GENERATION = "text_generation"
    CHAT = "chat"
    EMBEDDING = "embedding"
    CLASSIFICATION = "classification"
    SUMMARIZATION = "summarization"
    EXTRACTION = "extraction"


@dataclass
class DeviceProfile:
    """Hardware profile of the edge device."""
    
    # Memory
    total_ram_gb: float = 4.0
    available_ram_gb: float = 2.0
    
    # Storage
    total_storage_gb: float = 64.0
    available_storage_gb: float = 10.0
    
    # Compute
    has_gpu: bool = False
    gpu_memory_gb: float = 0.0
    cpu_cores: int = 4
    
    # Platform
    platform: str = "linux"  # linux, windows, darwin, android, ios
    arch: str = "x86_64"     # x86_64, arm64, armv7
    
    # Power
    on_battery: bool = False
    battery_percent: float = 100.0
    
    def can_run(self, model: "ModelProfile") -> bool:
        """Check if device can run the model."""
        # RAM check
        if model.required_ram_gb > self.available_ram_gb:
            return False
        
        # Storage check
        if model.size_gb > self.available_storage_gb:
            return False
        
        # GPU check
        if model.requires_gpu and not self.has_gpu:
            return False
        if model.requires_gpu and model.gpu_memory_gb > self.gpu_memory_gb:
            return False
        
        return True


@dataclass
class ModelProfile:
    """Profile of a local model."""
    
    # Identity
    model_id: str = ""
    name: str = ""
    version: str = "1.0.0"
    
    # Files
    path: str = ""
    size_gb: float = 0.0
    checksum: str = ""
    
    # Quantization
    quantization: QuantizationLevel = QuantizationLevel.INT8
    original_model: str = ""  # Base model this was quantized from
    
    # Requirements
    required_ram_gb: float = 2.0
    requires_gpu: bool = False
    gpu_memory_gb: float = 0.0
    
    # Capabilities
    capabilities: List[ModelCapability] = field(default_factory=list)
    context_length: int = 2048
    
    # Performance
    tokens_per_second: float = 0.0  # Measured on device
    latency_ms: float = 0.0
    
    # Metadata
    downloaded_at: Optional[datetime] = None
    last_used: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "model_id": self.model_id,
            "name": self.name,
            "version": self.version,
            "path": self.path,
            "size_gb": self.size_gb,
            "checksum": self.checksum,
            "quantization": self.quantization.value,
            "original_model": self.original_model,
            "required_ram_gb": self.required_ram_gb,
            "requires_gpu": self.requires_gpu,
            "gpu_memory_gb": self.gpu_memory_gb,
            "capabilities": [c.value for c in self.capabilities],
            "context_length": self.context_length,
            "tokens_per_second": self.tokens_per_second,
            "latency_ms": self.latency_ms,
            "downloaded_at": self.downloaded_at.isoformat() if self.downloaded_at else None,
            "last_used": self.last_used.isoformat() if self.last_used else None,
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ModelProfile":
        """Deserialize from dictionary."""
        return cls(
            model_id=data["model_id"],
            name=data["name"],
            version=data.get("version", "1.0.0"),
            path=data.get("path", ""),
            size_gb=data.get("size_gb", 0.0),
            checksum=data.get("checksum", ""),
            quantization=QuantizationLevel(data.get("quantization", "int8")),
            original_model=data.get("original_model", ""),
            required_ram_gb=data.get("required_ram_gb", 2.0),
            requires_gpu=data.get("requires_gpu", False),
            gpu_memory_gb=data.get("gpu_memory_gb", 0.0),
            capabilities=[ModelCapability(c) for c in data.get("capabilities", [])],
            context_length=data.get("context_length", 2048),
            tokens_per_second=data.get("tokens_per_second", 0.0),
            latency_ms=data.get("latency_ms", 0.0),
            downloaded_at=datetime.fromisoformat(data["downloaded_at"]) if data.get("downloaded_at") else None,
            last_used=datetime.fromisoformat(data["last_used"]) if data.get("last_used") else None,
            metadata=data.get("metadata", {}),
        )


@dataclass
class ModelManagerConfig:
    """Configuration for LocalModelManager."""
    
    # Storage
    models_dir: str = ".edge_models"
    max_storage_gb: float = 10.0
    
    # Behavior
    auto_select: bool = True              # Auto-select best model for capability
    preload_models: List[str] = field(default_factory=list)
    
    # Registry
    registry_path: str = ".edge_models/registry.json"
    
    # Inference
    default_context_length: int = 2048
    max_batch_size: int = 1


class LocalModelManager:
    """
    Manages quantized models for edge inference.
    
    Features:
    - Model registry with metadata
    - Device capability matching
    - Automatic model selection
    - Storage quota management
    - Model lifecycle (load/unload)
    
    Example:
        manager = LocalModelManager(
            config=ModelManagerConfig(models_dir="./models"),
            device=DeviceProfile(available_ram_gb=4.0)
        )
        
        # Register a model
        manager.register(ModelProfile(
            model_id="phi-2-q4",
            name="Phi-2 4-bit",
            quantization=QuantizationLevel.INT4,
            capabilities=[ModelCapability.CHAT],
        ))
        
        # Get best model for chat
        model = manager.select_model(capability=ModelCapability.CHAT)
        
        # Load for inference
        manager.load(model.model_id)
    """
    
    def __init__(
        self,
        config: Optional[ModelManagerConfig] = None,
        device: Optional[DeviceProfile] = None,
    ):
        self.config = config or ModelManagerConfig()
        self.device = device or DeviceProfile()
        
        # Model registry
        self._models: Dict[str, ModelProfile] = {}
        self._loaded_models: Dict[str, Any] = {}  # model_id -> loaded model
        
        # Threading
        self._lock = threading.RLock()
        
        # Initialize
        self._ensure_dirs()
        self._load_registry()
        
        logger.info(f"[OK] LocalModelManager initialized ({len(self._models)} models)")
    
    def _ensure_dirs(self) -> None:
        """Ensure model directories exist."""
        Path(self.config.models_dir).mkdir(parents=True, exist_ok=True)
    
    def _load_registry(self) -> None:
        """Load model registry from disk."""
        registry_path = Path(self.config.registry_path)
        if registry_path.exists():
            try:
                with open(registry_path) as f:
                    data = json.load(f)
                for model_data in data.get("models", []):
                    profile = ModelProfile.from_dict(model_data)
                    self._models[profile.model_id] = profile
                logger.info(f"[OK] Loaded {len(self._models)} models from registry")
            except Exception as e:
                logger.error(f"[ERROR] Failed to load registry: {e}")
    
    def _save_registry(self) -> None:
        """Save model registry to disk."""
        registry_path = Path(self.config.registry_path)
        registry_path.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "version": "1.0",
            "updated_at": datetime.utcnow().isoformat(),
            "models": [m.to_dict() for m in self._models.values()],
        }
        
        with open(registry_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def register(self, profile: ModelProfile) -> None:
        """
        Register a model in the local registry.
        
        Args:
            profile: Model profile to register
        """
        with self._lock:
            self._models[profile.model_id] = profile
            self._save_registry()
            logger.info(f"[OK] Registered model: {profile.model_id}")
    
    def unregister(self, model_id: str) -> None:
        """
        Remove a model from the registry.
        
        Args:
            model_id: Model to remove
        """
        with self._lock:
            if model_id in self._loaded_models:
                self.unload(model_id)
            if model_id in self._models:
                del self._models[model_id]
                self._save_registry()
                logger.info(f"[OK] Unregistered model: {model_id}")
    
    def get(self, model_id: str) -> Optional[ModelProfile]:
        """Get model profile by ID."""
        return self._models.get(model_id)
    
    def list_models(
        self,
        capability: Optional[ModelCapability] = None,
        quantization: Optional[QuantizationLevel] = None,
        only_runnable: bool = True,
    ) -> List[ModelProfile]:
        """
        List available models with filtering.
        
        Args:
            capability: Filter by capability
            quantization: Filter by quantization level
            only_runnable: Only models that can run on this device
        
        Returns:
            List of matching ModelProfile objects
        """
        with self._lock:
            result = list(self._models.values())
            
            if capability:
                result = [m for m in result if capability in m.capabilities]
            
            if quantization:
                result = [m for m in result if m.quantization == quantization]
            
            if only_runnable:
                result = [m for m in result if self.device.can_run(m)]
            
            return result
    
    def select_model(
        self,
        capability: ModelCapability,
        prefer_fast: bool = True,
        max_size_gb: Optional[float] = None,
    ) -> Optional[ModelProfile]:
        """
        Select the best model for a capability.
        
        Args:
            capability: Required capability
            prefer_fast: Prefer faster models over larger ones
            max_size_gb: Maximum model size
        
        Returns:
            Best matching ModelProfile or None
        """
        candidates = self.list_models(capability=capability, only_runnable=True)
        
        if max_size_gb:
            candidates = [m for m in candidates if m.size_gb <= max_size_gb]
        
        if not candidates:
            return None
        
        # Score candidates
        def score(model: ModelProfile) -> float:
            s = 0.0
            if prefer_fast:
                # Higher tokens/sec is better
                s += model.tokens_per_second * 10
                # Lower latency is better
                s -= model.latency_ms / 100
            else:
                # Prefer larger context
                s += model.context_length / 1000
            
            # Prefer less quantization for quality
            quant_scores = {
                QuantizationLevel.FULL: 1.0,
                QuantizationLevel.FP16: 0.9,
                QuantizationLevel.INT8: 0.7,
                QuantizationLevel.GGML_Q8: 0.65,
                QuantizationLevel.GGML_Q5: 0.5,
                QuantizationLevel.INT4: 0.4,
                QuantizationLevel.GGML_Q4: 0.35,
            }
            s += quant_scores.get(model.quantization, 0.5) * 5
            
            return s
        
        candidates.sort(key=score, reverse=True)
        return candidates[0]
    
    def load(self, model_id: str) -> Any:
        """
        Load a model for inference.
        
        Args:
            model_id: Model to load
        
        Returns:
            Loaded model object
        
        Raises:
            ModelNotAvailableError: Model not in registry
            InsufficientResourcesError: Device cannot run model
        """
        with self._lock:
            if model_id in self._loaded_models:
                return self._loaded_models[model_id]
            
            profile = self._models.get(model_id)
            if not profile:
                raise ModelNotAvailableError(
                    message=f"Model not found: {model_id}",
                    error_code="MODEL_NOT_FOUND",
                    module="edge.local_model"
                )
            
            if not self.device.can_run(profile):
                raise InsufficientResourcesError(
                    message=f"Device cannot run model: {model_id}",
                    error_code="INSUFFICIENT_RESOURCES",
                    module="edge.local_model",
                    context={
                        "required_ram_gb": profile.required_ram_gb,
                        "available_ram_gb": self.device.available_ram_gb,
                    }
                )
            
            # Load the model (placeholder - actual loading depends on format)
            loaded = self._load_model_impl(profile)
            self._loaded_models[model_id] = loaded
            
            profile.last_used = datetime.utcnow()
            self._save_registry()
            
            logger.info(f"[OK] Loaded model: {model_id}")
            return loaded
    
    def _load_model_impl(self, profile: ModelProfile) -> Any:
        """
        Implementation of model loading.
        
        Override this for specific model formats (GGML, ONNX, etc.)
        """
        # Placeholder - return profile for now
        # Real implementation would load llama.cpp, ONNX Runtime, etc.
        logger.debug(f"[INFO] Loading model from {profile.path}")
        return {
            "profile": profile,
            "loaded": True,
            "backend": "placeholder",
        }
    
    def unload(self, model_id: str) -> None:
        """Unload a model from memory."""
        with self._lock:
            if model_id in self._loaded_models:
                del self._loaded_models[model_id]
                logger.info(f"[OK] Unloaded model: {model_id}")
    
    def is_loaded(self, model_id: str) -> bool:
        """Check if model is currently loaded."""
        return model_id in self._loaded_models
    
    def get_storage_usage(self) -> Dict[str, float]:
        """Get storage usage statistics."""
        total = sum(m.size_gb for m in self._models.values())
        return {
            "used_gb": total,
            "quota_gb": self.config.max_storage_gb,
            "available_gb": self.config.max_storage_gb - total,
            "model_count": len(self._models),
        }
    
    def cleanup_unused(self, max_age_days: int = 30) -> List[str]:
        """
        Remove models not used recently.
        
        Args:
            max_age_days: Remove models unused for this many days
        
        Returns:
            List of removed model IDs
        """
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(days=max_age_days)
        removed = []
        
        with self._lock:
            for model_id, profile in list(self._models.items()):
                if profile.last_used and profile.last_used < cutoff:
                    # Delete model files
                    if profile.path and Path(profile.path).exists():
                        try:
                            Path(profile.path).unlink()
                        except Exception as e:
                            logger.error(f"[ERROR] Failed to delete {profile.path}: {e}")
                    
                    self.unregister(model_id)
                    removed.append(model_id)
        
        if removed:
            logger.info(f"[OK] Cleaned up {len(removed)} unused models")
        
        return removed
