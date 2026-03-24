using UnityEngine;

namespace CoreInfrastructure.Interfaces
{
    // ============================================================================
    // CORE GAMEPLAY INTERFACES
    // ============================================================================
    
    /// <summary>
    /// Interface for entities that can take damage.
    /// Used by combat systems, environmental hazards, etc.
    /// </summary>
    public interface IDamageable
    {
        /// <summary>Current health value</summary>
        float Health { get; }
        
        /// <summary>Maximum health value</summary>
        float MaxHealth { get; }
        
        /// <summary>Is entity alive/active</summary>
        bool IsAlive { get; }
        
        /// <summary>
        /// Apply damage to this entity.
        /// </summary>
        /// <param name="damage">Amount of damage</param>
        /// <param name="source">Source of damage (can be null)</param>
        /// <param name="damageType">Type of damage (physical, fire, etc)</param>
        void TakeDamage(float damage, GameObject source = null, string damageType = "Physical");
        
        /// <summary>
        /// Heal this entity.
        /// </summary>
        /// <param name="amount">Amount to heal</param>
        void Heal(float amount);
        
        /// <summary>
        /// Kill/destroy this entity immediately.
        /// </summary>
        void Kill();
    }
    
    /// <summary>
    /// Interface for objects that can be interacted with by players/NPCs.
    /// Used by interaction systems, UI prompts, etc.
    /// </summary>
    public interface IInteractable
    {
        /// <summary>Can this object currently be interacted with</summary>
        bool CanInteract { get; }
        
        /// <summary>Display name for UI prompts</summary>
        string InteractionPrompt { get; }
        
        /// <summary>Interaction range in world units</summary>
        float InteractionRange { get; }
        
        /// <summary>
        /// Perform the interaction.
        /// </summary>
        /// <param name="interactor">GameObject performing the interaction</param>
        /// <returns>True if interaction was successful</returns>
        bool Interact(GameObject interactor);
        
        /// <summary>
        /// Called when object is highlighted/hovered.
        /// </summary>
        void OnInteractionHighlight();
        
        /// <summary>
        /// Called when highlight is removed.
        /// </summary>
        void OnInteractionUnhighlight();
    }
    
    /// <summary>
    /// Interface for objects that can be pooled (object pooling pattern).
    /// Used by object pool systems for memory optimization.
    /// </summary>
    public interface IPoolable
    {
        /// <summary>Is object currently active in pool</summary>
        bool IsPooled { get; set; }
        
        /// <summary>
        /// Called when object is retrieved from pool.
        /// Reset state and prepare for use.
        /// </summary>
        void OnSpawnFromPool();
        
        /// <summary>
        /// Called when object is returned to pool.
        /// Clean up references and prepare for reuse.
        /// </summary>
        void OnReturnToPool();
    }
    
    /// <summary>
    /// Interface for objects that need regular updates.
    /// Alternative to MonoBehaviour Update() for better control.
    /// </summary>
    public interface IUpdatable
    {
        /// <summary>Is object currently active and should be updated</summary>
        bool IsActive { get; }
        
        /// <summary>Update priority (higher = earlier in frame)</summary>
        int UpdatePriority { get; }
        
        /// <summary>
        /// Called every frame.
        /// </summary>
        /// <param name="deltaTime">Time since last update</param>
        void OnUpdate(float deltaTime);
    }
    
    /// <summary>
    /// Interface for objects with fixed timestep updates (physics, etc).
    /// </summary>
    public interface IFixedUpdatable
    {
        /// <summary>Is object currently active and should be updated</summary>
        bool IsActive { get; }
        
        /// <summary>
        /// Called every fixed timestep.
        /// </summary>
        /// <param name="fixedDeltaTime">Fixed time interval</param>
        void OnFixedUpdate(float fixedDeltaTime);
    }
    
    /// <summary>
    /// Interface for objects that need late update (after all Update calls).
    /// Useful for cameras, UI following, etc.
    /// </summary>
    public interface ILateUpdatable
    {
        /// <summary>Is object currently active and should be updated</summary>
        bool IsActive { get; }
        
        /// <summary>
        /// Called after all Update calls.
        /// </summary>
        /// <param name="deltaTime">Time since last update</param>
        void OnLateUpdate(float deltaTime);
    }
    
    /// <summary>
    /// Interface for objects that can be enabled/disabled.
    /// </summary>
    public interface IActivatable
    {
        /// <summary>Is object currently active</summary>
        bool IsActive { get; }
        
        /// <summary>Activate/enable the object</summary>
        void Activate();
        
        /// <summary>Deactivate/disable the object</summary>
        void Deactivate();
        
        /// <summary>Toggle active state</summary>
        void Toggle();
    }
    
    /// <summary>
    /// Interface for objects that can be initialized with data.
    /// </summary>
    public interface IInitializable<T>
    {
        /// <summary>Is object initialized</summary>
        bool IsInitialized { get; }
        
        /// <summary>
        /// Initialize with configuration data.
        /// </summary>
        void Initialize(T config);
    }
}