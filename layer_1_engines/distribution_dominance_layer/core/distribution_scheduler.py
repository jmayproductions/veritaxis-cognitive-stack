"""
Distribution Scheduler — Stage 4.

Produces a posting calendar with day offsets, optimal time slots,
and cross-posting decisions.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import ContentPiece, GrowthMode, Platform, PlatformContent, PostSchedule


_OPTIMAL_TIMES: Dict[Platform, List[str]] = {
    Platform.TIKTOK:    ["07:00", "12:00", "19:00"],
    Platform.INSTAGRAM: ["08:00", "13:00", "20:00"],
    Platform.YOUTUBE:   ["10:00", "16:00"],
    Platform.TWITTER:   ["08:00", "12:00", "17:00", "20:00"],
    Platform.SEO:       ["09:00"],
    Platform.EMAIL:     ["07:30", "17:00"],
}

_SCHEDULE_DAYS: Dict[GrowthMode, int] = {
    GrowthMode.AGGRESSIVE: 7,    # schedule 7 days ahead
    GrowthMode.BALANCED:   14,
    GrowthMode.PRECISION:  30,
}

# Platforms that pair well for cross-posting
_CROSS_POST_PAIRS: Dict[Platform, Platform] = {
    Platform.TWITTER:   Platform.EMAIL,
    Platform.TIKTOK:    Platform.INSTAGRAM,
    Platform.INSTAGRAM: Platform.TIKTOK,
    Platform.YOUTUBE:   Platform.SEO,
}


class DistributionScheduler:
    """Build a time-ordered posting schedule."""

    def schedule(
        self,
        platform_content: List[PlatformContent],
        mode: GrowthMode,
        context: Dict[str, Any],
    ) -> List[PostSchedule]:
        horizon      = _SCHEDULE_DAYS.get(mode, 14)
        schedules:   List[PostSchedule] = []
        day_counter: Dict[Platform, int] = {}
        slot_index:  Dict[Platform, int] = {}

        for pc in platform_content:
            times = _OPTIMAL_TIMES.get(pc.platform, ["09:00"])
            for piece in pc.content:
                day  = day_counter.get(pc.platform, 0)
                idx  = slot_index.get(pc.platform, 0)

                time_slot = times[idx % len(times)]
                cross      = pc.platform in _CROSS_POST_PAIRS

                schedules.append(PostSchedule(
                    schedule_id = str(uuid.uuid4())[:8],
                    content_id  = piece.content_id,
                    platform    = pc.platform,
                    day_offset  = day % horizon,
                    time_slot   = time_slot,
                    cross_post  = cross,
                ))

                # Advance day every N slots
                slot_index[pc.platform]  = idx + 1
                if (idx + 1) % len(times) == 0:
                    day_counter[pc.platform] = day + 1

        # Sort chronologically
        schedules.sort(key=lambda s: (s.day_offset, s.time_slot))
        return schedules
