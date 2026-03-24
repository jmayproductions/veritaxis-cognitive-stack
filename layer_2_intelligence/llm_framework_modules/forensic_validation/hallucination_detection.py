"""
Hallucination Detection & Factuality Verification

Detect hallucinations and verify factual accuracy.
"""

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class HallucinationType(Enum):
    """Types of hallucinations"""
    FACTUAL_ERROR = "factual_error"
    UNSUPPORTED_CLAIM = "unsupported_claim"
    CONTRADICTORY_STATEMENT = "contradictory_statement"
    FABRICATED_DETAIL = "fabricated_detail"
    MISATTRIBUTION = "misattribution"
    TEMPORAL_ERROR = "temporal_error"
    QUANTITATIVE_ERROR = "quantitative_error"


class DetectionMethod(Enum):
    """Hallucination detection methods"""
    GROUNDING_CHECK = "grounding_check"
    CONTRADICTION_DETECTION = "contradiction_detection"
    FACT_VERIFICATION = "fact_verification"
    ATTRIBUTION_CHECK = "attribution_check"
    CROSS_REFERENCE = "cross_reference"
    CONSISTENCY_CHECK = "consistency_check"


@dataclass
class GroundingCheck:
    """Grounding verification result"""
    claim: str
    is_grounded: bool
    supporting_sources: List[str] = field(default_factory=list)
    confidence: float = 0.0
    reasoning: str = ""
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class HallucinationDetection:
    """Hallucination detection result"""
    detection_id: str
    content: str
    hallucination_type: HallucinationType
    detected: bool
    confidence: float
    evidence: str = ""
    location: Optional[str] = None
    severity: str = "medium"
    timestamp: datetime = field(default_factory=datetime.now)


class FactualityVerifier:
    """
    Verify factual accuracy of claims.
    
    Features:
    - Claim extraction
    - Fact verification against sources
    - Confidence scoring
    - Evidence tracking
    """
    
    def __init__(self):
        self.verified_facts: Dict[str, bool] = {}
        self.fact_history: List[Dict[str, Any]] = []
    
    def extract_claims(self, content: str) -> List[str]:
        """Extract factual claims from content"""
        # Simplified claim extraction (in production, use NLP)
        # Look for sentences with factual indicators
        sentences = content.split('.')
        claims = []
        
        factual_indicators = [
            'is', 'are', 'was', 'were', 'has', 'have', 'had',
            'the', 'a', 'an', 'in', 'on', 'at'
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and any(indicator in sentence.lower() for indicator in factual_indicators):
                if len(sentence.split()) > 3:  # Minimum claim length
                    claims.append(sentence)
        
        return claims
    
    def verify_claim(
        self,
        claim: str,
        sources: List[str],
        strict: bool = False
    ) -> Dict[str, Any]:
        """Verify a single claim against sources"""
        # Simple verification - check if claim terms appear in sources
        claim_terms = set(claim.lower().split())
        
        supporting_sources = []
        evidence_count = 0
        
        for source in sources:
            source_terms = set(source.lower().split())
            overlap = claim_terms.intersection(source_terms)
            
            # Consider claim supported if significant overlap
            overlap_ratio = len(overlap) / len(claim_terms) if claim_terms else 0
            
            if overlap_ratio > 0.5:  # 50% of claim terms found
                supporting_sources.append(source[:100])  # Store snippet
                evidence_count += 1
        
        # Determine if verified
        is_verified = evidence_count > 0
        if strict:
            is_verified = evidence_count >= 2  # Require multiple sources
        
        confidence = min(evidence_count / 2.0, 1.0) if evidence_count > 0 else 0.0
        
        # Store result
        self.verified_facts[claim] = is_verified
        
        result = {
            'claim': claim,
            'is_verified': is_verified,
            'supporting_sources': supporting_sources,
            'evidence_count': evidence_count,
            'confidence': confidence,
            'timestamp': datetime.now()
        }
        
        self.fact_history.append(result)
        
        return result
    
    def verify_all_claims(
        self,
        content: str,
        sources: List[str]
    ) -> Dict[str, Any]:
        """Verify all claims in content"""
        claims = self.extract_claims(content)
        
        results = []
        verified_count = 0
        
        for claim in claims:
            result = self.verify_claim(claim, sources)
            results.append(result)
            
            if result['is_verified']:
                verified_count += 1
        
        verification_rate = verified_count / len(claims) if claims else 0.0
        
        return {
            'total_claims': len(claims),
            'verified_claims': verified_count,
            'unverified_claims': len(claims) - verified_count,
            'verification_rate': verification_rate,
            'claim_results': results,
            'is_factual': verification_rate > 0.7  # 70% threshold
        }


class ClaimValidator:
    """
    Validate claims for consistency and attribution.
    
    Features:
    - Consistency checking
    - Attribution verification
    - Cross-reference validation
    - Contradiction detection
    """
    
    def __init__(self):
        self.known_claims: Dict[str, Any] = {}
        self.contradictions: List[Dict[str, Any]] = []
    
    def check_consistency(
        self,
        claim: str,
        context: List[str]
    ) -> Dict[str, Any]:
        """Check claim consistency with context"""
        claim_terms = set(claim.lower().split())
        
        supporting_context = []
        contradicting_context = []
        
        # Contradiction indicators
        negation_words = {'not', 'no', 'never', 'none', 'neither', 'nor'}
        
        for ctx in context:
            ctx_terms = set(ctx.lower().split())
            overlap = claim_terms.intersection(ctx_terms)
            
            # Check for negation patterns
            has_negation = any(word in ctx_terms for word in negation_words)
            has_overlap = len(overlap) > 2
            
            if has_overlap and has_negation:
                contradicting_context.append(ctx)
            elif has_overlap:
                supporting_context.append(ctx)
        
        is_consistent = len(contradicting_context) == 0
        
        return {
            'claim': claim,
            'is_consistent': is_consistent,
            'supporting_context': supporting_context,
            'contradicting_context': contradicting_context,
            'consistency_score': 1.0 if is_consistent else 0.0
        }
    
    def detect_contradictions(
        self,
        claims: List[str]
    ) -> List[Dict[str, Any]]:
        """Detect contradictions between claims"""
        contradictions = []
        
        # Compare each pair of claims
        for i, claim1 in enumerate(claims):
            for j, claim2 in enumerate(claims[i+1:], start=i+1):
                # Check for contradictory terms
                terms1 = set(claim1.lower().split())
                terms2 = set(claim2.lower().split())
                
                # Look for negation patterns
                negation_words = {'not', 'no', 'never'}
                
                has_negation_1 = any(word in terms1 for word in negation_words)
                has_negation_2 = any(word in terms2 for word in negation_words)
                
                # If one has negation and they share terms, might be contradiction
                if has_negation_1 != has_negation_2:
                    overlap = terms1.intersection(terms2)
                    if len(overlap) > 2:
                        contradiction = {
                            'claim1': claim1,
                            'claim2': claim2,
                            'shared_terms': list(overlap),
                            'confidence': len(overlap) / max(len(terms1), len(terms2))
                        }
                        contradictions.append(contradiction)
        
        self.contradictions.extend(contradictions)
        return contradictions


class HallucinationDetector:
    """
    Comprehensive hallucination detection system.
    
    Features:
    - Multi-method detection
    - Grounding verification
    - Factuality checking
    - Claim validation
    - Severity assessment
    """
    
    def __init__(self):
        self.factuality_verifier = FactualityVerifier()
        self.claim_validator = ClaimValidator()
        self.detections: List[HallucinationDetection] = []
        
        self.stats = {
            'total_checks': 0,
            'hallucinations_detected': 0,
            'by_type': {},
            'by_method': {}
        }
    
    def check_grounding(
        self,
        content: str,
        sources: List[str],
        min_confidence: float = 0.5
    ) -> GroundingCheck:
        """Check if content is grounded in sources"""
        # Verify all claims
        verification_result = self.factuality_verifier.verify_all_claims(content, sources)
        
        is_grounded = verification_result['is_factual']
        
        # Collect supporting sources
        supporting_sources = []
        for claim_result in verification_result['claim_results']:
            supporting_sources.extend(claim_result['supporting_sources'])
        
        supporting_sources = list(set(supporting_sources))  # Remove duplicates
        
        return GroundingCheck(
            claim=content[:200],  # Store snippet
            is_grounded=is_grounded,
            supporting_sources=supporting_sources,
            confidence=verification_result['verification_rate'],
            reasoning=f"Verified {verification_result['verified_claims']}/{verification_result['total_claims']} claims"
        )
    
    def detect_unsupported_claims(
        self,
        content: str,
        sources: List[str]
    ) -> List[HallucinationDetection]:
        """Detect unsupported claims"""
        detections = []
        
        # Extract and verify claims
        claims = self.factuality_verifier.extract_claims(content)
        
        for claim in claims:
            result = self.factuality_verifier.verify_claim(claim, sources)
            
            if not result['is_verified']:
                detection = HallucinationDetection(
                    detection_id=f"detect_{len(self.detections)}",
                    content=claim,
                    hallucination_type=HallucinationType.UNSUPPORTED_CLAIM,
                    detected=True,
                    confidence=1.0 - result['confidence'],
                    evidence=f"No supporting sources found for claim",
                    severity="high" if result['confidence'] < 0.3 else "medium"
                )
                
                detections.append(detection)
                self.detections.append(detection)
                
                self.stats['hallucinations_detected'] += 1
                self.stats['by_type']['unsupported_claim'] = \
                    self.stats['by_type'].get('unsupported_claim', 0) + 1
        
        self.stats['total_checks'] += 1
        self.stats['by_method']['grounding_check'] = \
            self.stats['by_method'].get('grounding_check', 0) + 1
        
        return detections
    
    def detect_contradictions(
        self,
        content: str
    ) -> List[HallucinationDetection]:
        """Detect internal contradictions"""
        detections = []
        
        claims = self.factuality_verifier.extract_claims(content)
        contradictions = self.claim_validator.detect_contradictions(claims)
        
        for contradiction in contradictions:
            detection = HallucinationDetection(
                detection_id=f"detect_{len(self.detections)}",
                content=f"{contradiction['claim1']} vs {contradiction['claim2']}",
                hallucination_type=HallucinationType.CONTRADICTORY_STATEMENT,
                detected=True,
                confidence=contradiction['confidence'],
                evidence=f"Claims contradict: {', '.join(contradiction['shared_terms'])}",
                severity="high"
            )
            
            detections.append(detection)
            self.detections.append(detection)
            
            self.stats['hallucinations_detected'] += 1
            self.stats['by_type']['contradictory_statement'] = \
                self.stats['by_type'].get('contradictory_statement', 0) + 1
        
        self.stats['total_checks'] += 1
        self.stats['by_method']['contradiction_detection'] = \
            self.stats['by_method'].get('contradiction_detection', 0) + 1
        
        return detections
    
    def comprehensive_check(
        self,
        content: str,
        sources: List[str]
    ) -> Dict[str, Any]:
        """Comprehensive hallucination check"""
        # Check grounding
        grounding = self.check_grounding(content, sources)
        
        # Detect unsupported claims
        unsupported = self.detect_unsupported_claims(content, sources)
        
        # Detect contradictions
        contradictions = self.detect_contradictions(content)
        
        all_detections = unsupported + contradictions
        
        # Determine overall status
        has_hallucinations = len(all_detections) > 0
        severity = "none"
        
        if has_hallucinations:
            critical_count = len([d for d in all_detections if d.severity == "high"])
            if critical_count > 0:
                severity = "high"
            else:
                severity = "medium"
        
        return {
            'has_hallucinations': has_hallucinations,
            'hallucination_count': len(all_detections),
            'severity': severity,
            'grounding_check': grounding,
            'detections': all_detections,
            'is_safe_to_use': not has_hallucinations or severity != "high",
            'recommendations': self._generate_recommendations(all_detections)
        }
    
    def _generate_recommendations(
        self,
        detections: List[HallucinationDetection]
    ) -> List[str]:
        """Generate recommendations based on detections"""
        recommendations = []
        
        if not detections:
            return ["Content appears factual and well-grounded"]
        
        unsupported_count = len([
            d for d in detections 
            if d.hallucination_type == HallucinationType.UNSUPPORTED_CLAIM
        ])
        
        contradiction_count = len([
            d for d in detections 
            if d.hallucination_type == HallucinationType.CONTRADICTORY_STATEMENT
        ])
        
        if unsupported_count > 0:
            recommendations.append(f"Remove or verify {unsupported_count} unsupported claim(s)")
        
        if contradiction_count > 0:
            recommendations.append(f"Resolve {contradiction_count} contradiction(s)")
        
        high_severity_count = len([d for d in detections if d.severity == "high"])
        if high_severity_count > 0:
            recommendations.append("Critical issues detected - do not use content as-is")
        
        return recommendations
