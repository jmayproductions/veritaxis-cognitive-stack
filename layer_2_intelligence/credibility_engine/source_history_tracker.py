"""
Source History Tracker
=====================

Maintains a persistent ledger of every source's publication history,
corrections, retractions, and verified claims over time.
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass, field, asdict
from pathlib import Path

logger = logging.getLogger("veritaxis.credibility.history")

# Graceful import of SQLite persistence layer
try:
    import backend.storage.source_history_db as _history_db
    _HISTORY_DB_AVAILABLE = True
except Exception:
    _HISTORY_DB_AVAILABLE = False


@dataclass
class SourceRecord:
    """A single observation about a source."""
    record_id: str
    source_name: str
    event_type: str  # "publication" | "correction" | "retraction" | "verified_claim" | "false_claim"
    timestamp: datetime
    content_hash: str = ""
    url: str = ""
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SourceProfile:
    """Aggregated profile for a source."""
    source_name: str
    total_publications: int = 0
    corrections: int = 0
    retractions: int = 0
    verified_claims: int = 0
    false_claims: int = 0
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    correction_rate: float = 0.0
    accuracy_rate: float = 0.0


class SourceHistoryTracker:
    """
    Tracks source behaviour over time.
    Persists to a JSON ledger on disk.
    """

    def __init__(self, storage_path: str = "database/credibility"):
        self._storage_path = Path(storage_path)
        self._storage_path.mkdir(parents=True, exist_ok=True)
        self._records: Dict[str, List[SourceRecord]] = {}
        self._profiles: Dict[str, SourceProfile] = {}
        self._load()
        logger.info(f"SourceHistoryTracker loaded ({len(self._profiles)} sources)")

    def record_event(
        self,
        source_name: str,
        event_type: str,
        record_id: str = "",
        content_hash: str = "",
        url: str = "",
        details: Optional[Dict[str, Any]] = None,
    ) -> SourceRecord:
        now = datetime.now(timezone.utc)
        rec = SourceRecord(
            record_id=record_id or f"rec-{len(self._records.get(source_name, []))}",
            source_name=source_name,
            event_type=event_type,
            timestamp=now,
            content_hash=content_hash,
            url=url,
            details=details or {},
        )
        self._records.setdefault(source_name, []).append(rec)
        self._rebuild_profile(source_name)
        self._persist(source_name)

        # Also write to SQLite DB if available
        if _HISTORY_DB_AVAILABLE:
            try:
                _history_db.insert_record(
                    source_name=source_name,
                    event_type=event_type,
                    record_id=rec.record_id,
                    content_hash=content_hash,
                    url=url,
                    details=details,
                )
            except Exception as exc:
                logger.warning("SQLite dual-write failed for %s: %s", source_name, exc)

        return rec

    def get_profile(self, source_name: str) -> Optional[SourceProfile]:
        return self._profiles.get(source_name)

    def get_all_profiles(self) -> List[SourceProfile]:
        return list(self._profiles.values())

    def get_records(self, source_name: str) -> List[SourceRecord]:
        return self._records.get(source_name, [])

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _rebuild_profile(self, source_name: str) -> None:
        recs = self._records.get(source_name, [])
        if not recs:
            return

        profile = SourceProfile(source_name=source_name)
        for r in recs:
            if r.event_type == "publication":
                profile.total_publications += 1
            elif r.event_type == "correction":
                profile.corrections += 1
            elif r.event_type == "retraction":
                profile.retractions += 1
            elif r.event_type == "verified_claim":
                profile.verified_claims += 1
            elif r.event_type == "false_claim":
                profile.false_claims += 1

        profile.first_seen = recs[0].timestamp
        profile.last_seen = recs[-1].timestamp

        total = profile.total_publications or 1
        profile.correction_rate = (profile.corrections + profile.retractions) / total
        verified_total = profile.verified_claims + profile.false_claims
        profile.accuracy_rate = profile.verified_claims / verified_total if verified_total > 0 else 0.5

        self._profiles[source_name] = profile

    def _persist(self, source_name: str) -> None:
        path = self._storage_path / f"{self._safe_name(source_name)}.json"
        data = [asdict(r) for r in self._records.get(source_name, [])]
        path.write_text(json.dumps(data, default=str, indent=2), encoding="utf-8")

    def _load(self) -> None:
        for path in self._storage_path.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if data:
                    source_name = data[0].get("source_name", path.stem)
                    self._records[source_name] = [
                        SourceRecord(**{k: v for k, v in r.items() if k != "timestamp"}, timestamp=datetime.fromisoformat(r["timestamp"]))
                        for r in data
                    ]
                    self._rebuild_profile(source_name)
            except Exception as exc:
                logger.warning(f"Failed to load {path}: {exc}")

    @staticmethod
    def _safe_name(name: str) -> str:
        return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)[:100]
