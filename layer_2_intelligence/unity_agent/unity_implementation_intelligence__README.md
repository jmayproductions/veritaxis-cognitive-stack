# Unity Implementation Intelligence - Module #158

**Transform game designs into Unity C# projects.**

## Overview

Module #158 bridges conceptual game design (from `game_design_intelligence`) with production-ready Unity implementation. Takes high-level game concepts and generates:

- Complete Unity project structure (folders, manifests, assembly definitions)
- C# MonoBehaviour scripts for gameplay mechanics
- ScriptableObjects for data-driven design
- Unity Input System configurations
- Component architecture recommendations

Built from **3 Unity textbooks** (Unity 6, Unity in Action 3rd Ed, Mastering Game Design with Unity 2021).

## Quick Start

```python
from unity_implementation_intelligence import UnityImplementationEngine
from pathlib import Path

# Create engine
engine = UnityImplementationEngine()

# Generate Unity project from concept
result = engine.generate_unity_project(
    game_concept="A 2D platformer with jump, dash, and combat",
    output_path=Path("./output"),
    project_name="MyPlatformer",
    game_type="2D"
)

print(f"Project created: {result['project_path']}")
print(f"Scripts generated: {result['scripts_generated']}")
print(f"Complexity: {result['complexity_estimate']['complexity']}")
```

## Features

### 1. Unity Project Scaffolding

Creates complete Unity project structure:

```
MyProject/
├── Assets/
│   ├── Scripts/           # C# game code
│   │   ├── Player/
│   │   ├── Enemies/
│   │   ├── Combat/
│   │   ├── UI/
│   │   ├── Managers/
│   │   └── Data/
│   ├── Prefabs/          # Reusable GameObjects
│   ├── Scenes/           # Game scenes
│   ├── Art/              # Visual assets
│   ├── Settings/         # Input actions, etc.
│   └── Data/             # ScriptableObjects
├── Packages/
│   └── manifest.json     # Package dependencies
└── ProjectSettings/
```

**Includes:**
- Unity 6 package manifest (Input System, TextMeshPro, etc.)
- Assembly definitions for fast compilation
- .gitignore configured for Unity
- Input Actions asset (keyboard, mouse, gamepad)
- README with setup instructions

### 2. C# Script Generation

Generates Unity MonoBehaviour scripts with modern patterns:

**PlayerController.cs** - Rigidbody2D movement
```csharp
[RequireComponent(typeof(Rigidbody2D), typeof(Animator))]
public class PlayerController : MonoBehaviour
{
    [SerializeField] private float moveSpeed = 5f;
    [SerializeField] private float jumpForce = 12f;
    
    // Uses Unity's new Input System
    public void OnMove(InputAction.CallbackContext context) { }
    public void OnJump(InputAction.CallbackContext context) { }
    public void OnDash(InputAction.CallbackContext context) { }
}
```

**EnemyAI.cs** - NavMesh-based AI
```csharp
[RequireComponent(typeof(NavMeshAgent))]
public class EnemyAI : MonoBehaviour
{
    // State machine: Patrol → Chase → Attack
    private void ChaseState() { }
    private void AttackState() { }
    private IEnumerator PatrolRoutine() { }
}
```

**HealthSystem.cs** - Damage/death handling
```csharp
public interface IDamageable
{
    void TakeDamage(int damage);
    bool IsDead { get; }
}

public class HealthSystem : MonoBehaviour, IDamageable
{
    public UnityEvent<int> OnHealthChanged;
    public UnityEvent OnDeath;
}
```

**ScriptableObjects** - Data-driven design
```csharp
[CreateAssetMenu(fileName = "WeaponData", menuName = "Game/Weapons/New Weapon")]
public class WeaponData : ScriptableObject
{
    public string weaponName;
    public int damage;
    public float attackSpeed;
    public Sprite weaponSprite;
}
```

### 3. Component Architecture Mapping

Maps game mechanics → Unity component patterns:

```python
mapper = ComponentMapper()

# Map player mechanics
mappings = mapper.map_player_mechanics(["movement", "jump", "combat"])
# Returns: [
#   ComponentMapping(mechanic="Player Core", pattern=MONOBEHAVIOUR, components=["PlayerController", "Rigidbody2D"]),
#   ComponentMapping(mechanic="Combat System", pattern=MONOBEHAVIOUR, components=["HealthSystem"]),
#   ComponentMapping(mechanic="Weapon Data", pattern=SCRIPTABLE_OBJECT, components=["WeaponData"])
# ]

# Get architecture recommendations
arch = mapper.recommend_architecture(game_genre="platformer", scope="medium")
# {
#   "core_pattern": "MonoBehaviour + ScriptableObjects",
#   "state_management": "Manager singletons",
#   "recommended_patterns": [
#       "Singleton managers for global systems",
#       "ScriptableObjects for data",
#       "Event system for decoupling"
#   ]
# }
```

**Component Patterns:**
- **MonoBehaviour** - GameObjects with behavior (player, enemies, UI)
- **ScriptableObject** - Data assets (weapons, items, settings)
- **Singleton** - Global managers (GameManager, AudioManager)
- **Pure ECS** - High-performance systems (large-scale simulations)
- **Hybrid ECS** - Mix of MonoBehaviour + DOTS

### 4. Physics Integration

Integrates with `physics_math_intelligence` for real physics:

```csharp
// Generated PhysicsIntegration.cs
public static class PhysicsIntegration
{
    // Calculate jump using kinematic equations
    public static (float initialVelocity, float gravity) CalculateJump(float jumpHeight, float timeToApex)
    {
        float gravity = (2f * jumpHeight) / (timeToApex * timeToApex);
        float initialVelocity = Mathf.Sqrt(2f * gravity * jumpHeight);
        return (initialVelocity, gravity);
    }
    
    // Damped harmonic oscillator for screen shake
    public static List<Vector2> GenerateScreenShake(float amplitude, float frequency, float duration, float decay);
    
    // Eased dash movement
    public static List<float> CalculateDash(float distance, float duration);
}
```

### 5. Input System Configuration

Generates Unity Input Actions asset with bindings:

```json
{
  "name": "PlayerInput",
  "maps": [
    {
      "name": "Gameplay",
      "actions": [
        { "name": "Move", "type": "Value", "expectedControlType": "Vector2" },
        { "name": "Jump", "type": "Button" },
        { "name": "Dash", "type": "Button" },
        { "name": "Attack", "type": "Button" }
      ],
      "bindings": [
        { "path": "2DVector(WASD)", "action": "Move" },
        { "path": "<Keyboard>/space", "action": "Jump" },
        { "path": "<Keyboard>/leftShift", "action": "Dash" },
        { "path": "<Mouse>/leftButton", "action": "Attack" }
      ]
    }
  ]
}
```

## Integration with game_design_intelligence

Seamlessly converts `GameDesignSchema` → Unity project:

```python
from game_design_intelligence import GameDesignEngine
from unity_implementation_intelligence import UnityImplementationEngine

# Design game conceptually
gd_engine = GameDesignEngine(llm_provider="anthropic", model="claude-3-5-sonnet-20241022")
design = gd_engine.design_game(
    concept="Retro platformer with procedural dungeons",
    constraints={"platform": "PC", "team_size": 2}
)

# Convert to Unity implementation
unity_engine = UnityImplementationEngine()
result = unity_engine.generate_from_game_design_schema(
    schema_dict=design.__dict__,
    output_path=Path("./output"),
    project_name="RetroPlatformer"
)

# Result includes:
# - Mechanics from schema → C# scripts
# - Procedural config → DungeonGenerator script
# - Jump mechanics → PlayerController with real physics
# - Combat mechanics → HealthSystem + EnemyAI
```

## Examples

### Example 1: Generate 2D Platformer

```python
from unity_implementation_intelligence import UnityImplementationEngine
from pathlib import Path

engine = UnityImplementationEngine()

result = engine.generate_unity_project(
    game_concept="Celeste-inspired platformer with dash and wall jump",
    output_path=Path("./output"),
    project_name="DashMaster",
    game_type="2D",
    mechanics=["movement", "jump", "dash", "wall_jump"],
    include_physics=True
)

print(f"✅ Project created at: {result['project_path']}")
print(f"📜 Scripts: {', '.join(result['script_files'])}")
print(f"⚙️ Mechanics: {', '.join(result['mechanics_implemented'])}")
print(f"🧮 Complexity: {result['complexity_estimate']['complexity']} ({result['complexity_estimate']['estimated_hours']} hours)")
```

**Output:**
```
✅ Project created at: ./output/DashMaster
📜 Scripts: PlayerController.cs, HealthSystem.cs, EnemyAI.cs, WeaponData.cs, GameManager.cs, PhysicsIntegration.cs
⚙️ Mechanics: movement, jump, dash, wall_jump
🧮 Complexity: Medium (24 hours)
```

### Example 2: Generate from Existing Design

```python
from game_design_intelligence import GameDesignEngine
from unity_implementation_intelligence import UnityImplementationEngine
from pathlib import Path

# Step 1: Design game
gd = GameDesignEngine(llm_provider="anthropic", model="claude-3-5-sonnet-20241022")
design = gd.design_complete_game(
    concept="Roguelike dungeon crawler",
    constraints={"platform": "PC", "scope": "medium"}
)

# Step 2: Generate Unity project
unity = UnityImplementationEngine()
result = unity.generate_from_game_design_schema(
    schema_dict=design.__dict__,
    output_path=Path("./RogueCrawler"),
    project_name="RogueCrawler"
)

print(f"Source: {result['source_schema']}")
print(f"Procedural: {result['source_schema']['has_procedural']}")
print(f"Components: {result['component_mappings']} mapped")
```

### Example 3: Component Architecture Analysis

```python
from unity_implementation_intelligence.mappers import ComponentMapper

mapper = ComponentMapper()

# Analyze player systems
player_mappings = mapper.map_player_mechanics(["movement", "jump", "combat", "inventory"])

print("\n=== PLAYER COMPONENTS ===")
for mapping in player_mappings:
    print(f"  {mapping.mechanic_name}: {mapping.pattern.value}")
    print(f"    Components: {', '.join(mapping.components)}")
    print(f"    Dependencies: {', '.join(mapping.dependencies) if mapping.dependencies else 'None'}")

# Get architecture recommendation
arch = mapper.recommend_architecture(game_genre="platformer", scope="medium")

print("\n=== ARCHITECTURE RECOMMENDATION ===")
print(f"  Core Pattern: {arch['core_pattern']}")
print(f"  State Management: {arch['state_management']}")
print(f"  Data Architecture: {arch['data_architecture']}")
print("\n  Recommended Patterns:")
for pattern in arch['recommended_patterns']:
    print(f"    • {pattern}")

# Estimate complexity
complexity = mapper.estimate_complexity(player_mappings)

print("\n=== COMPLEXITY ESTIMATE ===")
print(f"  Complexity: {complexity['complexity']}")
print(f"  Score: {complexity['score']:.1f}")
print(f"  Estimated Hours: {complexity['estimated_hours']}")
print(f"  Total Components: {complexity['total_components']}")
print(f"  Patterns Used: {complexity['patterns_used']}")
```

**Output:**
```
=== PLAYER COMPONENTS ===
  Player Core: MonoBehaviour
    Components: PlayerController, Rigidbody2D, Animator, SpriteRenderer
    Dependencies: Unity.InputSystem
  Combat System: MonoBehaviour
    Components: HealthSystem, IDamageable interface
    Dependencies: UnityEngine.Events
  Weapon Data: ScriptableObject
    Components: WeaponData
    Dependencies: None
  Inventory System: Singleton Manager
    Components: InventoryManager
    Dependencies: None
  Item Data: ScriptableObject
    Components: ItemData
    Dependencies: None

=== ARCHITECTURE RECOMMENDATION ===
  Core Pattern: MonoBehaviour + ScriptableObjects
  State Management: Manager singletons
  Data Architecture: ScriptableObject data assets
  
  Recommended Patterns:
    • Singleton managers for global systems
    • ScriptableObjects for data
    • Event system for decoupling
    • Object pooling for performance
    • Physics-based movement
    • Particle system for juice

=== COMPLEXITY ESTIMATE ===
  Complexity: Medium
  Score: 13.0
  Estimated Hours: 24
  Total Components: 10
  Patterns Used: 3
```

## Use Cases

### 1. Rapid Prototyping
Generate playable Unity prototypes from concepts in minutes instead of hours.

### 2. Team Onboarding
Provide new Unity developers with properly structured projects and best-practice code.

### 3. Design → Implementation Pipeline
Seamlessly convert game design documents (from game_design_intelligence) into Unity implementations.

### 4. Architecture Guidance
Get architecture recommendations for specific game genres and scopes.

### 5. Physics-Accurate Mechanics
Integrate real physics calculations (from physics_math_intelligence) into Unity gameplay.

## Architecture Patterns

Module #158 recommends patterns based on project scope:

**Small Projects (<5 scripts):**
- Simple MonoBehaviour components
- Inspector-configured values
- Minimal abstraction

**Medium Projects (5-20 scripts):**
- MonoBehaviour + ScriptableObjects
- Singleton managers (GameManager, AudioManager)
- Event-driven communication
- Data-driven design with ScriptableObjects

**Large Projects (20+ scripts):**
- Hybrid ECS + MonoBehaviour
- Service locator pattern
- Addressables for asset management
- Command pattern for undo/redo
- State machines for complex AI

## Technical Details

**Unity Version:** 6000.0.0f1 (Unity 6 LTS)

**Default Packages:**
- Input System 1.8.2
- TextMeshPro 3.2.0-pre.9
- 2D Feature Set 2.0.0 (for 2D projects)
- Cinemachine 2.10.1 (for 3D projects)
- Visual Studio Editor 2.0.22

**Assembly Definitions:**
- `ProjectName.Runtime` - Main game code
- `ProjectName.Editor` - Editor scripts
- `ProjectName.Tests` - Unit tests

**C# Features:**
- Nullable reference types
- Pattern matching
- Local functions
- Expression-bodied members
- Unity 2021+ features

## Performance Considerations

**Generated code includes:**
- Object pooling patterns for frequently spawned objects
- Cached component references (GetComponent in Awake)
- FixedUpdate for physics, Update for input
- OnDrawGizmosSelected for debug visualization
- Proper cleanup in OnDestroy

**Optimization tips:**
- Use ScriptableObjects for shared data (avoid duplicates)
- Cache expensive operations
- Use events instead of polling
- Profile with Unity Profiler
- Consider ECS for performance-critical systems (100+ objects)

## Limitations

**Current Scope:**
- Generates code structure, not complete gameplay
- Basic AI patterns (NavMesh patrol/chase/attack)
- Simple inventory systems
- Foundation for expansion

**Not Included:**
- Advanced graphics (shaders, post-processing)
- Multiplayer networking (framework only)
- Complete UI layouts (components only)
- Sound implementation (manager only)
- Build configurations (manual setup needed)

**Unity Knowledge Required:**
- Basic C# programming
- Unity Editor familiarity
- Scene setup and prefab creation
- Component-based architecture

## Integration with Other Modules

**Integrates with:**
1. **game_design_intelligence** - Conceptual game design → Unity implementation
2. **physics_math_intelligence** - Real physics calculations → Unity gameplay
3. **PSYCH_MODULE** (future) - Player psychology → Unity UX patterns

**Provides to:**
- Unity projects ready for asset creation
- Code architecture for rapid iteration
- Best-practice C# implementations

## Value Proposition

**Time Savings:**
- Manual Unity project setup: ~2 hours
- Module #158: <1 minute

**Code Quality:**
- Best practices from 3 Unity textbooks
- Modern C# patterns (Unity 6 compatible)
- Proper component architecture
- Performance-optimized patterns

**Learning Value:**
- Example implementations for study
- Commented code explaining patterns
- Architecture recommendations
- Complexity estimates for planning

## Next Steps After Generation

1. **Open in Unity:** Open the generated project in Unity 6
2. **Create Assets:** Add sprites, sounds, prefabs
3. **Build Scenes:** Assemble GameObjects in scenes
4. **Customize Scripts:** Modify generated code for specific needs
5. **Test:** Use Unity Play Mode to iterate
6. **Build:** Configure build settings and deploy

## Source Material

Built from comprehensive analysis of:
- **Unity 6 Game Development with C#** (Lem Apperson) - Latest Unity 6 features
- **Unity in Action, 3rd Edition** (2023) - Practical Unity development
- **Mastering Game Design with Unity 2021** (Tykoski S.) - Immersive workflows

**Total Knowledge Base:** ~2,000 pages of Unity implementation expertise

---

**Module #158: Unity Implementation Intelligence** - Bridge the gap between game design concepts and Unity production code.
