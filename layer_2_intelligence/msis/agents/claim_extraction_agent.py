"""
ClaimExtractionAgent — MSIS-011 Agent 2

Responsibilities:
  - Scan registry.signals for unprocessed content snippets
  - Extract sentence-level claims and assign canonical forms
  - Deduplicate claims by canonical form across signals
  - Assign extracted claims to existing clusters (best-match by entity overlap)
  - Persist new claims to registry.claims
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from ..models import MSISRegistry, Claim, ClaimStance


@dataclass
class ExtractionResult:
    extracted: List[str]  = field(default_factory=list)  # claim_ids created
    duplicates: List[str] = field(default_factory=list)  # canonical forms already present
    unassigned: List[str] = field(default_factory=list)  # claim_ids with no cluster match
    flags: List[str]      = field(default_factory=list)


class ClaimExtractionAgent:
    """
    Agent 2 — Sentence-level claim extraction and canonicalization.

    In production this would call an NLP model. Here it uses rule-based
    heuristics (sentence splitting + keyword matching) sufficient for the
    seed data and unit tests.

    Usage::
        agent = ClaimExtractionAgent(registry)
        result = agent.run()
    """

    # Keywords that shift stance classification
    OPPOSITION_MARKERS = frozenset([
        "no", "not", "never", "deny", "denies", "denied",
        "reject", "rejects", "false", "misleading",
    ])

    def __init__(self, registry: MSISRegistry) -> None:
        self.registry = registry
        self._canonical_index: Dict[str, str] = {}   # canonical → claim_id

    # ── Public API ──────────────────────────────────────────────────────────

    def run(self) -> ExtractionResult:
        """
        Process all signals in the registry.
        Returns ExtractionResult with created claim IDs, duplicates, and flags.
        """
        result = ExtractionResult()
        self._build_canonical_index()

        for sig_id, sig in self.registry.signals.items():
            sentences = self._split_sentences(sig.content_snippet)

            for i, sentence in enumerate(sentences):
                canonical = self._canonicalize(sentence)

                if canonical in self._canonical_index:
                    result.duplicates.append(canonical)
                    continue

                claim_id = f"clm_auto_{sig_id}_{i:02d}"
                stance   = self._classify_stance(sentence)
                cluster  = self._assign_cluster(sentence)

                claim = Claim(
                    claim_id     = claim_id,
                    signal_id    = sig_id,
                    text         = sentence.strip(),
                    canonical_form = canonical,
                    entities     = self._extract_entities(sentence),
                    cluster_id   = cluster,
                    stance       = stance,
                    source_ids   = [sig.source_id],
                )

                self.registry.claims[claim_id] = claim
                self._canonical_index[canonical] = claim_id
                result.extracted.append(claim_id)

                if cluster is None:
                    result.unassigned.append(claim_id)
                    result.flags.append(f"NO_CLUSTER:{claim_id}")

        return result

    def describe(self) -> dict:
        return {
            "agent": "ClaimExtractionAgent",
            "role": "MSIS-011 Agent 2 — Claim extraction and canonicalization",
            "claims_in_registry": len(self.registry.claims),
            "canonical_index_size": len(self._canonical_index),
        }

    # ── Internals ───────────────────────────────────────────────────────────

    def _build_canonical_index(self) -> None:
        """Prime index from existing claims to avoid re-extracting seeded data."""
        for cid, claim in self.registry.claims.items():
            self._canonical_index[claim.canonical_form] = cid

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        """Naive sentence splitter on . ! ? boundaries."""
        parts = re.split(r'(?<=[.!?])\s+', text.strip())
        return [p for p in parts if len(p) > 20]

    @staticmethod
    def _canonicalize(sentence: str) -> str:
        """Lowercase, strip punctuation, collapse whitespace."""
        s = sentence.lower()
        s = re.sub(r"[^\w\s]", "", s)
        s = re.sub(r"\s+", "_", s.strip())
        return s[:120]

    def _classify_stance(self, sentence: str) -> ClaimStance:
        words: Set[str] = set(sentence.lower().split())
        if words & self.OPPOSITION_MARKERS:
            return ClaimStance.CONTRADICTION
        return ClaimStance.SUPPORT

    def _assign_cluster(self, sentence: str) -> Optional[str]:
        """Keyword-based cluster assignment."""
        sl = sentence.lower()
        if any(k in sl for k in ["immigra", "border", "deporta", "asylum", "invasion"]):
            return "cluster_immigration"
        if any(k in sl for k in ["climate", "carbon", "emission", "temperature", "celsius",
                                   "sea level", "noaa", "2°c"]):
            return "cluster_climate"
        if any(k in sl for k in ["imf", "austerity", "debt", "loan", "subsidy", "poverty",
                                   "ecuador", "fiscal"]):
            return "cluster_austerity"
        return None

    @staticmethod
    def _extract_entities(sentence: str) -> List[str]:
        """Return capitalized tokens as a proxy for named-entity extraction."""
        tokens = sentence.split()
        return list({t.strip(".,;:\"'()") for t in tokens
                     if t and t[0].isupper() and len(t) > 2})[:8]
