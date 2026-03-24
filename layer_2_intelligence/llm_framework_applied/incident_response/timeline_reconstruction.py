"""
Timeline Reconstruction
======================

Advanced timeline reconstruction and event correlation for
incident investigation.
"""

from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class EventCorrelator:
    """
    Event correlation engine
    
    Correlates events across multiple sources to build
    comprehensive attack timelines
    """
    
    # Correlation window (events within this time are considered related)
    correlation_window_seconds: int = 300  # 5 minutes
    
    # Event sources
    event_sources: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)
    
    # Correlated event groups
    correlation_groups: List[List[Dict[str, Any]]] = field(default_factory=list)
    
    def add_events(self, source: str, events: List[Dict[str, Any]]):
        """Add events from a source"""
        if source not in self.event_sources:
            self.event_sources[source] = []
        self.event_sources[source].extend(events)
    
    def correlate_events(self) -> List[List[Dict[str, Any]]]:
        """
        Correlate events across sources
        
        Returns groups of correlated events
        """
        # Collect all events with timestamps
        all_events = []
        for source, events in self.event_sources.items():
            for event in events:
                if 'timestamp' in event:
                    all_events.append({
                        'source': source,
                        'event': event,
                        'timestamp': event['timestamp']
                    })
        
        # Sort by timestamp
        all_events.sort(key=lambda e: e['timestamp'])
        
        # Group events within correlation window
        groups = []
        current_group = []
        group_start_time = None
        
        for event_data in all_events:
            timestamp = event_data['timestamp']
            
            if not current_group:
                current_group.append(event_data)
                group_start_time = timestamp
            else:
                # Check if within correlation window
                time_diff = (timestamp - group_start_time).total_seconds()
                
                if time_diff <= self.correlation_window_seconds:
                    current_group.append(event_data)
                else:
                    # Start new group
                    groups.append(current_group)
                    current_group = [event_data]
                    group_start_time = timestamp
        
        if current_group:
            groups.append(current_group)
        
        self.correlation_groups = groups
        return groups


@dataclass
class CausalChain:
    """
    Causal chain of events
    
    Represents cause-and-effect relationships
    """
    chain_id: str
    events: List[Dict[str, Any]] = field(default_factory=list)
    confidence: float = 0.0  # 0.0 to 1.0
    
    def add_link(self, cause: Dict[str, Any], effect: Dict[str, Any], confidence: float = 1.0):
        """Add causal link"""
        if not self.events:
            self.events.append(cause)
        self.events.append(effect)
        
        # Update chain confidence (minimum of all links)
        if self.confidence == 0.0:
            self.confidence = confidence
        else:
            self.confidence = min(self.confidence, confidence)


@dataclass
class AttackPath:
    """
    Attack path reconstruction
    
    Maps the sequence of attacker actions
    """
    path_id: str
    attack_type: str
    entry_point: Dict[str, Any]
    steps: List[Dict[str, Any]] = field(default_factory=list)
    impact: Optional[Dict[str, Any]] = None
    
    # Analysis
    tactics: List[str] = field(default_factory=list)  # MITRE ATT&CK tactics
    techniques: List[str] = field(default_factory=list)  # MITRE ATT&CK techniques
    indicators: List[str] = field(default_factory=list)
    
    def add_step(self, step: Dict[str, Any]):
        """Add step to attack path"""
        self.steps.append(step)


@dataclass
class ActivityTimeline:
    """
    Activity timeline for a specific entity (user, system, etc.)
    """
    entity_id: str
    entity_type: str  # user, system, ip_address, etc.
    activities: List[Dict[str, Any]] = field(default_factory=list)
    
    def add_activity(self, activity: Dict[str, Any]):
        """Add activity to timeline"""
        self.activities.append(activity)
        self.activities.sort(key=lambda a: a.get('timestamp', datetime.min))
    
    def get_activity_summary(self) -> Dict[str, Any]:
        """Get summary of activities"""
        if not self.activities:
            return {
                'total_activities': 0,
                'time_span': None
            }
        
        return {
            'total_activities': len(self.activities),
            'time_span': {
                'start': self.activities[0].get('timestamp'),
                'end': self.activities[-1].get('timestamp')
            },
            'activity_types': self._count_activity_types()
        }
    
    def _count_activity_types(self) -> Dict[str, int]:
        """Count activities by type"""
        counts = defaultdict(int)
        for activity in self.activities:
            activity_type = activity.get('type', 'unknown')
            counts[activity_type] += 1
        return dict(counts)


class TemporalAnalysis:
    """
    Temporal pattern analysis
    
    Analyzes timing patterns in events
    """
    
    def __init__(self):
        self.patterns = []
    
    def detect_burst(
        self,
        events: List[Dict[str, Any]],
        threshold: int = 10,
        window_seconds: int = 60
    ) -> List[Dict[str, Any]]:
        """
        Detect burst patterns (many events in short time)
        
        Returns list of detected bursts
        """
        if not events:
            return []
        
        # Sort events by timestamp
        sorted_events = sorted(events, key=lambda e: e.get('timestamp', datetime.min))
        
        bursts = []
        window_start = 0
        
        for i in range(len(sorted_events)):
            # Count events in window
            window_end = i
            count = 0
            
            for j in range(window_start, len(sorted_events)):
                time_diff = (sorted_events[j]['timestamp'] - sorted_events[i]['timestamp']).total_seconds()
                
                if time_diff <= window_seconds:
                    count += 1
                else:
                    break
            
            if count >= threshold:
                bursts.append({
                    'start_time': sorted_events[i]['timestamp'],
                    'event_count': count,
                    'window_seconds': window_seconds
                })
        
        return bursts
    
    def detect_periodicity(
        self,
        events: List[Dict[str, Any]],
        min_occurrences: int = 3
    ) -> Optional[Dict[str, Any]]:
        """
        Detect periodic patterns
        
        Returns detected period if found
        """
        if len(events) < min_occurrences:
            return None
        
        # Sort events
        sorted_events = sorted(events, key=lambda e: e.get('timestamp', datetime.min))
        
        # Calculate intervals between consecutive events
        intervals = []
        for i in range(len(sorted_events) - 1):
            interval = (sorted_events[i+1]['timestamp'] - sorted_events[i]['timestamp']).total_seconds()
            intervals.append(interval)
        
        if not intervals:
            return None
        
        # Look for consistent interval
        mean_interval = sum(intervals) / len(intervals)
        variance = sum((x - mean_interval) ** 2 for x in intervals) / len(intervals)
        std_dev = variance ** 0.5
        
        # If low variance, likely periodic
        if std_dev / mean_interval < 0.2:  # 20% variation threshold
            return {
                'periodic': True,
                'period_seconds': mean_interval,
                'confidence': 1.0 - (std_dev / mean_interval)
            }
        
        return None


class TimelineReconstructor:
    """
    Timeline Reconstruction Engine
    
    Reconstructs incident timelines from multiple data sources:
    - Logs
    - Metrics
    - Traces
    - User reports
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.event_correlator = EventCorrelator()
        self.temporal_analyzer = TemporalAnalysis()
        
        # Reconstructed timelines
        self.timelines: Dict[str, List[Dict[str, Any]]] = {}
        self.causal_chains: List[CausalChain] = []
        self.attack_paths: List[AttackPath] = []
    
    def add_log_events(self, log_entries: List[Dict[str, Any]]):
        """Add log events for timeline reconstruction"""
        self.event_correlator.add_events('logs', log_entries)
    
    def add_metric_events(self, metric_data: List[Dict[str, Any]]):
        """Add metric events"""
        self.event_correlator.add_events('metrics', metric_data)
    
    def add_trace_events(self, trace_data: List[Dict[str, Any]]):
        """Add trace events"""
        self.event_correlator.add_events('traces', trace_data)
    
    def reconstruct_timeline(
        self,
        timeline_id: str,
        start_time: datetime,
        end_time: datetime
    ) -> List[Dict[str, Any]]:
        """
        Reconstruct timeline for time range
        
        Returns chronological list of events
        """
        # Correlate events
        correlated_groups = self.event_correlator.correlate_events()
        
        # Filter by time range
        timeline_events = []
        for group in correlated_groups:
            for event_data in group:
                timestamp = event_data['timestamp']
                if start_time <= timestamp <= end_time:
                    timeline_events.append(event_data)
        
        # Sort chronologically
        timeline_events.sort(key=lambda e: e['timestamp'])
        
        self.timelines[timeline_id] = timeline_events
        return timeline_events
    
    def build_causal_chain(
        self,
        events: List[Dict[str, Any]],
        chain_id: str
    ) -> CausalChain:
        """
        Build causal chain from events
        
        Identifies cause-and-effect relationships
        """
        chain = CausalChain(chain_id=chain_id)
        
        # Simple heuristic: events are causally related if close in time
        # and share common attributes
        sorted_events = sorted(events, key=lambda e: e.get('timestamp', datetime.min))
        
        for i in range(len(sorted_events) - 1):
            cause = sorted_events[i]
            effect = sorted_events[i + 1]
            
            # Calculate temporal proximity confidence
            time_diff = (effect['timestamp'] - cause['timestamp']).total_seconds()
            temporal_confidence = max(0, 1.0 - (time_diff / 300))  # 5 min window
            
            # Add to chain
            chain.add_link(cause, effect, temporal_confidence)
        
        self.causal_chains.append(chain)
        return chain
    
    def reconstruct_attack_path(
        self,
        security_events: List[Dict[str, Any]],
        path_id: str
    ) -> AttackPath:
        """
        Reconstruct attack path from security events
        
        Maps attacker's progression
        """
        if not security_events:
            raise ValueError("No security events provided")
        
        # Find entry point (earliest event)
        sorted_events = sorted(security_events, key=lambda e: e.get('timestamp', datetime.min))
        entry_point = sorted_events[0]
        
        attack_path = AttackPath(
            path_id=path_id,
            attack_type=entry_point.get('attack_type', 'unknown'),
            entry_point=entry_point
        )
        
        # Add subsequent steps
        for event in sorted_events[1:]:
            attack_path.add_step(event)
        
        # Identify tactics and techniques
        for event in sorted_events:
            if 'tactic' in event:
                if event['tactic'] not in attack_path.tactics:
                    attack_path.tactics.append(event['tactic'])
            if 'technique' in event:
                if event['technique'] not in attack_path.techniques:
                    attack_path.techniques.append(event['technique'])
        
        self.attack_paths.append(attack_path)
        return attack_path
    
    def build_entity_timeline(
        self,
        entity_id: str,
        entity_type: str,
        events: List[Dict[str, Any]]
    ) -> ActivityTimeline:
        """
        Build timeline for specific entity
        
        Tracks all activities for a user, system, IP, etc.
        """
        timeline = ActivityTimeline(
            entity_id=entity_id,
            entity_type=entity_type
        )
        
        # Filter events for this entity
        entity_events = [
            e for e in events
            if e.get('entity_id') == entity_id or e.get('source') == entity_id
        ]
        
        for event in entity_events:
            timeline.add_activity(event)
        
        return timeline
    
    def analyze_temporal_patterns(
        self,
        events: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze temporal patterns in events
        
        Returns detected patterns (bursts, periodicity, etc.)
        """
        analysis = {
            'total_events': len(events),
            'time_span': None,
            'bursts': [],
            'periodicity': None
        }
        
        if not events:
            return analysis
        
        # Calculate time span
        sorted_events = sorted(events, key=lambda e: e.get('timestamp', datetime.min))
        analysis['time_span'] = {
            'start': sorted_events[0].get('timestamp'),
            'end': sorted_events[-1].get('timestamp'),
            'duration_seconds': (sorted_events[-1]['timestamp'] - sorted_events[0]['timestamp']).total_seconds()
        }
        
        # Detect bursts
        analysis['bursts'] = self.temporal_analyzer.detect_burst(events)
        
        # Detect periodicity
        analysis['periodicity'] = self.temporal_analyzer.detect_periodicity(events)
        
        return analysis
    
    def generate_timeline_report(
        self,
        timeline_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive timeline report"""
        timeline_events = self.timelines.get(timeline_id, [])
        
        if not timeline_events:
            return {
                'timeline_id': timeline_id,
                'events': 0,
                'message': 'No events in timeline'
            }
        
        # Analyze patterns
        temporal_analysis = self.analyze_temporal_patterns(timeline_events)
        
        # Count by source
        by_source = defaultdict(int)
        for event_data in timeline_events:
            source = event_data.get('source', 'unknown')
            by_source[source] += 1
        
        return {
            'timeline_id': timeline_id,
            'total_events': len(timeline_events),
            'time_span': temporal_analysis['time_span'],
            'events_by_source': dict(by_source),
            'temporal_patterns': {
                'bursts_detected': len(temporal_analysis['bursts']),
                'periodic': temporal_analysis['periodicity'] is not None
            },
            'causal_chains': len([c for c in self.causal_chains]),
            'attack_paths': len(self.attack_paths)
        }
