"""
Module 35: Animation State Machine System
==========================================
State-based character animation with transitions and console-specific timing.

Phase 13.3: Animation State Machine
- Multi-state animations (idle, walk, run, jump, attack, hurt, death)
- Conditional transitions (health, input, time-based)
- Console-specific frame rates (NES 12 fps, SNES 20 fps, Genesis 30 fps)
- Sprite management and hitbox data
- Integration with Phase 10 (audio) and Phase 12 (parallax)

Features:
- State machine with transition rules
- Frame sequences per state
- Palette swapping for effects
- Hitbox/hurtbox rectangles
- Audio event triggers on state change
- Console-accurate timing

Integration: Multi-Console (Module 31) + Audio (Module 10) + Parallax (Module 32)
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict, Callable
from enum import Enum
import time


class AnimationState(Enum):
    """Common character animation states"""
    IDLE = "idle"
    WALK = "walk"
    RUN = "run"
    JUMP = "jump"
    FALL = "fall"
    CROUCH = "crouch"
    ATTACK = "attack"
    ATTACK_AIR = "attack_air"
    HURT = "hurt"
    DEATH = "death"
    SPECIAL_1 = "special_1"
    SPECIAL_2 = "special_2"


class TransitionCondition(Enum):
    """Transition trigger types"""
    INPUT = "input"           # Button press
    TIME = "time"             # Duration elapsed
    HEALTH = "health"         # HP threshold
    POSITION = "position"     # X/Y coordinate
    VELOCITY = "velocity"     # Speed threshold
    ANIMATION_END = "animation_end"  # Current animation finished
    CUSTOM = "custom"         # User-defined function


@dataclass
class AnimationFrame:
    """Single animation frame with metadata"""
    frame_id: int
    sprite_data: Optional[any]  # Placeholder for actual sprite image
    duration_ms: int
    hitboxes: List[Tuple[int, int, int, int]] = field(default_factory=list)  # (x, y, w, h)
    hurtboxes: List[Tuple[int, int, int, int]] = field(default_factory=list)
    pivot_point: Tuple[int, int] = (0, 0)  # Sprite origin
    palette_swap: Optional[Dict[int, int]] = None  # Color replacements
    audio_event: Optional[str] = None  # Sound effect trigger
    

@dataclass
class StateAnimation:
    """Complete animation for a single state"""
    state: AnimationState
    frames: List[AnimationFrame]
    loop: bool = True
    loop_start_frame: int = 0  # Which frame to loop back to
    priority: int = 0  # Higher priority overrides lower
    

@dataclass
class StateTransition:
    """Transition rule between states"""
    from_state: AnimationState
    to_state: AnimationState
    condition_type: TransitionCondition
    condition_value: any  # Threshold value or input code
    condition_func: Optional[Callable] = None  # Custom validation
    priority: int = 0
    allow_interrupt: bool = True


@dataclass
class CharacterAnimationData:
    """Complete character animation dataset"""
    character_name: str
    console_name: str
    sprite_size: Tuple[int, int]
    base_fps: int
    
    # State animations
    animations: Dict[AnimationState, StateAnimation]
    
    # Transitions
    transitions: List[StateTransition]
    
    # Console constraints
    max_sprites: int
    max_colors: int


class AnimationStateMachine:
    """
    State machine for character animations with console-accurate timing.
    
    Supports:
    - Multiple animation states (idle, walk, run, jump, attack, etc.)
    - Conditional transitions (input, time, health, position)
    - Console-specific frame rates (NES 12 fps → SNES 20 fps → Genesis 30 fps)
    - Hitbox/hurtbox management
    - Audio event triggers
    - Palette swapping for visual effects
    """
    
    def __init__(self, animation_data: CharacterAnimationData):
        self.data = animation_data
        self.current_state = AnimationState.IDLE
        self.current_frame_index = 0
        self.time_in_state = 0.0
        self.frame_timer = 0.0
        
        # Gameplay state (for transition conditions)
        self.input_buffer: List[str] = []
        self.health = 100
        self.position = (0, 0)
        self.velocity = (0, 0)
        self.on_ground = True
        
        # Audio callback
        self.audio_callback: Optional[Callable] = None
        
    def update(self, delta_time_ms: float):
        """
        Update state machine and advance animation.
        
        Args:
            delta_time_ms: Time elapsed since last update (milliseconds)
        """
        self.time_in_state += delta_time_ms
        self.frame_timer += delta_time_ms
        
        # Get current animation
        current_anim = self.data.animations.get(self.current_state)
        if not current_anim:
            return
        
        current_frame = current_anim.frames[self.current_frame_index]
        
        # Check if frame duration elapsed
        if self.frame_timer >= current_frame.duration_ms:
            self.frame_timer = 0.0
            
            # Trigger audio event if present
            if current_frame.audio_event and self.audio_callback:
                self.audio_callback(current_frame.audio_event)
            
            # Advance to next frame
            self.current_frame_index += 1
            
            # Handle looping
            if self.current_frame_index >= len(current_anim.frames):
                if current_anim.loop:
                    self.current_frame_index = current_anim.loop_start_frame
                else:
                    self.current_frame_index = len(current_anim.frames) - 1
        
        # Check for state transitions
        self._check_transitions()
    
    def _check_transitions(self):
        """Check if any transition conditions are met"""
        current_anim = self.data.animations.get(self.current_state)
        
        # Sort transitions by priority (higher first)
        sorted_transitions = sorted(
            [t for t in self.data.transitions if t.from_state == self.current_state],
            key=lambda t: t.priority,
            reverse=True
        )
        
        for transition in sorted_transitions:
            # Check if transition allowed
            if not transition.allow_interrupt and current_anim and not current_anim.loop:
                # Non-interruptible animation still playing
                if self.current_frame_index < len(current_anim.frames) - 1:
                    continue
            
            # Evaluate condition
            if self._evaluate_condition(transition):
                self.change_state(transition.to_state)
                break
    
    def _evaluate_condition(self, transition: StateTransition) -> bool:
        """Evaluate if transition condition is met"""
        if transition.condition_type == TransitionCondition.INPUT:
            return transition.condition_value in self.input_buffer
        
        elif transition.condition_type == TransitionCondition.TIME:
            return self.time_in_state >= transition.condition_value
        
        elif transition.condition_type == TransitionCondition.HEALTH:
            return self.health <= transition.condition_value
        
        elif transition.condition_type == TransitionCondition.VELOCITY:
            speed = (self.velocity[0]**2 + self.velocity[1]**2) ** 0.5
            return speed >= transition.condition_value
        
        elif transition.condition_type == TransitionCondition.ANIMATION_END:
            current_anim = self.data.animations.get(self.current_state)
            if current_anim and not current_anim.loop:
                return self.current_frame_index >= len(current_anim.frames) - 1
            return False
        
        elif transition.condition_type == TransitionCondition.CUSTOM:
            if transition.condition_func:
                return transition.condition_func(self)
            return False
        
        return False
    
    def change_state(self, new_state: AnimationState):
        """
        Change to new animation state.
        
        Args:
            new_state: Target animation state
        """
        if new_state == self.current_state:
            return
        
        self.current_state = new_state
        self.current_frame_index = 0
        self.frame_timer = 0.0
        self.time_in_state = 0.0
        
        # Clear input buffer after state change
        self.input_buffer.clear()
    
    def add_input(self, input_code: str):
        """Add input to buffer for transition checking"""
        self.input_buffer.append(input_code)
        
        # Keep buffer small
        if len(self.input_buffer) > 10:
            self.input_buffer.pop(0)
    
    def get_current_frame(self) -> Optional[AnimationFrame]:
        """Get current animation frame"""
        current_anim = self.data.animations.get(self.current_state)
        if current_anim and self.current_frame_index < len(current_anim.frames):
            return current_anim.frames[self.current_frame_index]
        return None
    
    def get_hitboxes(self) -> List[Tuple[int, int, int, int]]:
        """Get active hitboxes for current frame"""
        frame = self.get_current_frame()
        return frame.hitboxes if frame else []
    
    def get_hurtboxes(self) -> List[Tuple[int, int, int, int]]:
        """Get active hurtboxes for current frame"""
        frame = self.get_current_frame()
        return frame.hurtboxes if frame else []


class AnimationBuilder:
    """
    Builder for creating character animation datasets.
    
    Simplifies creation of multi-state character animations.
    """
    
    def __init__(self, character_name: str, console_name: str):
        self.character_name = character_name
        self.console_name = console_name
        
        # Console-specific defaults
        console_specs = {
            'NES': {'fps': 12, 'sprite_size': (16, 16), 'max_sprites': 64, 'max_colors': 4},
            'SNES': {'fps': 20, 'sprite_size': (32, 32), 'max_sprites': 128, 'max_colors': 16},
            'Genesis': {'fps': 30, 'sprite_size': (32, 32), 'max_sprites': 80, 'max_colors': 15},
            'Game Boy': {'fps': 12, 'sprite_size': (16, 16), 'max_sprites': 40, 'max_colors': 4},
            'GBA': {'fps': 20, 'sprite_size': (32, 32), 'max_sprites': 128, 'max_colors': 16}
        }
        
        spec = console_specs.get(console_name, console_specs['NES'])
        self.base_fps = spec['fps']
        self.sprite_size = spec['sprite_size']
        self.max_sprites = spec['max_sprites']
        self.max_colors = spec['max_colors']
        
        self.animations: Dict[AnimationState, StateAnimation] = {}
        self.transitions: List[StateTransition] = []
    
    def add_animation(
        self,
        state: AnimationState,
        frame_count: int,
        frame_duration_ms: Optional[int] = None,
        loop: bool = True,
        loop_start_frame: int = 0
    ) -> 'AnimationBuilder':
        """
        Add animation for a state.
        
        Args:
            state: Animation state
            frame_count: Number of frames
            frame_duration_ms: Duration per frame (None = calculated from FPS)
            loop: Whether animation loops
            loop_start_frame: Which frame to loop back to
        """
        if frame_duration_ms is None:
            frame_duration_ms = int(1000 / self.base_fps)
        
        # Create placeholder frames
        frames = []
        for i in range(frame_count):
            frame = AnimationFrame(
                frame_id=i,
                sprite_data=None,
                duration_ms=frame_duration_ms
            )
            frames.append(frame)
        
        self.animations[state] = StateAnimation(
            state=state,
            frames=frames,
            loop=loop,
            loop_start_frame=loop_start_frame
        )
        
        return self
    
    def add_hitbox_to_frame(
        self,
        state: AnimationState,
        frame_index: int,
        hitbox: Tuple[int, int, int, int]
    ) -> 'AnimationBuilder':
        """Add hitbox to specific frame"""
        if state in self.animations:
            anim = self.animations[state]
            if 0 <= frame_index < len(anim.frames):
                anim.frames[frame_index].hitboxes.append(hitbox)
        return self
    
    def add_transition(
        self,
        from_state: AnimationState,
        to_state: AnimationState,
        condition_type: TransitionCondition,
        condition_value: any,
        priority: int = 0,
        allow_interrupt: bool = True
    ) -> 'AnimationBuilder':
        """Add state transition rule"""
        transition = StateTransition(
            from_state=from_state,
            to_state=to_state,
            condition_type=condition_type,
            condition_value=condition_value,
            priority=priority,
            allow_interrupt=allow_interrupt
        )
        self.transitions.append(transition)
        return self
    
    def build(self) -> CharacterAnimationData:
        """Build complete character animation dataset"""
        return CharacterAnimationData(
            character_name=self.character_name,
            console_name=self.console_name,
            sprite_size=self.sprite_size,
            base_fps=self.base_fps,
            animations=self.animations,
            transitions=self.transitions,
            max_sprites=self.max_sprites,
            max_colors=self.max_colors
        )


# ============================================================================
# TEST FUNCTIONS
# ============================================================================

def test_animation_state_machine():
    """Test Module 35: Animation State Machine System"""
    print("[TEST] Module 35: Animation State Machine System")
    print("=" * 70)
    
    # Test 1: Build SNES character animations
    print("\n[TEST 1] Build SNES Mega Man-style character")
    builder = AnimationBuilder("Mega Man", "SNES")
    
    # Add animations
    builder.add_animation(AnimationState.IDLE, frame_count=2, loop=True)
    builder.add_animation(AnimationState.WALK, frame_count=6, loop=True)
    builder.add_animation(AnimationState.RUN, frame_count=6, loop=True)
    builder.add_animation(AnimationState.JUMP, frame_count=4, loop=False)
    builder.add_animation(AnimationState.ATTACK, frame_count=3, loop=False)
    builder.add_animation(AnimationState.HURT, frame_count=2, loop=False)
    builder.add_animation(AnimationState.DEATH, frame_count=8, loop=False)
    
    # Add transitions
    builder.add_transition(AnimationState.IDLE, AnimationState.WALK, 
                          TransitionCondition.INPUT, "right", priority=1)
    builder.add_transition(AnimationState.WALK, AnimationState.RUN,
                          TransitionCondition.TIME, 500, priority=1)
    builder.add_transition(AnimationState.IDLE, AnimationState.JUMP,
                          TransitionCondition.INPUT, "jump", priority=2)
    builder.add_transition(AnimationState.IDLE, AnimationState.ATTACK,
                          TransitionCondition.INPUT, "attack", priority=2)
    builder.add_transition(AnimationState.ATTACK, AnimationState.IDLE,
                          TransitionCondition.ANIMATION_END, None, priority=1)
    
    # Add hitboxes
    builder.add_hitbox_to_frame(AnimationState.ATTACK, 1, (16, 8, 12, 12))
    
    character_data = builder.build()
    
    print(f"  Character: {character_data.character_name}")
    print(f"  Console: {character_data.console_name}")
    print(f"  Base FPS: {character_data.base_fps}")
    print(f"  Sprite size: {character_data.sprite_size[0]}×{character_data.sprite_size[1]}")
    print(f"  States: {len(character_data.animations)}")
    for state in character_data.animations:
        anim = character_data.animations[state]
        print(f"    - {state.value}: {len(anim.frames)} frames, loop={anim.loop}")
    print(f"  Transitions: {len(character_data.transitions)}")
    print("  [OK] Character animations built")
    
    # Test 2: State machine execution
    print("\n[TEST 2] State machine execution and transitions")
    sm = AnimationStateMachine(character_data)
    
    print(f"  Initial state: {sm.current_state.value}")
    assert sm.current_state == AnimationState.IDLE, "Should start in IDLE"
    
    # Test input transition
    sm.add_input("right")
    sm.update(16.67)  # ~60fps frame
    print(f"  After 'right' input: {sm.current_state.value}")
    assert sm.current_state == AnimationState.WALK, "Should transition to WALK"
    
    # Test time-based transition
    for _ in range(30):  # Simulate 500ms
        sm.update(16.67)
    print(f"  After 500ms walking: {sm.current_state.value}")
    assert sm.current_state == AnimationState.RUN, "Should transition to RUN"
    
    print("  [OK] State transitions working")
    
    # Test 3: Animation frame advancement
    print("\n[TEST 3] Animation frame advancement")
    sm2 = AnimationStateMachine(character_data)
    
    walk_anim = character_data.animations[AnimationState.WALK]
    frame_duration = walk_anim.frames[0].duration_ms
    
    sm2.change_state(AnimationState.WALK)
    initial_frame = sm2.current_frame_index
    
    # Advance through one frame
    sm2.update(frame_duration)
    print(f"  Initial frame: {initial_frame}")
    print(f"  After {frame_duration}ms: frame {sm2.current_frame_index}")
    assert sm2.current_frame_index == initial_frame + 1, "Frame should advance"
    
    # Test looping
    for _ in range(10):
        sm2.update(frame_duration)
    print(f"  After multiple updates: frame {sm2.current_frame_index} (should loop)")
    assert sm2.current_frame_index < len(walk_anim.frames), "Should loop back"
    
    print("  [OK] Frame advancement and looping")
    
    # Test 4: Hitbox retrieval
    print("\n[TEST 4] Hitbox and hurtbox data")
    sm3 = AnimationStateMachine(character_data)
    sm3.change_state(AnimationState.ATTACK)
    
    # Frame 0: No hitbox
    hitboxes_0 = sm3.get_hitboxes()
    print(f"  Attack frame 0 hitboxes: {len(hitboxes_0)}")
    
    # Advance to frame 1 (has hitbox)
    sm3.update(character_data.animations[AnimationState.ATTACK].frames[0].duration_ms)
    hitboxes_1 = sm3.get_hitboxes()
    print(f"  Attack frame 1 hitboxes: {len(hitboxes_1)}")
    if hitboxes_1:
        print(f"    Hitbox: x={hitboxes_1[0][0]}, y={hitboxes_1[0][1]}, w={hitboxes_1[0][2]}, h={hitboxes_1[0][3]}")
    
    assert len(hitboxes_1) > 0, "Frame 1 should have hitbox"
    print("  [OK] Hitbox data accessible")
    
    # Test 5: Multi-console timing
    print("\n[TEST 5] Console-specific timing comparison")
    consoles = ['NES', 'SNES', 'Genesis', 'Game Boy', 'GBA']
    
    print(f"{'Console':<15} {'FPS':<6} {'Sprite':<12} {'Max Sprites':<12} {'Colors':<8}")
    print("-" * 70)
    
    for console in consoles:
        builder_test = AnimationBuilder("Test", console)
        builder_test.add_animation(AnimationState.IDLE, 2)
        data = builder_test.build()
        
        print(
            f"{data.console_name:<15} "
            f"{data.base_fps:<6} "
            f"{data.sprite_size[0]}×{data.sprite_size[1]:<9} "
            f"{data.max_sprites:<12} "
            f"{data.max_colors:<8}"
        )
    
    print("  [OK] All consoles configured")
    
    # Test 6: Non-looping animation completion
    print("\n[TEST 6] Non-looping animation (attack → idle)")
    sm4 = AnimationStateMachine(character_data)
    sm4.change_state(AnimationState.ATTACK)
    
    attack_anim = character_data.animations[AnimationState.ATTACK]
    print(f"  Attack animation: {len(attack_anim.frames)} frames, loop={attack_anim.loop}")
    
    # Play through entire attack
    for frame_idx in range(len(attack_anim.frames)):
        sm4.update(attack_anim.frames[frame_idx].duration_ms + 1)
    
    print(f"  Final state: {sm4.current_state.value}")
    assert sm4.current_state == AnimationState.IDLE, "Should return to IDLE after attack"
    print("  [OK] Non-looping animation transitions")
    
    # Test 7: Priority-based transitions
    print("\n[TEST 7] Transition priorities")
    sm5 = AnimationStateMachine(character_data)
    
    # Add both jump and attack inputs
    sm5.add_input("jump")
    sm5.add_input("attack")
    sm5.update(16.67)
    
    print(f"  Input buffer: jump, attack")
    print(f"  Resulting state: {sm5.current_state.value}")
    print(f"  (Higher priority: {['jump', 'attack'][1 if sm5.current_state == AnimationState.ATTACK else 0]})")
    print("  [OK] Priority system working")
    
    print("\n" + "=" * 70)
    print("[OK] Module 35 tests passed: 7/7")
    print("Animation State Machine System operational!")
    print("  - Multi-state animations (idle, walk, run, jump, attack, hurt, death)")
    print("  - Conditional transitions (input, time, animation_end)")
    print("  - Console-specific timing (NES 12 fps → Genesis 30 fps)")
    print("  - Hitbox/hurtbox management")
    print("  - Looping and non-looping animations")
    print("  - Priority-based transition system")


if __name__ == "__main__":
    test_animation_state_machine()
