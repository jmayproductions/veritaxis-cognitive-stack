"""
RSS / Atom Feed Collector
=========================

Polls configured RSS and Atom feeds, deduplicates entries,
and emits normalised SensorItem dicts for the ingest_router.
"""

import logging
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field, asdict

logger = logging.getLogger("veritaxis.sensor.rss")

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False
    logger.warning("feedparser not installed — RSS collector disabled")

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    logger.warning("httpx not installed — RSS collector disabled")


@dataclass
class RSSFeedConfig:
    """Configuration for a single RSS feed."""
    url: str
    name: str
    category: str = "general"
    language: str = "en"
    poll_interval_seconds: int = 300  # 5 min default
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SensorItem:
    """Normalised item emitted by any collector."""
    item_id: str
    source_name: str
    source_type: str
    title: str
    content: str
    url: str
    published_at: Optional[datetime]
    collected_at: datetime
    language: str
    category: str
    raw_metadata: Dict[str, Any]


class RSSCollector:
    """Collects and deduplicates RSS/Atom feed entries."""

    def __init__(self, feeds: Optional[List[RSSFeedConfig]] = None):
        self.feeds: List[RSSFeedConfig] = feeds or []
        self._seen_hashes: set = set()
        logger.info(f"RSSCollector initialised with {len(self.feeds)} feeds")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add_feed(self, feed: RSSFeedConfig) -> None:
        self.feeds.append(feed)
        logger.info(f"Feed added: {feed.name} ({feed.url})")

    async def collect_all(self) -> List[SensorItem]:
        """Poll every enabled feed and return new (unseen) items."""
        if not FEEDPARSER_AVAILABLE or not HTTPX_AVAILABLE:
            logger.error("Missing dependencies for RSS collection")
            return []

        items: List[SensorItem] = []
        for feed_cfg in self.feeds:
            if not feed_cfg.enabled:
                continue
            try:
                new_items = await self._poll_feed(feed_cfg)
                items.extend(new_items)
            except Exception as exc:
                logger.error(f"Error polling feed {feed_cfg.name}: {exc}")
        logger.info(f"RSS sweep complete — {len(items)} new items")
        return items

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    async def _poll_feed(self, cfg: RSSFeedConfig) -> List[SensorItem]:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(cfg.url)
            resp.raise_for_status()

        parsed = feedparser.parse(resp.text)
        results: List[SensorItem] = []

        for entry in parsed.entries:
            content = self._extract_content(entry)
            item_hash = self._hash(cfg.url, entry.get("link", ""), content)
            if item_hash in self._seen_hashes:
                continue
            self._seen_hashes.add(item_hash)

            pub_date = self._parse_date(entry)

            item = SensorItem(
                item_id=item_hash,
                source_name=cfg.name,
                source_type="rss",
                title=entry.get("title", ""),
                content=content,
                url=entry.get("link", cfg.url),
                published_at=pub_date,
                collected_at=datetime.now(timezone.utc),
                language=cfg.language,
                category=cfg.category,
                raw_metadata={
                    "feed_url": cfg.url,
                    "author": entry.get("author"),
                    "tags": [t.get("term") for t in entry.get("tags", [])],
                },
            )
            results.append(item)

        return results

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _extract_content(entry: Any) -> str:
        if "content" in entry and entry["content"]:
            return entry["content"][0].get("value", "")
        return entry.get("summary", entry.get("description", ""))

    @staticmethod
    def _hash(*parts: str) -> str:
        blob = "|".join(str(p) for p in parts)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:24]

    @staticmethod
    def _parse_date(entry: Any) -> Optional[datetime]:
        ts = entry.get("published_parsed") or entry.get("updated_parsed")
        if ts:
            try:
                from time import mktime
                return datetime.fromtimestamp(mktime(ts), tz=timezone.utc)
            except Exception:
                pass
        return None
