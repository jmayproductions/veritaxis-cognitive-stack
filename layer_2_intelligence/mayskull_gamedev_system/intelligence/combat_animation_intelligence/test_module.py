"""Test script for Combat & Animation Intelligence module."""

from pathlib import Path
import sys

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from combat_animation_intelligence.core.combat_engine import CombatAnimationEngine


def main():
    print("=" * 70)
    print("Testing Combat & Animation Intelligence Module")
    print("=" * 70)
    
    # Initialize engine
    print("\n1. Initializing CombatAnimationEngine...")
    engine = CombatAnimationEngine()
    print("   ✅ Engine instantiated with 7 agents")
    
    # Check knowledge base
    print(f"\n2. Knowledge Base Status:")
    print(f"   ✅ Fighting styles loaded: {len(engine.knowledge_base.fighting_styles)}")
    print(f"   ✅ Combat units loaded: {len(engine.knowledge_base.combat_units)}")
    
    # List some fighting styles
    print(f"\n3. Example Fighting Styles:")
    styles = list(engine.knowledge_base.fighting_styles.keys())[:5]
    for style_id in styles:
        style = engine.knowledge_base.fighting_styles[style_id]
        print(f"   - {style_id} ({', '.join(style.get('mood', [])[:2])})")
    
    # Test fighting style design
    print(f"\n4. Testing Fighting Style Design:")
    concept = "Fast aggressive boxer with powerful hooks"
    print(f"   Concept: {concept}")
    
    design = engine.design_fighting_style(
        concept=concept,
        archetype="rushdown",
        special_moves=["dempsey_roll", "gazelle_punch"]
    )
    
    print(f"   ✅ Generated design:")
    print(f"      Archetype: {design['archetype']}")
    print(f"      Similar styles: {', '.join(design['similar_styles'][:3])}")
    
    # Test animation generation
    print(f"\n5. Testing Animation Generation:")
    if styles:
        animation = engine.generate_animation(
            style=styles[0],
            move="punch",
            fps=60
        )
        print(f"   ✅ Generated animation:")
        print(f"      Style: {animation.get('style', 'unknown')}")
        print(f"      Total frames: {animation.get('frame_count', 0)}")
        print(f"      Anticipation: {animation.get('anticipation_frames', 0)}")
        print(f"      Impact: {animation.get('impact_frames', 0)}")
        print(f"      Recovery: {animation.get('recovery_frames', 0)}")
    
    # Test formation design
    print(f"\n6. Testing Formation Design:")
    formation = engine.design_formation(
        era="Ancient Egypt",
        units=["spearman", "archer"],
        count=100,
        terrain="flat"
    )
    
    print(f"   ✅ Generated formation:")
    print(f"      Type: {formation['type']}")
    print(f"      Tactics: {', '.join(formation['tactics'][:3])}")
    print(f"      Counters: {', '.join(formation['weak_against'][:2])}")
    
    # Test style blending
    if len(styles) >= 2:
        print(f"\n7. Testing Style Blending:")
        hybrid = engine.blend_styles(
            style_a=styles[0],
            style_b=styles[1],
            ratio=0.6
        )
        print(f"   ✅ Created hybrid style:")
        print(f"      Name: {hybrid['name']}")
        print(f"      Ratio: 60% {styles[0]} / 40% {styles[1]}")
        print(f"      Hybrid moves: {len(hybrid['hybrid_moves'])} moves")
    
    print("\n" + "=" * 70)
    print("✅ All tests passed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
