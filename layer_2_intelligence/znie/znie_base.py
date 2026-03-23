"""
ZNIE Base Classes v22.1
Standard result envelope and abstract module base that every subsystem inherits.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone


@dataclass
class ZNIEResult:
    """Standard result envelope returned by all ZNIE analyse() calls."""

    module: str
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    success: bool = True
    error: Optional[str] = None
    confidence: float = 0.0
    data: Dict[str, Any] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialise result to a plain dictionary."""
        return {
            "module": self.module,
            "timestamp": self.timestamp,
            "success": self.success,
            "error": self.error,
            "confidence": self.confidence,
            "data": self.data,
            "warnings": self.warnings,
        }


class ZNIEModule(ABC):
    """
    Abstract base class for every ZNIE subsystem module.

    Subclasses must:
    - Set ``module_id`` as a class attribute.
    - Implement ``analyze(**kwargs) -> ZNIEResult``.
    - Optionally override ``_init_module()`` for subsystem-specific setup.
    """

    module_id: str = "base"
    module_version: str = "22.1.0"

    def __init__(self, config=None):
        """Initialise base services and call ``_init_module``."""
        from .znie_config import get_config
        from .znie_logging import get_logger

        self.config = config or get_config()
        self.logger = get_logger(self.module_id)
        self._initialized = False
        self._init_module()
        self._initialized = True

    def _init_module(self) -> None:
        """Override in subclasses for module-specific initialisation."""
        pass

    @abstractmethod
    def analyze(self, **kwargs) -> ZNIEResult:
        """Execute the module's core analysis and return a ZNIEResult."""

    # ── Convenience factories ─────────────────────────────────────────────────

    def _make_result(
        self,
        data: Dict[str, Any],
        confidence: float = 0.0,
        warnings: List[str] = None,
    ) -> ZNIEResult:
        """Build a successful ZNIEResult."""
        return ZNIEResult(
            module=self.module_id,
            confidence=confidence,
            data=data,
            warnings=warnings or [],
        )

    def _make_error(self, error: str) -> ZNIEResult:
        """Build a failure ZNIEResult and log the error."""
        self.logger.error(f"Module error: {error}")
        return ZNIEResult(
            module=self.module_id,
            success=False,
            error=error,
        )
