"""
Shared Interfaces Generator
Generates common interfaces used across all Unity modules
"""

class SharedInterfacesGenerator:
    """Generates shared interface definitions for Unity systems"""
    
    def __init__(self):
        self.namespace = "CoreInfrastructure.Interfaces"
    
    def generate_core_interfaces(self) -> str:
        """
        Generates core gameplay interfaces: IDamageable, IInteractable, IPoolable, IUpdatable
        """
        return '''using UnityEngine;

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
}'''
    
    def generate_save_interfaces(self) -> str:
        """
        Generates save/persistence interfaces: ISaveable, ISerializable, IPersistent
        """
        return '''using System;

namespace CoreInfrastructure.Interfaces
{
    // ============================================================================
    // SAVE/PERSISTENCE INTERFACES
    // ============================================================================
    
    /// <summary>
    /// Interface for objects that can be saved/loaded.
    /// Used by save systems to persist game state.
    /// </summary>
    public interface ISaveable
    {
        /// <summary>Unique identifier for this saveable object</summary>
        string SaveId { get; }
        
        /// <summary>Version number for save data compatibility</summary>
        int SaveVersion { get; }
        
        /// <summary>
        /// Serialize object state to string (JSON, XML, etc).
        /// </summary>
        /// <returns>Serialized save data</returns>
        string Save();
        
        /// <summary>
        /// Restore object state from serialized data.
        /// </summary>
        /// <param name="data">Serialized save data</param>
        /// <param name="version">Version of the save data</param>
        void Load(string data, int version);
    }
    
    /// <summary>
    /// Interface for objects with custom serialization.
    /// More control than ISaveable for complex objects.
    /// </summary>
    public interface ISerializable
    {
        /// <summary>
        /// Serialize to byte array.
        /// </summary>
        byte[] Serialize();
        
        /// <summary>
        /// Deserialize from byte array.
        /// </summary>
        void Deserialize(byte[] data);
    }
    
    /// <summary>
    /// Interface for objects that persist across scenes.
    /// </summary>
    public interface IPersistent
    {
        /// <summary>Should this object persist across scene loads</summary>
        bool ShouldPersist { get; }
        
        /// <summary>
        /// Called before scene load.
        /// </summary>
        void OnBeforeSceneLoad();
        
        /// <summary>
        /// Called after scene load.
        /// </summary>
        void OnAfterSceneLoad();
    }
    
    /// <summary>
    /// Interface for objects with delta/incremental save support.
    /// Only saves changed data for efficiency.
    /// </summary>
    public interface IDeltaSaveable
    {
        /// <summary>Has object state changed since last save</summary>
        bool IsDirty { get; }
        
        /// <summary>
        /// Get only changed data since last save.
        /// </summary>
        string GetDelta();
        
        /// <summary>
        /// Apply delta changes to current state.
        /// </summary>
        void ApplyDelta(string delta);
        
        /// <summary>
        /// Mark as clean (no unsaved changes).
        /// </summary>
        void MarkClean();
    }
    
    /// <summary>
    /// Interface for save data validation.
    /// </summary>
    public interface IValidatable
    {
        /// <summary>
        /// Validate current state/data.
        /// </summary>
        /// <param name="error">Error message if invalid</param>
        /// <returns>True if valid</returns>
        bool Validate(out string error);
    }
}'''
    
    def generate_network_interfaces(self) -> str:
        """
        Generates network interfaces: INetworkSyncable, INetworkEntity, INetworkOwnable
        """
        return '''using UnityEngine;

namespace CoreInfrastructure.Interfaces
{
    // ============================================================================
    // NETWORK/MULTIPLAYER INTERFACES
    // ============================================================================
    
    /// <summary>
    /// Interface for objects that synchronize state over network.
    /// Used by networking systems for multiplayer games.
    /// </summary>
    public interface INetworkSyncable
    {
        /// <summary>Unique network identifier</summary>
        uint NetworkId { get; }
        
        /// <summary>Is this object currently syncing over network</summary>
        bool IsSyncing { get; }
        
        /// <summary>
        /// Serialize current state for network transmission.
        /// </summary>
        /// <returns>Serialized state data</returns>
        byte[] SerializeState();
        
        /// <summary>
        /// Apply received state from network.
        /// </summary>
        /// <param name="data">Serialized state data</param>
        void DeserializeState(byte[] data);
        
        /// <summary>
        /// Called when sync starts.
        /// </summary>
        void OnSyncStart();
        
        /// <summary>
        /// Called when sync stops.
        /// </summary>
        void OnSyncStop();
    }
    
    /// <summary>
    /// Interface for network-spawned entities.
    /// </summary>
    public interface INetworkEntity
    {
        /// <summary>Network ID of this entity</summary>
        uint NetworkId { get; set; }
        
        /// <summary>Is this entity spawned on the network</summary>
        bool IsSpawned { get; }
        
        /// <summary>Prefab ID for network spawning</summary>
        string PrefabId { get; }
        
        /// <summary>
        /// Called when entity is spawned on network.
        /// </summary>
        void OnNetworkSpawn();
        
        /// <summary>
        /// Called when entity is despawned from network.
        /// </summary>
        void OnNetworkDespawn();
    }
    
    /// <summary>
    /// Interface for network objects with ownership (client/server authority).
    /// </summary>
    public interface INetworkOwnable
    {
        /// <summary>Client ID that owns this object (0 = server)</summary>
        ulong OwnerId { get; }
        
        /// <summary>Is local client the owner</summary>
        bool IsOwner { get; }
        
        /// <summary>Is server the owner</summary>
        bool IsServerOwned { get; }
        
        /// <summary>
        /// Transfer ownership to another client.
        /// </summary>
        /// <param name="newOwnerId">New owner client ID</param>
        void TransferOwnership(ulong newOwnerId);
        
        /// <summary>
        /// Called when ownership changes.
        /// </summary>
        /// <param name="previousOwnerId">Previous owner ID</param>
        void OnOwnershipChanged(ulong previousOwnerId);
    }
    
    /// <summary>
    /// Interface for remote procedure calls (RPC).
    /// </summary>
    public interface INetworkRPC
    {
        /// <summary>
        /// Invoke RPC on server.
        /// </summary>
        void InvokeServerRpc(string methodName, params object[] args);
        
        /// <summary>
        /// Invoke RPC on all clients.
        /// </summary>
        void InvokeClientRpc(string methodName, params object[] args);
        
        /// <summary>
        /// Invoke RPC on specific client.
        /// </summary>
        void InvokeTargetRpc(ulong clientId, string methodName, params object[] args);
    }
    
    /// <summary>
    /// Interface for network variable synchronization.
    /// </summary>
    public interface INetworkVariable<T>
    {
        /// <summary>Current value</summary>
        T Value { get; set; }
        
        /// <summary>Previous value before last change</summary>
        T PreviousValue { get; }
        
        /// <summary>Has value changed this frame</summary>
        bool IsDirty { get; }
        
        /// <summary>
        /// Event fired when value changes.
        /// </summary>
        event System.Action<T, T> OnValueChanged;
    }
    
    /// <summary>
    /// Interface for network synchronization settings.
    /// </summary>
    public interface INetworkSyncSettings
    {
        /// <summary>Updates per second for this object</summary>
        float SyncRate { get; set; }
        
        /// <summary>Interpolation enabled</summary>
        bool UseInterpolation { get; set; }
        
        /// <summary>Compression enabled</summary>
        bool UseCompression { get; set; }
    }
}'''
    
    def generate(self, output_dir: str) -> dict:
        """Generate all shared interface files"""
        import os
        
        results = {
            'CoreInterfaces': os.path.join(output_dir, 'CoreInterfaces.cs'),
            'SaveInterfaces': os.path.join(output_dir, 'SaveInterfaces.cs'),
            'NetworkInterfaces': os.path.join(output_dir, 'NetworkInterfaces.cs')
        }
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate CoreInterfaces
        with open(results['CoreInterfaces'], 'w', encoding='utf-8') as f:
            f.write(self.generate_core_interfaces())
        
        # Generate SaveInterfaces
        with open(results['SaveInterfaces'], 'w', encoding='utf-8') as f:
            f.write(self.generate_save_interfaces())
        
        # Generate NetworkInterfaces
        with open(results['NetworkInterfaces'], 'w', encoding='utf-8') as f:
            f.write(self.generate_network_interfaces())
        
        return results
