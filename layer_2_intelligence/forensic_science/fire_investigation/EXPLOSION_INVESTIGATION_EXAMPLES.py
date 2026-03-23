"""
Explosion and Bombing Investigation Examples
==============================================

Practical examples demonstrating explosion scene investigation,
blast analysis, fragmentation patterns, and IED examination.

Based on NIJ Guide for Explosion and Bombing Scene Investigation.
"""

from core.intelligence.fire_investigation import (
    # Explosion investigation
    PostBlastInvestigation,
    ExplosionSceneAnalyzer,
    FragmentationAnalyzer,
    IEDExaminer,
    ExplosionType,
    ExplosiveMaterial,
    BlastEffect,
    IEDComponent,
    
    # Fire investigation (for combined incidents)
    FireInvestigation,
    BurnPatternAnalyzer,
    ArsonIndicatorDetector,
    FireEvidenceManager
)
from datetime import datetime


def example_1_commercial_building_explosion():
    """
    Example 1: Commercial building explosion investigation
    Scenario: Explosion in industrial warehouse
    """
    print("=" * 70)
    print("EXAMPLE 1: Commercial Building Explosion")
    print("=" * 70)
    
    # Initialize investigation
    investigation = PostBlastInvestigation(
        case_number="EXP-2025-1001",
        location="Acme Industrial Warehouse, 1234 Commerce St"
    )
    investigation.explosion_time = datetime(2025, 11, 2, 14, 30)
    
    # Conduct scene assessment
    print("\n[Phase 1: Scene Assessment]")
    assessment = investigation.conduct_scene_assessment(
        blast_seat_location="Northeast storage area, near chemical tanks",
        crater_diameter=3.2  # meters
    )
    
    print(f"Blast seat location: {assessment['blast_seat'].location}")
    print(f"Crater diameter: {assessment['crater_analysis']['diameter_m']} m")
    print(f"Crater depth: {assessment['blast_seat'].crater_depth} m")
    print(f"Estimated TNT equivalent: {assessment['crater_analysis']['estimated_tnt_kg']} kg")
    print(f"Blast radius (5 psi): {assessment['blast_radius_5psi_m']} m")
    print(f"Recommended search area: {assessment['search_area_recommended_m']} m")
    
    # Document blast patterns
    print("\n[Phase 2: Blast Pattern Documentation]")
    investigation.scene_analyzer.add_blast_pattern(
        pattern_type=BlastEffect.PRESSURE_DAMAGE,
        location="West wall",
        distance_from_seat=8.5,
        severity=4
    )
    investigation.scene_analyzer.add_blast_pattern(
        pattern_type=BlastEffect.GLASS_BREAKAGE,
        location="Office windows",
        distance_from_seat=15.0,
        severity=3
    )
    investigation.scene_analyzer.add_blast_pattern(
        pattern_type=BlastEffect.STRUCTURAL_COLLAPSE,
        location="Northeast corner",
        distance_from_seat=2.0,
        severity=5
    )
    
    print(f"Blast patterns documented: {len(investigation.scene_analyzer.blast_patterns)}")
    for pattern in investigation.scene_analyzer.blast_patterns:
        print(f"  - {pattern.pattern_type.value}: {pattern.location} "
              f"({pattern.distance_from_seat}m, severity {pattern.severity}/5)")
    
    # Collect explosive residue samples
    print("\n[Phase 3: Residue Collection]")
    residue1 = investigation.scene_analyzer.collect_residue_sample(
        location="Crater center",
        substrate="concrete floor"
    )
    residue1.explosive_detected = True
    residue1.explosive_type = ExplosiveMaterial.ANFO
    residue1.concentration = "high"
    residue1.lab_method = "GC-MS"
    
    residue2 = investigation.scene_analyzer.collect_residue_sample(
        location="West wall debris",
        substrate="drywall"
    )
    residue2.explosive_detected = True
    residue2.explosive_type = ExplosiveMaterial.ANFO
    residue2.concentration = "trace"
    
    print(f"Residue samples collected: {len(investigation.scene_analyzer.residue_samples)}")
    for residue in investigation.scene_analyzer.residue_samples:
        if residue.explosive_detected:
            print(f"  - {residue.collection_location}: {residue.explosive_type.value} "
                  f"({residue.concentration} concentration)")
    
    # Analyze fragmentation
    print("\n[Phase 4: Fragmentation Analysis]")
    investigation.fragmentation_analyzer.add_fragment(
        "FRAG-001", "steel drum", 2500, 12.0, "west"
    )
    investigation.fragmentation_analyzer.add_fragment(
        "FRAG-002", "metal bracket", 450, 18.5, "northwest"
    )
    investigation.fragmentation_analyzer.add_fragment(
        "FRAG-003", "steel pipe", 1200, 25.0, "north"
    )
    
    frag_pattern = investigation.fragmentation_analyzer.analyze_fragment_pattern()
    print(f"Fragments recovered: {frag_pattern['fragments_found']}")
    print(f"Maximum throw distance: {frag_pattern['max_distance_m']} m")
    print(f"Average throw distance: {frag_pattern['avg_distance_m']:.2f} m")
    print(f"Dispersal pattern: {frag_pattern['dispersal_pattern']}")
    print(f"Materials: {', '.join(frag_pattern['materials'])}")
    
    # Determine explosion type and cause
    print("\n[Phase 5: Cause Determination]")
    cause_analysis = investigation.determine_explosion_cause()
    print(f"Explosion type: {cause_analysis['explosion_type']}")
    print(f"Classification: {cause_analysis['classification']}")
    print(f"IED present: {cause_analysis['ied_present']}")
    
    # Generate summary
    print("\n[Investigation Summary]")
    summary = investigation.generate_investigation_summary()
    print(f"Case number: {summary['case_number']}")
    print(f"Explosion type: {summary['explosion_type']}")
    print(f"Blast seats identified: {summary['blast_seats_identified']}")
    print(f"Blast patterns documented: {summary['blast_patterns_documented']}")
    print(f"Residue samples: {summary['residue_samples_collected']}")
    print(f"Fragments recovered: {summary['fragments_recovered']}")


def example_2_ied_pipe_bomb():
    """
    Example 2: IED (pipe bomb) investigation
    Scenario: Pipe bomb explosion at residence
    """
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: IED (Pipe Bomb) Investigation")
    print("=" * 70)
    
    # Initialize investigation
    investigation = PostBlastInvestigation(
        case_number="EXP-2025-1002",
        location="Residential mailbox, 456 Elm Street"
    )
    investigation.explosion_time = datetime(2025, 11, 2, 8, 15)
    
    # Scene assessment
    print("\n[Phase 1: Scene Assessment]")
    assessment = investigation.conduct_scene_assessment(
        blast_seat_location="Mailbox post base",
        crater_diameter=0.6  # Small crater
    )
    
    print(f"Blast seat: {assessment['blast_seat'].location}")
    print(f"Crater diameter: {assessment['crater_analysis']['diameter_m']} m")
    print(f"Estimated explosive weight: {assessment['crater_analysis']['estimated_tnt_kg']} kg")
    
    # IED analysis
    print("\n[Phase 2: IED Examination]")
    device = investigation.ied_examiner.analyze_device(
        device_type="Pipe bomb",
        components_found=[
            "Steel pipe segments (1.5 inch diameter)",
            "End caps (threaded)",
            "9-volt battery",
            "Wire leads",
            "Black powder residue",
            "Simple switch mechanism",
            "Tape fragments"
        ]
    )
    
    print(f"Device type: {device.device_type}")
    print(f"Power source: {device.power_source}")
    print(f"Initiator: {device.initiator_type}")
    print(f"Explosive: {device.explosive_main_charge}")
    print(f"Container: {device.container_type}")
    print(f"Sophistication: {device.sophistication_level}")
    
    # Fragment analysis - pipe bomb fragments
    print("\n[Phase 3: Fragment Analysis]")
    investigation.fragmentation_analyzer.add_fragment(
        "FRAG-001", "steel pipe", 180, 8.2, "east"
    )
    investigation.fragmentation_analyzer.add_fragment(
        "FRAG-002", "steel pipe", 165, 6.5, "northeast"
    )
    investigation.fragmentation_analyzer.add_fragment(
        "FRAG-003", "end cap", 95, 5.0, "north"
    )
    investigation.fragmentation_analyzer.add_fragment(
        "FRAG-004", "battery casing", 45, 3.2, "west"
    )
    
    frag_pattern = investigation.fragmentation_analyzer.analyze_fragment_pattern()
    print(f"Fragments recovered: {frag_pattern['fragments_found']}")
    print(f"Maximum distance: {frag_pattern['max_distance_m']} m")
    
    # Residue collection
    print("\n[Phase 4: Residue Analysis]")
    residue = investigation.scene_analyzer.collect_residue_sample(
        location="Mailbox debris",
        substrate="steel pipe interior"
    )
    residue.explosive_detected = True
    residue.explosive_type = ExplosiveMaterial.BLACK_POWDER
    residue.concentration = "moderate"
    residue.lab_method = "IMS"
    
    print(f"Explosive detected: {residue.explosive_type.value}")
    print(f"Concentration: {residue.concentration}")
    
    # Device signature analysis
    print("\n[Phase 5: Device Signature]")
    signature = investigation.ied_examiner.identify_device_signature(device)
    print("Device signature characteristics:")
    for key, value in signature['signature'].items():
        print(f"  {key}: {value}")
    
    # Determine cause
    print("\n[Cause Determination]")
    cause_analysis = investigation.determine_explosion_cause()
    print(f"Classification: {cause_analysis['classification']}")
    print(f"Explosion type: {cause_analysis['explosion_type']}")


def example_3_combined_fire_explosion():
    """
    Example 3: Combined fire and explosion investigation
    Scenario: Gas explosion followed by fire
    """
    print("\n\n" + "=" * 70)
    print("EXAMPLE 3: Combined Fire and Explosion Investigation")
    print("=" * 70)
    
    # Initialize both investigations
    explosion_inv = PostBlastInvestigation(
        case_number="FE-2025-1003",
        location="Restaurant kitchen, 789 Main St"
    )
    explosion_inv.explosion_time = datetime(2025, 11, 2, 18, 45)
    
    # Create fire scene and investigation
    from core.intelligence.fire_investigation import FireScene, OccupancyType
    
    fire_scene = FireScene(
        address="789 Main St",
        occupancy_type=OccupancyType.COMMERCIAL,
        description="Restaurant kitchen"
    )
    
    fire_inv = FireInvestigation(
        case_number="FE-2025-1003",
        scene=fire_scene,
        lead_investigator="Investigator Johnson"
    )
    fire_inv.ignition_time = datetime(2025, 11, 2, 18, 45)
    
    # Explosion analysis
    print("\n[Phase 1: Explosion Investigation]")
    assessment = explosion_inv.conduct_scene_assessment(
        blast_seat_location="Kitchen area, near gas range",
        crater_diameter=0.0  # No crater - vapor cloud explosion
    )
    
    explosion_inv.scene_analyzer.add_blast_pattern(
        pattern_type=BlastEffect.PRESSURE_DAMAGE,
        location="Kitchen walls",
        distance_from_seat=0.0,
        severity=3
    )
    
    explosion_inv.scene_analyzer.add_blast_pattern(
        pattern_type=BlastEffect.GLASS_BREAKAGE,
        location="All windows",
        distance_from_seat=5.0,
        severity=4
    )
    
    cause = explosion_inv.determine_explosion_cause()
    print(f"Explosion type: {cause['explosion_type']}")
    print(f"Classification: {cause['classification']}")
    
    # Fire analysis
    print("\n[Phase 2: Fire Investigation]")
    burn_analyzer = BurnPatternAnalyzer()
    
    # Add burn patterns
    burn_analyzer.add_pattern(
        location="Kitchen ceiling",
        pattern_description="Severe charring and heat damage",
        depth_of_char=2.5
    )
    
    burn_analyzer.add_pattern(
        location="Gas range area",
        pattern_description="V-pattern on wall behind range",
        depth_of_char=3.0
    )
    
    analysis = burn_analyzer.analyze_all_patterns()
    print(f"Burn patterns documented: {len(burn_analyzer.patterns)}")
    print(f"Origin confidence: {analysis['origin_confidence']:.2f}")
    
    # Check for arson indicators
    print("\n[Phase 3: Arson Assessment]")
    arson_detector = ArsonIndicatorDetector()
    
    # No accelerants expected in gas explosion
    arson_detector.analyze_pour_patterns([])
    
    arson_score = arson_detector.calculate_arson_probability()
    print(f"Arson probability: {arson_score['probability']:.2f}")
    print(f"Classification: {arson_score['classification']}")
    print(f"Indicators found: {len(arson_detector.indicators)}")
    
    # Combined findings
    print("\n[Combined Findings]")
    print("Sequence of events:")
    print("  1. Natural gas leak from range connection")
    print("  2. Gas accumulation in kitchen (vapor cloud)")
    print("  3. Ignition source (likely pilot light or electrical spark)")
    print("  4. Vapor cloud explosion")
    print("  5. Secondary fire from explosion")
    print("\nConclusion: ACCIDENTAL - Gas explosion followed by fire")


def example_4_blast_radius_calculation():
    """
    Example 4: Blast radius and damage prediction
    Scenario: Calculate expected damage zones for various explosives
    """
    print("\n\n" + "=" * 70)
    print("EXAMPLE 4: Blast Radius Calculations")
    print("=" * 70)
    
    analyzer = ExplosionSceneAnalyzer(case_number="CALC-001")
    
    # Different explosive weights
    explosive_weights = [0.5, 1.0, 5.0, 10.0, 50.0, 100.0]  # kg TNT
    
    print("\nBlast radius predictions (TNT equivalent):")
    print(f"{'Weight (kg)':<12} {'5 psi radius':<15} {'1 psi radius':<15}")
    print("-" * 45)
    
    for weight in explosive_weights:
        radius_5psi = analyzer.calculate_blast_radius(weight, 5.0)
        radius_1psi = analyzer.calculate_blast_radius(weight, 1.0)
        
        print(f"{weight:<12.1f} {radius_5psi:<15.2f} {radius_1psi:<15.2f}")
    
    print("\nDamage zones:")
    print("  5 psi: Structural damage, moderate injuries")
    print("  1 psi: Glass breakage, minor injuries")


def example_5_fragment_velocity_estimation():
    """
    Example 5: Fragment throw distance and velocity estimation
    """
    print("\n\n" + "=" * 70)
    print("EXAMPLE 5: Fragment Velocity Estimation")
    print("=" * 70)
    
    analyzer = FragmentationAnalyzer()
    
    # Fragment data
    fragments = [
        ("Metal pipe", 500, 15.0),
        ("Bolt", 50, 45.0),
        ("Container wall", 1000, 10.0),
        ("Small debris", 25, 60.0)
    ]
    
    print("\nFragment analysis:")
    print(f"{'Fragment':<20} {'Weight (g)':<12} {'Distance (m)':<15} {'Est. Velocity (m/s)':<20}")
    print("-" * 70)
    
    for material, weight, distance in fragments:
        velocity = analyzer.estimate_fragment_velocity(weight, distance)
        print(f"{material:<20} {weight:<12} {distance:<15} {velocity:<20.2f}")
        
        analyzer.add_fragment(
            fragment_id=f"FRAG-{len(analyzer.fragments)+1}",
            material=material,
            weight=weight,
            distance_from_seat=distance
        )
    
    # Overall pattern
    pattern = analyzer.analyze_fragment_pattern()
    print(f"\nFragmentation summary:")
    print(f"  Total fragments: {pattern['fragments_found']}")
    print(f"  Maximum throw: {pattern['max_distance_m']} m")
    print(f"  Average distance: {pattern['avg_distance_m']:.2f} m")
    print(f"  Dispersal pattern: {pattern['dispersal_pattern']}")


if __name__ == "__main__":
    # Run all examples
    example_1_commercial_building_explosion()
    example_2_ied_pipe_bomb()
    example_3_combined_fire_explosion()
    example_4_blast_radius_calculation()
    example_5_fragment_velocity_estimation()
    
    print("\n\n" + "=" * 70)
    print("All examples completed successfully!")
    print("=" * 70)
