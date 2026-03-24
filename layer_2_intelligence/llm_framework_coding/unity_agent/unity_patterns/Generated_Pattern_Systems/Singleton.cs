using UnityEngine;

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
