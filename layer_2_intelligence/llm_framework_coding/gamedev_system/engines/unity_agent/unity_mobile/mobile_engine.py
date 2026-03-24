"""
Unity Mobile System Engine - Module #186
Main engine for generating mobile-specific systems
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'generators'))

from generators.touch_input import TouchInputGenerator
from generators.mobile_optimization import MobileOptimizationGenerator
from generators.platform_specific import PlatformSpecificGenerator
from generators.performance_profiling import PerformanceProfilingGenerator
from generators.mobile_ui import MobileUIGenerator


class MobileEngine:
    """
    Unity Mobile System Engine
    
    Generates 13 mobile systems:
    - Touch Input (3 systems)
    - Mobile Optimization (3 systems)
    - Platform-Specific (3 systems)
    - Performance Profiling (2 systems)
    - Mobile UI (2 systems)
    """
    
    def __init__(self, output_dir='Generated_Mobile_Systems'):
        self.output_dir = output_dir
        self.generators = {
            'Touch Input': TouchInputGenerator,
            'Mobile Optimization': MobileOptimizationGenerator,
            'Platform-Specific': PlatformSpecificGenerator,
            'Performance Profiling': PerformanceProfilingGenerator,
            'Mobile UI': MobileUIGenerator,
        }
    
    def generate_all(self):
        """Generate all mobile systems"""
        print("=" * 70)
        print("UNITY MOBILE SYSTEM ENGINE - MODULE #186")
        print("=" * 70)
        print()
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        all_systems = {}
        total_systems = 0
        
        for category, generator_class in self.generators.items():
            print(f"Generating {category}...")
            systems = generator_class.generate_all()
            
            for filename, code in systems.items():
                filepath = os.path.join(self.output_dir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(code)
                all_systems[filename] = code
                total_systems += 1
                print(f"  ✓ {filename}")
            
            print()
        
        print("=" * 70)
        print(f"✓ Successfully generated {total_systems} mobile systems")
        print(f"✓ Output directory: {self.output_dir}")
        print("=" * 70)
        
        return all_systems
    
    def list_systems(self):
        """List all available systems"""
        print("\n" + "=" * 70)
        print("UNITY MOBILE SYSTEMS - MODULE #186")
        print("=" * 70)
        
        print("\n📱 Available System Categories:\n")
        
        systems_info = {
            'Touch Input': [
                'TouchManager - Gesture recognition (tap, swipe, pinch)',
                'VirtualJoystick - On-screen joystick control',
                'MobileButton - Touch-optimized button with feedback',
            ],
            'Mobile Optimization': [
                'GraphicsOptimizer - Dynamic quality adjustment',
                'ObjectPooler - Efficient object pooling',
                'MemoryManager - Memory and GC optimization',
            ],
            'Platform-Specific': [
                'PlatformManager - Platform detection and features',
                'SafeAreaHandler - Notch/safe area handling',
                'DeviceProfiler - Device capability profiling',
            ],
            'Performance Profiling': [
                'FPSCounter - On-screen FPS display',
                'PerformanceMonitor - Comprehensive tracking',
            ],
            'Mobile UI': [
                'ResponsiveCanvas - Adaptive UI scaling',
                'TouchFeedback - Visual touch feedback',
            ],
        }
        
        for category, systems in systems_info.items():
            print(f"📱 {category}")
            for system in systems:
                print(f"   • {system}")
            print()
        
        print("=" * 70)
        print("Total: 13 mobile systems")
        print("=" * 70)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Unity Mobile System Engine - Module #186')
    parser.add_argument('--generate', action='store_true', help='Generate all mobile systems')
    parser.add_argument('--list', action='store_true', help='List available systems')
    parser.add_argument('--output', type=str, default='Generated_Mobile_Systems', 
                       help='Output directory')
    
    args = parser.parse_args()
    
    engine = MobileEngine(output_dir=args.output)
    
    if args.list:
        engine.list_systems()
    elif args.generate:
        engine.generate_all()
    else:
        engine.generate_all()


if __name__ == '__main__':
    main()
