"""
Forensic Investigation Stack - Modules 66-85
Complete forensic investigation framework for legal, technical, and AI model forensics

NEW: Medici Conspiracy Investigation Techniques (COMPLETE)
- ProvenanceChainAnalyzer: Detect fraudulent ownership chains, art trafficking patterns
- DocumentForensicsAnalyzer: Detect forged documents, anachronistic fonts, backdating
- CriminalNetworkMapper: Map criminal networks, detect hub-and-spoke structures
- FinancialFlowTracer: Track money laundering, shell companies, beneficial ownership
- TransitRouteAnalyzer: Track smuggling routes, free trade zone exploitation
- WitnessCorrelationEngine: Cross-validate testimony, detect contradictions
- PriceAnomalyDetector: Statistical laundering detection, valuation fraud analysis
"""

# Medici Conspiracy forensic engines
from .provenance_chain_analyzer import (
    ProvenanceChainAnalyzer,
    ProvenanceChain,
    OwnershipPeriod,
    ProvenanceDocument,
    ProvenanceAnalysis,
    DocumentType,
    RiskLevel,
    RedFlag
)

from .document_forensics_analyzer import (
    DocumentForensicsAnalyzer,
    DocumentMetadata,
    DocumentForensicAnalysis,
    SignatureAnalysis,
    StampAnalysis,
    DocumentClass,
    ForgeryIndicator,
    AuthenticityLevel
)

from .criminal_network_mapper import (
    CriminalNetworkMapper,
    NetworkNode,
    NetworkEdge,
    NetworkCluster,
    NetworkVulnerability,
    NetworkAnalysis,
    NodeType,
    EdgeType,
    NetworkPattern,
    VulnerabilityType
)

from .financial_flow_tracer import (
    FinancialFlowTracer,
    FinancialEntity,
    FinancialTransaction,
    MoneyFlow,
    FinancialFlowAnalysis,
    EntityType,
    JurisdictionRisk,
    TransactionType,
    LaunderingIndicator
)

from .transit_route_analyzer import (
    TransitRouteAnalyzer,
    Location,
    RouteSegment,
    TransitRoute,
    RoutePattern,
    TransitAnalysis,
    TransportMethod,
    LocationType,
    SmugglingIndicator
)

from .witness_correlation_engine import (
    WitnessCorrelationEngine,
    Witness,
    Statement,
    Contradiction,
    Corroboration,
    Timeline,
    WitnessCorrelationAnalysis,
    WitnessType,
    StatementType,
    CredibilityLevel,
    ContradictionType,
    CorroborationStrength
)

from .price_anomaly_detector import (
    PriceAnomalyDetector,
    Item,
    Transaction,
    PriceComparison,
    PriceAnomaly,
    MarketTrend,
    PriceAnomalyAnalysis,
    ItemCategory,
    TransactionContext,
    AnomalyType
)

from .evidence_core import (
    ForensicEvidenceModule,
    ForensicValidationModule,
    ForensicTestingModule,
    EvidenceType,
    EvidenceState,
    HashAlgorithm,
    ValidationStatus,
    EvidenceMetadata,
    EvidenceItem,
    ValidationResult,
    TestResult
)

from .chain_of_custody import (
    EvidenceProvenanceModule,
    ChainOfCustodyModule
)

from .model_forensics import (
    ModelForensicsModule,
    AdversarialDetectionModule
)

from .compliance import (
    EvidentiaryComplianceModule
)

from .knowledge_graph import (
    ForensicGraphModule,
    TemporalForensicReasoningModule
)

from .media_forensics import (
    MediaForensicsModule,
    SensorSignatureModule
)

from .osint_fusion import (
    OSINTForensicFusionModule
)

from .reporting import (
    ForensicReportGeneratorModule
)

from .forensic_agents import (
    ForensicAgentSystemModule,
    ForensicAgent,
    ForensicMultiAgentOrchestrator,
    ForensicAgentRole,
    InvestigationPhase,
    AgentCommunicationType,
    ForensicQuery,
    ForensicFinding,
    InvestigationHypothesis,
    AgentMessage
)

from .forensic_agent_enhancements import (
    ReActForensicAgentMixin,
    PlanningForensicAgentMixin,
    ForensicTool,
    ToolExecution,
    ToolCategory,
    ReActStep,
    ReasoningType,
    InvestigationPlan,
    EnhancedAgentMemory
)

from .integrity import (
    EvidenceTamperSimulationModule
)

from .archival import (
    ForensicArchivalModule
)

from .security import (
    ZeroTrustForensicAccessModule
)

from .orchestration import (
    ForensicWorkflowOrchestratorModule,
    ForensicIntelligenceSynthesisModule,
    ForensicSimulationEnvironmentModule
)

__all__ = [
    # Core Evidence (M66-68)
    'ForensicEvidenceModule',
    'ForensicValidationModule',
    'ForensicTestingModule',
    'EvidenceType',
    'EvidenceState',
    'HashAlgorithm',
    'ValidationStatus',
    'EvidenceMetadata',
    'EvidenceItem',
    'ValidationResult',
    'TestResult',
    
    # Chain of Custody (M69-70)
    'EvidenceProvenanceModule',
    'ChainOfCustodyModule',
    
    # AI Model Forensics (M71-72)
    'ModelForensicsModule',
    'AdversarialDetectionModule',
    
    # Legal Compliance (M73)
    'EvidentiaryComplianceModule',
    
    # Knowledge Graph (M74-75)
    'ForensicGraphModule',
    'TemporalForensicReasoningModule',
    
    # Media Forensics (M76-77)
    'MediaForensicsModule',
    'SensorSignatureModule',
    
    # OSINT Fusion (M78)
    'OSINTForensicFusionModule',
    
    # Reporting (M79)
    'ForensicReportGeneratorModule',
    
    # Integrity Testing (M80)
    'EvidenceTamperSimulationModule',
    
    # Archival (M81)
    'ForensicArchivalModule',
    
    # Security (M82)
    'ZeroTrustForensicAccessModule',
    
    # Orchestration (M83-85)
    'ForensicWorkflowOrchestratorModule',
    'ForensicIntelligenceSynthesisModule',
    'ForensicSimulationEnvironmentModule',
    
    # Agent System (M86) - NEW
    'ForensicAgentSystemModule',
    'ForensicAgent',
    'ForensicMultiAgentOrchestrator',
    'ForensicAgentRole',
    'InvestigationPhase',
    'AgentCommunicationType',
    'ForensicQuery',
    'ForensicFinding',
    'InvestigationHypothesis',
    'AgentMessage',
    
    # Agent Enhancements (M86 Extended) - NEW
    'ReActForensicAgentMixin',
    'PlanningForensicAgentMixin',
    'ForensicTool',
    'ToolExecution',
    'ToolCategory',
    'ReActStep',
    'ReasoningType',
    'InvestigationPlan',
    'EnhancedAgentMemory'
]

__version__ = '1.0.0'
__author__ = 'Veritaxis Development Team'
__date__ = '2025-11-01'
