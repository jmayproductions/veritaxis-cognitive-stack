"""
Timeline Visualization Module Integration
ChronoZoom + TimelineJS3 + Angular Timeline

This module provides comprehensive timeline visualization capabilities:
- ChronoZoom: Complex hierarchical timelines with overlapping events
- TimelineJS3: Simple storytelling timelines for LLM generation
- Angular Timeline: Vertical sequential timelines

Author: Veritaxis Integration Team
Date: 2025-11-03
"""

# ChronoZoom Timeline (Complex hierarchical)
from .chronozoom_timeline import (
    Timeline as ChronoZoomTimeline,
    Timespan,
    Exhibit,
    ContentItem,
    TimelineType,
    ExhibitRegime,
    ContentItemType,
    CoordinateInfo,
    VirtualCoordinateConverter,
    ChronoZoomTimelineBuilder,
    CaseTimelineGenerator
)

# TimelineJS3 (Simple storytelling)
from .timelinejs_adapter import (
    TimelineJS,
    TimelineEvent,
    TimelineEra,
    TimelineDate,
    TimelineMedia,
    TimelineText,
    MediaType,
    EraType,
    TimelineJSBuilder,
    LLMTimelineGenerator
)

# Angular Timeline (Vertical sequential)
from .angular_timeline_adapter import (
    AngularTimeline,
    AngularTimelineEvent,
    BadgeClass,
    Side,
    AngularTimelineBuilder,
    CaseEventTimelineGenerator,
    ProjectTimelineGenerator
)

__all__ = [
    # ChronoZoom
    'ChronoZoomTimeline',
    'Timespan',
    'Exhibit',
    'ContentItem',
    'TimelineType',
    'ExhibitRegime',
    'ContentItemType',
    'CoordinateInfo',
    'VirtualCoordinateConverter',
    'ChronoZoomTimelineBuilder',
    'CaseTimelineGenerator',
    
    # TimelineJS
    'TimelineJS',
    'TimelineEvent',
    'TimelineEra',
    'TimelineDate',
    'TimelineMedia',
    'TimelineText',
    'MediaType',
    'EraType',
    'TimelineJSBuilder',
    'LLMTimelineGenerator',
    
    # Angular Timeline
    'AngularTimeline',
    'AngularTimelineEvent',
    'BadgeClass',
    'Side',
    'AngularTimelineBuilder',
    'CaseEventTimelineGenerator',
    'ProjectTimelineGenerator'
]

__version__ = '1.0.0'
__author__ = 'Veritaxis Integration Team'
