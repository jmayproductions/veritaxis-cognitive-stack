"""
Reddit Collector
================

Polls Reddit subreddits and search queries via PRAW or the
public JSON API.  Emits normalised SensorItem dicts.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field

logger = logging.getLogger("veritaxis.sensor.reddit")

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False

from core.osint_sensor_grid.rss_collector import SensorItem


@dataclass
class RedditTarget:
    """A subreddit or search query to monitor."""
    subreddit: str
    sort: str = "new"        # new | hot | rising
    limit: int = 50
    poll_interval_seconds: int = 600  # 10 min
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


class RedditCollector:
    """
    Collects Reddit posts via the public JSON endpoint.
    No OAuth required for read-only public data.
    """

    BASE = "https://www.reddit.com"

    def __init__(self, targets: Optional[List[RedditTarget]] = None):
        self.targets: List[RedditTarget] = targets or []
        self._seen: set = set()
        logger.info(f"RedditCollector initialised with {len(self.targets)} targets")

    def add_target(self, target: RedditTarget) -> None:
        self.targets.append(target)

    async def collect_all(self) -> List[SensorItem]:
        if not HTTPX_AVAILABLE:
            logger.error("httpx not installed — Reddit collector disabled")
            return []

        items: List[SensorItem] = []
        for t in self.targets:
            if not t.enabled:
                continue
            try:
                new = await self._poll_subreddit(t)
                items.extend(new)
            except Exception as exc:
                logger.error(f"Reddit poll error (r/{t.subreddit}): {exc}")
        logger.info(f"Reddit sweep — {len(items)} new items")
        return items

    async def _poll_subreddit(self, target: RedditTarget) -> List[SensorItem]:
        url = f"{self.BASE}/r/{target.subreddit}/{target.sort}.json"
        params = {"limit": target.limit, "raw_json": 1}
        headers = {"User-Agent": "Veritaxis-OSINT/1.0"}

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        results: List[SensorItem] = []
        for child in data.get("data", {}).get("children", []):
            post = child.get("data", {})
            pid = post.get("id", "")
            if pid in self._seen:
                continue
            self._seen.add(pid)

            body = post.get("selftext", "") or post.get("title", "")
            created = post.get("created_utc")

            results.append(SensorItem(
                item_id=f"reddit-{pid}",
                source_name=f"reddit:r/{target.subreddit}",
                source_type="reddit",
                title=post.get("title", ""),
                content=body,
                url=f"https://www.reddit.com{post.get('permalink', '')}",
                published_at=datetime.fromtimestamp(created, tz=timezone.utc) if created else None,
                collected_at=datetime.now(timezone.utc),
                language="en",
                category="social_media",
                raw_metadata={
                    "subreddit": target.subreddit,
                    "score": post.get("score"),
                    "num_comments": post.get("num_comments"),
                    "author": post.get("author"),
                    "upvote_ratio": post.get("upvote_ratio"),
                    "domain": post.get("domain"),
                },
            ))
        return results
