"""
Unity Animation & IK Intelligence - Main Engine
Module #168

Orchestrates animation and IK system generation for Unity games.
Combines state machines, IK, procedural animation, and rigging systems.
"""

import os
from typing import Dict, List
from generators.animation_state import AnimationStateGenerator
from generators.ik_systems import IKSystemsGenerator
from generators.procedural_animation import ProceduralAnimationGenerator
from generators.rigging_systems import RiggingSystemsGenerator


class UnityAnimationEngine:
    """Main engine for Unity animation and IK generation"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        self.animation_gen = AnimationStateGenerator()
        self.ik_gen = IKSystemsGenerator()
        self.procedural_gen = ProceduralAnimationGenerator()
        self.rigging_gen = RiggingSystemsGenerator()
        
        self.systems = {
            "animation_state": [],
            "ik": [],
            "procedural": [],
            "rigging": []
        }
    
    def generate_complete_animation_system(self, project_name: str = "MyGame") -> Dict[str, str]:
        """
        Generate complete animation system with all components
        
        Returns dictionary of filename -> code mappings
        """
        
        print(f"\n{'='*70}")
        print(f"Unity Animation & IK Intelligence - Complete System Generation")
        print(f"Project: {project_name}")
        print(f"{'='*70}\n")
        
        all_files = {}
        
        # Generate animation state systems
        print("🎬 Generating Animation State Systems...")
        state_files = self.animation_gen.generate_all_animation_state_systems()
        all_files.update(state_files)
        self.systems["animation_state"] = list(state_files.keys())
        print(f"   ✓ Generated {len(state_files)} state systems")
        
        # Generate IK systems
        print("\n🎯 Generating IK Systems...")
        ik_files = self.ik_gen.generate_all_ik_systems()
        all_files.update(ik_files)
        self.systems["ik"] = list(ik_files.keys())
        print(f"   ✓ Generated {len(ik_files)} IK systems")
        
        # Generate procedural animation
        print("\n🌊 Generating Procedural Animation Systems...")
        procedural_files = self.procedural_gen.generate_all_procedural_systems()
        all_files.update(procedural_files)
        self.systems["procedural"] = list(procedural_files.keys())
        print(f"   ✓ Generated {len(procedural_files)} procedural systems")
        
        # Generate rigging systems
        print("\n🦴 Generating Rigging Systems...")
        rigging_files = self.rigging_gen.generate_all_rigging_systems()
        all_files.update(rigging_files)
        self.systems["rigging"] = list(rigging_files.keys())
        print(f"   ✓ Generated {len(rigging_files)} rigging systems")
        
        print(f"\n{'='*70}")
        print(f"✅ Total: {len(all_files)} C# files generated")
        print(f"{'='*70}\n")
        
        return all_files
    
    def save_to_disk(self, files: Dict[str, str], base_path: str = None) -> None:
        """
        Save generated files to disk
        
        Args:
            files: Dictionary of filename -> code
            base_path: Base directory path (uses self.output_dir if None)
        """
        
        if base_path is None:
            base_path = self.output_dir
        
        os.makedirs(base_path, exist_ok=True)
        
        print(f"\n💾 Saving files to: {base_path}")
        
        for filename, code in files.items():
            filepath = os.path.join(base_path, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            
            print(f"   ✓ {filename}")
        
        print(f"\n✅ Saved {len(files)} files successfully")
    
    def generate_usage_examples(self) -> Dict[str, str]:
        """Generate example usage scripts"""
        
        examples = {}
        
        examples["Example_CharacterAnimation.cs"] = '''using UnityEngine;
using Game.Animation;

/// <summary>
/// Example: Complete character animation setup
/// </summary>
public class Example_CharacterAnimation : MonoBehaviour
{
    private AnimationController animController;
    private BlendTreeController blendTree;
    private LookAtIK lookAtIK;
    private FootIK footIK;
    
    private void Start()
    {
        // Setup animation controller
        animController = GetComponent<AnimationController>();
        blendTree = GetComponent<BlendTreeController>();
        
        // Setup IK
        lookAtIK = gameObject.AddComponent<LookAtIK>();
        footIK = gameObject.AddComponent<FootIK>();
    }
    
    private void Update()
    {
        // Get input
        Vector3 moveInput = new Vector3(
            Input.GetAxis("Horizontal"),
            0f,
            Input.GetAxis("Vertical")
        );
        
        float speed = moveInput.magnitude;
        
        // Update blend tree
        blendTree.SetMovement(moveInput, speed);
        
        // Jump
        if (Input.GetKeyDown(KeyCode.Space))
        {
            animController.Trigger("Jump");
        }
        
        // Attack
        if (Input.GetMouseButtonDown(0))
        {
            animController.Trigger("Attack");
        }
    }
}'''
        
        examples["Example_ProceduralCamera.cs"] = '''using UnityEngine;
using Game.Animation;

/// <summary>
/// Example: Procedural camera with bob and sway
/// </summary>
public class Example_ProceduralCamera : MonoBehaviour
{
    private ProceduralMotion motion;
    
    private void Start()
    {
        motion = gameObject.AddComponent<ProceduralMotion>();
        
        // Configure for walking
        motion.SetHeadBob(1.5f, 0.1f, 0.05f);
        motion.SetSway(0.02f, 6f, 5f);
    }
}'''
        
        examples["Example_RagdollDeath.cs"] = '''using UnityEngine;
using Game.Animation;

/// <summary>
/// Example: Ragdoll death effect
/// </summary>
public class Example_RagdollDeath : MonoBehaviour
{
    private RagdollController ragdoll;
    
    private void Start()
    {
        ragdoll = GetComponent<RagdollController>();
    }
    
    public void Die(Vector3 hitPoint, Vector3 hitForce)
    {
        // Enable ragdoll
        ragdoll.EnableRagdoll();
        
        // Apply death force
        ragdoll.ApplyForce(hitForce, hitPoint);
    }
}'''
        
        return examples
    
    def print_system_summary(self) -> None:
        """Print summary of generated systems"""
        
        print(f"\n{'='*70}")
        print("System Summary")
        print(f"{'='*70}\n")
        
        categories = [
            ("🎬 Animation State", "animation_state"),
            ("🎯 IK Systems", "ik"),
            ("🌊 Procedural Animation", "procedural"),
            ("🦴 Rigging Systems", "rigging")
        ]
        
        for label, key in categories:
            systems = self.systems.get(key, [])
            print(f"{label}: {len(systems)} systems")
            for system in systems:
                print(f"   • {system}")
            print()
        
        total = sum(len(self.systems[key]) for key in self.systems)
        print(f"{'='*70}")
        print(f"Total Systems: {total}")
        print(f"{'='*70}\n")


def main():
    """Main execution"""
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║        Unity Animation & IK Intelligence - Module #168               ║
║                                                                      ║
║  Complete animation system generation for Unity games including:    ║
║  • Animation State Machines & Blend Trees                           ║
║  • Inverse Kinematics (Look-At, Foot, Hand)                         ║
║  • Procedural Animation (Bob, Sway, Springs)                        ║
║  • Root Motion & Animation Matching                                 ║
║  • Ragdoll Physics                                                  ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize engine
    engine = UnityAnimationEngine(output_dir="Generated_Animation_Systems")
    
    # Generate complete system
    files = engine.generate_complete_animation_system(project_name="MyGame")
    
    # Generate examples
    print("\n📚 Generating Usage Examples...")
    examples = engine.generate_usage_examples()
    files.update(examples)
    print(f"   ✓ Generated {len(examples)} example scripts")
    
    # Save to disk
    engine.save_to_disk(files)
    
    # Print summary
    engine.print_system_summary()
    
    print("\n" + "="*70)
    print("✅ ANIMATION SYSTEM GENERATION COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
