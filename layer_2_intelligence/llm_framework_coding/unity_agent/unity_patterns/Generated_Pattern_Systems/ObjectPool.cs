using UnityEngine;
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
