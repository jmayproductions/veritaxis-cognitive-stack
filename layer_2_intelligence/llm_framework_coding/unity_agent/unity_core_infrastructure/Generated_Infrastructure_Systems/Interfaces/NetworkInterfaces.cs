using UnityEngine;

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
}