"""
DriftCorpusIngester — parses geopol_drift.md / cultural_drift.md and
exposes their JSONL records as queryable Python objects.

Both source files embed records as line-by-line quoted fields within a
chat-export transcript.  The ingester uses regex to extract structured
records without requiring the files to be valid JSON.

Usage::
    from layer_2_intelligence.institutional_drift.drift_corpus_ingester import (
        DriftCorpusIngester, DriftRecord,
    )

    ingester = DriftCorpusIngester()
    ingester.load_file("/path/to/geopol_drift.md",  corpus="geopol")
    ingester.load_file("/path/to/cultural_drift.md", corpus="cultural")

    records = ingester.query(topic="crusade")
    era     = ingester.filter_era(1000, 1400)
    mech    = ingester.filter_mechanism("religious doctrine")
    summary = ingester.summary()
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# DriftRecord — normalised record from either corpus
# ---------------------------------------------------------------------------

@dataclass
class DriftRecord:
    entry_id:   str
    topic:      str
    dominant_justification:   str
    later_scholarship:        str
    justification_mechanisms: List[str]
    timeline_drift_mechanisms: List[str]
    corpus: str = "unknown"          # "geopol" | "cultural"
    chunk_id: Optional[int] = None
    era_start: Optional[int] = None  # parsed from entry_id or chunk metadata
    era_end:   Optional[int] = None

    def matches_keyword(self, keyword: str) -> bool:
        kw = keyword.lower()
        return (kw in self.topic.lower()
                or kw in self.dominant_justification.lower()
                or kw in self.later_scholarship.lower())

    def to_dict(self) -> Dict:
        return {
            "entry_id":  self.entry_id,
            "corpus":    self.corpus,
            "topic":     self.topic,
            "dominant":  self.dominant_justification[:120],
            "hindsight": self.later_scholarship[:120],
            "mechanisms": self.justification_mechanisms,
        }


# ---------------------------------------------------------------------------
# Corpus ingester
# ---------------------------------------------------------------------------

class DriftCorpusIngester:
    """
    Parses drift corpus MD files and provides query interface.

    Record extraction strategy:
      1. Find blocks that contain "entry_id" followed by "topic",
         "dominant_public_justification", "later_scholarship_indicates"
      2. Extract quoted string values for each field
      3. Extract list values for mechanism arrays
    """

    # Regex patterns
    _RE_ENTRY_ID   = re.compile(r'"entry_id"\s*:\s*"([^"]+)"')
    _RE_TOPIC      = re.compile(r'"topic"\s*:\s*"([^"]+)"')
    _RE_DOMINANT   = re.compile(r'"dominant_public_justification"\s*:\s*"((?:[^"\\]|\\.)+)"')
    _RE_HINDSIGHT  = re.compile(r'"later_scholarship_indicates"\s*:\s*"((?:[^"\\]|\\.)+)"')
    _RE_CHUNK_ID   = re.compile(r'"chunk_id"\s*:\s*(\d+)')

    # List arrays — capture comma-separated quoted items
    _RE_MECH_BLOCK = re.compile(
        r'"justification_mechanisms"\s*:\s*\[(.*?)\]', re.DOTALL
    )
    _RE_DRIFT_BLOCK = re.compile(
        r'"timeline_drift_mechanisms"\s*:\s*\[(.*?)\]', re.DOTALL
    )
    _RE_LIST_ITEM  = re.compile(r'"([^"]+)"')

    def __init__(self) -> None:
        self._records: List[DriftRecord] = []

    # ------------------------------------------------------------------ #
    # Loading                                                              #
    # ------------------------------------------------------------------ #

    def load_file(self, path: str, corpus: str = "unknown") -> int:
        """
        Parse a drift MD file and add its records.
        Returns the count of records loaded from this file.
        """
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                content = fh.read()
        except FileNotFoundError:
            return 0

        loaded = self._parse(content, corpus)
        self._records.extend(loaded)
        return len(loaded)

    def _parse(self, content: str, corpus: str) -> List[DriftRecord]:
        records: List[DriftRecord] = []

        # Split on entry_id anchors — each anchor starts a new record block
        # We look for "entry_id": "XXX" and take a window of chars after it
        for m in self._RE_ENTRY_ID.finditer(content):
            entry_id = m.group(1)
            start    = m.start()
            # Take a 3000-char window after the entry_id for the rest of fields
            window   = content[start: start + 3000]

            topic_m     = self._RE_TOPIC.search(window)
            dominant_m  = self._RE_DOMINANT.search(window)
            hindsight_m = self._RE_HINDSIGHT.search(window)

            if not (topic_m and dominant_m and hindsight_m):
                continue

            mech_m  = self._RE_MECH_BLOCK.search(window)
            drift_m = self._RE_DRIFT_BLOCK.search(window)

            mechs  = self._extract_list(mech_m.group(1)  if mech_m  else "")
            drifts = self._extract_list(drift_m.group(1) if drift_m else "")

            # Chunk id — look backwards from start
            pre_window  = content[max(0, start - 500): start]
            chunk_m     = self._RE_CHUNK_ID.findall(pre_window)
            chunk_id    = int(chunk_m[-1]) if chunk_m else None

            era_start, era_end = self._parse_era(entry_id)

            records.append(DriftRecord(
                entry_id   = entry_id,
                topic      = topic_m.group(1).strip(),
                dominant_justification  = dominant_m.group(1).strip(),
                later_scholarship       = hindsight_m.group(1).strip(),
                justification_mechanisms  = mechs,
                timeline_drift_mechanisms = drifts,
                corpus   = corpus,
                chunk_id = chunk_id,
                era_start = era_start,
                era_end   = era_end,
            ))

        return records

    @staticmethod
    def _extract_list(block: str) -> List[str]:
        return [m.group(1).strip() for m in DriftCorpusIngester._RE_LIST_ITEM.finditer(block)]

    @staticmethod
    def _parse_era(entry_id: str):
        """
        Attempt to extract era year range from chunk notation.
        Entry IDs like 'C3-E005' → chunk 3; chunk metadata not always available.
        Returns (None, None) when undetermined.
        """
        # Some entry_ids embed years: "1300-1500-E001"
        year_m = re.search(r'(\d{4})', entry_id)
        if year_m:
            y = int(year_m.group(1))
            return y, y + 50
        return None, None

    # ------------------------------------------------------------------ #
    # Query interface                                                      #
    # ------------------------------------------------------------------ #

    @property
    def records(self) -> List[DriftRecord]:
        return list(self._records)

    def query(self, topic: str = "", corpus: Optional[str] = None) -> List[DriftRecord]:
        """Full-text search across topic, dominant, and hindsight fields."""
        results = self._records
        if corpus:
            results = [r for r in results if r.corpus == corpus]
        if topic:
            results = [r for r in results if r.matches_keyword(topic)]
        return results

    def filter_era(self, start_year: int, end_year: int) -> List[DriftRecord]:
        """Return records whose era_start falls within [start_year, end_year]."""
        return [
            r for r in self._records
            if r.era_start is not None and start_year <= r.era_start <= end_year
        ]

    def filter_mechanism(self, mechanism_keyword: str) -> List[DriftRecord]:
        """Return records that list a given justification mechanism."""
        kw = mechanism_keyword.lower()
        return [
            r for r in self._records
            if any(kw in m.lower() for m in r.justification_mechanisms)
        ]

    def filter_drift_mechanism(self, drift_keyword: str) -> List[DriftRecord]:
        """Return records that list a given timeline drift mechanism."""
        kw = drift_keyword.lower()
        return [
            r for r in self._records
            if any(kw in m.lower() for m in r.timeline_drift_mechanisms)
        ]

    def corpus_breakdown(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for r in self._records:
            counts[r.corpus] = counts.get(r.corpus, 0) + 1
        return counts

    def top_mechanisms(self, n: int = 10) -> List[tuple]:
        """Most frequent justification mechanisms across all records."""
        freq: Dict[str, int] = {}
        for r in self._records:
            for m in r.justification_mechanisms:
                freq[m] = freq.get(m, 0) + 1
        return sorted(freq.items(), key=lambda x: -x[1])[:n]

    def summary(self) -> Dict:
        return {
            "total_records": len(self._records),
            "corpus_breakdown": self.corpus_breakdown(),
            "top_mechanisms": self.top_mechanisms(5),
            "era_coverage": {
                "earliest": min((r.era_start for r in self._records if r.era_start), default=None),
                "latest":   max((r.era_end   for r in self._records if r.era_end),   default=None),
            },
        }

    # ------------------------------------------------------------------ #
    # InstitutionalDriftDetector bridge                                   #
    # ------------------------------------------------------------------ #

    def to_drift_snapshots(
        self, keyword: str = "", corpus: Optional[str] = None
    ) -> List[Dict]:
        """
        Convert matching records to JustificationSnapshot-compatible dicts.
        Used to feed InstitutionalDriftDetector programmatically.

        Each record becomes a snapshot dict with:
          period, stated_mandate, actual_behavior_score (heuristic),
          public_trust, accountability_score, transparency_score,
          mission_creep_count, exception_count, signals
        """
        results = self.query(topic=keyword, corpus=corpus)
        snapshots = []

        for r in results:
            # Heuristic scoring from mechanism signals
            n_mechs   = len(r.justification_mechanisms)
            n_drifts  = len(r.timeline_drift_mechanisms)
            # More drift mechanisms → lower scores
            trust = max(1.0, 8.0 - n_drifts * 0.5)
            behav = max(1.0, 9.0 - n_mechs  * 0.4)
            acc   = max(1.0, 7.0 - n_drifts * 0.4)
            transp = max(1.0, 8.0 - n_mechs * 0.3)

            snapshots.append({
                "entry_id":               r.entry_id,
                "topic":                  r.topic,
                "period":                 str(r.era_start or "unknown"),
                "stated_mandate":         r.dominant_justification[:200],
                "hindsight_reframe":      r.later_scholarship[:200],
                "actual_behavior_score":  round(behav, 2),
                "public_trust":           round(trust, 2),
                "accountability_score":   round(acc, 2),
                "transparency_score":     round(transp, 2),
                "mission_creep_count":    n_drifts,
                "exception_count":        max(0, n_mechs - 2),
                "justification_mechanisms": r.justification_mechanisms,
                "drift_mechanisms":        r.timeline_drift_mechanisms,
                "corpus":                  r.corpus,
            })

        return snapshots
