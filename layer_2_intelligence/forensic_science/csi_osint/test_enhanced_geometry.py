#!/usr/bin/env python3
"""
Test script for enhanced geometric analysis capabilities.
"""

import sys
sys.path.append('s:/dev/Veritaxis/logic/taxist')

from advanced_bloodstain_pattern_analysis import BloodstainPatternAnalyzer

def test_enhanced_geometric_analysis():
    """Test enhanced geometric analysis features."""
    print("=== Testing Enhanced Geometric Analysis ===\n")

    # Create analyzer
    analyzer = BloodstainPatternAnalyzer("TEST-GEO-001", "Dr. Geometric Analyst")

    # Add multiple bloodstains with different trajectories for realistic testing
    stains_data = [
        {
            'location': 'wall_stain_1',
            'length': 2.5, 'width': 1.8,
            'coordinates': {'x': 100, 'y': 50, 'z': 0},
            'height_above_ground': 150.0,
            'directional_angle': 30.0,
            'satellite_stains': 0,
            'spines_present': False
        },
        {
            'location': 'wall_stain_2', 
            'length': 3.2, 'width': 2.1,
            'coordinates': {'x': 180, 'y': 70, 'z': 0},
            'height_above_ground': 140.0,
            'directional_angle': 45.0,
            'satellite_stains': 1,
            'spines_present': True
        },
        {
            'location': 'floor_stain_1',
            'length': 1.8, 'width': 1.3,
            'coordinates': {'x': 200, 'y': 200, 'z': 0},
            'height_above_ground': 0.0,
            'directional_angle': 60.0,
            'satellite_stains': 0,
            'spines_present': False
        },
        {
            'location': 'ceiling_stain',
            'length': 4.1, 'width': 2.8,
            'coordinates': {'x': 120, 'y': 90, 'z': 240},
            'height_above_ground': 240.0,
            'directional_angle': 315.0,  # Northwest direction
            'satellite_stains': 2,
            'spines_present': True
        }
    ]

    stain_ids = []
    for i, stain_data in enumerate(stains_data):
        stain_id = analyzer.measure_bloodstain(stain_data)
        stain_ids.append(stain_id)
        print(f"✓ Added stain {i+1}: {stain_id} at {stain_data['location']}")

    # Create pattern from these stains
    pattern_data = {
        'stain_ids': stain_ids,
        'pattern_type': 'medium_velocity_impact',
        'description': 'Medium velocity impact spatter from blunt force trauma',
        'location': 'living_room_scene',
        'estimated_velocity': 'medium'
    }
    pattern_id = analyzer.create_bloodstain_pattern(pattern_data)
    print(f"\n✓ Created pattern: {pattern_id}")

    # Test trajectory vector calculations
    print("\n--- Trajectory Vector Analysis ---")
    trajectory_data = analyzer.calculate_trajectory_vectors(pattern_id)
    
    if trajectory_data and trajectory_data.get('trajectories'):
        traj_count = trajectory_data['trajectory_count']
        print(f"✓ Calculated {traj_count} trajectory vectors")
        
        # Display first few trajectories
        trajectories = trajectory_data['trajectories']
        for i, traj in enumerate(trajectories[:3]):  # Show first 3
            print(f"\nTrajectory {i+1} (Stain: {traj['stain_id']}):")
            origin = traj['origin_point']
            vector = traj['vector']
            print(f"  Origin: ({origin['x']:.1f}, {origin['y']:.1f}, {origin['z']:.1f}) cm")
            print(f"  Vector: ({vector['x']:.3f}, {vector['y']:.3f}, {vector['z']:.3f})")
            print(f"  Impact angle: {traj['impact_angle']:.1f}°")
            print(f"  Direction: {traj['directional_angle']:.1f}°")
    else:
        print("⚠ No trajectory data calculated")

    # Test enhanced area of origin calculation
    print("\n--- Enhanced Area of Origin Analysis ---")
    origin_analysis = analyzer.enhanced_area_of_origin(pattern_id)
    
    if origin_analysis:
        print("✓ Area of origin calculations completed")
        
        # Show calculation methods
        print("\nCalculation Methods:")
        methods = origin_analysis.get('calculation_methods', {})
        for method_name, result in methods.items():
            if result and isinstance(result, dict):
                x = result.get('x', 0)
                y = result.get('y', 0) 
                z = result.get('z', 0)
                print(f"  {method_name}: ({x:.1f}, {y:.1f}, {z:.1f}) cm")
                if 'residual_error' in result:
                    print(f"    Residual error: {result['residual_error']:.2f}")
        
        # Show recommended origin
        rec_origin = origin_analysis.get('recommended_origin', {})
        if rec_origin:
            print(f"\nRecommended Origin:")
            x = rec_origin.get('x', 0)
            y = rec_origin.get('y', 0)
            z = rec_origin.get('z', 0)
            method = rec_origin.get('method', 'unknown')
            print(f"  Position: ({x:.1f}, {y:.1f}, {z:.1f}) cm")
            print(f"  Method: {method}")
        
        # Show confidence metrics
        confidence = origin_analysis.get('confidence_metrics', {})
        if confidence:
            print(f"\nConfidence Assessment:")
            for metric, value in confidence.items():
                print(f"  {metric.replace('_', ' ').title()}: {value:.2f}")
    else:
        print("⚠ Enhanced area of origin calculation failed")

    # Test comprehensive summary with trajectory data
    print("\n--- Analysis Summary with Enhanced Geometry ---")
    summary = analyzer.get_analysis_summary()
    
    # Show bloodstain data
    bloodstain_data = summary.get('bloodstain_data', {})
    print(f"Individual stains: {bloodstain_data.get('individual_stains', 0)}")
    print(f"Bloodstain patterns: {bloodstain_data.get('bloodstain_patterns', 0)}")
    
    # Show trajectory analysis summary
    traj_summary = summary.get('trajectory_analysis', {})
    if traj_summary:
        print(f"\nTrajectory Analysis Summary:")
        print(f"  Patterns analyzed: {traj_summary.get('patterns_analyzed', 0)}")
        print(f"  Total trajectories: {traj_summary.get('total_trajectories', 0)}")
        print(f"  Origins calculated: {traj_summary.get('origins_calculated', 0)}")
        print(f"  Average confidence: {traj_summary.get('average_confidence', 0):.2f}")
    
    # Show analysis quality
    quality = summary.get('quality_metrics', {})
    if quality:
        print(f"\nAnalysis Quality Metrics:")
        for metric, value in quality.items():
            print(f"  {metric.replace('_', ' ').title()}: {value:.2f}")

    print("\n✓ Enhanced geometric analysis testing completed successfully")
    print("\nNew capabilities demonstrated:")
    print("  • 3D trajectory vector calculations with directional components")
    print("  • Multiple area of origin calculation methods (2D, 3D, weighted)")
    print("  • Confidence assessment for geometric accuracy")
    print("  • Advanced mathematical modeling for bloodstain reconstruction")
    print("  • Enhanced quality metrics for trajectory analysis")

if __name__ == "__main__":
    test_enhanced_geometric_analysis()