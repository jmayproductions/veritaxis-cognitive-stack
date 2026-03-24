"""
TimelineJS3 Adapter - Module 184
Simple storytelling timeline for LLM-generated visualizations

TimelineJS is a lightweight timeline tool designed for:
- Storytelling timelines
- Simple event sequences
- Media-rich presentations
- Easy LLM generation via JSON

Adapted from TimelineJS3 by Knight Lab (https://timeline.knightlab.com)
Original: JavaScript
Veritaxis Adaptation: Python

Author: Veritaxis Integration Team
Date: 2025-11-03
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum
import json
import uuid


class MediaType(Enum):
    """Supported media types in TimelineJS"""
    IMAGE = "image"
    VIDEO = "video"
    YOUTUBE = "youtube"
    VIMEO = "vimeo"
    DAILYMOTION = "dailymotion"
    VINE = "vine"
    SOUNDCLOUD = "soundcloud"
    TWITTER = "twitter"
    GOOGLE_MAP = "google-map"
    WIKIPEDIA = "wikipedia"
    WEBSITE = "website"
    BLOCKQUOTE = "blockquote"


class EraType(Enum):
    """Era background types"""
    DEFAULT = "default"
    HIGHLIGHT = "highlight"
    ALTERNATIVE = "alternative"


@dataclass
class TimelineDate:
    """
    Date representation for TimelineJS
    Supports various date formats and display options
    """
    year: int
    month: Optional[int] = None
    day: Optional[int] = None
    hour: Optional[int] = None
    minute: Optional[int] = None
    second: Optional[int] = None
    millisecond: Optional[int] = None
    
    # Display configuration
    display_date: Optional[str] = None  # Custom display text
    
    def to_dict(self) -> Dict:
        """Export to TimelineJS JSON format"""
        result = {"year": self.year}
        
        if self.month is not None:
            result["month"] = self.month
        if self.day is not None:
            result["day"] = self.day
        if self.hour is not None:
            result["hour"] = self.hour
        if self.minute is not None:
            result["minute"] = self.minute
        if self.second is not None:
            result["second"] = self.second
        if self.millisecond is not None:
            result["millisecond"] = self.millisecond
        if self.display_date:
            result["display_date"] = self.display_date
        
        return result
    
    @staticmethod
    def from_datetime(dt: datetime, display_date: Optional[str] = None) -> 'TimelineDate':
        """Create from Python datetime"""
        return TimelineDate(
            year=dt.year,
            month=dt.month,
            day=dt.day,
            hour=dt.hour,
            minute=dt.minute,
            second=dt.second,
            millisecond=dt.microsecond // 1000,
            display_date=display_date
        )
    
    @staticmethod
    def from_dict(data: Dict) -> 'TimelineDate':
        """Load from TimelineJS JSON format"""
        return TimelineDate(
            year=data.get('year', 0),
            month=data.get('month'),
            day=data.get('day'),
            hour=data.get('hour'),
            minute=data.get('minute'),
            second=data.get('second'),
            millisecond=data.get('millisecond'),
            display_date=data.get('display_date')
        )


@dataclass
class TimelineMedia:
    """
    Media element for events/slides
    Supports images, videos, maps, social media embeds
    """
    url: str = ""
    caption: str = ""
    credit: str = ""
    thumbnail: str = ""
    alt: str = ""
    title: str = ""
    link: str = ""
    link_target: str = "_blank"
    
    def to_dict(self) -> Dict:
        """Export to TimelineJS JSON format"""
        result = {}
        
        if self.url:
            result["url"] = self.url
        if self.caption:
            result["caption"] = self.caption
        if self.credit:
            result["credit"] = self.credit
        if self.thumbnail:
            result["thumbnail"] = self.thumbnail
        if self.alt:
            result["alt"] = self.alt
        if self.title:
            result["title"] = self.title
        if self.link:
            result["link"] = self.link
        if self.link_target != "_blank":
            result["link_target"] = self.link_target
        
        return result
    
    @staticmethod
    def from_dict(data: Dict) -> 'TimelineMedia':
        """Load from TimelineJS JSON format"""
        return TimelineMedia(
            url=data.get('url', ''),
            caption=data.get('caption', ''),
            credit=data.get('credit', ''),
            thumbnail=data.get('thumbnail', ''),
            alt=data.get('alt', ''),
            title=data.get('title', ''),
            link=data.get('link', ''),
            link_target=data.get('link_target', '_blank')
        )


@dataclass
class TimelineText:
    """Text content for events/slides"""
    headline: str = ""
    text: str = ""
    
    def to_dict(self) -> Dict:
        """Export to TimelineJS JSON format"""
        result = {}
        if self.headline:
            result["headline"] = self.headline
        if self.text:
            result["text"] = self.text
        return result
    
    @staticmethod
    def from_dict(data: Dict) -> 'TimelineText':
        """Load from TimelineJS JSON format"""
        return TimelineText(
            headline=data.get('headline', ''),
            text=data.get('text', '')
        )


@dataclass
class TimelineEvent:
    """
    Individual event/slide in the timeline
    The core building block of TimelineJS visualizations
    """
    # Dates
    start_date: TimelineDate
    end_date: Optional[TimelineDate] = None
    
    # Content
    text: TimelineText = field(default_factory=TimelineText)
    media: Optional[TimelineMedia] = None
    
    # Metadata
    group: str = ""  # Grouping for swimlanes
    display_date: str = ""  # Override date display
    background: Optional[Dict] = None  # Background image/color
    
    # Internal ID
    unique_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def to_dict(self) -> Dict:
        """Export to TimelineJS JSON format"""
        result = {
            "start_date": self.start_date.to_dict()
        }
        
        if self.end_date:
            result["end_date"] = self.end_date.to_dict()
        
        # Add text
        text_dict = self.text.to_dict()
        if text_dict:
            result["text"] = text_dict
        
        # Add media
        if self.media:
            media_dict = self.media.to_dict()
            if media_dict:
                result["media"] = media_dict
        
        # Optional fields
        if self.group:
            result["group"] = self.group
        if self.display_date:
            result["display_date"] = self.display_date
        if self.background:
            result["background"] = self.background
        if self.unique_id:
            result["unique_id"] = self.unique_id
        
        return result
    
    @staticmethod
    def from_dict(data: Dict) -> 'TimelineEvent':
        """Load from TimelineJS JSON format"""
        event = TimelineEvent(
            start_date=TimelineDate.from_dict(data.get('start_date', {})),
            end_date=TimelineDate.from_dict(data['end_date']) if 'end_date' in data else None,
            text=TimelineText.from_dict(data.get('text', {})),
            media=TimelineMedia.from_dict(data['media']) if 'media' in data else None,
            group=data.get('group', ''),
            display_date=data.get('display_date', ''),
            background=data.get('background'),
            unique_id=data.get('unique_id', str(uuid.uuid4()))
        )
        return event


@dataclass
class TimelineEra:
    """
    Era/period background highlighting
    Used to visually group related events
    """
    start_date: TimelineDate
    end_date: TimelineDate
    text: TimelineText = field(default_factory=TimelineText)
    
    def to_dict(self) -> Dict:
        """Export to TimelineJS JSON format"""
        result = {
            "start_date": self.start_date.to_dict(),
            "end_date": self.end_date.to_dict()
        }
        
        text_dict = self.text.to_dict()
        if text_dict:
            result["text"] = text_dict
        
        return result
    
    @staticmethod
    def from_dict(data: Dict) -> 'TimelineEra':
        """Load from TimelineJS JSON format"""
        return TimelineEra(
            start_date=TimelineDate.from_dict(data.get('start_date', {})),
            end_date=TimelineDate.from_dict(data.get('end_date', {})),
            text=TimelineText.from_dict(data.get('text', {}))
        )


@dataclass
class TimelineJS:
    """
    Complete TimelineJS timeline
    Container for title slide, events, eras, and configuration
    """
    # Title slide (optional but recommended)
    title: Optional[TimelineEvent] = None
    
    # Events
    events: List[TimelineEvent] = field(default_factory=list)
    
    # Eras (optional background periods)
    eras: List[TimelineEra] = field(default_factory=list)
    
    # Configuration options
    scale: str = "human"  # human, cosmological
    
    def add_event(self, event: TimelineEvent) -> 'TimelineJS':
        """Add event to timeline"""
        self.events.append(event)
        return self
    
    def add_era(self, era: TimelineEra) -> 'TimelineJS':
        """Add era to timeline"""
        self.eras.append(era)
        return self
    
    def to_dict(self) -> Dict:
        """Export to TimelineJS JSON format"""
        result = {
            "events": [event.to_dict() for event in self.events]
        }
        
        if self.title:
            result["title"] = self.title.to_dict()
        
        if self.eras:
            result["eras"] = [era.to_dict() for era in self.eras]
        
        if self.scale != "human":
            result["scale"] = self.scale
        
        return result
    
    def to_json(self) -> str:
        """Export as JSON string"""
        return json.dumps(self.to_dict(), indent=2)
    
    @staticmethod
    def from_dict(data: Dict) -> 'TimelineJS':
        """Load from TimelineJS JSON format"""
        timeline = TimelineJS(
            title=TimelineEvent.from_dict(data['title']) if 'title' in data else None,
            scale=data.get('scale', 'human')
        )
        
        # Load events
        for event_data in data.get('events', []):
            timeline.add_event(TimelineEvent.from_dict(event_data))
        
        # Load eras
        for era_data in data.get('eras', []):
            timeline.add_era(TimelineEra.from_dict(era_data))
        
        return timeline
    
    @staticmethod
    def from_json(json_str: str) -> 'TimelineJS':
        """Load from JSON string"""
        return TimelineJS.from_dict(json.loads(json_str))


class TimelineJSBuilder:
    """
    Builder for creating TimelineJS timelines
    Simplified interface for LLM generation
    """
    
    def __init__(self, title: str = "", subtitle: str = ""):
        """Initialize with optional title"""
        self.timeline = TimelineJS()
        
        if title or subtitle:
            self.timeline.title = TimelineEvent(
                start_date=TimelineDate(year=datetime.now().year),
                text=TimelineText(headline=title, text=subtitle)
            )
    
    def add_simple_event(
        self,
        headline: str,
        date: datetime,
        text: str = "",
        image_url: str = "",
        image_caption: str = "",
        group: str = ""
    ) -> 'TimelineJSBuilder':
        """Add a simple event with minimal configuration"""
        event = TimelineEvent(
            start_date=TimelineDate.from_datetime(date),
            text=TimelineText(headline=headline, text=text),
            group=group
        )
        
        if image_url:
            event.media = TimelineMedia(
                url=image_url,
                caption=image_caption
            )
        
        self.timeline.add_event(event)
        return self
    
    def add_date_range_event(
        self,
        headline: str,
        start_date: datetime,
        end_date: datetime,
        text: str = "",
        image_url: str = "",
        group: str = ""
    ) -> 'TimelineJSBuilder':
        """Add an event with start and end dates"""
        event = TimelineEvent(
            start_date=TimelineDate.from_datetime(start_date),
            end_date=TimelineDate.from_datetime(end_date),
            text=TimelineText(headline=headline, text=text),
            group=group
        )
        
        if image_url:
            event.media = TimelineMedia(url=image_url)
        
        self.timeline.add_event(event)
        return self
    
    def add_era(
        self,
        headline: str,
        start_date: datetime,
        end_date: datetime,
        description: str = ""
    ) -> 'TimelineJSBuilder':
        """Add a background era/period"""
        era = TimelineEra(
            start_date=TimelineDate.from_datetime(start_date),
            end_date=TimelineDate.from_datetime(end_date),
            text=TimelineText(headline=headline, text=description)
        )
        
        self.timeline.add_era(era)
        return self
    
    def set_scale(self, scale: str) -> 'TimelineJSBuilder':
        """Set timeline scale (human or cosmological)"""
        self.timeline.scale = scale
        return self
    
    def build(self) -> TimelineJS:
        """Get the completed timeline"""
        return self.timeline


class LLMTimelineGenerator:
    """
    Generate TimelineJS timelines from structured data
    Optimized for LLM-generated content
    """
    
    @staticmethod
    def from_event_list(
        title: str,
        events: List[Dict],
        subtitle: str = ""
    ) -> TimelineJS:
        """
        Generate timeline from simple event list
        
        Args:
            title: Timeline title
            events: List of dicts with keys:
                - headline: str
                - date: datetime or str (YYYY-MM-DD)
                - text: str (optional)
                - image: str (optional)
                - caption: str (optional)
                - group: str (optional)
            subtitle: Timeline subtitle
        
        Returns:
            TimelineJS object
        """
        builder = TimelineJSBuilder(title=title, subtitle=subtitle)
        
        for event_data in events:
            # Parse date
            date = event_data.get('date')
            if isinstance(date, str):
                date = datetime.fromisoformat(date)
            
            # Add event
            builder.add_simple_event(
                headline=event_data.get('headline', 'Untitled'),
                date=date,
                text=event_data.get('text', ''),
                image_url=event_data.get('image', ''),
                image_caption=event_data.get('caption', ''),
                group=event_data.get('group', '')
            )
        
        return builder.build()
    
    @staticmethod
    def from_narrative(
        title: str,
        narrative: str,
        events: List[Dict]
    ) -> TimelineJS:
        """
        Generate timeline with narrative description
        Useful for LLM-generated storytelling
        
        Args:
            title: Timeline title
            narrative: Descriptive text for title slide
            events: Event list (same format as from_event_list)
        
        Returns:
            TimelineJS object
        """
        return LLMTimelineGenerator.from_event_list(
            title=title,
            events=events,
            subtitle=narrative
        )
    
    @staticmethod
    def from_json_schema(json_data: str) -> TimelineJS:
        """
        Parse timeline from LLM-generated JSON
        Expects standard TimelineJS format
        """
        return TimelineJS.from_json(json_data)


def demo_timelinejs():
    """Demonstration of TimelineJS creation"""
    print("=== TimelineJS Demo ===\n")
    
    # Example 1: Simple builder
    print("1. Creating simple timeline with builder...")
    builder = TimelineJSBuilder(
        title="Veritaxis Major Milestones",
        subtitle="Key events in Veritaxis development"
    )
    
    builder.add_simple_event(
        headline="Project Initiated",
        date=datetime(2023, 1, 15),
        text="Veritaxis project officially started",
        image_url="https://example.com/launch.jpg",
        image_caption="Launch day celebration"
    )
    
    builder.add_simple_event(
        headline="First Module Complete",
        date=datetime(2023, 3, 22),
        text="Completed first analysis module",
        group="Development"
    )
    
    builder.add_date_range_event(
        headline="Beta Testing Period",
        start_date=datetime(2023, 6, 1),
        end_date=datetime(2023, 8, 31),
        text="Three months of intensive beta testing",
        group="Testing"
    )
    
    builder.add_simple_event(
        headline="Version 1.0 Release",
        date=datetime(2023, 9, 15),
        text="Official public release",
        image_url="https://example.com/v1.jpg",
        group="Release"
    )
    
    # Add era
    builder.add_era(
        headline="Development Phase",
        start_date=datetime(2023, 1, 1),
        end_date=datetime(2023, 9, 1),
        description="Initial development period"
    )
    
    timeline = builder.build()
    print(f"   Events: {len(timeline.events)}")
    print(f"   Eras: {len(timeline.eras)}")
    print(f"   Has title: {timeline.title is not None}\n")
    
    # Example 2: LLM-generated timeline
    print("2. Creating timeline from event list (LLM-style)...")
    events = [
        {
            'headline': 'Case Opened',
            'date': '2024-01-10',
            'text': 'Initial complaint filed',
            'group': 'Legal'
        },
        {
            'headline': 'Evidence Collected',
            'date': '2024-02-15',
            'text': 'Key evidence obtained',
            'image': 'https://example.com/evidence.jpg',
            'caption': 'Evidence photo',
            'group': 'Investigation'
        },
        {
            'headline': 'Court Hearing',
            'date': '2024-03-20',
            'text': 'First court appearance',
            'group': 'Legal'
        }
    ]
    
    llm_timeline = LLMTimelineGenerator.from_event_list(
        title="Case Timeline Example",
        events=events,
        subtitle="Chronological overview of case proceedings"
    )
    
    print(f"   Events: {len(llm_timeline.events)}")
    print(f"   Title: {llm_timeline.title.text.headline if llm_timeline.title else 'None'}\n")
    
    # Example 3: JSON export
    print("3. Exporting timeline to JSON...")
    json_output = timeline.to_json()
    print(f"   JSON length: {len(json_output)} characters")
    print(f"   Preview: {json_output[:300]}...\n")
    
    # Example 4: JSON import
    print("4. Re-importing from JSON...")
    reimported = TimelineJS.from_json(json_output)
    print(f"   Reimported events: {len(reimported.events)}")
    print(f"   Match original: {len(reimported.events) == len(timeline.events)}\n")
    
    print("=== Demo Complete ===")
    
    return {
        'builder_timeline': timeline,
        'llm_timeline': llm_timeline,
        'json_export': json_output,
        'reimported': reimported
    }


if __name__ == "__main__":
    demo_timelinejs()
