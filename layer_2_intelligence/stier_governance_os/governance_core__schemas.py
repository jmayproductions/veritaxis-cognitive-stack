"""
GovernanceCore - Type System & Schemas
======================================

Complete type system for AI governance, trust, and compliance.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Union
from uuid import uuid4


# ============================================================================
# ENUMS - Governance Classifications
# ============================================================================

class LineageType(Enum):
    """Types of lineage tracking."""
    REQUEST = "request"          # Request lineage
    PROMPT = "prompt"            # Prompt lineage
    MODEL = "model"              # Model lineage
    MEMORY = "memory"            # Memory lineage
    CONTEXT = "context"          # Context lineage
    OUTPUT = "output"            # Output lineage
    DECISION = "decision"        # Decision lineage


class PolicyType(Enum):
    """Types of governance policies."""
    SAFETY = "safety"            # Safety policies
    CONTENT = "content"          # Content policies
    PRIVACY = "privacy"          # Privacy policies
    SECURITY = "security"        # Security policies
    ETHICAL = "ethical"          # Ethical guidelines
    LEGAL = "legal"              # Legal requirements
    OPERATIONAL = "operational"  # Operational policies
    CUSTOM = "custom"            # Custom policies


class ComplianceFramework(Enum):
    """Compliance frameworks."""
    SOC2 = "soc2"                # SOC 2 Type II
    GDPR = "gdpr"                # GDPR (EU)
    HIPAA = "hipaa"              # HIPAA (US healthcare)
    ISO27001 = "iso27001"        # ISO 27001 (InfoSec)
    ISO42001 = "iso42001"        # ISO 42001 (AI management)
    AI_ACT = "ai_act"            # EU AI Act
    CCPA = "ccpa"                # CCPA (California)
    PCI_DSS = "pci_dss"          # PCI DSS (payment)


class RiskLevel(Enum):
    """Risk classification levels."""
    MINIMAL = "minimal"          # Minimal risk
    LOW = "low"                  # Low risk
    MEDIUM = "medium"            # Medium risk
    HIGH = "high"                # High risk
    CRITICAL = "critical"        # Critical risk
    PROHIBITED = "prohibited"    # Prohibited (not allowed)


class TrustLevel(Enum):
    """Trust scoring levels."""
    UNKNOWN = "unknown"          # Trust unknown
    UNTRUSTED = "untrusted"      # Explicitly untrusted
    LOW = "low"                  # Low trust
    MEDIUM = "medium"            # Medium trust
    HIGH = "high"                # High trust
    VERIFIED = "verified"        # Cryptographically verified


class DecisionType(Enum):
    """Types of governance decisions."""
    ALLOW = "allow"              # Allowed
    DENY = "deny"                # Denied
    REVIEW = "review"            # Requires review
    ESCALATE = "escalate"        # Escalate to human
    CONDITIONAL = "conditional"  # Conditionally allowed
    WARN = "warn"                # Allow with warning


class AuditEventType(Enum):
    """Types of audit events."""
    REQUEST = "request"          # Request received
    DECISION = "decision"        # Decision made
    POLICY_CHECK = "policy_check"  # Policy evaluated
    ACCESS = "access"            # Access granted/denied
    LINEAGE = "lineage"          # Lineage recorded
    COMPLIANCE = "compliance"    # Compliance check
    TRUST = "trust"              # Trust evaluation
    EXPLAINABILITY = "explainability"  # Explanation generated
    FORENSICS = "forensics"      # Forensic event


class ExplainabilityMethod(Enum):
    """Explainability methods."""
    NONE = "none"                # No explanation
    BASIC = "basic"              # Basic explanation
    DETAILED = "detailed"        # Detailed explanation
    CAUSAL = "causal"            # Causal explanation
    COUNTERFACTUAL = "counterfactual"  # Counterfactual
    TECHNICAL = "technical"      # Technical details
    REGULATORY = "regulatory"    # Regulatory compliance


# ============================================================================
# CORE STRUCTURES - Lineage
# ============================================================================

@dataclass
class LineageNode:
    """Single node in lineage graph."""
    node_id: str = field(default_factory=lambda: str(uuid4()))
    lineage_type: LineageType = LineageType.REQUEST
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Node data
    entity_type: str = ""        # Type of entity (request, model, memory, etc.)
    entity_id: str = ""          # Entity identifier
    entity_version: str = ""     # Entity version
    
    # Node metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    # Graph relationships
    parent_nodes: List[str] = field(default_factory=list)
    child_nodes: List[str] = field(default_factory=list)
    related_nodes: List[str] = field(default_factory=list)
    
    # Provenance
    source: str = ""             # Source system/component
    operation: str = ""          # Operation performed
    operator: str = ""           # Who/what performed operation
    
    # Integrity
    checksum: Optional[str] = None
    signature: Optional[str] = None


@dataclass
class LineageGraph:
    """Complete lineage graph."""
    graph_id: str = field(default_factory=lambda: str(uuid4()))
    root_node_id: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Graph structure
    nodes: Dict[str, LineageNode] = field(default_factory=dict)
    edges: List[tuple] = field(default_factory=list)  # (from_id, to_id, relation_type)
    
    # Graph metadata
    lineage_types: Set[LineageType] = field(default_factory=set)
    depth: int = 0
    node_count: int = 0
    
    # Integrity
    immutable: bool = False
    checksum: Optional[str] = None


# ============================================================================
# CORE STRUCTURES - Policy
# ============================================================================

@dataclass
class PolicyRule:
    """Single policy rule."""
    rule_id: str = field(default_factory=lambda: str(uuid4()))
    policy_type: PolicyType = PolicyType.SAFETY
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Rule definition
    name: str = ""
    description: str = ""
    priority: int = 100          # Higher = higher priority
    enabled: bool = True
    
    # Rule conditions
    conditions: Dict[str, Any] = field(default_factory=dict)
    triggers: List[str] = field(default_factory=list)
    
    # Rule actions
    action: DecisionType = DecisionType.DENY
    remediation: Optional[str] = None
    escalation_target: Optional[str] = None
    
    # Rule metadata
    compliance_frameworks: List[ComplianceFramework] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.MEDIUM
    tags: List[str] = field(default_factory=list)
    
    # Rule versioning
    version: str = "1.0.0"
    deprecated: bool = False
    superseded_by: Optional[str] = None


@dataclass
class PolicyEvaluation:
    """Result of policy evaluation."""
    evaluation_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Evaluation context
    request_id: str = ""
    rules_evaluated: List[str] = field(default_factory=list)
    rules_triggered: List[str] = field(default_factory=list)
    
    # Evaluation result
    decision: DecisionType = DecisionType.ALLOW
    risk_level: RiskLevel = RiskLevel.LOW
    confidence: float = 1.0
    
    # Evaluation details
    violations: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    # Compliance
    compliance_status: Dict[ComplianceFramework, bool] = field(default_factory=dict)
    
    # Explainability
    explanation: str = ""
    reasoning: List[str] = field(default_factory=list)


# ============================================================================
# CORE STRUCTURES - Compliance
# ============================================================================

@dataclass
class ComplianceRequirement:
    """Single compliance requirement."""
    requirement_id: str = field(default_factory=lambda: str(uuid4()))
    framework: ComplianceFramework = ComplianceFramework.SOC2
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Requirement definition
    name: str = ""
    description: str = ""
    category: str = ""
    mandatory: bool = True
    
    # Requirement details
    control_id: str = ""         # Framework control ID (e.g., "CC6.1")
    control_description: str = ""
    evidence_required: List[str] = field(default_factory=list)
    
    # Implementation
    implemented: bool = False
    implementation_notes: str = ""
    verification_method: str = ""
    
    # Status
    last_assessed: Optional[datetime] = None
    assessment_result: str = ""
    findings: List[str] = field(default_factory=list)


@dataclass
class ComplianceReport:
    """Compliance assessment report."""
    report_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Report scope
    frameworks: List[ComplianceFramework] = field(default_factory=list)
    period_start: datetime = field(default_factory=datetime.utcnow)
    period_end: datetime = field(default_factory=datetime.utcnow)
    
    # Assessment results
    total_requirements: int = 0
    requirements_met: int = 0
    requirements_partial: int = 0
    requirements_failed: int = 0
    
    # Compliance status
    overall_compliant: bool = False
    compliance_score: float = 0.0
    
    # Findings
    findings: List[Dict[str, Any]] = field(default_factory=list)
    risks: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    # Evidence
    evidence_collected: List[str] = field(default_factory=list)
    evidence_gaps: List[str] = field(default_factory=list)


# ============================================================================
# CORE STRUCTURES - Trust
# ============================================================================

@dataclass
class TrustScore:
    """Trust scoring assessment."""
    score_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Trust assessment
    entity_type: str = ""        # What is being scored (model, agent, output)
    entity_id: str = ""
    trust_level: TrustLevel = TrustLevel.UNKNOWN
    
    # Scoring components
    confidence_score: float = 0.0    # 0.0-1.0
    reliability_score: float = 0.0   # 0.0-1.0
    consistency_score: float = 0.0   # 0.0-1.0
    transparency_score: float = 0.0  # 0.0-1.0
    
    # Aggregate score
    overall_score: float = 0.0   # 0.0-1.0
    
    # Trust factors
    positive_factors: List[str] = field(default_factory=list)
    negative_factors: List[str] = field(default_factory=list)
    risk_factors: List[str] = field(default_factory=list)
    
    # Historical context
    historical_performance: Dict[str, float] = field(default_factory=dict)
    trend: str = ""              # "improving", "stable", "degrading"
    
    # Verification
    verified: bool = False
    verification_method: Optional[str] = None
    verification_timestamp: Optional[datetime] = None


# ============================================================================
# CORE STRUCTURES - Audit
# ============================================================================

@dataclass
class AuditEntry:
    """Single audit log entry."""
    entry_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    event_type: AuditEventType = AuditEventType.REQUEST
    
    # Event context
    request_id: str = ""
    session_id: str = ""
    user_id: str = ""
    agent_id: str = ""
    
    # Event details
    action: str = ""
    resource: str = ""
    outcome: str = ""
    
    # Event data
    metadata: Dict[str, Any] = field(default_factory=dict)
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    # Security
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    authentication_method: Optional[str] = None
    
    # Governance
    policy_decision: Optional[DecisionType] = None
    risk_level: Optional[RiskLevel] = None
    compliance_frameworks: List[ComplianceFramework] = field(default_factory=list)
    
    # Integrity (immutable once set)
    checksum: Optional[str] = None
    signature: Optional[str] = None
    previous_entry_checksum: Optional[str] = None
    
    # Retention
    retention_period_days: int = 2555  # 7 years default
    archived: bool = False


@dataclass
class AuditTrail:
    """Complete audit trail."""
    trail_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Trail metadata
    name: str = ""
    description: str = ""
    
    # Trail entries
    entries: List[AuditEntry] = field(default_factory=list)
    entry_count: int = 0
    
    # Trail integrity
    immutable: bool = True
    chain_verified: bool = False
    checksum: Optional[str] = None


# ============================================================================
# CORE STRUCTURES - Explainability
# ============================================================================

@dataclass
class Explanation:
    """Explainability record."""
    explanation_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Explanation context
    request_id: str = ""
    decision_id: str = ""
    method: ExplainabilityMethod = ExplainabilityMethod.BASIC
    
    # Explanation content
    summary: str = ""
    details: str = ""
    reasoning_steps: List[str] = field(default_factory=list)
    
    # Contributing factors
    primary_factors: List[Dict[str, Any]] = field(default_factory=list)
    secondary_factors: List[Dict[str, Any]] = field(default_factory=list)
    
    # Counterfactuals
    counterfactual_scenarios: List[Dict[str, Any]] = field(default_factory=list)
    
    # Technical details
    model_reasoning: Dict[str, Any] = field(default_factory=dict)
    confidence_intervals: Dict[str, tuple] = field(default_factory=dict)
    
    # Regulatory compliance
    regulatory_requirements: List[ComplianceFramework] = field(default_factory=list)
    human_reviewable: bool = True
    
    # Metadata
    generated_by: str = ""
    generation_time_ms: float = 0.0


# ============================================================================
# CORE STRUCTURES - Decision Logging
# ============================================================================

@dataclass
class Decision:
    """Structured decision record."""
    decision_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    decision_type: DecisionType = DecisionType.ALLOW
    
    # Decision context
    request_id: str = ""
    session_id: str = ""
    user_id: str = ""
    
    # Decision details
    description: str = ""
    rationale: str = ""
    confidence: float = 1.0
    
    # Decision factors
    policies_applied: List[str] = field(default_factory=list)
    rules_triggered: List[str] = field(default_factory=list)
    risk_assessment: Optional[RiskLevel] = None
    trust_score: Optional[float] = None
    
    # Decision impact
    actions_taken: List[str] = field(default_factory=list)
    resources_affected: List[str] = field(default_factory=list)
    
    # Accountability
    decision_maker: str = ""     # System, human, or agent ID
    decision_maker_type: str = "" # "automated", "human", "hybrid"
    reviewers: List[str] = field(default_factory=list)
    
    # Explainability
    explanation: Optional[Explanation] = None
    
    # Lineage
    lineage_graph_id: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# CORE STRUCTURES - Forensics
# ============================================================================

@dataclass
class ForensicTrace:
    """Forensic reconstruction trace."""
    trace_id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Trace context
    request_id: str = ""
    reconstruction_type: str = ""  # "decision", "inference", "lineage"
    
    # Reconstructed timeline
    timeline: List[Dict[str, Any]] = field(default_factory=list)
    
    # Reconstructed lineage
    lineage_graph: Optional[LineageGraph] = None
    
    # Reconstructed decisions
    decisions: List[Decision] = field(default_factory=list)
    
    # Reconstructed state
    state_snapshots: List[Dict[str, Any]] = field(default_factory=list)
    
    # Reconstruction metadata
    reconstruction_confidence: float = 1.0
    gaps_identified: List[str] = field(default_factory=list)
    assumptions_made: List[str] = field(default_factory=list)
    
    # Evidence
    evidence_sources: List[str] = field(default_factory=list)
    evidence_chain: List[str] = field(default_factory=list)
    
    # Integrity
    tamper_checks: List[Dict[str, Any]] = field(default_factory=list)
    integrity_verified: bool = False


# ============================================================================
# CORE STRUCTURES - Governance Context
# ============================================================================

@dataclass
class GovernanceContext:
    """Governance context for a request."""
    context_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Request context
    request_id: str = ""
    session_id: str = ""
    user_id: str = ""
    
    # Governance state
    policies_active: List[str] = field(default_factory=list)
    compliance_modes: List[ComplianceFramework] = field(default_factory=list)
    risk_tolerance: RiskLevel = RiskLevel.MEDIUM
    
    # Trust context
    trust_level: TrustLevel = TrustLevel.MEDIUM
    trust_score: Optional[TrustScore] = None
    
    # Lineage tracking
    lineage_enabled: bool = True
    lineage_depth: int = 10
    
    # Explainability
    explainability_required: bool = False
    explainability_method: ExplainabilityMethod = ExplainabilityMethod.BASIC
    
    # Audit settings
    audit_level: str = "standard"  # "minimal", "standard", "detailed"
    retention_days: int = 2555
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# STATISTICS
# ============================================================================

@dataclass
class GovernanceStatistics:
    """Governance system statistics."""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Request statistics
    total_requests: int = 0
    requests_allowed: int = 0
    requests_denied: int = 0
    requests_reviewed: int = 0
    
    # Policy statistics
    policies_active: int = 0
    policies_triggered: int = 0
    violations_detected: int = 0
    
    # Compliance statistics
    compliance_checks: int = 0
    compliance_pass: int = 0
    compliance_fail: int = 0
    
    # Audit statistics
    audit_entries: int = 0
    audit_size_bytes: int = 0
    
    # Lineage statistics
    lineage_graphs: int = 0
    lineage_nodes: int = 0
    lineage_depth_avg: float = 0.0
    
    # Trust statistics
    trust_evaluations: int = 0
    trust_score_avg: float = 0.0
    
    # Performance statistics
    avg_decision_time_ms: float = 0.0
    avg_policy_eval_time_ms: float = 0.0
