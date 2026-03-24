"""
Unity Procedural Generation - Content & Level Generator
Module #179

Generates procedural content and level assembly systems.
"""


class ContentLevelGenerator:
    """Generator for content and level systems"""
    
    def generate_content_generator(self) -> str:
        """
        Generate Procedural Content Generator
        
        Creates game content procedurally (items, enemies, props)
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System;

/// <summary>
/// Procedural Content Generator - Creates game content
/// Part of Module #179: Unity Procedural Generation
/// </summary>
public class ProceduralContentGenerator : MonoBehaviour
{
    [Header("Content Settings")]
    [SerializeField] private int seed = 0;
    
    [Header("Item Generation")]
    [SerializeField] private string[] itemPrefixes = { "Rusty", "Sharp", "Ancient", "Magical", "Cursed" };
    [SerializeField] private string[] itemTypes = { "Sword", "Axe", "Bow", "Shield", "Armor" };
    [SerializeField] private string[] itemSuffixes = { "of Power", "of Fire", "of Ice", "of Lightning", "of Death" };
    
    [Header("Enemy Generation")]
    [SerializeField] private string[] enemyTypes = { "Goblin", "Orc", "Skeleton", "Dragon", "Demon" };
    [SerializeField] private string[] enemyModifiers = { "Lesser", "Greater", "Elite", "Boss", "Legendary" };
    
    [Header("Rarity System")]
    [SerializeField] private float commonChance = 0.5f;
    [SerializeField] private float uncommonChance = 0.3f;
    [SerializeField] private float rareChance = 0.15f;
    [SerializeField] private float epicChance = 0.04f;
    [SerializeField] private float legendaryChance = 0.01f;
    
    public enum Rarity
    {
        Common,
        Uncommon,
        Rare,
        Epic,
        Legendary
    }
    
    public enum ContentType
    {
        Item,
        Enemy,
        Prop
    }
    
    [System.Serializable]
    public class ProceduralItem
    {
        public string itemName;
        public ContentType contentType;
        public Rarity rarity;
        public int level;
        public Dictionary<string, float> stats;
        public List<string> effects;
        public Color itemColor;
        
        public ProceduralItem()
        {
            stats = new Dictionary<string, float>();
            effects = new List<string>();
        }
    }
    
    [System.Serializable]
    public class ProceduralEnemy
    {
        public string enemyName;
        public Rarity tier;
        public int level;
        public float health;
        public float damage;
        public float defense;
        public float speed;
        public List<string> abilities;
        public float experienceReward;
        public float goldReward;
        
        public ProceduralEnemy()
        {
            abilities = new List<string>();
        }
    }
    
    [System.Serializable]
    public class ProceduralProp
    {
        public string propName;
        public Vector3 scale;
        public Color color;
        public bool isInteractable;
        public string interactionType;
    }
    
    private System.Random random;
    
    private void Awake()
    {
        random = new System.Random(seed);
    }
    
    /// <summary>
    /// Generate random item
    /// </summary>
    public ProceduralItem GenerateItem(int level = 1)
    {
        ProceduralItem item = new ProceduralItem
        {
            contentType = ContentType.Item,
            level = level,
            rarity = GenerateRarity(),
        };
        
        // Generate name
        string prefix = itemPrefixes[random.Next(itemPrefixes.Length)];
        string type = itemTypes[random.Next(itemTypes.Length)];
        string suffix = random.Next(100) < 50 ? " " + itemSuffixes[random.Next(itemSuffixes.Length)] : "";
        item.itemName = $"{prefix} {type}{suffix}";
        
        // Generate stats based on rarity and level
        float rarityMultiplier = GetRarityMultiplier(item.rarity);
        
        item.stats["Damage"] = Mathf.Round(level * 10f * rarityMultiplier * (float)(random.NextDouble() * 0.5 + 0.75));
        item.stats["Defense"] = Mathf.Round(level * 5f * rarityMultiplier * (float)(random.NextDouble() * 0.5 + 0.75));
        item.stats["Speed"] = Mathf.Round(level * 2f * rarityMultiplier * (float)(random.NextDouble() * 0.5 + 0.75));
        
        // Generate effects based on rarity
        int effectCount = (int)item.rarity + 1;
        string[] possibleEffects = { "Fire Damage", "Ice Damage", "Lightning Damage", "Poison", "Lifesteal", "Critical Hit", "Armor Penetration" };
        
        for (int i = 0; i < effectCount && i < possibleEffects.Length; i++)
        {
            int effectIndex = random.Next(possibleEffects.Length);
            if (!item.effects.Contains(possibleEffects[effectIndex]))
            {
                item.effects.Add(possibleEffects[effectIndex]);
            }
        }
        
        // Set color based on rarity
        item.itemColor = GetRarityColor(item.rarity);
        
        return item;
    }
    
    /// <summary>
    /// Generate random enemy
    /// </summary>
    public ProceduralEnemy GenerateEnemy(int level = 1)
    {
        ProceduralEnemy enemy = new ProceduralEnemy
        {
            level = level,
            tier = GenerateRarity(),
        };
        
        // Generate name
        string modifier = enemyModifiers[random.Next(enemyModifiers.Length)];
        string type = enemyTypes[random.Next(enemyTypes.Length)];
        enemy.enemyName = $"{modifier} {type}";
        
        // Generate stats based on tier and level
        float tierMultiplier = GetRarityMultiplier(enemy.tier);
        
        enemy.health = Mathf.Round(level * 100f * tierMultiplier);
        enemy.damage = Mathf.Round(level * 15f * tierMultiplier);
        enemy.defense = Mathf.Round(level * 10f * tierMultiplier);
        enemy.speed = Mathf.Round(level * 5f * tierMultiplier * (float)(random.NextDouble() * 0.4 + 0.8));
        
        // Generate abilities based on tier
        int abilityCount = (int)enemy.tier + 1;
        string[] possibleAbilities = { "Charge", "Fireball", "Heal", "Summon", "Enrage", "Shield", "Teleport" };
        
        for (int i = 0; i < abilityCount && i < possibleAbilities.Length; i++)
        {
            int abilityIndex = random.Next(possibleAbilities.Length);
            if (!enemy.abilities.Contains(possibleAbilities[abilityIndex]))
            {
                enemy.abilities.Add(possibleAbilities[abilityIndex]);
            }
        }
        
        // Calculate rewards
        enemy.experienceReward = level * 50f * tierMultiplier;
        enemy.goldReward = level * 25f * tierMultiplier;
        
        return enemy;
    }
    
    /// <summary>
    /// Generate random prop
    /// </summary>
    public ProceduralProp GenerateProp()
    {
        ProceduralProp prop = new ProceduralProp();
        
        string[] propTypes = { "Rock", "Tree", "Bush", "Crate", "Barrel", "Pillar", "Statue" };
        prop.propName = propTypes[random.Next(propTypes.Length)];
        
        // Random scale
        float scaleValue = (float)(random.NextDouble() * 1.5 + 0.5);
        prop.scale = Vector3.one * scaleValue;
        
        // Random color variation
        prop.color = new Color(
            (float)(random.NextDouble() * 0.3 + 0.7),
            (float)(random.NextDouble() * 0.3 + 0.7),
            (float)(random.NextDouble() * 0.3 + 0.7)
        );
        
        // 30% chance to be interactable
        prop.isInteractable = random.Next(100) < 30;
        if (prop.isInteractable)
        {
            string[] interactions = { "Pickup", "Destroy", "Open", "Read", "Use" };
            prop.interactionType = interactions[random.Next(interactions.Length)];
        }
        
        return prop;
    }
    
    /// <summary>
    /// Generate rarity based on chances
    /// </summary>
    private Rarity GenerateRarity()
    {
        double roll = random.NextDouble();
        
        if (roll < legendaryChance)
            return Rarity.Legendary;
        if (roll < legendaryChance + epicChance)
            return Rarity.Epic;
        if (roll < legendaryChance + epicChance + rareChance)
            return Rarity.Rare;
        if (roll < legendaryChance + epicChance + rareChance + uncommonChance)
            return Rarity.Uncommon;
        
        return Rarity.Common;
    }
    
    /// <summary>
    /// Get multiplier based on rarity
    /// </summary>
    private float GetRarityMultiplier(Rarity rarity)
    {
        switch (rarity)
        {
            case Rarity.Common: return 1f;
            case Rarity.Uncommon: return 1.5f;
            case Rarity.Rare: return 2f;
            case Rarity.Epic: return 3f;
            case Rarity.Legendary: return 5f;
            default: return 1f;
        }
    }
    
    /// <summary>
    /// Get color based on rarity
    /// </summary>
    private Color GetRarityColor(Rarity rarity)
    {
        switch (rarity)
        {
            case Rarity.Common: return Color.white;
            case Rarity.Uncommon: return Color.green;
            case Rarity.Rare: return Color.blue;
            case Rarity.Epic: return new Color(0.5f, 0, 0.5f); // Purple
            case Rarity.Legendary: return new Color(1f, 0.5f, 0f); // Orange
            default: return Color.white;
        }
    }
    
    /// <summary>
    /// Generate loot table
    /// </summary>
    public List<ProceduralItem> GenerateLootTable(int itemCount, int level)
    {
        List<ProceduralItem> loot = new List<ProceduralItem>();
        
        for (int i = 0; i < itemCount; i++)
        {
            loot.Add(GenerateItem(level));
        }
        
        return loot;
    }
    
    /// <summary>
    /// Generate enemy wave
    /// </summary>
    public List<ProceduralEnemy> GenerateEnemyWave(int enemyCount, int level)
    {
        List<ProceduralEnemy> wave = new List<ProceduralEnemy>();
        
        for (int i = 0; i < enemyCount; i++)
        {
            wave.Add(GenerateEnemy(level));
        }
        
        return wave;
    }
    
    /// <summary>
    /// Set new seed
    /// </summary>
    public void SetSeed(int newSeed)
    {
        seed = newSeed;
        random = new System.Random(seed);
    }
}
'''
    
    def generate_level_assembler(self) -> str:
        """
        Generate Level Assembly System
        
        Combines procedural systems into complete levels
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Level Assembly System - Combines procedural elements into levels
/// Part of Module #179: Unity Procedural Generation
/// </summary>
public class LevelAssemblySystem : MonoBehaviour
{
    [Header("Level Settings")]
    [SerializeField] private int seed = 0;
    [SerializeField] private int levelNumber = 1;
    [SerializeField] private LevelType levelType = LevelType.Dungeon;
    
    [Header("Component References")]
    [SerializeField] private ProceduralTerrainGenerator terrainGenerator;
    [SerializeField] private ProceduralDungeonGenerator dungeonGenerator;
    [SerializeField] private ProceduralContentGenerator contentGenerator;
    
    [Header("Prefabs")]
    [SerializeField] private GameObject playerSpawnPrefab;
    [SerializeField] private GameObject enemyPrefab;
    [SerializeField] private GameObject itemPrefab;
    [SerializeField] private GameObject exitPrefab;
    
    [Header("Level Parameters")]
    [SerializeField] private int minEnemies = 5;
    [SerializeField] private int maxEnemies = 15;
    [SerializeField] private int minItems = 3;
    [SerializeField] private int maxItems = 8;
    [SerializeField] private float difficultyScaling = 1.2f;
    
    public enum LevelType
    {
        OpenWorld,
        Dungeon,
        Arena,
        Maze,
        Hybrid
    }
    
    [System.Serializable]
    public class LevelData
    {
        public int levelNumber;
        public LevelType type;
        public int seed;
        public Vector3 playerSpawnPosition;
        public Vector3 exitPosition;
        public List<EnemySpawnData> enemies;
        public List<ItemSpawnData> items;
        public float difficulty;
        
        public LevelData()
        {
            enemies = new List<EnemySpawnData>();
            items = new List<ItemSpawnData>();
        }
    }
    
    [System.Serializable]
    public class EnemySpawnData
    {
        public Vector3 position;
        public ProceduralContentGenerator.ProceduralEnemy enemyData;
    }
    
    [System.Serializable]
    public class ItemSpawnData
    {
        public Vector3 position;
        public ProceduralContentGenerator.ProceduralItem itemData;
    }
    
    private LevelData currentLevel;
    private System.Random random;
    
    private void Start()
    {
        random = new System.Random(seed);
        GenerateLevel();
    }
    
    /// <summary>
    /// Generate complete level
    /// </summary>
    public void GenerateLevel()
    {
        currentLevel = new LevelData
        {
            levelNumber = levelNumber,
            type = levelType,
            seed = seed,
            difficulty = CalculateDifficulty()
        };
        
        // Set seed for all generators
        if (terrainGenerator != null)
        {
            terrainGenerator.seed = seed;
        }
        
        if (dungeonGenerator != null)
        {
            dungeonGenerator.seed = seed;
        }
        
        if (contentGenerator != null)
        {
            contentGenerator.SetSeed(seed);
        }
        
        // Generate based on level type
        switch (levelType)
        {
            case LevelType.OpenWorld:
                GenerateOpenWorldLevel();
                break;
            case LevelType.Dungeon:
                GenerateDungeonLevel();
                break;
            case LevelType.Arena:
                GenerateArenaLevel();
                break;
            case LevelType.Maze:
                GenerateMazeLevel();
                break;
            case LevelType.Hybrid:
                GenerateHybridLevel();
                break;
        }
        
        // Populate level with content
        PopulateEnemies();
        PopulateItems();
        PlaceSpawnAndExit();
    }
    
    /// <summary>
    /// Generate open world level
    /// </summary>
    private void GenerateOpenWorldLevel()
    {
        if (terrainGenerator != null)
        {
            terrainGenerator.GenerateTerrain();
        }
    }
    
    /// <summary>
    /// Generate dungeon level
    /// </summary>
    private void GenerateDungeonLevel()
    {
        if (dungeonGenerator != null)
        {
            dungeonGenerator.GenerateDungeon();
        }
    }
    
    /// <summary>
    /// Generate arena level
    /// </summary>
    private void GenerateArenaLevel()
    {
        if (dungeonGenerator != null)
        {
            dungeonGenerator.minRoomSize = 20;
            dungeonGenerator.maxRoomSize = 30;
            dungeonGenerator.maxIterations = 1; // Single large room
            dungeonGenerator.GenerateDungeon();
        }
    }
    
    /// <summary>
    /// Generate maze level
    /// </summary>
    private void GenerateMazeLevel()
    {
        if (dungeonGenerator != null)
        {
            dungeonGenerator.minRoomSize = 3;
            dungeonGenerator.maxRoomSize = 5;
            dungeonGenerator.maxIterations = 6; // More divisions for maze-like structure
            dungeonGenerator.GenerateDungeon();
        }
    }
    
    /// <summary>
    /// Generate hybrid level
    /// </summary>
    private void GenerateHybridLevel()
    {
        // Generate both terrain and dungeon structures
        if (terrainGenerator != null)
        {
            terrainGenerator.GenerateTerrain();
        }
        
        if (dungeonGenerator != null)
        {
            dungeonGenerator.GenerateDungeon();
        }
    }
    
    /// <summary>
    /// Populate level with enemies
    /// </summary>
    private void PopulateEnemies()
    {
        if (contentGenerator == null) return;
        
        int enemyCount = random.Next(minEnemies, maxEnemies + 1);
        int enemyLevel = Mathf.Max(1, Mathf.RoundToInt(levelNumber * difficultyScaling));
        
        for (int i = 0; i < enemyCount; i++)
        {
            Vector3 spawnPosition = GetRandomSpawnPosition();
            var enemyData = contentGenerator.GenerateEnemy(enemyLevel);
            
            currentLevel.enemies.Add(new EnemySpawnData
            {
                position = spawnPosition,
                enemyData = enemyData
            });
            
            // Instantiate enemy
            if (enemyPrefab != null)
            {
                GameObject enemy = Instantiate(enemyPrefab, spawnPosition, Quaternion.identity);
                enemy.name = enemyData.enemyName;
                
                // Apply enemy data to enemy component
                var enemyComponent = enemy.GetComponent<EnemyController>();
                if (enemyComponent != null)
                {
                    ApplyEnemyData(enemyComponent, enemyData);
                }
            }
        }
    }
    
    /// <summary>
    /// Populate level with items
    /// </summary>
    private void PopulateItems()
    {
        if (contentGenerator == null) return;
        
        int itemCount = random.Next(minItems, maxItems + 1);
        int itemLevel = levelNumber;
        
        for (int i = 0; i < itemCount; i++)
        {
            Vector3 spawnPosition = GetRandomSpawnPosition();
            var itemData = contentGenerator.GenerateItem(itemLevel);
            
            currentLevel.items.Add(new ItemSpawnData
            {
                position = spawnPosition,
                itemData = itemData
            });
            
            // Instantiate item
            if (itemPrefab != null)
            {
                GameObject item = Instantiate(itemPrefab, spawnPosition, Quaternion.identity);
                item.name = itemData.itemName;
                
                // Apply item data to item component
                var itemComponent = item.GetComponent<ItemController>();
                if (itemComponent != null)
                {
                    ApplyItemData(itemComponent, itemData);
                }
            }
        }
    }
    
    /// <summary>
    /// Place spawn and exit points
    /// </summary>
    private void PlaceSpawnAndExit()
    {
        // Player spawn
        currentLevel.playerSpawnPosition = GetSpawnPosition();
        if (playerSpawnPrefab != null)
        {
            Instantiate(playerSpawnPrefab, currentLevel.playerSpawnPosition, Quaternion.identity);
        }
        
        // Exit point
        currentLevel.exitPosition = GetExitPosition();
        if (exitPrefab != null)
        {
            Instantiate(exitPrefab, currentLevel.exitPosition, Quaternion.identity);
        }
    }
    
    /// <summary>
    /// Get random spawn position
    /// </summary>
    private Vector3 GetRandomSpawnPosition()
    {
        // Default implementation - override based on level type
        float x = (float)(random.NextDouble() * 50 - 25);
        float z = (float)(random.NextDouble() * 50 - 25);
        return new Vector3(x, 0, z);
    }
    
    /// <summary>
    /// Get spawn position
    /// </summary>
    private Vector3 GetSpawnPosition()
    {
        // Place at safe starting location
        return new Vector3(0, 1, 0);
    }
    
    /// <summary>
    /// Get exit position
    /// </summary>
    private Vector3 GetExitPosition()
    {
        // Place at far end of level
        return new Vector3(40, 1, 40);
    }
    
    /// <summary>
    /// Calculate level difficulty
    /// </summary>
    private float CalculateDifficulty()
    {
        return levelNumber * difficultyScaling;
    }
    
    /// <summary>
    /// Apply enemy data to enemy component
    /// </summary>
    private void ApplyEnemyData(EnemyController enemy, ProceduralContentGenerator.ProceduralEnemy data)
    {
        // This would be implemented in your actual enemy controller
        Debug.Log($"Spawned enemy: {data.enemyName} (Level {data.level})");
    }
    
    /// <summary>
    /// Apply item data to item component
    /// </summary>
    private void ApplyItemData(ItemController item, ProceduralContentGenerator.ProceduralItem data)
    {
        // This would be implemented in your actual item controller
        Debug.Log($"Spawned item: {data.itemName} (Level {data.level}, {data.rarity})");
    }
    
    /// <summary>
    /// Generate new level with new seed
    /// </summary>
    public void GenerateNewLevel(int newSeed)
    {
        seed = newSeed;
        random = new System.Random(seed);
        ClearLevel();
        GenerateLevel();
    }
    
    /// <summary>
    /// Clear current level
    /// </summary>
    private void ClearLevel()
    {
        // Find and destroy all spawned objects
        GameObject[] enemies = GameObject.FindGameObjectsWithTag("Enemy");
        GameObject[] items = GameObject.FindGameObjectsWithTag("Item");
        
        foreach (var enemy in enemies)
        {
            Destroy(enemy);
        }
        
        foreach (var item in items)
        {
            Destroy(item);
        }
    }
    
    /// <summary>
    /// Get current level data
    /// </summary>
    public LevelData GetLevelData() => currentLevel;
}

// Placeholder controller classes (implement in your actual game)
public class EnemyController : MonoBehaviour { }
public class ItemController : MonoBehaviour { }
'''
    
    def generate_all_content_level_systems(self) -> dict:
        """Generate all content and level systems"""
        return {
            "ProceduralContentGenerator.cs": self.generate_content_generator(),
            "LevelAssemblySystem.cs": self.generate_level_assembler(),
        }
