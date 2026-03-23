"""
Forensic Accounting and Financial Investigation Module
=======================================================

A comprehensive system for financial investigation, fraud detection,
and forensic accounting based on industry standards and best practices.

Modules:
--------
1. investigation_framework - Core case management and workflow
2. fraud_detection - Red flags, anomaly detection, Benford's Law
3. data_analysis - IDEA/ACL-style forensic data analytics
4. money_laundering - AML patterns and structuring detection
5. asset_tracing - Follow the money and beneficial ownership
6. evidence_management - Chain of custody and documentation
7. financial_reporting - Earnings quality and manipulation detection
8. litigation_support - Expert reports and damage calculations

Author: Veritaxis Framework
Date: November 2, 2025
Version: 1.0.0
"""

from .investigation_framework import (
    Investigation,
    InvestigationType,
    InvestigationStatus,
    CaseManager,
    InvestigationWorkflow,
    Hypothesis,
    Finding,
    create_fraud_investigation,
    create_aml_investigation
)

from .fraud_detection import (
    FraudDetector,
    FraudIndicator,
    FraudScheme,
    BenfordsLawAnalyzer,
    RedFlagAnalyzer,
    DuplicateDetector,
    RatioAnalyzer,
    AnomalyDetector
)

from .data_analysis import (
    ForensicDataAnalyzer,
    JournalEntryTester,
    GapAnalyzer,
    DataExtractor,
    ReconciliationEngine,
    SampleSelector,
    StratificationAnalyzer
)

from .money_laundering import (
    AMLDetector,
    StructuringDetector,
    OffshorePatternAnalyzer,
    TransactionMonitor,
    SuspiciousActivityReporter,
    RiskScorer,
    TypologyMatcher
)

from .asset_tracing import (
    AssetTracer,
    EntityResolver,
    BeneficialOwnershipAnalyzer,
    FlowAnalyzer,
    RecoveryCalculator,
    AssetRegistry
)

from .evidence_management import (
    EvidenceManager,
    ChainOfCustody,
    InterviewTracker,
    DocumentAnalyzer,
    WitnessManager,
    ExhibitBuilder
)

from .financial_reporting import (
    EarningsQualityAnalyzer,
    RevenueRecognitionTester,
    AccrualAnalyzer,
    DisclosureReviewer,
    RestatementDetector,
    ManipulationDetector
)

from .litigation_support import (
    DamageCalculator,
    ExpertReportGenerator,
    DiscoveryManager,
    DepositionPrep,
    ExhibitManager,
    TestimonyBuilder
)

__all__ = [
    # Investigation Framework
    'Investigation',
    'InvestigationType',
    'InvestigationStatus',
    'CaseManager',
    'InvestigationWorkflow',
    'Hypothesis',
    'Finding',
    'create_fraud_investigation',
    'create_aml_investigation',
    
    # Fraud Detection
    'FraudDetector',
    'FraudIndicator',
    'FraudScheme',
    'BenfordsLawAnalyzer',
    'RedFlagAnalyzer',
    'DuplicateDetector',
    'RatioAnalyzer',
    'AnomalyDetector',
    
    # Data Analysis
    'ForensicDataAnalyzer',
    'JournalEntryTester',
    'GapAnalyzer',
    'DataExtractor',
    'ReconciliationEngine',
    'SampleSelector',
    'StratificationAnalyzer',
    
    # Money Laundering
    'AMLDetector',
    'StructuringDetector',
    'OffshorePatternAnalyzer',
    'TransactionMonitor',
    'SuspiciousActivityReporter',
    'RiskScorer',
    'TypologyMatcher',
    
    # Asset Tracing
    'AssetTracer',
    'EntityResolver',
    'BeneficialOwnershipAnalyzer',
    'FlowAnalyzer',
    'RecoveryCalculator',
    'AssetRegistry',
    
    # Evidence Management
    'EvidenceManager',
    'ChainOfCustody',
    'InterviewTracker',
    'DocumentAnalyzer',
    'WitnessManager',
    'ExhibitBuilder',
    
    # Financial Reporting
    'EarningsQualityAnalyzer',
    'RevenueRecognitionTester',
    'AccrualAnalyzer',
    'DisclosureReviewer',
    'RestatementDetector',
    'ManipulationDetector',
    
    # Litigation Support
    'DamageCalculator',
    'ExpertReportGenerator',
    'DiscoveryManager',
    'DepositionPrep',
    'ExhibitManager',
    'TestimonyBuilder',
]

__version__ = '1.0.0'
