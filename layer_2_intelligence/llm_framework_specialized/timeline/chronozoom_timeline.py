"""
ChronoZoom Timeline Integration - Module 183
Complex hierarchical timeline for case/project event visualization

ChronoZoom is an interactive timeline supporting:
- Hierarchical timespans with zoom levels
- Overlapping events across multiple scales
- Exhibits with content items
- Deep time representation (cosmic to human scale)

Adapted from ChronoZoom (https://chronozoom.com)
Original: Microsoft .NET/JavaScript
Veritaxis Adaptation: Python

Author: Veritaxis Integration Team
Date: 2025-11-03
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from enum import Enum
import json
import uuid


class TimelineType(Enum):
    """Timeline types for different use cases"""
    CASE = "case"  # Legal/investigation case timeline
    PROJECT = "project"  # Project timeline
    HISTORICAL = "historical"  # Historical events
    PERSONAL = "personal"  # Personal history
    SCIENTIFIC = "scientific"  # Scientific discoveries
    COSMIC = "cosmic"  # Cosmic/geological time


class ExhibitRegime(Enum):
    """Exhibit classification regimes"""
    COMMON_ERA = "ce"  # Common Era (AD)
    BEFORE_COMMON_ERA = "bce"  # Before Common Era (BC)
    GEOLOGICAL = "geological"  # Geological time
    COSMOLOGICAL = "cosmological"  # Cosmic time


class ContentItemType(Enum):
    """Types of content items in exhibits"""
    IMAGE = "image"
    VIDEO = "video"
    PDF = "pdf"
    AUDIO = "audio"
    HYPERLINK = "hyperlink"
    TEXT = "text"
    SKYDRIVE = "skydrive"
    YOUTUBE = "youtube"
    EMBED = "embed"


@dataclass
class CoordinateInfo:
    """Coordinate information for timeline positioning"""
    x: float  # X coordinate (time position)
    y: float  # Y coordinate (vertical position)
    width: float  # Width of element
    height: float  # Height of element
    
    def to_dict(self) -> Dict:
        return {
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height
        }


@dataclass
class ContentItem:
    """Individual content item within an exhibit"""
    id: str
    title: str
    caption: str
    uri: str  # Media URI
    mediaType: ContentItemType
    mediaSource: str = ""
    attribution: str = ""
    order: int = 0
    relatedInfoUri: str = ""
    
    # Dates in virtual coordinate space
    date: float = 0.0  # Single date point
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'caption': self.caption,
            'uri': self.uri,
            'mediaType': self.mediaType.value,
            'mediaSource': self.mediaSource,
            'attribution': self.attribution,
            'order': self.order,
            'date': self.date,
            'relatedInfoUri': self.relatedInfoUri
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'ContentItem':
        return ContentItem(
            id=data.get('id', str(uuid.uuid4())),
            title=data.get('title', ''),
            caption=data.get('caption', ''),
            uri=data.get('uri', ''),
            mediaType=ContentItemType(data.get('mediaType', 'text')),
            mediaSource=data.get('mediaSource', ''),
            attribution=data.get('attribution', ''),
            order=data.get('order', 0),
            date=data.get('date', 0.0),
            relatedInfoUri=data.get('relatedInfoUri', '')
        )


@dataclass
class Exhibit:
    """
    Exhibit: A collection of content items representing an event or period
    Positioned within a timeline with specific date range
    """
    id: str
    title: str
    
    # Time coordinates (virtual coordinate system)
    x: float  # Start date in coordinate space
    y: float  # Vertical position
    width: float  # Duration (end - start)
    height: float  # Visual height
    
    # Classification
    regime: ExhibitRegime = ExhibitRegime.COMMON_ERA
    
    # Content
    contentItems: List[ContentItem] = field(default_factory=list)
    
    # Optional fields
    description: str = ""
    attribution: str = ""
    threshold: str = ""  # Associated threshold ID
    
    def add_content_item(self, item: ContentItem) -> None:
        """Add a content item to this exhibit"""
        self.contentItems.append(item)
    
    def get_date_range(self) -> Tuple[float, float]:
        """Get exhibit date range"""
        return (self.x, self.x + self.width)
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'regime': self.regime.value,
            'contentItems': [item.to_dict() for item in self.contentItems],
            'description': self.description,
            'attribution': self.attribution,
            'threshold': self.threshold
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Exhibit':
        exhibit = Exhibit(
            id=data.get('id', str(uuid.uuid4())),
            title=data.get('title', ''),
            x=data.get('x', 0.0),
            y=data.get('y', 0.0),
            width=data.get('width', 1.0),
            height=data.get('height', 1.0),
            regime=ExhibitRegime(data.get('regime', 'ce')),
            description=data.get('description', ''),
            attribution=data.get('attribution', ''),
            threshold=data.get('threshold', '')
        )
        
        # Add content items
        for item_data in data.get('contentItems', []):
            exhibit.add_content_item(ContentItem.from_dict(item_data))
        
        return exhibit


@dataclass
class Timespan:
    """
    Timespan: A period of time that can contain child timespans and exhibits
    ChronoZoom's hierarchical structure for organizing events
    """
    id: str
    title: str
    
    # Time coordinates
    x: float  # Start date
    y: float  # Vertical position
    width: float  # Duration
    height: float  # Visual height
    
    # Classification
    regime: ExhibitRegime = ExhibitRegime.COMMON_ERA
    
    # Children
    timespans: List['Timespan'] = field(default_factory=list)
    exhibits: List[Exhibit] = field(default_factory=list)
    
    # Optional fields
    description: str = ""
    backgroundUrl: str = ""
    threshold: str = ""
    
    def add_timespan(self, timespan: 'Timespan') -> None:
        """Add a child timespan"""
        self.timespans.append(timespan)
    
    def add_exhibit(self, exhibit: Exhibit) -> None:
        """Add an exhibit to this timespan"""
        self.exhibits.append(exhibit)
    
    def get_all_exhibits(self) -> List[Exhibit]:
        """Get all exhibits in this timespan and children"""
        all_exhibits = list(self.exhibits)
        for child in self.timespans:
            all_exhibits.extend(child.get_all_exhibits())
        return all_exhibits
    
    def get_depth(self) -> int:
        """Get maximum depth of timespan hierarchy"""
        if not self.timespans:
            return 1
        return 1 + max(child.get_depth() for child in self.timespans)
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'regime': self.regime.value,
            'timespans': [ts.to_dict() for ts in self.timespans],
            'exhibits': [ex.to_dict() for ex in self.exhibits],
            'description': self.description,
            'backgroundUrl': self.backgroundUrl,
            'threshold': self.threshold
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Timespan':
        timespan = Timespan(
            id=data.get('id', str(uuid.uuid4())),
            title=data.get('title', ''),
            x=data.get('x', 0.0),
            y=data.get('y', 0.0),
            width=data.get('width', 1.0),
            height=data.get('height', 1.0),
            regime=ExhibitRegime(data.get('regime', 'ce')),
            description=data.get('description', ''),
            backgroundUrl=data.get('backgroundUrl', ''),
            threshold=data.get('threshold', '')
        )
        
        # Add child timespans
        for ts_data in data.get('timespans', []):
            timespan.add_timespan(Timespan.from_dict(ts_data))
        
        # Add exhibits
        for ex_data in data.get('exhibits', []):
            timespan.add_exhibit(Exhibit.from_dict(ex_data))
        
        return timespan


@dataclass
class Timeline:
    """
    Root timeline object containing hierarchical timespans
    Represents the entire visualization canvas
    """
    id: str
    title: str
    collection: str  # Collection/project this timeline belongs to
    
    # Root timespan (covers entire timeline range)
    root: Timespan
    
    # Metadata
    timelineType: TimelineType = TimelineType.CASE
    description: str = ""
    backgroundUrl: str = ""
    created: datetime = field(default_factory=datetime.now)
    modified: datetime = field(default_factory=datetime.now)
    
    def get_date_range(self) -> Tuple[float, float]:
        """Get full timeline date range"""
        return (self.root.x, self.root.x + self.root.width)
    
    def get_all_exhibits(self) -> List[Exhibit]:
        """Get all exhibits across entire timeline"""
        return self.root.get_all_exhibits()
    
    def get_exhibit_count(self) -> int:
        """Count total exhibits"""
        return len(self.get_all_exhibits())
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'collection': self.collection,
            'root': self.root.to_dict(),
            'timelineType': self.timelineType.value,
            'description': self.description,
            'backgroundUrl': self.backgroundUrl,
            'created': self.created.isoformat(),
            'modified': self.modified.isoformat()
        }
    
    def to_json(self) -> str:
        """Export timeline as JSON"""
        return json.dumps(self.to_dict(), indent=2)
    
    @staticmethod
    def from_dict(data: Dict) -> 'Timeline':
        timeline = Timeline(
            id=data.get('id', str(uuid.uuid4())),
            title=data.get('title', ''),
            collection=data.get('collection', ''),
            root=Timespan.from_dict(data.get('root', {})),
            timelineType=TimelineType(data.get('timelineType', 'case')),
            description=data.get('description', ''),
            backgroundUrl=data.get('backgroundUrl', ''),
            created=datetime.fromisoformat(data.get('created', datetime.now().isoformat())),
            modified=datetime.fromisoformat(data.get('modified', datetime.now().isoformat()))
        )
        return timeline
    
    @staticmethod
    def from_json(json_str: str) -> 'Timeline':
        """Load timeline from JSON"""
        return Timeline.from_dict(json.loads(json_str))


class VirtualCoordinateConverter:
    """
    Converts between real dates and ChronoZoom's virtual coordinate system
    ChronoZoom uses logarithmic scale for deep time representation
    """
    
    # Reference points for coordinate conversion
    COSMIC_SCALE = 1e10  # 10 billion years
    YEAR_ZERO = 1970  # Unix epoch reference
    
    @staticmethod
    def date_to_coordinate(year: int, month: int = 1, day: int = 1) -> float:
        """
        Convert calendar date to virtual coordinate
        
        For recent dates (CE), uses decimal year
        For deep time (BCE, geological, cosmic), uses logarithmic scale
        """
        # Create datetime object
        try:
            if year > 0:
                # Common Era - decimal year
                dt = datetime(year, month, day)
                days_in_year = 366 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 365
                day_of_year = dt.timetuple().tm_yday
                return year + (day_of_year / days_in_year)
            else:
                # Before Common Era - negative year
                # Use absolute value for coordinate (will be negative)
                return -abs(year) - (month / 12.0) - (day / 365.0)
        except (ValueError, TypeError, OverflowError):
            # For extreme dates, return simple year
            return float(year)
    
    @staticmethod
    def coordinate_to_date(coordinate: float) -> Tuple[int, int, int]:
        """
        Convert virtual coordinate to calendar date
        Returns (year, month, day)
        """
        if coordinate >= 0:
            # Common Era
            year = int(coordinate)
            fraction = coordinate - year
            month = int(fraction * 12) + 1
            day = int((fraction * 12 - (month - 1)) * 30) + 1
            return (year, min(month, 12), min(day, 31))
        else:
            # Before Common Era
            year = -int(abs(coordinate))
            fraction = abs(coordinate) - abs(year)
            month = int(fraction * 12) + 1
            day = int((fraction * 12 - (month - 1)) * 30) + 1
            return (year, min(month, 12), min(day, 31))
    
    @staticmethod
    def duration_to_width(start_year: int, end_year: int) -> float:
        """Calculate width (duration) between two years"""
        start_coord = VirtualCoordinateConverter.date_to_coordinate(start_year)
        end_coord = VirtualCoordinateConverter.date_to_coordinate(end_year)
        return abs(end_coord - start_coord)


class ChronoZoomTimelineBuilder:
    """
    Builder for creating ChronoZoom timelines
    Provides convenient methods for constructing complex hierarchies
    """
    
    def __init__(self, timeline_id: str, title: str, collection: str):
        """Initialize timeline builder"""
        self.timeline_id = timeline_id
        self.title = title
        self.collection = collection
        self.timeline_type = TimelineType.CASE
        
        # Root timespan (will be set based on date range)
        self.root_start = 1900
        self.root_end = 2100
        
        self.timespans: List[Timespan] = []
        self.exhibits: List[Exhibit] = []
    
    def set_date_range(self, start_year: int, end_year: int) -> 'ChronoZoomTimelineBuilder':
        """Set overall timeline date range"""
        self.root_start = start_year
        self.root_end = end_year
        return self
    
    def set_type(self, timeline_type: TimelineType) -> 'ChronoZoomTimelineBuilder':
        """Set timeline type"""
        self.timeline_type = timeline_type
        return self
    
    def add_timespan(
        self,
        timespan_id: str,
        title: str,
        start_year: int,
        end_year: int,
        description: str = "",
        regime: ExhibitRegime = ExhibitRegime.COMMON_ERA
    ) -> 'ChronoZoomTimelineBuilder':
        """Add a timespan to the timeline"""
        x = VirtualCoordinateConverter.date_to_coordinate(start_year)
        width = VirtualCoordinateConverter.duration_to_width(start_year, end_year)
        
        timespan = Timespan(
            id=timespan_id,
            title=title,
            x=x,
            y=0.0,
            width=width,
            height=1.0,
            regime=regime,
            description=description
        )
        
        self.timespans.append(timespan)
        return self
    
    def add_exhibit(
        self,
        exhibit_id: str,
        title: str,
        start_year: int,
        duration_years: float = 1.0,
        description: str = "",
        regime: ExhibitRegime = ExhibitRegime.COMMON_ERA
    ) -> 'ChronoZoomTimelineBuilder':
        """Add an exhibit to the timeline"""
        x = VirtualCoordinateConverter.date_to_coordinate(start_year)
        width = duration_years
        
        exhibit = Exhibit(
            id=exhibit_id,
            title=title,
            x=x,
            y=0.0,
            width=width,
            height=0.3,
            regime=regime,
            description=description
        )
        
        self.exhibits.append(exhibit)
        return self
    
    def add_content_to_exhibit(
        self,
        exhibit_id: str,
        content_id: str,
        title: str,
        caption: str,
        uri: str,
        media_type: ContentItemType,
        year: int,
        month: int = 1,
        day: int = 1
    ) -> 'ChronoZoomTimelineBuilder':
        """Add content item to an existing exhibit"""
        # Find exhibit
        exhibit = next((e for e in self.exhibits if e.id == exhibit_id), None)
        if not exhibit:
            raise ValueError(f"Exhibit {exhibit_id} not found")
        
        date_coord = VirtualCoordinateConverter.date_to_coordinate(year, month, day)
        
        content = ContentItem(
            id=content_id,
            title=title,
            caption=caption,
            uri=uri,
            mediaType=media_type,
            date=date_coord,
            order=len(exhibit.contentItems)
        )
        
        exhibit.add_content_item(content)
        return self
    
    def build(self) -> Timeline:
        """Build the final timeline object"""
        # Create root timespan
        root_x = VirtualCoordinateConverter.date_to_coordinate(self.root_start)
        root_width = VirtualCoordinateConverter.duration_to_width(self.root_start, self.root_end)
        
        root = Timespan(
            id=f"{self.timeline_id}_root",
            title=self.title,
            x=root_x,
            y=0.0,
            width=root_width,
            height=1.0,
            regime=ExhibitRegime.COMMON_ERA
        )
        
        # Add timespans and exhibits to root
        for timespan in self.timespans:
            root.add_timespan(timespan)
        
        for exhibit in self.exhibits:
            root.add_exhibit(exhibit)
        
        # Create timeline
        timeline = Timeline(
            id=self.timeline_id,
            title=self.title,
            collection=self.collection,
            root=root,
            timelineType=self.timeline_type
        )
        
        return timeline


class CaseTimelineGenerator:
    """
    Specialized generator for legal/investigation case timelines
    Optimized for overlapping events, evidence timeline, witness statements
    """
    
    def __init__(self, case_id: str, case_title: str):
        self.case_id = case_id
        self.case_title = case_title
        self.events: List[Dict] = []
    
    def add_event(
        self,
        event_id: str,
        title: str,
        date: datetime,
        description: str = "",
        event_type: str = "general",
        evidence_items: List[Dict] = None
    ) -> 'CaseTimelineGenerator':
        """Add an event to the case timeline"""
        self.events.append({
            'id': event_id,
            'title': title,
            'date': date,
            'description': description,
            'type': event_type,
            'evidence': evidence_items or []
        })
        return self
    
    def generate_timeline(self) -> Timeline:
        """Generate ChronoZoom timeline from case events"""
        if not self.events:
            raise ValueError("No events added to case timeline")
        
        # Find date range
        dates = [e['date'] for e in self.events]
        min_date = min(dates)
        max_date = max(dates)
        
        # Add padding
        start_year = min_date.year - 1
        end_year = max_date.year + 1
        
        # Create builder
        builder = ChronoZoomTimelineBuilder(
            timeline_id=self.case_id,
            title=self.case_title,
            collection="cases"
        )
        
        builder.set_date_range(start_year, end_year)
        builder.set_type(TimelineType.CASE)
        
        # Group events by year for timespans
        year_groups = {}
        for event in self.events:
            year = event['date'].year
            if year not in year_groups:
                year_groups[year] = []
            year_groups[year].append(event)
        
        # Create timespans for each year
        for year, events in year_groups.items():
            timespan_id = f"{self.case_id}_year_{year}"
            builder.add_timespan(
                timespan_id=timespan_id,
                title=f"{year}",
                start_year=year,
                end_year=year + 1,
                description=f"{len(events)} events"
            )
        
        # Create exhibits for each event
        for event in self.events:
            exhibit_id = event['id']
            builder.add_exhibit(
                exhibit_id=exhibit_id,
                title=event['title'],
                start_year=event['date'].year,
                duration_years=0.1,  # Short duration for events
                description=event['description']
            )
            
            # Add evidence as content items
            for idx, evidence in enumerate(event.get('evidence', [])):
                content_id = f"{exhibit_id}_evidence_{idx}"
                builder.add_content_to_exhibit(
                    exhibit_id=exhibit_id,
                    content_id=content_id,
                    title=evidence.get('title', 'Evidence'),
                    caption=evidence.get('description', ''),
                    uri=evidence.get('uri', ''),
                    media_type=ContentItemType(evidence.get('type', 'text')),
                    year=event['date'].year,
                    month=event['date'].month,
                    day=event['date'].day
                )
        
        return builder.build()


def demo_chronozoom_timeline():
    """Demonstration of ChronoZoom timeline creation"""
    print("=== ChronoZoom Timeline Demo ===\n")
    
    # Example 1: Simple builder
    print("1. Creating simple timeline with builder...")
    builder = ChronoZoomTimelineBuilder(
        timeline_id="demo_timeline_001",
        title="Veritaxis Development Timeline",
        collection="projects"
    )
    
    builder.set_date_range(2020, 2026)
    builder.set_type(TimelineType.PROJECT)
    
    # Add timespans
    builder.add_timespan(
        timespan_id="phase1",
        title="Phase 1: Foundation",
        start_year=2020,
        end_year=2022,
        description="Initial development"
    )
    
    builder.add_timespan(
        timespan_id="phase2",
        title="Phase 2: Expansion",
        start_year=2022,
        end_year=2024,
        description="Feature expansion"
    )
    
    # Add exhibits
    builder.add_exhibit(
        exhibit_id="launch",
        title="Project Launch",
        start_year=2020,
        duration_years=0.25,
        description="Initial launch event"
    )
    
    builder.add_exhibit(
        exhibit_id="milestone1",
        title="First Major Milestone",
        start_year=2021,
        duration_years=0.1,
        description="Reached 100 modules"
    )
    
    timeline = builder.build()
    print(f"   Timeline: {timeline.title}")
    print(f"   Date range: {timeline.get_date_range()}")
    print(f"   Exhibits: {timeline.get_exhibit_count()}")
    print(f"   Hierarchy depth: {timeline.root.get_depth()}\n")
    
    # Example 2: Case timeline
    print("2. Creating case timeline...")
    case_gen = CaseTimelineGenerator(
        case_id="case_12345",
        case_title="Investigation Case #12345"
    )
    
    case_gen.add_event(
        event_id="event_001",
        title="Initial Complaint Filed",
        date=datetime(2023, 3, 15),
        description="First complaint received",
        event_type="filing",
        evidence_items=[
            {
                'title': 'Complaint Document',
                'description': 'Original filed complaint',
                'uri': '/evidence/complaint_001.pdf',
                'type': 'pdf'
            }
        ]
    )
    
    case_gen.add_event(
        event_id="event_002",
        title="Interview Conducted",
        date=datetime(2023, 4, 10),
        description="Witness interview #1",
        event_type="interview",
        evidence_items=[
            {
                'title': 'Interview Recording',
                'description': 'Audio recording of witness statement',
                'uri': '/evidence/interview_001.mp3',
                'type': 'audio'
            },
            {
                'title': 'Interview Transcript',
                'description': 'Written transcript',
                'uri': '/evidence/transcript_001.pdf',
                'type': 'pdf'
            }
        ]
    )
    
    case_gen.add_event(
        event_id="event_003",
        title="Evidence Seized",
        date=datetime(2023, 5, 22),
        description="Physical evidence collected",
        event_type="evidence",
        evidence_items=[
            {
                'title': 'Evidence Photo',
                'description': 'Photo of seized materials',
                'uri': '/evidence/photo_001.jpg',
                'type': 'image'
            }
        ]
    )
    
    case_timeline = case_gen.generate_timeline()
    print(f"   Case: {case_timeline.title}")
    print(f"   Type: {case_timeline.timelineType.value}")
    print(f"   Events: {case_timeline.get_exhibit_count()}")
    print(f"   Date range: {case_timeline.get_date_range()}\n")
    
    # Export to JSON
    print("3. Exporting timeline to JSON...")
    json_export = case_timeline.to_json()
    print(f"   JSON length: {len(json_export)} characters")
    print(f"   Preview: {json_export[:200]}...\n")
    
    print("=== Demo Complete ===")
    
    return {
        'simple_timeline': timeline,
        'case_timeline': case_timeline,
        'json_export': json_export
    }


if __name__ == "__main__":
    demo_chronozoom_timeline()
