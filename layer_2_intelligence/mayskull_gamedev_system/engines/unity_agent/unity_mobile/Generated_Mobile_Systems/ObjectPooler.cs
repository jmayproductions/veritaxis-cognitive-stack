using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Object pooling system for mobile performance
/// </summary>
public class ObjectPooler : MonoBehaviour
{
    public static ObjectPooler Instance { get; private set; }
    
    [System.Serializable]
    public class Pool
    {
        public string tag;
        public GameObject prefab;
        public int size;
        public bool expandable = true;
    }
    
    [Header("Pools")]
    public List<Pool> pools;
    
    private Dictionary<string, Queue<GameObject>> poolDictionary;
    private Dictionary<string, Pool> poolSettings;
    
    void Awake()
    {
        if (Instance == null) Instance = this;
        else { Destroy(gameObject); return; }
        
        poolDictionary = new Dictionary<string, Queue<GameObject>>();
        poolSettings = new Dictionary<string, Pool>();
        
        foreach (Pool pool in pools)
        {
            Queue<GameObject> objectPool = new Queue<GameObject>();
            poolSettings[pool.tag] = pool;
            
            for (int i = 0; i < pool.size; i++)
            {
                GameObject obj = Instantiate(pool.prefab);
                obj.SetActive(false);
                obj.transform.SetParent(transform);
                objectPool.Enqueue(obj);
            }
            
            poolDictionary.Add(pool.tag, objectPool);
        }
    }
    
    public GameObject SpawnFromPool(string tag, Vector3 position, Quaternion rotation)
    {
        if (!poolDictionary.ContainsKey(tag))
        {
            Debug.LogWarning($"Pool with tag {tag} doesn't exist.");
            return null;
        }
        
        GameObject objectToSpawn;
        
        if (poolDictionary[tag].Count == 0)
        {
            // Pool is empty
            if (poolSettings[tag].expandable)
            {
                // Create new object
                objectToSpawn = Instantiate(poolSettings[tag].prefab);
                objectToSpawn.transform.SetParent(transform);
            }
            else
            {
                Debug.LogWarning($"Pool {tag} is empty and not expandable.");
                return null;
            }
        }
        else
        {
            objectToSpawn = poolDictionary[tag].Dequeue();
        }
        
        objectToSpawn.transform.position = position;
        objectToSpawn.transform.rotation = rotation;
        objectToSpawn.SetActive(true);
        
        return objectToSpawn;
    }
    
    public void ReturnToPool(string tag, GameObject obj)
    {
        if (!poolDictionary.ContainsKey(tag))
        {
            Debug.LogWarning($"Pool with tag {tag} doesn't exist.");
            Destroy(obj);
            return;
        }
        
        obj.SetActive(false);
        obj.transform.SetParent(transform);
        poolDictionary[tag].Enqueue(obj);
    }
    
    public void ClearPool(string tag)
    {
        if (!poolDictionary.ContainsKey(tag)) return;
        
        while (poolDictionary[tag].Count > 0)
        {
            GameObject obj = poolDictionary[tag].Dequeue();
            Destroy(obj);
        }
    }
    
    public void ClearAllPools()
    {
        foreach (var key in poolDictionary.Keys)
        {
            ClearPool(key);
        }
    }
}
