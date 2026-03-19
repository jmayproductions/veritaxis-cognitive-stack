"""
GEOPOL Usage Examples
====================

Quick reference examples for common use cases.
"""

from pathlib import Path
from GEOPOL import GeopoliticalEngine, AnalysisPipeline, EntityType, GeopoliticalEntity


# ============================================================================
# EXAMPLE 1: Basic Entity Analysis
# ============================================================================

def example_basic_analysis():
    """Simple entity analysis"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="Japan",
        entity_type=EntityType.COUNTRY
    )
    
    print(result.get_summary())
    return result


# ============================================================================
# EXAMPLE 2: Selective Dimension Analysis
# ============================================================================

def example_selective_dimensions():
    """Analyze specific dimensions only"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="Germany",
        entity_type=EntityType.COUNTRY,
        dimensions=[
            "political_system",
            "economic_strategy",
            "security_military"
        ]
    )
    
    print(f"Analyzed {len(result.dimensions)} dimensions")
    return result


# ============================================================================
# EXAMPLE 3: Advanced Analysis with Blockchain
# ============================================================================

def example_blockchain_analysis():
    """Include blockchain and Web3 analysis"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="Singapore",
        entity_type=EntityType.COUNTRY,
        include_blockchain=True,
        include_financial=True
    )
    
    # Access blockchain-specific metrics
    from GEOPOL.models.analysis_result import AnalysisDimension
    
    if AnalysisDimension.BLOCKCHAIN_ANALYTICS in result.dimensions:
        blockchain_score = result.dimensions[AnalysisDimension.BLOCKCHAIN_ANALYTICS]
        print(f"Blockchain Score: {blockchain_score.score}/100")
        
        for elem in blockchain_score.quantifiable_elements:
            print(f"  {elem.name}: {elem.value}")
    
    return result


# ============================================================================
# EXAMPLE 4: Social Media Analysis
# ============================================================================

def example_social_media_analysis():
    """Comprehensive social media analysis"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="Turkey",
        entity_type=EntityType.COUNTRY,
        include_social_media=True,
        dimensions=[
            "social_media_comprehensive",
            "social_media_bot_detection",
            "social_media_claim_verification"
        ]
    )
    
    print("Social Media Analysis Complete")
    return result


# ============================================================================
# EXAMPLE 5: Multi-Entity Comparison
# ============================================================================

def example_entity_comparison():
    """Compare multiple entities"""
    engine = GeopoliticalEngine()
    
    entities = [
        ("United Kingdom", EntityType.COUNTRY),
        ("France", EntityType.COUNTRY),
        ("Italy", EntityType.COUNTRY)
    ]
    
    results = engine.compare_entities(entities)
    
    # Analyze comparison
    for name, result in results.items():
        print(f"{name}: {result.overall_score:.2f} (Risk: {result.risk_level})")
    
    return results


# ============================================================================
# EXAMPLE 6: Batch Processing Pipeline
# ============================================================================

def example_batch_pipeline():
    """Process multiple entities in pipeline"""
    pipeline = AnalysisPipeline()
    
    # Add entities
    countries = [
        ("Australia", EntityType.COUNTRY),
        ("Canada", EntityType.COUNTRY),
        ("New Zealand", EntityType.COUNTRY)
    ]
    
    pipeline.add_entities(countries)
    
    # Export all results
    output_dir = Path("batch_results")
    pipeline.export_results(output_dir)
    
    # Print summary
    print(pipeline.get_summary_report())
    
    return pipeline


# ============================================================================
# EXAMPLE 7: Custom Entity Creation
# ============================================================================

def example_custom_entity():
    """Create and analyze custom entity"""
    
    # Create detailed entity
    entity = GeopoliticalEntity(
        name="Switzerland",
        entity_type=EntityType.COUNTRY,
        official_name="Swiss Confederation",
        iso_codes={"ISO-3166-1-alpha-2": "CH"},
        capital="Bern",
        population=8700000,
        gdp=800000000000,
        government_type="Federal Republic",
        political_stability_index=85.0,
        gdp_per_capita=92000,
        nuclear_capability=False,
        major_industries=["Banking", "Pharmaceuticals", "Watches", "Tourism"],
        official_languages=["German", "French", "Italian", "Romansh"],
        internet_penetration=0.95,
        human_development_index=0.955
    )
    
    # Analyze
    engine = GeopoliticalEngine()
    result = engine.analyze_entity(
        name=entity.name,
        entity_type=entity.entity_type
    )
    
    return entity, result


# ============================================================================
# EXAMPLE 8: Entity Fingerprinting
# ============================================================================

def example_fingerprinting():
    """Create and compare entity fingerprints"""
    from GEOPOL.core.entity_fingerprint import EntityFingerprint, FingerprintRegistry
    
    entity1 = GeopoliticalEntity(
        name="Norway",
        entity_type=EntityType.COUNTRY,
        population=5400000,
        gdp=500000000000,
        capital="Oslo"
    )
    
    entity2 = GeopoliticalEntity(
        name="Norway",
        entity_type=EntityType.COUNTRY,
        population=5450000,  # Slight change
        gdp=510000000000,
        capital="Oslo"
    )
    
    fp1 = EntityFingerprint.from_entity(entity1)
    fp2 = EntityFingerprint.from_entity(entity2)
    
    # Calculate similarity
    similarity = fp1.similarity_score(fp2)
    print(f"Similarity: {similarity:.2%}")
    
    # Register in registry
    registry = FingerprintRegistry()
    registry.register(fp1)
    registry.register(fp2)
    
    # Detect changes
    changes = registry.detect_changes("Norway", EntityType.COUNTRY)
    for change in changes:
        print(f"  • {change}")
    
    return registry


# ============================================================================
# EXAMPLE 9: Risk Assessment Focus
# ============================================================================

def example_risk_assessment():
    """Focus on risk assessment"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="Venezuela",
        entity_type=EntityType.COUNTRY,
        include_financial=True,
        include_social_media=True
    )
    
    # Get risk profile
    print(f"Overall Risk Level: {result.risk_level}")
    print(f"Overall Score: {result.overall_score:.2f}/100")
    
    # Show top risks
    print("\nTop Risk Areas:")
    for dim, score in result.get_top_risks(5):
        print(f"  • {dim.value}: {score.score:.1f}/100")
    
    return result


# ============================================================================
# EXAMPLE 10: High-Confidence Results Only
# ============================================================================

def example_high_confidence_filtering():
    """Filter for high-confidence results"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="South Korea",
        entity_type=EntityType.COUNTRY
    )
    
    # Filter by confidence
    high_confidence = result.filter_by_confidence(min_confidence=0.80)
    
    print(f"High-confidence dimensions: {len(high_confidence)}")
    for dim, score in high_confidence.items():
        print(f"  • {dim.value}: {score.score:.1f} (confidence: {score.confidence:.0%})")
    
    return result


# ============================================================================
# EXAMPLE 11: Export to Different Formats
# ============================================================================

def example_export_formats():
    """Export analysis results in multiple formats"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="Brazil",
        entity_type=EntityType.COUNTRY
    )
    
    # Export JSON
    result.save(Path("brazil_analysis.json"))
    
    # Get JSON string
    json_data = result.to_json()
    print(f"JSON size: {len(json_data)} characters")
    
    # Get summary text
    summary = result.get_summary()
    with open("brazil_summary.txt", "w") as f:
        f.write(summary)
    
    return result


# ============================================================================
# EXAMPLE 12: Corporate Entity Analysis
# ============================================================================

def example_corporate_entity():
    """Analyze a corporation"""
    engine = GeopoliticalEngine()
    
    result = engine.analyze_entity(
        name="Tech Giant Inc.",
        entity_type=EntityType.CORPORATION,
        dimensions=[
            "financial_trails",
            "lobbying_pacs",
            "social_media_comprehensive"
        ]
    )
    
    return result


# ============================================================================
# Run All Examples
# ============================================================================

def run_all_examples():
    """Run all examples"""
    print("GEOPOL Usage Examples")
    print("=" * 56)
    
    examples = [
        ("Basic Analysis", example_basic_analysis),
        ("Selective Dimensions", example_selective_dimensions),
        ("Blockchain Analysis", example_blockchain_analysis),
        ("Social Media Analysis", example_social_media_analysis),
        ("Entity Comparison", example_entity_comparison),
        ("Batch Pipeline", example_batch_pipeline),
        ("Custom Entity", example_custom_entity),
        ("Fingerprinting", example_fingerprinting),
        ("Risk Assessment", example_risk_assessment),
        ("High-Confidence Filtering", example_high_confidence_filtering),
        ("Export Formats", example_export_formats),
        ("Corporate Entity", example_corporate_entity),
    ]
    
    for i, (name, func) in enumerate(examples, 1):
        print(f"\n{i}. {name}")
        print("-" * 56)
        try:
            func()
            print("✓ Complete")
        except Exception as e:
            print(f"✗ Error: {e}")


if __name__ == "__main__":
    # Run specific example
    result = example_basic_analysis()
    print(result.get_summary())
