"""
OSINT Collection & Verification
================================

Open-source intelligence gathering, verification, and correlation.
"""

from .core import (
    OSINTModule,
    IntelligenceItem,
    IntelligenceType,
    IntelligenceStatus,
    SourceReliability,
    InformationCredibility,
    CollectionPriority
)

from .collectors import (
    DataCollector,
    CollectionMethod,
    CollectionTask,
    CollectionResult,
    WebScraper,
    APICollector,
    SearchCollector,
    SocialMediaCollector
)

from .verification import (
    VerificationEngine,
    VerificationMethod,
    VerificationResult,
    SourceCredibilityScorer,
    CrossReferenceValidator,
    FactChecker,
    ConsistencyAnalyzer
)

from .correlation import (
    CorrelationEngine,
    EntityResolver,
    EntityType,
    Entity,
    Relationship,
    RelationshipType,
    NetworkAnalyzer,
    LinkAnalysis
)

from .source_management import (
    SourceManager,
    Source,
    SourceType,
    SourceMetrics,
    ReliabilityTracker,
    SourceRanker
)

from .enrichment import (
    DataEnricher,
    EnrichmentStrategy,
    EnrichmentResult,
    ContextBuilder,
    MetadataExtractor,
    GeoLocationEnricher
)

__all__ = [
    # Core
    'OSINTModule',
    'IntelligenceItem',
    'IntelligenceType',
    'IntelligenceStatus',
    'SourceReliability',
    'InformationCredibility',
    'CollectionPriority',
    
    # Collectors
    'DataCollector',
    'CollectionMethod',
    'CollectionTask',
    'CollectionResult',
    'WebScraper',
    'APICollector',
    'SearchCollector',
    'SocialMediaCollector',
    
    # Verification
    'VerificationEngine',
    'VerificationMethod',
    'VerificationResult',
    'SourceCredibilityScorer',
    'CrossReferenceValidator',
    'FactChecker',
    'ConsistencyAnalyzer',
    
    # Correlation
    'CorrelationEngine',
    'EntityResolver',
    'EntityType',
    'Entity',
    'Relationship',
    'RelationshipType',
    'NetworkAnalyzer',
    'LinkAnalysis',
    
    # Source Management
    'SourceManager',
    'Source',
    'SourceType',
    'SourceMetrics',
    'ReliabilityTracker',
    'SourceRanker',
    
    # Enrichment
    'DataEnricher',
    'EnrichmentStrategy',
    'EnrichmentResult',
    'ContextBuilder',
    'MetadataExtractor',
    'GeoLocationEnricher'
]
