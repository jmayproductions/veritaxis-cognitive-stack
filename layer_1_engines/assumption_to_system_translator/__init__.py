"""
Assumption-to-System Translator (AST) Framework

A structured approach to extracting, managing, and validating assumptions
from product ideas before building. Designed for founders, engineers, and investors.

Main Components:

PROMPT 1 - Assumption Extraction:
- assumption.py: Core assumption data model
- extractor.py: Claude-powered assumption extraction
- ledger.py: Assumption storage and queries
- exporter.py: Multi-format export (JSON, Markdown, CSV)
- cli.py: Command-line interface

PROMPT 2 - Logic Compilation:
- logic.py: System logic data model (Inputs/Conditions/Logic/Outputs/Failures)
- compiler.py: Claude-powered logic compilation from assumptions
- logic_ledger.py: Logic storage and queries
- logic_exporter.py: Export logic in engineer formats (JSON, YAML, pseudocode, tests)
- logic_cli.py: CLI for compilation and deployment

PROMPT 3 - Failure Taxonomy:
- failure.py: Failure taxonomy data model (9 failure classes, detection, response)
- classifier.py: Claude-powered failure classification
- failure_ledger.py: Failure storage, queries, risk assessment
- failure_exporter.py: Export runbooks, telemetry specs, compliance docs
- failure_cli.py: CLI for failure classification and operations

PROMPT 4 - Degradation Design:
- degradation.py: Degradation strategy model (survival postures, recovery criteria)
- degradation_designer.py: Claude-powered degradation strategy design
- degradation_ledger.py: Strategy storage, decision matrix, complexity analysis
- degradation_exporter.py: Feature flags, operational playbooks, ADRs
- degradation_cli.py: CLI for degradation design and management

PROMPT 5 - Telemetry & Early-Warning Design:
- telemetry.py: Telemetry domain model (signals, events, metrics, retention)
- telemetry_designer.py: Claude-powered telemetry design
- telemetry_ledger.py: Telemetry storage, coverage analysis, silent failure detection
- telemetry_exporter.py: Alert rules, dashboards, logging specs, coverage reports
- telemetry_cli.py: CLI for telemetry design and observability

Usage:
    # PROMPT 1: Extract assumptions
    from assumption_to_system_translator import AssumptionExtractor, AssumptionLedger
    extractor = AssumptionExtractor()
    assumptions = extractor.extract("Your messy idea here...")
    
    # PROMPT 2: Compile to executable logic
    from assumption_to_system_translator import LogicCompiler, LogicRepository
    compiler = LogicCompiler()
    logic = compiler.compile(assumptions)
    
    # PROMPT 3: Classify failures
    from assumption_to_system_translator import FailureClassifier, FailureLedger
    classifier = FailureClassifier()
    failures = classifier.classify(logic)
    
    # PROMPT 4: Design degradation strategies
    from assumption_to_system_translator import DegradationDesigner, DegradationLedger
    designer = DegradationDesigner()
    strategies = designer.design(failures)
    
    # PROMPT 5: Design telemetry & observability
    from assumption_to_system_translator import TelemetryDesigner, TelemetryLedger
    telemetry_designer = TelemetryDesigner()
    domains = telemetry_designer.design(logic, failures, strategies)
"""

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

from assumption import Assumption, AssumptionType, Clarity, Severity
from extractor import AssumptionExtractor
from ledger import AssumptionLedger
from exporter import AssumptionExporter, ReportGenerator
from logic import SystemLogic
from compiler import LogicCompiler
from logic_ledger import LogicLedger as LogicRepository
from logic_exporter import LogicExporter, TestGenerator, ArchitectureDocument
from failure import FailureTaxonomy
from classifier import FailureClassifier
from failure_ledger import FailureLedger
from failure_exporter import (
    FailureExporter,
    IncidentResponseGenerator,
    TelemetrySpecGenerator,
    ComplianceDocGenerator
)
from degradation import DegradationStrategy, SystemMode, DegradedMode, ExitCriteria, FallbackPriority
from degradation_designer import DegradationDesigner
from degradation_ledger import DegradationLedger
from degradation_exporter import (
    DegradationExporter,
    OperationalPlaybook,
    ArchitectureDecisions
)
from telemetry import TelemetryDomain, Signal, LogEvent, Metric, ConfidenceIndicator, RetentionRequirement, AuditImportance, AggregationMethod
from telemetry_designer import TelemetryDesigner
from telemetry_ledger import TelemetryLedger
from telemetry_exporter import (
    TelemetryExporter,
    AlertRulesGenerator,
    DashboardGenerator,
    CoverageReport,
    LoggingSpecification
)
from contract import SystemContract, ContractMetadata, ContractAssumption, ContractInput, ContractLogicBlock, ContractFailurePolicy, ContractDegradedMode, ContractTelemetrySignal, ContractTelemetryEvent, ContractTelemetryMetric
from contract_compiler import ContractCompiler
from contract_ledger import ContractLedger
from contract_exporter import ContractExporter, JSONSchemaGenerator, PackageSpecGenerator
# workflow.py uses relative imports internally — skip at package level
try:
    from workflow import WorkflowOrchestrator, WorkflowMode, WorkflowStage, WorkflowState
    from workflow_cli import WorkflowCLI
except ImportError:
    WorkflowOrchestrator = WorkflowMode = WorkflowStage = WorkflowState = WorkflowCLI = None
try:
    from logging_config import setup_logging, get_logger
    from config import ConfigManager, ASTConfig
except ImportError:
    setup_logging = get_logger = ConfigManager = ASTConfig = None

__version__ = "7.0.0"
__author__ = "Stack Template"

__all__ = [
    # PROMPT 1: Assumptions
    "Assumption",
    "AssumptionType",
    "Clarity",
    "Severity",
    "AssumptionExtractor",
    "AssumptionLedger",
    "AssumptionExporter",
    "ReportGenerator",
    # PROMPT 2: Logic
    "SystemLogic",
    "LogicCompiler",
    "LogicRepository",
    "LogicExporter",
    "TestGenerator",
    "ArchitectureDocument",
    # PROMPT 3: Failures
    "FailureTaxonomy",
    "FailureClassifier",
    "FailureLedger",
    "FailureExporter",
    "IncidentResponseGenerator",
    "TelemetrySpecGenerator",
    "ComplianceDocGenerator",
    # PROMPT 4: Degradation
    "DegradationStrategy",
    "SystemMode",
    "DegradedMode",
    "ExitCriteria",
    "FallbackPriority",
    "DegradationDesigner",
    "DegradationLedger",
    "DegradationExporter",
    "OperationalPlaybook",
    "ArchitectureDecisions",
    # PROMPT 5: Telemetry
    "TelemetryDomain",
    "Signal",
    "LogEvent",
    "Metric",
    "ConfidenceIndicator",
    "RetentionRequirement",
    "AuditImportance",
    "AggregationMethod",
    "TelemetryDesigner",
    "TelemetryLedger",
    "TelemetryExporter",
    "AlertRulesGenerator",
    "DashboardGenerator",
    "CoverageReport",
    "LoggingSpecification",
    # PROMPT 6: System Contract
    "SystemContract",
    "ContractMetadata",
    "ContractAssumption",
    "ContractInput",
    "ContractLogicBlock",
    "ContractFailurePolicy",
    "ContractDegradedMode",
    "ContractTelemetrySignal",
    "ContractTelemetryEvent",
    "ContractTelemetryMetric",
    "ContractCompiler",
    "ContractLedger",
    "ContractExporter",
    "JSONSchemaGenerator",
    "PackageSpecGenerator",
    
    # PROMPT 7: Workflow Orchestration
    "WorkflowOrchestrator",
    "WorkflowMode",
    "WorkflowStage",
    "WorkflowState",
    "WorkflowCLI",
    
    # Infrastructure & Configuration
    "setup_logging",
    "get_logger",
    "ConfigManager",
    "ASTConfig",
]
