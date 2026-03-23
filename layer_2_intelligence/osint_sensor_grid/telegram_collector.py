"""
Telegram Channel Collector
===========================

Monitors Telegram channels via Telethon or borg session.
Emits normalised SensorItem dicts.
"""

import logging
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field

logger = logging.getLogger("veritaxis.sensor.telegram")

try:
    from telethon import TelegramClient
    from telethon.sessions import StringSession
    TELETHON_AVAILABLE = True
except ImportError:
    TELETHON_AVAILABLE = False
    logger.warning("telethon not installed — Telegram collector disabled")

from core.osint_sensor_grid.rss_collector import SensorItem


@dataclass
class TelegramChannelConfig:
    """Configuration for a monitored Telegram channel."""
    channel: str           # @channel_name or channel ID
    category: str = "telegram"
    language: str = "en"
    poll_interval_seconds: int = 300  # 5 min
    message_limit: int = 50
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


class TelegramCollector:
    """
    Collects messages from Telegram channels via Telethon.
    Requires api_id, api_hash, and a session string.
    """

    def __init__(
        self,
        api_id: Optional[int] = None,
        api_hash: Optional[str] = None,
        session_string: Optional[str] = None,
        channels: Optional[List[TelegramChannelConfig]] = None,
    ):
        self.api_id = api_id
        self.api_hash = api_hash
        self.session_string = session_string
        self.channels: List[TelegramChannelConfig] = channels or []
        self._seen: set = set()
        self._client: Optional[Any] = None

        if not TELETHON_AVAILABLE:
            logger.warning("Telethon unavailable — Telegram collector inert")
        elif not (api_id and api_hash and session_string):
            logger.warning("Telegram credentials not provided")
        logger.info(f"TelegramCollector initialised with {len(self.channels)} channels")

    def add_channel(self, channel: TelegramChannelConfig) -> None:
        self.channels.append(channel)

    async def collect_all(self) -> List[SensorItem]:
        if not TELETHON_AVAILABLE or not self.api_id:
            return []

        items: List[SensorItem] = []
        client = TelegramClient(
            StringSession(self.session_string),
            self.api_id,
            self.api_hash,
        )
        async with client:
            for ch_cfg in self.channels:
                if not ch_cfg.enabled:
                    continue
                try:
                    new = await self._poll_channel(client, ch_cfg)
                    items.extend(new)
                except Exception as exc:
                    logger.error(f"Telegram poll error ({ch_cfg.channel}): {exc}")
        logger.info(f"Telegram sweep — {len(items)} new items")
        return items

    async def _poll_channel(
        self, client: Any, cfg: TelegramChannelConfig
    ) -> List[SensorItem]:
        results: List[SensorItem] = []
        async for msg in client.iter_messages(cfg.channel, limit=cfg.message_limit):
            if not msg.text:
                continue
            mid = f"tg-{cfg.channel}-{msg.id}"
            if mid in self._seen:
                continue
            self._seen.add(mid)

            results.append(SensorItem(
                item_id=mid,
                source_name=f"telegram:{cfg.channel}",
                source_type="telegram",
                title="",
                content=msg.text,
                url=f"https://t.me/{cfg.channel}/{msg.id}" if isinstance(cfg.channel, str) else "",
                published_at=msg.date.replace(tzinfo=timezone.utc) if msg.date else None,
                collected_at=datetime.now(timezone.utc),
                language=cfg.language,
                category=cfg.category,
                raw_metadata={
                    "message_id": msg.id,
                    "views": getattr(msg, "views", None),
                    "forwards": getattr(msg, "forwards", None),
                    "sender_id": getattr(msg, "sender_id", None),
                },
            ))
        return results
