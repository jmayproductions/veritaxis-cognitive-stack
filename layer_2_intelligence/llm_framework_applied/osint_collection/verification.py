"""
Verification Engine
===================

Verification and credibility assessment for intelligence.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class VerificationMethod(Enum):
    """Verification methods"""
    CROSS_REFERENCE = "cross_reference"
    SOURCE_VALIDATION = "source_validation"
    FACT_CHECK = "fact_check"
    CONSISTENCY_CHECK = "consistency_check"
    TEMPORAL_VALIDATION = "temporal_validation"
    EXPERT_REVIEW = "expert_review"
    AUTOMATED_CHECK = "automated_check"


@dataclass
class VerificationResult:
    """Result from verification check"""
    method: VerificationMethod
    verified: bool
    confidence: float  # 0.0 to 1.0
    
    # Details
    evidence: List[str] = field(default_factory=list)
    contradictions: List[str] = field(default_factory=list)
    
    # Explanation
    explanation: str = ""
    
    # Metadata
    checked_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class SourceCredibilityScorer:
    """
    Source credibility scoring
    
    Evaluates source reliability based on history
    """
    
    def __init__(self):
        self.source_scores: Dict[str, Dict[str, Any]] = {}
    
    def score_source(
        self,
        source_id: str,
        track_record: Optional[Dict[str, int]] = None
    ) -> float:
        """
        Score source credibility
        
        Args:
            source_id: Source identifier
            track_record: {'verified': count, 'refuted': count, 'total': count}
        
        Returns:
            Credibility score (0.0 to 1.0)
        """
        if source_id in self.source_scores:
            return self.source_scores[source_id]['score']
        
        # Default score for new source
        base_score = 0.5
        
        if track_record:
            total = track_record.get('total', 0)
            verified = track_record.get('verified', 0)
            refuted = track_record.get('refuted', 0)
            
            if total > 0:
                accuracy = (verified - refuted) / total
                # Normalize to 0-1 range
                score = max(0.0, min(1.0, 0.5 + accuracy))
            else:
                score = base_score
        else:
            score = base_score
        
        self.source_scores[source_id] = {
            'score': score,
            'last_updated': datetime.now()
        }
        
        return score
    
    def update_score(
        self,
        source_id: str,
        outcome: str  # 'verified' or 'refuted'
    ):
        """Update source score based on outcome"""
        if source_id not in self.source_scores:
            self.source_scores[source_id] = {
                'score': 0.5,
                'verified_count': 0,
                'refuted_count': 0
            }
        
        source = self.source_scores[source_id]
        
        if outcome == 'verified':
            source['verified_count'] = source.get('verified_count', 0) + 1
            # Increase score slightly
            source['score'] = min(1.0, source['score'] + 0.05)
        elif outcome == 'refuted':
            source['refuted_count'] = source.get('refuted_count', 0) + 1
            # Decrease score
            source['score'] = max(0.0, source['score'] - 0.1)
        
        source['last_updated'] = datetime.now()


class CrossReferenceValidator:
    """
    Cross-reference validation
    
    Validates information by checking multiple sources
    """
    
    def __init__(self):
        self.validation_history: List[Dict[str, Any]] = []
    
    def validate(
        self,
        claim: str,
        sources: List[Dict[str, Any]],
        min_sources: int = 2
    ) -> VerificationResult:
        """
        Validate claim across sources
        
        Args:
            claim: Claim to validate
            sources: List of source data
            min_sources: Minimum sources required
        
        Returns:
            VerificationResult
        """
        supporting_sources = []
        contradicting_sources = []
        
        # Check each source
        for source in sources:
            # Simplified: check if claim appears in source content
            content = str(source.get('content', '')).lower()
            claim_lower = claim.lower()
            
            if claim_lower in content:
                supporting_sources.append(source.get('source_id', 'unknown'))
            else:
                # Simple contradiction detection
                negation_words = ['not', 'no', 'false', 'incorrect', 'wrong']
                if any(word in content for word in negation_words):
                    contradicting_sources.append(source.get('source_id', 'unknown'))
        
        # Determine verification
        verified = len(supporting_sources) >= min_sources
        confidence = len(supporting_sources) / len(sources) if sources else 0.0
        
        result = VerificationResult(
            method=VerificationMethod.CROSS_REFERENCE,
            verified=verified,
            confidence=confidence,
            evidence=supporting_sources,
            contradictions=contradicting_sources,
            explanation=f"Found {len(supporting_sources)} supporting and {len(contradicting_sources)} contradicting sources"
        )
        
        self.validation_history.append({
            'claim': claim,
            'result': result,
            'timestamp': datetime.now()
        })
        
        return result


class FactChecker:
    """
    Fact checking engine
    
    Checks facts against known databases
    """
    
    def __init__(self):
        self.fact_database: Dict[str, Dict[str, Any]] = {}
        self.check_history: List[Dict[str, Any]] = []
    
    def add_fact(
        self,
        fact_id: str,
        statement: str,
        verified: bool,
        sources: Optional[List[str]] = None
    ):
        """Add verified fact to database"""
        self.fact_database[fact_id] = {
            'statement': statement,
            'verified': verified,
            'sources': sources or [],
            'added_at': datetime.now()
        }
    
    def check_fact(
        self,
        statement: str
    ) -> VerificationResult:
        """
        Check statement against fact database
        
        Args:
            statement: Statement to check
        
        Returns:
            VerificationResult
        """
        # Simple matching (in production: use semantic similarity)
        verified = False
        confidence = 0.0
        evidence = []
        
        statement_lower = statement.lower()
        
        for fact_id, fact in self.fact_database.items():
            fact_statement = fact['statement'].lower()
            
            # Simple substring matching
            if fact_statement in statement_lower or statement_lower in fact_statement:
                verified = fact['verified']
                confidence = 0.9 if fact['verified'] else 0.1
                evidence = fact['sources']
                break
        
        result = VerificationResult(
            method=VerificationMethod.FACT_CHECK,
            verified=verified,
            confidence=confidence,
            evidence=evidence,
            explanation=f"Checked against {len(self.fact_database)} known facts"
        )
        
        self.check_history.append({
            'statement': statement,
            'result': result,
            'timestamp': datetime.now()
        })
        
        return result


class ConsistencyAnalyzer:
    """
    Consistency analysis
    
    Checks for internal consistency and contradictions
    """
    
    def __init__(self):
        self.analysis_history: List[Dict[str, Any]] = []
    
    def check_consistency(
        self,
        statements: List[str]
    ) -> Dict[str, Any]:
        """
        Check consistency across statements
        
        Args:
            statements: List of statements to check
        
        Returns:
            Consistency analysis
        """
        inconsistencies = []
        
        # Simple contradiction detection
        for i, stmt1 in enumerate(statements):
            for j, stmt2 in enumerate(statements[i+1:], start=i+1):
                # Look for negation patterns
                stmt1_lower = stmt1.lower()
                stmt2_lower = stmt2.lower()
                
                # Very simplified contradiction detection
                if 'not' in stmt1_lower and stmt2_lower.replace('not', '').strip() in stmt1_lower:
                    inconsistencies.append({
                        'statement_1': stmt1,
                        'statement_2': stmt2,
                        'type': 'negation_contradiction'
                    })
        
        analysis = {
            'total_statements': len(statements),
            'inconsistencies': inconsistencies,
            'consistent': len(inconsistencies) == 0,
            'consistency_score': 1.0 - (len(inconsistencies) / len(statements)) if statements else 1.0
        }
        
        self.analysis_history.append({
            'analysis': analysis,
            'timestamp': datetime.now()
        })
        
        return analysis
    
    def check_temporal_consistency(
        self,
        events: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Check temporal consistency of events
        
        Args:
            events: List of events with timestamps
        
        Returns:
            Temporal consistency analysis
        """
        issues = []
        
        # Sort by timestamp
        sorted_events = sorted(
            events,
            key=lambda e: e.get('timestamp', datetime.min)
        )
        
        # Check for temporal impossibilities
        for i in range(len(sorted_events) - 1):
            event1 = sorted_events[i]
            event2 = sorted_events[i + 1]
            
            # Check if event2 depends on event1 but occurs before it
            if event2.get('depends_on') == event1.get('event_id'):
                if event2['timestamp'] < event1['timestamp']:
                    issues.append({
                        'event_1': event1,
                        'event_2': event2,
                        'issue': 'dependent_event_before_prerequisite'
                    })
        
        return {
            'total_events': len(events),
            'temporal_issues': issues,
            'temporally_consistent': len(issues) == 0
        }


class VerificationEngine:
    """
    Main verification engine
    
    Coordinates multiple verification methods
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Verification components
        self.credibility_scorer = SourceCredibilityScorer()
        self.cross_reference_validator = CrossReferenceValidator()
        self.fact_checker = FactChecker()
        self.consistency_analyzer = ConsistencyAnalyzer()
        
        # Verification history
        self.verification_history: List[Dict[str, Any]] = []
    
    def verify_intelligence(
        self,
        item_id: str,
        content: Any,
        sources: Optional[List[Dict[str, Any]]] = None,
        methods: Optional[List[VerificationMethod]] = None
    ) -> Dict[str, VerificationResult]:
        """
        Verify intelligence item using multiple methods
        
        Args:
            item_id: Intelligence item ID
            content: Content to verify
            sources: Supporting sources
            methods: Verification methods to use
        
        Returns:
            Dict of {method: VerificationResult}
        """
        if methods is None:
            methods = [
                VerificationMethod.CROSS_REFERENCE,
                VerificationMethod.FACT_CHECK,
                VerificationMethod.CONSISTENCY_CHECK
            ]
        
        results = {}
        
        # Cross-reference validation
        if VerificationMethod.CROSS_REFERENCE in methods and sources:
            results[VerificationMethod.CROSS_REFERENCE] = \
                self.cross_reference_validator.validate(
                    str(content),
                    sources
                )
        
        # Fact checking
        if VerificationMethod.FACT_CHECK in methods:
            results[VerificationMethod.FACT_CHECK] = \
                self.fact_checker.check_fact(str(content))
        
        # Record verification
        self.verification_history.append({
            'item_id': item_id,
            'methods': [m.value for m in methods],
            'results': results,
            'timestamp': datetime.now()
        })
        
        return results
    
    def calculate_overall_confidence(
        self,
        verification_results: Dict[VerificationMethod, VerificationResult]
    ) -> float:
        """
        Calculate overall confidence from multiple verification results
        
        Returns:
            Weighted average confidence (0.0 to 1.0)
        """
        if not verification_results:
            return 0.0
        
        # Weight different methods
        weights = {
            VerificationMethod.CROSS_REFERENCE: 1.0,
            VerificationMethod.FACT_CHECK: 0.9,
            VerificationMethod.SOURCE_VALIDATION: 0.8,
            VerificationMethod.CONSISTENCY_CHECK: 0.7,
            VerificationMethod.AUTOMATED_CHECK: 0.5
        }
        
        total_weight = 0.0
        weighted_confidence = 0.0
        
        for method, result in verification_results.items():
            weight = weights.get(method, 0.5)
            total_weight += weight
            weighted_confidence += result.confidence * weight
        
        return weighted_confidence / total_weight if total_weight > 0 else 0.0
    
    def get_verification_summary(
        self,
        item_id: str
    ) -> Dict[str, Any]:
        """Get verification summary for item"""
        # Find all verifications for this item
        item_verifications = [
            v for v in self.verification_history
            if v['item_id'] == item_id
        ]
        
        if not item_verifications:
            return {
                'item_id': item_id,
                'verified': False,
                'message': 'No verification performed'
            }
        
        # Get latest verification
        latest = item_verifications[-1]
        
        return {
            'item_id': item_id,
            'verification_count': len(item_verifications),
            'latest_verification': latest['timestamp'],
            'methods_used': latest['methods'],
            'results': latest['results']
        }
