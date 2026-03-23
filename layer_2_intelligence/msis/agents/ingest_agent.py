"""
IngestAgent — MSIS-011 Agent 1

Responsibilities:
  - Receive raw signal payloads (URLs, transcripts, API payloads)
  - Deduplicate against registry by signal_id and content hash
  - Normalize metadata (platform, geo, language, timestamp ISO-8601)
  - Route to registry.signals and flag reach/engagement anomalies
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from ..models import MSISRegistry, Signal, PlatformType, SignalType


@dataclass
class IngestResult:
    accepted: List[str] = field(default_factory=list)   # signal_ids added
    rejected: List[str] = field(default_factory=list)   # signal_ids skipped (dup/invalid)
    flags: List[str]    = field(default_factory=list)   # anomaly flags


class IngestAgent:
    """
    Agent 1 — Signal ingestion, deduplication, and normalization.

    Usage::
        agent = IngestAgent(registry)
        result = agent.run(raw_signals)
    """

    # Reach threshold above which we flag for manual review
    HIGH_REACH_THRESHOLD = 5_000_000

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry
        self._seen_hashes: Dict[str, str] = {}   # content_hash → signal_id

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self, raw_signals: Optional[List[Signal]] = None) -> IngestResult:
        """
        Ingest a list of Signal objects (or re-validate registry.signals if None).
        Returns IngestResult summarising accepted/rejected/flagged signals.
        """
        result = IngestResult()

        targets = raw_signals if raw_signals is not None else list(self.registry.signals.values())

        for sig in targets:
            rejection = self._validate(sig)
            if rejection:
                result.rejected.append(sig.signal_id)
                result.flags.append(f"REJECTED:{sig.signal_id}:{rejection}")
                continue

            h = self._content_hash(sig)
            if h in self._seen_hashes:
                result.rejected.append(sig.signal_id)
                result.flags.append(
                    f"DUPLICATE:{sig.signal_id} matches {self._seen_hashes[h]}"
                )
                continue

            self._seen_hashes[h] = sig.signal_id
            self.registry.signals[sig.signal_id] = sig
            result.accepted.append(sig.signal_id)

            # Anomaly: unusually high reach for a single signal
            if sig.reach_estimate and sig.reach_estimate > self.HIGH_REACH_THRESHOLD:
                result.flags.append(f"HIGH_REACH:{sig.signal_id}:{sig.reach_estimate}")

            # Anomaly: engagement > reach (data error)
            if (sig.reach_estimate and sig.engagement
                    and sig.engagement > sig.reach_estimate):
                result.flags.append(
                    f"ENGAGEMENT_EXCEEDS_REACH:{sig.signal_id}"
                )

        return result

    def normalize_platform(self, raw: str) -> PlatformType:
        """Map a raw platform string to PlatformType enum (best-effort)."""
        mapping = {
            "web":       PlatformType.WEB,
            "twitter":   PlatformType.TWITTER,
            "x":         PlatformType.TWITTER,
            "facebook":  PlatformType.FACEBOOK,
            "youtube":   PlatformType.YOUTUBE,
            "telegram":  PlatformType.TELEGRAM,
            "reddit":    PlatformType.REDDIT,
            "podcast":   PlatformType.PODCAST,
            "wire":      PlatformType.WIRE,
            "broadcast": PlatformType.BROADCAST,
        }
        return mapping.get(raw.lower(), PlatformType.WEB)

    def describe(self) -> dict:
        return {
            "agent": "IngestAgent",
            "role": "MSIS-011 Agent 1 — Signal ingestion and normalization",
            "signals_in_registry": len(self.registry.signals),
            "unique_hashes_tracked": len(self._seen_hashes),
        }

    # ── Internals ───────────────────────────────────────────────────────────

    @staticmethod
    def _content_hash(sig: Signal) -> str:
        return hashlib.md5(
            f"{sig.source_id}|{sig.content_snippet}".encode()
        ).hexdigest()

    @staticmethod
    def _validate(sig: Signal) -> Optional[str]:
        if not sig.signal_id:
            return "missing_signal_id"
        if not sig.source_id:
            return "missing_source_id"
        if not sig.content_snippet:
            return "empty_content"
        return None
