"""
Stream Monitor
==============

Health and throughput dashboard for the OSINT sensor grid.
Exposes metrics consumable by the analyst UI and logging.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field
from collections import deque

logger = logging.getLogger("veritaxis.sensor.monitor")

from core.osint_sensor_grid.rss_collector import SensorItem


@dataclass
class CollectorHealth:
    """Health snapshot for a single collector."""
    name: str
    last_success: Optional[datetime] = None
    last_error: Optional[str] = None
    items_last_hour: int = 0
    total_items: int = 0
    consecutive_errors: int = 0
    status: str = "idle"  # idle | healthy | degraded | error


class StreamMonitor:
    """
    Tracks OSINT sensor grid health, throughput, and alert conditions.
    """

    def __init__(self, alert_threshold_errors: int = 5):
        self._collectors: Dict[str, CollectorHealth] = {}
        self._recent_items: deque = deque(maxlen=10000)
        self._alert_threshold = alert_threshold_errors
        self._alerts: List[Dict[str, Any]] = []
        logger.info("StreamMonitor initialised")

    def register_collector(self, name: str) -> None:
        self._collectors[name] = CollectorHealth(name=name)

    def record_success(self, name: str, item_count: int) -> None:
        h = self._collectors.get(name)
        if not h:
            self.register_collector(name)
            h = self._collectors[name]
        h.last_success = datetime.now(timezone.utc)
        h.total_items += item_count
        h.items_last_hour += item_count
        h.consecutive_errors = 0
        h.status = "healthy"

    def record_error(self, name: str, error: str) -> None:
        h = self._collectors.get(name)
        if not h:
            self.register_collector(name)
            h = self._collectors[name]
        h.last_error = error
        h.consecutive_errors += 1
        if h.consecutive_errors >= self._alert_threshold:
            h.status = "error"
            self._raise_alert(name, error)
        else:
            h.status = "degraded"

    def record_items(self, items: List[SensorItem]) -> None:
        now = datetime.now(timezone.utc)
        for item in items:
            self._recent_items.append({
                "id": item.item_id,
                "source": item.source_name,
                "type": item.source_type,
                "time": now.isoformat(),
            })

    def get_dashboard(self) -> Dict[str, Any]:
        return {
            "collectors": {
                name: {
                    "status": h.status,
                    "total_items": h.total_items,
                    "items_last_hour": h.items_last_hour,
                    "last_success": h.last_success.isoformat() if h.last_success else None,
                    "last_error": h.last_error,
                    "consecutive_errors": h.consecutive_errors,
                }
                for name, h in self._collectors.items()
            },
            "total_recent": len(self._recent_items),
            "alerts": self._alerts[-20:],
        }

    def _raise_alert(self, name: str, error: str) -> None:
        alert = {
            "collector": name,
            "error": error,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": "high",
        }
        self._alerts.append(alert)
        logger.warning(f"SENSOR ALERT: {name} — {error}")
