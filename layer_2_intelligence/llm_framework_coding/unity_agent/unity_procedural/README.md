# Unity Procedural Generation - Module #179

Comprehensive procedural generation systems for Unity game development.

## 📦 Overview

Module #179 provides 8 complete procedural generation systems organized into 4 categories:

### **Terrain & Dungeon Systems** (2 systems)
- **ProceduralTerrainGenerator** - Multi-octave Perlin noise terrain with biome system
- **ProceduralDungeonGenerator** - Binary Space Partitioning dungeon generation

### **Mesh & Texture Systems** (2 systems)
- **ProceduralMeshGenerator** - Custom mesh generation (planes, spheres, cylinders, cubes, pyramids, torus)
- **ProceduralTextureGenerator** - Noise-based texture synthesis with multiple patterns

### **Content & Level Systems** (2 systems)
- **ProceduralContentGenerator** - Procedural item/enemy/prop generation with rarity system
- **LevelAssemblySystem** - Complete level assembly combining all procedural elements

## 🚀 Quick Start

### Installation

1. Clone or copy the `unity_procedural` module to your project
2. Install Python dependencies (if generating from Python):
```bash
pip install -r requirements.txt  # If needed for custom extensions
```

### Generate All Systems

```bash
python procedural_engine.py --generate
```

This creates all 8 C# systems in the `Generated_Procedural_Systems/` directory.

### List Available Systems

```bash
python procedural_engine.py --list
```

## 📚 System Documentation

### 1. ProceduralTerrainGenerator

Generates realistic terrain using multi-octave Perlin noise.

**Features:**
- Multi-octave noise synthesis (4 octaves default)
- Height-based biome system with automatic texturing
- Procedural tree and rock placement
- Seed-based deterministic generation
- Configurable terrain dimensions and scale

**Usage:**
```csharp
// Attach to GameObject
ProceduralTerrainGenerator terrain = GetComponent<ProceduralTerrainGenerator>();

// Configure settings
terrain.width = 256;
terrain.height = 256;
terrain.octaves = 4;
terrain.persistence = 0.5f;
terrain.lacunarity = 2f;

// Generate terrain
terrain.GenerateTerrain();

// Regenerate with new seed
terrain.RegenerateWithNewSeed();
```

**Parameters:**
- `width/height` (int): Terrain dimensions (default: 256x256)
- `scale` (float): Noise scale factor (default: 20f)
- `heightMultiplier` (float): Height multiplier (default: 10f)
- `octaves` (int): Number of noise layers (default: 4)
- `persistence` (float): Amplitude decay per octave (default: 0.5f)
- `lacunarity` (float): Frequency increase per octave (default: 2f)
- `seed` (int): Random seed for deterministic generation
- `biomes` (TerrainBiome[]): Height-based biome definitions

### 2. ProceduralDungeonGenerator

Generates dungeon layouts using Binary Space Partitioning.

**Features:**
- BSP algorithm for non-overlapping rooms
- L-shaped corridor generation
- Automatic wall placement
- Spawn point, exit point, enemy spawns, treasure placement
- Customizable room sizes and iteration depth

**Usage:**
```csharp
ProceduralDungeonGenerator dungeon = GetComponent<ProceduralDungeonGenerator>();

// Configure dungeon
dungeon.dungeonWidth = 100;
dungeon.dungeonHeight = 100;
dungeon.minRoomSize = 6;
dungeon.maxRoomSize = 15;
dungeon.maxIterations = 4;

// Set prefabs
dungeon.floorPrefab = floorPrefab;
dungeon.wallPrefab = wallPrefab;
dungeon.enemySpawnPrefabs = new GameObject[] { goblin, orc, skeleton };

// Generate dungeon
dungeon.GenerateDungeon();
```

**Parameters:**
- `dungeonWidth/Height` (int): Dungeon dimensions (default: 100x100)
- `minRoomSize` (int): Minimum room size (default: 6)
- `maxRoomSize` (int): Maximum room size (default: 15)
- `maxIterations` (int): BSP depth (default: 4)
- `minEnemySpawns/maxEnemySpawns` (int): Enemy count range (default: 5-15)
- `decorationChance` (float): Decoration spawn rate (default: 0.1f)

### 3. ProceduralMeshGenerator

Creates custom 3D meshes procedurally.

**Features:**
- Multiple primitive types (plane, sphere, cylinder, cube, pyramid, torus)
- Configurable resolution and dimensions
- Optional noise displacement for organic variation
- Automatic normal and bounds calculation
- MeshCollider support

**Usage:**
```csharp
ProceduralMeshGenerator meshGen = GetComponent<ProceduralMeshGenerator>();

// Configure mesh
meshGen.meshType = ProceduralMeshGenerator.MeshType.Sphere;
meshGen.sphereRadius = 1f;
meshGen.sphereSegments = 32;
meshGen.sphereRings = 16;

// Apply noise displacement
meshGen.applyNoise = true;
meshGen.noiseScale = 1f;
meshGen.noiseStrength = 0.5f;

// Generate mesh
meshGen.GenerateMesh();
```

**Supported Mesh Types:**
- `Plane` - Subdivided grid mesh
- `Sphere` - UV sphere with rings and segments
- `Cylinder` - Capped cylinder with configurable segments
- `Cube` - Basic cube mesh
- `Pyramid` - 4-sided pyramid
- `Torus` - Donut-shaped mesh

### 4. ProceduralTextureGenerator

Generates textures using noise algorithms and mathematical patterns.

**Features:**
- Multiple pattern types (Perlin noise, cellular, checkerboard, stripes, circles, wood, marble, clouds)
- Multi-octave noise support
- Gradient-based or dual-color coloring
- Cellular/Voronoi patterns with multiple distance metrics
- Texture export to PNG

**Usage:**
```csharp
ProceduralTextureGenerator texGen = GetComponent<ProceduralTextureGenerator>();

// Configure texture
texGen.textureWidth = 512;
texGen.textureHeight = 512;
texGen.patternType = ProceduralTextureGenerator.PatternType.PerlinNoise;

// Noise settings
texGen.noiseScale = 20f;
texGen.octaves = 4;
texGen.persistence = 0.5f;

// Color gradient
texGen.useGradient = true;
texGen.colorGradient = myGradient;

// Generate texture
texGen.GenerateTexture();

// Save to file
texGen.SaveTexture("my_texture");
```

**Pattern Types:**
- `PerlinNoise` - Classic Perlin noise
- `Cellular` - Voronoi/cellular patterns
- `Checkerboard` - Grid pattern
- `Stripes` - Parallel stripes
- `Circles` - Concentric circles
- `Wood` - Wood grain pattern
- `Marble` - Marble veining
- `Clouds` - Cloud-like formations

### 5. ProceduralContentGenerator

Generates game content with rarity system.

**Features:**
- Procedural item generation with stats and effects
- Enemy generation with abilities and rewards
- Prop generation with interaction types
- 5-tier rarity system (Common, Uncommon, Rare, Epic, Legendary)
- Level-based stat scaling
- Loot tables and enemy waves

**Usage:**
```csharp
ProceduralContentGenerator content = GetComponent<ProceduralContentGenerator>();

// Set seed for consistent generation
content.SetSeed(12345);

// Generate random item
var item = content.GenerateItem(level: 5);
Debug.Log($"{item.itemName} - {item.rarity}");
Debug.Log($"Damage: {item.stats["Damage"]}");

// Generate enemy
var enemy = content.GenerateEnemy(level: 5);
Debug.Log($"{enemy.enemyName} - HP: {enemy.health}, Damage: {enemy.damage}");

// Generate loot table
List<ProceduralItem> loot = content.GenerateLootTable(itemCount: 10, level: 5);

// Generate enemy wave
List<ProceduralEnemy> wave = content.GenerateEnemyWave(enemyCount: 8, level: 5);
```

**Rarity Probabilities (configurable):**
- Common: 50%
- Uncommon: 30%
- Rare: 15%
- Epic: 4%
- Legendary: 1%

### 6. LevelAssemblySystem

Combines all procedural systems into complete game levels.

**Features:**
- Multiple level types (OpenWorld, Dungeon, Arena, Maze, Hybrid)
- Automatic enemy and item population
- Difficulty scaling by level number
- Spawn and exit point placement
- Level data tracking and serialization

**Usage:**
```csharp
LevelAssemblySystem levelSystem = GetComponent<LevelAssemblySystem>();

// Configure level
levelSystem.seed = 54321;
levelSystem.levelNumber = 3;
levelSystem.levelType = LevelAssemblySystem.LevelType.Dungeon;

// Set component references
levelSystem.terrainGenerator = terrainGen;
levelSystem.dungeonGenerator = dungeonGen;
levelSystem.contentGenerator = contentGen;

// Set prefabs
levelSystem.playerSpawnPrefab = spawnPoint;
levelSystem.enemyPrefab = enemyPrefab;
levelSystem.itemPrefab = itemPrefab;
levelSystem.exitPrefab = exitPrefab;

// Generate complete level
levelSystem.GenerateLevel();

// Get level data
var levelData = levelSystem.GetLevelData();
Debug.Log($"Level {levelData.levelNumber} - {levelData.enemies.Count} enemies, {levelData.items.Count} items");

// Generate new level with different seed
levelSystem.GenerateNewLevel(newSeed: 99999);
```

**Level Types:**
- `OpenWorld` - Open terrain with scattered content
- `Dungeon` - Interior dungeon with rooms and corridors
- `Arena` - Single large room for combat
- `Maze` - Tight corridors and small rooms
- `Hybrid` - Combination of terrain and dungeon structures

## 🔧 Integration Examples

### Complete Procedural Game Level

```csharp
using UnityEngine;

public class ProceduralGameManager : MonoBehaviour
{
    [SerializeField] private LevelAssemblySystem levelSystem;
    private int currentLevel = 1;
    
    void Start()
    {
        GenerateLevel(currentLevel);
    }
    
    public void GenerateLevel(int levelNumber)
    {
        // Generate unique seed based on level
        int seed = levelNumber * 1000 + System.DateTime.Now.Millisecond;
        
        levelSystem.seed = seed;
        levelSystem.levelNumber = levelNumber;
        levelSystem.levelType = GetLevelType(levelNumber);
        levelSystem.GenerateLevel();
        
        Debug.Log($"Generated Level {levelNumber}");
    }
    
    private LevelAssemblySystem.LevelType GetLevelType(int level)
    {
        // Vary level type based on level number
        switch (level % 5)
        {
            case 0: return LevelAssemblySystem.LevelType.Arena;
            case 1: return LevelAssemblySystem.LevelType.Dungeon;
            case 2: return LevelAssemblySystem.LevelType.OpenWorld;
            case 3: return LevelAssemblySystem.LevelType.Maze;
            default: return LevelAssemblySystem.LevelType.Hybrid;
        }
    }
    
    public void NextLevel()
    {
        currentLevel++;
        GenerateLevel(currentLevel);
    }
}
```

### Custom Mesh with Texture

```csharp
public class ProceduralObject : MonoBehaviour
{
    void Start()
    {
        // Generate custom mesh
        var meshGen = gameObject.AddComponent<ProceduralMeshGenerator>();
        meshGen.meshType = ProceduralMeshGenerator.MeshType.Sphere;
        meshGen.applyNoise = true;
        meshGen.noiseStrength = 0.3f;
        meshGen.GenerateMesh();
        
        // Generate custom texture
        var texGen = gameObject.AddComponent<ProceduralTextureGenerator>();
        texGen.patternType = ProceduralTextureGenerator.PatternType.Marble;
        texGen.targetRenderer = GetComponent<Renderer>();
        texGen.GenerateTexture();
    }
}
```

### Procedural Loot System

```csharp
public class LootChest : MonoBehaviour
{
    [SerializeField] private ProceduralContentGenerator contentGen;
    [SerializeField] private int lootLevel = 1;
    [SerializeField] private int itemCount = 5;
    
    public void OpenChest()
    {
        var loot = contentGen.GenerateLootTable(itemCount, lootLevel);
        
        foreach (var item in loot)
        {
            Debug.Log($"Found: {item.itemName} ({item.rarity})");
            // Add to player inventory
        }
    }
}
```

## 🎮 Advanced Usage

### Terrain with Custom Biomes

```csharp
ProceduralTerrainGenerator terrain = GetComponent<ProceduralTerrainGenerator>();

// Define custom biomes
terrain.biomes = new TerrainBiome[]
{
    new TerrainBiome { biomeName = "Water", heightThreshold = 0.3f, biomeColor = Color.blue },
    new TerrainBiome { biomeName = "Beach", heightThreshold = 0.4f, biomeColor = Color.yellow },
    new TerrainBiome { biomeName = "Grass", heightThreshold = 0.6f, biomeColor = Color.green },
    new TerrainBiome { biomeName = "Forest", heightThreshold = 0.75f, biomeColor = new Color(0, 0.5f, 0) },
    new TerrainBiome { biomeName = "Mountain", heightThreshold = 0.9f, biomeColor = Color.gray },
    new TerrainBiome { biomeName = "Snow", heightThreshold = 1.0f, biomeColor = Color.white }
};

terrain.GenerateTerrain();
```

### Dungeon with Custom Layout

```csharp
// Tight corridors for horror game
dungeon.minRoomSize = 4;
dungeon.maxRoomSize = 8;
dungeon.maxIterations = 5;
dungeon.minEnemySpawns = 15;
dungeon.maxEnemySpawns = 30;

// OR large open rooms for action game
dungeon.minRoomSize = 15;
dungeon.maxRoomSize = 25;
dungeon.maxIterations = 2;
dungeon.decorationChance = 0.3f;
```

## 📋 System Requirements

- Unity 2019.4 or later
- C# 7.3 or later
- Python 3.7+ (for generation scripts only)

## 🔍 Module Statistics

- **Total Systems**: 8 Unity C# systems
- **Total Lines**: ~4,300 lines of C# code
- **Generator Files**: 4 Python generators
- **Categories**: 3 system categories
- **Algorithms**: Perlin noise, BSP, Voronoi, parametric mesh generation

## 📝 Notes

- All systems use seed-based generation for deterministic results
- Systems are designed to work independently or together
- Memory efficient - meshes and textures generated on-demand
- Extensible architecture for custom generators

## 🎯 Use Cases

- **Roguelike Games** - Generate unique dungeons every playthrough
- **Open World Games** - Create vast procedural terrains
- **RPGs** - Generate loot and enemies with balanced stats
- **Sandbox Games** - Provide tools for procedural content creation
- **Prototyping** - Quickly create placeholder content for testing

## ⚙️ Performance Tips

1. **Terrain Generation**: Use lower resolution (128x128) for mobile
2. **Dungeon Generation**: Limit maxIterations to 4-5 for performance
3. **Mesh Generation**: Cache generated meshes, don't regenerate every frame
4. **Texture Generation**: Generate at lower resolution (256x256) and use mipmaps
5. **Content Generation**: Pre-generate content at level load, not during gameplay

## 🚀 Future Enhancements

Potential additions for future versions:
- Wave Function Collapse algorithm for tile-based generation
- L-System for plant/tree generation
- Spline-based path generation
- Procedural animation systems
- Biome transition smoothing
- Multi-threaded generation

## 📄 License

Part of Unity Modules Collection - Module #179

---

**Module #179: Unity Procedural Generation System** - Build infinite worlds! 🌍
