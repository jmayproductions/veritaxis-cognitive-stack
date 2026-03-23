"""
Twitter / X Collector
=====================

Polls X (Twitter) via configurable backend (API v2, Nitter scraping,
or snscrape fallback).  Emits normalised SensorItem dicts.
"""

import logging
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field

logger = logging.getLogger("veritaxis.sensor.twitter")

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False

from core.osint_sensor_grid.rss_collector import SensorItem


@dataclass
class TwitterTarget:
    """A Twitter account, list, or search query to monitor."""
    target_id: str
    target_type: str  # "user" | "list" | "search"
    value: str        # @handle, list id, or search query
    poll_interval_seconds: int = 120  # 2 min default
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


class TwitterCollector:
    """
    Collects tweets via X API v2 bearer token.
    Falls back to logged warning if credentials missing.
    """

    API_BASE = "https://api.twitter.com/2"

    def __init__(
        self,
        bearer_token: Optional[str] = None,
        targets: Optional[List[TwitterTarget]] = None,
    ):
        self.bearer_token = bearer_token
        self.targets: List[TwitterTarget] = targets or []
        self._seen: set = set()
        if not self.bearer_token:
            logger.warning("No Twitter bearer token — collector will skip API calls")
        logger.info(f"TwitterCollector initialised with {len(self.targets)} targets")

    def add_target(self, target: TwitterTarget) -> None:
        self.targets.append(target)

    async def collect_all(self) -> List[SensorItem]:
        if not HTTPX_AVAILABLE:
            logger.error("httpx not installed — Twitter collector disabled")
            return []
        if not self.bearer_token:
            return []

        items: List[SensorItem] = []
        for t in self.targets:
            if not t.enabled:
                continue
            try:
                new = await self._poll_target(t)
                items.extend(new)
            except Exception as exc:
                logger.error(f"Twitter poll error ({t.value}): {exc}")
        logger.info(f"Twitter sweep — {len(items)} new items")
        return items

    async def _poll_target(self, target: TwitterTarget) -> List[SensorItem]:
        headers = {"Authorization": f"Bearer {self.bearer_token}"}
        params: Dict[str, Any] = {
            "max_results": 100,
            "tweet.fields": "created_at,author_id,public_metrics,lang",
        }

        if target.target_type == "user":
            url = f"{self.API_BASE}/users/by/username/{target.value}"
            async with httpx.AsyncClient(timeout=30) as client:
                user_resp = await client.get(url, headers=headers)
                user_resp.raise_for_status()
                user_id = user_resp.json()["data"]["id"]
            endpoint = f"{self.API_BASE}/users/{user_id}/tweets"
        elif target.target_type == "search":
            endpoint = f"{self.API_BASE}/tweets/search/recent"
            params["query"] = target.value
        else:
            logger.warning(f"Unsupported target type: {target.target_type}")
            return []

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(endpoint, headers=headers, params=params)
            resp.raise_for_status()

        data = resp.json().get("data", [])
        results: List[SensorItem] = []

        for tweet in data:
            tid = tweet["id"]
            if tid in self._seen:
                continue
            self._seen.add(tid)

            results.append(SensorItem(
                item_id=f"tw-{tid}",
                source_name=f"twitter:{target.value}",
                source_type="twitter",
                title="",
                content=tweet.get("text", ""),
                url=f"https://x.com/i/status/{tid}",
                published_at=self._parse_ts(tweet.get("created_at")),
                collected_at=datetime.now(timezone.utc),
                language=tweet.get("lang", "en"),
                category="social_media",
                raw_metadata={
                    "author_id": tweet.get("author_id"),
                    "metrics": tweet.get("public_metrics"),
                    "target": target.value,
                },
            ))
        return results

    @staticmethod
    def _parse_ts(ts: Optional[str]) -> Optional[datetime]:
        if not ts:
            return None
        try:
            return datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except Exception:
            return None
