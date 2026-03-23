"""
Module 27: Grounding & Verification
Extracted from: Building AI Agents with LLMs, RAG, and Knowledge Graphs (2025)

Key capabilities:
- Hallucination detection and scoring
- Source attribution and citation tracking
- Fact verification against knowledge base
- Confidence calibration and uncertainty quantification
- Multi-source claim validation

Integration points:
- RAGRetrieval: Source tracking for attribution
- KnowledgeGraph: Graph-based fact verification
- AdaptiveRetrieval: Verification-aware routing
- Guardrails: Grounding constraints
- ProductionMonitor: Hallucination rate tracking
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
from datetime import datetime
import hashlib
import re
from collections import defaultdict

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}


class VerificationMethod(Enum):
    """Methods for verifying claims"""
    SOURCE_CITATION = "source_citation"
    CROSS_REFERENCE = "cross_reference"
    GRAPH_LOOKUP = "graph_lookup"
    EXTERNAL_API = "external_api"
    STATISTICAL = "statistical"
    CONSISTENCY_CHECK = "consistency"


class GroundingLevel(Enum):
    """Levels of grounding quality"""
    FULLY_GROUNDED = "fully_grounded"
    PARTIALLY_GROUNDED = "partially_grounded"
    WEAKLY_GROUNDED = "weakly_grounded"
    UNGROUNDED = "ungrounded"
    CONTRADICTED = "contradicted"


class ClaimType(Enum):
    """Types of claims to verify"""
    FACTUAL = "factual"
    STATISTICAL = "statistical"
    TEMPORAL = "temporal"
    RELATIONAL = "relational"
    DEFINITIONAL = "definitional"
    PROCEDURAL = "procedural"


class ConfidenceLevel(Enum):
    """Calibrated confidence levels"""
    VERY_HIGH = "very_high"  # >0.9
    HIGH = "high"            # 0.7-0.9
    MEDIUM = "medium"        # 0.4-0.7
    LOW = "low"              # 0.2-0.4
    VERY_LOW = "very_low"    # <0.2


@dataclass
class Claim:
    """Extracted claim from LLM output"""
    id: str
    text: str
    claim_type: ClaimType
    confidence: float
    source_span: Tuple[int, int]  # Character positions in original text
    entities: List[str]
    temporal_markers: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'type': self.claim_type.value,
            'confidence': round(self.confidence, 3),
            'span': self.source_span,
            'entities': self.entities,
            'temporal': self.temporal_markers
        }


@dataclass
class Citation:
    """Source citation for a claim"""
    source_id: str
    source_text: str
    source_type: str  # document, database, graph, api
    relevance_score: float
    exact_match: bool
    supporting_span: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'source_id': self.source_id,
            'source_type': self.source_type,
            'relevance': round(self.relevance_score, 3),
            'exact_match': self.exact_match,
            'supporting_span': self.supporting_span,
            'metadata': self.metadata
        }


@dataclass
class VerificationResult:
    """Result of verifying a claim"""
    claim_id: str
    grounding_level: GroundingLevel
    verification_score: float
    methods_used: List[VerificationMethod]
    citations: List[Citation]
    contradictions: List[str]
    confidence_calibration: ConfidenceLevel
    verification_notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'claim_id': self.claim_id,
            'grounding': self.grounding_level.value,
            'score': round(self.verification_score, 3),
            'methods': [m.value for m in self.methods_used],
            'citations': [c.to_dict() for c in self.citations],
            'contradictions': self.contradictions,
            'confidence': self.confidence_calibration.value,
            'notes': self.verification_notes
        }


@dataclass
class HallucinationSignal:
    """Detected hallucination indicator"""
    signal_type: str
    severity: float  # 0-1
    description: str
    affected_span: Tuple[int, int]
    mitigation: str


@dataclass
class GroundingReport:
    """Comprehensive grounding analysis"""
    timestamp: str
    text: str
    total_claims: int
    verified_claims: int
    grounded_claims: int
    hallucination_signals: List[HallucinationSignal]
    overall_grounding_score: float
    claim_verifications: List[VerificationResult]
    recommendations: List[str]


class GroundingVerificationModule(BaseModule):
    """
    Grounding & Verification Module
    
    Detects hallucinations, verifies claims against sources,
    and provides confidence calibration for LLM outputs.
    
    Pattern from PDF: "Grounding verification is critical for production LLM systems"
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        config = config or {}
        super().__init__(config)
        self.module_name = "GroundingVerificationModule"
        self.description = (
            "Hallucination detection, source attribution, and fact verification "
            "following AI Agents best practices for grounding LLM outputs."
        )
        self.category = "llm_logic"
        self.tags = ["verification", "grounding", "hallucination", "citation", "fact_checking"]
        self.required_inputs = ["text"]
        
        # Knowledge base for verification (would be external in production)
        self.knowledge_base: Dict[str, Dict[str, Any]] = {}
        self.source_index: Dict[str, List[str]] = defaultdict(list)
        
        # Verification history
        self.verification_history: List[GroundingReport] = []
        self.hallucination_patterns: Dict[str, int] = defaultdict(int)
        
        # Statistics
        self.stats = {
            'total_verifications': 0,
            'total_claims': 0,
            'grounded_claims': 0,
            'hallucinations_detected': 0,
            'avg_grounding_score': 0.0,
            'verification_methods_used': defaultdict(int)
        }
        
        # Configuration
        self.grounding_threshold = config.get('grounding_threshold', 0.6)
        self.citation_required = config.get('citation_required', True)
        self.min_citations = config.get('min_citations', 1)
        self.enable_cross_reference = config.get('enable_cross_reference', True)
        self.strict_mode = config.get('strict_mode', False)
        
        # Initialize verification patterns
        self._initialize_verification_patterns()
    
    def _initialize_verification_patterns(self):
        """Initialize patterns for detecting hallucinations"""
        self.hallucination_indicators = [
            (r'\d{10,}', 'suspiciously_specific_numbers'),
            (r'according to (recent|latest) (studies|research)', 'vague_attribution'),
            (r'it is (well|widely) known', 'unattributed_claim'),
            (r'experts (say|agree|believe)', 'anonymous_authority'),
            (r'100%|always|never|everyone|nobody', 'absolute_statements'),
        ]
        
        self.confidence_phrases = {
            'very_high': ['definitely', 'certainly', 'absolutely', 'without doubt'],
            'high': ['likely', 'probably', 'generally', 'typically'],
            'medium': ['possibly', 'might', 'could', 'may'],
            'low': ['unclear', 'uncertain', 'debatable', 'questionable']
        }
    
    # ============================================================================
    # CLAIM EXTRACTION
    # ============================================================================
    
    def extract_claims(self, text: str) -> List[Claim]:
        """
        Extract verifiable claims from text
        
        Pattern from PDF: "Decompose LLM output into atomic claims for verification"
        """
        claims: List[Claim] = []
        
        # Split into sentences
        sentences = self._split_sentences(text)
        
        for idx, sentence in enumerate(sentences):
            # Skip very short sentences
            if len(sentence.split()) < 3:
                continue
            
            claim_type = self._classify_claim(sentence)
            entities = self._extract_entities(sentence)
            temporal = self._extract_temporal_markers(sentence)
            confidence = self._estimate_claim_confidence(sentence)
            
            # Find span in original text
            span_start = text.find(sentence)
            span_end = span_start + len(sentence) if span_start != -1 else 0
            
            claim = Claim(
                id=self._generate_claim_id(sentence),
                text=sentence.strip(),
                claim_type=claim_type,
                confidence=confidence,
                source_span=(span_start, span_end),
                entities=entities,
                temporal_markers=temporal
            )
            claims.append(claim)
        
        return claims
    
    def _split_sentences(self, text: str) -> List[str]:
        """Simple sentence splitter"""
        # Split on periods, exclamation, question marks
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _classify_claim(self, claim: str) -> ClaimType:
        """Classify the type of claim"""
        claim_lower = claim.lower()
        
        if any(word in claim_lower for word in ['is', 'are', 'defined as', 'means']):
            return ClaimType.DEFINITIONAL
        if any(word in claim_lower for word in ['step', 'first', 'then', 'finally', 'process']):
            return ClaimType.PROCEDURAL
        if re.search(r'\d+%|\d+/\d+|\d+ out of', claim):
            return ClaimType.STATISTICAL
        if any(word in claim_lower for word in ['when', 'before', 'after', 'during', 'in \d{4}']):
            return ClaimType.TEMPORAL
        if any(word in claim_lower for word in ['caused', 'related to', 'connected', 'because']):
            return ClaimType.RELATIONAL
        
        return ClaimType.FACTUAL
    
    def _extract_entities(self, text: str) -> List[str]:
        """Simple entity extraction (capitalized words)"""
        words = text.split()
        entities = []
        for word in words:
            if word and word[0].isupper() and len(word) > 2:
                entities.append(word.strip(',.;:!?'))
        return entities
    
    def _extract_temporal_markers(self, text: str) -> List[str]:
        """Extract temporal markers"""
        temporal_patterns = [
            r'\d{4}',  # Years
            r'(January|February|March|April|May|June|July|August|September|October|November|December)',
            r'(today|yesterday|tomorrow|recently|currently)',
            r'(before|after|during|since)',
        ]
        
        markers = []
        for pattern in temporal_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            markers.extend(matches)
        
        return markers
    
    def _estimate_claim_confidence(self, claim: str) -> float:
        """Estimate inherent confidence of claim"""
        claim_lower = claim.lower()
        
        # Check for confidence phrases
        for level, phrases in self.confidence_phrases.items():
            if any(phrase in claim_lower for phrase in phrases):
                if level == 'very_high':
                    return 0.95
                elif level == 'high':
                    return 0.75
                elif level == 'medium':
                    return 0.5
                elif level == 'low':
                    return 0.3
        
        # Default medium confidence
        return 0.65
    
    def _generate_claim_id(self, claim: str) -> str:
        """Generate unique ID for claim"""
        hash_obj = hashlib.md5(claim.encode())
        return f"claim_{hash_obj.hexdigest()[:12]}"
    
    # ============================================================================
    # VERIFICATION
    # ============================================================================
    
    def verify_claim(
        self,
        claim: Claim,
        sources: Optional[List[Dict[str, Any]]] = None,
        methods: Optional[List[VerificationMethod]] = None
    ) -> VerificationResult:
        """
        Verify a claim against available sources
        
        Pattern from PDF: "Multi-method verification increases reliability"
        """
        methods = methods or [
            VerificationMethod.SOURCE_CITATION,
            VerificationMethod.CROSS_REFERENCE,
            VerificationMethod.CONSISTENCY_CHECK
        ]
        
        sources = sources or []
        citations: List[Citation] = []
        contradictions: List[str] = []
        verification_notes: List[str] = []
        methods_used: List[VerificationMethod] = []
        
        # Source citation verification
        if VerificationMethod.SOURCE_CITATION in methods:
            source_citations = self._verify_against_sources(claim, sources)
            citations.extend(source_citations)
            methods_used.append(VerificationMethod.SOURCE_CITATION)
            self.stats['verification_methods_used'][VerificationMethod.SOURCE_CITATION.value] += 1
        
        # Cross-reference verification
        if VerificationMethod.CROSS_REFERENCE in methods and self.enable_cross_reference:
            cross_refs = self._cross_reference_claim(claim)
            if cross_refs:
                verification_notes.append(f"Cross-referenced with {len(cross_refs)} sources")
                methods_used.append(VerificationMethod.CROSS_REFERENCE)
                self.stats['verification_methods_used'][VerificationMethod.CROSS_REFERENCE.value] += 1
        
        # Consistency check
        if VerificationMethod.CONSISTENCY_CHECK in methods:
            consistency_issues = self._check_consistency(claim)
            if consistency_issues:
                contradictions.extend(consistency_issues)
            methods_used.append(VerificationMethod.CONSISTENCY_CHECK)
            self.stats['verification_methods_used'][VerificationMethod.CONSISTENCY_CHECK.value] += 1
        
        # Calculate verification score
        verification_score = self._calculate_verification_score(
            claim, citations, contradictions
        )
        
        # Determine grounding level
        grounding_level = self._determine_grounding_level(
            verification_score, len(citations), len(contradictions)
        )
        
        # Calibrate confidence
        confidence_level = self._calibrate_confidence(
            claim.confidence, verification_score, grounding_level
        )
        
        if not citations and self.citation_required:
            verification_notes.append("No supporting citations found")
        
        if contradictions:
            verification_notes.append(f"Found {len(contradictions)} contradictions")
        
        return VerificationResult(
            claim_id=claim.id,
            grounding_level=grounding_level,
            verification_score=verification_score,
            methods_used=methods_used,
            citations=citations,
            contradictions=contradictions,
            confidence_calibration=confidence_level,
            verification_notes=verification_notes
        )
    
    def _verify_against_sources(
        self, claim: Claim, sources: List[Dict[str, Any]]
    ) -> List[Citation]:
        """Verify claim against provided sources"""
        citations: List[Citation] = []
        
        claim_text_lower = claim.text.lower()
        claim_words = set(claim_text_lower.split())
        
        for source in sources:
            source_text = source.get('content', '')
            source_text_lower = source_text.lower()
            source_words = set(source_text_lower.split())
            
            # Calculate overlap
            overlap = len(claim_words & source_words)
            total = len(claim_words | source_words)
            relevance = overlap / total if total > 0 else 0.0
            
            if relevance > 0.3:  # Threshold for relevance
                exact_match = claim.text in source_text
                
                # Extract supporting span
                supporting_span = None
                if exact_match:
                    idx = source_text.find(claim.text)
                    supporting_span = source_text[max(0, idx-50):idx+len(claim.text)+50]
                
                citation = Citation(
                    source_id=source.get('id', 'unknown'),
                    source_text=source_text[:200] + '...',
                    source_type=source.get('type', 'document'),
                    relevance_score=relevance,
                    exact_match=exact_match,
                    supporting_span=supporting_span,
                    metadata=source.get('metadata', {})
                )
                citations.append(citation)
        
        return citations
    
    def _cross_reference_claim(self, claim: Claim) -> List[str]:
        """Cross-reference claim in knowledge base"""
        references = []
        
        # Check knowledge base
        for entity in claim.entities:
            if entity in self.source_index:
                references.extend(self.source_index[entity])
        
        return references
    
    def _check_consistency(self, claim: Claim) -> List[str]:
        """Check for internal consistency issues"""
        contradictions = []
        
        # Check for contradictory statements
        claim_lower = claim.text.lower()
        
        if 'always' in claim_lower and 'sometimes' in claim_lower:
            contradictions.append("Contains both 'always' and 'sometimes'")
        
        if 'never' in claim_lower and ('often' in claim_lower or 'sometimes' in claim_lower):
            contradictions.append("Contains 'never' with frequency qualifier")
        
        # Check for temporal inconsistencies
        years = re.findall(r'\d{4}', claim.text)
        if len(years) >= 2:
            years_int = [int(y) for y in years]
            if max(years_int) - min(years_int) > 100:
                contradictions.append("Temporal span exceeds 100 years")
        
        return contradictions
    
    def _calculate_verification_score(
        self,
        claim: Claim,
        citations: List[Citation],
        contradictions: List[str]
    ) -> float:
        """Calculate overall verification score"""
        score = 0.0
        
        # Citation score (50% weight)
        if citations:
            avg_relevance = sum(c.relevance_score for c in citations) / len(citations)
            citation_score = min(1.0, avg_relevance * 1.2)
            exact_match_bonus = 0.2 if any(c.exact_match for c in citations) else 0.0
            score += (citation_score + exact_match_bonus) * 0.5
        
        # Confidence score (30% weight)
        score += claim.confidence * 0.3
        
        # Contradiction penalty (20% weight)
        if contradictions:
            penalty = min(0.2, len(contradictions) * 0.1)
            score = max(0.0, score - penalty)
        else:
            score += 0.2
        
        return min(1.0, score)
    
    def _determine_grounding_level(
        self,
        verification_score: float,
        citation_count: int,
        contradiction_count: int
    ) -> GroundingLevel:
        """Determine grounding level from verification results"""
        if contradiction_count > 0:
            return GroundingLevel.CONTRADICTED
        
        if verification_score >= self.grounding_threshold and citation_count >= self.min_citations:
            return GroundingLevel.FULLY_GROUNDED
        elif verification_score >= 0.4 and citation_count > 0:
            return GroundingLevel.PARTIALLY_GROUNDED
        elif verification_score >= 0.2:
            return GroundingLevel.WEAKLY_GROUNDED
        else:
            return GroundingLevel.UNGROUNDED
    
    def _calibrate_confidence(
        self,
        claim_confidence: float,
        verification_score: float,
        grounding_level: GroundingLevel
    ) -> ConfidenceLevel:
        """Calibrate confidence level based on verification"""
        # Adjust confidence based on grounding
        if grounding_level == GroundingLevel.CONTRADICTED:
            calibrated = 0.0
        elif grounding_level == GroundingLevel.FULLY_GROUNDED:
            calibrated = min(0.95, claim_confidence * 1.2)
        elif grounding_level == GroundingLevel.PARTIALLY_GROUNDED:
            calibrated = claim_confidence * 0.9
        elif grounding_level == GroundingLevel.WEAKLY_GROUNDED:
            calibrated = claim_confidence * 0.6
        else:
            calibrated = claim_confidence * 0.3
        
        # Map to confidence levels
        if calibrated >= 0.9:
            return ConfidenceLevel.VERY_HIGH
        elif calibrated >= 0.7:
            return ConfidenceLevel.HIGH
        elif calibrated >= 0.4:
            return ConfidenceLevel.MEDIUM
        elif calibrated >= 0.2:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.VERY_LOW
    
    # ============================================================================
    # HALLUCINATION DETECTION
    # ============================================================================
    
    def detect_hallucinations(self, text: str, claims: List[Claim]) -> List[HallucinationSignal]:
        """
        Detect hallucination signals in text
        
        Pattern from PDF: "Multiple hallucination detection methods improve accuracy"
        """
        signals: List[HallucinationSignal] = []
        
        # Pattern-based detection
        for pattern, signal_type in self.hallucination_indicators:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                span = match.span()
                severity = self._assess_severity(signal_type)
                
                signal = HallucinationSignal(
                    signal_type=signal_type,
                    severity=severity,
                    description=f"Detected {signal_type.replace('_', ' ')}",
                    affected_span=span,
                    mitigation=self._suggest_mitigation(signal_type)
                )
                signals.append(signal)
                self.hallucination_patterns[signal_type] += 1
        
        # Unverified claims
        for claim in claims:
            if claim.confidence < 0.3:
                signal = HallucinationSignal(
                    signal_type='low_confidence_claim',
                    severity=0.6,
                    description=f"Low confidence claim: {claim.text[:50]}...",
                    affected_span=claim.source_span,
                    mitigation="Request citation or rephrase with uncertainty"
                )
                signals.append(signal)
        
        return signals
    
    def _assess_severity(self, signal_type: str) -> float:
        """Assess severity of hallucination signal"""
        severity_map = {
            'suspiciously_specific_numbers': 0.8,
            'vague_attribution': 0.6,
            'unattributed_claim': 0.7,
            'anonymous_authority': 0.5,
            'absolute_statements': 0.4,
            'low_confidence_claim': 0.6
        }
        return severity_map.get(signal_type, 0.5)
    
    def _suggest_mitigation(self, signal_type: str) -> str:
        """Suggest mitigation for hallucination signal"""
        mitigations = {
            'suspiciously_specific_numbers': "Verify specific numbers against sources",
            'vague_attribution': "Provide specific citations",
            'unattributed_claim': "Add source attribution",
            'anonymous_authority': "Name specific experts or studies",
            'absolute_statements': "Soften with qualifiers like 'often' or 'typically'",
            'low_confidence_claim': "Request verification or add uncertainty markers"
        }
        return mitigations.get(signal_type, "Review and verify claim")
    
    # ============================================================================
    # REPORTING
    # ============================================================================
    
    def generate_grounding_report(
        self,
        text: str,
        sources: Optional[List[Dict[str, Any]]] = None
    ) -> GroundingReport:
        """Generate comprehensive grounding report"""
        sources = sources or []
        
        # Extract claims
        claims = self.extract_claims(text)
        
        # Verify each claim
        verifications = []
        grounded_count = 0
        
        for claim in claims:
            verification = self.verify_claim(claim, sources)
            verifications.append(verification)
            
            if verification.grounding_level in {
                GroundingLevel.FULLY_GROUNDED,
                GroundingLevel.PARTIALLY_GROUNDED
            }:
                grounded_count += 1
        
        # Detect hallucinations
        hallucination_signals = self.detect_hallucinations(text, claims)
        
        # Calculate overall score
        if verifications:
            overall_score = sum(v.verification_score for v in verifications) / len(verifications)
        else:
            overall_score = 0.0
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            verifications, hallucination_signals, overall_score
        )
        
        report = GroundingReport(
            timestamp=datetime.now().isoformat(),
            text=text[:500] + '...' if len(text) > 500 else text,
            total_claims=len(claims),
            verified_claims=len(verifications),
            grounded_claims=grounded_count,
            hallucination_signals=hallucination_signals,
            overall_grounding_score=overall_score,
            claim_verifications=verifications,
            recommendations=recommendations
        )
        
        self.verification_history.append(report)
        
        # Update stats
        self.stats['total_verifications'] += 1
        self.stats['total_claims'] += len(claims)
        self.stats['grounded_claims'] += grounded_count
        self.stats['hallucinations_detected'] += len(hallucination_signals)
        
        prev_avg = self.stats['avg_grounding_score']
        total = self.stats['total_verifications']
        self.stats['avg_grounding_score'] = (
            (prev_avg * (total - 1) + overall_score) / total
        )
        
        return report
    
    def _generate_recommendations(
        self,
        verifications: List[VerificationResult],
        hallucinations: List[HallucinationSignal],
        overall_score: float
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if overall_score < 0.5:
            recommendations.append("Overall grounding score is low - consider adding more citations")
        
        ungrounded = sum(
            1 for v in verifications 
            if v.grounding_level == GroundingLevel.UNGROUNDED
        )
        if ungrounded > 0:
            recommendations.append(f"{ungrounded} ungrounded claims need verification")
        
        if len(hallucinations) > 3:
            recommendations.append(
                f"Multiple hallucination signals detected ({len(hallucinations)}) - review carefully"
            )
        
        high_severity = [h for h in hallucinations if h.severity > 0.7]
        if high_severity:
            recommendations.append(
                f"{len(high_severity)} high-severity hallucination signals require immediate attention"
            )
        
        contradicted = [
            v for v in verifications 
            if v.grounding_level == GroundingLevel.CONTRADICTED
        ]
        if contradicted:
            recommendations.append(f"{len(contradicted)} contradicted claims - revise or remove")
        
        return recommendations
    
    # ============================================================================
    # EXECUTION
    # ============================================================================
    
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute grounding verification"""
        operation = inputs.get('operation', 'verify')
        text = inputs.get('text', '')
        
        if operation == 'extract_claims':
            claims = self.extract_claims(text)
            return self.format_output({
                'claims': [c.to_dict() for c in claims],
                'count': len(claims)
            })
        
        elif operation == 'verify_claim':
            claim_text = inputs.get('claim', '')
            sources = inputs.get('sources', [])
            
            # Create claim object
            claim = Claim(
                id=self._generate_claim_id(claim_text),
                text=claim_text,
                claim_type=self._classify_claim(claim_text),
                confidence=self._estimate_claim_confidence(claim_text),
                source_span=(0, len(claim_text)),
                entities=self._extract_entities(claim_text),
                temporal_markers=self._extract_temporal_markers(claim_text)
            )
            
            verification = self.verify_claim(claim, sources)
            return self.format_output({
                'claim': claim.to_dict(),
                'verification': verification.to_dict()
            })
        
        elif operation == 'detect_hallucinations':
            claims = self.extract_claims(text)
            signals = self.detect_hallucinations(text, claims)
            return self.format_output({
                'signals': [
                    {
                        'type': s.signal_type,
                        'severity': round(s.severity, 3),
                        'description': s.description,
                        'mitigation': s.mitigation
                    }
                    for s in signals
                ],
                'count': len(signals)
            })
        
        elif operation == 'stats':
            return self.format_output(dict(self.stats))
        
        # Default: full verification report
        sources = inputs.get('sources', [])
        report = self.generate_grounding_report(text, sources)
        
        self.log_execution(inputs, {'report': report})
        
        return self.format_output({
            'report': {
                'timestamp': report.timestamp,
                'total_claims': report.total_claims,
                'grounded_claims': report.grounded_claims,
                'grounding_score': round(report.overall_grounding_score, 3),
                'hallucination_signals': len(report.hallucination_signals),
                'verifications': [v.to_dict() for v in report.claim_verifications],
                'signals': [
                    {
                        'type': s.signal_type,
                        'severity': round(s.severity, 3),
                        'description': s.description
                    }
                    for s in report.hallucination_signals
                ],
                'recommendations': report.recommendations
            }
        })
    
    def get_output_schema(self) -> Dict[str, Any]:
        return {
            'verify': {
                'report': {
                    'total_claims': 'int',
                    'grounded_claims': 'int',
                    'grounding_score': 'float',
                    'verifications': 'list',
                    'recommendations': 'list'
                }
            },
            'extract_claims': {
                'claims': 'list',
                'count': 'int'
            },
            'detect_hallucinations': {
                'signals': 'list',
                'count': 'int'
            }
        }
    
    # ============================================================================
    # CROSS-MODULE INTEGRATIONS
    # ============================================================================
    
    def integrate_with_rag_retrieval(self) -> Dict[str, Any]:
        """Integration with RAG retrieval for source tracking"""
        return {
            'integration': 'rag_retrieval',
            'handoff': 'RAGRetrievalModule provides sources for citation verification',
            'benefits': [
                'Automatic source attribution',
                'Retrieval-time grounding checks',
                'Citation quality scoring'
            ]
        }
    
    def integrate_with_knowledge_graph(self) -> Dict[str, Any]:
        """Integration with knowledge graph for fact checking"""
        return {
            'integration': 'knowledge_graph',
            'handoff': 'KnowledgeGraphModule enables graph-based fact verification',
            'benefits': [
                'Entity-level verification',
                'Relationship validation',
                'Transitive fact checking'
            ]
        }
    
    def integrate_with_adaptive_retrieval(self) -> Dict[str, Any]:
        """Integration with adaptive retrieval"""
        return {
            'integration': 'adaptive_retrieval',
            'handoff': 'Verification signals guide retrieval strategy selection',
            'benefits': [
                'Verification-aware routing',
                'Citation-focused retrieval',
                'Grounding feedback loop'
            ]
        }
    
    def integrate_with_guardrails(self) -> Dict[str, Any]:
        """Integration with guardrails"""
        return {
            'integration': 'guardrails',
            'handoff': 'GuardrailsModule enforces grounding constraints',
            'benefits': [
                'Minimum grounding thresholds',
                'Hallucination blocking',
                'Citation requirements'
            ]
        }
    
    def integrate_with_production_monitor(self) -> Dict[str, Any]:
        """Integration with production monitoring"""
        return {
            'integration': 'production_monitor',
            'handoff': 'ProductionMonitorModule tracks hallucination rates',
            'benefits': [
                'Grounding score trends',
                'Hallucination pattern detection',
                'Alert on degradation'
            ]
        }


__all__ = [
    'GroundingVerificationModule',
    'VerificationMethod',
    'GroundingLevel',
    'ClaimType',
    'ConfidenceLevel',
    'Claim',
    'Citation',
    'VerificationResult',
    'HallucinationSignal',
    'GroundingReport'
]
