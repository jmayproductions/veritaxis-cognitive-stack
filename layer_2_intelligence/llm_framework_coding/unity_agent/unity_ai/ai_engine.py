"""
Unity AI System Intelligence - Main Engine
Module #178

Orchestrates all AI system generation.
"""

import os
import sys
from pathlib import Path
from typing import Dict, List

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from generators import (
    AIBehaviorStateGenerator,
    PathfindingNavigationGenerator,
    PerceptionDecisionGenerator,
    NPCSquadGenerator,
)


class AIEngine:
    """Main engine for generating Unity AI systems"""
    
    def __init__(self, output_dir: str = "Generated_AI_Systems"):
        """
        Initialize AI Engine
        
        Args:
            output_dir: Directory to output generated systems
        """
        self.output_dir = Path(output_dir)
        self.generators = {
            'behavior_state': AIBehaviorStateGenerator(),
            'pathfinding': PathfindingNavigationGenerator(),
            'perception': PerceptionDecisionGenerator(),
            'npc_squad': NPCSquadGenerator(),
        }
        
    def generate_all_ai_systems(self) -> Dict[str, str]:
        """
        Generate all AI systems
        
        Returns:
            Dictionary mapping filenames to generated C# code
        """
        all_systems = {}
        
        print("🤖 Generating Unity AI Systems...")
        print("=" * 60)
        
        # Generate behavior and state systems
        print("\n📋 Generating AI Behavior & State Machine Systems...")
        behavior_systems = self.generators['behavior_state'].generate_all_behavior_state_systems()
        all_systems.update(behavior_systems)
        print(f"✓ Generated {len(behavior_systems)} systems")
        
        # Generate pathfinding systems
        print("\n🗺️  Generating Pathfinding & Navigation Systems...")
        pathfinding_systems = self.generators['pathfinding'].generate_all_pathfinding_systems()
        all_systems.update(pathfinding_systems)
        print(f"✓ Generated {len(pathfinding_systems)} systems")
        
        # Generate perception and decision systems
        print("\n👁️  Generating Perception & Decision Systems...")
        perception_systems = self.generators['perception'].generate_all_perception_systems()
        all_systems.update(perception_systems)
        print(f"✓ Generated {len(perception_systems)} systems")
        
        # Generate NPC and squad systems
        print("\n👥 Generating NPC & Squad Systems...")
        npc_systems = self.generators['npc_squad'].generate_all_npc_squad_systems()
        all_systems.update(npc_systems)
        print(f"✓ Generated {len(npc_systems)} systems")
        
        print("\n" + "=" * 60)
        print(f"✅ Successfully generated {len(all_systems)} AI systems!")
        
        return all_systems
    
    def save_systems(self, systems: Dict[str, str]) -> None:
        """
        Save generated systems to files
        
        Args:
            systems: Dictionary mapping filenames to code content
        """
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"\n💾 Saving systems to {self.output_dir}...")
        
        for filename, code in systems.items():
            filepath = self.output_dir / filename
            filepath.write_text(code, encoding='utf-8')
            print(f"  ✓ {filename}")
        
        print(f"\n✅ Saved {len(systems)} files to {self.output_dir}")
    
    def generate_and_save(self) -> None:
        """Generate and save all AI systems"""
        systems = self.generate_all_ai_systems()
        self.save_systems(systems)
    
    def list_systems(self) -> None:
        """List all available AI systems"""
        print("\n🤖 Unity AI System Intelligence - Module #178")
        print("=" * 60)
        
        print("\n📋 AI Behavior & State Machine (2 systems):")
        print("  • AIBehavior - Modular AI behavior patterns")
        print("  • AIStateMachine - State machine manager")
        
        print("\n🗺️  Pathfinding & Navigation (2 systems):")
        print("  • AStarPathfinding - A* pathfinding algorithm")
        print("  • AINavigation - NavMesh integration")
        
        print("\n👁️  Perception & Decision (2 systems):")
        print("  • AIPerception - Vision and hearing systems")
        print("  • AIDecisionMaker - Utility-based decision making")
        
        print("\n👥 NPC & Squad (2 systems):")
        print("  • NPCController - NPC interaction and dialogue")
        print("  • SquadSystem - Group coordination and formations")
        
        print("\n" + "=" * 60)
        print("📦 Total: 8 AI Systems")
        print("=" * 60)


def main():
    """Main entry point"""
    print("""
╔════════════════════════════════════════════════════════════╗
║       Unity AI System Intelligence - Module #178          ║
║              Advanced AI System Generator                  ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    engine = AIEngine()
    
    # Show available systems
    engine.list_systems()
    
    # Generate and save
    print("\n🚀 Starting generation process...\n")
    engine.generate_and_save()
    
    print("\n" + "=" * 60)
    print("🎉 AI System generation complete!")
    print(f"📁 Output: {engine.output_dir.absolute()}")
    print("=" * 60)


if __name__ == "__main__":
    main()
