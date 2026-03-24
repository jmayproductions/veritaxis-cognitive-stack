# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Fault Localization
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class FaultType(str, Enum):
    """Types of faults."""
    CRASH = "crash"                # Complete failure
    HANG = "hang"                  # Non-responsive
    INCORRECT_OUTPUT = "incorrect_output"
    PERFORMANCE = "performance"    # Performance degradation
    RESOURCE_LEAK = "resource_leak"
    DATA_CORRUPTION = "data_corruption"


class LocalizationMethod(str, Enum):
    """Methods for fault localization."""
    SPECTRUM = "spectrum"          # Spectrum-based
    DELTA = "delta"                # Delta debugging
    TRACE = "trace"                # Trace analysis
    STATISTICAL = "statistical"    # Statistical analysis
    HEURISTIC = "heuristic"        # Rule-based


@dataclass
class FaultLocation:
    """A localized fault location."""
    location_id: str
    fault_type: FaultType
    component: str
    confidence: float
    evidence: List[str]
    method: LocalizationMethod
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FaultReport:
    """A complete fault report."""
    report_id: str
    locations: List[FaultLocation]
    primary_fault: Optional[FaultLocation]
    root_cause_analysis: str
    timestamp: datetime = field(default_factory=datetime.now)


class FaultLocalizer:
    """
    Engine for localizing faults in the system.
    
    Implements:
    - Spectrum-based localization
    - Statistical analysis
    - Trace correlation
    - Root cause analysis
    """
    
    def __init__(self):
        self._locations: List[FaultLocation] = []
        self._reports: List[FaultReport] = []
        self._component_scores: Dict[str, float] = {}
        self._fault_history: Dict[str, List[FaultLocation]] = {}
    
    def localize(
        self,
        fault_type: FaultType,
        symptoms: List[str],
        trace: Optional[List[str]] = None,
        method: LocalizationMethod = LocalizationMethod.HEURISTIC,
    ) -> FaultLocation:
        """Localize a fault based on symptoms."""
        if method == LocalizationMethod.SPECTRUM:
            location = self._spectrum_localize(fault_type, symptoms, trace)
        elif method == LocalizationMethod.TRACE:
            location = self._trace_localize(fault_type, symptoms, trace)
        elif method == LocalizationMethod.STATISTICAL:
            location = self._statistical_localize(fault_type, symptoms)
        else:
            location = self._heuristic_localize(fault_type, symptoms)
        
        self._locations.append(location)
        
        # Update history
        if location.component not in self._fault_history:
            self._fault_history[location.component] = []
        self._fault_history[location.component].append(location)
        
        return location
    
    def _spectrum_localize(
        self,
        fault_type: FaultType,
        symptoms: List[str],
        trace: Optional[List[str]],
    ) -> FaultLocation:
        """Spectrum-based fault localization."""
        # Analyze which components appear in failing traces
        component_suspicion: Dict[str, float] = {}
        
        if trace:
            for i, component in enumerate(trace):
                # Higher suspicion for later components (closer to failure)
                weight = (i + 1) / len(trace)
                component_suspicion[component] = component_suspicion.get(component, 0) + weight
        
        # Find most suspicious component
        if component_suspicion:
            suspect = max(component_suspicion.keys(), key=lambda c: component_suspicion[c])
            confidence = min(1.0, component_suspicion[suspect])
        else:
            suspect = "unknown"
            confidence = 0.3
        
        return FaultLocation(
            location_id=str(uuid.uuid4()),
            fault_type=fault_type,
            component=suspect,
            confidence=confidence,
            evidence=symptoms,
            method=LocalizationMethod.SPECTRUM,
        )
    
    def _trace_localize(
        self,
        fault_type: FaultType,
        symptoms: List[str],
        trace: Optional[List[str]],
    ) -> FaultLocation:
        """Trace-based fault localization."""
        if not trace:
            return self._heuristic_localize(fault_type, symptoms)
        
        # Last component in trace is primary suspect
        suspect = trace[-1] if trace else "unknown"
        confidence = 0.7 if trace else 0.3
        
        return FaultLocation(
            location_id=str(uuid.uuid4()),
            fault_type=fault_type,
            component=suspect,
            confidence=confidence,
            evidence=symptoms + (trace or []),
            method=LocalizationMethod.TRACE,
        )
    
    def _statistical_localize(
        self,
        fault_type: FaultType,
        symptoms: List[str],
    ) -> FaultLocation:
        """Statistical fault localization using history."""
        # Use historical fault frequency
        suspect = "unknown"
        max_faults = 0
        
        for component, faults in self._fault_history.items():
            type_faults = [f for f in faults if f.fault_type == fault_type]
            if len(type_faults) > max_faults:
                max_faults = len(type_faults)
                suspect = component
        
        confidence = min(0.9, max_faults * 0.1) if max_faults > 0 else 0.3
        
        return FaultLocation(
            location_id=str(uuid.uuid4()),
            fault_type=fault_type,
            component=suspect,
            confidence=confidence,
            evidence=symptoms,
            method=LocalizationMethod.STATISTICAL,
        )
    
    def _heuristic_localize(
        self,
        fault_type: FaultType,
        symptoms: List[str],
    ) -> FaultLocation:
        """Heuristic fault localization."""
        # Map fault types to likely components
        type_mapping = {
            FaultType.CRASH: "core_engine",
            FaultType.HANG: "scheduler",
            FaultType.INCORRECT_OUTPUT: "processor",
            FaultType.PERFORMANCE: "optimizer",
            FaultType.RESOURCE_LEAK: "memory_manager",
            FaultType.DATA_CORRUPTION: "data_store",
        }
        
        suspect = type_mapping.get(fault_type, "unknown")
        
        return FaultLocation(
            location_id=str(uuid.uuid4()),
            fault_type=fault_type,
            component=suspect,
            confidence=0.5,
            evidence=symptoms,
            method=LocalizationMethod.HEURISTIC,
        )
    
    def analyze_root_cause(
        self,
        locations: List[FaultLocation],
    ) -> str:
        """Analyze root cause from multiple fault locations."""
        if not locations:
            return "No fault locations to analyze"
        
        # Group by component
        component_faults: Dict[str, List[FaultLocation]] = {}
        for loc in locations:
            if loc.component not in component_faults:
                component_faults[loc.component] = []
            component_faults[loc.component].append(loc)
        
        # Find common patterns
        most_faulted = max(component_faults.keys(), key=lambda c: len(component_faults[c]))
        fault_count = len(component_faults[most_faulted])
        
        # Get dominant fault type
        fault_types = [loc.fault_type for loc in locations]
        dominant_type = max(set(fault_types), key=fault_types.count)
        
        return f"Root cause likely in '{most_faulted}' ({fault_count} faults), dominant type: {dominant_type.value}"
    
    def generate_report(
        self,
        fault_type: FaultType,
        symptoms: List[str],
        trace: Optional[List[str]] = None,
    ) -> FaultReport:
        """Generate a comprehensive fault report."""
        # Try multiple localization methods
        methods = [
            LocalizationMethod.TRACE,
            LocalizationMethod.SPECTRUM,
            LocalizationMethod.STATISTICAL,
        ]
        
        locations = []
        for method in methods:
            loc = self.localize(fault_type, symptoms, trace, method)
            locations.append(loc)
        
        # Find primary fault (highest confidence)
        primary = max(locations, key=lambda l: l.confidence) if locations else None
        
        # Root cause analysis
        root_cause = self.analyze_root_cause(locations)
        
        report = FaultReport(
            report_id=str(uuid.uuid4()),
            locations=locations,
            primary_fault=primary,
            root_cause_analysis=root_cause,
        )
        
        self._reports.append(report)
        return report
    
    def get_fault_hotspots(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get components with most frequent faults."""
        hotspots = []
        
        for component, faults in self._fault_history.items():
            hotspots.append({
                "component": component,
                "fault_count": len(faults),
                "fault_types": list(set(f.fault_type.value for f in faults)),
            })
        
        hotspots.sort(key=lambda h: h["fault_count"], reverse=True)
        return hotspots[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get fault localizer statistics."""
        by_type = {}
        by_method = {}
        
        for loc in self._locations:
            by_type[loc.fault_type.value] = by_type.get(loc.fault_type.value, 0) + 1
            by_method[loc.method.value] = by_method.get(loc.method.value, 0) + 1
        
        return {
            "total_locations": len(self._locations),
            "total_reports": len(self._reports),
            "components_affected": len(self._fault_history),
            "by_type": by_type,
            "by_method": by_method,
        }
