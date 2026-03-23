"""
Feedback Loop — Stage 6.

Models performance signals and generates improvement recommendations.
Tracks: views, clicks, conversions, retention per platform × content type.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import (
    ContentFormat, ContentPiece, ContentType, FeedbackSignal,
    GrowthMode, PerformanceMetric, Platform,
)


# Simulated baseline engagement rates per content type
_ENGAGEMENT_BASELINE: Dict[ContentType, Dict[str, float]] = {
    ContentType.HOOK:        {"views": 1000, "ctr": 0.08, "cvr": 0.02, "retention": 0.65},
    ContentType.EDUCATIONAL: {"views":  600, "ctr": 0.06, "cvr": 0.03, "retention": 0.75},
    ContentType.PROOF:       {"views":  400, "ctr": 0.10, "cvr": 0.05, "retention": 0.55},
    ContentType.OFFER:       {"views":  300, "ctr": 0.12, "cvr": 0.08, "retention": 0.40},
}

_PLATFORM_MULTIPLIER: Dict[Platform, float] = {
    Platform.TIKTOK:    2.5,
    Platform.INSTAGRAM: 1.5,
    Platform.YOUTUBE:   1.2,
    Platform.TWITTER:   1.8,
    Platform.SEO:       1.0,
    Platform.EMAIL:     0.8,
}

_LOW_ENGAGEMENT_THRESHOLD = 0.04   # engagement_rate below this → swap style


class FeedbackLoop:
    """Model content performance and surface actionable signals."""

    def analyze(
        self,
        content_queue: List[ContentPiece],
        platforms: List[Platform],
        mode: GrowthMode,
        context: Dict[str, Any],
    ) -> List[FeedbackSignal]:
        # Collect simulated metrics per platform
        metrics_by_platform: Dict[Platform, List[PerformanceMetric]] = {p: [] for p in platforms}

        for piece in content_queue:
            if piece.platform not in platforms:
                continue
            m = self._simulate_metric(piece)
            metrics_by_platform[piece.platform].append(m)

        signals: List[FeedbackSignal] = []
        for platform, metrics in metrics_by_platform.items():
            if not metrics:
                continue
            signal = self._build_signal(platform, metrics)
            signals.append(signal)

        return signals

    # ── private ────────────────────────────────────────────────────────────────

    def _simulate_metric(self, piece: ContentPiece) -> PerformanceMetric:
        base  = _ENGAGEMENT_BASELINE.get(piece.content_type, _ENGAGEMENT_BASELINE[ContentType.HOOK])
        mult  = _PLATFORM_MULTIPLIER.get(piece.platform, 1.0)

        views       = int(base["views"] * mult)
        clicks      = int(views * base["ctr"])
        conversions = int(clicks * base["cvr"])
        retention   = base["retention"]
        engagement  = base["ctr"]

        return PerformanceMetric(
            metric_id       = str(uuid.uuid4())[:8],
            platform        = piece.platform,
            content_type    = piece.content_type,
            views           = views,
            clicks          = clicks,
            conversions     = conversions,
            retention       = retention,
            engagement_rate = engagement,
        )

    def _build_signal(
        self,
        platform: Platform,
        metrics: List[PerformanceMetric],
    ) -> FeedbackSignal:
        # Best-performing content types by conversions
        by_type: Dict[ContentType, int] = {}
        by_format: Dict[ContentFormat, int] = {}
        low: List[str] = []

        for m in metrics:
            by_type[m.content_type] = by_type.get(m.content_type, 0) + m.conversions
            if m.engagement_rate < _LOW_ENGAGEMENT_THRESHOLD:
                low.append(m.content_type.value)

        sorted_types   = sorted(by_type, key=lambda t: by_type[t], reverse=True)
        top_hooks      = [f"{t.value} content" for t in sorted_types[:2]]
        top_formats: List[ContentFormat] = [ContentFormat.SHORT_VIDEO_SCRIPT, ContentFormat.CAROUSEL]

        recommendations = self._build_recommendations(platform, sorted_types, low)

        return FeedbackSignal(
            signal_id       = str(uuid.uuid4())[:8],
            platform        = platform,
            top_hooks       = top_hooks,
            top_formats     = top_formats,
            low_performers  = list(set(low))[:3],
            recommendations = recommendations,
        )

    def _build_recommendations(
        self,
        platform: Platform,
        top_types: List[ContentType],
        low: List[str],
    ) -> List[str]:
        recs: List[str] = []
        if top_types:
            recs.append(f"Double down on {top_types[0].value} content on {platform.value}.")
        if low:
            recs.append(f"Swap {low[0]} content style — below engagement threshold.")
        recs.append(f"A/B test hook formats on {platform.value} — 3 variants minimum.")
        recs.append("Cross-post top performers to secondary platforms within 24h.")
        return recs[:4]
