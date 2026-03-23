"""
Homicide Investigation Module System
=====================================

Comprehensive homicide investigation framework based on law enforcement
best practices and "Homicide Investigation: A Practical Handbook" by Burt Rapp.

Modules (4):
1. investigation_core - Case management, victim/suspect tracking, time of death
2. evidence_analysis - Physical evidence, DNA, ballistics, blood spatter
3. witness_interrogation - Witnesses, statements, suspect interrogation
4. autopsy_analysis - Autopsy reports, injury analysis, forensic pathology

Author: Veritaxis Framework
Date: November 2, 2025
"""

# Core investigation
from .investigation_core import (
    HomicideInvestigation,
    Victim,
    Suspect,
    CrimeScene,
    TimeOfDeathEstimator,
    HomicideClassification,
    MannerOfDeath,
    CauseOfDeath,
    InvestigationStatus,
    MurderType,
    create_homicide_investigation
)

# Evidence analysis
from .evidence_analysis import (
    EvidenceManager,
    PhysicalEvidence,
    DNAEvidence,
    BallisticEvidence,
    BloodSpatterEvidence,
    FingerprintAnalyzer,
    EvidenceType,
    AnalysisStatus,
    DNAAnalysisType,
    BloodPatternType
)

# Witness and interrogation
from .witness_interrogation import (
    WitnessManager,
    InterrogationManager,
    StatementAnalyzer,
    Witness,
    WitnessStatement,
    SuspectInterview,
    WitnessType,
    StatementReliability,
    InterrogationTechnique
)

# Autopsy and pathology
from .autopsy_analysis import (
    AutopsyAnalyzer,
    AutopsyReport,
    Injury,
    InjuryType
)

__all__ = [
    # Core
    "HomicideInvestigation",
    "Victim",
    "Suspect",
    "CrimeScene",
    "TimeOfDeathEstimator",
    "HomicideClassification",
    "MannerOfDeath",
    "CauseOfDeath",
    "InvestigationStatus",
    "MurderType",
    "create_homicide_investigation",
    
    # Evidence
    "EvidenceManager",
    "PhysicalEvidence",
    "DNAEvidence",
    "BallisticEvidence",
    "BloodSpatterEvidence",
    "FingerprintAnalyzer",
    "EvidenceType",
    "AnalysisStatus",
    "DNAAnalysisType",
    "BloodPatternType",
    
    # Witnesses/Interrogation
    "WitnessManager",
    "InterrogationManager",
    "StatementAnalyzer",
    "Witness",
    "WitnessStatement",
    "SuspectInterview",
    "WitnessType",
    "StatementReliability",
    "InterrogationTechnique",
    
    # Autopsy
    "AutopsyAnalyzer",
    "AutopsyReport",
    "Injury",
    "InjuryType",
]
