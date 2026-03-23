"""
System Telemetry Standard (STS-001)
Event Emitter

Handles event emission, collection, batching, and backend integration.
"""

from typing import Any, Callable, Dict, List, Optional, Protocol
from datetime import datetime
from abc import ABC, abstractmethod
import json
import asyncio
from pathlib import Path


class EventBackend(Protocol):
    """Protocol for event backend implementations."""
    
    def emit(self, event: Dict[str, Any]) -> None:
        """Emit single event."""
        ...
    
    def emit_batch(self, events: List[Dict[str, Any]]) -> None:
        """Emit batch of events."""
        ...


class ConsoleBackend:
    """Console output backend for development."""
    
    def __init__(self, pretty: bool = True):
        """
        Initialize console backend.
        
        Args:
            pretty: If True, pretty-print JSON
        """
        self.pretty = pretty
    
    def emit(self, event: Dict[str, Any]) -> None:
        """Print event to console."""
        if self.pretty:
            print(json.dumps(event, indent=2))
        else:
            print(json.dumps(event))
    
    def emit_batch(self, events: List[Dict[str, Any]]) -> None:
        """Print batch of events."""
        for event in events:
            self.emit(event)


class FileBackend:
    """File-based backend for logging."""
    
    def __init__(
        self,
        file_path: str,
        append: bool = True,
        pretty: bool = False,
    ):
        """
        Initialize file backend.
        
        Args:
            file_path: Path to log file
            append: If True, append to existing file
            pretty: If True, pretty-print JSON
        """
        self.file_path = Path(file_path)
        self.append = append
        self.pretty = pretty
        
        # Create parent directories if needed
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Clear file if not appending
        if not append:
            self.file_path.write_text("")
    
    def emit(self, event: Dict[str, Any]) -> None:
        """Write event to file."""
        mode = "a" if self.append else "w"
        with open(self.file_path, mode) as f:
            if self.pretty:
                json.dump(event, f, indent=2)
                f.write("\n")
            else:
                json.dump(event, f)
                f.write("\n")
    
    def emit_batch(self, events: List[Dict[str, Any]]) -> None:
        """Write batch of events."""
        for event in events:
            self.emit(event)


class CallbackBackend:
    """Custom callback backend."""
    
    def __init__(self, callback: Callable[[Dict[str, Any]], None]):
        """
        Initialize callback backend.
        
        Args:
            callback: Function to call for each event
        """
        self.callback = callback
    
    def emit(self, event: Dict[str, Any]) -> None:
        """Call callback with event."""
        self.callback(event)
    
    def emit_batch(self, events: List[Dict[str, Any]]) -> None:
        """Call callback for each event in batch."""
        for event in events:
            self.callback(event)


class HTTPBackend:
    """HTTP endpoint backend (requires requests library)."""
    
    def __init__(
        self,
        endpoint: str,
        headers: Optional[Dict[str, str]] = None,
        batch_endpoint: Optional[str] = None,
    ):
        """
        Initialize HTTP backend.
        
        Args:
            endpoint: HTTP endpoint for single events
            headers: Optional HTTP headers
            batch_endpoint: Optional endpoint for batch events
        """
        try:
            import requests
            self.requests = requests
        except ImportError:
            raise ImportError(
                "requests library required for HTTP backend. "
                "Install with: pip install requests"
            )
        
        self.endpoint = endpoint
        self.headers = headers or {}
        self.batch_endpoint = batch_endpoint
    
    def emit(self, event: Dict[str, Any]) -> None:
        """POST event to HTTP endpoint."""
        response = self.requests.post(
            self.endpoint,
            json=event,
            headers=self.headers,
        )
        response.raise_for_status()
    
    def emit_batch(self, events: List[Dict[str, Any]]) -> None:
        """POST batch of events."""
        if self.batch_endpoint:
            response = self.requests.post(
                self.batch_endpoint,
                json={"events": events},
                headers=self.headers,
            )
            response.raise_for_status()
        else:
            # Fall back to individual posts
            for event in events:
                self.emit(event)


class EventEmitter:
    """
    Event emitter with backend support.
    
    Handles event emission to configured backends with optional batching.
    """
    
    def __init__(
        self,
        backends: Optional[List[EventBackend]] = None,
        auto_validate: bool = True,
    ):
        """
        Initialize event emitter.
        
        Args:
            backends: List of backends to emit to
            auto_validate: If True, validate events before emission
        """
        self.backends = backends or [ConsoleBackend()]
        self.auto_validate = auto_validate
        
        if auto_validate:
            from .validator import STSValidator
            self.validator = STSValidator()
        else:
            self.validator = None
    
    def emit(self, event: Any) -> None:
        """
        Emit single event.
        
        Args:
            event: TelemetryEvent instance or dict
        """
        # Convert to dict if needed
        if hasattr(event, 'to_dict'):
            event_dict = event.to_dict()
        else:
            event_dict = event
        
        # Validate if enabled
        if self.validator:
            result = self.validator.validate_event(event_dict)
            if not result.is_valid:
                raise ValueError(
                    f"Event validation failed: {result.error_count} errors\n" +
                    "\n".join(str(e) for e in result.errors)
                )
        
        # Emit to all backends
        for backend in self.backends:
            try:
                backend.emit(event_dict)
            except Exception as e:
                # Log error but continue to other backends
                print(f"Error emitting to backend {backend.__class__.__name__}: {e}")
    
    def emit_batch(self, events: List[Any]) -> None:
        """
        Emit batch of events.
        
        Args:
            events: List of TelemetryEvent instances or dicts
        """
        # Convert to dicts
        event_dicts = []
        for event in events:
            if hasattr(event, 'to_dict'):
                event_dicts.append(event.to_dict())
            else:
                event_dicts.append(event)
        
        # Validate all if enabled
        if self.validator:
            for i, event_dict in enumerate(event_dicts):
                result = self.validator.validate_event(event_dict)
                if not result.is_valid:
                    raise ValueError(
                        f"Event {i} validation failed: {result.error_count} errors\n" +
                        "\n".join(str(e) for e in result.errors)
                    )
        
        # Emit to all backends
        for backend in self.backends:
            try:
                backend.emit_batch(event_dicts)
            except Exception as e:
                print(f"Error emitting batch to backend {backend.__class__.__name__}: {e}")


class AsyncEventEmitter:
    """
    Async event emitter for non-blocking emission.
    """
    
    def __init__(
        self,
        backends: Optional[List[EventBackend]] = None,
        auto_validate: bool = True,
    ):
        """
        Initialize async event emitter.
        
        Args:
            backends: List of backends to emit to
            auto_validate: If True, validate events before emission
        """
        self.backends = backends or [ConsoleBackend()]
        self.auto_validate = auto_validate
        
        if auto_validate:
            from .validator import STSValidator
            self.validator = STSValidator()
        else:
            self.validator = None
    
    async def emit(self, event: Any) -> None:
        """
        Emit single event asynchronously.
        
        Args:
            event: TelemetryEvent instance or dict
        """
        # Convert to dict if needed
        if hasattr(event, 'to_dict'):
            event_dict = event.to_dict()
        else:
            event_dict = event
        
        # Validate if enabled
        if self.validator:
            result = self.validator.validate_event(event_dict)
            if not result.is_valid:
                raise ValueError(
                    f"Event validation failed: {result.error_count} errors"
                )
        
        # Emit to all backends in parallel
        tasks = []
        for backend in self.backends:
            task = asyncio.create_task(
                self._emit_to_backend(backend, event_dict)
            )
            tasks.append(task)
        
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _emit_to_backend(
        self,
        backend: EventBackend,
        event: Dict[str, Any],
    ) -> None:
        """Emit to single backend (may block)."""
        try:
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, backend.emit, event)
        except Exception as e:
            print(f"Error emitting to backend {backend.__class__.__name__}: {e}")


class BatchCollector:
    """
    Collects events and emits in batches.
    
    Useful for reducing overhead when emitting many events.
    """
    
    def __init__(
        self,
        emitter: EventEmitter,
        batch_size: int = 100,
        flush_interval_seconds: Optional[float] = None,
    ):
        """
        Initialize batch collector.
        
        Args:
            emitter: EventEmitter to use for emission
            batch_size: Maximum events per batch
            flush_interval_seconds: Optional auto-flush interval
        """
        self.emitter = emitter
        self.batch_size = batch_size
        self.flush_interval = flush_interval_seconds
        self.buffer: List[Any] = []
        self.last_flush = datetime.now()
    
    def collect(self, event: Any) -> None:
        """
        Collect event for batching.
        
        Args:
            event: TelemetryEvent instance or dict
        """
        self.buffer.append(event)
        
        # Auto-flush if batch is full
        if len(self.buffer) >= self.batch_size:
            self.flush()
        
        # Auto-flush if interval elapsed
        elif self.flush_interval:
            elapsed = (datetime.now() - self.last_flush).total_seconds()
            if elapsed >= self.flush_interval:
                self.flush()
    
    def flush(self) -> None:
        """Flush buffered events."""
        if self.buffer:
            self.emitter.emit_batch(self.buffer)
            self.buffer.clear()
            self.last_flush = datetime.now()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - auto flush."""
        self.flush()


class MultiBackendEmitter:
    """
    Emitter with multiple backends and filtering.
    
    Routes events to different backends based on event type or other criteria.
    """
    
    def __init__(self):
        """Initialize multi-backend emitter."""
        self.routes: List[tuple[Callable[[Dict[str, Any]], bool], EventBackend]] = []
        self.default_backend: Optional[EventBackend] = None
    
    def add_route(
        self,
        filter_fn: Callable[[Dict[str, Any]], bool],
        backend: EventBackend,
    ) -> None:
        """
        Add routing rule.
        
        Args:
            filter_fn: Function that returns True if event matches
            backend: Backend to emit to for matching events
        """
        self.routes.append((filter_fn, backend))
    
    def set_default_backend(self, backend: EventBackend) -> None:
        """Set default backend for unmatched events."""
        self.default_backend = backend
    
    def emit(self, event: Dict[str, Any]) -> None:
        """Emit event to matching backend(s)."""
        matched = False
        
        for filter_fn, backend in self.routes:
            if filter_fn(event):
                backend.emit(event)
                matched = True
        
        # Use default if no match
        if not matched and self.default_backend:
            self.default_backend.emit(event)


# Convenience functions
def create_console_emitter(pretty: bool = True) -> EventEmitter:
    """Create emitter that prints to console."""
    return EventEmitter(backends=[ConsoleBackend(pretty=pretty)])


def create_file_emitter(file_path: str, pretty: bool = False) -> EventEmitter:
    """Create emitter that writes to file."""
    return EventEmitter(backends=[FileBackend(file_path, pretty=pretty)])


def create_http_emitter(
    endpoint: str,
    headers: Optional[Dict[str, str]] = None,
) -> EventEmitter:
    """Create emitter that POSTs to HTTP endpoint."""
    return EventEmitter(backends=[HTTPBackend(endpoint, headers)])


def create_multi_emitter(*backends: EventBackend) -> EventEmitter:
    """Create emitter with multiple backends."""
    return EventEmitter(backends=list(backends))


if __name__ == "__main__":
    from event_builder import EventBuilder, EventType, Latency, UserImpact, ImpactSeverity
    from decision_path import QuickPath
    
    # Create event
    decision_path = QuickPath.simple_classification(
        input_data="user query",
        classification="data_retrieval",
        confidence=0.92,
    )
    
    event = EventBuilder(EventType.API_REQUEST) \
        .with_confidence(0.92) \
        .with_decision_path(decision_path.to_dict()) \
        .with_latency(Latency(total_ms=125.5)) \
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
        .build()
    
    # Console emitter
    print("=== Console Emitter ===")
    console_emitter = create_console_emitter()
    console_emitter.emit(event)
    
    # File emitter
    print("\n=== File Emitter ===")
    file_emitter = create_file_emitter("telemetry.log")
    file_emitter.emit(event)
    print("Event written to telemetry.log")
    
    # Batch collector
    print("\n=== Batch Collector ===")
    with BatchCollector(console_emitter, batch_size=2) as collector:
        collector.collect(event)
        collector.collect(event)  # This will trigger auto-flush
    
    # Multi-backend
    print("\n=== Multi-Backend ===")
    multi_emitter = create_multi_emitter(
        ConsoleBackend(pretty=True),
        FileBackend("telemetry-multi.log"),
    )
    multi_emitter.emit(event)
    print("Event emitted to multiple backends")
