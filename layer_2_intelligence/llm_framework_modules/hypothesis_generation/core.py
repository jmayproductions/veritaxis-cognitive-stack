"""
Core Hypothesis Management
===========================

Central hypothesis lifecycle management.
"""

from typing import Dict, List, Optional, Any, Set
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import uuid


class HypothesisStatus(Enum):
    """Hypothesis lifecycle status"""
    PROPOSED = "proposed"
    UNDER_REVIEW = "under_review"
    TESTING = "testing"
    VALIDATED = "validated"
    REFUTED = "refuted"
    UNCERTAIN = "uncertain"
    REVISED = "revised"
    ARCHIVED = "archived"


class HypothesisPriority(Enum):
    """Hypothesis testing priority"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class EvidenceType(Enum):
    """Types of evidence"""
    OBSERVATIONAL = "observational"
    EXPERIMENTAL = "experimental"
    STATISTICAL = "statistical"
    ANECDOTAL = "anecdotal"
    EXPERT_OPINION = "expert_opinion"
    SIMULATED = "simulated"
    HISTORICAL = "historical"


class SupportLevel(Enum):
    """How much evidence supports a hypothesis"""
    STRONG_SUPPORT = "strong_support"
    MODERATE_SUPPORT = "moderate_support"
    WEAK_SUPPORT = "weak_support"
    NEUTRAL = "neutral"
    WEAK_AGAINST = "weak_against"
    MODERATE_AGAINST = "moderate_against"
    STRONG_AGAINST = "strong_against"


@dataclass
class Evidence:
    """Evidence for or against a hypothesis"""
    evidence_id: str
    evidence_type: EvidenceType
    description: str
    data: Any
    support_level: SupportLevel
    confidence: float  # 0.0 to 1.0
    source: str
    collected_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Hypothesis:
    """
    A testable hypothesis
    
    Represents a proposed explanation or prediction
    that can be validated through testing
    """
    hypothesis_id: str
    statement: str
    status: HypothesisStatus
    priority: HypothesisPriority
    
    # Context
    domain: str
    tags: List[str] = field(default_factory=list)
    
    # Supporting information
    rationale: str = ""
    assumptions: List[str] = field(default_factory=list)
    predictions: List[str] = field(default_factory=list)
    
    # Evidence
    supporting_evidence: List[Evidence] = field(default_factory=list)
    contradicting_evidence: List[Evidence] = field(default_factory=list)
    
    # Testing
    test_plan_ids: List[str] = field(default_factory=list)
    test_results: List[Dict[str, Any]] = field(default_factory=list)
    
    # Confidence and probability
    prior_probability: float = 0.5  # Initial belief (0.0 to 1.0)
    posterior_probability: float = 0.5  # Updated after evidence
    confidence_interval: tuple = (0.0, 1.0)
    
    # Related hypotheses
    alternative_hypotheses: List[str] = field(default_factory=list)
    parent_hypothesis_id: Optional[str] = None
    child_hypothesis_ids: List[str] = field(default_factory=list)
    
    # Metadata
    proposed_by: str = "system"
    proposed_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class HypothesisGenerationModule:
    """
    Hypothesis Generation & Testing Module
    
    Manages the full lifecycle of hypotheses:
    - Generation from observations
    - Formulation and refinement
    - Testing and validation
    - Bayesian updating
    - Counterfactual reasoning
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Hypothesis storage
        self.hypotheses: Dict[str, Hypothesis] = {}
        
        # Evidence storage
        self.evidence_store: Dict[str, Evidence] = {}
        
        # Statistics
        self.stats = {
            'total_hypotheses': 0,
            'by_status': {},
            'by_priority': {},
            'validated_count': 0,
            'refuted_count': 0
        }
    
    def create_hypothesis(
        self,
        statement: str,
        domain: str,
        priority: HypothesisPriority = HypothesisPriority.MEDIUM,
        rationale: str = "",
        assumptions: Optional[List[str]] = None,
        predictions: Optional[List[str]] = None,
        prior_probability: float = 0.5,
        tags: Optional[List[str]] = None,
        proposed_by: str = "system",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Hypothesis:
        """Create a new hypothesis"""
        hypothesis_id = f"HYPO-{uuid.uuid4().hex[:8]}"
        
        hypothesis = Hypothesis(
            hypothesis_id=hypothesis_id,
            statement=statement,
            status=HypothesisStatus.PROPOSED,
            priority=priority,
            domain=domain,
            rationale=rationale,
            assumptions=assumptions or [],
            predictions=predictions or [],
            prior_probability=prior_probability,
            posterior_probability=prior_probability,
            tags=tags or [],
            proposed_by=proposed_by,
            metadata=metadata or {}
        )
        
        self.hypotheses[hypothesis_id] = hypothesis
        self._update_stats()
        
        return hypothesis
    
    def add_evidence(
        self,
        hypothesis_id: str,
        evidence_type: EvidenceType,
        description: str,
        data: Any,
        support_level: SupportLevel,
        confidence: float,
        source: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Evidence:
        """Add evidence for or against a hypothesis"""
        if hypothesis_id not in self.hypotheses:
            raise ValueError(f"Hypothesis {hypothesis_id} not found")
        
        evidence_id = f"EVID-{uuid.uuid4().hex[:8]}"
        
        evidence = Evidence(
            evidence_id=evidence_id,
            evidence_type=evidence_type,
            description=description,
            data=data,
            support_level=support_level,
            confidence=confidence,
            source=source,
            collected_at=datetime.now(),
            metadata=metadata or {}
        )
        
        # Store evidence
        self.evidence_store[evidence_id] = evidence
        
        # Add to hypothesis
        hypothesis = self.hypotheses[hypothesis_id]
        
        if support_level in [SupportLevel.STRONG_SUPPORT, SupportLevel.MODERATE_SUPPORT, SupportLevel.WEAK_SUPPORT]:
            hypothesis.supporting_evidence.append(evidence)
        elif support_level in [SupportLevel.STRONG_AGAINST, SupportLevel.MODERATE_AGAINST, SupportLevel.WEAK_AGAINST]:
            hypothesis.contradicting_evidence.append(evidence)
        
        hypothesis.updated_at = datetime.now()
        
        return evidence
    
    def update_hypothesis_status(
        self,
        hypothesis_id: str,
        new_status: HypothesisStatus,
        reason: str = ""
    ):
        """Update hypothesis status"""
        if hypothesis_id not in self.hypotheses:
            raise ValueError(f"Hypothesis {hypothesis_id} not found")
        
        hypothesis = self.hypotheses[hypothesis_id]
        old_status = hypothesis.status
        hypothesis.status = new_status
        hypothesis.updated_at = datetime.now()
        
        if reason:
            if 'status_history' not in hypothesis.metadata:
                hypothesis.metadata['status_history'] = []
            hypothesis.metadata['status_history'].append({
                'from': old_status.value,
                'to': new_status.value,
                'reason': reason,
                'timestamp': datetime.now()
            })
        
        self._update_stats()
    
    def update_posterior_probability(
        self,
        hypothesis_id: str,
        new_posterior: float,
        confidence_interval: Optional[tuple] = None
    ):
        """Update hypothesis probability after evidence"""
        if hypothesis_id not in self.hypotheses:
            raise ValueError(f"Hypothesis {hypothesis_id} not found")
        
        hypothesis = self.hypotheses[hypothesis_id]
        hypothesis.posterior_probability = new_posterior
        
        if confidence_interval:
            hypothesis.confidence_interval = confidence_interval
        
        hypothesis.updated_at = datetime.now()
    
    def get_hypothesis(self, hypothesis_id: str) -> Optional[Hypothesis]:
        """Get hypothesis by ID"""
        return self.hypotheses.get(hypothesis_id)
    
    def list_hypotheses(
        self,
        status: Optional[HypothesisStatus] = None,
        priority: Optional[HypothesisPriority] = None,
        domain: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> List[Hypothesis]:
        """List hypotheses with optional filters"""
        results = list(self.hypotheses.values())
        
        if status:
            results = [h for h in results if h.status == status]
        
        if priority:
            results = [h for h in results if h.priority == priority]
        
        if domain:
            results = [h for h in results if h.domain == domain]
        
        if tags:
            tag_set = set(tags)
            results = [h for h in results if tag_set.intersection(set(h.tags))]
        
        return results
    
    def link_hypotheses(
        self,
        parent_id: str,
        child_id: str
    ):
        """Create parent-child relationship between hypotheses"""
        if parent_id not in self.hypotheses or child_id not in self.hypotheses:
            raise ValueError("Both hypotheses must exist")
        
        parent = self.hypotheses[parent_id]
        child = self.hypotheses[child_id]
        
        if child_id not in parent.child_hypothesis_ids:
            parent.child_hypothesis_ids.append(child_id)
        
        child.parent_hypothesis_id = parent_id
    
    def mark_alternatives(
        self,
        hypothesis_id: str,
        alternative_ids: List[str]
    ):
        """Mark hypotheses as alternatives to each other"""
        if hypothesis_id not in self.hypotheses:
            raise ValueError(f"Hypothesis {hypothesis_id} not found")
        
        hypothesis = self.hypotheses[hypothesis_id]
        
        for alt_id in alternative_ids:
            if alt_id not in self.hypotheses:
                raise ValueError(f"Alternative hypothesis {alt_id} not found")
            
            if alt_id not in hypothesis.alternative_hypotheses:
                hypothesis.alternative_hypotheses.append(alt_id)
            
            # Make relationship bidirectional
            alt_hypothesis = self.hypotheses[alt_id]
            if hypothesis_id not in alt_hypothesis.alternative_hypotheses:
                alt_hypothesis.alternative_hypotheses.append(hypothesis_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get hypothesis statistics"""
        return self.stats.copy()
    
    def _update_stats(self):
        """Update internal statistics"""
        self.stats['total_hypotheses'] = len(self.hypotheses)
        
        # By status
        by_status = {}
        for hypothesis in self.hypotheses.values():
            status = hypothesis.status.value
            by_status[status] = by_status.get(status, 0) + 1
        self.stats['by_status'] = by_status
        
        # By priority
        by_priority = {}
        for hypothesis in self.hypotheses.values():
            priority = hypothesis.priority.value
            by_priority[priority] = by_priority.get(priority, 0) + 1
        self.stats['by_priority'] = by_priority
        
        # Validated/refuted
        self.stats['validated_count'] = by_status.get('validated', 0)
        self.stats['refuted_count'] = by_status.get('refuted', 0)
    
    def generate_report(
        self,
        hypothesis_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive hypothesis report"""
        hypothesis = self.get_hypothesis(hypothesis_id)
        
        if not hypothesis:
            return {'error': 'Hypothesis not found'}
        
        return {
            'hypothesis_id': hypothesis.hypothesis_id,
            'statement': hypothesis.statement,
            'status': hypothesis.status.value,
            'priority': hypothesis.priority.value,
            'domain': hypothesis.domain,
            'rationale': hypothesis.rationale,
            'assumptions': hypothesis.assumptions,
            'predictions': hypothesis.predictions,
            'probability': {
                'prior': hypothesis.prior_probability,
                'posterior': hypothesis.posterior_probability,
                'confidence_interval': hypothesis.confidence_interval
            },
            'evidence': {
                'supporting': len(hypothesis.supporting_evidence),
                'contradicting': len(hypothesis.contradicting_evidence)
            },
            'testing': {
                'test_plans': len(hypothesis.test_plan_ids),
                'test_results': len(hypothesis.test_results)
            },
            'relationships': {
                'alternatives': len(hypothesis.alternative_hypotheses),
                'parent': hypothesis.parent_hypothesis_id,
                'children': len(hypothesis.child_hypothesis_ids)
            },
            'timeline': {
                'proposed_at': hypothesis.proposed_at,
                'updated_at': hypothesis.updated_at,
                'proposed_by': hypothesis.proposed_by
            }
        }
