"""
Witness Interview Module
========================

Witness management, interview analysis, statement consistency checking,
and timeline validation for fire investigations.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
from uuid import uuid4


class WitnessType(Enum):
    """Types of witnesses"""
    EYEWITNESS = "eyewitness"  # Saw fire/smoke
    REPORTING_PARTY = "reporting_party"  # Called 911
    RESIDENT = "resident"  # Lives/works at location
    FIREFIGHTER = "firefighter"
    NEIGHBOR = "neighbor"
    PASSERBY = "passerby"
    EXPERT = "expert"  # Technical witness
    OTHER = "other"


class StatementReliability(Enum):
    """Statement reliability rating"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    QUESTIONABLE = "questionable"


@dataclass
class WitnessStatement:
    """Individual witness statement"""
    statement_id: str = field(default_factory=lambda: str(uuid4()))
    witness_id: str = ""
    interview_date: datetime = field(default_factory=datetime.now)
    interviewer: str = ""
    
    # Statement content
    narrative: str = ""
    key_observations: List[str] = field(default_factory=list)
    timeline_events: List[Dict[str, Any]] = field(default_factory=list)
    
    # Fire observations
    smoke_color: str = ""
    flame_color: str = ""
    smell_noted: str = ""
    sounds_heard: List[str] = field(default_factory=list)
    
    # Reliability factors
    reliability: StatementReliability = StatementReliability.MEDIUM
    reliability_factors: List[str] = field(default_factory=list)
    
    # Corroboration
    corroborated_by: List[str] = field(default_factory=list)
    contradicted_by: List[str] = field(default_factory=list)
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Witness:
    """Witness information"""
    witness_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    witness_type: WitnessType = WitnessType.OTHER
    contact_info: Dict[str, str] = field(default_factory=dict)
    
    # Location and timing
    location_at_time: str = ""
    distance_from_scene: float = 0.0  # meters
    first_aware_time: Optional[datetime] = None
    
    # Statements
    statements: List[WitnessStatement] = field(default_factory=list)
    
    # Credibility factors
    relationship_to_property: str = ""  # Owner, tenant, employee, none
    potential_bias: str = ""
    criminal_history: bool = False
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TimelineEvent:
    """Event in fire timeline"""
    timestamp: datetime
    event_type: str
    description: str
    source: str  # Witness ID, physical evidence, etc.
    event_id: str = field(default_factory=lambda: str(uuid4()))
    confidence: float = 0.5  # 0.0-1.0
    corroborated: bool = False


class WitnessManager:
    """Manage witnesses and statements"""
    
    def __init__(self, case_number: str):
        self.case_number = case_number
        self.witnesses: Dict[str, Witness] = {}
        self.statements: Dict[str, WitnessStatement] = {}
        self.timeline_events: List[TimelineEvent] = []
        
    def add_witness(
        self,
        name: str,
        witness_type: WitnessType,
        location_at_time: str = ""
    ) -> Witness:
        """Add witness to case"""
        witness = Witness(
            name=name,
            witness_type=witness_type,
            location_at_time=location_at_time
        )
        
        self.witnesses[witness.witness_id] = witness
        return witness
    
    def record_statement(
        self,
        witness_id: str,
        narrative: str,
        interviewer: str,
        key_observations: List[str] = None
    ) -> Optional[WitnessStatement]:
        """Record witness statement"""
        if witness_id not in self.witnesses:
            return None
        
        statement = WitnessStatement(
            witness_id=witness_id,
            interviewer=interviewer,
            narrative=narrative,
            key_observations=key_observations or []
        )
        
        witness = self.witnesses[witness_id]
        witness.statements.append(statement)
        self.statements[statement.statement_id] = statement
        
        return statement
    
    def add_timeline_event(
        self,
        statement_id: str,
        event_type: str,
        description: str,
        time_estimate: datetime
    ) -> None:
        """Add timeline event from statement"""
        if statement_id not in self.statements:
            return
        
        statement = self.statements[statement_id]
        
        event = {
            "time": time_estimate,
            "type": event_type,
            "description": description
        }
        
        statement.timeline_events.append(event)
        
        # Add to master timeline
        timeline_event = TimelineEvent(
            timestamp=time_estimate,
            event_type=event_type,
            description=description,
            source=statement_id
        )
        self.timeline_events.append(timeline_event)
    
    def get_statements_by_witness(self, witness_id: str) -> List[WitnessStatement]:
        """Get all statements from witness"""
        if witness_id not in self.witnesses:
            return []
        
        return self.witnesses[witness_id].statements
    
    def get_eyewitnesses(self) -> List[Witness]:
        """Get all eyewitnesses"""
        return [
            w for w in self.witnesses.values()
            if w.witness_type == WitnessType.EYEWITNESS
        ]
    
    def generate_witness_summary(self) -> Dict[str, Any]:
        """Generate witness summary"""
        return {
            "total_witnesses": len(self.witnesses),
            "total_statements": len(self.statements),
            "by_type": {
                wtype.value: sum(
                    1 for w in self.witnesses.values()
                    if w.witness_type == wtype
                )
                for wtype in WitnessType
            },
            "eyewitness_count": len(self.get_eyewitnesses())
        }


class InterviewAnalyzer:
    """Analyze witness interviews"""
    
    @staticmethod
    def assess_reliability(
        statement: WitnessStatement,
        witness: Witness
    ) -> Tuple[StatementReliability, List[str]]:
        """Assess statement reliability"""
        factors = []
        score = 0
        
        # Positive factors
        if witness.witness_type == WitnessType.EYEWITNESS:
            score += 2
            factors.append("Direct eyewitness")
        
        if witness.distance_from_scene < 50:  # Within 50 meters
            score += 1
            factors.append("Close proximity to scene")
        
        if len(statement.corroborated_by) > 0:
            score += 2
            factors.append(f"Corroborated by {len(statement.corroborated_by)} other(s)")
        
        # Negative factors
        if witness.potential_bias:
            score -= 2
            factors.append(f"Potential bias: {witness.potential_bias}")
        
        if witness.criminal_history:
            score -= 1
            factors.append("Criminal history noted")
        
        if len(statement.contradicted_by) > 0:
            score -= 2
            factors.append(f"Contradicted by {len(statement.contradicted_by)} other(s)")
        
        # Determine reliability
        if score >= 3:
            reliability = StatementReliability.HIGH
        elif score >= 0:
            reliability = StatementReliability.MEDIUM
        elif score >= -2:
            reliability = StatementReliability.LOW
        else:
            reliability = StatementReliability.QUESTIONABLE
        
        return reliability, factors
    
    @staticmethod
    def extract_fire_indicators(statement: WitnessStatement) -> Dict[str, Any]:
        """Extract fire indicators from statement"""
        indicators = {
            "smoke_color": statement.smoke_color,
            "flame_color": statement.flame_color,
            "smell": statement.smell_noted,
            "sounds": statement.sounds_heard,
            "interpretations": []
        }
        
        # Interpret smoke color
        if statement.smoke_color:
            color = statement.smoke_color.lower()
            if "black" in color or "dark" in color:
                indicators["interpretations"].append("Black smoke suggests incomplete combustion")
            elif "white" in color or "light" in color:
                indicators["interpretations"].append("Light smoke may indicate early stage fire")
        
        # Interpret flame color
        if statement.flame_color:
            color = statement.flame_color.lower()
            if "blue" in color:
                indicators["interpretations"].append("Blue flames suggest gas fire")
            elif "orange" in color or "red" in color:
                indicators["interpretations"].append("Orange/red flames typical of structure fire")
        
        # Interpret smells
        if statement.smell_noted:
            smell = statement.smell_noted.lower()
            if "gasoline" in smell or "petroleum" in smell:
                indicators["interpretations"].append("Petroleum odor - possible accelerant")
        
        return indicators


class StatementConsistencyChecker:
    """Check consistency across statements"""
    
    def __init__(self):
        self.statements: List[WitnessStatement] = []
        
    def add_statement(self, statement: WitnessStatement) -> None:
        """Add statement for comparison"""
        self.statements.append(statement)
    
    def compare_observations(
        self,
        observation_type: str
    ) -> Dict[str, Any]:
        """Compare specific observation across statements"""
        observations = []
        
        for statement in self.statements:
            if observation_type == "smoke_color":
                if statement.smoke_color:
                    observations.append(statement.smoke_color)
            elif observation_type == "flame_color":
                if statement.flame_color:
                    observations.append(statement.flame_color)
            elif observation_type == "smell":
                if statement.smell_noted:
                    observations.append(statement.smell_noted)
        
        # Count unique values
        unique_observations = set(observations)
        
        return {
            "observation_type": observation_type,
            "total_statements": len(observations),
            "unique_values": list(unique_observations),
            "consistent": len(unique_observations) <= 1,
            "consistency_score": 1.0 / len(unique_observations) if unique_observations else 0
        }
    
    def find_contradictions(self) -> List[Dict[str, Any]]:
        """Find contradicting statements"""
        contradictions = []
        
        # Compare smoke color
        smoke_analysis = self.compare_observations("smoke_color")
        if not smoke_analysis["consistent"] and len(smoke_analysis["unique_values"]) > 1:
            contradictions.append({
                "type": "smoke_color",
                "values": smoke_analysis["unique_values"],
                "severity": "MINOR"
            })
        
        # Compare flame color
        flame_analysis = self.compare_observations("flame_color")
        if not flame_analysis["consistent"] and len(flame_analysis["unique_values"]) > 1:
            contradictions.append({
                "type": "flame_color",
                "values": flame_analysis["unique_values"],
                "severity": "MINOR"
            })
        
        return contradictions
    
    def calculate_overall_consistency(self) -> float:
        """Calculate overall consistency score"""
        if len(self.statements) < 2:
            return 1.0
        
        # Compare multiple aspects
        smoke_score = self.compare_observations("smoke_color")["consistency_score"]
        flame_score = self.compare_observations("flame_color")["consistency_score"]
        smell_score = self.compare_observations("smell")["consistency_score"]
        
        # Average scores
        scores = [s for s in [smoke_score, flame_score, smell_score] if s > 0]
        return sum(scores) / len(scores) if scores else 0.5


class TimelineValidator:
    """Validate and reconcile timeline"""
    
    def __init__(self):
        self.events: List[TimelineEvent] = []
        
    def add_event(self, event: TimelineEvent) -> None:
        """Add event to timeline"""
        self.events.append(event)
    
    def sort_timeline(self) -> List[TimelineEvent]:
        """Sort events chronologically"""
        return sorted(self.events, key=lambda e: e.timestamp)
    
    def find_conflicts(self, tolerance_minutes: int = 5) -> List[Dict[str, Any]]:
        """Find conflicting timeline events"""
        conflicts = []
        sorted_events = self.sort_timeline()
        
        for i in range(len(sorted_events) - 1):
            event1 = sorted_events[i]
            event2 = sorted_events[i + 1]
            
            # Check if events are too close together
            time_diff = abs((event2.timestamp - event1.timestamp).total_seconds() / 60)
            
            if time_diff < tolerance_minutes and event1.event_type != event2.event_type:
                conflicts.append({
                    "event1": event1.description,
                    "event2": event2.description,
                    "time_difference_minutes": time_diff,
                    "sources": [event1.source, event2.source]
                })
        
        return conflicts
    
    def calculate_fire_duration(
        self,
        ignition_time: datetime,
        suppression_time: datetime
    ) -> timedelta:
        """Calculate fire duration"""
        return suppression_time - ignition_time
    
    def generate_timeline_report(self) -> Dict[str, Any]:
        """Generate timeline analysis report"""
        sorted_events = self.sort_timeline()
        
        if not sorted_events:
            return {"event_count": 0}
        
        return {
            "event_count": len(sorted_events),
            "earliest_event": {
                "time": sorted_events[0].timestamp,
                "description": sorted_events[0].description
            },
            "latest_event": {
                "time": sorted_events[-1].timestamp,
                "description": sorted_events[-1].description
            },
            "total_duration": sorted_events[-1].timestamp - sorted_events[0].timestamp,
            "conflicts": len(self.find_conflicts())
        }
