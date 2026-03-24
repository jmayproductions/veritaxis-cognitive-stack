"""
Unity-Specific Design Pattern Generators
"""


class UnityPatternGenerator:
    """Generates Unity-specific design patterns"""
    
    @staticmethod
    def generate_service_locator():
        """Generate Service Locator pattern - dependency management"""
        return """using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// Service Locator pattern for Unity
/// </summary>
public class ServiceLocator
{
    private static ServiceLocator instance;
    private Dictionary<Type, object> services = new Dictionary<Type, object>();
    
    public static ServiceLocator Instance
    {
        get
        {
            if (instance == null)
                instance = new ServiceLocator();
            return instance;
        }
    }
    
    public void RegisterService<T>(T service)
    {
        Type type = typeof(T);
        
        if (services.ContainsKey(type))
        {
            Debug.LogWarning($"Service {type.Name} already registered. Replacing...");
            services[type] = service;
        }
        else
        {
            services.Add(type, service);
            Debug.Log($"Service {type.Name} registered");
        }
    }
    
    public T GetService<T>()
    {
        Type type = typeof(T);
        
        if (services.ContainsKey(type))
        {
            return (T)services[type];
        }
        
        Debug.LogError($"Service {type.Name} not found!");
        return default(T);
    }
    
    public bool HasService<T>()
    {
        return services.ContainsKey(typeof(T));
    }
    
    public void UnregisterService<T>()
    {
        Type type = typeof(T);
        
        if (services.ContainsKey(type))
        {
            services.Remove(type);
            Debug.Log($"Service {type.Name} unregistered");
        }
    }
    
    public void Clear()
    {
        services.Clear();
    }
}

/// <summary>
/// Example Services
/// </summary>
public interface IAudioService
{
    void PlaySound(string soundName);
}

public class AudioService : IAudioService
{
    public void PlaySound(string soundName)
    {
        Debug.Log($"Playing sound: {soundName}");
    }
}

public interface IAnalyticsService
{
    void TrackEvent(string eventName);
}

public class AnalyticsService : IAnalyticsService
{
    public void TrackEvent(string eventName)
    {
        Debug.Log($"Tracking event: {eventName}");
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class ServiceLocatorExample : MonoBehaviour
{
    void Start()
    {
        // Register services
        ServiceLocator.Instance.RegisterService<IAudioService>(new AudioService());
        ServiceLocator.Instance.RegisterService<IAnalyticsService>(new AnalyticsService());
        
        // Use services
        var audio = ServiceLocator.Instance.GetService<IAudioService>();
        audio.PlaySound("Explosion");
        
        var analytics = ServiceLocator.Instance.GetService<IAnalyticsService>();
        analytics.TrackEvent("GameStarted");
    }
}
"""
    
    @staticmethod
    def generate_update_manager():
        """Generate Update Manager pattern - centralized updates"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_component_pattern():
        """Generate Component pattern - composition over inheritance"""
        return """using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Component pattern for game entities
/// </summary>
public abstract class EntityComponent
{
    protected Entity owner;
    
    public virtual void Initialize(Entity owner)
    {
        this.owner = owner;
    }
    
    public abstract void Update(float deltaTime);
}

/// <summary>
/// Entity class using components
/// </summary>
public class Entity : MonoBehaviour
{
    private Dictionary<System.Type, EntityComponent> components = new Dictionary<System.Type, EntityComponent>();
    
    public T AddComponent<T>() where T : EntityComponent, new()
    {
        System.Type type = typeof(T);
        
        if (components.ContainsKey(type))
        {
            Debug.LogWarning($"Component {type.Name} already exists");
            return (T)components[type];
        }
        
        T component = new T();
        component.Initialize(this);
        components.Add(type, component);
        
        return component;
    }
    
    public T GetComponent<T>() where T : EntityComponent
    {
        System.Type type = typeof(T);
        
        if (components.ContainsKey(type))
            return (T)components[type];
        
        return null;
    }
    
    public bool HasComponent<T>() where T : EntityComponent
    {
        return components.ContainsKey(typeof(T));
    }
    
    public void RemoveComponent<T>() where T : EntityComponent
    {
        components.Remove(typeof(T));
    }
    
    void Update()
    {
        float deltaTime = Time.deltaTime;
        foreach (var component in components.Values)
        {
            component.Update(deltaTime);
        }
    }
}

/// <summary>
/// Example Components
/// </summary>
public class HealthComponent : EntityComponent
{
    public int maxHealth = 100;
    public int currentHealth;
    
    public override void Initialize(Entity owner)
    {
        base.Initialize(owner);
        currentHealth = maxHealth;
    }
    
    public override void Update(float deltaTime)
    {
        // Health regeneration, etc.
    }
    
    public void TakeDamage(int damage)
    {
        currentHealth -= damage;
        if (currentHealth <= 0)
            Die();
    }
    
    void Die()
    {
        Debug.Log("Entity died");
    }
}

public class MovementComponent : EntityComponent
{
    public float speed = 5f;
    private Vector3 targetPosition;
    
    public override void Update(float deltaTime)
    {
        if (targetPosition != Vector3.zero)
        {
            owner.transform.position = Vector3.MoveTowards(
                owner.transform.position,
                targetPosition,
                speed * deltaTime
            );
        }
    }
    
    public void MoveTo(Vector3 position)
    {
        targetPosition = position;
    }
}

public class CombatComponent : EntityComponent
{
    public int damage = 10;
    public float attackRange = 2f;
    public float attackCooldown = 1f;
    private float lastAttackTime;
    
    public override void Update(float deltaTime)
    {
        // Combat logic
    }
    
    public void Attack(Entity target)
    {
        if (Time.time - lastAttackTime < attackCooldown)
            return;
        
        float distance = Vector3.Distance(owner.transform.position, target.transform.position);
        
        if (distance <= attackRange)
        {
            HealthComponent targetHealth = target.GetComponent<HealthComponent>();
            if (targetHealth != null)
            {
                targetHealth.TakeDamage(damage);
                lastAttackTime = Time.time;
            }
        }
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class EntityExample : MonoBehaviour
{
    void Start()
    {
        Entity player = gameObject.AddComponent<Entity>();
        
        HealthComponent health = player.AddComponent<HealthComponent>();
        health.maxHealth = 150;
        
        MovementComponent movement = player.AddComponent<MovementComponent>();
        movement.speed = 7f;
        
        CombatComponent combat = player.AddComponent<CombatComponent>();
        combat.damage = 25;
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all Unity-specific patterns"""
        return {
            'ServiceLocator.cs': UnityPatternGenerator.generate_service_locator(),
            'UpdateManager.cs': UnityPatternGenerator.generate_update_manager(),
            'ComponentPattern.cs': UnityPatternGenerator.generate_component_pattern(),
        }
