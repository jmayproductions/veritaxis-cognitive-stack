"""
Historical Myth Database (HMD) v1.0
Layer 2 Intelligence — M-304

Cultural drift event database for detecting narrative manipulation patterns.

Usage:
    from layer_2_intelligence.historical_myth_database import (
        HistoricalMythDatabase, create_historical_myth_database,
        CulturalDriftEvent, PatternFeatures, Era
    )
    
    # Create database
    hmd = create_historical_myth_database()
    
    # Add example event
    from layer_2_intelligence.historical_myth_database import create_example_event
    hmd.add_event(create_example_event())
    
    # Query
    ancient_events = hmd.query_by_era(Era.ANCIENT)
    high_myth = hmd.query_by_pattern(mythologization_intensity__gte=0.85)
    
    # Pattern matching
    similar = hmd.find_similar_patterns("EVENT_001", threshold=0.90)
    
    # Bias detection
    bias = hmd.detect_narrative_bias(nation="USA", min_power_alignment=0.75)
"""

__version__ = "1.0.0"
__module__ = "historical_myth_database"
__layer__ = 2

from .historical_myth_engine import (
    # Main database
    HistoricalMythDatabase,
    create_historical_myth_database,
    
    # Data models
    CulturalDriftEvent,
    NormalizedRepresentation,
    PatternFeatures,
    TimeWindow,
    GeographicContext,
    HindsightArtifact,
    
    # Enums
    Era,
    DomainTag,
    TimelineManipulation,
    CulturalChannel,
    
    # Utilities
    create_example_event,
)

__all__ = [
    # Main
    "HistoricalMythDatabase",
    "create_historical_myth_database",
    
    # Models
    "CulturalDriftEvent",
    "NormalizedRepresentation",
    "PatternFeatures",
    "TimeWindow",
    "GeographicContext",
    "HindsightArtifact",
    
    # Enums
    "Era",
    "DomainTag",
    "TimelineManipulation",
    "CulturalChannel",
    
    # Utils
    "create_example_event",
]
