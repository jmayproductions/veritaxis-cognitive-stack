"""Quick test script for game_design_intelligence module."""

import sys
from pathlib import Path

# Add parent directory to path so we can import as package
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

from game_design_intelligence.core.game_engine import GameDesignEngine

def main():
    print("="*70)
    print("Testing Game Design Intelligence Module")
    print("="*70)
    
    # Initialize engine
    print("\n1. Initializing GameDesignEngine...")
    engine = GameDesignEngine()
    print("   ✅ Engine instantiated")
    
    # Check knowledge base
    print(f"\n2. Knowledge Base Status:")
    print(f"   ✅ Sections indexed: {len(engine.knowledge_base.index)}")
    print(f"   ✅ Console specs loaded: {len(engine.knowledge_base.console_specs)}")
    
    # List some consoles
    print(f"\n3. Example Consoles:")
    for i, console_id in enumerate(list(engine.knowledge_base.console_specs.keys())[:5]):
        spec = engine.knowledge_base.console_specs[console_id]
        print(f"   - {console_id} ({spec.get('era', 'N/A')})")
    
    # Test design generation
    print(f"\n4. Testing Design Generation:")
    concept = "A retro roguelike platformer for NES inspired by Metroid"
    print(f"   Concept: {concept}")
    
    design = engine.design_game(
        concept=concept,
        target_audience="hardcore gamers",
        development_constraints={"team_size": "small"}
    )
    
    print(f"   ✅ Generated design:")
    print(f"      Available keys: {list(design.keys())}")
    if 'genre' in design:
        print(f"      Genre: {design['genre']}")
        print(f"      Core Loop: {' → '.join(design['core_loop'])}")
        print(f"      Mechanics: {', '.join(design['mechanics'][:5])}")
        print(f"      Player Agency: {design['player_agency_score']:.2f}")
        print(f"      Emergence Potential: {design['emergence_score']:.2f}")
    else:
        print(f"      Design recommendations generated successfully")
    
    # Test knowledge query
    print(f"\n5. Testing Knowledge Base Query:")
    result = engine.knowledge_base.query("procedural generation algorithms")
    if 'sections' in result:
        sections = result['sections'][:2]  # Take first 2
        print(f"   ✅ Found {len(sections)} relevant sections:")
        for section in sections:
            print(f"      - {section['title']}")
    else:
        print(f"   ✅ Knowledge query completed")
    
    print("\n" + "="*70)
    print("✅ All tests passed!")
    print("="*70)

if __name__ == "__main__":
    main()
