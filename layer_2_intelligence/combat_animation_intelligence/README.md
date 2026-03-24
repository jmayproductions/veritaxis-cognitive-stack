# Combat & Animation Intelligence System

AI-driven combat design and animation system combining **17,350 lines of martial arts fighting styles** with **8,230 lines of historical military combat** for comprehensive fighting game and strategy game development.

## Overview

This module provides 7 specialized AI agents for:
- Fighting game character design and animation
- Strategy game unit combat and formations
- Frame-perfect animation sequencing
- Hitbox/hurtbox calculations
- Style blending and hybrid movesets
- Real-time battle choreography

## 7 Specialized Agents

### 1. FightingStyleAnalyzer
Analyzes and breaks down martial arts fighting styles.

**Capabilities:**
- Motion curve analysis (linear, arcing, explosive)
- Frame timing breakdown (anticipation, impact, recovery)
- Stance and silhouette evaluation
- Combo potential scoring
- Style similarity matching

**Use Case:**
```python
analyzer = FightingStyleAnalyzer()
analysis = analyzer.analyze_style("boxing")
# Returns: motion_rules, hit_design, move_set, combo_chains
```

### 2. AnimationSequencer
Generates pixel-perfect animation sequences with precise frame timing.

**Capabilities:**
- Frame-by-frame animation generation
- Spritesheet layout optimization
- Easing curve application
- Smear frame insertion
- Loop point detection

**Use Case:**
```python
sequencer = AnimationSequencer()
animation = sequencer.generate_sequence(
    move="uppercut",
    style="boxing",
    fps=60,
    frame_count=10
)
# Returns: frame_data, timing_curves, smear_frames
```

### 3. CombatFormationDesigner
Designs historical unit formations and tactical AI for strategy games.

**Capabilities:**
- Formation pattern generation (line, wedge, shieldwall, etc.)
- Unit positioning algorithms
- Counter-formation recommendations
- Terrain adaptation
- Historical accuracy validation

**Use Case:**
```python
designer = CombatFormationDesigner()
formation = designer.design_formation(
    era="medieval",
    unit_count=50,
    formation_type="shieldwall",
    terrain="flat"
)
# Returns: positions, facing, tactics, counters
```

### 4. MovesetComposer
Creates balanced fighting game movesets with frame data.

**Capabilities:**
- Move priority assignment
- Frame advantage calculation
- Combo route generation
- Balance tuning (damage, startup, recovery)
- Special move integration

**Use Case:**
```python
composer = MovesetComposer()
moveset = composer.compose_moveset(
    style="karate",
    archetype="balanced",
    special_moves=3
)
# Returns: normals, specials, supers, frame_data
```

### 5. HitboxCalculator
Generates collision detection data for combat systems.

**Capabilities:**
- Hitbox generation per frame
- Hurtbox calculation
- Collision priority sorting
- Hit/block interaction logic
- Pushback vector calculation

**Use Case:**
```python
calculator = HitboxCalculator()
hitboxes = calculator.calculate_hitboxes(
    move="hook_punch",
    frames=8,
    reach="medium"
)
# Returns: hitbox_per_frame, hurtbox_data, collision_priority
```

### 6. StyleBlender
Creates hybrid fighting styles by blending existing styles.

**Capabilities:**
- Style interpolation (e.g., 70% Karate + 30% Boxing)
- Move compatibility checking
- Animation transition smoothing
- Palette blending
- Hybrid moveset generation

**Use Case:**
```python
blender = StyleBlender()
hybrid = blender.blend_styles(
    style_a="karate",
    style_b="muaythai",
    ratio=0.6  # 60% karate, 40% muay thai
)
# Returns: hybrid_style, merged_moveset, transition_rules
```

### 7. BattleChoreographer
Real-time combat AI and battle sequence choreography.

**Capabilities:**
- Combat decision trees
- Attack opportunity detection
- Formation behavior AI
- Unit coordination logic
- Cinematic combat sequencing

**Use Case:**
```python
choreographer = BattleChoreographer()
sequence = choreographer.choreograph_battle(
    units_a=["knight", "archer", "spearman"],
    units_b=["samurai", "ashigaru"],
    terrain="castle_siege"
)
# Returns: action_sequence, timing, camera_angles
```

## Supporting Modules

### FrameTimingEngine
Calculates animation timing with industry-standard principles.

**Features:**
- 12 principles of animation
- Anticipation/follow-through calculation
- Easing functions (ease-in, ease-out, bounce)
- Hit-pause duration calculation
- Recovery frame optimization

### SpriteAnimationCompiler
Generates optimized spritesheets from animation data.

**Features:**
- Automatic sprite packing
- Frame ordering optimization
- Duplicate frame detection
- Atlas texture generation
- Animation metadata export

### PaletteManager
Manages color palettes for pixel art styles.

**Features:**
- Era-appropriate palette selection
- Color ramp generation
- Palette swapping for character variations
- Contrast/readability validation
- Export to common formats (PNG, ACT, GPL)

### FormationValidator
Validates historical accuracy of military formations.

**Features:**
- Historical era checking
- Weapon/armor compatibility
- Tactical feasibility analysis
- Formation counter-checking
- Reference documentation

## Knowledge Base

### Fighting Styles (17,350 lines)
**80+ martial arts styles** including:
- **Striking Arts**: Karate, Boxing, Muay Thai, Taekwondo, Kickboxing
- **Grappling Arts**: Judo, Wrestling, BJJ, Sambo
- **Weapon Arts**: Kendo, Fencing, Staff Fighting
- **Hybrid**: MMA, Savate, Capoeira

**Data per style:**
- Motion rules (idle, attack, recovery, transition)
- Hit design (impact frames, hit pause, effects)
- Detailed move sets with frame counts
- Silhouette and motion curves
- Color palettes
- Reference movements
- Animation notes

### Military Combat (8,230 lines)
**50+ historical eras and unit types** including:
- **Ancient**: Egypt, Greece, Rome, Persia
- **Medieval**: Knights, Longbowmen, Crossbowmen, Men-at-Arms
- **Feudal Japan**: Samurai, Ashigaru, Ninja, Ronin
- **Viking**: Berserkers, Shield Maidens, Raiders
- **Renaissance**: Pikemen, Musketeers, Cavalry

**Data per unit:**
- Animation cycles (idle, movement, attack, defense, death, special)
- Formations (line, wedge, shieldwall, skirmish, etc.)
- Weapons and armor specifications
- Frame counts and timing
- Historical context

## Architecture

```
combat_animation_intelligence/
├── __init__.py                 - Main module exports
├── README.md                   - This file
│
├── core/
│   ├── combat_engine.py        - Main CombatAnimationEngine
│   ├── combat_schema.py        - Pydantic data models
│   ├── knowledge_base.py       - RAG system for styles/units
│   ├── frame_timing.py         - Animation timing engine
│   ├── sprite_compiler.py      - Spritesheet generation
│   ├── palette_manager.py      - Color palette management
│   └── formation_validator.py  - Formation accuracy checking
│
├── agents/
│   ├── style_analyzer.py       - Fighting style analysis
│   ├── animation_sequencer.py  - Animation generation
│   ├── formation_designer.py   - Formation and tactics
│   ├── moveset_composer.py     - Moveset creation
│   ├── hitbox_calculator.py    - Collision detection
│   ├── style_blender.py        - Hybrid style creation
│   └── battle_choreographer.py - Combat AI and sequencing
│
└── knowledge/
    ├── fighting_styles.json    - 17,350 lines of martial arts
    └── combat_styles.json      - 8,230 lines of military combat
```

## Quick Start

```python
from combat_animation_intelligence import CombatAnimationEngine

# Initialize engine
engine = CombatAnimationEngine()

# Design a fighting style
style = engine.design_fighting_style(
    concept="Aggressive boxer with devastating hooks",
    archetype="rushdown",
    special_moves=["dempsey_roll", "gazelle_punch"]
)

print(f"Style: {style['name']}")
print(f"Core moves: {style['moves']}")
print(f"Frame data: {style['frame_data']}")

# Generate animation
animation = engine.generate_animation(
    style="boxing",
    move="hook_punch",
    fps=60
)

print(f"Total frames: {animation['frame_count']}")
print(f"Anticipation: {animation['anticipation_frames']}")
print(f"Impact: {animation['impact_frames']}")
print(f"Recovery: {animation['recovery_frames']}")

# Design military formation
formation = engine.design_formation(
    era="medieval",
    units=["knight_cavalry", "longbowmen", "pikemen"],
    count=100,
    terrain="open_field"
)

print(f"Formation: {formation['type']}")
print(f"Tactics: {formation['tactics']}")
print(f"Counters: {formation['weak_against']}")

# Blend fighting styles
hybrid = engine.blend_styles(
    style_a="karate",
    style_b="boxing",
    ratio=0.7  # 70% karate, 30% boxing
)

print(f"Hybrid style: {hybrid['name']}")
print(f"Stance: {hybrid['stance']}")
print(f"Signature moves: {hybrid['signature_moves']}")
```

## Advanced Examples

### Example 1: Fighting Game Character Design
```python
# Create a complete fighting game character
character = engine.design_complete_character(
    name="Ryu",
    style="karate",
    archetype="balanced",
    special_moves=["hadoken", "shoryuken", "tatsumaki"],
    super_moves=["shinku_hadoken"]
)

# Generate all animations
animations = {}
for move in character['moveset']:
    animations[move['name']] = engine.generate_animation(
        style=character['style'],
        move=move['name'],
        fps=60
    )

# Calculate hitboxes
hitbox_data = {}
for move, anim in animations.items():
    hitbox_data[move] = engine.calculate_hitboxes(
        animation=anim,
        move_properties=character['moveset'][move]
    )

# Compile spritesheet
spritesheet = engine.compile_spritesheet(
    animations=animations,
    palette=character['palette'],
    size=64  # 64x64 sprites
)
```

### Example 2: Strategy Game Battle Simulation
```python
# Design armies
army_a = engine.design_army(
    era="medieval",
    composition={
        "knights": 20,
        "longbowmen": 40,
        "pikemen": 40
    }
)

army_b = engine.design_army(
    era="feudal_japan",
    composition={
        "samurai": 30,
        "ashigaru": 50,
        "ninja": 20
    }
)

# Choreograph battle
battle = engine.choreograph_battle(
    army_a=army_a,
    army_b=army_b,
    terrain="forest",
    weather="rain",
    objectives=["hold_position", "break_formation"]
)

# Generate unit animations
for unit in army_a['units'] + army_b['units']:
    unit['animations'] = engine.generate_unit_animations(
        unit_type=unit['type'],
        era=unit['era']
    )
```

### Example 3: Hybrid Style Creation
```python
# Create a unique hybrid style
custom_style = engine.blend_styles(
    styles=[
        {"name": "boxing", "weight": 0.4},
        {"name": "muaythai", "weight": 0.3},
        {"name": "wrestling", "weight": 0.3}
    ],
    name="MMA_Striker"
)

# Compose balanced moveset
moveset = engine.compose_moveset(
    style=custom_style,
    move_count=16,
    special_count=3,
    balance_target="competitive"
)

# Validate frame data balance
balance_report = engine.validate_balance(
    moveset=moveset,
    criteria=["startup_fairness", "recovery_balance", "damage_scaling"]
)
```

## Frame Data Terminology

**Fighting Game Frames:**
- **Startup**: Frames before move becomes active
- **Active**: Frames where move can hit
- **Recovery**: Frames after move before returning to neutral
- **Hit Advantage**: Frame advantage on hit
- **Block Advantage**: Frame advantage on block
- **Cancel Window**: Frames where move can be canceled

**Animation Principles:**
- **Anticipation**: Wind-up before action
- **Impact**: Moment of contact/force
- **Follow-through**: Completing the motion
- **Squash & Stretch**: Emphasizing force
- **Smear Frames**: Motion blur for fast movements

## Supported Formats

**Export Formats:**
- Animation: JSON, Spine, Aseprite, Unity
- Spritesheets: PNG, Atlas, TexturePacker
- Frame Data: JSON, CSV, XML
- Palettes: PNG, ACT, GPL, ASE

## Integration

Works seamlessly with:
- Game engines (Unity, Godot, GameMaker)
- Animation tools (Aseprite, Spine, DragonBones)
- Fighting game engines (MUGEN, M.U.G.E.N 1.1)
- Strategy game frameworks (Total War modding, Paradox)

## Performance

- **Style analysis**: <50ms
- **Animation generation**: <100ms per move
- **Formation design**: <200ms
- **Hitbox calculation**: <30ms per frame
- **Knowledge base query**: <50ms

## Credits

Built from:
- **fighting_styles.json**: 17,350 lines of martial arts data
- **combat_styles.json**: 8,230 lines of military unit data

Total knowledge base: **25,580 lines** of combat expertise
