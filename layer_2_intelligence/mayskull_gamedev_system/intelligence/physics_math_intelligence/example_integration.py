"""
Module #157: Physics & Mathematics Intelligence
Integration Example with game_design_intelligence

Demonstrates how physics_math_intelligence enhances game_design_intelligence
with real calculations.
"""

import sys
from pathlib import Path

# Add paths for import
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / 'game_design_intelligence'))

from physics_math_intelligence import PhysicsMathEngine, Vector2D, AABB


def example_1_jump_physics():
    """Example 1: Real jump physics vs placeholder"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Jump Physics Integration")
    print("="*70)
    
    physics = PhysicsMathEngine()
    
    # Calculate platformer jump
    jump_data = physics.optimize_jump_physics(
        jump_height=4.0,
        jump_duration=0.8,
        gravity_multiplier=2.0,
        enable_variable_jump=True
    )
    
    arc = jump_data['arc']
    
    print(f"\n✅ REAL PHYSICS CALCULATIONS:")
    print(f"   Initial Velocity: {arc.initial_velocity:.2f} units/s")
    print(f"   Gravity: {arc.gravity:.2f} units/s²")
    print(f"   Max Height: {arc.max_height:.2f} units")
    print(f"   Time to Apex: {arc.time_to_apex:.2f}s")
    print(f"   Arc Points: {len(arc.arc_points)} samples @ 60fps")
    
    print(f"\n📊 JUMP ARC (first 10 frames):")
    for i in range(min(10, len(arc.arc_points))):
        height = arc.arc_points[i]
        time = i / 60.0
        print(f"   Frame {i:2d} (t={time:.3f}s): height = {height:.2f}")
    
    # Variable jump
    var_jump = jump_data['variable_jump']
    print(f"\n🎮 VARIABLE JUMP (hold button = higher):")
    print(f"   Min velocity: {var_jump['min_velocity']:.2f} (tap)")
    print(f"   Max velocity: {var_jump['max_velocity']:.2f} (hold)")
    print(f"   Gain rate: {var_jump['velocity_gain_per_second']:.2f} per second")
    
    # Implementation code
    impl = jump_data['implementation']
    print(f"\n💻 IMPLEMENTATION CODE:")
    print(f"   On Jump: {impl['on_jump_pressed']}")
    print(f"   Every Frame: {impl['every_frame']}")
    print(f"   Variable: {impl['variable_jump_logic']}")


def example_2_screen_shake():
    """Example 2: Physics-based screen shake"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Screen Shake (Damped Harmonic Oscillator)")
    print("="*70)
    
    physics = PhysicsMathEngine()
    
    # Different impact levels
    impacts = [
        ("Light hit", 5.0),
        ("Medium hit", 10.0),
        ("Heavy hit", 20.0),
    ]
    
    for name, force in impacts:
        shake = physics.calculate_screen_shake_physics(
            impact_force=force,
            duration=0.5
        )
        
        print(f"\n{name} (force={force}):")
        print(f"   Amplitude: {shake.amplitude:.2f}")
        print(f"   Frequency: {shake.frequency:.2f} Hz")
        print(f"   Decay: {shake.decay:.2f}")
        print(f"   Samples: {len(shake.samples)}")
        
        # Show first few frames
        print(f"   First 5 frames:")
        for i in range(min(5, len(shake.samples))):
            offset = shake.samples[i]
            print(f"      Frame {i}: offset=({offset.x:.3f}, {offset.y:.3f})")


def example_3_movement_physics():
    """Example 3: Movement with acceleration and friction"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Movement Physics (Acceleration + Friction)")
    print("="*70)
    
    physics = PhysicsMathEngine()
    
    # Different surface types
    surfaces = ['ice', 'normal', 'mud', 'sticky']
    
    for surface in surfaces:
        movement = physics.calculate_movement_physics(
            max_speed=10.0,
            acceleration_time=0.3,
            surface_type=surface
        )
        
        print(f"\n🏃 {surface.upper()} Surface:")
        
        # Acceleration phase
        accel_curve = movement['acceleration_curve']
        print(f"   Acceleration (first 10 frames):")
        for i in range(min(10, len(accel_curve))):
            print(f"      Frame {i}: speed = {accel_curve[i]:.2f}")
        
        # Friction phase
        friction_curve = movement['friction_curve']
        print(f"   Friction decay (first 10 frames):")
        for i in range(min(10, len(friction_curve))):
            print(f"      Frame {i}: speed = {friction_curve[i]:.2f}")
        
        # Time to stop
        frames_to_stop = len(friction_curve)
        print(f"   ⏱️  Time to stop: {frames_to_stop} frames ({frames_to_stop/60:.2f}s)")


def example_4_bsp_dungeon():
    """Example 4: BSP dungeon generation"""
    print("\n" + "="*70)
    print("EXAMPLE 4: BSP Dungeon Generation")
    print("="*70)
    
    physics = PhysicsMathEngine()
    
    # Generate dungeon
    dungeon = physics.generate_bsp_dungeon(
        width=100,
        height=100,
        split_iterations=4,
        min_room_size=5.0
    )
    
    rooms = dungeon['rooms']
    
    print(f"\n🏰 Generated Dungeon:")
    print(f"   Map Size: 100x100")
    print(f"   Rooms: {len(rooms)}")
    print(f"   Collision-Free: {dungeon['collision_free']}")
    
    print(f"\n📍 Room Details:")
    for i, room in enumerate(rooms[:10]):  # Show first 10
        center = room.center
        print(f"   Room {i+1}: "
              f"center=({center.x:.1f}, {center.y:.1f}) "
              f"size={room.width:.1f}x{room.height:.1f}")
    
    if len(rooms) > 10:
        print(f"   ... and {len(rooms) - 10} more rooms")
    
    # Room connections
    connections = physics.find_room_connections(rooms, max_distance=50.0)
    print(f"\n🔗 Corridors: {len(connections)} connections found")
    
    # Show ASCII map
    print(f"\n🗺️  ASCII Map:")
    map_grid = [['.' for _ in range(100)] for _ in range(100)]
    
    for room in rooms:
        min_x = int(room.min.x)
        min_y = int(room.min.y)
        max_x = int(room.max.x)
        max_y = int(room.max.y)
        
        for y in range(max(0, min_y), min(100, max_y)):
            for x in range(max(0, min_x), min(100, max_x)):
                map_grid[y][x] = '#'
    
    # Print map (scaled down)
    print("   " + "-" * 50)
    for y in range(0, 100, 2):
        row = '   |'
        for x in range(0, 100, 2):
            row += map_grid[y][x]
        row += '|'
        print(row)
    print("   " + "-" * 50)
    print("   (Scaled: 50x50, # = room, . = empty)")


def example_5_collision_detection():
    """Example 5: Collision detection"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Collision Detection")
    print("="*70)
    
    physics = PhysicsMathEngine()
    
    # Create some rooms
    room1 = AABB(Vector2D(10, 10), Vector2D(20, 20))
    room2 = AABB(Vector2D(15, 15), Vector2D(25, 25))  # Overlaps
    room3 = AABB(Vector2D(30, 30), Vector2D(40, 40))  # No overlap
    
    print(f"\n📦 Room 1: {room1.min} to {room1.max}")
    print(f"📦 Room 2: {room2.min} to {room2.max}")
    print(f"📦 Room 3: {room3.min} to {room3.max}")
    
    # Check overlaps
    overlap_1_2 = physics.check_room_overlap(room1, [room2])
    overlap_1_3 = physics.check_room_overlap(room1, [room3])
    
    print(f"\n🔍 Collision Tests:")
    print(f"   Room 1 overlaps Room 2: {overlap_1_2} ✅")
    print(f"   Room 1 overlaps Room 3: {overlap_1_3} ❌")
    
    # Penetration depth
    from physics_math_intelligence import CollisionDetector
    detector = CollisionDetector()
    
    if overlap_1_2:
        penetration = detector.get_penetration_depth(room1, room2)
        print(f"\n📏 Penetration Depth:")
        print(f"   Separation vector: ({penetration.x:.2f}, {penetration.y:.2f})")
        print(f"   To separate: move Room 1 by this vector")


def example_6_game_design_integration():
    """Example 6: Full integration with game_design_intelligence"""
    print("\n" + "="*70)
    print("EXAMPLE 6: game_design_intelligence Integration")
    print("="*70)
    
    try:
        from game_design_intelligence import GameDesignEngine
        
        engine = GameDesignEngine()
        
        print("\n🎮 GameFeelOptimizer with Physics:")
        
        # Optimize jump
        jump = engine.agents['feel_optimizer'].optimize_jump(
            jump_height=3.5,
            jump_duration=0.7,
            coyote_time=0.1,
            jump_buffer=0.15,
            gravity_multiplier=2.0,
            juice={'particles': True, 'screen_shake': 0.3}
        )
        
        print(f"   Jump feel: {jump.get('jump_feel', 'N/A')}")
        
        if 'physics' in jump:
            physics_data = jump['physics']
            if 'arc' in physics_data:
                arc = physics_data['arc']
                print(f"   Initial velocity: {arc.initial_velocity:.2f}")
                print(f"   Gravity: {arc.gravity:.2f}")
                print(f"   Arc samples: {len(arc.arc_points)}")
        
        # Generate dungeon
        print(f"\n🏰 ProceduralContentGenerator with BSP:")
        
        dungeon = engine.agents['procedural_generator'].generate_roguelike_dungeon(
            seed=42,
            algorithm="bsp",
            size=(100, 100),
            room_count=15
        )
        
        print(f"   Algorithm: {dungeon.get('algorithm', 'N/A')}")
        print(f"   Rooms: {dungeon.get('room_count', 'N/A')}")
        print(f"   Collision-free: {dungeon.get('collision_free', 'N/A')}")
        
        if 'rooms' in dungeon:
            print(f"   First room: {dungeon['rooms'][0]}")
        
    except ImportError:
        print("\n⚠️  game_design_intelligence not found")
        print("   This example requires game_design_intelligence module")
        print("   Physics module works standalone (see other examples)")


def example_7_dash_and_knockback():
    """Example 7: Dash and knockback physics"""
    print("\n" + "="*70)
    print("EXAMPLE 7: Dash & Knockback Physics")
    print("="*70)
    
    physics = PhysicsMathEngine()
    
    # Dash
    print(f"\n🏃💨 Dash Physics:")
    dash = physics.calculate_dash_physics(
        dash_distance=10.0,
        dash_duration=0.2
    )
    
    print(f"   Distance: 10 units")
    print(f"   Duration: 0.2s")
    print(f"   Samples: {len(dash)}")
    print(f"   First 5 frames:")
    for i in range(min(5, len(dash))):
        print(f"      Frame {i}: delta = {dash[i]:.3f}")
    
    # Knockback
    print(f"\n💥 Knockback Physics:")
    knockback = physics.calculate_knockback_physics(
        knockback_force=15.0,
        entity_mass=1.0
    )
    
    print(f"   Force: 15.0")
    print(f"   Mass: 1.0")
    print(f"   Samples: {len(knockback)}")
    print(f"   First 5 frames:")
    for i in range(min(5, len(knockback))):
        print(f"      Frame {i}: delta = {knockback[i]:.3f}")


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("MODULE #157: Physics & Mathematics Intelligence")
    print("Integration Examples with game_design_intelligence")
    print("="*70)
    
    examples = [
        example_1_jump_physics,
        example_2_screen_shake,
        example_3_movement_physics,
        example_4_bsp_dungeon,
        example_5_collision_detection,
        example_7_dash_and_knockback,
        example_6_game_design_integration,  # Last (requires game_design_intelligence)
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"\n❌ Error in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*70)
    print("✅ Examples Complete!")
    print("="*70)
    print("\nModule #157 provides:")
    print("  • Real jump physics (parabolic motion)")
    print("  • Physics-based screen shake (damped oscillator)")
    print("  • Movement with acceleration/friction")
    print("  • BSP dungeon generation (collision-free)")
    print("  • Collision detection (AABB, raycasting)")
    print("  • Dash and knockback physics")
    print("\nIntegrates with game_design_intelligence:")
    print("  • GameFeelOptimizer → Real calculations")
    print("  • ProceduralContentGenerator → BSP algorithm")
    print("\n🎮 Build better games with real physics!\n")


if __name__ == "__main__":
    main()
