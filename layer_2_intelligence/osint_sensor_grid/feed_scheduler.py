"""
Feed Scheduler
==============

APScheduler-based orchestrator that polls every collector at
the configured interval and pushes results through the IngestRouter.
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional, Callable, Awaitable
from datetime import datetime, timezone
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger("veritaxis.sensor.scheduler")

try:
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.triggers.interval import IntervalTrigger
    APSCHEDULER_AVAILABLE = True
except ImportError:
    APSCHEDULER_AVAILABLE = False
    logger.warning("APScheduler not installed — scheduler will use basic loop")

from core.osint_sensor_grid.rss_collector import RSSCollector, SensorItem
from core.osint_sensor_grid.twitter_collector import TwitterCollector
from core.osint_sensor_grid.telegram_collector import TelegramCollector
from core.osint_sensor_grid.reddit_collector import RedditCollector
from core.osint_sensor_grid.youtube_transcript_collector import YouTubeTranscriptCollector


class CollectorType(Enum):
    RSS = "rss"
    TWITTER = "twitter"
    TELEGRAM = "telegram"
    REDDIT = "reddit"
    YOUTUBE = "youtube"


@dataclass
class SchedulerStats:
    """Running statistics for the scheduler."""
    total_items_collected: int = 0
    total_polls: int = 0
    errors: int = 0
    last_poll: Optional[datetime] = None
    started_at: Optional[datetime] = None
    per_collector: Dict[str, int] = field(default_factory=dict)


class FeedScheduler:
    """
    Orchestrates polling across all OSINT collectors.
    Uses APScheduler if available, otherwise a simple asyncio loop.
    """

    # Default polling intervals (seconds)
    DEFAULT_INTERVALS: Dict[str, int] = {
        CollectorType.RSS.value: 300,       # 5 min
        CollectorType.TWITTER.value: 120,   # 2 min
        CollectorType.TELEGRAM.value: 300,  # 5 min
        CollectorType.REDDIT.value: 600,    # 10 min
        CollectorType.YOUTUBE.value: 1800,  # 30 min
    }

    def __init__(self):
        self.collectors: Dict[str, Any] = {}
        self.stats = SchedulerStats()
        self._scheduler: Optional[Any] = None
        self._running = False
        self._on_items: Optional[Callable[[List[SensorItem]], Awaitable[None]]] = None
        logger.info("FeedScheduler initialised")

    def register_collector(self, name: str, collector: Any) -> None:
        """Register a collector instance."""
        self.collectors[name] = collector
        self.stats.per_collector[name] = 0
        logger.info(f"Collector registered: {name}")

    def on_items(self, callback: Callable[[List[SensorItem]], Awaitable[None]]) -> None:
        """Set callback invoked with each batch of new SensorItems."""
        self._on_items = callback

    async def start(self) -> None:
        """Start the scheduler."""
        if self._running:
            logger.warning("Scheduler already running")
            return

        self._running = True
        self.stats.started_at = datetime.now(timezone.utc)

        if APSCHEDULER_AVAILABLE:
            await self._start_apscheduler()
        else:
            asyncio.create_task(self._fallback_loop())
        logger.info("FeedScheduler started")

    async def stop(self) -> None:
        self._running = False
        if self._scheduler:
            self._scheduler.shutdown(wait=False)
        logger.info("FeedScheduler stopped")

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_items": self.stats.total_items_collected,
            "total_polls": self.stats.total_polls,
            "errors": self.stats.errors,
            "last_poll": self.stats.last_poll.isoformat() if self.stats.last_poll else None,
            "started_at": self.stats.started_at.isoformat() if self.stats.started_at else None,
            "per_collector": self.stats.per_collector,
            "running": self._running,
        }

    # ------------------------------------------------------------------
    # APScheduler path
    # ------------------------------------------------------------------

    async def _start_apscheduler(self) -> None:
        self._scheduler = AsyncIOScheduler()
        for name, collector in self.collectors.items():
            interval = self.DEFAULT_INTERVALS.get(name, 600)
            self._scheduler.add_job(
                self._poll_collector,
                IntervalTrigger(seconds=interval),
                args=[name, collector],
                id=f"sensor_{name}",
                replace_existing=True,
            )
        self._scheduler.start()

    # ------------------------------------------------------------------
    # Fallback asyncio loop
    # ------------------------------------------------------------------

    async def _fallback_loop(self) -> None:
        """Simple round-robin poller when APScheduler is unavailable."""
        while self._running:
            for name, collector in self.collectors.items():
                if not self._running:
                    break
                await self._poll_collector(name, collector)
            await asyncio.sleep(60)

    # ------------------------------------------------------------------
    # Core poll method
    # ------------------------------------------------------------------

    async def _poll_collector(self, name: str, collector: Any) -> None:
        try:
            items: List[SensorItem] = await collector.collect_all()
            self.stats.total_polls += 1
            self.stats.last_poll = datetime.now(timezone.utc)
            self.stats.total_items_collected += len(items)
            self.stats.per_collector[name] = self.stats.per_collector.get(name, 0) + len(items)

            if items and self._on_items:
                await self._on_items(items)

            logger.info(f"Poll [{name}]: {len(items)} items")
        except Exception as exc:
            self.stats.errors += 1
            logger.error(f"Poll [{name}] error: {exc}")
