# Module Integration Guide

## Complete Workflow: Design → Implementation → Multiplayer

This guide shows how Module #160 (Unity Multiplayer Intelligence) integrates with other modules in the Game Development Agent System.

---

## 🎯 The Complete Pipeline

```
┌────────────────────────────────────────────────────────────┐
│  STEP 1: GAME DESIGN (Module #156)                        │
│  game_design_intelligence                                  │
│                                                            │
│  Input: "Create a 2D platformer with combat"              │
│  Output: GameDesignSchema (mechanics, systems, rules)     │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│  STEP 2: UNITY IMPLEMENTATION (Module #158)               │
│  unity_implementation_intelligence                         │
│                                                            │
│  Input: GameDesignSchema from Module #156                 │
│  Output: Complete Unity 6 project (single-player)         │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────┐
│  STEP 3: ADD MULTIPLAYER (Module #160) ◄── YOU ARE HERE   │
│  unity_multiplayer_intelligence                            │
│                                                            │
│  Input: Unity project from Module #158                    │
│  Output: Multiplayer-enabled Unity project                │
└────────────────────────────────────────────────────────────┘
```

---

## 📦 Module Dependencies

### Module #160 Dependencies

**Required:**
- ✅ **Module #158** (Unity Implementation Intelligence)
  - Provides base Unity projects to extend
  - Generates single-player game code
  - Creates project structure

**Optional:**
- 🟡 **Module #156** (Game Design Intelligence)
  - Provides game concepts and mechanics
  - Defines rules and systems
  - Can work standalone without it

**Compatible:**
- ✅ **Module #159** (GameMaker Implementation)
  - Similar architecture, could be extended for GameMaker multiplayer
  - Not currently integrated but follows same patterns

---

## 🔗 Integration Example: Complete Workflow

### Scenario: Build a Multiplayer 2D Platformer

```python
# =============================================================================
# STEP 1: Generate Game Design (Module #156)
# =============================================================================

from game_design_intelligence import GameDesignEngine

design_engine = GameDesignEngine()

game_concept = design_engine.generate_game_design(
    prompt="2D platformer with combat and power-ups",
    genre="platformer",
    target_platform="PC"
)

print(f"✅ Game Design Created: {game_concept.title}")
print(f"   Mechanics: {game_concept.mechanics}")
# Output: ['movement', 'jump', 'double_jump', 'dash', 'punch', 'kick']


# =============================================================================
# STEP 2: Generate Unity Project (Module #158)
# =============================================================================

from unity_implementation_intelligence import UnityImplementationEngine

unity_engine = UnityImplementationEngine()

unity_project = unity_engine.generate_unity_project(
    game_design=game_concept,  # From Module #156
    project_name="PlatformerBrawler",
    unity_version="2022.3"
)

print(f"✅ Unity Project Created: {unity_project['project_path']}")
print(f"   Scripts Generated: {len(unity_project['scripts'])}")
# Output: 8 scripts (PlayerController, CombatSystem, etc.)


# =============================================================================
# STEP 3: Add Multiplayer (Module #160) ◄── THIS MODULE
# =============================================================================

from unity_multiplayer_intelligence import (
    UnityMultiplayerEngine,
    MultiplayerConfig,
    NetworkFramework
)

mp_engine = UnityMultiplayerEngine()

mp_config = MultiplayerConfig(
    framework=NetworkFramework.NETCODE,
    max_players=4,
    enable_lobby=True,
    enable_matchmaking=False,
    sync_rate=0.1,
    enable_lag_compensation=True,
    enable_client_prediction=True
)

mp_project = mp_engine.add_multiplayer_to_project(
    base_project_path=unity_project['project_path'],  # From Module #158
    project_name=unity_project['project_name'],
    config=mp_config,
    mechanics=game_concept.mechanics,  # From Module #156
    has_combat=True
)

print(f"✅ Multiplayer Added: {mp_project['multiplayer_path']}")
print(f"   Network Scripts: {len(mp_project['script_files'])}")
# Output: 6 scripts (NetworkPlayer, LobbyManager, etc.)


# =============================================================================
# RESULT: Complete Multiplayer Game
# =============================================================================

print("\n" + "="*60)
print("🎮 COMPLETE MULTIPLAYER GAME GENERATED!")
print("="*60)
print(f"Project Path: {mp_project['project_path']}")
print(f"Framework: {mp_project['framework']}")
print(f"Max Players: {mp_project['max_players']}")
print(f"Total Scripts: {len(unity_project['scripts']) + len(mp_project['script_files'])}")
print("\nNext Steps:")
print("1. Open in Unity 2022.3+")
print("2. Install Netcode package")
print("3. Setup NetworkManager in scene")
print("4. Build and test!")
```

---

## 🎯 Standalone Usage (Without Module #156/#158)

You can also use Module #160 without other modules:

### Option A: Extend Any Unity Project

```python
from unity_multiplayer_intelligence import UnityMultiplayerEngine, MultiplayerConfig

engine = UnityMultiplayerEngine()

result = engine.add_multiplayer_to_project(
    base_project_path="path/to/existing/unity/project",
    project_name="MyExistingGame",
    config=MultiplayerConfig(max_players=4),
    mechanics=["movement", "jump", "combat"],
    has_combat=True
)
```

### Option B: Generate from Scratch

```python
from unity_multiplayer_intelligence import UnityMultiplayerEngine, MultiplayerConfig

engine = UnityMultiplayerEngine()

result = engine.generate_multiplayer_project(
    output_path="output/folder",
    project_name="NewMultiplayerGame",
    config=MultiplayerConfig(max_players=4),
    game_concept="Top-down shooter",
    mechanics=["movement", "aim", "shoot"]
)
```

---

## 🔄 Data Flow Between Modules

### Module #156 → Module #158

```python
# Module #156 output
GameDesignSchema = {
    "title": "Platformer Brawler",
    "genre": "platformer",
    "mechanics": ["movement", "jump", "dash", "combat"],
    "systems": {
        "combat": {
            "damage_types": ["melee", "projectile"],
            "health_system": "health_bar"
        }
    }
}

# Module #158 uses this to generate Unity project
unity_engine.generate_unity_project(game_design=GameDesignSchema)
```

### Module #158 → Module #160

```python
# Module #158 output
UnityProject = {
    "project_path": "S:/Output/PlatformerBrawler",
    "project_name": "PlatformerBrawler",
    "scripts": [
        "PlayerController.cs",
        "CombatSystem.cs",
        "HealthManager.cs",
        # ... etc
    ],
    "mechanics": ["movement", "jump", "dash", "combat"]
}

# Module #160 extends this with multiplayer
mp_engine.add_multiplayer_to_project(
    base_project_path=UnityProject['project_path'],
    project_name=UnityProject['project_name'],
    mechanics=UnityProject['mechanics']
)
```

---

## 📂 Generated File Structure

### After All 3 Modules

```
PlatformerBrawler/                    ← Root (from Module #158)
├── Assets/
│   ├── Scenes/
│   │   ├── MainMenu.unity
│   │   ├── GameScene.unity
│   │   └── LobbyScene.unity          ← Added by Module #160
│   │
│   ├── Prefabs/
│   │   ├── Player.prefab             ← From Module #158
│   │   └── NetworkPlayer.prefab      ← Added by Module #160
│   │
│   ├── Scripts/
│   │   ├── Player/
│   │   │   ├── PlayerController.cs   ← From Module #158
│   │   │   ├── CombatSystem.cs       ← From Module #158
│   │   │   └── HealthManager.cs      ← From Module #158
│   │   │
│   │   └── Multiplayer/              ← Added by Module #160
│   │       ├── Network/
│   │       │   ├── NetworkPlayer.cs
│   │       │   └── GameNetworkManager.cs
│   │       ├── Lobby/
│   │       │   ├── LobbyManager.cs
│   │       │   └── MatchmakingSystem.cs
│   │       └── Sync/
│   │           ├── NetworkTransformSync.cs
│   │           └── NetworkAnimatorSync.cs
│   │
│   └── Input/
│       └── PlayerInputActions.inputactions  ← From Module #158
│
├── Packages/
│   └── manifest.json                 ← Updated by Module #160
│
└── ProjectSettings/
    └── ProjectSettings.asset         ← From Module #158
```

---

## 🎮 Development Workflow Examples

### Workflow 1: Competitive Multiplayer Game

```python
# 1. Design a competitive game
design = game_design_engine.generate_game_design(
    prompt="Competitive 2D arena brawler with power-ups",
    genre="fighting"
)

# 2. Generate Unity project
unity_project = unity_engine.generate_unity_project(
    game_design=design,
    project_name="ArenaBrawler"
)

# 3. Add competitive multiplayer features
mp_project = mp_engine.add_multiplayer_to_project(
    base_project_path=unity_project['project_path'],
    project_name="ArenaBrawler",
    config=MultiplayerConfig(
        framework=NetworkFramework.NETCODE,
        max_players=8,
        enable_lobby=True,
        enable_matchmaking=True,      # Skill-based matching
        sync_rate=0.05,               # 20/sec for competitive
        enable_lag_compensation=True,
        enable_client_prediction=True
    ),
    mechanics=design.mechanics,
    has_combat=True
)
```

### Workflow 2: Co-op Platformer

```python
# 1. Design a co-op game
design = game_design_engine.generate_game_design(
    prompt="Co-op platformer with puzzle elements",
    genre="platformer"
)

# 2. Generate Unity project
unity_project = unity_engine.generate_unity_project(
    game_design=design,
    project_name="CoopPlatformer"
)

# 3. Add co-op multiplayer
mp_project = mp_engine.add_multiplayer_to_project(
    base_project_path=unity_project['project_path'],
    project_name="CoopPlatformer",
    config=MultiplayerConfig(
        framework=NetworkFramework.PHOTON,  # Easy cloud hosting
        max_players=4,
        enable_lobby=True,
        enable_matchmaking=False,           # Friends-only
        sync_rate=0.1,                      # 10/sec is fine
        enable_client_prediction=False      # Less critical for co-op
    ),
    mechanics=design.mechanics,
    has_combat=False
)
```

### Workflow 3: Rapid Prototyping

```python
# Skip Module #156, go straight to implementation + multiplayer

# 1. Quick Unity project
unity_project = unity_engine.generate_unity_project(
    game_concept="Simple 2D shooter",
    mechanics=["movement", "aim", "shoot"]
)

# 2. Quick multiplayer
mp_project = mp_engine.add_multiplayer_to_project(
    base_project_path=unity_project['project_path'],
    project_name=unity_project['project_name'],
    config=MultiplayerConfig(),  # Use defaults
    mechanics=["movement", "aim", "shoot"],
    has_combat=True
)

# Done! Full multiplayer game in 2 steps.
```

---

## 🔧 Extending Generated Code

### Scenario: Add Custom Networking to Module #158 Scripts

```csharp
// Original PlayerController.cs (from Module #158)
public class PlayerController : MonoBehaviour
{
    private float moveSpeed = 5f;
    
    void Update()
    {
        float horizontal = Input.GetAxis("Horizontal");
        transform.position += Vector3.right * horizontal * moveSpeed * Time.deltaTime;
    }
}

// After Module #160, create NetworkPlayerController.cs that extends it
public class NetworkPlayerController : NetworkPlayer  // From Module #160
{
    private PlayerController localController;  // Original from Module #158
    
    private void Awake()
    {
        localController = GetComponent<PlayerController>();
    }
    
    private void Update()
    {
        if (IsOwner)
        {
            // Use Module #158's local controller
            localController.enabled = true;
        }
        else
        {
            // Disable for remote players
            localController.enabled = false;
        }
    }
}
```

---

## 🎓 Best Practices

### DO ✅

1. **Use Module #156 for complex games**
   - Provides structured game design
   - Ensures consistent mechanics
   - Better for large projects

2. **Use Module #158 first**
   - Creates base Unity project
   - Generates single-player code
   - Easier to test before adding networking

3. **Use Module #160 last**
   - Extends working single-player game
   - Adds networking layer
   - Preserves existing functionality

4. **Test each step**
   - Verify Module #156 design makes sense
   - Test Module #158 Unity project works
   - Then add Module #160 multiplayer

### DON'T ❌

1. **Don't skip Module #158**
   - Module #160 needs a base Unity project
   - Generate with Module #158 first

2. **Don't modify generated files before testing**
   - Test generated code first
   - Then extend/customize
   - Easier to debug issues

3. **Don't mix frameworks**
   - Choose one networking framework
   - Don't use Netcode + Photon + Mirror together
   - Stick with one for consistency

---

## 🚀 Quick Reference

### Complete Workflow (All 3 Modules)

```python
# Import all modules
from game_design_intelligence import GameDesignEngine
from unity_implementation_intelligence import UnityImplementationEngine
from unity_multiplayer_intelligence import UnityMultiplayerEngine, MultiplayerConfig

# Step 1: Design
design = GameDesignEngine().generate_game_design("2D platformer")

# Step 2: Implement
unity = UnityImplementationEngine().generate_unity_project(design, "MyGame")

# Step 3: Multiplayer
mp = UnityMultiplayerEngine().add_multiplayer_to_project(
    base_project_path=unity['project_path'],
    project_name="MyGame",
    config=MultiplayerConfig(max_players=4),
    mechanics=design.mechanics,
    has_combat=True
)

# Done!
```

### Standalone (Module #160 Only)

```python
from unity_multiplayer_intelligence import quick_add_netcode

result = quick_add_netcode(
    base_project_path="existing/unity/project",
    project_name="ExistingGame",
    max_players=4
)
```

---

## 📚 Module Documentation Links

- **Module #156**: [game_design_intelligence/README.md](../game_design_intelligence/README.md)
- **Module #158**: [unity_implementation_intelligence/README.md](../unity_implementation_intelligence/README.md)
- **Module #160**: [README.md](README.md) (this module)

---

## 🤝 Support

For integration issues:
1. Check module-specific READMEs
2. Review QUICKSTART.py examples
3. Test each module separately
4. Then test integration

---

**Integration Status:** ✅ VERIFIED  
**Compatible Modules:** #156, #158, #159  
**Last Updated:** January 2025
