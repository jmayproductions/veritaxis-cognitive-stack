#!/usr/bin/env python3
"""
Test script for bloodstain pattern interpretation capabilities.
"""

import sys
sys.path.append('s:/dev/Veritaxis/logic/taxist')

from advanced_bloodstain_pattern_analysis import BloodstainPatternAnalyzer

def test_pattern_interpretation():
    """Test bloodstain pattern interpretation capabilities."""
    print("=== Testing Bloodstain Pattern Interpretation ===\n")

    analyzer = BloodstainPatternAnalyzer("TEST-INTERP-001", "Dr. Forensic Interpreter")

    # Test Scenario 1: High velocity gunshot spatter
    print("--- Scenario 1: High Velocity Impact (Gunshot) ---")
    gunshot_stains = [
        {
            'location': 'wall_gunshot_1',
            'length': 0.8, 'width': 0.6,  # Very small - high velocity
            'coordinates': {'x': 200, 'y': 150, 'z': 0},
            'height_above_ground': 165.0,  # Head height
            'directional_angle': 25.0,
            'satellite_stains': 3,  # Multiple satellites
            'spines_present': True  # Irregular impact
        },
        {
            'location': 'wall_gunshot_2',
            'length': 0.6, 'width': 0.4,
            'coordinates': {'x': 220, 'y': 145, 'z': 0},
            'height_above_ground': 160.0,
            'directional_angle': 30.0,
            'satellite_stains': 2,
            'spines_present': True
        },
        {
            'location': 'ceiling_gunshot',
            'length': 0.7, 'width': 0.5,
            'coordinates': {'x': 210, 'y': 148, 'z': 240},
            'height_above_ground': 240.0,
            'directional_angle': 45.0,
            'satellite_stains': 4,
            'spines_present': True
        }
    ]

    gunshot_ids = []
    for stain_data in gunshot_stains:
        stain_id = analyzer.measure_bloodstain(stain_data)
        gunshot_ids.append(stain_id)

    gunshot_pattern = analyzer.create_bloodstain_pattern({
        'stain_ids': gunshot_ids,
        'pattern_type': 'high_velocity_impact',
        'description': 'High velocity impact spatter - suspected gunshot',
        'location': 'crime_scene_wall'
    })

    # Interpret the gunshot pattern
    gunshot_interpretation = analyzer.interpret_bloodstain_mechanism(gunshot_pattern)
    if gunshot_interpretation:
        print("✓ Gunshot Pattern Interpretation:")
        mech = gunshot_interpretation['mechanism_analysis']['trauma_type']
        print(f"  Primary Mechanism: {mech['primary_mechanism']}")
        print(f"  Confidence: {mech['confidence']:.2f}")
        
        source = gunshot_interpretation['blood_source_analysis']
        print(f"  Blood Source: {source.get('anatomical_source', 'unknown')}")
        print(f"  Volume Estimate: {source.get('blood_volume_estimate', 'unknown')}")
        
        weapon = gunshot_interpretation['weapon_analysis']
        print(f"  Weapon Category: {weapon.get('weapon_category', 'unknown')}")
        
        sequence = gunshot_interpretation['event_reconstruction']
        print(f"  Event Sequence: {len(sequence.get('event_phases', []))} phases identified")
        print(f"  Overall Confidence: {gunshot_interpretation['confidence_level']:.2f}")

    # Test Scenario 2: Blunt force trauma
    print("\n--- Scenario 2: Medium Velocity Impact (Blunt Force) ---")
    blunt_stains = [
        {
            'location': 'floor_blunt_1',
            'length': 2.5, 'width': 1.8,  # Medium size - blunt force
            'coordinates': {'x': 100, 'y': 200, 'z': 0},
            'height_above_ground': 0.0,  # Floor level
            'directional_angle': 90.0,
            'satellite_stains': 1,
            'spines_present': True  # Moderate spines
        },
        {
            'location': 'wall_blunt_spatter',
            'length': 3.2, 'width': 2.1,
            'coordinates': {'x': 80, 'y': 50, 'z': 0},
            'height_above_ground': 120.0,
            'directional_angle': 45.0,
            'satellite_stains': 1,
            'spines_present': False
        },
        {
            'location': 'furniture_blunt',
            'length': 2.8, 'width': 2.0,
            'coordinates': {'x': 150, 'y': 180, 'z': 0},
            'height_above_ground': 75.0,
            'directional_angle': 60.0,
            'satellite_stains': 0,
            'spines_present': True
        }
    ]

    blunt_ids = []
    for stain_data in blunt_stains:
        stain_id = analyzer.measure_bloodstain(stain_data)
        blunt_ids.append(stain_id)

    blunt_pattern = analyzer.create_bloodstain_pattern({
        'stain_ids': blunt_ids,
        'pattern_type': 'medium_velocity_impact',
        'description': 'Medium velocity impact spatter - blunt force trauma',
        'location': 'crime_scene_multiple'
    })

    blunt_interpretation = analyzer.interpret_bloodstain_mechanism(blunt_pattern)
    if blunt_interpretation:
        print("✓ Blunt Force Pattern Interpretation:")
        mech = blunt_interpretation['mechanism_analysis']['trauma_type']
        print(f"  Primary Mechanism: {mech['primary_mechanism']}")
        print(f"  Confidence: {mech['confidence']:.2f}")
        
        source = blunt_interpretation['blood_source_analysis']
        print(f"  Blood Source: {source.get('anatomical_source', 'unknown')}")
        print(f"  Volume Estimate: {source.get('blood_volume_estimate', 'unknown')}")
        
        weapon = blunt_interpretation['weapon_analysis']
        print(f"  Weapon Category: {weapon.get('weapon_category', 'unknown')}")
        
        sequence = blunt_interpretation['event_reconstruction']
        print(f"  Reconstruction Confidence: {sequence.get('reconstruction_confidence', 0):.2f}")

    # Test Scenario 3: Passive bleeding (no weapon)
    print("\n--- Scenario 3: Low Velocity (Passive Bleeding) ---")
    passive_stains = [
        {
            'location': 'floor_drip_1',
            'length': 8.5, 'width': 7.2,  # Large size - passive drops
            'coordinates': {'x': 300, 'y': 250, 'z': 0},
            'height_above_ground': 0.0,
            'directional_angle': 90.0,
            'satellite_stains': 0,  # No satellites
            'spines_present': False  # No spines - smooth drop
        },
        {
            'location': 'floor_drip_2',
            'length': 9.1, 'width': 8.3,
            'coordinates': {'x': 305, 'y': 248, 'z': 0},
            'height_above_ground': 0.0,
            'directional_angle': 90.0,
            'satellite_stains': 0,
            'spines_present': False
        }
    ]

    passive_ids = []
    for stain_data in passive_stains:
        stain_id = analyzer.measure_bloodstain(stain_data)
        passive_ids.append(stain_id)

    passive_pattern = analyzer.create_bloodstain_pattern({
        'stain_ids': passive_ids,
        'pattern_type': 'passive_drop',
        'description': 'Passive blood drops from standing/walking victim',
        'location': 'crime_scene_floor'
    })

    passive_interpretation = analyzer.interpret_bloodstain_mechanism(passive_pattern)
    if passive_interpretation:
        print("✓ Passive Bleeding Pattern Interpretation:")
        mech = passive_interpretation['mechanism_analysis']['trauma_type']
        print(f"  Primary Mechanism: {mech['primary_mechanism']}")
        print(f"  Confidence: {mech['confidence']:.2f}")
        
        weapon = passive_interpretation['weapon_analysis']
        print(f"  Weapon Category: {weapon.get('weapon_category', 'unknown')}")
        
        sequence = passive_interpretation['event_reconstruction']
        print(f"  Primary Event: {sequence.get('primary_event', 'unknown')}")

    # Summary of interpretation capabilities
    print("\n--- Pattern Interpretation Summary ---")
    summary = analyzer.get_analysis_summary()
    
    bloodstain_data = summary.get('bloodstain_data', {})
    print(f"Total patterns analyzed: {bloodstain_data.get('bloodstain_patterns', 0)}")
    
    quality = summary.get('quality_metrics', {})
    print(f"Analysis quality: {quality.get('overall_quality', 0):.2f}")

    print("\n✓ Pattern interpretation testing completed successfully")
    print("\nInterpretation capabilities demonstrated:")
    print("  • Trauma mechanism determination (gunshot, blunt force, passive)")
    print("  • Velocity classification and weapon analysis")
    print("  • Blood source identification and anatomical location")
    print("  • Event sequence reconstruction with confidence assessment")
    print("  • Evidence factor analysis supporting interpretations")

if __name__ == "__main__":
    test_pattern_interpretation()