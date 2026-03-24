# Unity Save System Intelligence - Module #173

Comprehensive save system for Unity games with local saves, cloud synchronization, auto-save, and backups.

## Overview

This module provides 11 complete save systems for Unity, covering all aspects of game state persistence:
- Local save/load with encryption
- Multiple save slots
- Binary and JSON serialization
- Cloud save synchronization
- Automatic saves with configurable triggers
- Backup management and restore

## Systems Included

### Save Manager (2 systems)
1. **SaveManager** - Core save/load functionality with encryption, validation, and async operations
2. **SaveSlotManager** - Multiple save slots with metadata, copying, and deletion

### Serialization (3 systems)
3. **BinarySerializer** - Fast, compact binary format with optional compression
4. **JSONSerializer** - Human-readable JSON format with validation
5. **ObjectSerializer** - Advanced serialization with reference tracking and circular reference handling

### Cloud Save (3 systems)
6. **CloudSaveManager** - Cloud upload/download with authentication and progress tracking
7. **SyncManager** - Local/cloud synchronization with conflict detection and merge strategies
8. **ConflictResolver** - Detect and resolve save conflicts between local and cloud

### Auto-Save & Backup (3 systems)
9. **AutoSaveManager** - Automatic periodic saves with event-based triggers
10. **BackupManager** - Create, restore, and manage save file backups with rotation
11. **SaveStateTracker** - Track state changes, dirty flags, and change history

## Installation

```bash
cd unity_save
python save_engine.py
```

This will generate all 11 C# systems in the current directory.

## Quick Start

### Basic Save/Load

```csharp
using Game.SaveSystem;

// Create new save
SaveManager.SaveData newSave = SaveManager.Instance.CreateNewSave();
newSave.playerData.level = 10;
newSave.playerData.health = 80;

// Save game
SaveManager.Instance.SaveGame(newSave);

// Load game
SaveManager.SaveData loadedSave = SaveManager.Instance.LoadGame();

// Check if save exists
if (SaveManager.Instance.SaveExists())
{
    Debug.Log("Save file found");
}
```

### Multiple Save Slots

```csharp
using Game.SaveSystem;

// Get slot manager
SaveSlotManager slotManager = FindObjectOfType<SaveSlotManager>();

// Save to slot 0
slotManager.SaveToSlot(0, saveData);

// Load from slot 0
SaveManager.SaveData data = slotManager.LoadFromSlot(0);

// Get slot metadata
SaveSlotManager.SlotMetadata meta = slotManager.GetSlotMetadata(0);
Debug.Log($"Slot: {meta.slotName}, Level: {meta.playerLevel}");

// Copy slot
slotManager.CopySlot(0, 1);

// Delete slot
slotManager.DeleteSlot(0);
```

### Serialization Options

```csharp
using Game.SaveSystem;

// Binary serialization (fast, small files)
BinarySerializer binarySerializer = new BinarySerializer();
binarySerializer.SerializeToFile(saveData, "save.dat");
SaveManager.SaveData data = binarySerializer.DeserializeFromFile<SaveManager.SaveData>("save.dat");

// JSON serialization (human-readable)
JSONSerializer jsonSerializer = new JSONSerializer();
jsonSerializer.SerializeToFile(saveData, "save.json");
SaveManager.SaveData jsonData = jsonSerializer.DeserializeFromFile<SaveManager.SaveData>("save.json");

// Object serialization (advanced)
ObjectSerializer objectSerializer = new ObjectSerializer();
var serialized = objectSerializer.Serialize(complexObject);
var deserialized = objectSerializer.Deserialize<ComplexObject>(serialized);
```

### Cloud Saves

```csharp
using Game.SaveSystem;

// Authenticate
CloudSaveManager cloudManager = FindObjectOfType<CloudSaveManager>();
await cloudManager.Authenticate("username", "password");

// Upload save
await cloudManager.UploadSave(saveData, "save_001");

// Download save
CloudSaveManager.CloudSaveData cloudSave = await cloudManager.DownloadSave("save_001");

// List cloud saves
CloudSaveManager.CloudSaveData[] saves = await cloudManager.ListCloudSaves();
```

### Auto-Save

```csharp
using Game.SaveSystem;

// Trigger auto-save
AutoSaveManager autoSave = FindObjectOfType<AutoSaveManager>();
autoSave.TriggerAutoSave(AutoSaveManager.SaveTrigger.Checkpoint);

// Set auto-save interval
autoSave.SetAutoSaveInterval(300f); // 5 minutes

// Enable/disable auto-save
autoSave.SetAutoSaveEnabled(true);

// Subscribe to events
autoSave.OnAutoSaveCompleted += (success) => {
    Debug.Log($"Auto-save {(success ? "succeeded" : "failed")}");
};
```

### Backups

```csharp
using Game.SaveSystem;

BackupManager backupManager = FindObjectOfType<BackupManager>();

// Create backup
BackupManager.BackupInfo backup = backupManager.CreateBackup("savegame");

// Restore from backup
backupManager.RestoreBackup(backup);

// Get all backups
List<BackupManager.BackupInfo> backups = backupManager.GetAllBackups();

// Validate backup
bool isValid = backupManager.ValidateBackup(backup);
```

## Usage Examples

### Complete Save System Setup

```csharp
using UnityEngine;
using Game.SaveSystem;

public class GameSaveController : MonoBehaviour
{
    private void Start()
    {
        // Setup save manager
        SaveManager.Instance.OnSaveCompleted += OnSaveCompleted;
        SaveManager.Instance.OnLoadCompleted += OnLoadCompleted;
        
        // Setup auto-save
        AutoSaveManager autoSave = gameObject.AddComponent<AutoSaveManager>();
        autoSave.OnAutoSaveCompleted += OnAutoSaveCompleted;
        
        // Setup backup manager
        BackupManager backupManager = gameObject.AddComponent<BackupManager>();
        
        // Load existing save or create new
        if (SaveManager.Instance.SaveExists())
        {
            SaveManager.SaveData data = SaveManager.Instance.LoadGame();
            ApplyLoadedData(data);
        }
        else
        {
            StartNewGame();
        }
    }
    
    private void OnSaveCompleted(SaveManager.SaveData data)
    {
        Debug.Log("Save completed!");
    }
    
    private void OnLoadCompleted(SaveManager.SaveData data)
    {
        Debug.Log("Load completed!");
    }
    
    private void OnAutoSaveCompleted(bool success)
    {
        if (success)
        {
            ShowNotification("Game auto-saved");
        }
    }
    
    private void StartNewGame()
    {
        SaveManager.SaveData newSave = SaveManager.Instance.CreateNewSave();
        // Initialize game state
        SaveManager.Instance.SaveGame(newSave);
    }
    
    private void ApplyLoadedData(SaveManager.SaveData data)
    {
        // Apply loaded data to game
    }
    
    private void ShowNotification(string message)
    {
        // Show UI notification
    }
}
```

### Cloud Sync with Conflict Resolution

```csharp
using UnityEngine;
using Game.SaveSystem;
using System.Threading.Tasks;

public class CloudSyncController : MonoBehaviour
{
    private async void Start()
    {
        CloudSaveManager cloudManager = gameObject.AddComponent<CloudSaveManager>();
        SyncManager syncManager = gameObject.AddComponent<SyncManager>();
        ConflictResolver conflictResolver = gameObject.AddComponent<ConflictResolver>();
        
        // Authenticate
        bool authenticated = await cloudManager.Authenticate("user", "pass");
        
        if (authenticated)
        {
            // Subscribe to sync events
            syncManager.OnSyncConflict += OnSyncConflict;
            syncManager.OnSyncCompleted += OnSyncCompleted;
            
            // Perform sync
            await syncManager.PerformSync();
        }
    }
    
    private void OnSyncConflict(SaveManager.SaveData local, SaveManager.SaveData cloud)
    {
        Debug.Log("Sync conflict detected!");
        
        // Show UI to let player choose
        ShowConflictDialog(local, cloud);
    }
    
    private void OnSyncCompleted()
    {
        Debug.Log("Sync completed successfully!");
    }
    
    private void ShowConflictDialog(SaveManager.SaveData local, SaveManager.SaveData cloud)
    {
        // Show UI for manual conflict resolution
    }
}
```

### Save State Tracking

```csharp
using UnityEngine;
using Game.SaveSystem;

public class PlayerController : MonoBehaviour
{
    private SaveStateTracker stateTracker;
    private int previousHealth;
    
    private void Start()
    {
        stateTracker = FindObjectOfType<SaveStateTracker>();
        
        // Subscribe to state changes
        stateTracker.OnSaveRequired += OnSaveRequired;
    }
    
    public void TakeDamage(int damage)
    {
        int oldHealth = health;
        health -= damage;
        
        // Track the change
        stateTracker.TrackChange("player.health", oldHealth, health);
    }
    
    private void OnSaveRequired()
    {
        Debug.Log("Save recommended due to changes");
        // Optionally trigger auto-save
    }
}
```

## API Reference

### SaveManager

**Methods:**
- `SaveGame(SaveData)` - Save game synchronously
- `SaveGameAsync(SaveData)` - Save game asynchronously
- `LoadGame()` - Load game synchronously
- `LoadGameAsync()` - Load game asynchronously
- `DeleteSave()` - Delete save file
- `SaveExists()` - Check if save exists
- `CreateNewSave()` - Create new save data

**Events:**
- `OnSaveCompleted` - Fired when save completes
- `OnLoadCompleted` - Fired when load completes
- `OnSaveError` - Fired on save/load error

### SaveSlotManager

**Methods:**
- `SaveToSlot(int, SaveData)` - Save to specific slot
- `LoadFromSlot(int)` - Load from specific slot
- `DeleteSlot(int)` - Delete specific slot
- `CopySlot(int, int)` - Copy slot to another
- `GetSlotMetadata(int)` - Get slot metadata
- `GetAllSlotsMetadata()` - Get all slots metadata
- `IsSlotEmpty(int)` - Check if slot is empty

**Events:**
- `OnSlotSelected` - Fired when slot selected
- `OnSlotDeleted` - Fired when slot deleted

### BinarySerializer

**Methods:**
- `SerializeToFile<T>(T, string)` - Serialize to binary file
- `DeserializeFromFile<T>(string)` - Deserialize from binary file
- `SerializeToBytes<T>(T)` - Serialize to byte array
- `DeserializeFromBytes<T>(byte[])` - Deserialize from bytes

### JSONSerializer

**Methods:**
- `SerializeToFile<T>(T, string)` - Serialize to JSON file
- `DeserializeFromFile<T>(string)` - Deserialize from JSON file
- `SerializeToString<T>(T)` - Serialize to JSON string
- `DeserializeFromString<T>(string)` - Deserialize from JSON string
- `FormatJSON(string)` - Format JSON string
- `MinifyJSON(string)` - Minify JSON string

### CloudSaveManager

**Methods:**
- `Authenticate(string, string)` - Authenticate with cloud service
- `UploadSave(SaveData, string)` - Upload save to cloud
- `DownloadSave(string)` - Download save from cloud
- `ListCloudSaves()` - List all cloud saves
- `DeleteCloudSave(string)` - Delete cloud save
- `IsAuthenticated()` - Check authentication status

**Events:**
- `OnUploadCompleted` - Fired when upload completes
- `OnDownloadCompleted` - Fired when download completes
- `OnCloudError` - Fired on cloud operation error
- `OnUploadProgress` - Progress updates during upload
- `OnDownloadProgress` - Progress updates during download

### SyncManager

**Methods:**
- `PerformSync()` - Perform full synchronization
- `ForceSync()` - Force immediate sync
- `GetSyncState()` - Get current sync state

**Events:**
- `OnSyncStateChanged` - Fired when sync state changes
- `OnSyncConflict` - Fired when conflict detected
- `OnSyncCompleted` - Fired when sync completes

### AutoSaveManager

**Methods:**
- `TriggerAutoSave(SaveTrigger)` - Trigger auto-save
- `SetAutoSaveEnabled(bool)` - Enable/disable auto-save
- `SetAutoSaveInterval(float)` - Set save interval
- `ForceAutoSave()` - Force immediate auto-save
- `GetTimeUntilNextSave()` - Get time until next save

**Events:**
- `OnAutoSaveStarted` - Fired when auto-save starts
- `OnAutoSaveCompleted` - Fired when auto-save completes
- `OnSaveTriggered` - Fired when save triggered

### BackupManager

**Methods:**
- `CreateBackup(string)` - Create backup of save
- `RestoreBackup(BackupInfo)` - Restore from backup
- `DeleteBackup(BackupInfo)` - Delete backup
- `GetAllBackups()` - Get all backups
- `GetLatestBackup()` - Get most recent backup
- `ValidateBackup(BackupInfo)` - Validate backup integrity

**Events:**
- `OnBackupCreated` - Fired when backup created
- `OnBackupRestored` - Fired when backup restored
- `OnBackupDeleted` - Fired when backup deleted

### SaveStateTracker

**Methods:**
- `TrackChange(string, object, object)` - Track state change
- `SetDirtyFlag(bool)` - Set dirty flag
- `IsDirty()` - Check if save needed
- `GetChangeHistory()` - Get all changes
- `ValidateCurrentState()` - Validate state
- `HasChangedSinceLastSave()` - Check for changes

**Events:**
- `OnDirtyStateChanged` - Fired when dirty state changes
- `OnStateChanged` - Fired when state changes
- `OnSaveRequired` - Fired when save recommended

## Features

### Save Manager Features
- Save/load with validation
- Encryption support (XOR - replace in production)
- Async save/load operations
- Save file info retrieval
- Error handling and events

### Slot Management Features
- Multiple save slots (configurable)
- Slot metadata tracking
- Slot copying
- Empty slot detection
- Automatic metadata updates

### Serialization Features
- Binary format with compression
- JSON format with pretty printing
- Object serialization with reference tracking
- Circular reference handling
- Type preservation

### Cloud Save Features
- Authentication support
- Upload/download with progress
- Cloud save listing
- Offline support
- Error handling

### Sync Features
- Conflict detection
- Multiple merge strategies
- Automatic/manual resolution
- Change tracking
- Timestamp comparison

### Auto-Save Features
- Configurable intervals
- Multiple save triggers
- Minimum play time
- Rotating auto-save slots
- Visual indicators

### Backup Features
- Automatic backups
- Backup rotation (max backups)
- Backup validation
- Restore functionality
- Backup metadata

### State Tracking Features
- Change history
- Dirty flag management
- Property-level tracking
- State validation
- Change notifications

## Integration Notes

- Compatible with Unity 2020.3+
- Requires System.IO for file operations
- Cloud integration requires custom backend implementation
- Binary serialization requires [Serializable] attributes
- JSON serialization requires public fields or [SerializeField]
- Encryption is basic XOR - use proper encryption in production
- All systems work independently or together
- Event-driven architecture for flexibility

## Performance Considerations

- Binary format is faster and smaller than JSON
- Async operations prevent main thread blocking
- Backup rotation prevents unlimited disk usage
- Change tracking can be disabled if not needed
- Compression can be toggled for performance/size tradeoff
- Object serialization handles complex object graphs
- Auto-save intervals should be tuned for your game

## Security Notes

**Important:** The included encryption is basic XOR encryption for demonstration purposes only. For production games:

1. Use proper encryption (AES-256, etc.)
2. Secure authentication tokens
3. Use HTTPS for cloud communication
4. Validate all loaded data
5. Handle save file tampering
6. Implement server-side validation for multiplayer

## Example Project Structure

```
YourUnityProject/
├── Assets/
│   └── Scripts/
│       └── SaveSystem/
│           ├── SaveManager.cs
│           ├── SaveSlotManager.cs
│           ├── BinarySerializer.cs
│           ├── JSONSerializer.cs
│           ├── ObjectSerializer.cs
│           ├── CloudSaveManager.cs
│           ├── SyncManager.cs
│           ├── ConflictResolver.cs
│           ├── AutoSaveManager.cs
│           ├── BackupManager.cs
│           └── SaveStateTracker.cs
```

## License

Part of Unity Save System Intelligence - Module #173
