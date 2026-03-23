"""
Contradiction Logging System
==============================
Append-only, immutable ledger for tracking official claim reversals,
narrative contradictions, and documented reality vs official story gaps.

Source: veritlogicaddon1.md — Contradiction Logging System (v3.0+)

Format per entry:
  {date, old_claim, new_claim, context, intent_mismatch, expertise_mismatch,
   cultural_action, affected_group, evidence_sources, sri, actor}

Visualization: timeline, heatmap (red=intent, orange=expertise mismatch)

Cross-integration:
  - GDF G1 Contradiction Index : auto-logs G1 hits
  - GIM NarrativeDecoder       : official_claim + documented_reality pairs
  - FFPDS P4                   : official story contradictions feed ledger
  - ESA                        : suppression_of_evidence flag triggers log
  - ZNIE                       : contradiction density → entropy score input
"""
from __future__ import annotations

import json
import hashlib
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class ContradictionEntry:
    """A single documented contradiction entry."""
    date:              str            # ISO 8601
    old_claim:         str            # Original official claim
    new_claim:         str            # Revised/contradicting claim or evidence
    context:           str            # Surrounding event context
    actor:             str            # Who made the claim
    source:            str            # Where logged from (GDF, FFPDS, GIM, manual)

    intent_mismatch:   bool   = False  # Red — deliberate deception
    expertise_mismatch:bool   = False  # Orange — incompetence vs deception
    affected_group:    str    = ""
    evidence_sources:  List[str] = field(default_factory=list)
    sri:               float  = 0.8   # Source Reliability Index for this entry

    def uid(self) -> str:
        """Deterministic UID — prevents duplicate entries."""
        raw = f"{self.date}|{self.actor}|{self.old_claim[:50]}|{self.new_claim[:50]}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def severity_color(self) -> str:
        if self.intent_mismatch:      return "RED"
        if self.expertise_mismatch:   return "ORANGE"
        return "YELLOW"

    def to_dict(self) -> dict:
        return {
            "uid":               self.uid(),
            "date":              self.date,
            "actor":             self.actor,
            "old_claim":         self.old_claim[:300],
            "new_claim":         self.new_claim[:300],
            "context":           self.context[:200],
            "source":            self.source,
            "intent_mismatch":   self.intent_mismatch,
            "expertise_mismatch":self.expertise_mismatch,
            "affected_group":    self.affected_group,
            "evidence_sources":  self.evidence_sources[:5],
            "sri":               self.sri,
            "severity":          self.severity_color(),
        }


class ContradictionLogger:
    """
    Append-only contradiction ledger with persistence.

    Usage::
        logger = ContradictionLogger(path="geo_pol_contradictions.jsonl")
        logger.log(ContradictionEntry(
            date="2003-02-05",
            old_claim="Iraq has weapons of mass destruction",
            new_claim="No WMDs found — ISG Report 2004",
            context="Iraq War justification",
            actor="Colin Powell / CIA",
            source="FFPDS_P4",
            intent_mismatch=True,
            evidence_sources=["ISG Final Report 2004", "Downing Street Memo"],
            sri=0.95,
        ))

    Cross-integration::
        # Auto-populate from GDF report
        from layer_2_intelligence.narrative_intelligence.gaslight_detector import GashlightDetector
        gdf = GashlightDetector()
        report = gdf.analyze(text)
        logger.ingest_gdf(report, actor="Unknown", date="2024-01-01")

        # Auto-populate from GIM report
        logger.ingest_gim(gim_report, date="2024-01-01")
    """

    def __init__(self, path: Optional[str] = None) -> None:
        self._path    = Path(path) if path else None
        self._entries: Dict[str, ContradictionEntry] = {}   # uid → entry (dedup)

        if self._path and self._path.exists():
            self._load()

    def log(self, entry: ContradictionEntry) -> str:
        """Append an entry. Returns UID. Silently skips duplicates."""
        uid = entry.uid()
        if uid not in self._entries:
            self._entries[uid] = entry
            if self._path:
                self._append(entry)
        return uid

    def ingest_gdf(
        self, report, actor: str = "Unknown", date: str = None,
    ) -> List[str]:
        """Auto-log contradictions from a GDFReport."""
        uids = []
        date = date or self._now()
        for c in getattr(report, 'contradictions', []):
            entry = ContradictionEntry(
                date=date,
                old_claim=c.get("excerpt", "")[:200],
                new_claim=f"Contradiction signal: {c.get('signal', '')}",
                context="GDF G1 Contradiction Detection",
                actor=actor,
                source="GDF_G1",
                intent_mismatch=True,
                sri=getattr(report, 'confidence', 0.7),
            )
            uids.append(self.log(entry))
        return uids

    def ingest_gim(
        self, gim_report, date: str = None,
    ) -> List[str]:
        """Auto-log GIM narrative official_claim vs documented_reality gaps."""
        uids = []
        date = date or self._now()
        for narrative in getattr(gim_report, 'narratives', []):
            entry = ContradictionEntry(
                date=date,
                old_claim=getattr(narrative, 'official_claim', '')[:200],
                new_claim=getattr(narrative, 'documented_reality', '')[:200],
                context=getattr(narrative, 'topic', ''),
                actor=", ".join(getattr(narrative, 'actors_served', [])[:3]) or "Unknown",
                source="GIM_NARRATIVE",
                intent_mismatch="manufactured" in str(getattr(narrative, 'marker', '')),
                sri=getattr(narrative, 'confidence', 0.7),
            )
            uids.append(self.log(entry))
        return uids

    def ingest_ffpds(self, ffp_event, date: str = None) -> List[str]:
        """Auto-log FFPDS P4 official story contradictions."""
        uids = []
        date = date or self._now()
        for pillar in getattr(ffp_event, 'pillars', []):
            if pillar.pillar_id == 4 and pillar.score > 0.3:
                entry = ContradictionEntry(
                    date=date,
                    old_claim="Official narrative",
                    new_claim=f"Contradiction evidence: {', '.join(pillar.hits[:3])}",
                    context=ffp_event.event_description[:200],
                    actor=", ".join(ffp_event.beneficiary_actors[:2]) or "Unknown",
                    source="FFPDS_P4",
                    intent_mismatch=ffp_event.ffp_score > 0.5,
                    sri=ffp_event.confidence,
                )
                uids.append(self.log(entry))
        return uids

    def query(
        self,
        actor:  Optional[str]  = None,
        source: Optional[str]  = None,
        intent_only: bool      = False,
    ) -> List[ContradictionEntry]:
        """Query the ledger."""
        results = list(self._entries.values())
        if actor:
            results = [e for e in results if actor.lower() in e.actor.lower()]
        if source:
            results = [e for e in results if e.source == source]
        if intent_only:
            results = [e for e in results if e.intent_mismatch]
        return sorted(results, key=lambda e: e.date, reverse=True)

    def density_score(self) -> float:
        """ZNIE entropy input: contradiction density (0–1)."""
        total = len(self._entries)
        intent = sum(1 for e in self._entries.values() if e.intent_mismatch)
        if total == 0:
            return 0.0
        return min((total * 0.02) + (intent / total * 0.5), 1.0)

    def export_jsonl(self, path: str) -> int:
        p = Path(path)
        p.write_text(
            "\n".join(json.dumps(e.to_dict(), ensure_ascii=False)
                      for e in self._entries.values()),
            encoding="utf-8",
        )
        return len(self._entries)

    def summary(self) -> str:
        total  = len(self._entries)
        intent = sum(1 for e in self._entries.values() if e.intent_mismatch)
        return (
            f"Contradiction Ledger: {total} entries | "
            f"Intent mismatch (RED): {intent} | "
            f"Density score: {self.density_score():.3f}"
        )

    # ── Private ───────────────────────────────────────────────────────────────

    def _append(self, entry: ContradictionEntry) -> None:
        try:
            with self._path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry.to_dict(), ensure_ascii=False) + "\n")
        except Exception:
            pass

    def _load(self) -> None:
        try:
            for line in self._path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                raw = json.loads(line)
                entry = ContradictionEntry(
                    date=raw.get("date", ""),
                    old_claim=raw.get("old_claim", ""),
                    new_claim=raw.get("new_claim", ""),
                    context=raw.get("context", ""),
                    actor=raw.get("actor", ""),
                    source=raw.get("source", ""),
                    intent_mismatch=raw.get("intent_mismatch", False),
                    expertise_mismatch=raw.get("expertise_mismatch", False),
                    affected_group=raw.get("affected_group", ""),
                    evidence_sources=raw.get("evidence_sources", []),
                    sri=raw.get("sri", 0.8),
                )
                self._entries[entry.uid()] = entry
        except Exception:
            pass

    def _now(self) -> str:
        import datetime
        return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
