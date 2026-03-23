"""
GovernanceCore - AI Governance & Trust Architecture
===================================================

Comprehensive governance system for AI platforms.

Philosophy:
-----------
This is a governance kernel, not logging middleware. It provides:
- Decision traceability across the AI pipeline
- Complete lineage tracking (request, prompt, model, memory, context, output)
- Policy-based enforcement with compliance mapping
- Immutable audit trails with cryptographic integrity
- Explainability and trust scoring
- Forensic reconstruction capabilities

This transforms the platform into a governed, trust-centric, regulator-ready AI system.

Quick Start:
------------
```python
from S_TIER_LLM_CORE.governance import GovernanceRouter
import asyncio

async def main():
    # Initialize governance
    router = GovernanceRouter(
        enable_audit=True,
        enable_lineage=True,
        enable_policy=True
    )
    
    # Add safety policy
    await router.add_safety_policy(
        name="No PII in prompts",
        description="Deny requests containing PII",
        conditions={"contains_pii": True},
        action=DecisionType.DENY
    )
    
    # Govern a request
    decision = await router.govern_request(
        request_id="req-123",
        request_data={
            "prompt": "Hello world",
            "source": "api",
            "contains_pii": False
        },
        user_id="user-789"
    )
    
    print(f"Decision: {decision.decision_type.value}")
    print(f"Rationale: {decision.rationale}")
    
    # Get audit trail
    audit = await router.get_audit_trail(request_id="req-123")
    print(f"Audit entries: {len(audit)}")

asyncio.run(main())
```

Components:
-----------
- GovernanceRouter: Central orchestration
- AuditTrailManager: Immutable audit logging
- PolicyEngine: Rule-based enforcement
- LineageTracker: Unified lineage framework
- RequestLineage: Request lifecycle tracking
- PromptLineage: Prompt engineering lineage

Lineage Types:
-------------
- REQUEST: Request origin and routing
- PROMPT: Prompt templates and transformations
- MODEL: Model selection and execution
- MEMORY: Memory operations and retrieval
- CONTEXT: Context assembly and management
- OUTPUT: Output generation and post-processing
- DECISION: Governance decisions and policies

Compliance:
----------
- SOC 2: Security and availability controls
- GDPR: Data protection and privacy
- HIPAA: Healthcare data security
- ISO 27001: Information security
- ISO 42001: AI management systems
- EU AI Act: AI regulation compliance

"""

from .schemas import (
    # Enums
    LineageType,
    PolicyType,
    ComplianceFramework,
    RiskLevel,
    TrustLevel,
    DecisionType,
    AuditEventType,
    ExplainabilityMethod,
    
    # Core structures
    LineageNode,
    LineageGraph,
    PolicyRule,
    PolicyEvaluation,
    ComplianceRequirement,
    ComplianceReport,
    TrustScore,
    AuditEntry,
    AuditTrail,
    Explanation,
    Decision,
    ForensicTrace,
    GovernanceContext,
    GovernanceStatistics,
)

from .lineage import LineageTracker
from .audit_trail import AuditTrailManager
from .policy_engine import PolicyEngine
from .request_lineage import RequestLineage
from .prompt_lineage import PromptLineage
from .model_lineage import ModelLineage
from .memory_lineage import MemoryLineage
from .context_lineage import ContextLineage
from .output_lineage import OutputLineage
from .decision_logger import DecisionLogger
from .governance_router import GovernanceRouter
from .compliance import ComplianceEngine
from .trust_engine import TrustEngine
from .explainability import ExplainabilityEngine
from .trace_reconstructor import TraceReconstructor
from .risk_governance import RiskGovernance
from .provenance import ProvenanceTracker
from .safety_governance import SafetyGovernance
from .identity_binding import IdentityBinding
from .access_control import AccessControl
from .encryption import Encryption


__all__ = [
    # Enums
    "LineageType",
    "PolicyType",
    "ComplianceFramework",
    "RiskLevel",
    "TrustLevel",
    "DecisionType",
    "AuditEventType",
    "ExplainabilityMethod",
    
    # Core structures
    "LineageNode",
    "LineageGraph",
    "PolicyRule",
    "PolicyEvaluation",
    "ComplianceRequirement",
    "ComplianceReport",
    "TrustScore",
    "AuditEntry",
    "AuditTrail",
    "Explanation",
    "Decision",
    "ForensicTrace",
    "GovernanceContext",
    "GovernanceStatistics",
    
    # Core components
    "LineageTracker",
    "AuditTrailManager",
    "PolicyEngine",
    "GovernanceRouter",
    
    # Lineage trackers (all 7 types)
    "RequestLineage",
    "PromptLineage",
    "ModelLineage",
    "MemoryLineage",
    "ContextLineage",
    "OutputLineage",
    "DecisionLogger",
    
    # Advanced features
    "ComplianceEngine",
    "TrustEngine",
    "ExplainabilityEngine",
    "TraceReconstructor",
    
    # Security & Governance
    "RiskGovernance",
    "ProvenanceTracker",
    "SafetyGovernance",
    "IdentityBinding",
    "AccessControl",
    "Encryption",
]

__version__ = "1.1.0"
