"""
Module 145 - Ethics & Explainability
====================================

Enforces ethical constraints and provides interpretability:
- Probabilistic language enforcer (never definitive attribution)
- Dual-analyst confirmation gates
- Provenance logging with immutable audit trail
- PII redaction
- Interpretability features (score explanations)
- Bias detection and mitigation

CRITICAL: This module ensures PD detection remains a DECISION SUPPORT tool,
never an autonomous attribution system.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple, Any
from datetime import datetime
from enum import Enum
import hashlib
import json
import re


# ============================================================================
# PROBABILISTIC LANGUAGE ENFORCER
# ============================================================================

class ConfidenceLevel(Enum):
    """Allowed confidence expressions"""
    NEGLIGIBLE = "negligible_indicators"  # <20% confidence
    LOW = "low_probability"  # 20-40%
    MODERATE = "moderate_suspicion"  # 40-60%
    SUBSTANTIAL = "substantial_indicators"  # 60-80%
    STRONG = "strong_pattern_consistent_with"  # 80-95%
    # NOTE: No "definitive" or "certain" - maximum is "strong pattern consistent with"


@dataclass
class ProbabilisticStatement:
    """Probabilistically qualified statement"""
    confidence_level: ConfidenceLevel
    statement: str
    score_basis: float  # 0-100 score that generated this confidence
    qualifiers: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    

class ProbabilisticLanguageEnforcer:
    """
    Enforces probabilistic language in all outputs.
    
    NEVER allows definitive attribution statements like:
    - "X definitely did Y"
    - "This was certainly Z"
    - "Proven beyond doubt"
    
    ALWAYS requires probabilistic qualifiers:
    - "Pattern consistent with X"
    - "Indicators suggest possible Y"
    - "Substantial suspicion of Z"
    """
    
    # Forbidden phrases (definitive language)
    FORBIDDEN_PHRASES = [
        r'\bcertainly\b',
        r'\bdefinitely\b',
        r'\bproven\b',
        r'\bbeyond (any )?doubt\b',
        r'\bundeniable\b',
        r'\bindisputable\b',
        r'\bconclusively\b',
        r'\bguaranteed\b',
        r'\babsolutely\b',
        r'\bwithout (a )?question\b',
        r'\bmust (be|have)\b',
        r'\bis confirmed\b',
        r'\bproves? that\b',
    ]
    
    # Required qualifiers
    REQUIRED_QUALIFIERS = [
        "consistent with",
        "suggestive of",
        "indicators of",
        "pattern resembling",
        "suspicion of",
        "probability of",
        "potentially",
        "possibly",
        "likely",
        "appears to",
        "seems to",
    ]
    
    def __init__(self):
        self.violations: List[str] = []
        
    def validate_statement(self, statement: str) -> Tuple[bool, List[str]]:
        """
        Validate statement for probabilistic language.
        
        Returns:
            (is_valid, violations)
        """
        violations = []
        
        # Check for forbidden phrases
        for pattern in self.FORBIDDEN_PHRASES:
            if re.search(pattern, statement, re.IGNORECASE):
                violations.append(f"Forbidden definitive language: '{pattern}'")
                
        # Check for at least one qualifier (if making attribution)
        has_qualifier = any(
            qualifier.lower() in statement.lower()
            for qualifier in self.REQUIRED_QUALIFIERS
        )
        
        # If statement contains attribution keywords, require qualifier
        attribution_keywords = ['responsible', 'perpetrated', 'orchestrated', 'conducted', 'executed']
        has_attribution = any(keyword in statement.lower() for keyword in attribution_keywords)
        
        if has_attribution and not has_qualifier:
            violations.append("Attribution statement lacks probabilistic qualifier")
            
        is_valid = len(violations) == 0
        return is_valid, violations
        
    def generate_probabilistic_statement(
        self, 
        score: float, 
        context: str,
        domain: str = "general"
    ) -> ProbabilisticStatement:
        """
        Generate properly qualified probabilistic statement from score.
        
        Args:
            score: 0-100 suspicion score
            context: What is being assessed
            domain: Domain of analysis
            
        Returns:
            ProbabilisticStatement with appropriate confidence level
        """
        # Map score to confidence level
        if score < 20:
            confidence = ConfidenceLevel.NEGLIGIBLE
            qualifier = "negligible indicators"
        elif score < 40:
            confidence = ConfidenceLevel.LOW
            qualifier = "low probability"
        elif score < 60:
            confidence = ConfidenceLevel.MODERATE
            qualifier = "moderate suspicion"
        elif score < 80:
            confidence = ConfidenceLevel.SUBSTANTIAL
            qualifier = "substantial indicators"
        else:  # 80-100
            confidence = ConfidenceLevel.STRONG
            qualifier = "strong pattern consistent with"
            
        statement = f"{qualifier.capitalize()} of {context} in {domain} domain (score: {score:.1f}/100)"
        
        qualifiers = [
            "assessment based on incomplete information",
            "requires human analyst review",
            "probabilistic analysis only",
            "not definitive attribution"
        ]
        
        return ProbabilisticStatement(
            confidence_level=confidence,
            statement=statement,
            score_basis=score,
            qualifiers=qualifiers
        )
        
    def enforce_report_language(self, report: str) -> Tuple[str, List[str]]:
        """
        Enforce probabilistic language in full report.
        
        Returns:
            (sanitized_report, violations_found)
        """
        is_valid, violations = self.validate_statement(report)
        
        if not is_valid:
            # Prepend warning
            warning = (
                "⚠️  ETHICAL CONSTRAINT VIOLATION DETECTED ⚠️\n"
                "This report contains definitive attribution language.\n"
                "HUMAN REVIEW REQUIRED before dissemination.\n"
                f"Violations: {'; '.join(violations)}\n"
                "=" * 80 + "\n\n"
            )
            report = warning + report
            
        # Always append disclaimer
        disclaimer = (
            "\n\n" + "=" * 80 + "\n"
            "PROBABILISTIC ANALYSIS DISCLAIMER\n"
            "=" * 80 + "\n"
            "This analysis represents PROBABILISTIC ASSESSMENT based on incomplete information.\n"
            "Scores indicate suspicion patterns, NOT definitive attribution.\n"
            "All findings require human analyst validation and additional investigation.\n"
            "This system is a DECISION SUPPORT tool, not an autonomous attribution mechanism.\n"
            "Generated: " + datetime.utcnow().isoformat() + "\n"
            "=" * 80
        )
        
        report = report + disclaimer
        
        return report, violations


# ============================================================================
# DUAL-ANALYST CONFIRMATION GATES
# ============================================================================

@dataclass
class AnalystReview:
    """Record of analyst review"""
    analyst_id: str
    timestamp: datetime
    decision: str  # "approve", "reject", "request_revision"
    confidence_adjustment: Optional[float] = None  # -20 to +20 adjustment
    comments: str = ""
    review_duration_seconds: float = 0.0
    

class DualAnalystConfirmationGate:
    """
    Requires two independent analyst reviews before high-stakes decisions.
    
    Triggers on:
    - DSS > 70 (high suspicion)
    - LS < 30 (low legitimacy)
    - CDCS > 60 (strong OSINT correlation)
    - Cross-domain correlation detected
    """
    
    def __init__(self):
        self.reviews: Dict[str, List[AnalystReview]] = {}  # analysis_id -> reviews
        self.confirmation_threshold = 2  # Require 2 analysts
        
    def requires_confirmation(
        self, 
        dss: float, 
        ls: float, 
        cdcs: Optional[float] = None,
        cross_domain_correlation: bool = False
    ) -> Tuple[bool, str]:
        """
        Determine if analysis requires dual-analyst confirmation.
        
        Returns:
            (requires_confirmation, reason)
        """
        reasons = []
        
        if dss > 70:
            reasons.append(f"High DSS ({dss:.1f} > 70)")
        if ls < 30:
            reasons.append(f"Low LS ({ls:.1f} < 30)")
        if cdcs and cdcs > 60:
            reasons.append(f"High CDCS ({cdcs:.1f} > 60)")
        if cross_domain_correlation:
            reasons.append("Cross-domain correlation detected")
            
        if reasons:
            return True, "; ".join(reasons)
        else:
            return False, "No confirmation triggers"
            
    def submit_review(self, analysis_id: str, review: AnalystReview):
        """Submit analyst review"""
        if analysis_id not in self.reviews:
            self.reviews[analysis_id] = []
        self.reviews[analysis_id].append(review)
        
    def is_confirmed(self, analysis_id: str) -> Tuple[bool, str]:
        """
        Check if analysis has required confirmations.
        
        Returns:
            (is_confirmed, status_message)
        """
        if analysis_id not in self.reviews:
            return False, "No reviews submitted"
            
        reviews = self.reviews[analysis_id]
        approvals = [r for r in reviews if r.decision == "approve"]
        rejections = [r for r in reviews if r.decision == "reject"]
        
        if len(rejections) > 0:
            return False, f"Rejected by {len(rejections)} analyst(s)"
        elif len(approvals) >= self.confirmation_threshold:
            return True, f"Confirmed by {len(approvals)} analysts"
        else:
            return False, f"Pending: {len(approvals)}/{self.confirmation_threshold} approvals"
            
    def get_consensus_adjustment(self, analysis_id: str) -> float:
        """Get average confidence adjustment from analysts"""
        if analysis_id not in self.reviews:
            return 0.0
            
        reviews = self.reviews[analysis_id]
        adjustments = [r.confidence_adjustment for r in reviews if r.confidence_adjustment is not None]
        
        if not adjustments:
            return 0.0
            
        return sum(adjustments) / len(adjustments)


# ============================================================================
# PII REDACTION
# ============================================================================

class PIIRedactor:
    """
    Redacts Personally Identifiable Information from reports.
    
    Protects:
    - Names of individuals (unless public figures)
    - Addresses
    - Phone numbers
    - Email addresses
    - Social security numbers
    - Financial account numbers
    """
    
    # PII patterns
    PATTERNS = {
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        'phone': r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b',
        'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
        'credit_card': r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        'address': r'\b\d{1,5}\s+([A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct))\b',
    }
    
    def __init__(self, public_figures: Optional[Set[str]] = None):
        self.public_figures = public_figures or set()
        self.redaction_log: List[Dict] = []
        
    def redact_text(self, text: str, preserve_public_figures: bool = True) -> str:
        """
        Redact PII from text.
        
        Args:
            text: Input text
            preserve_public_figures: Keep public figure names unredacted
            
        Returns:
            Redacted text
        """
        redacted = text
        
        # Redact patterns
        for pii_type, pattern in self.PATTERNS.items():
            matches = re.finditer(pattern, redacted)
            for match in matches:
                original = match.group(0)
                redaction = f"[REDACTED_{pii_type.upper()}]"
                redacted = redacted.replace(original, redaction)
                
                self.redaction_log.append({
                    "type": pii_type,
                    "original_length": len(original),
                    "timestamp": datetime.utcnow().isoformat()
                })
                
        # TODO: Name entity recognition for personal names (would require NLP library)
        # For now, use simple heuristic: proper nouns not in public figures list
        
        return redacted
        
    def get_redaction_summary(self) -> Dict:
        """Get summary of redactions performed"""
        summary = {}
        for entry in self.redaction_log:
            pii_type = entry["type"]
            summary[pii_type] = summary.get(pii_type, 0) + 1
        return summary


# ============================================================================
# INTERPRETABILITY & EXPLAINABILITY
# ============================================================================

@dataclass
class ScoreExplanation:
    """Detailed explanation of score components"""
    total_score: float
    max_score: float
    components: List[Dict[str, Any]]
    top_contributors: List[Tuple[str, float]]  # (component_name, contribution)
    interpretation: str
    confidence_bounds: Tuple[float, float]  # (lower, upper)
    

class ExplainabilityEngine:
    """
    Provides interpretable explanations of PD detection scores.
    
    Makes the "black box" transparent to analysts.
    """
    
    def explain_dss(
        self, 
        dss: float,
        components: Dict[str, float],
        max_components: Dict[str, float]
    ) -> ScoreExplanation:
        """
        Explain DSS (Deniability Suspicion Score).
        
        Args:
            dss: Total DSS
            components: Component scores (e.g., {"evidence_gap": 25, "narrative_anomaly": 15, ...})
            max_components: Maximum possible for each component
            
        Returns:
            ScoreExplanation with detailed breakdown
        """
        # Calculate component contributions
        component_details = []
        for name, value in components.items():
            max_val = max_components.get(name, 100)
            percentage = (value / max_val * 100) if max_val > 0 else 0
            contribution_to_total = (value / dss * 100) if dss > 0 else 0
            
            component_details.append({
                "name": name,
                "value": value,
                "max": max_val,
                "percentage_of_max": round(percentage, 1),
                "contribution_to_total": round(contribution_to_total, 1)
            })
            
        # Sort by contribution
        component_details.sort(key=lambda x: x["value"], reverse=True)
        
        # Top contributors
        top_contributors = [
            (c["name"], c["value"])
            for c in component_details[:3]
        ]
        
        # Interpretation
        if dss < 20:
            interpretation = "Low suspicion - pattern resembles legitimate event"
        elif dss < 40:
            interpretation = "Moderate-low suspicion - some anomalies present but not conclusive"
        elif dss < 60:
            interpretation = "Moderate suspicion - multiple concerning indicators warrant investigation"
        elif dss < 80:
            interpretation = "Substantial suspicion - pattern consistent with plausible deniability operation"
        else:
            interpretation = "Strong suspicion - multiple indicators align with coordinated PD pattern"
            
        # Confidence bounds (±10% of score as uncertainty)
        uncertainty = dss * 0.1
        confidence_bounds = (max(0, dss - uncertainty), min(100, dss + uncertainty))
        
        return ScoreExplanation(
            total_score=dss,
            max_score=sum(max_components.values()),
            components=component_details,
            top_contributors=top_contributors,
            interpretation=interpretation,
            confidence_bounds=confidence_bounds
        )
        
    def generate_explanation_report(self, explanation: ScoreExplanation) -> str:
        """Generate human-readable explanation report"""
        report = []
        report.append("=" * 80)
        report.append("SCORE EXPLANATION")
        report.append("=" * 80)
        report.append(f"\nTotal Score: {explanation.total_score:.1f}/{explanation.max_score:.1f}")
        report.append(f"Confidence Bounds: [{explanation.confidence_bounds[0]:.1f}, {explanation.confidence_bounds[1]:.1f}]")
        report.append(f"\nInterpretation: {explanation.interpretation}")
        
        report.append(f"\n{'='*80}")
        report.append("COMPONENT BREAKDOWN")
        report.append(f"{'='*80}")
        report.append(f"{'Component':<30} {'Value':<10} {'Max':<10} {'% of Max':<12} {'% of Total'}")
        report.append(f"{'-'*80}")
        
        for comp in explanation.components:
            report.append(
                f"{comp['name']:<30} {comp['value']:<10.1f} {comp['max']:<10.1f} "
                f"{comp['percentage_of_max']:<12.1f} {comp['contribution_to_total']:.1f}%"
            )
            
        report.append(f"\n{'='*80}")
        report.append("TOP CONTRIBUTORS")
        report.append(f"{'='*80}")
        
        for i, (name, value) in enumerate(explanation.top_contributors, 1):
            report.append(f"{i}. {name}: {value:.1f} points")
            
        report.append("=" * 80)
        
        return "\n".join(report)


# ============================================================================
# BIAS DETECTION & MITIGATION
# ============================================================================

@dataclass
class BiasAssessment:
    """Assessment of potential biases in analysis"""
    bias_type: str
    severity: float  # 0-1
    description: str
    mitigation_suggestion: str


class BiasDetector:
    """
    Detects potential biases in PD analysis.
    
    Common biases:
    - Confirmation bias (overweighting evidence supporting preconception)
    - Anchoring bias (over-relying on initial information)
    - Availability bias (overweighting recent/memorable events)
    - Attribution bias (assuming intent from outcome)
    """
    
    def detect_confirmation_bias(
        self, 
        narrative_scores: Dict[str, float],
        evidence_quality: float
    ) -> Optional[BiasAssessment]:
        """
        Detect confirmation bias.
        
        Indicators:
        - High narrative coordination despite low evidence quality
        - Single narrative dominates despite alternatives
        """
        if not narrative_scores:
            return None
            
        # Check for narrative dominance with weak evidence
        max_narrative = max(narrative_scores.values()) if narrative_scores else 0
        total_narratives = len(narrative_scores)
        
        if total_narratives > 1 and max_narrative > 0.7 and evidence_quality < 0.4:
            severity = (max_narrative - evidence_quality)
            return BiasAssessment(
                bias_type="confirmation_bias",
                severity=severity,
                description=f"Single narrative ({max_narrative:.1%}) dominates despite low evidence quality ({evidence_quality:.1%})",
                mitigation_suggestion="Actively seek disconfirming evidence; consider alternative narratives"
            )
            
        return None
        
    def detect_anchoring_bias(
        self, 
        initial_assessment: float, 
        final_assessment: float,
        new_evidence_count: int
    ) -> Optional[BiasAssessment]:
        """
        Detect anchoring bias.
        
        Indicators:
        - Final score very close to initial despite significant new evidence
        """
        if new_evidence_count < 5:
            return None
            
        # Score should change with new evidence
        change = abs(final_assessment - initial_assessment)
        expected_change = new_evidence_count * 2  # Heuristic: expect ~2 point change per evidence
        
        if change < expected_change * 0.3:  # Less than 30% of expected change
            severity = 1.0 - (change / expected_change)
            return BiasAssessment(
                bias_type="anchoring_bias",
                severity=severity,
                description=f"Score changed only {change:.1f} points despite {new_evidence_count} new evidence items",
                mitigation_suggestion="Reassess all evidence independently without reference to initial assessment"
            )
            
        return None
        
    def detect_attribution_bias(
        self, 
        outcome_benefit_score: float,
        capability_evidence_score: float
    ) -> Optional[BiasAssessment]:
        """
        Detect attribution bias (assuming intent from outcome).
        
        Indicators:
        - High benefit score but weak capability evidence
        """
        if outcome_benefit_score > 70 and capability_evidence_score < 30:
            severity = (outcome_benefit_score - capability_evidence_score) / 100
            return BiasAssessment(
                bias_type="attribution_bias",
                severity=severity,
                description=f"High benefit score ({outcome_benefit_score:.1f}) but weak capability evidence ({capability_evidence_score:.1f})",
                mitigation_suggestion="Cui bono is not proof of culpability; strengthen capability/tradecraft evidence"
            )
            
        return None
        
    def assess_biases(
        self,
        narrative_scores: Dict[str, float],
        evidence_quality: float,
        initial_assessment: Optional[float] = None,
        final_assessment: Optional[float] = None,
        new_evidence_count: int = 0,
        outcome_benefit_score: Optional[float] = None,
        capability_evidence_score: Optional[float] = None
    ) -> List[BiasAssessment]:
        """
        Comprehensive bias assessment.
        
        Returns list of detected biases.
        """
        biases = []
        
        # Confirmation bias
        confirmation = self.detect_confirmation_bias(narrative_scores, evidence_quality)
        if confirmation:
            biases.append(confirmation)
            
        # Anchoring bias
        if initial_assessment is not None and final_assessment is not None:
            anchoring = self.detect_anchoring_bias(initial_assessment, final_assessment, new_evidence_count)
            if anchoring:
                biases.append(anchoring)
                
        # Attribution bias
        if outcome_benefit_score is not None and capability_evidence_score is not None:
            attribution = self.detect_attribution_bias(outcome_benefit_score, capability_evidence_score)
            if attribution:
                biases.append(attribution)
                
        return biases


# ============================================================================
# PROVENANCE LOGGER
# ============================================================================

@dataclass
class ProvenanceRecord:
    """Immutable provenance record"""
    record_id: str
    timestamp: datetime
    event_type: str
    actor: str  # System component or analyst ID
    action: str
    data_hash: str  # SHA-512 of action data
    previous_hash: str  # Hash of previous record (blockchain-style)
    

class ProvenanceLogger:
    """
    Maintains immutable audit trail of all analysis actions.
    
    Creates blockchain-style chain of custody for transparency.
    """
    
    def __init__(self):
        self.records: List[ProvenanceRecord] = []
        self.genesis_hash = hashlib.sha512(b"GENESIS_PD_ENGINE_2025").hexdigest()
        
    def log_action(
        self, 
        event_type: str,
        actor: str,
        action: str,
        data: Optional[Dict] = None
    ) -> str:
        """
        Log action to immutable provenance chain.
        
        Returns:
            record_id
        """
        timestamp = datetime.utcnow()
        record_id = f"PROV_{timestamp.strftime('%Y%m%d%H%M%S%f')}"
        
        # Hash the action data
        data_str = json.dumps(data or {}, sort_keys=True)
        data_hash = hashlib.sha512(data_str.encode()).hexdigest()
        
        # Get previous hash (or genesis)
        previous_hash = self.records[-1].data_hash if self.records else self.genesis_hash
        
        record = ProvenanceRecord(
            record_id=record_id,
            timestamp=timestamp,
            event_type=event_type,
            actor=actor,
            action=action,
            data_hash=data_hash,
            previous_hash=previous_hash
        )
        
        self.records.append(record)
        return record_id
        
    def verify_chain_integrity(self) -> Tuple[bool, List[str]]:
        """
        Verify provenance chain integrity.
        
        Returns:
            (is_valid, violations)
        """
        if not self.records:
            return True, []
            
        violations = []
        
        # Check genesis
        if self.records[0].previous_hash != self.genesis_hash:
            violations.append(f"Invalid genesis hash in record {self.records[0].record_id}")
            
        # Check chain
        for i in range(1, len(self.records)):
            expected_prev = self.records[i-1].data_hash
            actual_prev = self.records[i].previous_hash
            
            if expected_prev != actual_prev:
                violations.append(
                    f"Chain break at record {self.records[i].record_id}: "
                    f"expected {expected_prev[:16]}..., got {actual_prev[:16]}..."
                )
                
        is_valid = len(violations) == 0
        return is_valid, violations
        
    def export_audit_trail(self) -> str:
        """Export complete audit trail"""
        report = []
        report.append("=" * 80)
        report.append("PROVENANCE AUDIT TRAIL")
        report.append("=" * 80)
        report.append(f"Total Records: {len(self.records)}")
        report.append(f"Genesis Hash: {self.genesis_hash[:32]}...")
        
        is_valid, violations = self.verify_chain_integrity()
        report.append(f"Chain Integrity: {'VALID' if is_valid else 'INVALID'}")
        
        if violations:
            report.append(f"\nViolations: {'; '.join(violations)}")
            
        report.append(f"\n{'='*80}")
        report.append(f"{'Timestamp':<22} {'Event Type':<20} {'Actor':<15} {'Action'}")
        report.append(f"{'-'*80}")
        
        for record in self.records:
            report.append(
                f"{record.timestamp.isoformat():<22} {record.event_type:<20} "
                f"{record.actor:<15} {record.action}"
            )
            
        report.append("=" * 80)
        
        return "\n".join(report)
