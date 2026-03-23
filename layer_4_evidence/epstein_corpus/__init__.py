"""
Layer 4 Evidence — Epstein Corpus Forensic Toolkit

Portable forensic intelligence wrappers lifted from the Epstein research corpus tools.
All pattern matching and scoring logic works on plain text without external databases.

Classes:
    DocumentClassifier      — classify text by document type (flight log, legal, financial, etc.)
    CongressionalScorer     — score text by crime-severity keyword density
    EpsteinKnowledgeGraph   — in-memory entity-relationship graph
    EpsteinEntityRegistry   — pseudonymous entity ID assignment (path-configurable SQLite)
"""
from .classifier import DocumentClassifier, DocumentType, ClassificationResult
from .scorer import CongressionalScorer, ScoreResult
from .graph import EpsteinKnowledgeGraph, EntityNode, RelationshipEdge
from .registry import EpsteinEntityRegistry, EpsteinEntityType, EpsteinEntityRecord

__all__ = [
    "DocumentClassifier",
    "DocumentType",
    "ClassificationResult",
    "CongressionalScorer",
    "ScoreResult",
    "EpsteinKnowledgeGraph",
    "EntityNode",
    "RelationshipEdge",
    "EpsteinEntityRegistry",
    "EpsteinEntityType",
    "EpsteinEntityRecord",
]
