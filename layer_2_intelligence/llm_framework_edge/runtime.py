"""
Edge Runtime
=============

Core runtime for edge AI inference with offline capabilities.
Orchestrates local models, RAG, sync, and degraded mode operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import asyncio
import logging
import threading
import sys
from pathlib import Path

# Import from parent
_parent_path = Path(__file__).parent.parent
if str(_parent_path) not in sys.path:
    sys.path.insert(0, str(_parent_path))

from runtime.runtime_context import RuntimeContext, ExecutionMode

from edge.exceptions import (
    EdgeRuntimeError,
    OfflineModeError,
    ModelNotAvailableError,
    InsufficientResourcesError,
)
from edge.connectivity import ConnectivityMonitor, ConnectivityState, ConnectivityConfig
from edge.local_model import (
    LocalModelManager,
    ModelProfile,
    DeviceProfile,
    ModelCapability,
    ModelManagerConfig,
)
from edge.offline_rag import OfflineRAGStore, OfflineRAGConfig
from edge.sync_manager import SyncManager, SyncConfig, SyncState
from edge.operation_queue import OperationQueue, QueueConfig
from edge.conflict_resolver import ConflictResolver, ConflictStrategy

logger = logging.getLogger(__name__)


class EdgeMode(Enum):
    """Edge runtime operating modes."""
    
    FULL = "full"                  # Full online capability
    OFFLINE = "offline"            # Completely offline
    DEGRADED = "degraded"          # Partial functionality
    SYNC_PENDING = "sync_pending"  # Online but sync in progress
    LOW_POWER = "low_power"        # Battery saver mode


class CapabilityStatus(Enum):
    """Status of a capability."""
    AVAILABLE = "available"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass
class EdgeRuntimeConfig:
    """Configuration for EdgeRuntime."""
    
    # Device
    device_id: str = ""
    device_profile: Optional[DeviceProfile] = None
    
    # Storage paths
    data_dir: str = ".edge_data"
    models_dir: str = ".edge_models"
    
    # Models
    model_config: Optional[ModelManagerConfig] = None
    
    # RAG
    rag_config: Optional[OfflineRAGConfig] = None
    
    # Sync
    sync_config: Optional[SyncConfig] = None
    queue_config: Optional[QueueConfig] = None
    
    # Connectivity
    connectivity_config: Optional[ConnectivityConfig] = None
    
    # Behavior
    auto_start_sync: bool = True
    auto_load_models: bool = True
    preload_models: List[str] = field(default_factory=list)
    
    # Degraded mode
    enable_degraded_mode: bool = True
    degraded_confidence_factor: float = 0.7  # Reduce confidence in offline
    
    # Power management
    enable_power_management: bool = True
    low_battery_threshold: float = 20.0


@dataclass
class InferenceRequest:
    """Request for edge inference."""
    
    prompt: str
    capability: ModelCapability = ModelCapability.CHAT
    
    # Options
    max_tokens: int = 512
    temperature: float = 0.7
    
    # RAG
    use_rag: bool = False
    rag_query: Optional[str] = None
    rag_top_k: int = 3
    
    # Context
    context: Optional[RuntimeContext] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InferenceResponse:
    """Response from edge inference."""
    
    # Output
    text: str = ""
    
    # Confidence
    confidence: float = 0.0
    confidence_factors: Dict[str, float] = field(default_factory=dict)
    
    # RAG
    rag_sources: List[Dict[str, Any]] = field(default_factory=list)
    
    # Metadata
    model_id: str = ""
    mode: EdgeMode = EdgeMode.FULL
    latency_ms: float = 0.0
    tokens_generated: int = 0
    
    # Sync status
    needs_sync: bool = False
    synced: bool = True


class EdgeRuntime:
    """
    Edge AI Runtime with offline capabilities.
    
    Provides:
    - Local model inference
    - Offline RAG search
    - Deferred sync to cloud
    - Degraded mode operation
    - Connectivity-aware behavior
    - Power management
    
    Example:
        # Initialize runtime
        runtime = EdgeRuntime(
            config=EdgeRuntimeConfig(
                device_profile=DeviceProfile(available_ram_gb=4.0),
                auto_start_sync=True,
            )
        )
        
        # Start the runtime
        runtime.start()
        
        # Check capabilities
        status = runtime.get_capability_status(ModelCapability.CHAT)
        
        # Run inference
        response = await runtime.infer(InferenceRequest(
            prompt="What is machine learning?",
            capability=ModelCapability.CHAT,
            use_rag=True,
        ))
        
        print(response.text)
        print(f"Confidence: {response.confidence}")
        print(f"Mode: {response.mode.value}")
    """
    
    def __init__(self, config: Optional[EdgeRuntimeConfig] = None):
        self.config = config or EdgeRuntimeConfig()
        
        # Mode
        self.mode = EdgeMode.OFFLINE  # Start offline, detect connectivity
        
        # Initialize device profile
        self.device = self.config.device_profile or DeviceProfile()
        
        # Initialize components
        self._init_components()
        
        # State
        self._running = False
        self._lock = threading.RLock()
        
        logger.info("[OK] EdgeRuntime initialized")
    
    def _init_components(self) -> None:
        """Initialize runtime components."""
        
        # Conflict resolver (shared)
        self.conflict_resolver = ConflictResolver(
            default_strategy=ConflictStrategy.LATEST_WINS
        )
        
        # Operation queue
        queue_config = self.config.queue_config or QueueConfig(
            storage_path=f"{self.config.data_dir}/sync_queue.db"
        )
        self.operation_queue = OperationQueue(config=queue_config)
        
        # Connectivity monitor
        conn_config = self.config.connectivity_config or ConnectivityConfig()
        self.connectivity = ConnectivityMonitor(config=conn_config)
        self.connectivity.on_state_change(self._on_connectivity_change)
        
        # Model manager
        model_config = self.config.model_config or ModelManagerConfig(
            models_dir=self.config.models_dir
        )
        self.model_manager = LocalModelManager(
            config=model_config,
            device=self.device,
        )
        
        # Offline RAG
        rag_config = self.config.rag_config or OfflineRAGConfig(
            db_path=f"{self.config.data_dir}/rag.db",
            embeddings_path=f"{self.config.data_dir}/embeddings",
        )
        self.rag_store = OfflineRAGStore(
            config=rag_config,
            operation_queue=self.operation_queue,
            conflict_resolver=self.conflict_resolver,
        )
        
        # Sync manager
        sync_config = self.config.sync_config or SyncConfig()
        self.sync_manager = SyncManager(
            operation_queue=self.operation_queue,
            connectivity=self.connectivity,
            conflict_resolver=self.conflict_resolver,
            config=sync_config,
        )
    
    def _on_connectivity_change(
        self,
        old_state: ConnectivityState,
        new_state: ConnectivityState
    ) -> None:
        """Handle connectivity state changes."""
        logger.info(f"[INFO] Connectivity changed: {old_state.value} -> {new_state.value}")
        
        if new_state == ConnectivityState.ONLINE:
            if self.operation_queue.size > 0:
                self.mode = EdgeMode.SYNC_PENDING
            else:
                self.mode = EdgeMode.FULL
        elif new_state == ConnectivityState.OFFLINE:
            self.mode = EdgeMode.OFFLINE
        elif new_state == ConnectivityState.METERED:
            self.mode = EdgeMode.DEGRADED
        elif new_state == ConnectivityState.LIMITED:
            self.mode = EdgeMode.DEGRADED
    
    def start(self) -> None:
        """Start the edge runtime."""
        with self._lock:
            if self._running:
                logger.warning("[WARN] Runtime already running")
                return
            
            self._running = True
        
        # Start connectivity monitoring
        self.connectivity.start()
        
        # Initial connectivity check
        self.connectivity.check_connectivity()
        
        # Preload models
        if self.config.auto_load_models:
            for model_id in self.config.preload_models:
                try:
                    self.model_manager.load(model_id)
                except Exception as e:
                    logger.error(f"[ERROR] Failed to preload {model_id}: {e}")
        
        # Start sync
        if self.config.auto_start_sync:
            self.sync_manager.start()
        
        logger.info("[OK] EdgeRuntime started")
    
    def stop(self) -> None:
        """Stop the edge runtime."""
        with self._lock:
            if not self._running:
                return
            self._running = False
        
        # Stop components
        self.sync_manager.stop()
        self.connectivity.stop()
        
        # Close stores
        self.rag_store.close()
        self.operation_queue.close()
        
        logger.info("[OK] EdgeRuntime stopped")
    
    def get_capability_status(
        self,
        capability: ModelCapability
    ) -> CapabilityStatus:
        """
        Check if a capability is available.
        
        Args:
            capability: Capability to check
        
        Returns:
            CapabilityStatus
        """
        models = self.model_manager.list_models(
            capability=capability,
            only_runnable=True,
        )
        
        if not models:
            return CapabilityStatus.UNAVAILABLE
        
        if self.mode == EdgeMode.OFFLINE:
            # Available but with reduced confidence
            return CapabilityStatus.DEGRADED
        
        return CapabilityStatus.AVAILABLE
    
    async def infer(self, request: InferenceRequest) -> InferenceResponse:
        """
        Perform inference.
        
        Handles:
        - Model selection
        - RAG augmentation
        - Offline operation
        - Confidence adjustment
        
        Args:
            request: InferenceRequest
        
        Returns:
            InferenceResponse
        """
        import time
        start_time = time.perf_counter()
        
        # Check capability
        status = self.get_capability_status(request.capability)
        if status == CapabilityStatus.UNAVAILABLE:
            raise ModelNotAvailableError(
                message=f"No model available for {request.capability.value}",
                error_code="NO_MODEL",
                module="edge.runtime"
            )
        
        # Select model
        model = self.model_manager.select_model(
            capability=request.capability,
            prefer_fast=True,
        )
        
        if not model:
            raise ModelNotAvailableError(
                message=f"No suitable model for {request.capability.value}",
                error_code="NO_SUITABLE_MODEL",
                module="edge.runtime"
            )
        
        # Load model if needed
        if not self.model_manager.is_loaded(model.model_id):
            self.model_manager.load(model.model_id)
        
        # RAG augmentation
        rag_sources = []
        augmented_prompt = request.prompt
        
        if request.use_rag:
            rag_results = await self._augment_with_rag(
                query=request.rag_query or request.prompt,
                top_k=request.rag_top_k,
            )
            rag_sources = rag_results
            
            if rag_results:
                context_text = "\n\n".join([
                    f"[Source {i+1}]: {r['content'][:500]}"
                    for i, r in enumerate(rag_results)
                ])
                augmented_prompt = f"""Context:
{context_text}

Question: {request.prompt}

Answer based on the context above:"""
        
        # Run inference
        output = await self._run_inference(
            model=model,
            prompt=augmented_prompt,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )
        
        # Calculate confidence
        confidence, factors = self._calculate_confidence(
            model=model,
            rag_sources=rag_sources,
        )
        
        # Calculate latency
        latency_ms = (time.perf_counter() - start_time) * 1000
        
        return InferenceResponse(
            text=output["text"],
            confidence=confidence,
            confidence_factors=factors,
            rag_sources=rag_sources,
            model_id=model.model_id,
            mode=self.mode,
            latency_ms=latency_ms,
            tokens_generated=output.get("tokens", 0),
            needs_sync=self.operation_queue.size > 0,
            synced=self.mode == EdgeMode.FULL,
        )
    
    async def _augment_with_rag(
        self,
        query: str,
        top_k: int,
    ) -> List[Dict[str, Any]]:
        """Augment query with RAG results."""
        # Generate embedding (placeholder - real impl would use embedding model)
        import numpy as np
        query_embedding = np.random.randn(self.rag_store.config.embedding_dim).astype(np.float32)
        
        results = self.rag_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
        )
        
        return [
            {
                "content": doc.content,
                "source": doc.source,
                "score": score,
                "chunk_id": doc.chunk_id,
            }
            for doc, score in results
        ]
    
    async def _run_inference(
        self,
        model: ModelProfile,
        prompt: str,
        max_tokens: int,
        temperature: float,
    ) -> Dict[str, Any]:
        """
        Run model inference.
        
        Placeholder implementation - real version would use
        llama.cpp, ONNX Runtime, or other inference engine.
        """
        # Placeholder response
        return {
            "text": f"[Edge inference placeholder for model {model.model_id}]",
            "tokens": 10,
        }
    
    def _calculate_confidence(
        self,
        model: ModelProfile,
        rag_sources: List[Dict[str, Any]],
    ) -> tuple[float, Dict[str, float]]:
        """Calculate confidence for response."""
        factors = {}
        
        # Base confidence from model quality
        quant_confidence = {
            "full": 1.0,
            "fp16": 0.95,
            "int8": 0.85,
            "ggml_q8": 0.8,
            "ggml_q5": 0.7,
            "int4": 0.65,
            "ggml_q4": 0.6,
        }
        factors["model_quality"] = quant_confidence.get(model.quantization.value, 0.7)
        
        # RAG confidence
        if rag_sources:
            avg_score = sum(s["score"] for s in rag_sources) / len(rag_sources)
            factors["rag_relevance"] = avg_score
        else:
            factors["rag_relevance"] = 0.5
        
        # Offline factor
        if self.mode == EdgeMode.OFFLINE:
            factors["connectivity"] = self.config.degraded_confidence_factor
        elif self.mode == EdgeMode.DEGRADED:
            factors["connectivity"] = 0.85
        else:
            factors["connectivity"] = 1.0
        
        # Calculate overall
        overall = (
            factors["model_quality"] * 0.4 +
            factors["rag_relevance"] * 0.3 +
            factors["connectivity"] * 0.3
        )
        
        return overall, factors
    
    def get_status(self) -> Dict[str, Any]:
        """Get runtime status."""
        return {
            "mode": self.mode.value,
            "running": self._running,
            "device": {
                "platform": self.device.platform,
                "arch": self.device.arch,
                "ram_available_gb": self.device.available_ram_gb,
                "on_battery": self.device.on_battery,
            },
            "connectivity": self.connectivity.get_status(),
            "models": {
                "registered": len(self.model_manager._models),
                "loaded": len(self.model_manager._loaded_models),
                "storage": self.model_manager.get_storage_usage(),
            },
            "rag": self.rag_store.get_stats(),
            "sync": self.sync_manager.get_status(),
            "queue": self.operation_queue.get_stats(),
        }
    
    def get_capabilities(self) -> Dict[str, CapabilityStatus]:
        """Get status of all capabilities."""
        return {
            cap.value: self.get_capability_status(cap)
            for cap in ModelCapability
        }
