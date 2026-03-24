"""
Unity Save System Intelligence - Save Manager Generators
Module #173

Generates Unity C# code for save management systems:
- Save manager
- Save slot manager
- Player prefs wrapper
"""


class SaveManagerGenerator:
    """Generate Unity C# code for save management"""
    
    def __init__(self):
        self.namespace = "Game.SaveSystem"
    
    def generate_save_manager(self) -> str:
        """
        Generate SaveManager
        
        Features:
        - Save/load game state
        - Multiple save formats
        - Save validation
        - Async operations
        """
        
        return '''using UnityEngine;
using System;
using System.IO;
using System.Threading.Tasks;

namespace Game.SaveSystem
{
    /// <summary>
    /// Central save manager for game state persistence
    /// </summary>
    public class SaveManager : MonoBehaviour
    {
        private static SaveManager instance;
        public static SaveManager Instance
        {
            get
            {
                if (instance == null)
                {
                    GameObject go = new GameObject("SaveManager");
                    instance = go.AddComponent<SaveManager>();
                }
                return instance;
            }
        }
        
        [System.Serializable]
        public class SaveData
        {
            public string saveVersion = "1.0.0";
            public long timestamp;
            public int playTime;
            public string sceneName;
            
            // Add your game-specific data here
            public PlayerData playerData;
            public WorldData worldData;
        }
        
        [System.Serializable]
        public class PlayerData
        {
            public Vector3 position;
            public int level;
            public int experience;
            public int health;
            public int maxHealth;
        }
        
        [System.Serializable]
        public class WorldData
        {
            public bool[] completedLevels;
            public int[] collectibles;
        }
        
        [Header("Settings")]
        [SerializeField] private string saveFileName = "savegame.json";
        [SerializeField] private bool encryptData = false;
        [SerializeField] private bool prettyPrint = true;
        
        private SaveData currentSave;
        private string savePath;
        
        // Events
        public event Action<SaveData> OnSaveCompleted;
        public event Action<SaveData> OnLoadCompleted;
        public event Action<string> OnSaveError;
        
        private void Awake()
        {
            if (instance == null)
            {
                instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else if (instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            savePath = Path.Combine(Application.persistentDataPath, saveFileName);
        }
        
        /// <summary>
        /// Save game synchronously
        /// </summary>
        public bool SaveGame(SaveData data)
        {
            try
            {
                data.timestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
                
                string json = JsonUtility.ToJson(data, prettyPrint);
                
                if (encryptData)
                {
                    json = EncryptData(json);
                }
                
                File.WriteAllText(savePath, json);
                
                currentSave = data;
                OnSaveCompleted?.Invoke(data);
                
                Debug.Log($"Game saved to: {savePath}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Save failed: {e.Message}");
                OnSaveError?.Invoke(e.Message);
                return false;
            }
        }
        
        /// <summary>
        /// Save game asynchronously
        /// </summary>
        public async Task<bool> SaveGameAsync(SaveData data)
        {
            try
            {
                data.timestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
                
                string json = JsonUtility.ToJson(data, prettyPrint);
                
                if (encryptData)
                {
                    json = EncryptData(json);
                }
                
                await Task.Run(() => File.WriteAllText(savePath, json));
                
                currentSave = data;
                OnSaveCompleted?.Invoke(data);
                
                Debug.Log($"Game saved to: {savePath}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Save failed: {e.Message}");
                OnSaveError?.Invoke(e.Message);
                return false;
            }
        }
        
        /// <summary>
        /// Load game synchronously
        /// </summary>
        public SaveData LoadGame()
        {
            try
            {
                if (!File.Exists(savePath))
                {
                    Debug.LogWarning("Save file not found");
                    return null;
                }
                
                string json = File.ReadAllText(savePath);
                
                if (encryptData)
                {
                    json = DecryptData(json);
                }
                
                SaveData data = JsonUtility.FromJson<SaveData>(json);
                
                if (!ValidateSaveData(data))
                {
                    Debug.LogError("Save data validation failed");
                    return null;
                }
                
                currentSave = data;
                OnLoadCompleted?.Invoke(data);
                
                Debug.Log("Game loaded successfully");
                return data;
            }
            catch (Exception e)
            {
                Debug.LogError($"Load failed: {e.Message}");
                OnSaveError?.Invoke(e.Message);
                return null;
            }
        }
        
        /// <summary>
        /// Load game asynchronously
        /// </summary>
        public async Task<SaveData> LoadGameAsync()
        {
            try
            {
                if (!File.Exists(savePath))
                {
                    Debug.LogWarning("Save file not found");
                    return null;
                }
                
                string json = await Task.Run(() => File.ReadAllText(savePath));
                
                if (encryptData)
                {
                    json = DecryptData(json);
                }
                
                SaveData data = JsonUtility.FromJson<SaveData>(json);
                
                if (!ValidateSaveData(data))
                {
                    Debug.LogError("Save data validation failed");
                    return null;
                }
                
                currentSave = data;
                OnLoadCompleted?.Invoke(data);
                
                Debug.Log("Game loaded successfully");
                return data;
            }
            catch (Exception e)
            {
                Debug.LogError($"Load failed: {e.Message}");
                OnSaveError?.Invoke(e.Message);
                return null;
            }
        }
        
        /// <summary>
        /// Delete save file
        /// </summary>
        public bool DeleteSave()
        {
            try
            {
                if (File.Exists(savePath))
                {
                    File.Delete(savePath);
                    currentSave = null;
                    Debug.Log("Save deleted");
                    return true;
                }
                return false;
            }
            catch (Exception e)
            {
                Debug.LogError($"Delete failed: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Check if save exists
        /// </summary>
        public bool SaveExists()
        {
            return File.Exists(savePath);
        }
        
        /// <summary>
        /// Get save file info
        /// </summary>
        public FileInfo GetSaveFileInfo()
        {
            if (File.Exists(savePath))
            {
                return new FileInfo(savePath);
            }
            return null;
        }
        
        /// <summary>
        /// Create new save data
        /// </summary>
        public SaveData CreateNewSave()
        {
            return new SaveData
            {
                saveVersion = "1.0.0",
                timestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds(),
                playTime = 0,
                playerData = new PlayerData
                {
                    level = 1,
                    experience = 0,
                    health = 100,
                    maxHealth = 100
                },
                worldData = new WorldData()
            };
        }
        
        private bool ValidateSaveData(SaveData data)
        {
            if (data == null)
                return false;
            
            // Check version compatibility
            if (string.IsNullOrEmpty(data.saveVersion))
                return false;
            
            // Add more validation as needed
            
            return true;
        }
        
        private string EncryptData(string data)
        {
            // Simple XOR encryption (replace with proper encryption in production)
            byte[] bytes = System.Text.Encoding.UTF8.GetBytes(data);
            byte key = 0xAA;
            
            for (int i = 0; i < bytes.Length; i++)
            {
                bytes[i] ^= key;
            }
            
            return Convert.ToBase64String(bytes);
        }
        
        private string DecryptData(string data)
        {
            byte[] bytes = Convert.FromBase64String(data);
            byte key = 0xAA;
            
            for (int i = 0; i < bytes.Length; i++)
            {
                bytes[i] ^= key;
            }
            
            return System.Text.Encoding.UTF8.GetString(bytes);
        }
        
        /// <summary>
        /// Get current save data
        /// </summary>
        public SaveData GetCurrentSave()
        {
            return currentSave;
        }
    }
}'''
    
    def generate_save_slot_manager(self) -> str:
        """
        Generate SaveSlotManager
        
        Features:
        - Multiple save slots
        - Slot metadata
        - Slot selection
        - Slot copying
        """
        
        return '''using UnityEngine;
using System;
using System.IO;
using System.Collections.Generic;

namespace Game.SaveSystem
{
    /// <summary>
    /// Manage multiple save slots
    /// </summary>
    public class SaveSlotManager : MonoBehaviour
    {
        [System.Serializable]
        public class SlotMetadata
        {
            public int slotIndex;
            public string slotName;
            public long timestamp;
            public int playTime;
            public int playerLevel;
            public string sceneName;
            public bool isEmpty;
        }
        
        [Header("Settings")]
        [SerializeField] private int maxSlots = 3;
        [SerializeField] private string saveDirectory = "Saves";
        
        private Dictionary<int, SlotMetadata> slotMetadata = new Dictionary<int, SlotMetadata>();
        private int currentSlot = -1;
        
        // Events
        public event Action<int> OnSlotSelected;
        public event Action<int> OnSlotDeleted;
        
        private string saveDirPath;
        
        private void Awake()
        {
            saveDirPath = Path.Combine(Application.persistentDataPath, saveDirectory);
            
            if (!Directory.Exists(saveDirPath))
            {
                Directory.CreateDirectory(saveDirPath);
            }
            
            LoadAllMetadata();
        }
        
        /// <summary>
        /// Get slot file path
        /// </summary>
        private string GetSlotPath(int slotIndex)
        {
            return Path.Combine(saveDirPath, $"slot_{slotIndex}.json");
        }
        
        /// <summary>
        /// Get metadata file path
        /// </summary>
        private string GetMetadataPath(int slotIndex)
        {
            return Path.Combine(saveDirPath, $"slot_{slotIndex}_meta.json");
        }
        
        /// <summary>
        /// Save to specific slot
        /// </summary>
        public bool SaveToSlot(int slotIndex, SaveManager.SaveData saveData)
        {
            if (slotIndex < 0 || slotIndex >= maxSlots)
            {
                Debug.LogError($"Invalid slot index: {slotIndex}");
                return false;
            }
            
            try
            {
                string slotPath = GetSlotPath(slotIndex);
                string json = JsonUtility.ToJson(saveData, true);
                File.WriteAllText(slotPath, json);
                
                // Update metadata
                SlotMetadata meta = new SlotMetadata
                {
                    slotIndex = slotIndex,
                    slotName = $"Save {slotIndex + 1}",
                    timestamp = saveData.timestamp,
                    playTime = saveData.playTime,
                    playerLevel = saveData.playerData?.level ?? 1,
                    sceneName = saveData.sceneName,
                    isEmpty = false
                };
                
                SaveMetadata(slotIndex, meta);
                slotMetadata[slotIndex] = meta;
                
                Debug.Log($"Saved to slot {slotIndex}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Failed to save to slot {slotIndex}: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Load from specific slot
        /// </summary>
        public SaveManager.SaveData LoadFromSlot(int slotIndex)
        {
            if (slotIndex < 0 || slotIndex >= maxSlots)
            {
                Debug.LogError($"Invalid slot index: {slotIndex}");
                return null;
            }
            
            try
            {
                string slotPath = GetSlotPath(slotIndex);
                
                if (!File.Exists(slotPath))
                {
                    Debug.LogWarning($"Slot {slotIndex} is empty");
                    return null;
                }
                
                string json = File.ReadAllText(slotPath);
                SaveManager.SaveData data = JsonUtility.FromJson<SaveManager.SaveData>(json);
                
                currentSlot = slotIndex;
                OnSlotSelected?.Invoke(slotIndex);
                
                Debug.Log($"Loaded from slot {slotIndex}");
                return data;
            }
            catch (Exception e)
            {
                Debug.LogError($"Failed to load from slot {slotIndex}: {e.Message}");
                return null;
            }
        }
        
        /// <summary>
        /// Delete specific slot
        /// </summary>
        public bool DeleteSlot(int slotIndex)
        {
            if (slotIndex < 0 || slotIndex >= maxSlots)
            {
                Debug.LogError($"Invalid slot index: {slotIndex}");
                return false;
            }
            
            try
            {
                string slotPath = GetSlotPath(slotIndex);
                string metaPath = GetMetadataPath(slotIndex);
                
                if (File.Exists(slotPath))
                {
                    File.Delete(slotPath);
                }
                
                if (File.Exists(metaPath))
                {
                    File.Delete(metaPath);
                }
                
                slotMetadata.Remove(slotIndex);
                OnSlotDeleted?.Invoke(slotIndex);
                
                Debug.Log($"Deleted slot {slotIndex}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Failed to delete slot {slotIndex}: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Copy slot to another slot
        /// </summary>
        public bool CopySlot(int fromSlot, int toSlot)
        {
            if (fromSlot < 0 || fromSlot >= maxSlots || toSlot < 0 || toSlot >= maxSlots)
            {
                Debug.LogError("Invalid slot indices");
                return false;
            }
            
            try
            {
                string fromPath = GetSlotPath(fromSlot);
                string toPath = GetSlotPath(toSlot);
                
                if (!File.Exists(fromPath))
                {
                    Debug.LogError($"Source slot {fromSlot} is empty");
                    return false;
                }
                
                File.Copy(fromPath, toPath, true);
                
                // Copy metadata
                if (slotMetadata.TryGetValue(fromSlot, out SlotMetadata meta))
                {
                    SlotMetadata newMeta = new SlotMetadata
                    {
                        slotIndex = toSlot,
                        slotName = $"Save {toSlot + 1} (Copy)",
                        timestamp = meta.timestamp,
                        playTime = meta.playTime,
                        playerLevel = meta.playerLevel,
                        sceneName = meta.sceneName,
                        isEmpty = false
                    };
                    
                    SaveMetadata(toSlot, newMeta);
                    slotMetadata[toSlot] = newMeta;
                }
                
                Debug.Log($"Copied slot {fromSlot} to {toSlot}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Failed to copy slot: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Get slot metadata
        /// </summary>
        public SlotMetadata GetSlotMetadata(int slotIndex)
        {
            if (slotMetadata.TryGetValue(slotIndex, out SlotMetadata meta))
            {
                return meta;
            }
            
            return new SlotMetadata
            {
                slotIndex = slotIndex,
                slotName = $"Empty Slot {slotIndex + 1}",
                isEmpty = true
            };
        }
        
        /// <summary>
        /// Get all slot metadata
        /// </summary>
        public SlotMetadata[] GetAllSlotsMetadata()
        {
            SlotMetadata[] allMetadata = new SlotMetadata[maxSlots];
            
            for (int i = 0; i < maxSlots; i++)
            {
                allMetadata[i] = GetSlotMetadata(i);
            }
            
            return allMetadata;
        }
        
        /// <summary>
        /// Check if slot is empty
        /// </summary>
        public bool IsSlotEmpty(int slotIndex)
        {
            return !File.Exists(GetSlotPath(slotIndex));
        }
        
        private void SaveMetadata(int slotIndex, SlotMetadata meta)
        {
            try
            {
                string metaPath = GetMetadataPath(slotIndex);
                string json = JsonUtility.ToJson(meta, true);
                File.WriteAllText(metaPath, json);
            }
            catch (Exception e)
            {
                Debug.LogError($"Failed to save metadata: {e.Message}");
            }
        }
        
        private void LoadAllMetadata()
        {
            for (int i = 0; i < maxSlots; i++)
            {
                string metaPath = GetMetadataPath(i);
                
                if (File.Exists(metaPath))
                {
                    try
                    {
                        string json = File.ReadAllText(metaPath);
                        SlotMetadata meta = JsonUtility.FromJson<SlotMetadata>(json);
                        slotMetadata[i] = meta;
                    }
                    catch (Exception e)
                    {
                        Debug.LogError($"Failed to load metadata for slot {i}: {e.Message}");
                    }
                }
            }
        }
        
        /// <summary>
        /// Get current slot index
        /// </summary>
        public int GetCurrentSlot()
        {
            return currentSlot;
        }
        
        /// <summary>
        /// Set current slot
        /// </summary>
        public void SetCurrentSlot(int slotIndex)
        {
            if (slotIndex >= 0 && slotIndex < maxSlots)
            {
                currentSlot = slotIndex;
                OnSlotSelected?.Invoke(slotIndex);
            }
        }
    }
}'''
    
    def generate_all_save_manager_systems(self) -> dict:
        """Generate all save manager systems"""
        
        return {
            "SaveManager.cs": self.generate_save_manager(),
            "SaveSlotManager.cs": self.generate_save_slot_manager()
        }


if __name__ == "__main__":
    generator = SaveManagerGenerator()
    
    print("Unity Save System Intelligence - Save Manager")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. SaveManager - Save/load with encryption")
    print("  2. SaveSlotManager - Multiple save slots")
    print("\n" + "=" * 60)
