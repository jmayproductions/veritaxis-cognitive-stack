"""
Agent Handling & Management
============================

Post-recruitment agent management, tasking, and performance monitoring.
Covers handler-agent relationships, meeting protocols, and operational security.

Based on CIA/FBI/MI6 agent handling procedures.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class AgentStatus(Enum):
    """Agent operational status"""
    ACTIVE = "active"  # Currently operational
    INACTIVE = "inactive"  # Temporarily not operational
    DORMANT = "dormant"  # Long-term inactive
    COMPROMISED = "compromised"  # Blown/detected
    DOUBLED = "doubled"  # Turned by adversary
    TERMINATED = "terminated"  # Relationship ended
    DECEASED = "deceased"  # Agent died


class AgentType(Enum):
    """Type of agent"""
    AGENT_IN_PLACE = "agent_in_place"  # Inside target organization
    ACCESS_AGENT = "access_agent"  # Provides access to targets
    PRINCIPAL_AGENT = "principal_agent"  # Manages sub-agents
    SUB_AGENT = "sub_agent"  # Recruited by principal agent
    DOUBLE_AGENT = "double_agent"  # Works for both sides
    WALK_IN = "walk_in"  # Volunteered services
    DEFECTOR = "defector"  # Left their country/organization


class SecurityLevel(Enum):
    """Information security classification"""
    TOP_SECRET = "top_secret"
    SECRET = "secret"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    UNCLASSIFIED = "unclassified"


class TaskPriority(Enum):
    """Task priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"
    OPPORTUNISTIC = "opportunistic"


class MeetingType(Enum):
    """Types of handler-agent meetings"""
    PERSONAL_MEETING = "personal_meeting"  # Face-to-face
    DEAD_DROP = "dead_drop"  # Via dead drop
    BRUSH_PASS = "brush_pass"  # Quick exchange
    SIGNAL_SITE = "signal_site"  # Signal only
    SAFE_HOUSE = "safe_house"  # Secure location
    TECHNICAL = "technical"  # Electronic communication


@dataclass
class Agent:
    """Agent profile and metadata"""
    agent_id: str = field(default_factory=lambda: str(uuid4()))
    cryptonym: str = ""  # Code name
    true_name: str = ""  # Real name (compartmented)
    
    # Status
    status: AgentStatus = AgentStatus.ACTIVE
    agent_type: AgentType = AgentType.AGENT_IN_PLACE
    recruitment_date: Optional[datetime] = None
    
    # Access and position
    employer: str = ""
    position: str = ""
    clearance_level: str = ""
    information_access: List[str] = field(default_factory=list)
    network_access: List[str] = field(default_factory=list)
    
    # Handler relationship
    handler_id: str = ""
    handler_cryptonym: str = ""
    last_contact: Optional[datetime] = None
    next_contact: Optional[datetime] = None
    
    # Motivation & compensation
    primary_motivation: str = ""  # MICE type
    monthly_compensation: float = 0.0
    bonus_payments: float = 0.0
    total_paid: float = 0.0
    
    # Performance
    intelligence_reports_submitted: int = 0
    tasks_completed: int = 0
    reliability_score: float = 0.5  # 0.0-1.0
    productivity_score: float = 0.5  # 0.0-1.0
    
    # Security
    compromise_risk: float = 0.3  # 0.0-1.0
    surveillance_detected: bool = False
    counterintelligence_interest: bool = False
    
    # Communication
    comm_plan: str = ""
    emergency_contact_method: str = ""
    signal_protocol: str = ""
    
    # Metadata
    notes: str = ""
    warnings: List[str] = field(default_factory=list)


@dataclass
class HandlerMeeting:
    """Handler-agent meeting record"""
    meeting_id: str = field(default_factory=lambda: str(uuid4()))
    agent_id: str = ""
    handler_id: str = ""
    
    # Meeting details
    meeting_type: MeetingType = MeetingType.PERSONAL_MEETING
    date: datetime = field(default_factory=datetime.now)
    location: str = ""
    duration_minutes: int = 0
    
    # Security
    surveillance_detected: bool = False
    security_concerns: List[str] = field(default_factory=list)
    cover_maintained: bool = True
    
    # Business conducted
    intelligence_received: List[str] = field(default_factory=list)
    tasks_assigned: List[str] = field(default_factory=list)
    compensation_paid: float = 0.0
    
    # Agent state
    agent_morale: str = "stable"  # high, stable, concerning, low
    agent_stress_level: str = "normal"  # low, normal, elevated, critical
    security_awareness: str = "good"  # excellent, good, adequate, poor
    
    # Follow-up
    next_meeting_planned: Optional[datetime] = None
    action_items: List[str] = field(default_factory=list)
    handler_assessment: str = ""


@dataclass
class TaskAssignment:
    """Intelligence collection task for agent"""
    task_id: str = field(default_factory=lambda: str(uuid4()))
    agent_id: str = ""
    
    # Task details
    task_description: str = ""
    priority: TaskPriority = TaskPriority.NORMAL
    classification: SecurityLevel = SecurityLevel.CONFIDENTIAL
    
    # Requirements
    specific_requirements: List[str] = field(default_factory=list)
    information_sought: List[str] = field(default_factory=list)
    deadline: Optional[datetime] = None
    
    # Status
    assigned_date: datetime = field(default_factory=datetime.now)
    status: str = "assigned"  # assigned, in_progress, completed, failed
    completion_date: Optional[datetime] = None
    
    # Results
    intelligence_provided: List[str] = field(default_factory=list)
    quality_rating: Optional[float] = None  # 0.0-1.0
    timeliness_rating: Optional[float] = None  # 0.0-1.0
    
    # Risk
    task_risk_level: str = "moderate"  # low, moderate, high, critical
    compromise_risk: float = 0.3


@dataclass
class AgentPerformance:
    """Agent performance metrics"""
    agent_id: str = ""
    evaluation_period: str = ""
    
    # Productivity
    tasks_assigned: int = 0
    tasks_completed: int = 0
    completion_rate: float = 0.0
    
    # Quality
    average_intelligence_quality: float = 0.0
    timeliness_score: float = 0.0
    accuracy_score: float = 0.0
    
    # Reliability
    missed_meetings: int = 0
    communication_responsiveness: float = 0.0
    security_protocol_adherence: float = 0.0
    
    # Value
    high_value_reports: int = 0
    unique_intelligence_provided: int = 0
    strategic_value_score: float = 0.0
    
    # Risk
    security_incidents: int = 0
    compromise_indicators: int = 0
    overall_risk_score: float = 0.0
    
    # Overall
    overall_performance_score: float = 0.0
    recommendation: str = ""  # continue, increase_tasking, reduce_tasking, terminate


class AgentHandler:
    """Manage agent handling operations"""
    
    def __init__(self, handler_id: str, handler_cryptonym: str):
        self.handler_id = handler_id
        self.handler_cryptonym = handler_cryptonym
        self.agents: Dict[str, Agent] = {}
        self.meetings: List[HandlerMeeting] = []
        self.tasks: Dict[str, TaskAssignment] = {}
    
    def add_agent(
        self,
        cryptonym: str,
        true_name: str,
        agent_type: AgentType,
        employer: str,
        position: str
    ) -> Agent:
        """Add newly recruited agent to handler's stable"""
        agent = Agent(
            cryptonym=cryptonym,
            true_name=true_name,
            agent_type=agent_type,
            employer=employer,
            position=position,
            handler_id=self.handler_id,
            handler_cryptonym=self.handler_cryptonym,
            recruitment_date=datetime.now()
        )
        
        self.agents[agent.agent_id] = agent
        return agent
    
    def schedule_meeting(
        self,
        agent_id: str,
        meeting_type: MeetingType,
        location: str,
        planned_date: datetime
    ) -> HandlerMeeting:
        """Schedule handler-agent meeting"""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not managed by this handler")
        
        meeting = HandlerMeeting(
            agent_id=agent_id,
            handler_id=self.handler_id,
            meeting_type=meeting_type,
            date=planned_date,
            location=location
        )
        
        # Update agent's next contact
        self.agents[agent_id].next_contact = planned_date
        
        return meeting
    
    def record_meeting(
        self,
        meeting: HandlerMeeting,
        intelligence_received: List[str],
        tasks_assigned: List[str],
        compensation_paid: float = 0.0
    ) -> None:
        """Record completed meeting"""
        meeting.intelligence_received = intelligence_received
        meeting.tasks_assigned = tasks_assigned
        meeting.compensation_paid = compensation_paid
        
        self.meetings.append(meeting)
        
        # Update agent metadata
        agent = self.agents[meeting.agent_id]
        agent.last_contact = meeting.date
        agent.intelligence_reports_submitted += len(intelligence_received)
        agent.total_paid += compensation_paid
        
        # Update reliability based on meeting attendance
        if meeting.date:
            agent.reliability_score = min(1.0, agent.reliability_score + 0.05)
    
    def assign_task(
        self,
        agent_id: str,
        task_description: str,
        priority: TaskPriority,
        deadline: Optional[datetime] = None
    ) -> TaskAssignment:
        """Assign intelligence collection task to agent"""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not found")
        
        task = TaskAssignment(
            agent_id=agent_id,
            task_description=task_description,
            priority=priority,
            deadline=deadline
        )
        
        self.tasks[task.task_id] = task
        return task
    
    def complete_task(
        self,
        task_id: str,
        intelligence_provided: List[str],
        quality_rating: float,
        timeliness_rating: float
    ) -> None:
        """Mark task as completed with performance ratings"""
        if task_id not in self.tasks:
            raise ValueError(f"Task {task_id} not found")
        
        task = self.tasks[task_id]
        task.status = "completed"
        task.completion_date = datetime.now()
        task.intelligence_provided = intelligence_provided
        task.quality_rating = quality_rating
        task.timeliness_rating = timeliness_rating
        
        # Update agent performance
        agent = self.agents[task.agent_id]
        agent.tasks_completed += 1
        
        # Update productivity score (rolling average)
        agent.productivity_score = (agent.productivity_score * 0.7) + (quality_rating * 0.3)
    
    def assess_agent_performance(
        self,
        agent_id: str,
        evaluation_period: str
    ) -> AgentPerformance:
        """Generate agent performance evaluation"""
        if agent_id not in self.agents:
            raise ValueError(f"Agent {agent_id} not found")
        
        agent = self.agents[agent_id]
        
        # Get tasks for this agent
        agent_tasks = [t for t in self.tasks.values() if t.agent_id == agent_id]
        completed_tasks = [t for t in agent_tasks if t.status == "completed"]
        
        performance = AgentPerformance(
            agent_id=agent_id,
            evaluation_period=evaluation_period
        )
        
        # Productivity
        performance.tasks_assigned = len(agent_tasks)
        performance.tasks_completed = len(completed_tasks)
        performance.completion_rate = (
            len(completed_tasks) / len(agent_tasks) if agent_tasks else 0.0
        )
        
        # Quality
        if completed_tasks:
            performance.average_intelligence_quality = sum(
                t.quality_rating for t in completed_tasks if t.quality_rating
            ) / len(completed_tasks)
            
            performance.timeliness_score = sum(
                t.timeliness_rating for t in completed_tasks if t.timeliness_rating
            ) / len(completed_tasks)
        
        # Reliability
        agent_meetings = [m for m in self.meetings if m.agent_id == agent_id]
        performance.missed_meetings = len([
            m for m in agent_meetings if not m.date
        ])
        performance.security_protocol_adherence = agent.reliability_score
        
        # Overall
        performance.overall_performance_score = (
            performance.completion_rate * 0.3 +
            performance.average_intelligence_quality * 0.4 +
            performance.timeliness_score * 0.2 +
            performance.security_protocol_adherence * 0.1
        )
        
        # Recommendation
        if performance.overall_performance_score > 0.75:
            performance.recommendation = "increase_tasking"
        elif performance.overall_performance_score > 0.5:
            performance.recommendation = "continue"
        elif performance.overall_performance_score > 0.3:
            performance.recommendation = "reduce_tasking"
        else:
            performance.recommendation = "terminate"
        
        return performance
    
    def assess_compromise_risk(self, agent_id: str) -> Dict[str, Any]:
        """Assess if agent may be compromised"""
        if agent_id not in self.agents:
            return {"error": "Agent not found"}
        
        agent = self.agents[agent_id]
        risk_factors = []
        risk_score = 0.0
        
        # Check for surveillance
        if agent.surveillance_detected:
            risk_factors.append("Surveillance detected")
            risk_score += 0.3
        
        # Check for counterintelligence interest
        if agent.counterintelligence_interest:
            risk_factors.append("Counterintelligence interest noted")
            risk_score += 0.4
        
        # Check meeting patterns
        agent_meetings = [m for m in self.meetings if m.agent_id == agent_id]
        recent_security_concerns = [
            m for m in agent_meetings[-5:] if m.security_concerns
        ]
        if len(recent_security_concerns) > 2:
            risk_factors.append("Multiple recent security concerns")
            risk_score += 0.2
        
        # Check performance anomalies
        if agent.reliability_score < 0.3:
            risk_factors.append("Reliability score dropped significantly")
            risk_score += 0.15
        
        # Overall assessment
        agent.compromise_risk = min(1.0, risk_score)
        
        return {
            "agent_id": agent_id,
            "cryptonym": agent.cryptonym,
            "compromise_risk": agent.compromise_risk,
            "risk_level": "CRITICAL" if risk_score > 0.7 else
                         "HIGH" if risk_score > 0.5 else
                         "MODERATE" if risk_score > 0.3 else "LOW",
            "risk_factors": risk_factors,
            "recommendation": "Terminate immediately" if risk_score > 0.7 else
                            "Reduce contact, increase security" if risk_score > 0.5 else
                            "Monitor closely" if risk_score > 0.3 else "Continue operations"
        }
    
    def get_handler_portfolio(self) -> Dict[str, Any]:
        """Get summary of handler's agent portfolio"""
        active_agents = [a for a in self.agents.values() if a.status == AgentStatus.ACTIVE]
        
        return {
            "handler_cryptonym": self.handler_cryptonym,
            "total_agents": len(self.agents),
            "active_agents": len(active_agents),
            "total_meetings": len(self.meetings),
            "total_tasks_assigned": len(self.tasks),
            "total_intelligence_reports": sum(a.intelligence_reports_submitted for a in active_agents),
            "average_agent_reliability": sum(a.reliability_score for a in active_agents) / len(active_agents) if active_agents else 0.0,
            "high_risk_agents": len([a for a in active_agents if a.compromise_risk > 0.5]),
            "agents_by_type": {
                agent_type.value: len([a for a in active_agents if a.agent_type == agent_type])
                for agent_type in AgentType
            }
        }
