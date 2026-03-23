# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - State Persistence Engine
# ═══════════════════════════════════════════════════════════════════════════════
# Cross-session persistence and replayable cognition.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import gzip
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Protocol, Set

from ...core import BaseModule, Result, Ok, Err, CoreException
from .session_state import SessionState, SessionConfig


# ═══════════════════════════════════════════════════════════════════════════════
# BACKENDS
# ═══════════════════════════════════════════════════════════════════════════════

class PersistenceBackend(Protocol):
    """Protocol for persistence backends."""
    
    async def save(self, key: str, data: bytes) -> Result[bool, Exception]:
        """Save data."""
        ...
    
    async def load(self, key: str) -> Result[bytes, Exception]:
        """Load data."""
        ...
    
    async def delete(self, key: str) -> Result[bool, Exception]:
        """Delete data."""
        ...
    
    async def list_keys(self, prefix: str = "") -> List[str]:
        """List all keys."""
        ...


class FileBackend:
    """File-based persistence backend."""
    
    def __init__(self, base_path: Path):
        self._base_path = base_path
        self._base_path.mkdir(parents=True, exist_ok=True)
    
    def _key_to_path(self, key: str) -> Path:
        """Convert key to file path."""
        safe_key = key.replace("/", "_").replace("\\", "_")
        return self._base_path / f"{safe_key}.dat"
    
    async def save(self, key: str, data: bytes) -> Result[bool, Exception]:
        try:
            path = self._key_to_path(key)
            path.write_bytes(data)
            return Ok(True)
        except Exception as e:
            return Err(e)
    
    async def load(self, key: str) -> Result[bytes, Exception]:
        try:
            path = self._key_to_path(key)
            if not path.exists():
                return Err(FileNotFoundError(f"Key not found: {key}"))
            return Ok(path.read_bytes())
        except Exception as e:
            return Err(e)
    
    async def delete(self, key: str) -> Result[bool, Exception]:
        try:
            path = self._key_to_path(key)
            if path.exists():
                path.unlink()
            return Ok(True)
        except Exception as e:
            return Err(e)
    
    async def list_keys(self, prefix: str = "") -> List[str]:
        keys = []
        for path in self._base_path.glob("*.dat"):
            key = path.stem
            if not prefix or key.startswith(prefix):
                keys.append(key)
        return keys


class MemoryBackend:
    """In-memory persistence backend for testing."""
    
    def __init__(self):
        self._data: Dict[str, bytes] = {}
    
    async def save(self, key: str, data: bytes) -> Result[bool, Exception]:
        self._data[key] = data
        return Ok(True)
    
    async def load(self, key: str) -> Result[bytes, Exception]:
        if key not in self._data:
            return Err(KeyError(f"Key not found: {key}"))
        return Ok(self._data[key])
    
    async def delete(self, key: str) -> Result[bool, Exception]:
        self._data.pop(key, None)
        return Ok(True)
    
    async def list_keys(self, prefix: str = "") -> List[str]:
        return [k for k in self._data if not prefix or k.startswith(prefix)]


# ═══════════════════════════════════════════════════════════════════════════════
# PERSISTENCE ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class StatePersistenceEngine(BaseModule):
    """
    Manages cross-session state persistence.
    
    Features:
    - Session state persistence
    - Automatic saving
    - Compression
    - Session recovery
    - Garbage collection
    
    Example:
        engine = StatePersistenceEngine(
            backend=FileBackend(Path("sessions")),
            config=SessionConfig(auto_persist=True),
        )
        
        async with engine.lifecycle():
            # Create or restore session
            session = await engine.get_or_create("user-123")
            
            # Use session
            session.add_message("user", "Hello!")
            session.set_memory("context", {"topic": "greetings"})
            
            # Persist
            await engine.persist(session)
    """
    
    MODULE_NAME: ClassVar[str] = "StatePersistenceEngine"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"persistence", "sessions", "recovery"}
    
    def __init__(
        self,
        backend: Optional[PersistenceBackend] = None,
        config: Optional[SessionConfig] = None,
        **kwargs,
    ):
        """
        Initialize the persistence engine.
        
        Args:
            backend: Persistence backend (default: file-based)
            config: Session configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._backend = backend or FileBackend(Path("sessions"))
        self._config = config or SessionConfig()
        
        self._active_sessions: Dict[str, SessionState] = {}
        self._persist_task: Optional[asyncio.Task] = None
    
    async def _on_initialize(self) -> None:
        """Initialize and start auto-persist task."""
        if self._config.auto_persist:
            self._persist_task = asyncio.create_task(self._auto_persist_loop())
    
    async def _on_shutdown(self) -> None:
        """Shutdown and persist all sessions."""
        # Cancel auto-persist
        if self._persist_task:
            self._persist_task.cancel()
            try:
                await self._persist_task
            except asyncio.CancelledError:
                pass
        
        # Persist all active sessions
        for session in self._active_sessions.values():
            await self.persist(session)
    
    async def _auto_persist_loop(self) -> None:
        """Background loop for auto-persistence."""
        while True:
            try:
                await asyncio.sleep(self._config.persist_interval.total_seconds())
                await self.persist_all()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self._logger.error(f"Auto-persist error: {e}")
    
    async def get_or_create(
        self,
        session_id: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> SessionState:
        """
        Get existing session or create new one.
        
        Args:
            session_id: Session identifier
            metadata: Metadata for new session
            
        Returns:
            Session state
        """
        # Check active sessions
        if session_id in self._active_sessions:
            return self._active_sessions[session_id]
        
        # Try to restore from persistence
        result = await self.restore(session_id)
        if result.is_ok():
            session = result.value
            self._active_sessions[session_id] = session
            return session
        
        # Create new session
        session = SessionState.create(
            session_id=session_id,
            metadata=metadata,
        )
        self._active_sessions[session_id] = session
        
        return session
    
    async def persist(self, session: SessionState) -> Result[bool, Exception]:
        """
        Persist a session to storage.
        
        Args:
            session: Session to persist
            
        Returns:
            Result indicating success
        """
        try:
            session.update()
            
            # Serialize
            data = json.dumps(session.to_dict(), default=str).encode()
            
            # Compress if enabled
            if self._config.compress:
                data = gzip.compress(data)
            
            # Save
            result = await self._backend.save(session.session_id, data)
            
            if result.is_err():
                return Err(result.error)
            
            self._logger.debug(f"Persisted session: {session.session_id}")
            return Ok(True)
            
        except Exception as e:
            return Err(e)
    
    async def restore(self, session_id: str) -> Result[SessionState, Exception]:
        """
        Restore a session from storage.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Result containing session state
        """
        try:
            # Load
            result = await self._backend.load(session_id)
            if result.is_err():
                return Err(result.error)
            
            data = result.value
            
            # Decompress if needed
            if self._config.compress:
                try:
                    data = gzip.decompress(data)
                except:
                    pass  # May not be compressed
            
            # Deserialize
            d = json.loads(data.decode())
            session = SessionState.from_dict(d)
            
            # Check expiry
            if session.is_expired(self._config.session_ttl):
                return Err(CoreException(f"Session expired: {session_id}"))
            
            self._logger.debug(f"Restored session: {session_id}")
            return Ok(session)
            
        except Exception as e:
            return Err(e)
    
    async def delete(self, session_id: str) -> Result[bool, Exception]:
        """Delete a session."""
        # Remove from active
        self._active_sessions.pop(session_id, None)
        
        # Delete from storage
        return await self._backend.delete(session_id)
    
    async def persist_all(self) -> int:
        """Persist all active sessions."""
        count = 0
        for session in self._active_sessions.values():
            result = await self.persist(session)
            if result.is_ok():
                count += 1
        return count
    
    async def list_sessions(self) -> List[str]:
        """List all persisted session IDs."""
        return await self._backend.list_keys()
    
    async def cleanup_expired(self) -> int:
        """Remove expired sessions."""
        count = 0
        session_ids = await self.list_sessions()
        
        for session_id in session_ids:
            result = await self.restore(session_id)
            if result.is_err():
                # Session expired or corrupt - delete
                await self.delete(session_id)
                count += 1
        
        return count
    
    def get_active(self, session_id: str) -> Optional[SessionState]:
        """Get an active session."""
        return self._active_sessions.get(session_id)
    
    @property
    def active_session_count(self) -> int:
        """Get count of active sessions."""
        return len(self._active_sessions)
