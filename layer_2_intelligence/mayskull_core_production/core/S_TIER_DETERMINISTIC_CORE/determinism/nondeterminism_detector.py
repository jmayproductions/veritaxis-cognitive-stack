# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Nondeterminism Detector
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Set
from enum import Enum
import uuid
import re


class NondeterminismType(str, Enum):
    """Types of nondeterminism."""
    RANDOM_CALL = "random_call"
    TIMESTAMP_ACCESS = "timestamp_access"
    UUID_GENERATION = "uuid_generation"
    DICT_ORDERING = "dict_ordering"
    SET_ORDERING = "set_ordering"
    ASYNC_RACE = "async_race"
    EXTERNAL_IO = "external_io"
    ENVIRONMENT_VAR = "environment_var"


@dataclass
class DetectionResult:
    """Result of nondeterminism detection."""
    detection_id: str
    component: str
    detected_at: datetime
    nondeterminism_type: NondeterminismType
    location: str
    severity: str = "warning"
    details: str = ""
    remediation: str = ""


class NondeterminismDetector:
    """
    Detects sources of nondeterminism in execution.
    
    Identifies:
    - Random number usage
    - Timestamp dependencies
    - UUID generation
    - Collection ordering issues
    - Async race conditions
    """
    
    def __init__(self):
        self._detections: List[DetectionResult] = []
        self._patterns: Dict[NondeterminismType, List[str]] = {}
        self._watched_components: Set[str] = set()
        self._initialize_patterns()
    
    def _initialize_patterns(self) -> None:
        """Initialize detection patterns."""
        self._patterns = {
            NondeterminismType.RANDOM_CALL: [
                r"random\.(random|randint|choice|shuffle|sample)",
                r"numpy\.random",
                r"secrets\.(token|randbelow)",
            ],
            NondeterminismType.TIMESTAMP_ACCESS: [
                r"datetime\.now\(\)",
                r"time\.time\(\)",
                r"time\.perf_counter\(\)",
            ],
            NondeterminismType.UUID_GENERATION: [
                r"uuid\.uuid4\(\)",
                r"uuid\.uuid1\(\)",
            ],
            NondeterminismType.EXTERNAL_IO: [
                r"requests\.(get|post|put|delete)",
                r"urllib\.request",
                r"httpx\.(get|post)",
            ],
            NondeterminismType.ENVIRONMENT_VAR: [
                r"os\.environ\[",
                r"os\.getenv\(",
            ],
        }
    
    def analyze_code(
        self,
        code: str,
        component: str = "unknown",
    ) -> List[DetectionResult]:
        """Analyze code for nondeterminism."""
        detections = []
        
        for nd_type, patterns in self._patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, code)
                for match in matches:
                    detection = DetectionResult(
                        detection_id=str(uuid.uuid4()),
                        component=component,
                        detected_at=datetime.now(),
                        nondeterminism_type=nd_type,
                        location=f"pattern: {match.group()}",
                        severity="warning",
                        details=f"Found nondeterministic pattern: {match.group()}",
                        remediation=self._get_remediation(nd_type),
                    )
                    detections.append(detection)
                    self._detections.append(detection)
        
        return detections
    
    def _get_remediation(self, nd_type: NondeterminismType) -> str:
        """Get remediation advice for nondeterminism type."""
        remediations = {
            NondeterminismType.RANDOM_CALL: "Use seeded RandomnessController instead",
            NondeterminismType.TIMESTAMP_ACCESS: "Use EntropyLimiter.get_timestamp() with fixed time",
            NondeterminismType.UUID_GENERATION: "Use EntropyLimiter.get_uuid() with fixed UUID",
            NondeterminismType.DICT_ORDERING: "Use sorted() or OrderedDict for consistent ordering",
            NondeterminismType.SET_ORDERING: "Convert to sorted list before processing",
            NondeterminismType.ASYNC_RACE: "Use proper synchronization primitives",
            NondeterminismType.EXTERNAL_IO: "Mock external calls or use cached responses",
            NondeterminismType.ENVIRONMENT_VAR: "Capture environment at start of execution",
        }
        return remediations.get(nd_type, "Review and address nondeterminism")
    
    def detect_dict_ordering(
        self,
        data: Dict[str, Any],
        component: str = "unknown",
    ) -> Optional[DetectionResult]:
        """Detect potential dict ordering issues."""
        # In modern Python, dicts maintain insertion order
        # This checks for operations that might depend on order
        # but is mainly for documentation
        return None
    
    def detect_set_ordering(
        self,
        data: set,
        component: str = "unknown",
    ) -> DetectionResult:
        """Detect set ordering dependency."""
        detection = DetectionResult(
            detection_id=str(uuid.uuid4()),
            component=component,
            detected_at=datetime.now(),
            nondeterminism_type=NondeterminismType.SET_ORDERING,
            location="set iteration",
            severity="info",
            details="Set iteration order is not guaranteed",
            remediation="Convert to sorted list if order matters",
        )
        self._detections.append(detection)
        return detection
    
    def watch_component(self, component: str) -> None:
        """Add a component to watch list."""
        self._watched_components.add(component)
    
    def unwatch_component(self, component: str) -> None:
        """Remove a component from watch list."""
        self._watched_components.discard(component)
    
    def is_watched(self, component: str) -> bool:
        """Check if component is watched."""
        return component in self._watched_components
    
    def add_pattern(
        self,
        nd_type: NondeterminismType,
        pattern: str,
    ) -> None:
        """Add a detection pattern."""
        if nd_type not in self._patterns:
            self._patterns[nd_type] = []
        self._patterns[nd_type].append(pattern)
    
    def get_detections(
        self,
        nd_type: Optional[NondeterminismType] = None,
        component: Optional[str] = None,
        limit: int = 100,
    ) -> List[DetectionResult]:
        """Get detection results."""
        results = self._detections
        
        if nd_type:
            results = [r for r in results if r.nondeterminism_type == nd_type]
        if component:
            results = [r for r in results if r.component == component]
        
        return results[-limit:]
    
    def clear_detections(self) -> None:
        """Clear detection history."""
        self._detections.clear()
    
    def get_summary(self) -> Dict[str, Any]:
        """Get detection summary."""
        type_counts = {}
        for d in self._detections:
            t = d.nondeterminism_type.value
            type_counts[t] = type_counts.get(t, 0) + 1
        
        return {
            "total_detections": len(self._detections),
            "type_counts": type_counts,
            "watched_components": list(self._watched_components),
            "patterns_registered": sum(len(p) for p in self._patterns.values()),
        }
