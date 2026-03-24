"""
BUILD COMPLETE Verification Script
Module #191 - Unity Analytics
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from unity_analytics.analytics_engine import UnityAnalyticsEngine


def verify_module():
    """Verify Unity Analytics module build."""
    print("=" * 70)
    print("UNITY ANALYTICS MODULE #191 - BUILD VERIFICATION")
    print("=" * 70)
    print()
    
    module_path = Path(__file__).parent
    
    # Expected files
    expected_files = {
        'Core Module Files': [
            '__init__.py',
            'analytics_engine.py',
            'README.md',
            'BUILD_COMPLETE.py'
        ],
        'Generator Files': [
            'generators/__init__.py',
            'generators/analytics_tracker.py',
            'generators/event_logger.py',
            'generators/metrics_system.py',
            'generators/session_tracker.py'
        ]
    }
    
    # Expected generated systems
    expected_systems = [
        'AnalyticsManager.cs',
        'EventTracker.cs',
        'UserPropertyTracker.cs',
        'EventLogger.cs',
        'AnalyticsEventQueue.cs',
        'EventValidator.cs',
        'MetricsCollector.cs',
        'PerformanceMetrics.cs',
        'RevenueTracker.cs',
        'SessionManager.cs',
        'ProgressionTracker.cs',
        'FunnelAnalytics.cs'
    ]
    
    print("CHECKING MODULE STRUCTURE...")
    print("-" * 70)
    
    all_files_exist = True
    
    for category, files in expected_files.items():
        print(f"\n{category}:")
        for file_path in files:
            full_path = module_path / file_path
            exists = full_path.exists()
            status = "✓" if exists else "✗"
            print(f"  {status} {file_path}")
            if not exists:
                all_files_exist = False
    
    print("\n" + "=" * 70)
    print("GENERATING ANALYTICS SYSTEMS...")
    print("=" * 70)
    print()
    
    # Generate systems
    try:
        engine = UnityAnalyticsEngine(str(module_path))
        results = engine.generate_all_systems()
        
        print("\n" + "=" * 70)
        print("VERIFYING GENERATED SYSTEMS...")
        print("-" * 70)
        
        output_dir = module_path / "Generated_Analytics_Systems"
        all_systems_generated = True
        
        for system_name in expected_systems:
            system_path = output_dir / system_name
            exists = system_path.exists()
            status = "✓" if exists else "✗"
            
            if exists:
                size_kb = system_path.stat().st_size / 1024
                print(f"  {status} {system_name} ({size_kb:.1f} KB)")
            else:
                print(f"  {status} {system_name} (MISSING)")
                all_systems_generated = False
        
        # Check for GENERATION_SUMMARY.md
        summary_path = output_dir / "GENERATION_SUMMARY.md"
        if summary_path.exists():
            print(f"  ✓ GENERATION_SUMMARY.md ({summary_path.stat().st_size / 1024:.1f} KB)")
        else:
            print(f"  ✗ GENERATION_SUMMARY.md (MISSING)")
            all_systems_generated = False
        
        print("\n" + "=" * 70)
        print("VERIFICATION SUMMARY")
        print("=" * 70)
        
        print(f"\nModule Structure: {'✓ PASS' if all_files_exist else '✗ FAIL'}")
        print(f"System Generation: {'✓ PASS' if all_systems_generated else '✗ FAIL'}")
        print(f"\nTotal Systems Generated: {results['total_systems']}")
        print(f"Expected Systems: {len(expected_systems)}")
        
        # Generator breakdown
        print("\nGeneration Breakdown:")
        for generator_name, count in results['generator_stats'].items():
            print(f"  • {generator_name}: {count} systems")
        
        print(f"\nOutput Directory: {output_dir}")
        
        # Final status
        print("\n" + "=" * 70)
        if all_files_exist and all_systems_generated and results['total_systems'] == len(expected_systems):
            print("BUILD STATUS: ✓ SUCCESS")
            print("=" * 70)
            print("\nModule #191 (Unity Analytics) is ready for use!")
            print("\nNext Steps:")
            print("1. Copy C# files from Generated_Analytics_Systems/ to Unity project")
            print("2. Read README.md for integration guide")
            print("3. Check GENERATION_SUMMARY.md for detailed usage examples")
            return True
        else:
            print("BUILD STATUS: ✗ INCOMPLETE")
            print("=" * 70)
            print("\nSome files or systems are missing. Please review the output above.")
            return False
            
    except Exception as e:
        print(f"\n✗ ERROR during generation: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point."""
    success = verify_module()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
