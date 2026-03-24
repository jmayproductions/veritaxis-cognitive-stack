using UnityEngine;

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
