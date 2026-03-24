using UnityEngine;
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
