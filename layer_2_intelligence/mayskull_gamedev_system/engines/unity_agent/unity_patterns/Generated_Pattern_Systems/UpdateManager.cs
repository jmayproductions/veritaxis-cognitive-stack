using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Update Manager pattern for performance optimization
/// </summary>
public class UpdateManager : MonoBehaviour
{
    public static UpdateManager Instance { get; private set; }
    
    private List<IUpdatable> updatables = new List<IUpdatable>();
    private List<IFixedUpdatable> fixedUpdatables = new List<IFixedUpdatable>();
    private List<ILateUpdatable> lateUpdatables = new List<ILateUpdatable>();
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    void Update()
    {
        float deltaTime = Time.deltaTime;
        for (int i = updatables.Count - 1; i >= 0; i--)
        {
            if (updatables[i] != null)
                updatables[i].OnUpdate(deltaTime);
        }
    }
    
    void FixedUpdate()
    {
        float fixedDeltaTime = Time.fixedDeltaTime;
        for (int i = fixedUpdatables.Count - 1; i >= 0; i--)
        {
            if (fixedUpdatables[i] != null)
                fixedUpdatables[i].OnFixedUpdate(fixedDeltaTime);
        }
    }
    
    void LateUpdate()
    {
        float deltaTime = Time.deltaTime;
        for (int i = lateUpdatables.Count - 1; i >= 0; i--)
        {
            if (lateUpdatables[i] != null)
                lateUpdatables[i].OnLateUpdate(deltaTime);
        }
    }
    
    public void Register(IUpdatable updatable)
    {
        if (!updatables.Contains(updatable))
            updatables.Add(updatable);
    }
    
    public void Register(IFixedUpdatable fixedUpdatable)
    {
        if (!fixedUpdatables.Contains(fixedUpdatable))
            fixedUpdatables.Add(fixedUpdatable);
    }
    
    public void Register(ILateUpdatable lateUpdatable)
    {
        if (!lateUpdatables.Contains(lateUpdatable))
            lateUpdatables.Add(lateUpdatable);
    }
    
    public void Unregister(IUpdatable updatable)
    {
        updatables.Remove(updatable);
    }
    
    public void Unregister(IFixedUpdatable fixedUpdatable)
    {
        fixedUpdatables.Remove(fixedUpdatable);
    }
    
    public void Unregister(ILateUpdatable lateUpdatable)
    {
        lateUpdatables.Remove(lateUpdatable);
    }
}

public interface IUpdatable
{
    void OnUpdate(float deltaTime);
}

public interface IFixedUpdatable
{
    void OnFixedUpdate(float fixedDeltaTime);
}

public interface ILateUpdatable
{
    void OnLateUpdate(float deltaTime);
}

/// <summary>
/// Example Usage
/// </summary>
public class EnemyController : MonoBehaviour, IUpdatable, IFixedUpdatable
{
    void Start()
    {
        UpdateManager.Instance.Register((IUpdatable)this);
        UpdateManager.Instance.Register((IFixedUpdatable)this);
    }
    
    void OnDestroy()
    {
        if (UpdateManager.Instance != null)
        {
            UpdateManager.Instance.Unregister((IUpdatable)this);
            UpdateManager.Instance.Unregister((IFixedUpdatable)this);
        }
    }
    
    public void OnUpdate(float deltaTime)
    {
        // Logic updates
    }
    
    public void OnFixedUpdate(float fixedDeltaTime)
    {
        // Physics updates
    }
}
