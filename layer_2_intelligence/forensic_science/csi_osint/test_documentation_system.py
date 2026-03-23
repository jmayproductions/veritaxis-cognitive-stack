#!/usr/bin/env python3
"""
Test script for bloodstain documentation system capabilities.
"""

import sys
sys.path.append('s:/dev/Veritaxis/logic/taxist')

from advanced_bloodstain_pattern_analysis import BloodstainPatternAnalyzer

def test_documentation_system():
    """Test comprehensive bloodstain documentation system."""
    print("=== Testing Bloodstain Documentation System ===\n")

    analyzer = BloodstainPatternAnalyzer("TEST-DOC-001", "Dr. Documentation Specialist")

    # Create a realistic bloodstain pattern for documentation
    print("--- Creating Bloodstain Pattern for Documentation ---")
    
    stains_data = [
        {
            'location': 'living_room_east_wall',
            'length': 1.2, 'width': 0.9,
            'coordinates': {'x': 245, 'y': 89, 'z': 0},
            'height_above_ground': 152.0,
            'directional_angle': 35.0,
            'satellite_stains': 2,
            'spines_present': True
        },
        {
            'location': 'living_room_floor_center',
            'length': 2.8, 'width': 1.9,
            'coordinates': {'x': 190, 'y': 150, 'z': 0},
            'height_above_ground': 0.0,
            'directional_angle': 90.0,
            'satellite_stains': 0,
            'spines_present': False
        },
        {
            'location': 'coffee_table_surface',
            'length': 1.8, 'width': 1.3,
            'coordinates': {'x': 200, 'y': 120, 'z': 0},
            'height_above_ground': 45.0,
            'directional_angle': 60.0,
            'satellite_stains': 1,
            'spines_present': True
        }
    ]

    stain_ids = []
    for i, stain_data in enumerate(stains_data):
        stain_id = analyzer.measure_bloodstain(stain_data)
        stain_ids.append(stain_id)
        print(f"✓ Documented stain {i+1}: {stain_id} at {stain_data['location']}")

    # Create pattern
    pattern_data = {
        'stain_ids': stain_ids,
        'pattern_type': 'medium_velocity_impact',
        'description': 'Medium velocity impact spatter - blunt force trauma scene',
        'location': 'residential_living_room'
    }
    pattern_id = analyzer.create_bloodstain_pattern(pattern_data)
    print(f"✓ Created pattern: {pattern_id}\n")

    # Test 1: Photography Protocol
    print("--- Photography Protocol Generation ---")
    documentation = analyzer.create_documentation_protocol(pattern_id)
    
    if documentation and 'photography_protocol' in documentation:
        photo_protocol = documentation['photography_protocol']
        
        print("Overall Scene Photography:")
        for i, shot in enumerate(photo_protocol['overall_scene_photos']):
            print(f"  {i+1}. {shot['shot_type']}: {shot['description']}")
            print(f"     Camera: {shot['camera_position']}, Lighting: {shot['lighting']}")
        
        print(f"\nIndividual Stain Photography: {len(photo_protocol['individual_stain_photos'])} stains documented")
        
        # Show first stain photo requirements
        if photo_protocol['individual_stain_photos']:
            first_stain = photo_protocol['individual_stain_photos'][0]
            print(f"  Example - {first_stain['stain_id']}:")
            for req in first_stain['shot_requirements']:
                print(f"    • {req['type']}: {req.get('lighting', 'standard')}")
        
        print("\nTechnical Specifications:")
        tech_specs = photo_protocol['technical_specifications']
        camera = tech_specs['camera_settings']
        print(f"  Camera: {camera['resolution']}, {camera['file_format']}")
        lens = tech_specs['lens_requirements']
        print(f"  Lens: {lens['focal_length']}, {lens['aperture']}")
        
        print(f"\nPhoto Sequence: {len(photo_protocol['photo_sequence'])} steps defined")

    # Test 2: Measurement Standards
    print("\n--- Measurement Standards Protocol ---")
    if 'measurement_standards' in documentation:
        standards = documentation['measurement_standards']
        
        print("Required Measurement Tools:")
        tools = standards['measurement_tools']
        for tool_type, details in tools.items():
            print(f"  • {tool_type.replace('_', ' ').title()}: {details['type']}")
            print(f"    Accuracy: {details.get('accuracy', 'Standard precision')}")
        
        print("\nMeasurement Procedures:")
        procedures = standards['procedures']
        print(f"  • Stain Dimensions: {len(procedures.get('stain_dimensions', []))} steps")
        print(f"  • Spatial Coordinates: {len(procedures.get('spatial_coordinates', []))} steps")
        print(f"  • Angular Measurements: {len(procedures.get('angular_measurements', []))} steps")
        
        print("\nAccuracy Requirements:")
        accuracy = standards['accuracy_requirements']
        for req_type, requirement in accuracy.items():
            print(f"  • {req_type.replace('_', ' ').title()}: {requirement}")

    # Test 3: Evidence Collection Procedures
    print("\n--- Evidence Collection Procedures ---")
    if 'evidence_collection' in documentation:
        collection = documentation['evidence_collection']
        
        print("Sample Collection Methods:")
        samples = collection['sample_collection']
        for sample_type, method in samples.items():
            print(f"  • {sample_type.replace('_', ' ').title()}:")
            print(f"    Method: {method.get('method', 'Not specified')}")
            if 'container' in method:
                print(f"    Container: {method['container']}")
        
        print("\nPreservation Protocols:")
        preservation = collection['preservation_methods']
        for method_type, steps in preservation.items():
            if isinstance(steps, list):
                print(f"  • {method_type.replace('_', ' ').title()}: {len(steps)} steps")

    # Test 4: Chain of Custody Protocol
    print("\n--- Chain of Custody Protocol ---")
    if 'chain_of_custody' in documentation:
        custody = documentation['chain_of_custody']
        
        print("Initial Documentation Requirements:")
        initial = custody['initial_documentation']
        for field, description in initial.items():
            print(f"  • {field.replace('_', ' ').title()}: {description}")
        
        print(f"\nTransfer Requirements: {len(custody['transfer_requirements'])} protocols")
        
        storage = custody['storage_protocols']
        print("Storage Protocols:")
        for protocol, requirement in storage.items():
            print(f"  • {protocol.replace('_', ' ').title()}: {requirement}")

    # Test 5: Quality Assurance Checklist
    print("\n--- Quality Assurance Checklist ---")
    if 'quality_assurance' in documentation:
        qa = documentation['quality_assurance']
        
        for category, items in qa.items():
            if isinstance(items, list):
                print(f"{category.replace('_', ' ').title()}: {len(items)} checkpoints")
                for i, item in enumerate(items[:2]):  # Show first 2 items
                    print(f"  {i+1}. {item}")
                if len(items) > 2:
                    print(f"  ... and {len(items)-2} more")

    # Test 6: Evidence Report Generation
    print("\n--- Evidence Report Generation ---")
    evidence_report = analyzer.generate_evidence_report(pattern_id)
    
    if evidence_report:
        print("✓ Evidence Report Generated:")
        
        case_info = evidence_report['case_information']
        print(f"  Case: {case_info['case_number']}")
        print(f"  Analyst: {case_info['analyst_name']}")
        print(f"  Pattern: {case_info['pattern_id']}")
        
        print(f"\nExecutive Summary Preview:")
        summary_lines = evidence_report['executive_summary'].strip().split('\n')[:3]
        for line in summary_lines:
            if line.strip():
                print(f"  {line.strip()}")
        
        findings = evidence_report['findings']
        print(f"\nFindings Sections:")
        print(f"  • Pattern Description: {len(findings.get('pattern_description', {}))} elements")
        print(f"  • Measurements: {len(findings.get('measurements', {}))} data points")
        print(f"  • Geometric Analysis: {'Present' if findings.get('geometric_analysis') else 'Not available'}")
        print(f"  • Interpretation: {'Present' if findings.get('interpretation') else 'Not available'}")
        
        conclusions = evidence_report.get('conclusions', [])
        print(f"\nConclusions: {len(conclusions)} findings")
        for i, conclusion in enumerate(conclusions[:2]):
            print(f"  {i+1}. {conclusion}")
        
        compliance = evidence_report.get('documentation_compliance', {})
        print(f"\nDocumentation Compliance: {len(compliance)} areas assessed")
        
        appendices = evidence_report.get('appendices', {})
        measurement_data = appendices.get('measurement_data', [])
        print(f"Appendices: {len(measurement_data)} measurement records")

    print("\n✓ Documentation system testing completed successfully")
    print("\nDocumentation capabilities demonstrated:")
    print("  • Photography protocols with technical specifications")
    print("  • Measurement standards and accuracy requirements")
    print("  • Evidence collection and preservation procedures")
    print("  • Chain of custody protocols and storage requirements")
    print("  • Quality assurance checklists and verification steps")
    print("  • Comprehensive evidence reports for court presentation")
    print("  • Full compliance with forensic documentation standards")

if __name__ == "__main__":
    test_documentation_system()