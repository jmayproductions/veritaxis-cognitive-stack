using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Composite pattern for game object hierarchies
/// </summary>
public abstract class GameEntity
{
    protected string name;
    protected Transform transform;
    
    public GameEntity(string name)
    {
        this.name = name;
    }
    
    public abstract void Update();
    public abstract void Render();
    public abstract int GetEntityCount();
}

/// <summary>
/// Leaf component
/// </summary>
public class GameObject3D : GameEntity
{
    public GameObject3D(string name) : base(name) { }
    
    public override void Update()
    {
        Debug.Log($"Updating {name}");
    }
    
    public override void Render()
    {
        Debug.Log($"Rendering {name}");
    }
    
    public override int GetEntityCount()
    {
        return 1;
    }
}

/// <summary>
/// Composite component
/// </summary>
public class GameObjectGroup : GameEntity
{
    private List<GameEntity> children = new List<GameEntity>();
    
    public GameObjectGroup(string name) : base(name) { }
    
    public void Add(GameEntity entity)
    {
        children.Add(entity);
    }
    
    public void Remove(GameEntity entity)
    {
        children.Remove(entity);
    }
    
    public override void Update()
    {
        Debug.Log($"Updating group: {name}");
        foreach (var child in children)
        {
            child.Update();
        }
    }
    
    public override void Render()
    {
        Debug.Log($"Rendering group: {name}");
        foreach (var child in children)
        {
            child.Render();
        }
    }
    
    public override int GetEntityCount()
    {
        int count = 0;
        foreach (var child in children)
        {
            count += child.GetEntityCount();
        }
        return count;
    }
}

/// <summary>
/// Example Usage
/// </summary>
public class CompositeExample : MonoBehaviour
{
    void Start()
    {
        // Create individual objects
        GameObject3D player = new GameObject3D("Player");
        GameObject3D enemy1 = new GameObject3D("Enemy1");
        GameObject3D enemy2 = new GameObject3D("Enemy2");
        GameObject3D coin1 = new GameObject3D("Coin1");
        GameObject3D coin2 = new GameObject3D("Coin2");
        
        // Create groups
        GameObjectGroup enemies = new GameObjectGroup("Enemies");
        enemies.Add(enemy1);
        enemies.Add(enemy2);
        
        GameObjectGroup collectibles = new GameObjectGroup("Collectibles");
        collectibles.Add(coin1);
        collectibles.Add(coin2);
        
        GameObjectGroup level = new GameObjectGroup("Level");
        level.Add(player);
        level.Add(enemies);
        level.Add(collectibles);
        
        // Update all entities
        level.Update();
        
        // Get total count
        Debug.Log($"Total entities: {level.GetEntityCount()}");
    }
}
