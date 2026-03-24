"""
GEOPOL Interactive Demo
======================

Demonstrates the capabilities of the GEOPOL system.
"""

from pathlib import Path
from datetime import datetime

from GEOPOL import (
    GeopoliticalEngine,
    AnalysisPipeline,
    EntityFingerprint,
    EntityType,
    GeopoliticalEntity
)
from GEOPOL.core.entity_fingerprint import FingerprintRegistry


def print_banner():
    """Print demo banner"""
    banner = """
    ╔══════════════════════════════════════════════════════╗
    ║                                                      ║
    ║        GEOPOL - Geopolitical Analysis System        ║
    ║                                                      ║
    ║            Interactive Demonstration                 ║
    ║                                                      ║
    ║              Framework: Veritaxis 1.0                ║
    ║                                                      ║
    ╚══════════════════════════════════════════════════════╝
    """
    print(banner)


def demo_entity_creation():
    """Demonstrate entity creation"""
    print("\n" + "="*56)
    print("DEMO 1: Entity Creation")
    print("="*56 + "\n")
    
    # Create a sample entity
    entity = GeopoliticalEntity(
        name="Israel",
        entity_type=EntityType.COUNTRY,
        official_name="State of Israel",
        aliases=["إسرائيل", "以色列"],
        iso_codes={"ISO-3166-1-alpha-2": "IL", "ISO-3166-1-alpha-3": "ISR"},
        region="Middle East",
        subregion="Western Asia",
        capital="Jerusalem",
        coordinates=(31.7683, 35.2137),
        population=9500000,
        gdp=522000000000,  # USD
        area_km2=22072,
        government_type="Parliamentary Democracy",
        head_of_state="Isaac Herzog",
        head_of_government="Benjamin Netanyahu",
        political_stability_index=65.0,
        gdp_per_capita=55000,
        gdp_growth_rate=3.5,
        unemployment_rate=3.8,
        inflation_rate=4.2,
        major_industries=["High-tech", "Pharmaceuticals", "Agriculture", "Defense"],
        trade_partners=["United States", "China", "Germany", "United Kingdom"],
        military_expenditure=23000000000,
        military_expenditure_pct_gdp=4.5,
        active_military_personnel=170000,
        nuclear_capability=True,  # Undeclared but widely believed
        un_membership=True,
        major_alliances=["United Nations"],
        official_languages=["Hebrew", "Arabic"],
        major_religions=["Judaism", "Islam", "Christianity"],
        internet_penetration=0.89,
        mobile_penetration=1.22,
        literacy_rate=0.97,
        energy_sources={"Natural Gas": 0.65, "Solar": 0.15, "Coal": 0.15, "Other": 0.05},
        natural_resources=["Natural Gas", "Phosphates", "Potash", "Copper"],
        human_development_index=0.919,
        life_expectancy=83.0,
        crypto_adoption_index=72.5,
        cbdc_status="Research Phase"
    )
    
    print(f"✓ Created entity: {entity.name}")
    print(f"  Type: {entity.entity_type.value}")
    print(f"  Population: {entity.population:,}")
    print(f"  GDP: ${entity.gdp:,.0f} USD")
    print(f"  Government: {entity.government_type}")
    print(f"  Nuclear Capability: {entity.nuclear_capability}")
    
    return entity


def demo_entity_fingerprint(entity):
    """Demonstrate entity fingerprinting"""
    print("\n" + "="*56)
    print("DEMO 2: Entity Fingerprinting")
    print("="*56 + "\n")
    
    # Create fingerprint
    fingerprint = EntityFingerprint.from_entity(entity)
    
    print(f"✓ Generated fingerprint for {entity.name}")
    print(f"  Hash: {fingerprint.fingerprint_hash}")
    print(f"  Algorithm: {fingerprint.signature_algorithm}")
    print(f"  Created: {fingerprint.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Demonstrate registry
    registry = FingerprintRegistry()
    registry.register(fingerprint)
    
    print(f"\n✓ Registered fingerprint in registry")
    
    # Retrieve from registry
    latest = registry.get_latest(entity.name, entity.entity_type)
    print(f"  Retrieved latest fingerprint: {latest.fingerprint_hash[:16]}...")
    
    return fingerprint


def demo_analysis_engine(entity):
    """Demonstrate analysis engine"""
    print("\n" + "="*56)
    print("DEMO 3: Comprehensive Analysis")
    print("="*56 + "\n")
    
    # Initialize engine
    engine = GeopoliticalEngine()
    
    # Run analysis
    print(f"Analyzing {entity.name}...\n")
    
    result = engine.analyze_entity(
        name=entity.name,
        entity_type=entity.entity_type,
        dimensions=None,  # All dimensions
        include_blockchain=True,
        include_social_media=True,
        include_financial=True
    )
    
    # Display summary
    print("\n" + result.get_summary())
    
    # Show top strengths and risks
    print("\n" + "─"*56)
    print("TOP STRENGTHS:")
    print("─"*56)
    for i, (dim, score) in enumerate(result.get_top_strengths(5), 1):
        print(f"{i}. {dim.value}: {score.score:.1f}/100 (confidence: {score.confidence:.0%})")
    
    print("\n" + "─"*56)
    print("TOP RISKS:")
    print("─"*56)
    for i, (dim, score) in enumerate(result.get_top_risks(5), 1):
        print(f"{i}. {dim.value}: {score.score:.1f}/100 (confidence: {score.confidence:.0%})")
    
    return result


def demo_dimension_details(result):
    """Demonstrate dimension details"""
    print("\n" + "="*56)
    print("DEMO 4: Dimension Deep Dive")
    print("="*56 + "\n")
    
    from GEOPOL.models.analysis_result import AnalysisDimension
    
    # Show cultural dimension details
    cultural_dim = AnalysisDimension.CULTURAL_IDENTITY
    if cultural_dim in result.dimensions:
        dim_score = result.dimensions[cultural_dim]
        
        print(f"Dimension: {cultural_dim.value.upper()}")
        print("─"*56)
        print(f"Score: {dim_score.score:.1f}/100")
        print(f"Confidence: {dim_score.confidence:.0%}")
        print(f"\nNarrative:")
        print(dim_score.narrative)
        
        if dim_score.quantifiable_elements:
            print(f"\nQuantifiable Elements:")
            for elem in dim_score.quantifiable_elements:
                value_str = f"{elem.value} {elem.unit}" if elem.unit else str(elem.value)
                print(f"  • {elem.name}: {value_str}")
                print(f"    Confidence: {elem.confidence:.0%} | Source: {elem.source}")


def demo_comparison():
    """Demonstrate entity comparison"""
    print("\n" + "="*56)
    print("DEMO 5: Multi-Entity Comparison")
    print("="*56 + "\n")
    
    engine = GeopoliticalEngine()
    
    # Compare multiple countries
    entities = [
        ("Israel", EntityType.COUNTRY),
        ("Iran", EntityType.COUNTRY),
        ("Saudi Arabia", EntityType.COUNTRY)
    ]
    
    print("Comparing entities:")
    for name, etype in entities:
        print(f"  • {name} ({etype.value})")
    
    print("\nRunning comparative analysis...\n")
    
    results = engine.compare_entities(entities)
    
    print("\nComparative insights:")
    print("─"*56)
    
    # Find highest and lowest overall scores
    sorted_results = sorted(results.items(), key=lambda x: x[1].overall_score, reverse=True)
    
    print(f"\nHighest Score: {sorted_results[0][0]} ({sorted_results[0][1].overall_score:.2f})")
    print(f"Lowest Score: {sorted_results[-1][0]} ({sorted_results[-1][1].overall_score:.2f})")


def demo_pipeline():
    """Demonstrate analysis pipeline"""
    print("\n" + "="*56)
    print("DEMO 6: Analysis Pipeline")
    print("="*56 + "\n")
    
    # Create pipeline
    pipeline = AnalysisPipeline()
    
    print("Adding entities to pipeline...")
    
    # Add multiple entities
    entities = [
        ("United States", EntityType.COUNTRY),
        ("Russia", EntityType.COUNTRY),
        ("China", EntityType.COUNTRY)
    ]
    
    for name, etype in entities:
        print(f"  → {name}")
    
    pipeline.add_entities(entities)
    
    print(f"\n✓ Pipeline complete: {len(pipeline.results)} entities analyzed")
    
    # Show summary report
    print("\n" + pipeline.get_summary_report())


def demo_export(result):
    """Demonstrate result export"""
    print("\n" + "="*56)
    print("DEMO 7: Result Export")
    print("="*56 + "\n")
    
    # Export to JSON
    output_dir = Path("demo_output")
    output_dir.mkdir(exist_ok=True)
    
    json_file = output_dir / f"{result.entity_name}_analysis.json"
    result.save(json_file)
    
    print(f"✓ Exported JSON: {json_file}")
    print(f"  File size: {json_file.stat().st_size:,} bytes")
    
    # Show JSON structure preview
    import json
    with open(json_file) as f:
        data = json.load(f)
    
    print(f"\nJSON structure:")
    print(f"  • Keys: {', '.join(list(data.keys())[:8])}")
    print(f"  • Dimensions: {len(data.get('dimensions', {}))}")
    print(f"  • Timestamp: {data.get('analysis_timestamp')}")


def run_demo(entity_name: str = "Israel"):
    """
    Run complete demo.
    
    Args:
        entity_name: Name of entity to analyze
    """
    print_banner()
    
    print(f"\nDemo will analyze: {entity_name}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nThis demonstration showcases:")
    print("  1. Entity creation")
    print("  2. Entity fingerprinting")
    print("  3. Comprehensive analysis (40+ dimensions)")
    print("  4. Dimension deep dive")
    print("  5. Multi-entity comparison")
    print("  6. Analysis pipeline")
    print("  7. Result export")
    
    input("\nPress Enter to continue...")
    
    # Run demos
    entity = demo_entity_creation()
    fingerprint = demo_entity_fingerprint(entity)
    result = demo_analysis_engine(entity)
    demo_dimension_details(result)
    demo_comparison()
    demo_pipeline()
    demo_export(result)
    
    # Final summary
    print("\n" + "="*56)
    print("DEMO COMPLETE")
    print("="*56)
    print(f"\n✓ All demonstrations completed successfully!")
    print(f"\nNext steps:")
    print("  • Review the generated reports in demo_output/")
    print("  • Customize analyzers for your use case")
    print("  • Add real API keys for data sources")
    print("  • Integrate with your data infrastructure")
    print("\nThank you for exploring GEOPOL!")
    print("\n" + "="*56 + "\n")


if __name__ == "__main__":
    run_demo()
