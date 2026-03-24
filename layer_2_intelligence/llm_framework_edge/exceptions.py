"""
Edge Runtime Exceptions
=======================

Exception hierarchy for edge runtime operations.
"""

from typing import Optional, Dict, Any
import sys
from pathlib import Path

_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))

from exceptions import LLMFrameworkException


class EdgeRuntimeError(LLMFrameworkException):
    """Base exception for edge runtime errors."""
    pass


class OfflineModeError(EdgeRuntimeError):
    """Operation not available in offline mode."""
    pass


class ModelNotAvailableError(EdgeRuntimeError):
    """Requested model not available locally."""
    pass


class InsufficientResourcesError(EdgeRuntimeError):
    """Device lacks resources for operation."""
    pass


class SyncConflictError(EdgeRuntimeError):
    """Unresolvable sync conflict detected."""
    
    def __init__(
        self,
        message: str,
        local_version: Any = None,
        remote_version: Any = None,
        conflict_key: str = "",
        **kwargs
    ):
        super().__init__(message, **kwargs)
        self.local_version = local_version
        self.remote_version = remote_version
        self.conflict_key = conflict_key


class SyncQueueFullError(EdgeRuntimeError):
    """Sync queue capacity exceeded."""
    pass


class PartialSyncError(EdgeRuntimeError):
    """Sync partially completed with failures."""
    
    def __init__(
        self,
        message: str,
        succeeded: int = 0,
        failed: int = 0,
        failures: Optional[list] = None,
        **kwargs
    ):
        super().__init__(message, **kwargs)
        self.succeeded = succeeded
        self.failed = failed
        self.failures = failures or []


class ConnectivityError(EdgeRuntimeError):
    """Network connectivity issue."""
    pass


class ModelQuantizationError(EdgeRuntimeError):
    """Error during model quantization."""
    pass


class StorageQuotaExceededError(EdgeRuntimeError):
    """Local storage quota exceeded."""
    pass
