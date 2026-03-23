"""
Police Legitimacy - Community Policing Module

Implements community policing strategies, partnership programs, citizen engagement,
and community feedback mechanisms.

Classes:
    - CommunityProgram: Community policing programs
    - CitizenEngagement: Citizen participation tracking
    - PartnershipBuilding: Community-police partnerships
    - CommunityFeedback: Feedback and satisfaction tracking
    - NeighborhoodWatch: Neighborhood watch programs
    
Enumerations:
    - ProgramType: Youth, education, crime prevention, etc.
    - PartnershipLevel: Informal, formal, strategic
    - FeedbackChannel: Survey, meeting, hotline, social media
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict


class ProgramType(Enum):
    """Types of community policing programs"""
    YOUTH_ENGAGEMENT = "youth_engagement"  # Youth programs
    CRIME_PREVENTION = "crime_prevention"  # Prevention initiatives
    NEIGHBORHOOD_WATCH = "neighborhood_watch"  # Watch programs
    COMMUNITY_EDUCATION = "community_education"  # Educational programs
    FOOT_PATROL = "foot_patrol"  # Walking beats
    COMMUNITY_MEETING = "community_meeting"  # Regular meetings
    PROBLEM_SOLVING = "problem_solving"  # Problem-oriented policing
    MENTORSHIP = "mentorship"  # Youth mentorship
    CULTURAL_LIAISON = "cultural_liaison"  # Cultural bridge programs
    VICTIM_SUPPORT = "victim_support"  # Victim services


class PartnershipLevel(Enum):
    """Levels of community partnerships"""
    INFORMAL = "informal"  # Ad-hoc collaboration
    FORMAL = "formal"  # Structured partnership
    STRATEGIC = "strategic"  # Long-term strategic alliance
    INTEGRATED = "integrated"  # Fully integrated operations


class FeedbackChannel(Enum):
    """Channels for community feedback"""
    SURVEY = "survey"  # Written/online surveys
    TOWN_HALL = "town_hall"  # Town hall meetings
    HOTLINE = "hotline"  # Phone hotline
    SOCIAL_MEDIA = "social_media"  # Social media platforms
    EMAIL = "email"  # Email feedback
    IN_PERSON = "in_person"  # Face-to-face
    COMPLAINT_SYSTEM = "complaint_system"  # Formal complaints
    FOCUS_GROUP = "focus_group"  # Focus group discussions


class ProgramStatus(Enum):
    """Status of community programs"""
    PLANNING = "planning"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class CommunityProgram:
    """Community policing program"""
    program_id: str
    program_name: str
    program_type: ProgramType
    start_date: datetime
    end_date: Optional[datetime] = None
    
    coordinator: str = ""
    location: str = ""
    target_population: str = ""  # Youth, elderly, general, etc.
    budget: Optional[float] = None
    
    participants: List[str] = field(default_factory=list)
    officers_assigned: List[str] = field(default_factory=list)
    community_partners: List[str] = field(default_factory=list)
    
    activities: List[str] = field(default_factory=list)
    outcomes: List[str] = field(default_factory=list)
    
    status: ProgramStatus = ProgramStatus.PLANNING
    participation_count: int = 0
    satisfaction_rating: Optional[float] = None  # 1-5
    
    crime_impact: Optional[str] = None  # Crime reduction observed
    community_impact: Optional[str] = None  # Community benefit
    
    def assign_officer(self, officer_name: str, role: str) -> None:
        """Assign officer to program"""
        self.officers_assigned.append(f"{officer_name} ({role})")
    
    def add_partner(self, partner_name: str, contribution: str) -> None:
        """Add community partner"""
        self.community_partners.append(f"{partner_name}: {contribution}")
    
    def log_activity(self, activity: str, date: datetime, attendance: int) -> None:
        """Log program activity"""
        self.activities.append(f"{date.date()}: {activity} ({attendance} attendees)")
        self.participation_count += attendance
    
    def record_outcome(self, outcome: str) -> None:
        """Record program outcome"""
        self.outcomes.append(outcome)
    
    def evaluate_program(self, satisfaction: float, crime_impact: str,
                        community_impact: str) -> None:
        """Evaluate program effectiveness"""
        self.satisfaction_rating = satisfaction
        self.crime_impact = crime_impact
        self.community_impact = community_impact
    
    def complete_program(self) -> None:
        """Mark program as completed"""
        self.status = ProgramStatus.COMPLETED
        self.end_date = datetime.now()


@dataclass
class CitizenEngagement:
    """Citizen participation and engagement tracking"""
    citizen_name: str
    contact_info: str
    community: str
    
    engagement_history: List[Dict[str, any]] = field(default_factory=list)
    programs_participated: List[str] = field(default_factory=list)
    feedback_provided: List[str] = field(default_factory=list)
    
    volunteer_hours: float = 0.0
    engagement_level: str = "low"  # low, moderate, high, champion
    satisfaction_score: Optional[float] = None
    
    def log_engagement(self, event_type: str, description: str, date: datetime) -> None:
        """Log engagement event"""
        engagement = {
            "type": event_type,
            "description": description,
            "date": date.isoformat()
        }
        self.engagement_history.append(engagement)
    
    def join_program(self, program_id: str, program_name: str) -> None:
        """Record program participation"""
        self.programs_participated.append(f"{program_id}: {program_name}")
    
    def provide_feedback(self, feedback: str, channel: FeedbackChannel) -> None:
        """Record citizen feedback"""
        self.feedback_provided.append(f"[{channel.value}] {feedback}")
    
    def log_volunteer_hours(self, hours: float, activity: str) -> None:
        """Log volunteer time"""
        self.volunteer_hours += hours
        self.log_engagement("volunteer", f"{hours}h - {activity}", datetime.now())
    
    def assess_engagement(self) -> str:
        """Assess engagement level"""
        total_engagements = len(self.engagement_history)
        
        if total_engagements >= 20 or self.volunteer_hours >= 40:
            self.engagement_level = "champion"
        elif total_engagements >= 10 or self.volunteer_hours >= 20:
            self.engagement_level = "high"
        elif total_engagements >= 5 or self.volunteer_hours >= 10:
            self.engagement_level = "moderate"
        else:
            self.engagement_level = "low"
        
        return self.engagement_level


@dataclass
class PartnershipBuilding:
    """Community-police partnership development"""
    partnership_id: str
    partner_organization: str
    partnership_level: PartnershipLevel
    established_date: datetime
    
    purpose: str = ""
    contact_person: str = ""
    police_liaison: str = ""
    
    joint_activities: List[str] = field(default_factory=list)
    resources_shared: List[str] = field(default_factory=list)
    challenges: List[str] = field(default_factory=list)
    successes: List[str] = field(default_factory=list)
    
    meetings_held: int = 0
    projects_completed: int = 0
    
    partnership_strength: str = "developing"  # developing, strong, excellent
    renewal_date: Optional[datetime] = None
    
    def conduct_meeting(self, topic: str, attendees: List[str], outcomes: str) -> None:
        """Record partnership meeting"""
        self.meetings_held += 1
        meeting = f"Meeting #{self.meetings_held}: {topic} - {outcomes}"
        self.joint_activities.append(meeting)
    
    def share_resource(self, resource: str, provider: str) -> None:
        """Record resource sharing"""
        self.resources_shared.append(f"{resource} (provided by {provider})")
    
    def identify_challenge(self, challenge: str) -> None:
        """Identify partnership challenge"""
        self.challenges.append(challenge)
    
    def record_success(self, success: str) -> None:
        """Record partnership success"""
        self.successes.append(success)
        self.projects_completed += 1
    
    def evaluate_partnership(self) -> str:
        """Evaluate partnership strength"""
        if self.projects_completed >= 5 and len(self.successes) > len(self.challenges):
            self.partnership_strength = "excellent"
        elif self.projects_completed >= 3:
            self.partnership_strength = "strong"
        else:
            self.partnership_strength = "developing"
        
        return self.partnership_strength
    
    def renew_partnership(self, duration_days: int) -> None:
        """Renew partnership"""
        from datetime import timedelta
        self.renewal_date = datetime.now() + timedelta(days=duration_days)


@dataclass
class CommunityFeedback:
    """Community feedback collection and analysis"""
    feedback_id: str
    community_id: str
    collection_date: datetime
    feedback_channel: FeedbackChannel
    
    feedback_items: List[Dict[str, str]] = field(default_factory=list)  # {category, feedback, sentiment}
    
    positive_count: int = 0
    negative_count: int = 0
    neutral_count: int = 0
    
    common_themes: List[str] = field(default_factory=list)
    action_items: List[str] = field(default_factory=list)
    responses_sent: int = 0
    
    def add_feedback(self, category: str, feedback: str, sentiment: str) -> None:
        """Add feedback item"""
        item = {
            "category": category,
            "feedback": feedback,
            "sentiment": sentiment,
            "date": datetime.now().isoformat()
        }
        self.feedback_items.append(item)
        
        # Update counts
        if sentiment == "positive":
            self.positive_count += 1
        elif sentiment == "negative":
            self.negative_count += 1
        else:
            self.neutral_count += 1
    
    def identify_theme(self, theme: str, frequency: int) -> None:
        """Identify common feedback theme"""
        self.common_themes.append(f"{theme} (mentioned {frequency} times)")
    
    def create_action_item(self, action: str, responsible_party: str) -> None:
        """Create action item from feedback"""
        self.action_items.append(f"{action} - Assigned to: {responsible_party}")
    
    def send_response(self, recipient: str, response: str) -> None:
        """Record feedback response"""
        self.responses_sent += 1
    
    def get_sentiment_ratio(self) -> Dict[str, float]:
        """Get sentiment distribution"""
        total = self.positive_count + self.negative_count + self.neutral_count
        if total == 0:
            return {"positive": 0, "negative": 0, "neutral": 0}
        
        return {
            "positive": (self.positive_count / total) * 100,
            "negative": (self.negative_count / total) * 100,
            "neutral": (self.neutral_count / total) * 100
        }


@dataclass
class NeighborhoodWatch:
    """Neighborhood watch program management"""
    watch_id: str
    neighborhood_name: str
    established_date: datetime
    
    coordinator: str = ""
    police_liaison: str = ""
    members: List[str] = field(default_factory=list)
    
    meetings: List[Dict[str, any]] = field(default_factory=list)
    incidents_reported: List[Dict[str, str]] = field(default_factory=list)
    patrols_conducted: int = 0
    
    crime_trends: List[str] = field(default_factory=list)
    prevention_activities: List[str] = field(default_factory=list)
    
    active_members: int = 0
    crime_reduction: Optional[float] = None  # Percentage reduction
    
    def add_member(self, name: str, contact: str, address: str) -> None:
        """Add watch member"""
        self.members.append(f"{name} ({contact}) - {address}")
        self.active_members = len(self.members)
    
    def schedule_meeting(self, date: datetime, location: str, agenda: str) -> None:
        """Schedule watch meeting"""
        meeting = {
            "date": date.isoformat(),
            "location": location,
            "agenda": agenda,
            "attendees": []
        }
        self.meetings.append(meeting)
    
    def report_incident(self, reporter: str, incident_type: str, description: str,
                       action_taken: str) -> None:
        """Report suspicious activity"""
        incident = {
            "reporter": reporter,
            "type": incident_type,
            "description": description,
            "action": action_taken,
            "date": datetime.now().isoformat()
        }
        self.incidents_reported.append(incident)
    
    def log_patrol(self, date: datetime, participants: List[str], observations: str) -> None:
        """Log neighborhood patrol"""
        self.patrols_conducted += 1
        patrol = f"Patrol #{self.patrols_conducted} ({date.date()}): {len(participants)} members - {observations}"
        self.prevention_activities.append(patrol)
    
    def analyze_crime_trend(self, trend: str) -> None:
        """Record crime trend observation"""
        self.crime_trends.append(f"{datetime.now().date()}: {trend}")
    
    def measure_impact(self, crime_reduction_pct: float) -> None:
        """Measure watch program impact"""
        self.crime_reduction = crime_reduction_pct


def create_community_program(program_name: str, program_type: ProgramType,
                             coordinator: str, location: str) -> CommunityProgram:
    """Helper function to create community program"""
    program_id = f"PROG-{datetime.now().strftime('%Y%m%d')}-{len(program_name):03d}"
    return CommunityProgram(
        program_id=program_id,
        program_name=program_name,
        program_type=program_type,
        start_date=datetime.now(),
        coordinator=coordinator,
        location=location
    )


def calculate_community_satisfaction(feedback_items: List[CommunityFeedback]) -> float:
    """Calculate overall community satisfaction from feedback"""
    if not feedback_items:
        return 0.0
    
    total_positive = sum(f.positive_count for f in feedback_items)
    total_negative = sum(f.negative_count for f in feedback_items)
    total_neutral = sum(f.neutral_count for f in feedback_items)
    
    total = total_positive + total_negative + total_neutral
    if total == 0:
        return 0.0
    
    # Weight: positive=1.0, neutral=0.5, negative=0.0
    weighted_score = (total_positive * 1.0 + total_neutral * 0.5) / total
    return weighted_score * 100
