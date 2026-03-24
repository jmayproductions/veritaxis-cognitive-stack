"""
Duration Analysis
=================

Analyze event durations and temporal distances.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import statistics


class DurationType(Enum):
    """Types of duration"""
    INSTANT = "instant"  # Zero duration
    SHORT = "short"  # < 1 minute
    MEDIUM = "medium"  # 1 min - 1 hour
    LONG = "long"  # 1 hour - 1 day
    VERY_LONG = "very_long"  # > 1 day
    UNKNOWN = "unknown"


@dataclass
class Duration:
    """Duration of an event"""
    duration: timedelta
    
    # Classification
    duration_type: DurationType = DurationType.UNKNOWN
    
    # Uncertainty
    min_duration: Optional[timedelta] = None
    max_duration: Optional[timedelta] = None
    
    # Metadata
    confidence: float = 1.0
    source: str = "measured"
    
    def __post_init__(self):
        """Classify duration"""
        if self.duration_type == DurationType.UNKNOWN:
            self.duration_type = self._classify()
    
    def _classify(self) -> DurationType:
        """Classify duration by length"""
        seconds = self.duration.total_seconds()
        
        if seconds == 0:
            return DurationType.INSTANT
        elif seconds < 60:
            return DurationType.SHORT
        elif seconds < 3600:
            return DurationType.MEDIUM
        elif seconds < 86400:
            return DurationType.LONG
        else:
            return DurationType.VERY_LONG
    
    def to_seconds(self) -> float:
        """Get duration in seconds"""
        return self.duration.total_seconds()
    
    def to_minutes(self) -> float:
        """Get duration in minutes"""
        return self.duration.total_seconds() / 60
    
    def to_hours(self) -> float:
        """Get duration in hours"""
        return self.duration.total_seconds() / 3600
    
    def to_days(self) -> float:
        """Get duration in days"""
        return self.duration.total_seconds() / 86400


@dataclass
class DurationConstraint:
    """Constraint on event duration"""
    event_id: str
    
    # Duration bounds
    min_duration: Optional[timedelta] = None
    max_duration: Optional[timedelta] = None
    
    # Exact duration
    exact_duration: Optional[timedelta] = None
    
    # Constraint type
    is_hard: bool = True
    weight: float = 1.0
    
    # Metadata
    description: str = ""
    source: str = "user"
    
    def check(self, duration: timedelta) -> bool:
        """Check if duration satisfies constraint"""
        # Exact constraint
        if self.exact_duration is not None:
            return duration == self.exact_duration
        
        # Range constraints
        if self.min_duration is not None:
            if duration < self.min_duration:
                return False
        
        if self.max_duration is not None:
            if duration > self.max_duration:
                return False
        
        return True


@dataclass
class TemporalDistance:
    """Distance between two events"""
    event1: str
    event2: str
    
    # Distance
    distance: timedelta
    
    # Type of distance
    is_directed: bool = True  # event1 → event2
    
    # Metadata
    confidence: float = 1.0
    source: str = "calculated"
    
    def to_seconds(self) -> float:
        """Get distance in seconds"""
        return abs(self.distance.total_seconds())
    
    def is_positive(self) -> bool:
        """Check if event1 before event2"""
        return self.distance.total_seconds() > 0


class DurationEstimator:
    """
    Estimate event durations
    
    Uses historical data and patterns
    """
    
    def __init__(self):
        # Historical durations by event type
        self.durations: Dict[str, List[timedelta]] = {}
        
        # Statistics
        self.stats = {
            'total_events': 0,
            'events_by_type': {}
        }
    
    def add_duration(
        self,
        event_type: str,
        duration: timedelta
    ):
        """Record observed duration"""
        if event_type not in self.durations:
            self.durations[event_type] = []
        
        self.durations[event_type].append(duration)
        
        # Update statistics
        self.stats['total_events'] += 1
        self.stats['events_by_type'][event_type] = (
            len(self.durations[event_type])
        )
    
    def estimate_duration(
        self,
        event_type: str,
        method: str = "median"
    ) -> Optional[Duration]:
        """
        Estimate duration for event type
        
        Args:
            method: "mean", "median", "mode"
        """
        if event_type not in self.durations:
            return None
        
        durations = self.durations[event_type]
        
        if not durations:
            return None
        
        # Calculate estimate
        if method == "mean":
            avg_seconds = statistics.mean(
                d.total_seconds() for d in durations
            )
            estimated = timedelta(seconds=avg_seconds)
        
        elif method == "median":
            sorted_durations = sorted(durations, key=lambda d: d.total_seconds())
            estimated = sorted_durations[len(sorted_durations) // 2]
        
        else:  # mode
            # Most common duration (approximate)
            estimated = max(
                set(durations),
                key=durations.count
            )
        
        # Calculate uncertainty (min/max)
        min_dur = min(durations, key=lambda d: d.total_seconds())
        max_dur = max(durations, key=lambda d: d.total_seconds())
        
        return Duration(
            duration=estimated,
            min_duration=min_dur,
            max_duration=max_dur,
            confidence=self._calculate_confidence(durations),
            source="estimated"
        )
    
    def _calculate_confidence(
        self,
        durations: List[timedelta]
    ) -> float:
        """Calculate estimation confidence"""
        if len(durations) < 2:
            return 0.5
        
        # Based on sample size and variability
        n = len(durations)
        
        # Coefficient of variation
        seconds = [d.total_seconds() for d in durations]
        mean_seconds = statistics.mean(seconds)
        
        if mean_seconds == 0:
            return 0.5
        
        std_seconds = statistics.stdev(seconds)
        cv = std_seconds / mean_seconds
        
        # Higher confidence with more data and less variation
        size_factor = min(n / 100, 1.0)
        variation_factor = max(0, 1.0 - cv)
        
        return (size_factor + variation_factor) / 2
    
    def get_duration_statistics(
        self,
        event_type: str
    ) -> Optional[Dict[str, Any]]:
        """Get statistics for event type"""
        if event_type not in self.durations:
            return None
        
        durations = self.durations[event_type]
        seconds = [d.total_seconds() for d in durations]
        
        return {
            'count': len(durations),
            'mean_seconds': statistics.mean(seconds),
            'median_seconds': statistics.median(seconds),
            'std_seconds': statistics.stdev(seconds) if len(seconds) > 1 else 0,
            'min_seconds': min(seconds),
            'max_seconds': max(seconds)
        }


class DurationAnalyzer:
    """
    Analyze event durations and temporal distances
    
    Main duration analysis system
    """
    
    def __init__(self):
        # Durations
        self.durations: Dict[str, Duration] = {}
        
        # Constraints
        self.constraints: Dict[str, DurationConstraint] = {}
        
        # Distances
        self.distances: List[TemporalDistance] = []
        
        # Estimator
        self.estimator = DurationEstimator()
        
        # Statistics
        self.stats = {
            'total_durations': 0,
            'total_constraints': 0,
            'total_distances': 0,
            'constraint_violations': 0
        }
    
    def add_duration(
        self,
        event_id: str,
        duration: Duration
    ):
        """Add event duration"""
        self.durations[event_id] = duration
        self.stats['total_durations'] = len(self.durations)
    
    def calculate_duration(
        self,
        event_id: str,
        start: datetime,
        end: datetime
    ) -> Duration:
        """Calculate and store duration"""
        duration = Duration(
            duration=end - start,
            source="calculated"
        )
        
        self.add_duration(event_id, duration)
        
        return duration
    
    def add_constraint(self, constraint: DurationConstraint):
        """Add duration constraint"""
        self.constraints[constraint.event_id] = constraint
        self.stats['total_constraints'] = len(self.constraints)
    
    def check_constraints(self) -> List[Dict[str, Any]]:
        """
        Check all duration constraints
        
        Returns list of violations
        """
        violations = []
        
        for event_id, constraint in self.constraints.items():
            if event_id not in self.durations:
                continue
            
            duration = self.durations[event_id]
            
            if not constraint.check(duration.duration):
                violations.append({
                    'event_id': event_id,
                    'constraint': {
                        'min': constraint.min_duration,
                        'max': constraint.max_duration,
                        'exact': constraint.exact_duration
                    },
                    'actual_duration': duration.duration.total_seconds(),
                    'is_hard': constraint.is_hard
                })
        
        self.stats['constraint_violations'] = len(violations)
        
        return violations
    
    def calculate_distance(
        self,
        event1_time: datetime,
        event2_time: datetime,
        event1_id: str = "event1",
        event2_id: str = "event2"
    ) -> TemporalDistance:
        """Calculate temporal distance"""
        distance = TemporalDistance(
            event1=event1_id,
            event2=event2_id,
            distance=event2_time - event1_time,
            source="calculated"
        )
        
        self.distances.append(distance)
        self.stats['total_distances'] = len(self.distances)
        
        return distance
    
    def get_duration_by_type(
        self,
        duration_type: DurationType
    ) -> List[str]:
        """Get events with specific duration type"""
        result = []
        
        for event_id, duration in self.durations.items():
            if duration.duration_type == duration_type:
                result.append(event_id)
        
        return result
    
    def estimate_duration(
        self,
        event_type: str,
        method: str = "median"
    ) -> Optional[Duration]:
        """Estimate duration for event type"""
        return self.estimator.estimate_duration(event_type, method)
    
    def analyze_durations(self) -> Dict[str, Any]:
        """
        Analyze all durations
        
        Returns comprehensive analysis
        """
        if not self.durations:
            return {'error': 'No durations to analyze'}
        
        # Duration statistics
        all_seconds = [
            d.duration.total_seconds()
            for d in self.durations.values()
        ]
        
        # Count by type
        type_counts = {}
        for duration in self.durations.values():
            dt = duration.duration_type.value
            type_counts[dt] = type_counts.get(dt, 0) + 1
        
        # Longest and shortest
        longest_id = max(
            self.durations.keys(),
            key=lambda k: self.durations[k].duration.total_seconds()
        )
        
        shortest_id = min(
            self.durations.keys(),
            key=lambda k: self.durations[k].duration.total_seconds()
        )
        
        return {
            'total_durations': len(self.durations),
            'mean_seconds': statistics.mean(all_seconds),
            'median_seconds': statistics.median(all_seconds),
            'std_seconds': statistics.stdev(all_seconds) if len(all_seconds) > 1 else 0,
            'min_seconds': min(all_seconds),
            'max_seconds': max(all_seconds),
            'duration_types': type_counts,
            'longest_event': {
                'event_id': longest_id,
                'duration_seconds': self.durations[longest_id].to_seconds()
            },
            'shortest_event': {
                'event_id': shortest_id,
                'duration_seconds': self.durations[shortest_id].to_seconds()
            }
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return self.stats.copy()
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive report"""
        violations = self.check_constraints()
        analysis = self.analyze_durations() if self.durations else {}
        
        return {
            'statistics': self.stats,
            'duration_analysis': analysis,
            'constraint_violations': violations,
            'total_violations': len(violations)
        }
