# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE
# AI Governance & Legal Intelligence Core
# ═══════════════════════════════════════════════════════════════════════════════
# Policy, Law, Compliance, Ethics, and Institutional Control Layer
#
# Not rules. Institutions.
# Not safety. Legitimacy.
# Not guardrails. Governance architecture.
# ═══════════════════════════════════════════════════════════════════════════════

"""
S_TIER_AI_GOVERNANCE_CORE - AI Constitutional Infrastructure

This framework governs:
- Behavior
- Evolution
- Decision-making
- Data usage
- Autonomy
- Learning
- Delegation
- Memory
- Deployment
- Scale

Governance Logic Model:
Policy → Law → Ethics → Compliance → Oversight → Execution

No bypass paths.
No hardcoded overrides.
No silent escalation.
No shadow logic.
"""

__version__ = "1.0.0"
__codename__ = "INSTITUTIONAL_LEGITIMACY"

__all__ = ["__version__", "__codename__"]

# Core engines - safe import
try:
    from .core import (
        GovernanceEngine,
        LegalEngine,
        ComplianceEngine,
        PolicyEngine,
        EthicsEngine,
        AuditEngine,
        OversightEngine,
        LegitimacyEngine,
    )
    __all__.extend([
        "GovernanceEngine", "LegalEngine", "ComplianceEngine", "PolicyEngine",
        "EthicsEngine", "AuditEngine", "OversightEngine", "LegitimacyEngine",
    ])
except ImportError:
    pass

# Law models
try:
    from .law import (
        LegalModel,
        JurisdictionModel,
        LiabilityModel,
        AccountabilityModel,
        RightsModel,
        LegalReasoning,
    )
    __all__.extend([
        "LegalModel", "JurisdictionModel", "LiabilityModel",
        "AccountabilityModel", "RightsModel", "LegalReasoning",
    ])
except ImportError:
    pass

# Compliance
try:
    from .compliance import (
        RegulatoryModel,
        ComplianceRules,
        AuditRules,
        ReportingEngine,
        ComplianceMonitor,
    )
    __all__.extend([
        "RegulatoryModel", "ComplianceRules", "AuditRules",
        "ReportingEngine", "ComplianceMonitor",
    ])
except ImportError:
    pass

# Policy
try:
    from .policy import (
        PolicySchema,
        PolicyRegistry,
        PolicyEnforcement,
        PolicyInterpreter,
        PolicyRouter,
    )
    __all__.extend([
        "PolicySchema", "PolicyRegistry", "PolicyEnforcement",
        "PolicyInterpreter", "PolicyRouter",
    ])
except ImportError:
    pass

# Ethics
try:
    from .ethics import (
        EthicsModel,
        MoralConstraints,
        HarmPrevention,
        FairnessEngine,
        BiasMitigation,
    )
    __all__.extend([
        "EthicsModel", "MoralConstraints", "HarmPrevention",
        "FairnessEngine", "BiasMitigation",
    ])
except ImportError:
    pass

# Rights
try:
    from .rights import (
        DataRights,
        PrivacyRights,
        UserRights,
        ConsentModel,
        SovereigntyModel,
    )
    __all__.extend([
        "DataRights", "PrivacyRights", "UserRights",
        "ConsentModel", "SovereigntyModel",
    ])
except ImportError:
    pass

# Oversight
try:
    from .oversight import (
        OversightModel,
        HumanInLoop,
        EscalationPaths,
        VetoEngine,
        OverrideEngine,
    )
    __all__.extend([
        "OversightModel", "HumanInLoop", "EscalationPaths",
        "VetoEngine", "OverrideEngine",
    ])
except ImportError:
    pass

# Audit
try:
    from .audit import (
        AuditTrail,
        AuditVerifier,
        AuditReporter,
        ComplianceLogger,
        AuditArchive,
    )
    __all__.extend([
        "AuditTrail", "AuditVerifier", "AuditReporter",
        "ComplianceLogger", "AuditArchive",
    ])
except ImportError:
    pass

# Governance models
try:
    from .governance_models import (
        CorporateModel,
        PublicSectorModel,
        ResearchModel,
        MilitaryModel,
        OpenSystemModel,
    )
    __all__.extend([
        "CorporateModel", "PublicSectorModel", "ResearchModel",
        "MilitaryModel", "OpenSystemModel",
    ])
except ImportError:
    pass

# Simulation
try:
    from .simulation import (
        PolicySimulator,
        ComplianceSimulator,
        EthicsSimulator,
        CrisisSimulator,
        GovernanceStressTest,
    )
    __all__.extend([
        "PolicySimulator", "ComplianceSimulator", "EthicsSimulator",
        "CrisisSimulator", "GovernanceStressTest",
    ])
except ImportError:
    pass

# Integration bridges
try:
    from .integration import (
        CoreBridge,
        EvolutionBridge,
        CivilizationBridge,
        DeterministicBridge,
        TestbedBridge,
    )
    __all__.extend([
        "CoreBridge", "EvolutionBridge", "CivilizationBridge",
        "DeterministicBridge", "TestbedBridge",
    ])
except ImportError:
    pass
