"""
Unity AI System Intelligence - Build Verification
Module #178

Verifies all AI systems are properly generated and functional.
"""

import sys
from pathlib import Path
from typing import List, Tuple

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from generators import (
        AIBehaviorStateGenerator,
        PathfindingNavigationGenerator,
        PerceptionDecisionGenerator,
        NPCSquadGenerator,
    )
    IMPORTS_OK = True
except ImportError as e:
    IMPORTS_OK = False
    IMPORT_ERROR = str(e)


class BuildVerifier:
    """Verifies Unity AI system build"""
    
    def __init__(self):
        self.passed = []
        self.failed = []
        
    def verify_all(self) -> bool:
        """Run all verification tests"""
        print("🤖 Unity AI System Intelligence - Build Verification")
        print("=" * 70)
        
        # Test imports
        self.test_imports()
        
        # Test generators
        if IMPORTS_OK:
            self.test_behavior_generator()
            self.test_pathfinding_generator()
            self.test_perception_generator()
            self.test_npc_squad_generator()
            
            # Test generation
            self.test_full_generation()
        
        # Print results
        self.print_results()
        
        return len(self.failed) == 0
    
    def test_imports(self):
        """Test module imports"""
        test_name = "Module Imports"
        
        if IMPORTS_OK:
            self.passed.append((test_name, "All generators imported successfully"))
        else:
            self.failed.append((test_name, f"Import failed: {IMPORT_ERROR}"))
    
    def test_behavior_generator(self):
        """Test AI behavior and state generator"""
        test_name = "AI Behavior & State Generator"
        
        try:
            generator = AIBehaviorStateGenerator()
            
            # Test behavior generation
            behavior_code = generator.generate_behavior_system()
            assert len(behavior_code) > 1000, "AIBehavior code too short"
            assert "class AIBehavior" in behavior_code
            assert "IdleBehavior" in behavior_code
            assert "PatrolBehavior" in behavior_code
            assert "ChaseBehavior" in behavior_code
            
            # Test state machine generation
            state_code = generator.generate_state_machine()
            assert len(state_code) > 1000, "AIStateMachine code too short"
            assert "class AIStateMachine" in state_code
            assert "ChangeState" in state_code
            assert "OnEnter" in state_code
            
            # Test full generation
            all_systems = generator.generate_all_behavior_state_systems()
            assert len(all_systems) == 2, f"Expected 2 systems, got {len(all_systems)}"
            
            self.passed.append((test_name, "Generated 2 systems (Behavior, StateMachine)"))
            
        except Exception as e:
            self.failed.append((test_name, str(e)))
    
    def test_pathfinding_generator(self):
        """Test pathfinding and navigation generator"""
        test_name = "Pathfinding & Navigation Generator"
        
        try:
            generator = PathfindingNavigationGenerator()
            
            # Test A* pathfinding
            pathfinding_code = generator.generate_pathfinding_system()
            assert len(pathfinding_code) > 1500, "AStarPathfinding code too short"
            assert "class AStarPathfinding" in pathfinding_code
            assert "FindPath" in pathfinding_code
            assert "PathNode" in pathfinding_code
            
            # Test navigation
            navigation_code = generator.generate_navigation_system()
            assert len(navigation_code) > 1000, "AINavigation code too short"
            assert "class AINavigation" in navigation_code
            assert "NavMeshAgent" in navigation_code
            assert "SetDestination" in navigation_code
            
            # Test full generation
            all_systems = generator.generate_all_pathfinding_systems()
            assert len(all_systems) == 2, f"Expected 2 systems, got {len(all_systems)}"
            
            self.passed.append((test_name, "Generated 2 systems (Pathfinding, Navigation)"))
            
        except Exception as e:
            self.failed.append((test_name, str(e)))
    
    def test_perception_generator(self):
        """Test perception and decision generator"""
        test_name = "Perception & Decision Generator"
        
        try:
            generator = PerceptionDecisionGenerator()
            
            # Test perception
            perception_code = generator.generate_perception_system()
            assert len(perception_code) > 1500, "AIPerception code too short"
            assert "class AIPerception" in perception_code
            assert "visionRange" in perception_code
            assert "CanSeeTarget" in perception_code
            
            # Test decision maker
            decision_code = generator.generate_decision_system()
            assert len(decision_code) > 1000, "AIDecisionMaker code too short"
            assert "class AIDecisionMaker" in decision_code
            assert "MakeBestDecision" in decision_code
            
            # Test full generation
            all_systems = generator.generate_all_perception_systems()
            assert len(all_systems) == 2, f"Expected 2 systems, got {len(all_systems)}"
            
            self.passed.append((test_name, "Generated 2 systems (Perception, Decision)"))
            
        except Exception as e:
            self.failed.append((test_name, str(e)))
    
    def test_npc_squad_generator(self):
        """Test NPC and squad generator"""
        test_name = "NPC & Squad Generator"
        
        try:
            generator = NPCSquadGenerator()
            
            # Test NPC controller
            npc_code = generator.generate_npc_controller()
            assert len(npc_code) > 1500, "NPCController code too short"
            assert "class NPCController" in npc_code
            assert "Interact" in npc_code
            assert "StartDialogue" in npc_code
            
            # Test squad system
            squad_code = generator.generate_squad_system()
            assert len(squad_code) > 2000, "SquadSystem code too short"
            assert "class SquadSystem" in squad_code
            assert "AddMember" in squad_code
            assert "FormationType" in squad_code
            
            # Test full generation
            all_systems = generator.generate_all_npc_squad_systems()
            assert len(all_systems) == 2, f"Expected 2 systems, got {len(all_systems)}"
            
            self.passed.append((test_name, "Generated 2 systems (NPC, Squad)"))
            
        except Exception as e:
            self.failed.append((test_name, str(e)))
    
    def test_full_generation(self):
        """Test full system generation"""
        test_name = "Full System Generation"
        
        try:
            from ai_engine import AIEngine
            
            engine = AIEngine(output_dir="Test_Output")
            all_systems = engine.generate_all_ai_systems()
            
            expected_systems = 8
            assert len(all_systems) == expected_systems, \
                f"Expected {expected_systems} systems, got {len(all_systems)}"
            
            # Verify all expected files
            expected_files = [
                "AIBehavior.cs",
                "AIStateMachine.cs",
                "AStarPathfinding.cs",
                "AINavigation.cs",
                "AIPerception.cs",
                "AIDecisionMaker.cs",
                "NPCController.cs",
                "SquadSystem.cs",
            ]
            
            for filename in expected_files:
                assert filename in all_systems, f"Missing system: {filename}"
                assert len(all_systems[filename]) > 500, f"System {filename} too short"
            
            self.passed.append((test_name, f"Generated all {expected_systems} AI systems"))
            
        except Exception as e:
            self.failed.append((test_name, str(e)))
    
    def print_results(self):
        """Print verification results"""
        print("\n" + "=" * 70)
        print("📊 Verification Results")
        print("=" * 70)
        
        if self.passed:
            print(f"\n✅ Passed Tests ({len(self.passed)}):")
            for test_name, message in self.passed:
                print(f"  ✓ {test_name}")
                print(f"    → {message}")
        
        if self.failed:
            print(f"\n❌ Failed Tests ({len(self.failed)}):")
            for test_name, error in self.failed:
                print(f"  ✗ {test_name}")
                print(f"    → {error}")
        
        print("\n" + "=" * 70)
        
        total = len(self.passed) + len(self.failed)
        pass_rate = (len(self.passed) / total * 100) if total > 0 else 0
        
        print(f"📈 Pass Rate: {pass_rate:.1f}% ({len(self.passed)}/{total})")
        print("=" * 70)
        
        if len(self.failed) == 0:
            print("\n🎉 BUILD COMPLETE - All systems verified!")
            print("✅ Module #178: Unity AI System Intelligence is ready!")
        else:
            print("\n⚠️  BUILD INCOMPLETE - Some tests failed")
            print("❌ Please fix the issues above")
        
        print("=" * 70)


def main():
    """Main entry point"""
    print("""
╔════════════════════════════════════════════════════════════════════╗
║     Unity AI System Intelligence - Build Verification             ║
║                      Module #178                                   ║
╚════════════════════════════════════════════════════════════════════╝
    """)
    
    verifier = BuildVerifier()
    success = verifier.verify_all()
    
    # Return exit code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
