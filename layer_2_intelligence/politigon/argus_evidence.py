"""
Argus Evidence Engine
======================
Trust-scored evidentiary analysis system for claims, sources, and documents.

Core trust formula (from polalgo.md):
    trust = ch * 0.5 + rep * 0.4 + ver * 0.1

Where:
    ch  = chain-of-custody score   (0–1): document provenance continuity
    rep = source reputation score  (0–1): historical accuracy + institutional standing
    ver = verification score       (0–1): independent corroboration count

Additional capabilities:
    - Claim decomposition: breaks compound claims into atomic assertions
    - Contradiction detection: cross-references assertions against known-fact ledger
    - Evidence tier classification: FOIA / Primary / Secondary / Tertiary / Hearsay
    - Epistemic confidence: Bayesian confidence interval on trust score
    - ESA modifiers: fabricated_evidence, suppression_of_evidence, cherry_picking
    - ZNIE contribution: STD axis boost (narrative contradiction density)

Cross-integration:
    - ContradictionLogger: Argus feeds contradiction UIDs downstream
    - ESA: trust < 0.3 triggers fabricated_evidence modifier
    - ZNIE: low-trust claims boost STD (source trustworthiness dimension)
    - VeritaxisBridge: Stage 6 (Contradiction Log) can consume Argus output

Spec source: polalgo.md (Argus Evidence Engine section)
"""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Enums ──────────────────────────────────────────────────────────────────

class EvidenceTier(str, Enum):
    FOIA      = "FOIA"        # Government release under FOIA request
    PRIMARY   = "primary"     # Original document / direct testimony
    SECONDARY = "secondary"   # Reported by original witness source
    TERTIARY  = "tertiary"    # Third-hand / aggregated reporting
    HEARSAY   = "hearsay"     # Unverifiable chain


class EvidenceStatus(str, Enum):
    VERIFIED    = "VERIFIED"
    CORROBORATED = "CORROBORATED"
    UNVERIFIED  = "UNVERIFIED"
    CONTESTED   = "CONTESTED"
    FABRICATED  = "FABRICATED"   # Trust score < 0.15


class ClaimType(str, Enum):
    FACTUAL      = "factual"       # Empirically verifiable
    CAUSAL       = "causal"        # A caused B
    STATISTICAL  = "statistical"   # Quantitative claim
    TESTIMONIAL  = "testimonial"   # Witness-based
    DOCUMENTARY  = "documentary"   # Based on documents
    INFERENTIAL  = "inferential"   # Derived from other facts


# ── Data structures ─────────────────────────────────────────────────────────

@dataclass
class Source:
    """Evidentiary source with trust components."""
    source_id: str
    name: str
    url: Optional[str] = None
    tier: EvidenceTier = EvidenceTier.SECONDARY
    chain_of_custody: float = 0.5   # ch: 0–1
    reputation: float = 0.5         # rep: 0–1
    verification: float = 0.0       # ver: 0–1
    institutional: bool = False
    government: bool = False
    peer_reviewed: bool = False

    @property
    def trust_score(self) -> float:
        """Core Argus trust formula: ch*0.5 + rep*0.4 + ver*0.1"""
        return (
            self.chain_of_custody * 0.5
            + self.reputation      * 0.4
            + self.verification    * 0.1
        )


@dataclass
class Claim:
    """Atomic evidentiary assertion."""
    claim_id: str
    text: str
    claim_type: ClaimType
    sources: List[Source] = field(default_factory=list)
    contradicts: List[str] = field(default_factory=list)  # claim_ids this contradicts
    supports: List[str]    = field(default_factory=list)   # claim_ids this supports
    tags: List[str]        = field(default_factory=list)

    @property
    def uid(self) -> str:
        return hashlib.sha256(self.text.encode()).hexdigest()[:16]


@dataclass
class EvidencePacket:
    """Full evidentiary packet for a subject/claim set."""
    subject: str
    claims: List[Claim]
    sources: List[Source]
    trust_score: float              # 0–1, weighted aggregate
    confidence_interval: Tuple[float, float]  # (lo, hi) 95% CI
    status: EvidenceStatus
    tier: EvidenceTier
    contradiction_uids: List[str]   # UIDs for ContradictionLogger
    esa_modifiers: List[str]
    znie_std_boost: float
    flags: List[str]
    summary: str


# ── Argus Engine ────────────────────────────────────────────────────────────

class ArgusEvidenceEngine:
    """
    Trust-scored evidentiary analysis system.

    Usage::
        argus = ArgusEvidenceEngine()

        src = Source(
            source_id="s1", name="The Guardian",
            tier=EvidenceTier.SECONDARY,
            chain_of_custody=0.80,
            reputation=0.75,
            verification=0.40,
        )
        claim = Claim(
            claim_id="c1",
            text="AIPAC donated $2M to Senator X's campaign in Q3 2024.",
            claim_type=ClaimType.FACTUAL,
            sources=[src],
        )
        packet = argus.evaluate(subject="AIPAC Campaign Finance", claims=[claim])
        print(packet.trust_score, packet.status, packet.znie_std_boost)
    """

    # Trust thresholds
    VERIFIED_THRESHOLD     = 0.80
    CORROBORATED_THRESHOLD = 0.55
    CONTESTED_THRESHOLD    = 0.30
    FABRICATED_THRESHOLD   = 0.15

    # Tier weights for source aggregation
    TIER_WEIGHTS: Dict[EvidenceTier, float] = {
        EvidenceTier.FOIA:      1.20,
        EvidenceTier.PRIMARY:   1.00,
        EvidenceTier.SECONDARY: 0.80,
        EvidenceTier.TERTIARY:  0.55,
        EvidenceTier.HEARSAY:   0.30,
    }

    def evaluate(
        self,
        subject: str,
        claims: List[Claim],
        known_facts: Optional[List[str]] = None,
    ) -> EvidencePacket:
        """
        Evaluate a set of claims and return a full EvidencePacket.

        known_facts: optional list of established fact strings for
                     contradiction detection.
        """
        all_sources = [s for c in claims for s in c.sources]
        trust = self._aggregate_trust(all_sources)
        ci    = self._confidence_interval(trust, len(all_sources))

        # Contradiction detection
        contradiction_uids = self._detect_contradictions(claims, known_facts or [])

        # Status classification
        status = self._classify_status(trust, contradiction_uids)

        # Tier from best source
        tier = self._best_tier(all_sources)

        # ESA modifiers
        esa, flags = self._esa_flags(trust, contradiction_uids, all_sources, claims)

        # ZNIE STD boost: low trust + contradictions raises STD
        # Formula: (1-trust) * 10 + len(contradictions)*2, capped at 20
        znie_boost = min(20.0, (1.0 - trust) * 10.0 + len(contradiction_uids) * 2.0)

        return EvidencePacket(
            subject=subject,
            claims=claims,
            sources=all_sources,
            trust_score=round(trust, 4),
            confidence_interval=(round(ci[0], 4), round(ci[1], 4)),
            status=status,
            tier=tier,
            contradiction_uids=contradiction_uids,
            esa_modifiers=esa,
            znie_std_boost=round(znie_boost, 2),
            flags=flags,
            summary=self._summarize(subject, trust, status, contradiction_uids, tier),
        )

    def decompose_compound_claim(self, compound: str) -> List[str]:
        """
        Split a compound claim into atomic assertions using simple
        conjunction and semicolon splitting. Returns list of atomic strings.
        """
        # Split on conjunctions and punctuation
        atoms = re.split(r'\band\b|;|,\s+(?=\w)', compound, flags=re.IGNORECASE)
        return [a.strip() for a in atoms if a.strip()]

    def cross_reference(
        self, claim: Claim, fact_ledger: List[str]
    ) -> Tuple[bool, List[str]]:
        """
        Check a claim against a fact ledger.
        Returns (has_contradiction, list_of_contradicting_facts).
        """
        hits = []
        claim_lower = claim.text.lower()
        for fact in fact_ledger:
            # Detect negation patterns
            fact_lower = fact.lower()
            if self._contradicts_heuristic(claim_lower, fact_lower):
                hits.append(fact)
        return bool(hits), hits

    # ── Internal helpers ────────────────────────────────────────────────────

    def _aggregate_trust(self, sources: List[Source]) -> float:
        if not sources:
            return 0.0
        weighted_sum  = sum(
            s.trust_score * self.TIER_WEIGHTS.get(s.tier, 0.80)
            for s in sources
        )
        weight_total = sum(
            self.TIER_WEIGHTS.get(s.tier, 0.80) for s in sources
        )
        raw = weighted_sum / weight_total if weight_total > 0 else 0.0

        # Bonus: multiple independent sources
        if len(sources) >= 3:
            raw = min(1.0, raw * 1.10)
        if len(sources) >= 5:
            raw = min(1.0, raw * 1.05)

        # Peer-reviewed / FOIA bonus
        if any(s.peer_reviewed for s in sources):
            raw = min(1.0, raw + 0.05)
        if any(s.tier == EvidenceTier.FOIA for s in sources):
            raw = min(1.0, raw + 0.08)

        return raw

    def _confidence_interval(
        self, trust: float, n: int, z: float = 1.96
    ) -> Tuple[float, float]:
        """Wilson score interval for a proportion."""
        if n == 0:
            return (0.0, 1.0)
        denominator = 1 + z ** 2 / n
        center = (trust + z ** 2 / (2 * n)) / denominator
        spread = z * math.sqrt(trust * (1 - trust) / n + z ** 2 / (4 * n ** 2)) / denominator
        return (max(0.0, center - spread), min(1.0, center + spread))

    def _detect_contradictions(
        self, claims: List[Claim], known_facts: List[str]
    ) -> List[str]:
        uids: List[str] = []
        # Cross-claim contradictions
        for i, a in enumerate(claims):
            for j, b in enumerate(claims):
                if i >= j:
                    continue
                if b.claim_id in a.contradicts or a.claim_id in b.contradicts:
                    uid = hashlib.sha256(
                        f"{a.claim_id}:{b.claim_id}".encode()
                    ).hexdigest()[:16]
                    uids.append(uid)
        # Against known facts
        for claim in claims:
            _, hits = self.cross_reference(claim, known_facts)
            for h in hits:
                uid = hashlib.sha256(
                    f"{claim.claim_id}:{h}".encode()
                ).hexdigest()[:16]
                uids.append(uid)
        return list(set(uids))

    def _classify_status(
        self, trust: float, contradiction_uids: List[str]
    ) -> EvidenceStatus:
        if trust < self.FABRICATED_THRESHOLD:
            return EvidenceStatus.FABRICATED
        if contradiction_uids:
            return EvidenceStatus.CONTESTED
        if trust >= self.VERIFIED_THRESHOLD:
            return EvidenceStatus.VERIFIED
        if trust >= self.CORROBORATED_THRESHOLD:
            return EvidenceStatus.CORROBORATED
        return EvidenceStatus.UNVERIFIED

    def _best_tier(self, sources: List[Source]) -> EvidenceTier:
        if not sources:
            return EvidenceTier.HEARSAY
        order = [EvidenceTier.FOIA, EvidenceTier.PRIMARY, EvidenceTier.SECONDARY,
                 EvidenceTier.TERTIARY, EvidenceTier.HEARSAY]
        tiers = {s.tier for s in sources}
        for t in order:
            if t in tiers:
                return t
        return EvidenceTier.HEARSAY

    def _esa_flags(
        self,
        trust: float,
        contradiction_uids: List[str],
        sources: List[Source],
        claims: List[Claim],
    ) -> Tuple[List[str], List[str]]:
        esa: List[str] = []
        flags: List[str] = []

        if trust < self.FABRICATED_THRESHOLD:
            esa.append("fabricated_evidence")
            flags.append("FABRICATED_EVIDENCE_FLAG")
        elif trust < self.CONTESTED_THRESHOLD:
            esa.append("cherry_picking")
            flags.append("LOW_TRUST_WARNING")

        if contradiction_uids:
            esa.append("suppression_of_evidence")
            flags.append(f"CONTRADICTIONS_DETECTED:{len(contradiction_uids)}")

        if not sources:
            esa.append("lack_of_evidence")
            flags.append("NO_SOURCES")

        if any(s.government for s in sources) and trust >= 0.70:
            flags.append("GOVERNMENT_CORROBORATED")

        if all(s.institutional for s in sources) and len(sources) >= 2:
            flags.append("INSTITUTIONAL_CONSENSUS")

        return list(set(esa)), flags

    def _summarize(
        self,
        subject: str,
        trust: float,
        status: EvidenceStatus,
        contradiction_uids: List[str],
        tier: EvidenceTier,
    ) -> str:
        return (
            f"Argus | {subject}: trust={trust:.3f} [{status.value}] "
            f"tier={tier.value}, contradictions={len(contradiction_uids)}"
        )

    @staticmethod
    def _contradicts_heuristic(claim: str, fact: str) -> bool:
        """
        Simple negation heuristic: if fact contains key nouns from claim
        but claim adds a negation that fact doesn't have (or vice versa).
        """
        negations = {"not", "no", "never", "false", "deny", "denied", "untrue"}
        claim_words = set(claim.split())
        fact_words  = set(fact.split())
        claim_negs  = claim_words & negations
        fact_negs   = fact_words  & negations
        # Shared nouns but opposite negation state = likely contradiction
        shared_nouns = (claim_words - negations) & (fact_words - negations)
        if len(shared_nouns) >= 3 and claim_negs != fact_negs:
            return True
        return False


# ── Convenience factory ─────────────────────────────────────────────────────

def quick_source(
    name: str,
    reputation: float,
    tier: EvidenceTier = EvidenceTier.SECONDARY,
    chain: float = 0.70,
    verification: float = 0.10,
) -> Source:
    """Shortcut: build a Source with minimal input."""
    return Source(
        source_id=hashlib.sha256(name.encode()).hexdigest()[:8],
        name=name,
        tier=tier,
        chain_of_custody=chain,
        reputation=reputation,
        verification=verification,
    )


def quick_claim(
    text: str,
    sources: List[Source],
    claim_type: ClaimType = ClaimType.FACTUAL,
) -> Claim:
    """Shortcut: build a Claim from text + sources."""
    return Claim(
        claim_id=hashlib.sha256(text.encode()).hexdigest()[:8],
        text=text,
        claim_type=claim_type,
        sources=sources,
    )
