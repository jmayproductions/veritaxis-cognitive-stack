"""
GEOPOL - Geopolitical Entity Analysis System
============================================

A comprehensive framework for analyzing geopolitical entities (countries, FTOs, 
foundations, influencers, corporations) using the Veritaxis methodology.

Key Features:
- 40+ dimensional analysis engines
- Blockchain & Web3 integration
- Financial trail tracking & illicit flow detection
- Comprehensive social media analysis
- Forensic validation & attribution
- Multilingual data processing
- Real-time oracle integration
- Zero-Knowledge Proof validation
- Decentralized AI deployment
- Quantum-resistant cryptography

Architecture:
- core/: Core engine and processing pipelines
- models/: Entity data models and schemas
- analyzers/: 40+ specialized analysis engines
- integrations/: Blockchain, Web3, API connectors
- validators/: Forensic and data validation
- examples/: Usage demonstrations

Author: GEOPOL System
Version: 1.0.0
Based on: Veritaxis Framework
"""

from .core.engine import GeopoliticalEngine, AnalysisPipeline
from .core.entity_fingerprint import EntityFingerprint, EntityType
from .models.entity import Entity, GeopoliticalEntity
from .models.analysis_result import AnalysisResult, DimensionScore
from .gls_engine import GLSEngine, GLSReport, GLSDomainScore, ScenarioPrediction

__version__ = "1.0.0"
__framework__ = "Veritaxis"

__all__ = [
    "GeopoliticalEngine",
    "AnalysisPipeline",
    "EntityFingerprint",
    "EntityType",
    "Entity",
    "GeopoliticalEntity",
    "AnalysisResult",
    "DimensionScore",
    # GLS Engine (Nation Module.md)
    "GLSEngine",
    "GLSReport",
    "GLSDomainScore",
    "ScenarioPrediction",
]
