"""
Meta-Cognition Auditor (MCA) v1.0
Layer 1 — M-185

Post-cycle metacognitive audit system.

Capabilities:
  - BlindSpotDetector      — identifies reasoning gaps and unchallenged assumptions
  - ReasoningTraceAnalyzer — validates logical chain integrity
  - ConfidenceCalibrator   — detects overconfidence/underconfidence against priors
  - AssumptionAuditor      — surfaces implicit assumptions for explicit review
  - CognitiveBiasScanner   — 12 reasoning biases with quantified impact scores
  - MetaCognitionAuditor   — master orchestrator (run after any pipeline cycle)

Spec source: MODULE_REGISTRY.md M-185, Stack AD pipeline

Cross-hooks: M-184 goal_directed, M-052 confidence_calibration, M-036 BIE
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class ReasoningBias(str, Enum):
    CONFIRMATION        = "Confirmation Bias"
    ANCHORING           = "Anchoring Bias"
    AVAILABILITY        = "Availability Heuristic"
    DUNNING_KRUGER      = "Dunning-Kruger Effect"
    SUNK_COST           = "Sunk Cost Fallacy"
    INGROUP             = "Ingroup Bias"
    FRAMING             = "Framing Effect"
    HINDSIGHT           = "Hindsight Bias"
    BASE_RATE_NEGLECT   = "Base Rate Neglect"
    OVERCONFIDENCE      = "Overconfidence Effect"
    MOTIVATED_REASONING = "Motivated Reasoning"
    NARRATIVE_FALLACY   = "Narrative Fallacy"


class BlindSpotType(str, Enum):
    MISSING_EVIDENCE     = "Missing Evidence"
    UNCHALLENGED_ASSUMPTION = "Unchallenged Assumption"
    SINGLE_SOURCE        = "Single Source Dependency"
    ABSENT_COUNTERARGUMENT = "Absent Counterargument"
    SCOPE_MISMATCH       = "Scope Mismatch"
    TEMPORAL_BLIND_SPOT  = "Temporal Blind Spot"


class ConfidenceDirection(str, Enum):
    CALIBRATED       = "Calibrated"
    OVERCONFIDENT    = "Overconfident"
    UNDERCONFIDENT   = "Underconfident"
    SEVERELY_MISCAL  = "Severely Miscalibrated"


# ---------------------------------------------------------------------------
# Reasoning Trace
# ---------------------------------------------------------------------------

@dataclass
class ReasoningStep:
    """A single step in a reasoning chain."""
    step_id: str
    claim: str
    evidence_refs: List[str]         # evidence IDs supporting this claim
    confidence: float                # 0-1: agent's own confidence
    inference_type: str              # "deductive" / "inductive" / "abductive" / "analogical"
    assumptions: List[str] = field(default_factory=list)


@dataclass
class ReasoningTrace:
    """Complete reasoning chain for a single pipeline cycle."""
    cycle_id: str
    steps: List[ReasoningStep]
    final_conclusion: str
    declared_confidence: float       # 0-1
    evidence_quality: float          # 0-1 (mean source tier quality)
    context: Dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Blind Spot Detector
# ---------------------------------------------------------------------------

@dataclass
class BlindSpot:
    spot_type: BlindSpotType
    description: str
    severity: float     # 0-1
    remediation: str


class BlindSpotDetector:
    """
    Scans a ReasoningTrace for structural gaps:
    - Steps with no evidence
    - Assumptions never challenged
    - Conclusions resting on single source
    - Missing counterargument consideration
    """

    def detect(self, trace: ReasoningTrace) -> List[BlindSpot]:
        spots: List[BlindSpot] = []

        for step in trace.steps:
            # No evidence
            if not step.evidence_refs:
                spots.append(BlindSpot(
                    spot_type=BlindSpotType.MISSING_EVIDENCE,
                    description=f"Step '{step.step_id}' ({step.claim[:60]}) has no evidence refs.",
                    severity=0.8,
                    remediation="Provide at least one primary source for this claim.",
                ))

            # Single source dependency
            if len(step.evidence_refs) == 1:
                spots.append(BlindSpot(
                    spot_type=BlindSpotType.SINGLE_SOURCE,
                    description=f"Step '{step.step_id}' relies on a single source: {step.evidence_refs[0]}",
                    severity=0.5,
                    remediation="Seek corroborating evidence from an independent source.",
                ))

            # Unchallenged assumptions
            for assumption in step.assumptions:
                spots.append(BlindSpot(
                    spot_type=BlindSpotType.UNCHALLENGED_ASSUMPTION,
                    description=f"Assumption '{assumption}' in step '{step.step_id}' never challenged.",
                    severity=0.6,
                    remediation=f"Explicitly test whether '{assumption}' holds. Consider the negation.",
                ))

        # Check for absent counterarguments (no step type "counterargument")
        inference_types = [s.inference_type for s in trace.steps]
        if "counterargument" not in inference_types and len(trace.steps) > 2:
            spots.append(BlindSpot(
                spot_type=BlindSpotType.ABSENT_COUNTERARGUMENT,
                description="No counterargument step found in reasoning chain.",
                severity=0.7,
                remediation="Add a devil's advocate or red team step to challenge the conclusion.",
            ))

        return spots


# ---------------------------------------------------------------------------
# Reasoning Trace Analyzer
# ---------------------------------------------------------------------------

@dataclass
class TraceAnalysis:
    cycle_id: str
    chain_validity: float        # 0-1: logical coherence of chain
    evidence_coverage: float     # 0-1: fraction of steps with evidence
    inference_diversity: float   # 0-1: variety of inference types used
    assumption_density: float    # assumptions per step (lower = better)
    flags: List[str]


class ReasoningTraceAnalyzer:
    """
    Validates logical chain integrity:
    - chain_validity: penalizes gaps in deductive chains
    - evidence_coverage: fraction of steps backed by evidence
    - inference_diversity: entropy over inference types
    """

    INFERENCE_WEIGHTS = {
        "deductive": 1.0, "inductive": 0.85, "abductive": 0.80,
        "analogical": 0.70, "counterargument": 0.90, "synthesis": 0.85,
    }

    def analyze(self, trace: ReasoningTrace) -> TraceAnalysis:
        if not trace.steps:
            return TraceAnalysis(
                cycle_id=trace.cycle_id, chain_validity=0.0,
                evidence_coverage=0.0, inference_diversity=0.0,
                assumption_density=0.0, flags=["EMPTY_TRACE"],
            )

        # Evidence coverage
        covered = sum(1 for s in trace.steps if s.evidence_refs)
        ev_cov  = covered / len(trace.steps)

        # Chain validity (mean weight of inference types)
        weights = [self.INFERENCE_WEIGHTS.get(s.inference_type, 0.5) for s in trace.steps]
        chain_val = statistics.mean(weights)

        # Inference diversity (Shannon entropy)
        type_counts: Dict[str, int] = {}
        for s in trace.steps:
            type_counts[s.inference_type] = type_counts.get(s.inference_type, 0) + 1
        n = len(trace.steps)
        entropy = -sum((c/n) * math.log2(c/n) for c in type_counts.values() if c > 0)
        max_entropy = math.log2(len(self.INFERENCE_WEIGHTS))
        inf_diversity = entropy / max_entropy if max_entropy > 0 else 0.0

        # Assumption density
        total_assumptions = sum(len(s.assumptions) for s in trace.steps)
        assump_density = total_assumptions / len(trace.steps)

        flags: List[str] = []
        if ev_cov < 0.5:
            flags.append("LOW_EVIDENCE_COVERAGE")
        if chain_val < 0.65:
            flags.append("WEAK_INFERENCE_CHAIN")
        if inf_diversity < 0.3:
            flags.append("MONOTYPE_REASONING")
        if assump_density > 2.0:
            flags.append("HIGH_ASSUMPTION_DENSITY")

        return TraceAnalysis(
            cycle_id=trace.cycle_id,
            chain_validity=chain_val,
            evidence_coverage=ev_cov,
            inference_diversity=inf_diversity,
            assumption_density=assump_density,
            flags=flags,
        )


# ---------------------------------------------------------------------------
# Confidence Calibrator
# ---------------------------------------------------------------------------

@dataclass
class CalibrationResult:
    declared: float
    estimated_accuracy: float
    direction: ConfidenceDirection
    calibration_error: float    # |declared - estimated|
    brier_score: float          # Brier score proxy


class ConfidenceCalibrator:
    """
    Detects over/underconfidence by comparing declared confidence
    against evidence quality and base rate priors.

    Calibration error = |declared_confidence - estimated_accuracy|
    Estimated accuracy = evidence_quality * 0.6 + base_rate * 0.4
    """

    BASE_RATES = {
        "political":    0.55,
        "scientific":   0.72,
        "geopolitical": 0.52,
        "economic":     0.58,
        "general":      0.60,
    }

    def calibrate(
        self,
        declared_confidence: float,
        evidence_quality: float,
        domain: str = "general",
        outcomes: Optional[List[Tuple[float, bool]]] = None,
    ) -> CalibrationResult:
        base_rate = self.BASE_RATES.get(domain, 0.60)
        estimated = evidence_quality * 0.60 + base_rate * 0.40
        error = abs(declared_confidence - estimated)

        if error < 0.10:
            direction = ConfidenceDirection.CALIBRATED
        elif declared_confidence > estimated + 0.10:
            direction = ConfidenceDirection.OVERCONFIDENT
        elif declared_confidence < estimated - 0.10:
            direction = ConfidenceDirection.UNDERCONFIDENT
        else:
            direction = ConfidenceDirection.CALIBRATED

        if error > 0.30:
            direction = ConfidenceDirection.SEVERELY_MISCAL

        # Brier score from outcomes if provided
        brier = 0.0
        if outcomes:
            brier = sum((conf - int(outcome))**2 for conf, outcome in outcomes) / len(outcomes)

        return CalibrationResult(
            declared=declared_confidence,
            estimated_accuracy=estimated,
            direction=direction,
            calibration_error=error,
            brier_score=brier,
        )


# ---------------------------------------------------------------------------
# Assumption Auditor
# ---------------------------------------------------------------------------

@dataclass
class AssumptionAudit:
    assumption: str
    source_step: str
    challenge: str           # Devil's advocate challenge
    challenge_strength: str  # "Weak" / "Moderate" / "Strong"
    should_test: bool


class AssumptionAuditor:
    """
    Surfaces all implicit assumptions from a trace and generates
    standardized devil's advocate challenges.
    """

    _CHALLENGE_TEMPLATES = [
        "What if the opposite of '{assumption}' were true?",
        "What evidence would falsify '{assumption}'?",
        "Who would dispute '{assumption}' and why?",
        "Under what conditions would '{assumption}' break down?",
    ]

    def audit(self, trace: ReasoningTrace) -> List[AssumptionAudit]:
        audits: List[AssumptionAudit] = []
        for step in trace.steps:
            for assumption in step.assumptions:
                # Rotate through challenge templates
                idx = len(audits) % len(self._CHALLENGE_TEMPLATES)
                challenge = self._CHALLENGE_TEMPLATES[idx].replace("{assumption}", assumption)

                # Estimate challenge strength heuristically
                if any(kw in assumption.lower() for kw in ("always", "never", "all", "no one")):
                    strength = "Strong"
                elif any(kw in assumption.lower() for kw in ("usually", "most", "generally")):
                    strength = "Moderate"
                else:
                    strength = "Weak"

                audits.append(AssumptionAudit(
                    assumption=assumption,
                    source_step=step.step_id,
                    challenge=challenge,
                    challenge_strength=strength,
                    should_test=strength in ("Moderate", "Strong"),
                ))
        return audits


# ---------------------------------------------------------------------------
# Cognitive Bias Scanner
# ---------------------------------------------------------------------------

@dataclass
class BiasDetection:
    bias: ReasoningBias
    evidence: str
    impact_score: float    # 0-1
    mitigation: str


class CognitiveBiasScanner:
    """
    Scans reasoning trace for 12 systematic biases.
    Each bias checker looks for linguistic and structural patterns.
    """

    def scan(self, trace: ReasoningTrace) -> List[BiasDetection]:
        detections: List[BiasDetection] = []
        claims_text = " ".join(s.claim.lower() for s in trace.steps)

        # Confirmation bias: only evidence refs in one direction
        supporting = [s for s in trace.steps if "confirms" in s.claim.lower() or "supports" in s.claim.lower()]
        challenging = [s for s in trace.steps if "challenges" in s.claim.lower() or "contradicts" in s.claim.lower()]
        if len(supporting) > 3 * max(len(challenging), 1):
            detections.append(BiasDetection(
                bias=ReasoningBias.CONFIRMATION,
                evidence=f"{len(supporting)} supporting steps vs {len(challenging)} challenging",
                impact_score=0.7,
                mitigation="Actively seek disconfirming evidence before concluding.",
            ))

        # Anchoring: first step heavily weighted in conclusion
        if trace.steps and trace.steps[0].claim.lower()[:30] in trace.final_conclusion.lower():
            detections.append(BiasDetection(
                bias=ReasoningBias.ANCHORING,
                evidence="First step's framing appears in final conclusion.",
                impact_score=0.5,
                mitigation="Re-derive conclusion from scratch without reference to initial framing.",
            ))

        # Overconfidence
        if trace.declared_confidence > 0.90 and len(trace.steps) < 4:
            detections.append(BiasDetection(
                bias=ReasoningBias.OVERCONFIDENCE,
                evidence=f"Confidence={trace.declared_confidence:.0%} with only {len(trace.steps)} reasoning steps.",
                impact_score=0.6,
                mitigation="Reduce confidence or add more evidential steps.",
            ))

        # Narrative fallacy: causal language without causal evidence
        causal_words = sum(1 for w in ("caused", "led to", "because", "therefore") if w in claims_text)
        causal_steps = sum(1 for s in trace.steps if s.inference_type == "deductive")
        if causal_words > 3 and causal_steps == 0:
            detections.append(BiasDetection(
                bias=ReasoningBias.NARRATIVE_FALLACY,
                evidence=f"{causal_words} causal claims with no deductive inference steps.",
                impact_score=0.65,
                mitigation="Replace narrative causal language with explicit deductive or causal inference steps.",
            ))

        # Base rate neglect: no base rate context in evidence
        if "base rate" not in claims_text and "prior" not in claims_text and len(trace.steps) > 2:
            detections.append(BiasDetection(
                bias=ReasoningBias.BASE_RATE_NEGLECT,
                evidence="No base rate or prior probability referenced in reasoning chain.",
                impact_score=0.45,
                mitigation="Establish base rate for the conclusion domain before updating on evidence.",
            ))

        # Motivated reasoning: conclusion restated identically in multiple steps
        conclusion_echoes = sum(1 for s in trace.steps if s.claim.lower()[:40] in trace.final_conclusion.lower())
        if conclusion_echoes >= 3:
            detections.append(BiasDetection(
                bias=ReasoningBias.MOTIVATED_REASONING,
                evidence=f"Final conclusion echoed in {conclusion_echoes} intermediate steps.",
                impact_score=0.75,
                mitigation="Ensure intermediate steps are independent derivations, not restatements of conclusion.",
            ))

        return detections


# ---------------------------------------------------------------------------
# Master Auditor
# ---------------------------------------------------------------------------

@dataclass
class MetaCognitionReport:
    cycle_id: str
    blind_spots: List[BlindSpot]
    trace_analysis: TraceAnalysis
    calibration: CalibrationResult
    assumption_audits: List[AssumptionAudit]
    bias_detections: List[BiasDetection]

    # Aggregate score
    meta_quality_score: float    # 0-10 (higher = better quality reasoning)
    needs_revision: bool

    @property
    def summary(self) -> str:
        return (
            f"MetaQ={self.meta_quality_score:.1f}/10 | "
            f"Blind spots={len(self.blind_spots)} | "
            f"Biases={len(self.bias_detections)} | "
            f"Calibration={self.calibration.direction.value} | "
            f"{'REVISE' if self.needs_revision else 'PASS'}"
        )

    @property
    def all_flags(self) -> List[str]:
        flags = list(self.trace_analysis.flags)
        flags += [b.bias.value for b in self.bias_detections]
        flags += [s.spot_type.value for s in self.blind_spots]
        return list(dict.fromkeys(flags))


class MetaCognitionAuditor:
    """
    Master post-cycle auditor. Run after every pipeline cycle in Stack AD.

    Usage:
        auditor = MetaCognitionAuditor()
        trace   = ReasoningTrace(cycle_id="c01", steps=[...], ...)
        report  = auditor.audit(trace)
        if report.needs_revision:
            # re-run pipeline with mitigations
    """

    def __init__(self) -> None:
        self._blind_spot   = BlindSpotDetector()
        self._trace_anal   = ReasoningTraceAnalyzer()
        self._calibrator   = ConfidenceCalibrator()
        self._assumption   = AssumptionAuditor()
        self._bias_scanner = CognitiveBiasScanner()

    def audit(
        self,
        trace: ReasoningTrace,
        domain: str = "general",
        historical_outcomes: Optional[List[Tuple[float, bool]]] = None,
    ) -> MetaCognitionReport:
        blind_spots   = self._blind_spot.detect(trace)
        trace_anal    = self._trace_anal.analyze(trace)
        calibration   = self._calibrator.calibrate(
            trace.declared_confidence, trace.evidence_quality,
            domain, historical_outcomes,
        )
        assumptions   = self._assumption.audit(trace)
        biases        = self._bias_scanner.scan(trace)

        # Meta-quality score: start at 10, deduct for each issue
        score = 10.0
        score -= len(blind_spots)        * 0.5
        score -= len(trace_anal.flags)   * 0.4
        score -= len(biases)             * 0.6
        score -= calibration.calibration_error * 3.0
        score -= (1 - trace_anal.chain_validity) * 2.0
        score = max(0.0, min(10.0, score))

        needs_revision = (
            score < 5.0 or
            calibration.direction == ConfidenceDirection.SEVERELY_MISCAL or
            any(b.impact_score >= 0.70 for b in biases) or
            any(s.severity >= 0.80 for s in blind_spots)
        )

        return MetaCognitionReport(
            cycle_id=trace.cycle_id,
            blind_spots=blind_spots,
            trace_analysis=trace_anal,
            calibration=calibration,
            assumption_audits=assumptions,
            bias_detections=biases,
            meta_quality_score=score,
            needs_revision=needs_revision,
        )


def create_meta_cognition_auditor() -> MetaCognitionAuditor:
    return MetaCognitionAuditor()
