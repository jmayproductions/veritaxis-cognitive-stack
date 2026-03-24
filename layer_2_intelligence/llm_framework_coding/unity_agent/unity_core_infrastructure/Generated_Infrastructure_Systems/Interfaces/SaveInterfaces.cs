using System;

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
}