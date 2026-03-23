"""
Models for Distribution Dominance Layer (DDL v1.0).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class GrowthMode(str, Enum):
    AGGRESSIVE = "aggressive"
    BALANCED   = "balanced"
    PRECISION  = "precision"


class Platform(str, Enum):
    TIKTOK    = "tiktok"
    INSTAGRAM = "instagram"
    YOUTUBE   = "youtube"
    TWITTER   = "twitter"
    SEO       = "seo"
    EMAIL     = "email"


class ContentType(str, Enum):
    HOOK        = "hook"
    EDUCATIONAL = "educational"
    PROOF       = "proof"
    OFFER       = "offer"


class ContentFormat(str, Enum):
    SHORT_VIDEO_SCRIPT = "short_video_script"
    TWEET_THREAD       = "tweet_thread"
    BLOG_POST          = "blog_post"
    CAROUSEL           = "carousel"


class FunnelType(str, Enum):
    LEAD_MAGNET_EMAIL        = "lead_magnet_email"
    CONTENT_LANDING_CHECKOUT = "content_landing_checkout"
    VIRAL_PRODUCT            = "viral_product"


class LoopType(str, Enum):
    CONTENT_LOOP = "content_loop"
    SEO_LOOP     = "seo_loop"
    PRODUCT_LOOP = "product_loop"


@dataclass
class Persona:
    persona_id:   str
    name:         str
    role:         str
    pain_points:  List[str]
    desires:      List[str]
    platforms:    List[Platform]
    demographics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ContentHook:
    hook_id:        str
    text:           str
    hook_type:      str   # question | statement | statistic | controversy
    target_persona: str


@dataclass
class AudienceModel:
    personas:      List[Persona]
    pain_points:   List[str]
    desires:       List[str]
    content_hooks: List[ContentHook]


@dataclass
class ContentPiece:
    content_id:      str
    content_type:    ContentType
    format:          ContentFormat
    platform:        Platform
    hook:            str
    body:            str
    cta:             str
    persona_id:      str
    estimated_reach: float             # 0.0 – 1.0
    metadata:        Dict[str, Any]    = field(default_factory=dict)


@dataclass
class PlatformContent:
    platform:        Platform
    content:         List[ContentPiece]
    strategy:        str
    posting_cadence: str               # "3x/day", "1x/day", etc.


@dataclass
class PostSchedule:
    schedule_id: str
    content_id:  str
    platform:    Platform
    day_offset:  int    # days from now
    time_slot:   str    # "09:00", "12:00", "18:00"
    cross_post:  bool


@dataclass
class FunnelStep:
    step_number: int
    name:        str
    description: str
    platform:    str
    action:      str    # capture | nurture | convert | upsell


@dataclass
class FunnelSystem:
    funnel_id:       str
    product_id:      str
    funnel_type:     FunnelType
    steps:           List[FunnelStep]
    headline:        str
    entry_hook:      str
    conversion_goal: str
    estimated_cvr:   float   # expected conversion rate 0.0 – 1.0


@dataclass
class PerformanceMetric:
    metric_id:       str
    platform:        Platform
    content_type:    ContentType
    views:           int
    clicks:          int
    conversions:     int
    retention:       float   # 0.0 – 1.0
    engagement_rate: float


@dataclass
class FeedbackSignal:
    signal_id:       str
    platform:        Platform
    top_hooks:       List[str]
    top_formats:     List[ContentFormat]
    low_performers:  List[str]
    recommendations: List[str]


@dataclass
class TrafficLoop:
    loop_id:                 str
    loop_type:               LoopType
    description:             str
    steps:                   List[str]
    compounding_factor:      float   # multiplier per cycle
    time_to_results_days:    int


@dataclass
class GrowthMetrics:
    total_content_pieces:    int
    platforms_active:        int
    funnels_active:          int
    traffic_loops_active:    int
    estimated_monthly_reach: int
    estimated_monthly_leads: int
    estimated_cac:           float   # customer acquisition cost $


@dataclass
class FailSafeEvent:
    trigger:     str
    action:      str
    description: str
    platform:    str = ""


@dataclass
class DDLResult:
    run_id:           str
    mode:             GrowthMode
    audience_model:   AudienceModel
    content_queue:    List[ContentPiece]
    platform_content: List[PlatformContent]
    schedule:         List[PostSchedule]
    funnel_systems:   List[FunnelSystem]
    feedback_signals: List[FeedbackSignal]
    traffic_loops:    List[TrafficLoop]
    growth_metrics:   GrowthMetrics
    failsafe_events:  List[FailSafeEvent]
    stats:            Dict[str, Any]
