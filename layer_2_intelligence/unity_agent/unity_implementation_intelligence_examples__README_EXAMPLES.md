# Unity Implementation Intelligence - Examples

Comprehensive examples demonstrating Module #158 capabilities.

## Running Examples

```bash
python examples/example_integration.py
```

## Example 1: Simple 2D Platformer

Generates a basic 2D platformer with jump and combat.

**Input:**
```python
engine.generate_unity_project(
    game_concept="A 2D platformer with jump and basic combat",
    output_path=Path("./output/SimplePlatformer"),
    project_name="SimplePlatformer",
    game_type="2D",
    mechanics=["movement", "jump", "combat"],
    include_physics=True
)
```

**Output:**
```
SimplePlatformer/
├── Assets/
│   ├── Scripts/
│   │   ├── Player/
│   │   │   └── PlayerController.cs       # Movement + jump + combat
│   │   ├── Combat/
│   │   │   └── HealthSystem.cs           # Health + damage
│   │   ├── Managers/
│   │   │   └── GameManager.cs            # Singleton manager
│   │   ├── Data/
│   │   │   └── WeaponData.cs             # ScriptableObject
│   │   └── Utilities/
│   │       └── PhysicsIntegration.cs     # Physics calculations
│   ├── Settings/
│   │   └── InputActions.inputactions     # WASD, Space, Mouse
│   ├── Prefabs/
│   ├── Scenes/
│   └── Art/
│       ├── Sprites/
│       └── Animations/
└── Packages/
    └── manifest.json                      # Input System, 2D packages
```

**Generated Scripts:**
- **PlayerController.cs** (152 lines) - Movement with acceleration, jump physics, attack
- **HealthSystem.cs** (104 lines) - IDamageable interface, UnityEvents
- **WeaponData.cs** (28 lines) - ScriptableObject for weapon stats
- **GameManager.cs** (86 lines) - Singleton with pause, scene loading
- **PhysicsIntegration.cs** (94 lines) - Jump calculations, screen shake, dash

**Complexity:** Medium (24 hours estimated)

---

## Example 2: Procedural Roguelike

Generates a top-down roguelike with procedural generation.

**Input:**
```python
engine.generate_unity_project(
    game_concept="Top-down roguelike dungeon crawler with procedural generation",
    output_path=Path("./output/RogueCrawler"),
    project_name="RogueCrawler",
    game_type="2D",
    mechanics=["movement", "combat", "inventory", "procedural_generation"],
    include_physics=False
)
```

**Additional Scripts:**
- **EnemyAI.cs** - NavMesh patrol/chase/attack FSM
- **InventoryManager.cs** - Singleton inventory system
- **ItemData.cs** - ScriptableObject for items
- **DungeonGenerator.cs** - Procedural dungeon generation (recommended pattern)

**Architecture Recommendations:**
- **Core Pattern:** MonoBehaviour + ScriptableObjects
- **State Management:** Manager singletons
- **Data Architecture:** ScriptableObject data assets

**Recommended Patterns:**
- Singleton managers for global systems
- ScriptableObjects for data
- Object pooling for enemies/projectiles
- Event system for UI updates

---

## Example 3: Component Architecture Analysis

Analyzes component patterns for different game mechanics.

**Output:**
```
=== PLAYER MECHANICS ===

Player Core:
  Pattern: MonoBehaviour
  Components: PlayerController, Rigidbody2D, Animator, SpriteRenderer
  Dependencies: Unity.InputSystem
  Description: Core player GameObject with movement, input, and rendering

Combat System:
  Pattern: MonoBehaviour
  Components: HealthSystem, IDamageable interface
  Dependencies: UnityEngine.Events
  Description: Health, damage, and death handling with events

Weapon Data:
  Pattern: ScriptableObject
  Components: WeaponData
  Dependencies: None
  Description: Data asset for weapon stats

Inventory System:
  Pattern: Singleton Manager
  Components: InventoryManager, ItemData
  Dependencies: None
  Description: Global inventory with ItemData ScriptableObjects

=== ARCHITECTURE RECOMMENDATION (Medium Platformer) ===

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

Genre-Specific:
  physics_important: High-precision 2D physics
  camera_system: Cinemachine for smooth follow
  visual_effects: Particle systems for jumps/dashes
  audio: Dynamic music based on game state

=== COMPLEXITY ESTIMATE ===

Complexity: Medium
Score: 16.0
Estimated Hours: 24
Total Components: 12
Unique Dependencies: 3
Patterns Used: 3
```

---

## Example 4: Integration with game_design_intelligence

Demonstrates seamless integration with Module #156 (game_design_intelligence).

**Workflow:**
1. Design game conceptually using `game_design_intelligence`
2. Convert `GameDesignSchema` → Unity project using `unity_implementation_intelligence`

**Input (GameDesignSchema):**
```python
schema_dict = {
    "game_title": "Shadow Runner",
    "genre": "platformer",
    "mechanics": ["movement", "jump", "dash", "wall_jump", "combat"],
    "rendering": {
        "style": "2D",
        "art_style": "pixel art",
        "camera": "side-scrolling"
    },
    "narrative": {
        "theme": "cyberpunk",
        "story": "Runner escapes dystopian city"
    }
}
```

**Unity Generation:**
```python
result = engine.generate_from_game_design_schema(
    schema_dict=schema_dict,
    output_path=Path("./output/ShadowRunner"),
    project_name="ShadowRunner"
)
```

**Output:**
- Extracts `game_type` from `rendering.style` (2D/3D)
- Extracts `mechanics` list
- Extracts `genre` for architecture recommendations
- Generates Unity project with all mechanics implemented

**Result:**
```python
{
    "project_path": "./output/ShadowRunner",
    "source_schema": {
        "game_title": "Shadow Runner",
        "genre": "platformer",
        "mechanics": ["movement", "jump", "dash", "wall_jump", "combat"],
        "has_procedural": False
    },
    "scripts_generated": 6,
    "mechanics_implemented": ["movement", "jump", "dash", "wall_jump", "combat"],
    "complexity_estimate": {
        "complexity": "High",
        "estimated_hours": 48
    }
}
```

---

## Example 5: 3D Action Game

Generates a third-person 3D action game.

**Input:**
```python
engine.generate_unity_project(
    game_concept="Third-person action game with melee combat and dodge mechanics",
    output_path=Path("./output/ActionGame3D"),
    project_name="ActionGame3D",
    game_type="3D",
    mechanics=["movement", "combat", "dash", "camera_control"],
    include_physics=True
)
```

**3D-Specific Features:**
- **Folder Structure:** Models, Textures instead of Sprites
- **Packages:** Cinemachine, ProBuilder, NavMesh
- **Scripts:** 3D movement with Rigidbody, CharacterController options
- **Camera:** Cinemachine FreeLook camera setup recommended

**Generated Output:**
```
ActionGame3D/
├── Assets/
│   ├── Scripts/
│   │   └── Player/
│   │       └── PlayerController.cs       # 3D movement + combat
│   ├── Art/
│   │   ├── Models/
│   │   │   ├── Characters/
│   │   │   └── Environment/
│   │   └── Textures/
│   ├── Prefabs/
│   └── Scenes/
└── Packages/
    └── manifest.json                      # Cinemachine, ProBuilder
```

**3D-Specific Recommendations:**
- Use CharacterController for player movement (not Rigidbody)
- Cinemachine for third-person camera
- NavMesh for enemy pathfinding
- Ragdoll physics for enemies on death
- LOD (Level of Detail) for performance

---

## Complete Workflow Example

**End-to-End: Concept → Design → Unity Implementation**

```python
from game_design_intelligence import GameDesignEngine
from unity_implementation_intelligence import UnityImplementationEngine
from pathlib import Path

# Step 1: Conceptual Design
gd_engine = GameDesignEngine(llm_provider="anthropic", model="claude-3-5-sonnet-20241022")

design = gd_engine.design_complete_game(
    concept="Metroidvania-style platformer with ability upgrades",
    constraints={
        "platform": "PC",
        "scope": "medium",
        "team_size": 3,
        "timeline": "6 months"
    }
)

print(f"Designed: {design.game_title}")
print(f"Mechanics: {len(design.mechanics)} identified")
print(f"Systems: {len(design.systems)} required")

# Step 2: Unity Implementation
unity_engine = UnityImplementationEngine()

result = unity_engine.generate_from_game_design_schema(
    schema_dict=design.__dict__,
    output_path=Path("./MetroidvaniaGame"),
    project_name=design.game_title.replace(" ", "")
)

print(f"\n✅ Unity Project Generated")
print(f"Path: {result['project_path']}")
print(f"Scripts: {result['scripts_generated']}")
print(f"Complexity: {result['complexity_estimate']['complexity']}")
print(f"Estimated Hours: {result['complexity_estimate']['estimated_hours']}")

# Step 3: Open in Unity
print("\n📂 Next Steps:")
print("1. Open Unity Hub")
print(f"2. Add project from: {result['project_path']}")
print("3. Let Unity import packages (may take 1-2 minutes)")
print("4. Open Sample Scene in Assets/Scenes/")
print("5. Create Player prefab with generated scripts")
print("6. Start building levels!")
```

---

## Output Structure

All generated projects follow this structure:

```
ProjectName/
├── Assets/
│   ├── Scripts/
│   │   ├── Player/              # Player-specific scripts
│   │   │   └── PlayerController.cs
│   │   ├── Enemies/             # Enemy AI scripts
│   │   │   └── EnemyAI.cs
│   │   ├── Combat/              # Combat systems
│   │   │   ├── HealthSystem.cs
│   │   │   └── IDamageable.cs
│   │   ├── UI/                  # UI components
│   │   │   ├── UIManager.cs
│   │   │   └── HealthBar.cs
│   │   ├── Managers/            # Singleton managers
│   │   │   ├── GameManager.cs
│   │   │   ├── AudioManager.cs
│   │   │   └── SaveManager.cs
│   │   ├── Data/                # ScriptableObjects
│   │   │   ├── WeaponData.cs
│   │   │   ├── EnemyData.cs
│   │   │   └── ItemData.cs
│   │   └── Utilities/           # Helper scripts
│   │       └── PhysicsIntegration.cs
│   ├── Prefabs/                 # Reusable GameObjects
│   │   ├── Player/
│   │   ├── Enemies/
│   │   └── UI/
│   ├── Scenes/                  # Game scenes
│   │   ├── MainMenu.unity
│   │   └── GameScene.unity
│   ├── Art/                     # Visual assets
│   │   ├── Sprites/ (2D)
│   │   ├── Models/ (3D)
│   │   ├── Animations/
│   │   └── Materials/
│   ├── Audio/                   # Sound effects, music
│   ├── Settings/                # Project settings
│   │   └── InputActions.inputactions
│   └── Data/                    # ScriptableObject instances
│       ├── Weapons/
│       └── Enemies/
├── Packages/
│   └── manifest.json            # Package dependencies
├── ProjectSettings/
│   └── ProjectVersion.txt       # Unity version
├── .gitignore                   # Unity-specific ignores
└── README.md                    # Project documentation
```

---

## Customization After Generation

### 1. Add Visual Assets

**Sprites (2D):**
```
Assets/Art/Sprites/
├── Characters/
│   └── player_idle.png
│   └── player_run.png
│   └── player_jump.png
├── Enemies/
└── Environment/
```

**Assign to PlayerController:**
1. Select Player GameObject
2. Drag sprites to SpriteRenderer
3. Create Animator Controller with animations

### 2. Configure Input Actions

Open `Assets/Settings/InputActions.inputactions`:
- Add gamepad bindings
- Customize keyboard layout
- Add new actions (e.g., "Interact", "Pause")

### 3. Extend Generated Scripts

**Example: Add double jump to PlayerController.cs**

```csharp
// Add to PlayerController class
[SerializeField] private int maxJumps = 2;
private int jumpsRemaining;

public void OnJump(InputAction.CallbackContext context)
{
    if (context.performed)
    {
        if (jumpsRemaining > 0)
        {
            rb.velocity = new Vector2(rb.velocity.x, 0f); // Reset vertical velocity
            rb.AddForce(Vector2.up * jumpForce, ForceMode2D.Impulse);
            jumpsRemaining--;
        }
    }
}

private void Update()
{
    // Reset jumps when grounded
    if (isGrounded)
    {
        jumpsRemaining = maxJumps;
    }
}
```

### 4. Create ScriptableObject Instances

**Create WeaponData asset:**
1. Right-click in `Assets/Data/Weapons/`
2. Create → Game → Weapons → New Weapon
3. Name: "Sword"
4. Set properties: damage=10, attackSpeed=1.5f

### 5. Build Levels

**2D Platformer:**
- Use Tilemap for platforms
- Place Player prefab
- Add Enemy prefabs with patrol points
- Add collectibles

**3D Game:**
- Use ProBuilder for level geometry
- Place NavMesh surfaces for enemies
- Add Cinemachine cameras
- Configure lighting

---

## Testing Generated Projects

### Quick Test Checklist

**1. Project Opens in Unity 6:**
```
✅ No compilation errors
✅ Input System package imported
✅ All scripts compile
```

**2. Scripts Have Proper Structure:**
```
✅ Namespaces present
✅ Using statements included
✅ SerializedField attributes
✅ XML documentation comments
```

**3. Input Actions Asset Valid:**
```
✅ Actions defined (Move, Jump, Dash, Attack)
✅ Bindings configured (WASD, Space, Shift, Mouse)
✅ Control schemes set up
```

**4. Assembly Definitions Created:**
```
✅ Runtime assembly (main game code)
✅ Editor assembly (editor scripts)
✅ Tests assembly (unit tests)
```

**5. Architecture Follows Best Practices:**
```
✅ Singletons use proper pattern
✅ ScriptableObjects for data
✅ Events for decoupling
✅ Physics in FixedUpdate
```

### Manual Testing Steps

**1. Create Player GameObject:**
```
1. GameObject → 2D Object → Sprite
2. Rename to "Player"
3. Add Component → Scripts → PlayerController
4. Add Component → Physics 2D → Rigidbody 2D (set Gravity Scale = 3)
5. Add Component → Physics 2D → Box Collider 2D
6. Assign sprite in SpriteRenderer
7. Set layer to "Ground Check" for ground detection
```

**2. Create Ground:**
```
1. GameObject → 2D Object → Sprite
2. Scale to platform size
3. Add Component → Physics 2D → Box Collider 2D
4. Set layer to "Ground"
```

**3. Configure Input:**
```
1. Player → Add Component → Player Input
2. Actions: InputActions (drag from Assets/Settings/)
3. Behavior: Invoke Unity Events
4. Wire up events to PlayerController methods
```

**4. Test Movement:**
```
▶️ Press Play
⌨️ WASD: Move left/right
🕹️ Space: Jump
⚡ Shift: Dash
🖱️ Mouse: Attack
```

---

## Performance Optimization

Generated code includes basic optimizations. For production:

### 1. Object Pooling

**For frequently spawned objects (projectiles, enemies):**

```csharp
// Add to GameManager or create PoolManager
public class ObjectPool : MonoBehaviour
{
    [SerializeField] private GameObject prefab;
    [SerializeField] private int poolSize = 20;
    
    private Queue<GameObject> pool = new Queue<GameObject>();
    
    private void Start()
    {
        for (int i = 0; i < poolSize; i++)
        {
            GameObject obj = Instantiate(prefab);
            obj.SetActive(false);
            pool.Enqueue(obj);
        }
    }
    
    public GameObject Get()
    {
        if (pool.Count > 0)
        {
            GameObject obj = pool.Dequeue();
            obj.SetActive(true);
            return obj;
        }
        return Instantiate(prefab);
    }
    
    public void Return(GameObject obj)
    {
        obj.SetActive(false);
        pool.Enqueue(obj);
    }
}
```

### 2. Profiling

Use Unity Profiler (Window → Analysis → Profiler):
- Check CPU usage in Update/FixedUpdate
- Monitor memory allocations
- Identify expensive operations

### 3. Physics Optimization

```csharp
// In ProjectSettings → Physics2D:
- Set Fixed Timestep to 0.02 (50fps physics)
- Enable Auto Sync Transforms
- Configure layer collision matrix (only necessary collisions)
```

---

## Common Issues & Solutions

### Issue 1: Input Not Working

**Symptoms:** Player doesn't respond to WASD/Space input

**Solutions:**
1. Check Player Input component is added
2. Verify InputActions asset is assigned
3. Ensure events are wired to PlayerController methods
4. Check Input System package is installed (Window → Package Manager)

### Issue 2: Player Falls Through Ground

**Symptoms:** Player GameObject falls infinitely

**Solutions:**
1. Add Rigidbody2D to Player (Gravity Scale = 2-3)
2. Add Box Collider 2D to Player
3. Add Box Collider 2D to Ground
4. Verify layers: Player on "Default", Ground on "Ground"
5. Check collision matrix: Physics2D Settings → Layer Collision Matrix

### Issue 3: Compilation Errors

**Symptoms:** Red errors in Console

**Solutions:**
1. Wait for Unity to import packages (1-2 minutes on first open)
2. Check Input System package installed: Window → Package Manager
3. Regenerate .csproj files: Edit → Preferences → External Tools → Regenerate
4. Restart Unity if errors persist

### Issue 4: Physics Feels Wrong

**Symptoms:** Jump too floaty, movement too slow

**Solutions:**
1. Adjust Rigidbody2D Gravity Scale (default 3, try 2-5)
2. Adjust PlayerController.moveSpeed (default 5, try 3-10)
3. Adjust PlayerController.jumpForce (default 12, try 8-15)
4. Use PhysicsIntegration.CalculateJump() for precise control

---

## Next Steps

After running examples:

1. **Explore Generated Code:** Read scripts to understand patterns
2. **Modify for Your Game:** Customize mechanics, add features
3. **Add Visual Assets:** Sprites, models, animations
4. **Build Levels:** Create scenes, prefabs
5. **Iterate:** Test, profile, optimize
6. **Deploy:** Configure build settings, export game

**Documentation:**
- Main README: [unity_implementation_intelligence/README.md](../README.md)
- API Reference: (coming soon)
- Video Tutorials: (coming soon)

**Support:**
- Check generated README.md in each project
- Review Unity documentation: https://docs.unity3d.com/
- Unity forums: https://forum.unity.com/

---

**Module #158 - Transform concepts into playable Unity projects in minutes.** 🚀
