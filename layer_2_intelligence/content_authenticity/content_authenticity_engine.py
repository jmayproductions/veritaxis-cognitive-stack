"""
Content Authenticity Engine (CAE) v1.0
Layer 2 Intelligence — M-194 / Stack AC

AI-generated content detection and authenticity verification.
Perplexity/burstiness analysis, deepfake scoring, content provenance tracking,
and synthetic media forensics — all operating on statistical features.

C2PA-aligned provenance model: content → claim → assertion chain.

Cross-hooks: M-097 evidence_validation_engine, M-055 fact_verification, M-180 narrative_truth
"""

from __future__ import annotations

import hashlib
import math
import re
import statistics
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class ContentOrigin(str, Enum):
    HUMAN         = "Human"
    AI_GENERATED  = "AI Generated"
    AI_ASSISTED   = "AI Assisted"
    SYNTHETIC_MEDIA = "Synthetic Media"
    MANIPULATED   = "Manipulated"
    UNKNOWN       = "Unknown"


class AuthenticityRisk(str, Enum):
    AUTHENTIC    = "Likely Authentic"
    LOW_RISK     = "Low Synthetic Risk"
    MODERATE     = "Moderate Synthetic Risk"
    HIGH         = "High Synthetic Risk"
    SYNTHETIC    = "Almost Certainly Synthetic"


class DeepfakeType(str, Enum):
    FACE_SWAP    = "Face Swap"
    VOICE_CLONE  = "Voice Clone"
    FULL_BODY    = "Full Body Synthesis"
    TEXT_OVERLAY = "Text/Caption Manipulation"
    TEMPORAL     = "Temporal Inconsistency"
    NONE         = "No Deepfake Signal"


class ProvenanceTrustLevel(str, Enum):
    VERIFIED     = "Verified"
    PARTIAL      = "Partial"
    UNVERIFIED   = "Unverified"
    CONTESTED    = "Contested"
    BROKEN_CHAIN = "Broken Chain"


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------

@dataclass
class AITextSignals:
    """Statistical signals from text content."""
    perplexity_score: float         # higher = more human-like (unusual word choices)
    burstiness_score: float         # variance in sentence lengths (low = AI)
    repetition_entropy: float       # phrase repetition index (high = AI)
    vocabulary_richness: float      # type-token ratio
    average_sentence_length: float
    sentence_length_variance: float
    hedge_word_density: float       # "perhaps", "might", "could" density
    passive_voice_ratio: float      # AI tends toward passive
    ai_probability: float           # 0-1 (1 = definitely AI)
    origin: ContentOrigin


@dataclass
class DeepfakeSignals:
    """Visual/audio artifact signals for deepfake assessment."""
    artifact_density: float         # 0-1 (visual compression artifacts)
    temporal_consistency: float     # 0-1 (1 = consistent, 0 = inconsistent)
    facial_landmark_drift: float    # 0-1 (how much face geometry shifts)
    blending_seam_score: float      # 0-1 (edge blending artifacts)
    audio_spectral_anomaly: float   # 0-1 (voice synthesis artifacts)
    deepfake_probability: float     # 0-1
    detected_types: List[DeepfakeType]
    confidence: float               # 0-1 (analysis confidence)


@dataclass
class ProvenanceClaim:
    """Single C2PA-inspired provenance assertion."""
    claim_id: str                   # SHA-256 fingerprint
    timestamp: float
    actor_id: str                   # who made this claim
    action: str                     # "created", "modified", "published", "transcribed"
    content_hash: str               # hash of content at time of claim
    signature_valid: bool           # whether digital signature verifies
    parent_claim_id: Optional[str]  # for chained provenance


@dataclass
class ProvenanceChain:
    """C2PA-aligned content provenance chain."""
    content_hash: str
    claims: List[ProvenanceClaim]
    trust_level: ProvenanceTrustLevel
    chain_breaks: int               # count of broken chain links
    origin_actor: Optional[str]
    chain_integrity_score: float    # 0-1


@dataclass
class AuthenticityReport:
    """Full content authenticity assessment."""
    content_id: str                 # SHA-256 of content
    content_type: str               # "text", "image", "video", "audio"
    ai_text_signals: Optional[AITextSignals]
    deepfake_signals: Optional[DeepfakeSignals]
    provenance_chain: Optional[ProvenanceChain]
    overall_origin: ContentOrigin
    authenticity_risk: AuthenticityRisk
    synthetic_probability: float    # 0-1 composite
    key_findings: List[str]
    recommended_actions: List[str]

    # Cross-module outputs
    znie_entropy_boost: float = 0.0
    esa_deception_modifier: float = 1.0
    nprs_manipulation_delta: float = 0.0


# ---------------------------------------------------------------------------
# 1. AI Text Detector (perplexity + burstiness)
# ---------------------------------------------------------------------------

class AITextDetector:
    """
    Detects AI-generated text using:
    - Burstiness: human text has high sentence-length variance; AI is uniform
    - Vocabulary richness: type-token ratio
    - Hedge word density: AI overuses hedging
    - Passive voice ratio: AI tends passive
    - Repetition entropy: AI repeats phrases more

    Reference: Gehrmann et al. 2019 (GLTR), Tian et al. 2023 (GPTZero heuristics)
    """

    # Common hedge words
    _HEDGE_WORDS = {
        "perhaps", "might", "could", "may", "possibly", "likely",
        "generally", "typically", "often", "usually", "tends to",
        "it appears", "it seems", "arguably", "potentially",
        "in many cases", "some believe", "it is worth noting",
        "it is important to", "it should be noted",
    }

    # Passive voice signal patterns
    _PASSIVE_RE = re.compile(
        r'\b(is|are|was|were|be|been|being)\s+\w+ed\b', re.IGNORECASE
    )

    def detect(self, text: str) -> AITextSignals:
        """Analyze text for AI generation signals."""
        if not text or len(text.strip()) < 50:
            return AITextSignals(
                perplexity_score=0.5, burstiness_score=0.5,
                repetition_entropy=0.5, vocabulary_richness=0.5,
                average_sentence_length=0.0, sentence_length_variance=0.0,
                hedge_word_density=0.0, passive_voice_ratio=0.0,
                ai_probability=0.5, origin=ContentOrigin.UNKNOWN,
            )

        # Tokenize into sentences and words
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        sentences = [s for s in sentences if s.strip()]
        words_list = text.lower().split()
        word_count = len(words_list)

        # Sentence length statistics
        sent_lens = [len(s.split()) for s in sentences]
        avg_sent_len = statistics.mean(sent_lens) if sent_lens else 0.0
        sent_len_var = statistics.stdev(sent_lens) if len(sent_lens) > 1 else 0.0

        # Burstiness: coefficient of variation of sentence lengths
        # Human: CV > 0.6; AI: CV < 0.4
        cv = sent_len_var / max(avg_sent_len, 1.0)
        burstiness = min(1.0, cv)

        # Vocabulary richness: type-token ratio (TTR)
        unique_words = len(set(words_list))
        ttr = unique_words / max(word_count, 1)

        # Perplexity proxy: word rarity score (longer/rarer words = higher = more human)
        rare_word_count = sum(1 for w in words_list if len(w) > 7)
        perplexity_proxy = min(1.0, rare_word_count / max(word_count * 0.15, 1))

        # Hedge word density
        text_l = text.lower()
        hedge_hits = sum(1 for h in self._HEDGE_WORDS if h in text_l)
        hedge_density = min(1.0, hedge_hits / max(len(sentences), 1) * 0.3)

        # Passive voice ratio
        passive_matches = len(self._PASSIVE_RE.findall(text))
        passive_ratio = min(1.0, passive_matches / max(len(sentences), 1) * 0.5)

        # Repetition entropy: phrase repetition index
        bigrams: Dict[str, int] = {}
        for i in range(len(words_list) - 1):
            bg = f"{words_list[i]} {words_list[i+1]}"
            bigrams[bg] = bigrams.get(bg, 0) + 1
        repeated = sum(1 for c in bigrams.values() if c > 1)
        repetition_entropy = min(1.0, repeated / max(len(bigrams), 1))

        # AI probability composite
        # High burstiness = human; low burstiness = AI
        ai_prob = min(1.0, max(0.0, (
            (1.0 - burstiness) * 0.35 +      # low variance = AI
            (1.0 - ttr) * 0.20 +              # low vocabulary richness = AI
            hedge_density * 0.15 +            # more hedges = AI
            passive_ratio * 0.15 +            # more passive = AI
            repetition_entropy * 0.15         # more repetition = AI
        )))

        if ai_prob > 0.75:
            origin = ContentOrigin.AI_GENERATED
        elif ai_prob > 0.50:
            origin = ContentOrigin.AI_ASSISTED
        else:
            origin = ContentOrigin.HUMAN

        return AITextSignals(
            perplexity_score=round(perplexity_proxy, 3),
            burstiness_score=round(burstiness, 3),
            repetition_entropy=round(repetition_entropy, 3),
            vocabulary_richness=round(ttr, 3),
            average_sentence_length=round(avg_sent_len, 1),
            sentence_length_variance=round(sent_len_var, 2),
            hedge_word_density=round(hedge_density, 3),
            passive_voice_ratio=round(passive_ratio, 3),
            ai_probability=round(ai_prob, 3),
            origin=origin,
        )


# ---------------------------------------------------------------------------
# 2. Deepfake Scorer
# ---------------------------------------------------------------------------

class DeepfakeScorer:
    """
    Statistical deepfake assessment from observable media features.
    Operates on provided feature vectors (not raw pixels/audio).
    Features are extracted externally (e.g., via CV pipeline) and
    passed as normalized scores (0-1).
    """

    def score(
        self,
        artifact_density: float = 0.0,
        temporal_consistency: float = 1.0,
        facial_landmark_drift: float = 0.0,
        blending_seam_score: float = 0.0,
        audio_spectral_anomaly: float = 0.0,
        content_type: str = "video",
    ) -> DeepfakeSignals:
        """
        Score deepfake probability from feature inputs.

        Args (all 0-1):
            artifact_density:        JPEG/compression artifact level
            temporal_consistency:    Frame-to-frame consistency (1=good)
            facial_landmark_drift:   Face geometry instability
            blending_seam_score:     Edge blending artifact detection
            audio_spectral_anomaly:  Voice synthesis artifact level
        """
        # Deepfake probability weighted composite
        if content_type == "video":
            dp = (
                artifact_density * 0.20 +
                (1.0 - temporal_consistency) * 0.30 +
                facial_landmark_drift * 0.25 +
                blending_seam_score * 0.15 +
                audio_spectral_anomaly * 0.10
            )
        elif content_type == "image":
            dp = (
                artifact_density * 0.30 +
                facial_landmark_drift * 0.35 +
                blending_seam_score * 0.35
            )
        elif content_type == "audio":
            dp = audio_spectral_anomaly * 0.80 + artifact_density * 0.20
        else:
            dp = statistics.mean([
                artifact_density, 1 - temporal_consistency,
                facial_landmark_drift, blending_seam_score, audio_spectral_anomaly,
            ])

        dp = min(1.0, max(0.0, dp))

        # Detect specific deepfake types
        detected: List[DeepfakeType] = []
        if facial_landmark_drift > 0.4 or blending_seam_score > 0.4:
            detected.append(DeepfakeType.FACE_SWAP)
        if audio_spectral_anomaly > 0.5:
            detected.append(DeepfakeType.VOICE_CLONE)
        if temporal_consistency < 0.4:
            detected.append(DeepfakeType.TEMPORAL)
        if artifact_density > 0.6 and not detected:
            detected.append(DeepfakeType.FULL_BODY)
        if not detected:
            detected.append(DeepfakeType.NONE)

        # Analysis confidence: based on which features were provided
        provided_features = sum([
            artifact_density > 0,
            temporal_consistency < 1.0,
            facial_landmark_drift > 0,
            blending_seam_score > 0,
            audio_spectral_anomaly > 0,
        ])
        confidence = min(0.9, 0.3 + provided_features * 0.12)

        return DeepfakeSignals(
            artifact_density=round(artifact_density, 3),
            temporal_consistency=round(temporal_consistency, 3),
            facial_landmark_drift=round(facial_landmark_drift, 3),
            blending_seam_score=round(blending_seam_score, 3),
            audio_spectral_anomaly=round(audio_spectral_anomaly, 3),
            deepfake_probability=round(dp, 3),
            detected_types=detected,
            confidence=round(confidence, 3),
        )


# ---------------------------------------------------------------------------
# 3. Provenance Tracker (C2PA-aligned)
# ---------------------------------------------------------------------------

class ProvenanceTracker:
    """
    C2PA (Coalition for Content Provenance and Authenticity) inspired
    provenance chain building and verification.

    Claims are chained via parent_claim_id, each with a content hash
    at time of action. Broken chains indicate tampering or gaps.
    """

    def create_chain(self, content: str) -> ProvenanceChain:
        """Initialize a new provenance chain for a piece of content."""
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        return ProvenanceChain(
            content_hash=content_hash,
            claims=[],
            trust_level=ProvenanceTrustLevel.UNVERIFIED,
            chain_breaks=0,
            origin_actor=None,
            chain_integrity_score=1.0,
        )

    def add_claim(
        self,
        chain: ProvenanceChain,
        actor_id: str,
        action: str,
        content_at_time: str,
        signature_valid: bool = True,
    ) -> ProvenanceClaim:
        """Append a new provenance claim to an existing chain."""
        content_hash = hashlib.sha256(content_at_time.encode()).hexdigest()
        parent_id = chain.claims[-1].claim_id if chain.claims else None

        claim_data = f"{actor_id}:{action}:{content_hash}:{time.time()}"
        claim_id = hashlib.sha256(claim_data.encode()).hexdigest()[:32]

        claim = ProvenanceClaim(
            claim_id=claim_id,
            timestamp=time.time(),
            actor_id=actor_id,
            action=action,
            content_hash=content_hash,
            signature_valid=signature_valid,
            parent_claim_id=parent_id,
        )

        chain.claims.append(claim)

        # Update chain integrity
        self._update_chain_integrity(chain)

        return claim

    def verify_chain(self, chain: ProvenanceChain) -> ProvenanceChain:
        """Re-verify the chain and update trust level."""
        self._update_chain_integrity(chain)
        return chain

    def _update_chain_integrity(self, chain: ProvenanceChain) -> None:
        claims = chain.claims
        if not claims:
            chain.trust_level = ProvenanceTrustLevel.UNVERIFIED
            chain.chain_integrity_score = 0.0
            return

        # Count broken links and invalid signatures
        breaks = 0
        invalid_sigs = 0
        for i, claim in enumerate(claims):
            if i > 0:
                expected_parent = claims[i - 1].claim_id
                if claim.parent_claim_id != expected_parent:
                    breaks += 1
            if not claim.signature_valid:
                invalid_sigs += 1

        chain.chain_breaks = breaks
        chain.origin_actor = claims[0].actor_id

        # Integrity score
        total = len(claims)
        integrity = 1.0 - (breaks + invalid_sigs * 0.5) / max(total, 1)
        chain.chain_integrity_score = round(max(0.0, integrity), 3)

        # Trust level
        if breaks > 0:
            chain.trust_level = ProvenanceTrustLevel.BROKEN_CHAIN
        elif invalid_sigs > 0:
            chain.trust_level = ProvenanceTrustLevel.CONTESTED
        elif integrity > 0.9:
            chain.trust_level = ProvenanceTrustLevel.VERIFIED
        elif integrity > 0.6:
            chain.trust_level = ProvenanceTrustLevel.PARTIAL
        else:
            chain.trust_level = ProvenanceTrustLevel.UNVERIFIED


# ---------------------------------------------------------------------------
# 4. Content Authenticity Engine (Orchestrator)
# ---------------------------------------------------------------------------

class ContentAuthenticityEngine:
    """
    M-194 CAE — master authenticity verification orchestrator.
    Runs AI text detection, deepfake scoring, and provenance verification
    to produce a unified AuthenticityReport.
    """

    def __init__(self) -> None:
        self.ai_text_detector = AITextDetector()
        self.deepfake_scorer  = DeepfakeScorer()
        self.provenance_tracker = ProvenanceTracker()

    def analyze_text(
        self,
        content: str,
        actor_id: str = "unknown",
        provenance_claims: Optional[List[Dict[str, Any]]] = None,
    ) -> AuthenticityReport:
        """Full authenticity assessment for text content."""
        content_id = hashlib.sha256(content.encode()).hexdigest()[:16]

        ai_signals = self.ai_text_detector.detect(content)

        # Provenance chain
        chain = self.provenance_tracker.create_chain(content)
        if provenance_claims:
            for pc in provenance_claims:
                self.provenance_tracker.add_claim(
                    chain,
                    actor_id=pc.get("actor_id", "unknown"),
                    action=pc.get("action", "published"),
                    content_at_time=content,
                    signature_valid=pc.get("signature_valid", True),
                )

        return self._build_report(
            content_id=content_id,
            content_type="text",
            ai_signals=ai_signals,
            deepfake_signals=None,
            chain=chain,
        )

    def analyze_media(
        self,
        content_id: str,
        content_type: str = "video",
        artifact_density: float = 0.0,
        temporal_consistency: float = 1.0,
        facial_landmark_drift: float = 0.0,
        blending_seam_score: float = 0.0,
        audio_spectral_anomaly: float = 0.0,
        text_caption: str = "",
        provenance_claims: Optional[List[Dict[str, Any]]] = None,
    ) -> AuthenticityReport:
        """Full authenticity assessment for media content."""
        deepfake_signals = self.deepfake_scorer.score(
            artifact_density=artifact_density,
            temporal_consistency=temporal_consistency,
            facial_landmark_drift=facial_landmark_drift,
            blending_seam_score=blending_seam_score,
            audio_spectral_anomaly=audio_spectral_anomaly,
            content_type=content_type,
        )

        ai_signals = self.ai_text_detector.detect(text_caption) if text_caption else None

        chain = self.provenance_tracker.create_chain(content_id)
        if provenance_claims:
            for pc in provenance_claims:
                self.provenance_tracker.add_claim(
                    chain,
                    actor_id=pc.get("actor_id", "unknown"),
                    action=pc.get("action", "published"),
                    content_at_time=content_id,
                    signature_valid=pc.get("signature_valid", True),
                )

        return self._build_report(
            content_id=content_id[:16],
            content_type=content_type,
            ai_signals=ai_signals,
            deepfake_signals=deepfake_signals,
            chain=chain,
        )

    def _build_report(
        self,
        content_id: str,
        content_type: str,
        ai_signals: Optional[AITextSignals],
        deepfake_signals: Optional[DeepfakeSignals],
        chain: ProvenanceChain,
    ) -> AuthenticityReport:
        # Composite synthetic probability
        probs: List[float] = []
        if ai_signals:
            probs.append(ai_signals.ai_probability)
        if deepfake_signals:
            probs.append(deepfake_signals.deepfake_probability)
        if chain.chain_breaks > 0:
            probs.append(0.6)

        synthetic_prob = statistics.mean(probs) if probs else 0.0

        # Overall origin
        if deepfake_signals and deepfake_signals.deepfake_probability > 0.6:
            origin = ContentOrigin.SYNTHETIC_MEDIA
        elif ai_signals and ai_signals.origin == ContentOrigin.AI_GENERATED:
            origin = ContentOrigin.AI_GENERATED
        elif ai_signals and ai_signals.origin == ContentOrigin.AI_ASSISTED:
            origin = ContentOrigin.AI_ASSISTED
        elif synthetic_prob > 0.5:
            origin = ContentOrigin.MANIPULATED
        else:
            origin = ContentOrigin.HUMAN

        # Risk band
        if synthetic_prob > 0.85:
            risk = AuthenticityRisk.SYNTHETIC
        elif synthetic_prob > 0.65:
            risk = AuthenticityRisk.HIGH
        elif synthetic_prob > 0.40:
            risk = AuthenticityRisk.MODERATE
        elif synthetic_prob > 0.20:
            risk = AuthenticityRisk.LOW_RISK
        else:
            risk = AuthenticityRisk.AUTHENTIC

        # Findings
        findings: List[str] = []
        if ai_signals:
            findings.append(
                f"AI text probability: {ai_signals.ai_probability:.0%} "
                f"(burstiness={ai_signals.burstiness_score:.2f}, "
                f"vocabulary={ai_signals.vocabulary_richness:.2f})"
            )
        if deepfake_signals:
            types = [t.value for t in deepfake_signals.detected_types if t != DeepfakeType.NONE]
            findings.append(
                f"Deepfake probability: {deepfake_signals.deepfake_probability:.0%} "
                f"{'[' + ', '.join(types) + ']' if types else '(none)'}"
            )
        if chain.trust_level != ProvenanceTrustLevel.VERIFIED:
            findings.append(f"Provenance: {chain.trust_level.value} (breaks={chain.chain_breaks})")

        actions: List[str] = []
        if synthetic_prob > 0.65:
            actions.append("Flag for human review before publication")
            actions.append("Request original source material and chain-of-custody")
        if chain.chain_breaks > 0:
            actions.append("Investigate broken provenance chain links")
        if not actions:
            actions.append("Content passes basic authenticity checks")

        # Cross-module outputs
        znie_boost = min(0.4, synthetic_prob * 0.4)
        esa_mod = 0.80 if synthetic_prob > 0.65 else 1.0
        nprs_delta = min(2.0, synthetic_prob * 2.0)  # adds to NPRS score

        return AuthenticityReport(
            content_id=content_id,
            content_type=content_type,
            ai_text_signals=ai_signals,
            deepfake_signals=deepfake_signals,
            provenance_chain=chain,
            overall_origin=origin,
            authenticity_risk=risk,
            synthetic_probability=round(synthetic_prob, 3),
            key_findings=findings,
            recommended_actions=actions,
            znie_entropy_boost=round(znie_boost, 3),
            esa_deception_modifier=esa_mod,
            nprs_manipulation_delta=round(nprs_delta, 3),
        )


def create_content_authenticity_engine() -> ContentAuthenticityEngine:
    return ContentAuthenticityEngine()
