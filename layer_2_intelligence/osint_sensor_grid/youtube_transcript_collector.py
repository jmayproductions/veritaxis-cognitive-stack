"""
YouTube Transcript Collector
=============================

Polls YouTube channels / search results and extracts transcripts
for ingestion into the narrative pipeline.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field

logger = logging.getLogger("veritaxis.sensor.youtube")

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    YT_TRANSCRIPT_AVAILABLE = True
except ImportError:
    YT_TRANSCRIPT_AVAILABLE = False
    logger.warning("youtube_transcript_api not installed — YouTube collector limited")

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False

from core.osint_sensor_grid.rss_collector import SensorItem


@dataclass
class YouTubeTarget:
    """A YouTube channel or search query to monitor."""
    target_type: str          # "channel" | "search"
    value: str                # channel ID or search query
    name: str = ""
    max_results: int = 10
    poll_interval_seconds: int = 1800  # 30 min
    language: str = "en"
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


class YouTubeTranscriptCollector:
    """
    Collects YouTube video transcripts via YouTube Data API v3 +
    youtube_transcript_api for caption extraction.
    """

    API_BASE = "https://www.googleapis.com/youtube/v3"

    def __init__(
        self,
        api_key: Optional[str] = None,
        targets: Optional[List[YouTubeTarget]] = None,
    ):
        self.api_key = api_key
        self.targets: List[YouTubeTarget] = targets or []
        self._seen: set = set()
        if not self.api_key:
            logger.warning("No YouTube API key — collector will be limited")
        logger.info(f"YouTubeTranscriptCollector initialised with {len(self.targets)} targets")

    def add_target(self, target: YouTubeTarget) -> None:
        self.targets.append(target)

    async def collect_all(self) -> List[SensorItem]:
        if not HTTPX_AVAILABLE:
            logger.error("httpx not installed — YouTube collector disabled")
            return []
        if not self.api_key:
            return []

        items: List[SensorItem] = []
        for t in self.targets:
            if not t.enabled:
                continue
            try:
                video_ids = await self._get_video_ids(t)
                for vid in video_ids:
                    if vid in self._seen:
                        continue
                    self._seen.add(vid)
                    item = await self._extract_transcript(vid, t)
                    if item:
                        items.append(item)
            except Exception as exc:
                logger.error(f"YouTube poll error ({t.value}): {exc}")
        logger.info(f"YouTube sweep — {len(items)} new items")
        return items

    async def _get_video_ids(self, target: YouTubeTarget) -> List[str]:
        params: Dict[str, Any] = {
            "part": "snippet",
            "maxResults": target.max_results,
            "key": self.api_key,
            "type": "video",
            "order": "date",
        }
        if target.target_type == "channel":
            params["channelId"] = target.value
            endpoint = f"{self.API_BASE}/search"
        else:
            params["q"] = target.value
            endpoint = f"{self.API_BASE}/search"

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(endpoint, params=params)
            resp.raise_for_status()
            data = resp.json()

        return [
            item["id"]["videoId"]
            for item in data.get("items", [])
            if "videoId" in item.get("id", {})
        ]

    async def _extract_transcript(
        self, video_id: str, target: YouTubeTarget
    ) -> Optional[SensorItem]:
        transcript_text = ""
        if YT_TRANSCRIPT_AVAILABLE:
            try:
                transcript_list = YouTubeTranscriptApi.get_transcript(
                    video_id, languages=[target.language, "en"]
                )
                transcript_text = " ".join(seg["text"] for seg in transcript_list)
            except Exception as exc:
                logger.debug(f"No transcript for {video_id}: {exc}")

        if not transcript_text:
            return None

        return SensorItem(
            item_id=f"yt-{video_id}",
            source_name=f"youtube:{target.value}",
            source_type="youtube",
            title="",
            content=transcript_text,
            url=f"https://www.youtube.com/watch?v={video_id}",
            published_at=None,
            collected_at=datetime.now(timezone.utc),
            language=target.language,
            category="video_transcript",
            raw_metadata={
                "video_id": video_id,
                "target": target.value,
                "target_type": target.target_type,
            },
        )
