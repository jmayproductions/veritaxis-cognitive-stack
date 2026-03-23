"""
Creational Design Pattern Generators for Unity
"""


class CreationalPatternGenerator:
    """Generates creational design patterns"""
    
    @staticmethod
    def generate_singleton():
        """Generate Singleton pattern - thread-safe singleton"""
        return """using UnityEngine;

/// <summary>
/// Generic Singleton pattern for MonoBehaviour
/// </summary>
public class Singleton<T> : MonoBehaviour where T : MonoBehaviour
{
    private static T instance;
    private static object lockObject = new object();
    private static bool applicationIsQuitting = false;
    
    public static T Instance
    {
        get
        {
            if (applicationIsQuitting)
            {
                Debug.LogWarning($"[Singleton] Instance '{typeof(T)}' already destroyed. Returning null.");
                return null;
            }
            
            lock (lockObject)
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<T>();
                    
                    if (instance == null)
                    {
                        GameObject singleton = new GameObject();
                        instance = singleton.AddComponent<T>();
                        singleton.name = $"(Singleton) {typeof(T)}";
                        
                        DontDestroyOnLoad(singleton);
                    }
                }
                
                return instance;
            }
        }
    }
    
    protected virtual void Awake()
    {
        if (instance == null)
        {
            instance = this as T;
            DontDestroyOnLoad(gameObject);
        }
        else if (instance != this)
        {
            Destroy(gameObject);
        }
    }
    
    protected virtual void OnDestroy()
    {
        if (instance == this)
        {
            applicationIsQuitting = true;
        }
    }
}

/// <summary>
/// Example: GameManager Singleton
/// </summary>
public class GameManager : Singleton<GameManager>
{
    public int score = 0;
    
    protected override void Awake()
    {
        base.Awake();
        // Initialize game manager
    }
    
    public void AddScore(int amount)
    {
        score += amount;
        Debug.Log($"Score: {score}");
    }
}
"""
    
    @staticmethod
    def generate_object_pool():
        """Generate Object Pool pattern - reusable object pooling"""
        return """using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Generic Object Pool pattern
/// </summary>
public class ObjectPool<T> where T : Component
{
    private T prefab;
    private Queue<T> pool;
    private Transform parent;
    private int initialSize;
    private bool expandable;
    
    public ObjectPool(T prefab, int initialSize = 10, bool expandable = true, Transform parent = null)
    {
        this.prefab = prefab;
        this.initialSize = initialSize;
        this.expandable = expandable;
        this.parent = parent;
        this.pool = new Queue<T>();
        
        Initialize();
    }
    
    private void Initialize()
    {
        for (int i = 0; i < initialSize; i++)
        {
            CreateNewObject();
        }
    }
    
    private T CreateNewObject()
    {
        T obj = Object.Instantiate(prefab, parent);
        obj.gameObject.SetActive(false);
        pool.Enqueue(obj);
        return obj;
    }
    
    public T Get()
    {
        T obj;
        
        if (pool.Count > 0)
        {
            obj = pool.Dequeue();
        }
        else if (expandable)
        {
            obj = CreateNewObject();
        }
        else
        {
            Debug.LogWarning("Pool is empty and not expandable!");
            return null;
        }
        
        obj.gameObject.SetActive(true);
        return obj;
    }
    
    public void Return(T obj)
    {
        obj.gameObject.SetActive(false);
        pool.Enqueue(obj);
    }
    
    public void Clear()
    {
        while (pool.Count > 0)
        {
            T obj = pool.Dequeue();
            Object.Destroy(obj.gameObject);
        }
    }
}

/// <summary>
/// Example: Bullet Pool Manager
/// </summary>
public class BulletPoolManager : MonoBehaviour
{
    public GameObject bulletPrefab;
    public int poolSize = 50;
    
    private ObjectPool<Bullet> bulletPool;
    
    void Start()
    {
        Bullet bullet = bulletPrefab.GetComponent<Bullet>();
        bulletPool = new ObjectPool<Bullet>(bullet, poolSize, true, transform);
    }
    
    public void SpawnBullet(Vector3 position, Quaternion rotation)
    {
        Bullet bullet = bulletPool.Get();
        bullet.transform.position = position;
        bullet.transform.rotation = rotation;
        bullet.Initialize(bulletPool);
    }
}

public class Bullet : MonoBehaviour
{
    private ObjectPool<Bullet> pool;
    
    public void Initialize(ObjectPool<Bullet> pool)
    {
        this.pool = pool;
        Invoke(nameof(ReturnToPool), 3f);
    }
    
    void ReturnToPool()
    {
        pool.Return(this);
    }
}
"""
    
    @staticmethod
    def generate_factory():
        """Generate Factory pattern - object creation factory"""
        return """using UnityEngine;

/// <summary>
/// Factory pattern for creating game objects
/// </summary>
public abstract class Factory<T> where T : MonoBehaviour
{
    public abstract T Create();
}

/// <summary>
/// Example: Enemy Factory
/// </summary>
public enum EnemyType
{
    Grunt,
    Elite,
    Boss
}

public class EnemyFactory : MonoBehaviour
{
    [System.Serializable]
    public class EnemyPrefabs
    {
        public GameObject gruntPrefab;
        public GameObject elitePrefab;
        public GameObject bossPrefab;
    }
    
    public EnemyPrefabs prefabs;
    public Transform spawnParent;
    
    public GameObject CreateEnemy(EnemyType type, Vector3 position, Quaternion rotation)
    {
        GameObject prefab = GetPrefabForType(type);
        
        if (prefab == null)
        {
            Debug.LogError($"No prefab found for enemy type: {type}");
            return null;
        }
        
        GameObject enemy = Instantiate(prefab, position, rotation, spawnParent);
        ConfigureEnemy(enemy, type);
        
        return enemy;
    }
    
    private GameObject GetPrefabForType(EnemyType type)
    {
        return type switch
        {
            EnemyType.Grunt => prefabs.gruntPrefab,
            EnemyType.Elite => prefabs.elitePrefab,
            EnemyType.Boss => prefabs.bossPrefab,
            _ => null
        };
    }
    
    private void ConfigureEnemy(GameObject enemy, EnemyType type)
    {
        Enemy enemyComponent = enemy.GetComponent<Enemy>();
        if (enemyComponent != null)
        {
            enemyComponent.enemyType = type;
            enemyComponent.health = GetHealthForType(type);
            enemyComponent.damage = GetDamageForType(type);
        }
    }
    
    private int GetHealthForType(EnemyType type)
    {
        return type switch
        {
            EnemyType.Grunt => 100,
            EnemyType.Elite => 300,
            EnemyType.Boss => 1000,
            _ => 100
        };
    }
    
    private int GetDamageForType(EnemyType type)
    {
        return type switch
        {
            EnemyType.Grunt => 10,
            EnemyType.Elite => 25,
            EnemyType.Boss => 50,
            _ => 10
        };
    }
}

public class Enemy : MonoBehaviour
{
    public EnemyType enemyType;
    public int health;
    public int damage;
}
"""
    
    @staticmethod
    def generate_builder():
        """Generate Builder pattern - complex object construction"""
        return """using UnityEngine;

/// <summary>
/// Builder pattern for complex character creation
/// </summary>
public class CharacterBuilder
{
    private GameObject character;
    private CharacterStats stats;
    private CharacterEquipment equipment;
    
    public CharacterBuilder(GameObject characterPrefab)
    {
        character = Object.Instantiate(characterPrefab);
        stats = character.GetComponent<CharacterStats>();
        equipment = character.GetComponent<CharacterEquipment>();
        
        if (stats == null)
            stats = character.AddComponent<CharacterStats>();
        
        if (equipment == null)
            equipment = character.AddComponent<CharacterEquipment>();
    }
    
    public CharacterBuilder SetName(string name)
    {
        character.name = name;
        return this;
    }
    
    public CharacterBuilder SetStats(int health, int mana, int strength, int intelligence)
    {
        stats.maxHealth = health;
        stats.currentHealth = health;
        stats.maxMana = mana;
        stats.currentMana = mana;
        stats.strength = strength;
        stats.intelligence = intelligence;
        return this;
    }
    
    public CharacterBuilder SetPosition(Vector3 position)
    {
        character.transform.position = position;
        return this;
    }
    
    public CharacterBuilder EquipWeapon(GameObject weaponPrefab)
    {
        equipment.EquipWeapon(weaponPrefab);
        return this;
    }
    
    public CharacterBuilder EquipArmor(GameObject armorPrefab)
    {
        equipment.EquipArmor(armorPrefab);
        return this;
    }
    
    public CharacterBuilder AddAbility(string abilityName)
    {
        stats.abilities.Add(abilityName);
        return this;
    }
    
    public GameObject Build()
    {
        return character;
    }
}

public class CharacterStats : MonoBehaviour
{
    public int maxHealth;
    public int currentHealth;
    public int maxMana;
    public int currentMana;
    public int strength;
    public int intelligence;
    public System.Collections.Generic.List<string> abilities = new System.Collections.Generic.List<string>();
}

public class CharacterEquipment : MonoBehaviour
{
    public GameObject weapon;
    public GameObject armor;
    
    public void EquipWeapon(GameObject weaponPrefab)
    {
        if (weapon != null)
            Destroy(weapon);
        
        weapon = Instantiate(weaponPrefab, transform);
    }
    
    public void EquipArmor(GameObject armorPrefab)
    {
        if (armor != null)
            Destroy(armor);
        
        armor = Instantiate(armorPrefab, transform);
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class CharacterCreator : MonoBehaviour
{
    public GameObject characterPrefab;
    public GameObject swordPrefab;
    public GameObject armorPrefab;
    
    void Start()
    {
        GameObject warrior = new CharacterBuilder(characterPrefab)
            .SetName("Warrior")
            .SetStats(health: 200, mana: 50, strength: 20, intelligence: 5)
            .SetPosition(new Vector3(0, 0, 0))
            .EquipWeapon(swordPrefab)
            .EquipArmor(armorPrefab)
            .AddAbility("Power Strike")
            .AddAbility("Shield Bash")
            .Build();
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all creational patterns"""
        return {
            'Singleton.cs': CreationalPatternGenerator.generate_singleton(),
            'ObjectPool.cs': CreationalPatternGenerator.generate_object_pool(),
            'Factory.cs': CreationalPatternGenerator.generate_factory(),
            'Builder.cs': CreationalPatternGenerator.generate_builder(),
        }
