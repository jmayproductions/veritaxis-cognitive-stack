# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Deterministic Pipeline
# ═══════════════════════════════════════════════════════════════════════════════
# Pipeline wrapper that guarantees deterministic, replayable execution.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import BaseModule, BasePipeline, Result, Ok, Err, CoreException
from .recorder import ExecutionRecorder, EventType
from .replayer import ExecutionReplayer, ReplayMode
from .snapshot import StateSnapshot, SnapshotStore
from .hashing import ExecutionHash
from .signature import RunSignature, SignatureVerifier


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class DeterministicConfig:
    """Configuration for deterministic execution."""
    # Recording
    enable_recording: bool = True
    record_llm_calls: bool = True
    record_tool_calls: bool = True
    record_state_changes: bool = True
    
    # Snapshots
    enable_snapshots: bool = True
    snapshot_interval: int = 10  # Events between snapshots
    snapshot_path: Optional[Path] = None
    
    # Hashing
    enable_hashing: bool = True
    
    # Signing
    enable_signing: bool = False
    signing_key: Optional[str] = None
    
    # Replay
    replay_on_failure: bool = False
    max_replay_attempts: int = 3


@dataclass
class DeterministicResult:
    """Result from deterministic execution."""
    result: Any
    run_id: str
    execution_hash: Optional[str] = None
    signature: Optional[RunSignature] = None
    snapshot_count: int = 0
    event_count: int = 0
    duration_ms: float = 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# DETERMINISTIC PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════

class DeterministicPipeline(BaseModule):
    """
    Wraps pipelines with deterministic execution guarantees.
    
    Features:
    - Automatic recording
    - Periodic snapshots
    - Hash chain verification
    - Run signing
    - Failure replay
    
    Example:
        # Wrap an existing pipeline
        det_pipeline = DeterministicPipeline(
            pipeline=my_pipeline,
            config=DeterministicConfig(
                enable_signing=True,
                signing_key="secret",
            ),
        )
        
        async with det_pipeline.lifecycle():
            result = await det_pipeline.execute(input_data)
            
            print(f"Run ID: {result.run_id}")
            print(f"Hash: {result.execution_hash}")
            print(f"Signature: {result.signature.to_compact()}")
    """
    
    MODULE_NAME: ClassVar[str] = "DeterministicPipeline"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {
        "deterministic",
        "replay",
        "verification",
    }
    
    def __init__(
        self,
        pipeline: BasePipeline,
        config: Optional[DeterministicConfig] = None,
        **kwargs,
    ):
        """
        Initialize deterministic pipeline.
        
        Args:
            pipeline: The pipeline to wrap
            config: Deterministic execution config
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._pipeline = pipeline
        self._config = config or DeterministicConfig()
        
        # Components
        self._recorder: Optional[ExecutionRecorder] = None
        self._snapshot_store: Optional[SnapshotStore] = None
        self._hasher: Optional[ExecutionHash] = None
        self._signer: Optional[SignatureVerifier] = None
        
        self._event_count = 0
    
    async def _on_initialize(self) -> None:
        """Initialize components."""
        if self._config.enable_recording:
            self._recorder = ExecutionRecorder()
            await self._recorder.initialize()
        
        if self._config.enable_snapshots:
            self._snapshot_store = SnapshotStore(
                base_path=self._config.snapshot_path or Path("snapshots"),
            )
            await self._snapshot_store.initialize()
        
        if self._config.enable_hashing:
            self._hasher = ExecutionHash()
        
        if self._config.enable_signing and self._config.signing_key:
            self._signer = SignatureVerifier(
                secret_key=self._config.signing_key,
            )
            await self._signer.initialize()
        
        # Initialize wrapped pipeline
        await self._pipeline.initialize()
    
    async def _on_shutdown(self) -> None:
        """Shutdown components."""
        await self._pipeline.shutdown()
        
        if self._recorder:
            await self._recorder.shutdown()
        if self._snapshot_store:
            await self._snapshot_store.shutdown()
        if self._signer:
            await self._signer.shutdown()
    
    async def execute(
        self,
        input_data: Any,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> DeterministicResult:
        """
        Execute the pipeline with deterministic guarantees.
        
        Args:
            input_data: Input to the pipeline
            metadata: Optional execution metadata
            
        Returns:
            Deterministic result with verification data
        """
        import time
        start_time = time.time()
        
        # Start recording
        run_id = ""
        if self._recorder:
            run_id = self._recorder.start_run(metadata=metadata)
            self._recorder.record(EventType.INPUT_RECEIVED, {
                "input": self._serialize(input_data),
            })
        
        # Reset hasher
        if self._hasher:
            self._hasher = ExecutionHash()
            self._hasher.add_event({"type": "input", "data": self._serialize(input_data)})
        
        self._event_count = 0
        snapshot_count = 0
        
        try:
            # Execute pipeline
            result = await self._pipeline.run(input_data)
            
            # Record output
            if self._recorder:
                self._recorder.record(EventType.OUTPUT_PRODUCED, {
                    "output": self._serialize(result),
                })
            
            if self._hasher:
                self._hasher.add_event({
                    "type": "output",
                    "data": self._serialize(result),
                })
            
        except Exception as e:
            # Record error
            if self._recorder:
                self._recorder.record(EventType.ERROR, {"error": str(e)})
            
            # Attempt replay on failure
            if self._config.replay_on_failure and self._recorder:
                replay_result = await self._attempt_replay()
                if replay_result is not None:
                    result = replay_result
                else:
                    raise
            else:
                raise
        
        # End recording
        if self._recorder:
            trace = self._recorder.end_run()
            self._event_count = len(trace.events) if trace else 0
        
        # Final snapshot
        if self._snapshot_store:
            snapshot = StateSnapshot.create(
                run_id=run_id,
                custom_state={"result": self._serialize(result)},
            )
            await self._snapshot_store.save(snapshot)
            snapshot_count = self._snapshot_store.snapshot_count
        
        # Sign the run
        signature = None
        if self._signer and self._recorder:
            trace = self._recorder.get_trace()
            if trace:
                signature = self._signer.sign(
                    run_id=run_id,
                    content=trace.to_dict(),
                    input_data={"input": self._serialize(input_data)},
                    output_data={"output": self._serialize(result)},
                )
        
        duration_ms = (time.time() - start_time) * 1000
        
        return DeterministicResult(
            result=result,
            run_id=run_id,
            execution_hash=self._hasher.final_hash if self._hasher else None,
            signature=signature,
            snapshot_count=snapshot_count,
            event_count=self._event_count,
            duration_ms=duration_ms,
        )
    
    async def _attempt_replay(self) -> Optional[Any]:
        """Attempt to replay execution on failure."""
        if not self._recorder:
            return None
        
        trace = self._recorder.get_trace()
        if not trace:
            return None
        
        replayer = ExecutionReplayer()
        await replayer.initialize()
        
        try:
            replayer.load_trace(trace)
            
            for attempt in range(self._config.max_replay_attempts):
                result = await replayer.replay(
                    mode=ReplayMode.FULL,
                    mock_llm=True,
                    mock_tools=True,
                )
                
                if result.success:
                    # Return the last output
                    output_events = replayer.get_events_by_type(EventType.OUTPUT_PRODUCED)
                    if output_events:
                        return output_events[-1].data.get("output")
            
            return None
            
        finally:
            await replayer.shutdown()
    
    def _serialize(self, data: Any) -> Any:
        """Serialize data for recording."""
        if isinstance(data, (str, int, float, bool, type(None))):
            return data
        elif isinstance(data, (list, tuple)):
            return [self._serialize(item) for item in data]
        elif isinstance(data, dict):
            return {k: self._serialize(v) for k, v in data.items()}
        else:
            return str(data)
    
    async def replay(
        self,
        run_id: str,
        trace_path: Optional[Path] = None,
    ) -> DeterministicResult:
        """
        Replay a previous execution.
        
        Args:
            run_id: Run ID to replay
            trace_path: Optional path to trace file
            
        Returns:
            Replay result
        """
        replayer = ExecutionReplayer()
        await replayer.initialize()
        
        try:
            if trace_path:
                replayer.load(trace_path)
            
            result = await replayer.replay(
                mode=ReplayMode.FULL,
                mock_llm=True,
                mock_tools=True,
            )
            
            return DeterministicResult(
                result=None,  # Would need to extract from replay
                run_id=f"replay-{run_id}",
                event_count=result.events_replayed,
                duration_ms=result.duration_ms,
            )
            
        finally:
            await replayer.shutdown()
    
    def verify_run(
        self,
        signature: RunSignature,
        trace: Dict[str, Any],
    ) -> Result[bool, str]:
        """Verify a signed run."""
        if not self._signer:
            return Err("Signing not enabled")
        
        return self._signer.verify(signature, trace)
