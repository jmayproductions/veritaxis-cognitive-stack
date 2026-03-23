"""
ONIS (OSINT Network Intelligence System) v1.0
==============================================

Evidence-based network intelligence extraction for high-profile elite networks.

7-PHASE EXTRACTION PIPELINE:
1. Entity & Network Extraction — Load and classify all entities
2. Systems & Structures — Identify operational systems
3. Language & Vernacular — Extract communication patterns
4. Behavioral Patterns — Identify recurring behaviors
5. Financial Flow Analysis — Map money movement
6. Tactics & Mechanisms — Extract repeatable tactics
7. System Synthesis — Architectural overview

USAGE:
    from layer_2_intelligence.onis import ONISEngine, ONISOrchestrator
    
    # Option 1: Direct engine use
    engine = ONISEngine()
    result = engine.run_full_analysis(Path("./Epstein-research-data-main"))
    
    # Option 2: Orchestrator with agent reports
    orch = ONISOrchestrator()
    result = orch.run_full_analysis(Path("./Epstein-research-data-main"))
    reports = orch.generate_all_reports(result)
    print(reports["executive_summary"])

PRINCIPLES:
• Zero speculation
• Pattern-first, proof-weighted analysis
• Evidence confidence levels (LOW/MEDIUM/HIGH)
• No emotional framing
• No conspiracy assumptions
• Separate observed data from inferred patterns
"""

__version__ = "1.0.0"

# Core models
from .models import (
    Entity, EntityType, EntityCategory,
    Relationship, RelationshipType,
    Communication, CommunicationType,
    BehavioralPattern, PatternType,
    FinancialFlow,
    TacticMechanism, TacticType,
    SystemStructure, SystemType,
    LanguagePattern,
    AnalysisResult,
    ConfidenceLevel
)

# Extraction engine
from .engine import ONISEngine

# Agent swarm
from .agents import (
    EntityExtractionAgent,
    NetworkMappingAgent,
    SystemsAgent,
    LanguageAgent,
    BehaviorAgent,
    FinancialAgent,
    TacticsAgent,
    SynthesisAgent,
    ONISOrchestrator
)

__all__ = [
    # Version
    "__version__",
    
    # Enums
    "EntityType", "EntityCategory",
    "RelationshipType",
    "CommunicationType",
    "PatternType",
    "TacticType",
    "SystemType",
    "ConfidenceLevel",
    
    # Models
    "Entity",
    "Relationship",
    "Communication",
    "BehavioralPattern",
    "FinancialFlow",
    "TacticMechanism",
    "SystemStructure",
    "LanguagePattern",
    "AnalysisResult",
    
    # Engine
    "ONISEngine",
    
    # Agents
    "EntityExtractionAgent",
    "NetworkMappingAgent",
    "SystemsAgent",
    "LanguageAgent",
    "BehaviorAgent",
    "FinancialAgent",
    "TacticsAgent",
    "SynthesisAgent",
    "ONISOrchestrator"
]
