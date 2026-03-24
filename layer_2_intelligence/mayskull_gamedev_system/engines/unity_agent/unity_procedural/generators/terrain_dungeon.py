"""
Unity Procedural Generation - Terrain & Dungeon Generator
Module #179

Generates terrain generation and dungeon creation systems.
"""


class TerrainDungeonGenerator:
    """Generator for terrain and dungeon systems"""
    
    def generate_terrain_generator(self) -> str:
        """
        Generate Procedural Terrain Generator
        
        Creates procedural terrain using noise algorithms
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Procedural Terrain Generator - Creates terrain using noise
/// Part of Module #179: Unity Procedural Generation
/// </summary>
public class ProceduralTerrainGenerator : MonoBehaviour
{
    [Header("Terrain Settings")]
    [SerializeField] private int width = 256;
    [SerializeField] private int height = 256;
    [SerializeField] private float scale = 20f;
    [SerializeField] private float heightMultiplier = 10f;
    
    [Header("Noise Settings")]
    [SerializeField] private int octaves = 4;
    [SerializeField] private float persistence = 0.5f;
    [SerializeField] private float lacunarity = 2f;
    [SerializeField] private int seed = 0;
    [SerializeField] private Vector2 offset = Vector2.zero;
    
    [Header("Biomes")]
    [SerializeField] private List<TerrainBiome> biomes = new List<TerrainBiome>();
    
    [Header("Features")]
    [SerializeField] private bool generateTrees = true;
    [SerializeField] private bool generateRocks = true;
    [SerializeField] private GameObject[] treePrefabs;
    [SerializeField] private GameObject[] rockPrefabs;
    [SerializeField] private float treeSpawnChance = 0.1f;
    [SerializeField] private float rockSpawnChance = 0.05f;
    
    private Terrain terrain;
    private TerrainData terrainData;
    
    [System.Serializable]
    public class TerrainBiome
    {
        public string biomeName;
        public float heightThreshold;
        public Color biomeColor;
        public Texture2D texture;
    }
    
    private void Start()
    {
        GenerateTerrain();
    }
    
    /// <summary>
    /// Generate terrain
    /// </summary>
    public void GenerateTerrain()
    {
        // Get or create terrain
        terrain = GetComponent<Terrain>();
        if (terrain == null)
        {
            terrain = gameObject.AddComponent<Terrain>();
        }
        
        // Create terrain data
        terrainData = new TerrainData();
        terrainData.heightmapResolution = width + 1;
        terrainData.size = new Vector3(width, heightMultiplier, height);
        
        terrain.terrainData = terrainData;
        
        // Generate height map
        GenerateHeightMap();
        
        // Apply textures
        ApplyTextures();
        
        // Generate features
        if (generateTrees)
        {
            GenerateTrees();
        }
        
        if (generateRocks)
        {
            GenerateRocks();
        }
    }
    
    /// <summary>
    /// Generate height map using Perlin noise
    /// </summary>
    private void GenerateHeightMap()
    {
        float[,] heights = new float[width, height];
        
        // Generate random offsets based on seed
        System.Random prng = new System.Random(seed);
        Vector2[] octaveOffsets = new Vector2[octaves];
        
        for (int i = 0; i < octaves; i++)
        {
            float offsetX = prng.Next(-100000, 100000) + offset.x;
            float offsetY = prng.Next(-100000, 100000) + offset.y;
            octaveOffsets[i] = new Vector2(offsetX, offsetY);
        }
        
        float minHeight = float.MaxValue;
        float maxHeight = float.MinValue;
        
        // Generate noise
        for (int y = 0; y < height; y++)
        {
            for (int x = 0; x < width; x++)
            {
                float amplitude = 1f;
                float frequency = 1f;
                float noiseHeight = 0f;
                
                for (int i = 0; i < octaves; i++)
                {
                    float sampleX = x / scale * frequency + octaveOffsets[i].x;
                    float sampleY = y / scale * frequency + octaveOffsets[i].y;
                    
                    float perlinValue = Mathf.PerlinNoise(sampleX, sampleY) * 2 - 1;
                    noiseHeight += perlinValue * amplitude;
                    
                    amplitude *= persistence;
                    frequency *= lacunarity;
                }
                
                heights[x, y] = noiseHeight;
                
                if (noiseHeight > maxHeight)
                {
                    maxHeight = noiseHeight;
                }
                
                if (noiseHeight < minHeight)
                {
                    minHeight = noiseHeight;
                }
            }
        }
        
        // Normalize heights
        for (int y = 0; y < height; y++)
        {
            for (int x = 0; x < width; x++)
            {
                heights[x, y] = Mathf.InverseLerp(minHeight, maxHeight, heights[x, y]);
            }
        }
        
        terrainData.SetHeights(0, 0, heights);
    }
    
    /// <summary>
    /// Apply textures based on height/biomes
    /// </summary>
    private void ApplyTextures()
    {
        if (biomes.Count == 0)
        {
            return;
        }
        
        // Create splatmap
        float[,,] splatmapData = new float[terrainData.alphamapWidth, terrainData.alphamapHeight, biomes.Count];
        
        for (int y = 0; y < terrainData.alphamapHeight; y++)
        {
            for (int x = 0; x < terrainData.alphamapWidth; x++)
            {
                // Get normalized position
                float xNorm = (float)x / terrainData.alphamapWidth;
                float yNorm = (float)y / terrainData.alphamapHeight;
                
                // Get height at this position
                float height = terrainData.GetHeight(
                    Mathf.RoundToInt(yNorm * terrainData.heightmapResolution),
                    Mathf.RoundToInt(xNorm * terrainData.heightmapResolution)
                ) / terrainData.size.y;
                
                // Determine biome based on height
                for (int i = 0; i < biomes.Count; i++)
                {
                    splatmapData[x, y, i] = height >= biomes[i].heightThreshold ? 1f : 0f;
                }
            }
        }
        
        terrainData.SetAlphamaps(0, 0, splatmapData);
    }
    
    /// <summary>
    /// Generate trees
    /// </summary>
    private void GenerateTrees()
    {
        if (treePrefabs == null || treePrefabs.Length == 0)
        {
            return;
        }
        
        List<TreeInstance> trees = new List<TreeInstance>();
        System.Random prng = new System.Random(seed);
        
        for (int x = 0; x < width; x += 5)
        {
            for (int z = 0; z < height; z += 5)
            {
                if (prng.NextDouble() < treeSpawnChance)
                {
                    float xNorm = (float)x / width;
                    float zNorm = (float)z / height;
                    float height = terrainData.GetHeight(x, z) / terrainData.size.y;
                    
                    // Only spawn trees at appropriate heights
                    if (height > 0.3f && height < 0.7f)
                    {
                        TreeInstance tree = new TreeInstance();
                        tree.position = new Vector3(xNorm, height, zNorm);
                        tree.prototypeIndex = prng.Next(0, treePrefabs.Length);
                        tree.widthScale = (float)prng.NextDouble() * 0.5f + 0.75f;
                        tree.heightScale = tree.widthScale;
                        tree.color = Color.white;
                        tree.lightmapColor = Color.white;
                        
                        trees.Add(tree);
                    }
                }
            }
        }
        
        terrainData.treeInstances = trees.ToArray();
    }
    
    /// <summary>
    /// Generate rocks
    /// </summary>
    private void GenerateRocks()
    {
        if (rockPrefabs == null || rockPrefabs.Length == 0)
        {
            return;
        }
        
        System.Random prng = new System.Random(seed + 1);
        
        for (int i = 0; i < width * height * rockSpawnChance / 100f; i++)
        {
            float x = (float)prng.NextDouble() * width;
            float z = (float)prng.NextDouble() * height;
            float y = terrainData.GetHeight((int)x, (int)z);
            
            Vector3 position = new Vector3(x, y, z);
            
            GameObject rock = Instantiate(
                rockPrefabs[prng.Next(0, rockPrefabs.Length)],
                position,
                Quaternion.Euler(0, (float)prng.NextDouble() * 360f, 0),
                transform
            );
            
            float scale = (float)prng.NextDouble() * 0.5f + 0.75f;
            rock.transform.localScale = Vector3.one * scale;
        }
    }
    
    /// <summary>
    /// Regenerate with new seed
    /// </summary>
    public void RegenerateWithNewSeed()
    {
        seed = Random.Range(0, 100000);
        GenerateTerrain();
    }
}
'''
    
    def generate_dungeon_generator(self) -> str:
        """
        Generate Procedural Dungeon Generator
        
        Creates dungeons using BSP and cellular automata
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Procedural Dungeon Generator - Creates dungeons using BSP
/// Part of Module #179: Unity Procedural Generation
/// </summary>
public class ProceduralDungeonGenerator : MonoBehaviour
{
    [Header("Dungeon Settings")]
    [SerializeField] private int dungeonWidth = 100;
    [SerializeField] private int dungeonHeight = 100;
    [SerializeField] private int minRoomSize = 6;
    [SerializeField] private int maxRoomSize = 15;
    [SerializeField] private int maxIterations = 4;
    
    [Header("Tiles")]
    [SerializeField] private GameObject floorPrefab;
    [SerializeField] private GameObject wallPrefab;
    [SerializeField] private GameObject doorPrefab;
    [SerializeField] private GameObject spawnPointPrefab;
    [SerializeField] private GameObject exitPointPrefab;
    
    [Header("Features")]
    [SerializeField] private GameObject[] decorationPrefabs;
    [SerializeField] private GameObject[] enemySpawnPrefabs;
    [SerializeField] private GameObject[] treasurePrefabs;
    [SerializeField] private float decorationChance = 0.1f;
    [SerializeField] private int minEnemySpawns = 5;
    [SerializeField] private int maxEnemySpawns = 15;
    
    [Header("Settings")]
    [SerializeField] private int seed = 0;
    [SerializeField] private float tileSize = 1f;
    
    private int[,] dungeonMap;
    private List<Room> rooms = new List<Room>();
    private List<Corridor> corridors = new List<Corridor>();
    private System.Random random;
    
    private const int TILE_EMPTY = 0;
    private const int TILE_FLOOR = 1;
    private const int TILE_WALL = 2;
    private const int TILE_DOOR = 3;
    
    [System.Serializable]
    public class Room
    {
        public int x, y, width, height;
        public Vector2Int center;
        
        public Room(int x, int y, int width, int height)
        {
            this.x = x;
            this.y = y;
            this.width = width;
            this.height = height;
            center = new Vector2Int(x + width / 2, y + height / 2);
        }
        
        public bool Intersects(Room other)
        {
            return x < other.x + other.width &&
                   x + width > other.x &&
                   y < other.y + other.height &&
                   y + height > other.y;
        }
    }
    
    [System.Serializable]
    public class Corridor
    {
        public Vector2Int start;
        public Vector2Int end;
        
        public Corridor(Vector2Int start, Vector2Int end)
        {
            this.start = start;
            this.end = end;
        }
    }
    
    private void Start()
    {
        GenerateDungeon();
    }
    
    /// <summary>
    /// Generate dungeon
    /// </summary>
    public void GenerateDungeon()
    {
        random = new System.Random(seed);
        dungeonMap = new int[dungeonWidth, dungeonHeight];
        rooms.Clear();
        corridors.Clear();
        
        // Generate rooms using BSP
        GenerateRoomsBSP();
        
        // Connect rooms with corridors
        ConnectRooms();
        
        // Add walls
        AddWalls();
        
        // Build dungeon mesh
        BuildDungeon();
        
        // Place features
        PlaceSpawnPoint();
        PlaceExitPoint();
        PlaceEnemySpawns();
        PlaceTreasures();
        PlaceDecorations();
    }
    
    /// <summary>
    /// Generate rooms using Binary Space Partitioning
    /// </summary>
    private void GenerateRoomsBSP()
    {
        List<Leaf> leaves = new List<Leaf>();
        Leaf root = new Leaf(0, 0, dungeonWidth, dungeonHeight);
        leaves.Add(root);
        
        // Split leaves
        bool didSplit = true;
        int iterations = 0;
        
        while (didSplit && iterations < maxIterations)
        {
            didSplit = false;
            
            for (int i = 0; i < leaves.Count; i++)
            {
                if (leaves[i].child1 == null && leaves[i].child2 == null)
                {
                    if (leaves[i].width > maxRoomSize * 2 || 
                        leaves[i].height > maxRoomSize * 2)
                    {
                        if (leaves[i].Split(random, minRoomSize))
                        {
                            leaves.Add(leaves[i].child1);
                            leaves.Add(leaves[i].child2);
                            didSplit = true;
                        }
                    }
                }
            }
            
            iterations++;
        }
        
        // Create rooms in leaves
        foreach (var leaf in leaves)
        {
            if (leaf.child1 == null && leaf.child2 == null)
            {
                Room room = leaf.CreateRoom(random, minRoomSize, maxRoomSize);
                if (room != null)
                {
                    rooms.Add(room);
                    CarveRoom(room);
                }
            }
        }
    }
    
    /// <summary>
    /// Carve room into dungeon map
    /// </summary>
    private void CarveRoom(Room room)
    {
        for (int x = room.x; x < room.x + room.width; x++)
        {
            for (int y = room.y; y < room.y + room.height; y++)
            {
                if (x >= 0 && x < dungeonWidth && y >= 0 && y < dungeonHeight)
                {
                    dungeonMap[x, y] = TILE_FLOOR;
                }
            }
        }
    }
    
    /// <summary>
    /// Connect rooms with corridors
    /// </summary>
    private void ConnectRooms()
    {
        for (int i = 0; i < rooms.Count - 1; i++)
        {
            Room room1 = rooms[i];
            Room room2 = rooms[i + 1];
            
            Corridor corridor = new Corridor(room1.center, room2.center);
            corridors.Add(corridor);
            
            CarveHorizontalCorridor(room1.center.x, room2.center.x, room1.center.y);
            CarveVerticalCorridor(room1.center.y, room2.center.y, room2.center.x);
        }
    }
    
    /// <summary>
    /// Carve horizontal corridor
    /// </summary>
    private void CarveHorizontalCorridor(int x1, int x2, int y)
    {
        int start = Mathf.Min(x1, x2);
        int end = Mathf.Max(x1, x2);
        
        for (int x = start; x <= end; x++)
        {
            if (x >= 0 && x < dungeonWidth && y >= 0 && y < dungeonHeight)
            {
                dungeonMap[x, y] = TILE_FLOOR;
            }
        }
    }
    
    /// <summary>
    /// Carve vertical corridor
    /// </summary>
    private void CarveVerticalCorridor(int y1, int y2, int x)
    {
        int start = Mathf.Min(y1, y2);
        int end = Mathf.Max(y1, y2);
        
        for (int y = start; y <= end; y++)
        {
            if (x >= 0 && x < dungeonWidth && y >= 0 && y < dungeonHeight)
            {
                dungeonMap[x, y] = TILE_FLOOR;
            }
        }
    }
    
    /// <summary>
    /// Add walls around floors
    /// </summary>
    private void AddWalls()
    {
        for (int x = 0; x < dungeonWidth; x++)
        {
            for (int y = 0; y < dungeonHeight; y++)
            {
                if (dungeonMap[x, y] == TILE_FLOOR)
                {
                    // Check adjacent tiles
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        for (int dy = -1; dy <= 1; dy++)
                        {
                            int nx = x + dx;
                            int ny = y + dy;
                            
                            if (nx >= 0 && nx < dungeonWidth && ny >= 0 && ny < dungeonHeight)
                            {
                                if (dungeonMap[nx, ny] == TILE_EMPTY)
                                {
                                    dungeonMap[nx, ny] = TILE_WALL;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    
    /// <summary>
    /// Build dungeon from map
    /// </summary>
    private void BuildDungeon()
    {
        // Clear existing
        foreach (Transform child in transform)
        {
            Destroy(child.gameObject);
        }
        
        for (int x = 0; x < dungeonWidth; x++)
        {
            for (int y = 0; y < dungeonHeight; y++)
            {
                Vector3 position = new Vector3(x * tileSize, 0, y * tileSize);
                
                switch (dungeonMap[x, y])
                {
                    case TILE_FLOOR:
                        if (floorPrefab != null)
                        {
                            Instantiate(floorPrefab, position, Quaternion.identity, transform);
                        }
                        break;
                        
                    case TILE_WALL:
                        if (wallPrefab != null)
                        {
                            Instantiate(wallPrefab, position, Quaternion.identity, transform);
                        }
                        break;
                        
                    case TILE_DOOR:
                        if (doorPrefab != null)
                        {
                            Instantiate(doorPrefab, position, Quaternion.identity, transform);
                        }
                        break;
                }
            }
        }
    }
    
    /// <summary>
    /// Place spawn point
    /// </summary>
    private void PlaceSpawnPoint()
    {
        if (rooms.Count > 0 && spawnPointPrefab != null)
        {
            Room spawnRoom = rooms[0];
            Vector3 position = new Vector3(
                spawnRoom.center.x * tileSize,
                0.5f,
                spawnRoom.center.y * tileSize
            );
            
            Instantiate(spawnPointPrefab, position, Quaternion.identity, transform);
        }
    }
    
    /// <summary>
    /// Place exit point
    /// </summary>
    private void PlaceExitPoint()
    {
        if (rooms.Count > 0 && exitPointPrefab != null)
        {
            Room exitRoom = rooms[rooms.Count - 1];
            Vector3 position = new Vector3(
                exitRoom.center.x * tileSize,
                0.5f,
                exitRoom.center.y * tileSize
            );
            
            Instantiate(exitPointPrefab, position, Quaternion.identity, transform);
        }
    }
    
    /// <summary>
    /// Place enemy spawns
    /// </summary>
    private void PlaceEnemySpawns()
    {
        if (enemySpawnPrefabs == null || enemySpawnPrefabs.Length == 0)
        {
            return;
        }
        
        int spawnCount = random.Next(minEnemySpawns, maxEnemySpawns);
        
        for (int i = 0; i < spawnCount && i < rooms.Count - 1; i++)
        {
            Room room = rooms[random.Next(1, rooms.Count - 1)];
            Vector3 position = GetRandomPositionInRoom(room);
            
            GameObject enemyPrefab = enemySpawnPrefabs[random.Next(0, enemySpawnPrefabs.Length)];
            Instantiate(enemyPrefab, position, Quaternion.identity, transform);
        }
    }
    
    /// <summary>
    /// Place treasures
    /// </summary>
    private void PlaceTreasures()
    {
        if (treasurePrefabs == null || treasurePrefabs.Length == 0)
        {
            return;
        }
        
        foreach (var room in rooms)
        {
            if (random.NextDouble() < 0.3)
            {
                Vector3 position = GetRandomPositionInRoom(room);
                GameObject treasurePrefab = treasurePrefabs[random.Next(0, treasurePrefabs.Length)];
                Instantiate(treasurePrefab, position, Quaternion.identity, transform);
            }
        }
    }
    
    /// <summary>
    /// Place decorations
    /// </summary>
    private void PlaceDecorations()
    {
        if (decorationPrefabs == null || decorationPrefabs.Length == 0)
        {
            return;
        }
        
        foreach (var room in rooms)
        {
            for (int i = 0; i < room.width * room.height * decorationChance; i++)
            {
                Vector3 position = GetRandomPositionInRoom(room);
                GameObject decoration = decorationPrefabs[random.Next(0, decorationPrefabs.Length)];
                Instantiate(decoration, position, Quaternion.Euler(0, random.Next(0, 360), 0), transform);
            }
        }
    }
    
    /// <summary>
    /// Get random position in room
    /// </summary>
    private Vector3 GetRandomPositionInRoom(Room room)
    {
        int x = random.Next(room.x + 1, room.x + room.width - 1);
        int y = random.Next(room.y + 1, room.y + room.height - 1);
        
        return new Vector3(x * tileSize, 0.5f, y * tileSize);
    }
    
    /// <summary>
    /// Regenerate with new seed
    /// </summary>
    public void RegenerateWithNewSeed()
    {
        seed = Random.Range(0, 100000);
        GenerateDungeon();
    }
}

/// <summary>
/// Leaf - BSP tree leaf for dungeon generation
/// </summary>
public class Leaf
{
    public int x, y, width, height;
    public Leaf child1, child2;
    
    public Leaf(int x, int y, int width, int height)
    {
        this.x = x;
        this.y = y;
        this.width = width;
        this.height = height;
    }
    
    public bool Split(System.Random random, int minSize)
    {
        if (child1 != null || child2 != null)
        {
            return false;
        }
        
        bool splitHorizontal = random.NextDouble() > 0.5;
        
        if (width > height && height / width >= 0.05)
        {
            splitHorizontal = false;
        }
        else if (height > width && width / height >= 0.05)
        {
            splitHorizontal = true;
        }
        
        int max = (splitHorizontal ? height : width) - minSize;
        
        if (max <= minSize)
        {
            return false;
        }
        
        int split = random.Next(minSize, max);
        
        if (splitHorizontal)
        {
            child1 = new Leaf(x, y, width, split);
            child2 = new Leaf(x, y + split, width, height - split);
        }
        else
        {
            child1 = new Leaf(x, y, split, height);
            child2 = new Leaf(x + split, y, width - split, height);
        }
        
        return true;
    }
    
    public ProceduralDungeonGenerator.Room CreateRoom(System.Random random, int minSize, int maxSize)
    {
        int roomWidth = random.Next(minSize, Mathf.Min(maxSize, width - 2));
        int roomHeight = random.Next(minSize, Mathf.Min(maxSize, height - 2));
        int roomX = x + random.Next(1, width - roomWidth - 1);
        int roomY = y + random.Next(1, height - roomHeight - 1);
        
        return new ProceduralDungeonGenerator.Room(roomX, roomY, roomWidth, roomHeight);
    }
}
'''
    
    def generate_all_terrain_dungeon_systems(self) -> dict:
        """Generate all terrain and dungeon systems"""
        return {
            "ProceduralTerrainGenerator.cs": self.generate_terrain_generator(),
            "ProceduralDungeonGenerator.cs": self.generate_dungeon_generator(),
        }
