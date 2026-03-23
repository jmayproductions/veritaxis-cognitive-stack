"""Quick validation of nations_registry integration."""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("Nations Registry Quick Validation")
print("=" * 60)

try:
    from layer_2_intelligence.geo_pol.nations_registry import REGISTRY, list_all, get
    print("✓ Successfully imported nations_registry module\n")
    
    # Count validations
    total_entries = len(REGISTRY)
    unique_nations = len(set(e.name for e in REGISTRY.values() if hasattr(e, 'name')))
    
    print(f"Registry Stats:")
    print(f"  Total entries (with aliases): {total_entries}")
    print(f"  Unique nations: {unique_nations}")
    print(f"  Expected: 111 nations")
    print(f"  Status: {'✓ PASS' if unique_nations == 111 else '✗ FAIL'}\n")
    
    # Sample nations check
    sample_nations = [
        'united states', 'china', 'russia',  # Original
        'bulgaria', 'egypt', 'finland',      # Early additions
        'kenya', 'netherlands', 'azerbaijan'  # Mid-late additions
    ]
    
    print("Sample Nation Verification:")
    for nation in sample_nations:
        entity = get(nation)
        if entity:
            print(f"  ✓ {nation.title()}: {entity.name}")
        else:
            print(f"  ✗ {nation.title()}: NOT FOUND")
    
    # Field completeness check
    print("\nField Completeness Check:")
    required_fields = [
        'name', 'entity_type', 'official_name', 'region', 'subregion',
        'capital', 'population', 'gdp', 'gdp_per_capita', 'gdp_growth_rate',
        'unemployment_rate', 'inflation_rate', 'government_type',
        'political_stability_index', 'head_of_state', 'major_alliances',
        'major_industries', 'trade_partners', 'military_expenditure',
        'military_expenditure_pct_gdp', 'active_military_personnel',
        'nuclear_capability', 'official_languages', 'major_religions',
        'energy_sources', 'natural_resources', 'internet_penetration',
        'literacy_rate', 'human_development_index', 'gini_coefficient',
        'life_expectancy', 'cyber_defense_ranking', 'cyber_attack_frequency',
        'cbdc_status', 'crypto_adoption_index', 'water_stress_level'
    ]
    
    # Check Bulgaria (first new nation)
    bulgaria = get('bulgaria')
    if bulgaria:
        missing = [f for f in required_fields if not hasattr(bulgaria, f)]
        if missing:
            print(f"  ✗ Bulgaria missing fields: {missing}")
        else:
            print(f"  ✓ Bulgaria: All {len(required_fields)} fields present")
    
    # Check Azerbaijan (last new nation)
    azerbaijan = get('azerbaijan')
    if azerbaijan:
        missing = [f for f in required_fields if not hasattr(azerbaijan, f)]
        if missing:
            print(f"  ✗ Azerbaijan missing fields: {missing}")
        else:
            print(f"  ✓ Azerbaijan: All {len(required_fields)} fields present")
    
    print("\n" + "=" * 60)
    print("VALIDATION COMPLETE")
    print("=" * 60)
    
except ImportError as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"✗ Validation error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
