"""
Surveillance Pattern Analyzer
==============================

Advanced surveillance detection using pattern-of-life analysis,
behavioral modeling, and anomaly detection.

Based on "Spycraft Manual" surveillance detection techniques adapted for OSINT.

Applications:
- Social media timeline analysis
- Location pattern detection
- Meeting frequency analysis
- Behavioral anomaly detection
- Coordinated surveillance team identification
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
from collections import defaultdict
import statistics


class ActivityType(Enum):
    """Types of tracked activities"""
    LOCATION_VISIT = "location_visit"
    COMMUNICATION = "communication"
    MEETING = "meeting"
    TRANSACTION = "transaction"
    ONLINE_ACTIVITY = "online_activity"
    TRAVEL = "travel"


class PatternType(Enum):
    """Types of behavioral patterns"""
    ROUTINE = "routine"  # Regular, predictable
    DEVIATION = "deviation"  # Break from normal
    ANOMALY = "anomaly"  # Statistically unusual
    COORDINATED = "coordinated"  # Multiple actors
    SURVEILLANCE_INDICATOR = "surveillance_indicator"


class SurveillanceIndicator(Enum):
    """Indicators of active surveillance"""
    REPEATED_ENCOUNTERS = "repeated_encounters"
    COORDINATED_MOVEMENT = "coordinated_movement"
    POSITION_CHANGES = "position_changes"  # Leap-frogging
    PREMATURE_DEPARTURE = "premature_departure"  # Leave before target
    UNNATURAL_BEHAVIOR = "unnatural_behavior"
    COMMUNICATION_SPIKES = "communication_spikes"
    TIMING_CORRELATION = "timing_correlation"


@dataclass
class Activity:
    """Individual activity/event"""
    activity_id: str
    timestamp: datetime
    activity_type: ActivityType
    
    # Location
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    # Parties involved
    primary_actor: str = ""
    secondary_actors: List[str] = field(default_factory=list)
    
    # Details
    description: str = ""
    duration_minutes: Optional[int] = None
    
    # Context
    day_of_week: Optional[int] = None  # 0=Monday
    hour_of_day: Optional[int] = None
    
    # Metadata
    confidence: float = 1.0  # 0-1
    source: str = ""
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)
        if self.timestamp and not self.day_of_week:
            self.day_of_week = self.timestamp.weekday()
        if self.timestamp and not self.hour_of_day:
            self.hour_of_day = self.timestamp.hour


@dataclass
class BehavioralPattern:
    """Detected behavioral pattern"""
    pattern_id: str
    pattern_type: PatternType
    
    # Pattern characteristics
    actor: str
    activity_types: Set[ActivityType] = field(default_factory=set)
    locations: Set[str] = field(default_factory=set)
    
    # Temporal pattern
    recurring_days: Set[int] = field(default_factory=set)  # Days of week
    recurring_hours: Set[int] = field(default_factory=set)  # Hours of day
    frequency_days: Optional[float] = None  # Average days between occurrences
    
    # Supporting activities
    activity_ids: List[str] = field(default_factory=list)
    occurrence_count: int = 0
    
    # Statistical measures
    confidence: float = 0.0  # 0-1
    consistency: float = 0.0  # How regular the pattern is
    
    # Description
    description: str = ""


@dataclass
class Anomaly:
    """Detected anomaly in behavioral pattern"""
    anomaly_id: str
    detection_date: datetime
    
    # Anomaly details
    actor: str
    anomaly_type: str
    description: str
    
    # Deviation
    expected_behavior: str = ""
    observed_behavior: str = ""
    deviation_score: float = 0.0  # 0-1, how unusual
    
    # Context
    related_activities: List[str] = field(default_factory=list)
    
    # Risk assessment
    surveillance_indicator: bool = False
    risk_level: str = "low"  # low, moderate, high, critical


@dataclass
class SurveillanceTeam:
    """Identified surveillance team"""
    team_id: str
    detection_date: datetime
    
    # Team composition
    suspected_members: List[str] = field(default_factory=list)
    
    # Target
    target_actor: str = ""
    
    # Evidence
    coordination_indicators: List[SurveillanceIndicator] = field(default_factory=list)
    coordinated_activities: List[Tuple[str, str]] = field(default_factory=list)  # (activity_id, member)
    
    # Pattern
    surveillance_locations: Set[str] = field(default_factory=set)
    surveillance_dates: List[datetime] = field(default_factory=list)
    
    # Assessment
    confidence: float = 0.0  # 0-1
    team_size_estimate: int = 0
    sophistication: str = "unknown"  # amateur, professional, state_sponsored


@dataclass
class PatternAnalysis:
    """Complete pattern analysis results"""
    analysis_id: str
    analysis_date: datetime
    target_actor: str
    
    # Timeline
    analysis_start_date: datetime
    analysis_end_date: datetime
    total_activities: int = 0
    
    # Patterns detected
    routine_patterns: List[BehavioralPattern] = field(default_factory=list)
    anomalies_detected: List[Anomaly] = field(default_factory=list)
    
    # Surveillance detection
    surveillance_indicators: List[Tuple[SurveillanceIndicator, str]] = field(default_factory=list)
    suspected_surveillance_teams: List[SurveillanceTeam] = field(default_factory=list)
    
    # Pattern-of-life summary
    common_locations: List[Tuple[str, int]] = field(default_factory=list)  # (location, count)
    common_associates: List[Tuple[str, int]] = field(default_factory=list)  # (person, count)
    activity_distribution: Dict[ActivityType, int] = field(default_factory=dict)
    
    # Temporal patterns
    most_active_days: List[int] = field(default_factory=list)
    most_active_hours: List[int] = field(default_factory=list)
    
    # Risk assessment
    surveillance_risk: float = 0.0  # 0-1
    predictability_score: float = 0.0  # 0-1, how predictable behavior is
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    
    # Findings
    findings: Dict[str, Any] = field(default_factory=dict)


class SurveillancePatternAnalyzer:
    """
    Surveillance Pattern Analyzer
    
    Analyzes activity patterns to:
    - Establish pattern-of-life baseline
    - Detect behavioral anomalies
    - Identify surveillance indicators
    - Detect coordinated surveillance teams
    - Assess predictability/vulnerability
    
    OSINT Applications:
    - Social media timeline analysis
    - Location check-in patterns
    - Communication frequency analysis
    - Meeting pattern detection
    """
    
    # Pattern detection thresholds
    MIN_PATTERN_OCCURRENCES = 3
    ANOMALY_Z_SCORE_THRESHOLD = 2.0
    COORDINATION_TIME_WINDOW_HOURS = 2
    REPEATED_ENCOUNTER_THRESHOLD = 3
    
    def __init__(self):
        self.activities: Dict[str, Activity] = {}
        self.analysis_count = 0
    
    def add_activity(self, activity: Activity) -> None:
        """Add activity to analyzer"""
        self.activities[activity.activity_id] = activity
    
    def analyze_patterns(
        self,
        target_actor: str,
        analysis_id: str = "pattern_analysis_001"
    ) -> PatternAnalysis:
        """
        Perform comprehensive pattern analysis.
        
        Args:
            target_actor: Primary actor to analyze
            analysis_id: Unique analysis identifier
            
        Returns:
            PatternAnalysis with detected patterns and anomalies
        """
        self.analysis_count += 1
        
        # Filter activities for target
        target_activities = [
            a for a in self.activities.values()
            if a.primary_actor == target_actor
        ]
        
        if not target_activities:
            return PatternAnalysis(
                analysis_id=analysis_id,
                analysis_date=datetime.now(),
                target_actor=target_actor,
                analysis_start_date=datetime.now(),
                analysis_end_date=datetime.now()
            )
        
        # Sort chronologically
        target_activities.sort(key=lambda a: a.timestamp)
        
        # Initialize analysis
        analysis = PatternAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            target_actor=target_actor,
            analysis_start_date=target_activities[0].timestamp,
            analysis_end_date=target_activities[-1].timestamp,
            total_activities=len(target_activities)
        )
        
        # Detect routine patterns
        self._detect_routine_patterns(target_activities, analysis)
        
        # Detect anomalies
        self._detect_anomalies(target_activities, analysis)
        
        # Build pattern-of-life summary
        self._build_pattern_of_life(target_activities, analysis)
        
        # Detect surveillance indicators
        self._detect_surveillance_indicators(target_actor, analysis)
        
        # Detect coordinated surveillance
        self._detect_surveillance_teams(target_actor, analysis)
        
        # Calculate risk metrics
        analysis.surveillance_risk = self._calculate_surveillance_risk(analysis)
        analysis.predictability_score = self._calculate_predictability(target_activities)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        return analysis
    
    def _detect_routine_patterns(
        self,
        activities: List[Activity],
        analysis: PatternAnalysis
    ) -> None:
        """Detect routine behavioral patterns"""
        # Group by activity type
        by_type = defaultdict(list)
        for act in activities:
            by_type[act.activity_type].append(act)
        
        # Detect location routines
        location_visits = by_type.get(ActivityType.LOCATION_VISIT, [])
        location_freq = defaultdict(list)
        
        for act in location_visits:
            if act.location:
                location_freq[act.location].append(act)
        
        # Find recurring locations
        for location, visits in location_freq.items():
            if len(visits) >= self.MIN_PATTERN_OCCURRENCES:
                # Check for temporal pattern
                days = {v.day_of_week for v in visits if v.day_of_week is not None}
                hours = {v.hour_of_day for v in visits if v.hour_of_day is not None}
                
                # Calculate frequency
                timestamps = [v.timestamp for v in visits]
                timestamps.sort()
                if len(timestamps) > 1:
                    intervals = [(timestamps[i+1] - timestamps[i]).days 
                                for i in range(len(timestamps)-1)]
                    avg_interval = statistics.mean(intervals) if intervals else None
                else:
                    avg_interval = None
                
                pattern = BehavioralPattern(
                    pattern_id=f"pattern_loc_{location}",
                    pattern_type=PatternType.ROUTINE,
                    actor=analysis.target_actor,
                    activity_types={ActivityType.LOCATION_VISIT},
                    locations={location},
                    recurring_days=days,
                    recurring_hours=hours,
                    frequency_days=avg_interval,
                    activity_ids=[v.activity_id for v in visits],
                    occurrence_count=len(visits),
                    confidence=min(1.0, len(visits) / 10),
                    description=f"Regular visits to {location}"
                )
                
                # Calculate consistency
                if intervals:
                    std_dev = statistics.stdev(intervals) if len(intervals) > 1 else 0
                    mean_interval = statistics.mean(intervals)
                    pattern.consistency = 1.0 - min(1.0, std_dev / max(1, mean_interval))
                
                analysis.routine_patterns.append(pattern)
        
        # Detect meeting patterns
        meetings = by_type.get(ActivityType.MEETING, [])
        associate_meetings = defaultdict(list)
        
        for meeting in meetings:
            for associate in meeting.secondary_actors:
                associate_meetings[associate].append(meeting)
        
        for associate, meets in associate_meetings.items():
            if len(meets) >= self.MIN_PATTERN_OCCURRENCES:
                days = {m.day_of_week for m in meets if m.day_of_week is not None}
                
                pattern = BehavioralPattern(
                    pattern_id=f"pattern_meet_{associate}",
                    pattern_type=PatternType.ROUTINE,
                    actor=analysis.target_actor,
                    activity_types={ActivityType.MEETING},
                    activity_ids=[m.activity_id for m in meets],
                    occurrence_count=len(meets),
                    confidence=min(1.0, len(meets) / 5),
                    description=f"Regular meetings with {associate}"
                )
                
                if days:
                    pattern.recurring_days = days
                
                analysis.routine_patterns.append(pattern)
    
    def _detect_anomalies(
        self,
        activities: List[Activity],
        analysis: PatternAnalysis
    ) -> None:
        """Detect behavioral anomalies"""
        # Location anomalies (new locations)
        location_visits = [a for a in activities if a.activity_type == ActivityType.LOCATION_VISIT and a.location]
        
        if location_visits:
            location_counts = defaultdict(int)
            for visit in location_visits:
                location_counts[visit.location] += 1
            
            # Find rare locations
            total_visits = len(location_visits)
            for visit in location_visits:
                freq = location_counts[visit.location] / total_visits
                
                if freq < 0.1 and location_counts[visit.location] == 1:  # Less than 10%, only once
                    anomaly = Anomaly(
                        anomaly_id=f"anomaly_loc_{visit.activity_id}",
                        detection_date=visit.timestamp,
                        actor=analysis.target_actor,
                        anomaly_type="rare_location",
                        description=f"Unusual visit to {visit.location}",
                        observed_behavior=f"Visit to {visit.location}",
                        deviation_score=1.0 - freq,
                        related_activities=[visit.activity_id],
                        risk_level="moderate"
                    )
                    analysis.anomalies_detected.append(anomaly)
        
        # Temporal anomalies (unusual times)
        hour_counts = defaultdict(int)
        for act in activities:
            if act.hour_of_day is not None:
                hour_counts[act.hour_of_day] += 1
        
        if hour_counts:
            total_acts = sum(hour_counts.values())
            for act in activities:
                if act.hour_of_day is not None:
                    hour_freq = hour_counts[act.hour_of_day] / total_acts
                    
                    # Activity during unusual hours (late night/early morning)
                    if hour_freq < 0.05 and act.hour_of_day in [0, 1, 2, 3, 4, 5]:
                        anomaly = Anomaly(
                            anomaly_id=f"anomaly_time_{act.activity_id}",
                            detection_date=act.timestamp,
                            actor=analysis.target_actor,
                            anomaly_type="unusual_time",
                            description=f"Activity at unusual hour ({act.hour_of_day:02d}:00)",
                            observed_behavior=f"{act.activity_type.value} at {act.hour_of_day:02d}:00",
                            deviation_score=1.0 - hour_freq,
                            related_activities=[act.activity_id],
                            risk_level="low"
                        )
                        analysis.anomalies_detected.append(anomaly)
    
    def _build_pattern_of_life(
        self,
        activities: List[Activity],
        analysis: PatternAnalysis
    ) -> None:
        """Build pattern-of-life summary"""
        # Location frequency
        location_counts = defaultdict(int)
        for act in activities:
            if act.location:
                location_counts[act.location] += 1
        
        analysis.common_locations = sorted(
            location_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # Associate frequency
        associate_counts = defaultdict(int)
        for act in activities:
            for assoc in act.secondary_actors:
                associate_counts[assoc] += 1
        
        analysis.common_associates = sorted(
            associate_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # Activity type distribution
        for act in activities:
            analysis.activity_distribution[act.activity_type] = \
                analysis.activity_distribution.get(act.activity_type, 0) + 1
        
        # Most active days/hours
        day_counts = defaultdict(int)
        hour_counts = defaultdict(int)
        
        for act in activities:
            if act.day_of_week is not None:
                day_counts[act.day_of_week] += 1
            if act.hour_of_day is not None:
                hour_counts[act.hour_of_day] += 1
        
        if day_counts:
            analysis.most_active_days = sorted(
                day_counts.keys(),
                key=lambda d: day_counts[d],
                reverse=True
            )[:3]
        
        if hour_counts:
            analysis.most_active_hours = sorted(
                hour_counts.keys(),
                key=lambda h: hour_counts[h],
                reverse=True
            )[:5]
    
    def _detect_surveillance_indicators(
        self,
        target_actor: str,
        analysis: PatternAnalysis
    ) -> None:
        """Detect indicators of surveillance"""
        # Find encounters with same people across different locations
        encounters = defaultdict(list)  # person -> [(activity, location)]
        
        for act in self.activities.values():
            if target_actor in [act.primary_actor] + act.secondary_actors:
                for person in [act.primary_actor] + act.secondary_actors:
                    if person != target_actor:
                        encounters[person].append((act, act.location))
        
        # Check for repeated encounters
        for person, encounter_list in encounters.items():
            unique_locations = {loc for _, loc in encounter_list if loc}
            
            if len(encounter_list) >= self.REPEATED_ENCOUNTER_THRESHOLD and len(unique_locations) > 1:
                analysis.surveillance_indicators.append((
                    SurveillanceIndicator.REPEATED_ENCOUNTERS,
                    f"{person} encountered {len(encounter_list)} times across {len(unique_locations)} locations"
                ))
    
    def _detect_surveillance_teams(
        self,
        target_actor: str,
        analysis: PatternAnalysis
    ) -> None:
        """Detect coordinated surveillance teams"""
        # Get all activities involving target
        target_activities = [
            a for a in self.activities.values()
            if target_actor in [a.primary_actor] + a.secondary_actors
        ]
        
        # Group by time windows
        time_sorted = sorted(target_activities, key=lambda a: a.timestamp)
        
        # Find people appearing in coordination
        coordinated_appearances = defaultdict(list)
        
        for i, act1 in enumerate(time_sorted):
            window_end = act1.timestamp + timedelta(hours=self.COORDINATION_TIME_WINDOW_HOURS)
            
            # Find activities in time window
            for act2 in time_sorted[i+1:]:
                if act2.timestamp > window_end:
                    break
                
                # Check for different people appearing near same time
                people1 = set([act1.primary_actor] + act1.secondary_actors) - {target_actor}
                people2 = set([act2.primary_actor] + act2.secondary_actors) - {target_actor}
                
                common = people1 & people2
                for person in common:
                    coordinated_appearances[person].append((act1.activity_id, act2.activity_id))
        
        # Identify potential teams
        if coordinated_appearances:
            # Find groups with high coordination
            high_coord = {p: coords for p, coords in coordinated_appearances.items() if len(coords) >= 2}
            
            if high_coord:
                team = SurveillanceTeam(
                    team_id="team_001",
                    detection_date=datetime.now(),
                    suspected_members=list(high_coord.keys()),
                    target_actor=target_actor,
                    coordination_indicators=[SurveillanceIndicator.COORDINATED_MOVEMENT],
                    confidence=min(1.0, len(high_coord) / 5),
                    team_size_estimate=len(high_coord)
                )
                
                analysis.suspected_surveillance_teams.append(team)
                analysis.surveillance_indicators.append((
                    SurveillanceIndicator.COORDINATED_MOVEMENT,
                    f"Detected {len(high_coord)} individuals with coordinated appearances"
                ))
    
    def _calculate_surveillance_risk(self, analysis: PatternAnalysis) -> float:
        """Calculate surveillance risk score"""
        risk = 0.0
        
        # Surveillance indicators
        if analysis.surveillance_indicators:
            risk += min(0.40, len(analysis.surveillance_indicators) * 0.10)
        
        # Surveillance teams
        if analysis.suspected_surveillance_teams:
            risk += min(0.40, len(analysis.suspected_surveillance_teams) * 0.20)
        
        # Repeated encounters
        repeated = sum(1 for ind, _ in analysis.surveillance_indicators 
                      if ind == SurveillanceIndicator.REPEATED_ENCOUNTERS)
        if repeated:
            risk += min(0.30, repeated * 0.10)
        
        return min(1.0, risk)
    
    def _calculate_predictability(self, activities: List[Activity]) -> float:
        """Calculate how predictable the behavior pattern is"""
        if not activities:
            return 0.0
        
        score = 0.0
        
        # Location predictability
        locations = [a.location for a in activities if a.location]
        if locations:
            unique_locs = len(set(locations))
            total_locs = len(locations)
            location_entropy = unique_locs / total_locs
            score += (1.0 - location_entropy) * 0.4  # Lower entropy = more predictable
        
        # Temporal predictability
        hours = [a.hour_of_day for a in activities if a.hour_of_day is not None]
        if hours:
            unique_hours = len(set(hours))
            hour_entropy = unique_hours / 24
            score += (1.0 - hour_entropy) * 0.3
        
        # Activity type predictability
        types = [a.activity_type for a in activities]
        if types:
            unique_types = len(set(types))
            type_entropy = unique_types / len(ActivityType)
            score += (1.0 - type_entropy) * 0.3
        
        return min(1.0, score)
    
    def _generate_recommendations(self, analysis: PatternAnalysis) -> None:
        """Generate security recommendations"""
        # High predictability warning
        if analysis.predictability_score > 0.7:
            analysis.recommendations.append(
                f"HIGH PREDICTABILITY ({analysis.predictability_score:.0%}) - Vary routes, times, and locations"
            )
        
        # Surveillance risk
        if analysis.surveillance_risk > 0.5:
            analysis.recommendations.append(
                f"SURVEILLANCE RISK ({analysis.surveillance_risk:.0%}) - Implement counter-surveillance measures"
            )
        
        # Repeated encounters
        repeated = [desc for ind, desc in analysis.surveillance_indicators 
                   if ind == SurveillanceIndicator.REPEATED_ENCOUNTERS]
        if repeated:
            analysis.recommendations.append(
                f"WARNING: {len(repeated)} repeated encounters detected - possible surveillance"
            )
        
        # Surveillance teams
        if analysis.suspected_surveillance_teams:
            analysis.recommendations.append(
                f"CRITICAL: {len(analysis.suspected_surveillance_teams)} surveillance team(s) detected - "
                f"immediate counter-surveillance required"
            )
        
        # Pattern variation
        if analysis.routine_patterns:
            analysis.recommendations.append(
                f"{len(analysis.routine_patterns)} routine patterns detected - consider route variation"
            )
    
    def get_activity(self, activity_id: str) -> Optional[Activity]:
        """Get activity by ID"""
        return self.activities.get(activity_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_activities": len(self.activities),
            "analyses_performed": self.analysis_count,
            "unique_actors": len(set(a.primary_actor for a in self.activities.values())),
            "unique_locations": len(set(a.location for a in self.activities.values() if a.location))
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("SURVEILLANCE PATTERN ANALYZER - Test Case")
    print("Pattern-of-Life Analysis for Surveillance Detection")
    print("=" * 80)
    
    analyzer = SurveillancePatternAnalyzer()
    
    # Simulate target's routine activities
    target = "John Smith"
    
    # Regular commute pattern
    for week in range(4):  # 4 weeks
        for day in range(5):  # Monday-Friday
            # Morning commute
            analyzer.add_activity(Activity(
                activity_id=f"commute_morning_w{week}_d{day}",
                timestamp=datetime(2024, 11, 1 + week*7 + day, 8, 0),
                activity_type=ActivityType.LOCATION_VISIT,
                location="Coffee Shop Downtown",
                primary_actor=target,
                duration_minutes=15
            ))
            
            # Work
            analyzer.add_activity(Activity(
                activity_id=f"work_w{week}_d{day}",
                timestamp=datetime(2024, 11, 1 + week*7 + day, 9, 0),
                activity_type=ActivityType.LOCATION_VISIT,
                location="Office Building",
                primary_actor=target,
                duration_minutes=480
            ))
    
    # Regular lunch meetings
    for week in range(3):
        analyzer.add_activity(Activity(
            activity_id=f"lunch_colleague_w{week}",
            timestamp=datetime(2024, 11, 1 + week*7 + 2, 12, 30),  # Wednesdays
            activity_type=ActivityType.MEETING,
            location="Italian Restaurant",
            primary_actor=target,
            secondary_actors=["Sarah Johnson"],
            duration_minutes=60
        ))
    
    # Add surveillance indicators - repeated encounters with same person
    surveillance_actor = "Michael Chen"
    for week in range(3):
        for day in [1, 3]:  # Tuesday, Thursday
            analyzer.add_activity(Activity(
                activity_id=f"encounter_w{week}_d{day}",
                timestamp=datetime(2024, 11, 1 + week*7 + day, 8, 5),
                activity_type=ActivityType.LOCATION_VISIT,
                location="Coffee Shop Downtown" if day == 1 else "Office Building Lobby",
                primary_actor=target,
                secondary_actors=[surveillance_actor],
                duration_minutes=5
            ))
    
    # Add coordinated surveillance team
    team_members = ["Agent Alpha", "Agent Bravo", "Agent Charlie"]
    surveillance_date = datetime(2024, 11, 20, 17, 0)
    
    for i, member in enumerate(team_members):
        analyzer.add_activity(Activity(
            activity_id=f"surveillance_team_{i}",
            timestamp=surveillance_date + timedelta(minutes=i*5),
            activity_type=ActivityType.LOCATION_VISIT,
            location="Office Building Exit",
            primary_actor=target,
            secondary_actors=[member],
            duration_minutes=2
        ))
    
    # Add anomaly - unusual late-night activity
    analyzer.add_activity(Activity(
        activity_id="anomaly_late_night",
        timestamp=datetime(2024, 11, 22, 2, 30),
        activity_type=ActivityType.LOCATION_VISIT,
        location="Industrial District Warehouse",
        primary_actor=target,
        duration_minutes=30
    ))
    
    # Analyze patterns
    print("\n" + "=" * 80)
    print("PATTERN ANALYSIS")
    print("=" * 80)
    
    analysis = analyzer.analyze_patterns(target)
    
    print(f"\nTarget: {analysis.target_actor}")
    print(f"Analysis Period: {analysis.analysis_start_date.strftime('%Y-%m-%d')} to "
          f"{analysis.analysis_end_date.strftime('%Y-%m-%d')}")
    print(f"Total Activities: {analysis.total_activities}")
    
    print(f"\nPattern-of-Life Summary:")
    print(f"  Common Locations:")
    for loc, count in analysis.common_locations[:5]:
        print(f"    • {loc}: {count} visits")
    
    print(f"  Common Associates:")
    for person, count in analysis.common_associates[:5]:
        print(f"    • {person}: {count} interactions")
    
    print(f"  Most Active Days: {[['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][d] for d in analysis.most_active_days]}")
    print(f"  Most Active Hours: {[f'{h:02d}:00' for h in analysis.most_active_hours]}")
    
    print(f"\nRoutine Patterns Detected: {len(analysis.routine_patterns)}")
    for pattern in analysis.routine_patterns:
        print(f"  • {pattern.description}")
        print(f"    Occurrences: {pattern.occurrence_count}, Confidence: {pattern.confidence:.0%}, "
              f"Consistency: {pattern.consistency:.0%}")
    
    print(f"\nAnomalies Detected: {len(analysis.anomalies_detected)}")
    for anomaly in analysis.anomalies_detected:
        print(f"  • [{anomaly.anomaly_type}] {anomaly.description}")
        print(f"    Risk Level: {anomaly.risk_level}, Deviation: {anomaly.deviation_score:.0%}")
    
    print(f"\nSurveillance Indicators: {len(analysis.surveillance_indicators)}")
    for indicator, description in analysis.surveillance_indicators:
        print(f"  • [{indicator.value}] {description}")
    
    print(f"\nSuspected Surveillance Teams: {len(analysis.suspected_surveillance_teams)}")
    for team in analysis.suspected_surveillance_teams:
        print(f"  • Team {team.team_id}:")
        print(f"    Members: {', '.join(team.suspected_members)}")
        print(f"    Confidence: {team.confidence:.0%}")
        print(f"    Size Estimate: {team.team_size_estimate}")
    
    print(f"\nRisk Assessment:")
    print(f"  Surveillance Risk: {analysis.surveillance_risk:.0%}")
    print(f"  Predictability Score: {analysis.predictability_score:.0%}")
    
    risk_level = "CRITICAL" if analysis.surveillance_risk > 0.7 else \
                 "HIGH" if analysis.surveillance_risk > 0.5 else \
                 "MODERATE" if analysis.surveillance_risk > 0.3 else "LOW"
    print(f"  Overall Risk: {risk_level}")
    
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"  {i}. {rec}")
    
    print("\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    stats = analyzer.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Surveillance Pattern Analyzer: OPERATIONAL")
