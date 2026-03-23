"""
Temporal Parser
===============

Parses fuzzy date references ("last Tuesday", "March 2026",
"two weeks ago") into concrete datetime ranges.
"""

import logging
import re
from typing import Optional, Tuple
from datetime import datetime, timezone, timedelta

logger = logging.getLogger("veritaxis.events.temporal")

try:
    import dateutil.parser as dateutil_parser
    DATEUTIL_AVAILABLE = True
except ImportError:
    DATEUTIL_AVAILABLE = False
    logger.warning("python-dateutil not installed — temporal parsing limited")


class TemporalParser:
    """
    Parses date strings into datetime objects.
    Handles ISO dates, natural language dates, and relative expressions.
    """

    _RELATIVE_PATTERNS = [
        (re.compile(r"(\d+)\s+(?:day|days)\s+ago", re.I), "days"),
        (re.compile(r"(\d+)\s+(?:week|weeks)\s+ago", re.I), "weeks"),
        (re.compile(r"(\d+)\s+(?:month|months)\s+ago", re.I), "months"),
        (re.compile(r"(\d+)\s+(?:hour|hours)\s+ago", re.I), "hours"),
        (re.compile(r"yesterday", re.I), "yesterday"),
        (re.compile(r"last\s+week", re.I), "last_week"),
        (re.compile(r"last\s+month", re.I), "last_month"),
        (re.compile(r"today", re.I), "today"),
    ]

    def parse(self, text: str, reference: Optional[datetime] = None) -> Optional[datetime]:
        """Parse a date string into a datetime object."""
        ref = reference or datetime.now(timezone.utc)

        if not text or not text.strip():
            return None

        # Try relative patterns first
        result = self._parse_relative(text, ref)
        if result:
            return result

        # Try ISO / standard date
        result = self._parse_standard(text)
        if result:
            return result

        # Try dateutil
        if DATEUTIL_AVAILABLE:
            try:
                dt = dateutil_parser.parse(text, fuzzy=True)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except Exception:
                pass

        return None

    def parse_range(
        self, text: str, reference: Optional[datetime] = None
    ) -> Tuple[Optional[datetime], Optional[datetime]]:
        """Parse a date range from text (e.g., "March 1-15 2026")."""
        ref = reference or datetime.now(timezone.utc)

        # Try "last N days/weeks"
        for pattern, unit in self._RELATIVE_PATTERNS:
            m = pattern.search(text)
            if m:
                dt = self._parse_relative(text, ref)
                if dt:
                    return (dt, ref)

        # Single date = 24h range
        single = self.parse(text, ref)
        if single:
            return (single, single + timedelta(days=1))

        return (None, None)

    # ------------------------------------------------------------------

    def _parse_relative(self, text: str, ref: datetime) -> Optional[datetime]:
        text_lower = text.lower().strip()

        for pattern, unit in self._RELATIVE_PATTERNS:
            m = pattern.search(text_lower)
            if m:
                if unit == "yesterday":
                    return ref - timedelta(days=1)
                elif unit == "today":
                    return ref.replace(hour=0, minute=0, second=0, microsecond=0)
                elif unit == "last_week":
                    return ref - timedelta(weeks=1)
                elif unit == "last_month":
                    return ref - timedelta(days=30)
                elif unit in ("days", "weeks", "months", "hours"):
                    n = int(m.group(1))
                    if unit == "days":
                        return ref - timedelta(days=n)
                    elif unit == "weeks":
                        return ref - timedelta(weeks=n)
                    elif unit == "months":
                        return ref - timedelta(days=30 * n)
                    elif unit == "hours":
                        return ref - timedelta(hours=n)
        return None

    def _parse_standard(self, text: str) -> Optional[datetime]:
        formats = [
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%d/%m/%Y",
            "%m/%d/%Y",
            "%B %d, %Y",
            "%b %d, %Y",
            "%d %B %Y",
            "%d %b %Y",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%SZ",
        ]
        for fmt in formats:
            try:
                dt = datetime.strptime(text.strip(), fmt)
                return dt.replace(tzinfo=timezone.utc)
            except ValueError:
                continue
        return None
