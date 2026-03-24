"""
Unity Design Pattern Engine - Module #187
Main engine for generating design pattern implementations
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'generators'))

from generators.creational_patterns import CreationalPatternGenerator
from generators.behavioral_patterns import BehavioralPatternGenerator
from generators.structural_patterns import StructuralPatternGenerator
from generators.unity_patterns import UnityPatternGenerator


class PatternEngine:
    """
    Unity Design Pattern Engine
    
    Generates 15 design patterns:
    - Creational Patterns (4 patterns)
    - Behavioral Patterns (4 patterns)
    - Structural Patterns (4 patterns)
    - Unity-Specific Patterns (3 patterns)
    """
    
    def __init__(self, output_dir='Generated_Pattern_Systems'):
        self.output_dir = output_dir
        self.generators = {
            'Creational Patterns': CreationalPatternGenerator,
            'Behavioral Patterns': BehavioralPatternGenerator,
            'Structural Patterns': StructuralPatternGenerator,
            'Unity-Specific Patterns': UnityPatternGenerator,
        }
    
    def generate_all(self):
        """Generate all design patterns"""
        print("=" * 70)
        print("UNITY DESIGN PATTERN ENGINE - MODULE #187")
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
        print(f"✓ Successfully generated {total_systems} design patterns")
        print(f"✓ Output directory: {self.output_dir}")
        print("=" * 70)
        
        return all_systems
    
    def list_patterns(self):
        """List all available patterns"""
        print("\n" + "=" * 70)
        print("UNITY DESIGN PATTERNS - MODULE #187")
        print("=" * 70)
        
        print("\n🎨 Available Pattern Categories:\n")
        
        patterns_info = {
            'Creational Patterns': [
                'Singleton - Thread-safe singleton implementation',
                'Object Pool - Reusable object pooling',
                'Factory - Object creation factory',
                'Builder - Complex object construction',
            ],
            'Behavioral Patterns': [
                'Observer - Event system',
                'Command - Action encapsulation with undo/redo',
                'State - State machine implementation',
                'Strategy - Interchangeable algorithms',
            ],
            'Structural Patterns': [
                'Adapter - Interface adaptation',
                'Facade - Simplified interface',
                'Decorator - Dynamic functionality addition',
                'Composite - Tree structures',
            ],
            'Unity-Specific Patterns': [
                'Service Locator - Dependency management',
                'Update Manager - Centralized update loop',
                'Component Pattern - Composition over inheritance',
            ],
        }
        
        for category, patterns in patterns_info.items():
            print(f"🎨 {category}")
            for pattern in patterns:
                print(f"   • {pattern}")
            print()
        
        print("=" * 70)
        print("Total: 15 design patterns")
        print("=" * 70)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Unity Design Pattern Engine - Module #187')
    parser.add_argument('--generate', action='store_true', help='Generate all design patterns')
    parser.add_argument('--list', action='store_true', help='List available patterns')
    parser.add_argument('--output', type=str, default='Generated_Pattern_Systems', 
                       help='Output directory')
    
    args = parser.parse_args()
    
    engine = PatternEngine(output_dir=args.output)
    
    if args.list:
        engine.list_patterns()
    elif args.generate:
        engine.generate_all()
    else:
        engine.generate_all()


if __name__ == '__main__':
    main()
