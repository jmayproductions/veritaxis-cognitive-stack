"""
Angular Timeline Adapter - Module 185
Vertical responsive timeline for sequential events

Angular Timeline is designed for:
- Vertical timeline display
- Responsive design
- Side-by-side alternating layout
- Badge-based event markers

Adapted from angular-timeline (https://github.com/rpocklin/angular-timeline)
Original: Angular.js directive
Veritaxis Adaptation: Python

Author: Veritaxis Integration Team
Date: 2025-11-03
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum
import json
import uuid


class BadgeClass(Enum):
    """Badge styling classes"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    DANGER = "danger"
    PRIMARY = "primary"
    DEFAULT = "default"


class Side(Enum):
    """Timeline side for alternating layout"""
    LEFT = "left"
    RIGHT = "right"
    AUTO = "auto"  # Automatic alternating


@dataclass
class AngularTimelineEvent:
    """
    Individual event in vertical timeline
    Simple structure for chronological storytelling
    """
    # Core content
    title: str
    content: str
    date: datetime
    
    # Visual elements
    badgeClass: BadgeClass = BadgeClass.INFO
    badgeIconClass: str = ""  # Font Awesome or custom icon class
    footerContent: str = ""
    
    # Layout
    side: Side = Side.AUTO
    
    # Optional fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    tags: List[str] = field(default_factory=list)
    thumbnailUrl: str = ""
    
    def to_dict(self) -> Dict:
        """Export to timeline JSON format"""
        result = {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'date': self.date.isoformat(),
            'badgeClass': self.badgeClass.value,
            'side': self.side.value
        }
        
        if self.badgeIconClass:
            result['badgeIconClass'] = self.badgeIconClass
        if self.footerContent:
            result['footerContent'] = self.footerContent
        if self.tags:
            result['tags'] = self.tags
        if self.thumbnailUrl:
            result['thumbnailUrl'] = self.thumbnailUrl
        
        return result
    
    @staticmethod
    def from_dict(data: Dict) -> 'AngularTimelineEvent':
        """Load from JSON format"""
        return AngularTimelineEvent(
            id=data.get('id', str(uuid.uuid4())),
            title=data.get('title', ''),
            content=data.get('content', ''),
            date=datetime.fromisoformat(data.get('date', datetime.now().isoformat())),
            badgeClass=BadgeClass(data.get('badgeClass', 'info')),
            badgeIconClass=data.get('badgeIconClass', ''),
            footerContent=data.get('footerContent', ''),
            side=Side(data.get('side', 'auto')),
            tags=data.get('tags', []),
            thumbnailUrl=data.get('thumbnailUrl', '')
        )


@dataclass
class AngularTimeline:
    """
    Complete vertical timeline
    Container for chronologically ordered events
    """
    title: str
    events: List[AngularTimelineEvent] = field(default_factory=list)
    
    # Configuration
    alternating: bool = True  # Alternate sides
    reverseOrder: bool = False  # Newest first
    
    # Metadata
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    description: str = ""
    created: datetime = field(default_factory=datetime.now)
    
    def add_event(self, event: AngularTimelineEvent) -> 'AngularTimeline':
        """Add event to timeline"""
        self.events.append(event)
        return self
    
    def sort_events(self) -> None:
        """Sort events chronologically"""
        self.events.sort(
            key=lambda e: e.date,
            reverse=self.reverseOrder
        )
    
    def assign_sides(self) -> None:
        """
        Assign left/right sides to events for alternating layout
        Only affects events with side=AUTO
        """
        if not self.alternating:
            # All on right side
            for event in self.events:
                if event.side == Side.AUTO:
                    event.side = Side.RIGHT
        else:
            # Alternate sides
            for idx, event in enumerate(self.events):
                if event.side == Side.AUTO:
                    event.side = Side.LEFT if idx % 2 == 0 else Side.RIGHT
    
    def get_events_by_tag(self, tag: str) -> List[AngularTimelineEvent]:
        """Filter events by tag"""
        return [e for e in self.events if tag in e.tags]
    
    def get_date_range(self) -> tuple[datetime, datetime]:
        """Get timeline date range"""
        if not self.events:
            now = datetime.now()
            return (now, now)
        
        dates = [e.date for e in self.events]
        return (min(dates), max(dates))
    
    def to_dict(self) -> Dict:
        """Export to JSON format"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'alternating': self.alternating,
            'reverseOrder': self.reverseOrder,
            'created': self.created.isoformat(),
            'events': [e.to_dict() for e in self.events]
        }
    
    def to_json(self) -> str:
        """Export as JSON string"""
        return json.dumps(self.to_dict(), indent=2)
    
    @staticmethod
    def from_dict(data: Dict) -> 'AngularTimeline':
        """Load from JSON format"""
        timeline = AngularTimeline(
            id=data.get('id', str(uuid.uuid4())),
            title=data.get('title', ''),
            description=data.get('description', ''),
            alternating=data.get('alternating', True),
            reverseOrder=data.get('reverseOrder', False),
            created=datetime.fromisoformat(data.get('created', datetime.now().isoformat()))
        )
        
        for event_data in data.get('events', []):
            timeline.add_event(AngularTimelineEvent.from_dict(event_data))
        
        return timeline
    
    @staticmethod
    def from_json(json_str: str) -> 'AngularTimeline':
        """Load from JSON string"""
        return AngularTimeline.from_dict(json.loads(json_str))


class AngularTimelineBuilder:
    """
    Builder for creating vertical timelines
    Simplified interface for quick timeline creation
    """
    
    def __init__(self, title: str, description: str = ""):
        """Initialize timeline builder"""
        self.timeline = AngularTimeline(
            title=title,
            description=description
        )
    
    def add_event(
        self,
        title: str,
        content: str,
        date: datetime,
        badge_class: BadgeClass = BadgeClass.INFO,
        icon: str = "",
        footer: str = "",
        tags: List[str] = None,
        thumbnail: str = ""
    ) -> 'AngularTimelineBuilder':
        """Add event with full configuration"""
        event = AngularTimelineEvent(
            title=title,
            content=content,
            date=date,
            badgeClass=badge_class,
            badgeIconClass=icon,
            footerContent=footer,
            tags=tags or [],
            thumbnailUrl=thumbnail
        )
        
        self.timeline.add_event(event)
        return self
    
    def add_simple_event(
        self,
        title: str,
        date: datetime,
        content: str = ""
    ) -> 'AngularTimelineBuilder':
        """Add simple event with minimal configuration"""
        event = AngularTimelineEvent(
            title=title,
            content=content,
            date=date
        )
        
        self.timeline.add_event(event)
        return self
    
    def set_alternating(self, alternating: bool) -> 'AngularTimelineBuilder':
        """Enable/disable alternating sides"""
        self.timeline.alternating = alternating
        return self
    
    def set_reverse_order(self, reverse: bool) -> 'AngularTimelineBuilder':
        """Show newest first"""
        self.timeline.reverseOrder = reverse
        return self
    
    def build(self) -> AngularTimeline:
        """Build the timeline"""
        # Sort events
        self.timeline.sort_events()
        
        # Assign sides
        self.timeline.assign_sides()
        
        return self.timeline


class CaseEventTimelineGenerator:
    """
    Generate vertical timeline for case events
    Specialized for legal/investigation workflows
    """
    
    # Event type to badge mapping
    EVENT_TYPE_BADGES = {
        'filing': BadgeClass.PRIMARY,
        'hearing': BadgeClass.WARNING,
        'evidence': BadgeClass.INFO,
        'interview': BadgeClass.SUCCESS,
        'ruling': BadgeClass.DANGER,
        'motion': BadgeClass.WARNING,
        'discovery': BadgeClass.INFO,
        'settlement': BadgeClass.SUCCESS,
        'verdict': BadgeClass.DANGER
    }
    
    # Event type to icon mapping (Font Awesome)
    EVENT_TYPE_ICONS = {
        'filing': 'fa fa-file-text',
        'hearing': 'fa fa-gavel',
        'evidence': 'fa fa-folder-open',
        'interview': 'fa fa-comments',
        'ruling': 'fa fa-balance-scale',
        'motion': 'fa fa-file',
        'discovery': 'fa fa-search',
        'settlement': 'fa fa-handshake-o',
        'verdict': 'fa fa-check-circle'
    }
    
    @staticmethod
    def from_case_events(
        case_title: str,
        events: List[Dict]
    ) -> AngularTimeline:
        """
        Generate timeline from case events
        
        Args:
            case_title: Case title
            events: List of dicts with keys:
                - title: str
                - date: datetime or ISO string
                - content: str
                - type: str (filing, hearing, evidence, etc.)
                - tags: List[str] (optional)
        
        Returns:
            AngularTimeline
        """
        builder = AngularTimelineBuilder(
            title=case_title,
            description="Chronological case events"
        )
        
        for event_data in events:
            # Parse date
            date = event_data.get('date')
            if isinstance(date, str):
                date = datetime.fromisoformat(date)
            
            # Determine event type
            event_type = event_data.get('type', 'general')
            badge_class = CaseEventTimelineGenerator.EVENT_TYPE_BADGES.get(
                event_type,
                BadgeClass.INFO
            )
            icon_class = CaseEventTimelineGenerator.EVENT_TYPE_ICONS.get(
                event_type,
                'fa fa-circle'
            )
            
            # Add event
            builder.add_event(
                title=event_data.get('title', 'Untitled Event'),
                content=event_data.get('content', ''),
                date=date,
                badge_class=badge_class,
                icon=icon_class,
                tags=event_data.get('tags', [])
            )
        
        return builder.build()


class ProjectTimelineGenerator:
    """
    Generate vertical timeline for project milestones
    Optimized for project management visualization
    """
    
    MILESTONE_BADGES = {
        'kickoff': BadgeClass.PRIMARY,
        'milestone': BadgeClass.SUCCESS,
        'deliverable': BadgeClass.INFO,
        'review': BadgeClass.WARNING,
        'completion': BadgeClass.SUCCESS,
        'issue': BadgeClass.DANGER,
        'meeting': BadgeClass.DEFAULT
    }
    
    MILESTONE_ICONS = {
        'kickoff': 'fa fa-flag',
        'milestone': 'fa fa-star',
        'deliverable': 'fa fa-box',
        'review': 'fa fa-eye',
        'completion': 'fa fa-check',
        'issue': 'fa fa-exclamation-triangle',
        'meeting': 'fa fa-users'
    }
    
    @staticmethod
    def from_project_events(
        project_title: str,
        events: List[Dict],
        reverse: bool = False
    ) -> AngularTimeline:
        """
        Generate timeline from project events
        
        Args:
            project_title: Project title
            events: List of dicts with milestone data
            reverse: Show newest first
        
        Returns:
            AngularTimeline
        """
        builder = AngularTimelineBuilder(
            title=project_title,
            description="Project timeline"
        )
        
        builder.set_reverse_order(reverse)
        
        for event_data in events:
            # Parse date
            date = event_data.get('date')
            if isinstance(date, str):
                date = datetime.fromisoformat(date)
            
            # Determine milestone type
            milestone_type = event_data.get('type', 'milestone')
            badge_class = ProjectTimelineGenerator.MILESTONE_BADGES.get(
                milestone_type,
                BadgeClass.INFO
            )
            icon_class = ProjectTimelineGenerator.MILESTONE_ICONS.get(
                milestone_type,
                'fa fa-circle'
            )
            
            # Add event
            builder.add_event(
                title=event_data.get('title', 'Milestone'),
                content=event_data.get('description', ''),
                date=date,
                badge_class=badge_class,
                icon=icon_class,
                footer=event_data.get('footer', ''),
                tags=event_data.get('tags', [])
            )
        
        return builder.build()


def demo_angular_timeline():
    """Demonstration of Angular Timeline creation"""
    print("=== Angular Timeline Demo ===\n")
    
    # Example 1: Simple builder
    print("1. Creating timeline with builder...")
    builder = AngularTimelineBuilder(
        title="Development History",
        description="Major development events"
    )
    
    builder.add_event(
        title="Project Started",
        content="Initial project kickoff and planning phase",
        date=datetime(2023, 1, 15),
        badge_class=BadgeClass.PRIMARY,
        icon="fa fa-flag",
        tags=["milestone", "planning"]
    )
    
    builder.add_event(
        title="First Prototype",
        content="Working prototype completed and demonstrated",
        date=datetime(2023, 3, 20),
        badge_class=BadgeClass.SUCCESS,
        icon="fa fa-star",
        tags=["milestone", "development"]
    )
    
    builder.add_event(
        title="Beta Testing",
        content="Started beta testing with select users",
        date=datetime(2023, 6, 1),
        badge_class=BadgeClass.INFO,
        icon="fa fa-users",
        tags=["testing"]
    )
    
    builder.add_event(
        title="Critical Bug Found",
        content="Major security issue discovered during testing",
        date=datetime(2023, 7, 10),
        badge_class=BadgeClass.DANGER,
        icon="fa fa-bug",
        footer="Resolved within 48 hours",
        tags=["issue", "security"]
    )
    
    builder.add_event(
        title="Version 1.0 Released",
        content="Official public release of version 1.0",
        date=datetime(2023, 9, 15),
        badge_class=BadgeClass.SUCCESS,
        icon="fa fa-rocket",
        tags=["milestone", "release"]
    )
    
    timeline = builder.build()
    print(f"   Title: {timeline.title}")
    print(f"   Events: {len(timeline.events)}")
    print(f"   Date range: {timeline.get_date_range()}")
    print(f"   Alternating: {timeline.alternating}\n")
    
    # Example 2: Case events
    print("2. Creating case event timeline...")
    case_events = [
        {
            'title': 'Complaint Filed',
            'date': '2024-01-15',
            'content': 'Initial complaint submitted to court',
            'type': 'filing',
            'tags': ['legal', 'filing']
        },
        {
            'title': 'Evidence Collected',
            'date': '2024-02-10',
            'content': 'Documentary evidence obtained',
            'type': 'evidence',
            'tags': ['evidence', 'discovery']
        },
        {
            'title': 'Preliminary Hearing',
            'date': '2024-03-05',
            'content': 'First court appearance scheduled',
            'type': 'hearing',
            'tags': ['legal', 'court']
        },
        {
            'title': 'Witness Interview',
            'date': '2024-03-20',
            'content': 'Key witness deposition completed',
            'type': 'interview',
            'tags': ['witness', 'deposition']
        }
    ]
    
    case_timeline = CaseEventTimelineGenerator.from_case_events(
        case_title="Case #12345 - Timeline",
        events=case_events
    )
    
    print(f"   Case: {case_timeline.title}")
    print(f"   Events: {len(case_timeline.events)}")
    print(f"   Tagged 'legal': {len(case_timeline.get_events_by_tag('legal'))}\n")
    
    # Example 3: Project timeline
    print("3. Creating project timeline...")
    project_events = [
        {
            'title': 'Project Kickoff',
            'date': '2024-01-01',
            'description': 'Initial project meeting',
            'type': 'kickoff'
        },
        {
            'title': 'Requirements Complete',
            'date': '2024-01-31',
            'description': 'All requirements gathered and documented',
            'type': 'milestone'
        },
        {
            'title': 'Design Review',
            'date': '2024-02-15',
            'description': 'Architecture review meeting',
            'type': 'review',
            'footer': 'Approved by committee'
        },
        {
            'title': 'First Deliverable',
            'date': '2024-03-30',
            'description': 'Initial working version delivered',
            'type': 'deliverable'
        }
    ]
    
    project_timeline = ProjectTimelineGenerator.from_project_events(
        project_title="Project Alpha",
        events=project_events
    )
    
    print(f"   Project: {project_timeline.title}")
    print(f"   Events: {len(project_timeline.events)}\n")
    
    # Example 4: JSON export
    print("4. Exporting timeline to JSON...")
    json_output = timeline.to_json()
    print(f"   JSON length: {len(json_output)} characters")
    print(f"   Preview: {json_output[:250]}...\n")
    
    print("=== Demo Complete ===")
    
    return {
        'builder_timeline': timeline,
        'case_timeline': case_timeline,
        'project_timeline': project_timeline,
        'json_export': json_output
    }


if __name__ == "__main__":
    demo_angular_timeline()
