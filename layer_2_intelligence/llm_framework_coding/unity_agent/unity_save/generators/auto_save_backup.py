"""
Unity Save System Intelligence - Auto-Save & Backup Generators
Module #173

Generates Unity C# code for auto-save and backup systems:
- Auto-save manager
- Backup manager
- Save state tracker
"""


class AutoSaveBackupGenerator:
    """Generate Unity C# code for auto-save and backup systems"""
    
    def __init__(self):
        self.namespace = "Game.SaveSystem"
    
    def generate_auto_save_manager(self) -> str:
        """
        Generate AutoSaveManager
        
        Features:
        - Automatic saving
        - Configurable intervals
        - Event-based saves
        - Save conditions
        """
        
        return '''using UnityEngine;
using System;
using System.Collections;

namespace Game.SaveSystem
{
    /// <summary>
    /// Automatic save management
    /// </summary>
    public class AutoSaveManager : MonoBehaviour
    {
        public enum SaveTrigger
        {
            Timer,
            LevelComplete,
            Checkpoint,
            QuitGame,
            LowHealth,
            Achievement
        }
        
        [System.Serializable]
        public class AutoSaveSettings
        {
            public bool enabled = true;
            public float saveInterval = 300f; // 5 minutes
            public bool saveOnCheckpoint = true;
            public bool saveOnLevelComplete = true;
            public bool saveOnQuit = true;
            public bool requireMinPlayTime = true;
            public float minPlayTime = 60f; // 1 minute
        }
        
        [Header("Settings")]
        [SerializeField] private AutoSaveSettings settings = new AutoSaveSettings();
        [SerializeField] private int maxAutoSaves = 3;
        [SerializeField] private bool showAutoSaveIndicator = true;
        
        private float nextAutoSaveTime = 0f;
        private float sessionStartTime = 0f;
        private bool isSaving = false;
        private Coroutine autoSaveCoroutine;
        
        // Events
        public event Action OnAutoSaveStarted;
        public event Action<bool> OnAutoSaveCompleted;
        public event Action<SaveTrigger> OnSaveTriggered;
        
        private void Start()
        {
            sessionStartTime = Time.time;
            
            if (settings.enabled)
            {
                nextAutoSaveTime = Time.time + settings.saveInterval;
            }
        }
        
        private void Update()
        {
            if (settings.enabled && !isSaving && Time.time >= nextAutoSaveTime)
            {
                TriggerAutoSave(SaveTrigger.Timer);
                nextAutoSaveTime = Time.time + settings.saveInterval;
            }
        }
        
        private void OnApplicationQuit()
        {
            if (settings.saveOnQuit)
            {
                // Synchronous save on quit
                PerformSave();
            }
        }
        
        private void OnApplicationPause(bool pauseStatus)
        {
            if (pauseStatus && settings.saveOnQuit)
            {
                // Save when app is paused (mobile)
                PerformSave();
            }
        }
        
        /// <summary>
        /// Trigger auto-save
        /// </summary>
        public void TriggerAutoSave(SaveTrigger trigger)
        {
            // Check conditions
            if (!CanAutoSave())
            {
                return;
            }
            
            // Check trigger-specific settings
            if (trigger == SaveTrigger.LevelComplete && !settings.saveOnLevelComplete)
                return;
            if (trigger == SaveTrigger.Checkpoint && !settings.saveOnCheckpoint)
                return;
            if (trigger == SaveTrigger.QuitGame && !settings.saveOnQuit)
                return;
            
            OnSaveTriggered?.Invoke(trigger);
            
            if (autoSaveCoroutine != null)
            {
                StopCoroutine(autoSaveCoroutine);
            }
            
            autoSaveCoroutine = StartCoroutine(AutoSaveCoroutine());
        }
        
        private IEnumerator AutoSaveCoroutine()
        {
            isSaving = true;
            OnAutoSaveStarted?.Invoke();
            
            if (showAutoSaveIndicator)
            {
                ShowSaveIndicator();
            }
            
            // Wait a frame to avoid blocking
            yield return null;
            
            bool success = PerformSave();
            
            // Show indicator for a bit
            if (showAutoSaveIndicator)
            {
                yield return new WaitForSeconds(1f);
                HideSaveIndicator();
            }
            
            isSaving = false;
            OnAutoSaveCompleted?.Invoke(success);
        }
        
        private bool PerformSave()
        {
            try
            {
                // Get current save data
                SaveManager.SaveData saveData = SaveManager.Instance.GetCurrentSave();
                
                if (saveData == null)
                {
                    saveData = SaveManager.Instance.CreateNewSave();
                }
                
                // Update play time
                saveData.playTime += (int)(Time.time - sessionStartTime);
                saveData.timestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
                
                // Save to auto-save slot
                SaveSlotManager slotManager = FindObjectOfType<SaveSlotManager>();
                if (slotManager != null)
                {
                    // Use rotating auto-save slots
                    int autoSaveSlot = GetNextAutoSaveSlot();
                    return slotManager.SaveToSlot(autoSaveSlot, saveData);
                }
                else
                {
                    return SaveManager.Instance.SaveGame(saveData);
                }
            }
            catch (Exception e)
            {
                Debug.LogError($"Auto-save failed: {e.Message}");
                return false;
            }
        }
        
        private int GetNextAutoSaveSlot()
        {
            // Rotate through auto-save slots (e.g., slots 10-12 for auto-saves)
            int baseSlot = 10;
            long currentTime = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            return baseSlot + ((int)(currentTime / settings.saveInterval) % maxAutoSaves);
        }
        
        private bool CanAutoSave()
        {
            if (!settings.enabled)
                return false;
            
            if (isSaving)
                return false;
            
            // Check minimum play time
            if (settings.requireMinPlayTime)
            {
                float playTime = Time.time - sessionStartTime;
                if (playTime < settings.minPlayTime)
                {
                    return false;
                }
            }
            
            // Add custom conditions here (e.g., not in combat, not in cutscene)
            
            return true;
        }
        
        private void ShowSaveIndicator()
        {
            // TODO: Show UI indicator
            Debug.Log("Auto-saving...");
        }
        
        private void HideSaveIndicator()
        {
            // TODO: Hide UI indicator
        }
        
        /// <summary>
        /// Enable/disable auto-save
        /// </summary>
        public void SetAutoSaveEnabled(bool enabled)
        {
            settings.enabled = enabled;
            
            if (enabled)
            {
                nextAutoSaveTime = Time.time + settings.saveInterval;
            }
        }
        
        /// <summary>
        /// Set auto-save interval
        /// </summary>
        public void SetAutoSaveInterval(float seconds)
        {
            settings.saveInterval = Mathf.Max(60f, seconds);
            nextAutoSaveTime = Time.time + settings.saveInterval;
        }
        
        /// <summary>
        /// Force immediate auto-save
        /// </summary>
        public void ForceAutoSave()
        {
            TriggerAutoSave(SaveTrigger.Timer);
        }
        
        /// <summary>
        /// Get time until next auto-save
        /// </summary>
        public float GetTimeUntilNextSave()
        {
            return Mathf.Max(0f, nextAutoSaveTime - Time.time);
        }
        
        /// <summary>
        /// Check if currently saving
        /// </summary>
        public bool IsSaving()
        {
            return isSaving;
        }
    }
}'''
    
    def generate_backup_manager(self) -> str:
        """
        Generate BackupManager
        
        Features:
        - Automatic backups
        - Backup rotation
        - Restore from backup
        - Backup validation
        """
        
        return '''using UnityEngine;
using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;

namespace Game.SaveSystem
{
    /// <summary>
    /// Manage save file backups
    /// </summary>
    public class BackupManager : MonoBehaviour
    {
        [System.Serializable]
        public class BackupInfo
        {
            public string backupPath;
            public long timestamp;
            public long fileSize;
            public string originalFileName;
        }
        
        [Header("Settings")]
        [SerializeField] private int maxBackups = 5;
        [SerializeField] private bool compressBackups = true;
        [SerializeField] private bool autoBackupOnSave = true;
        [SerializeField] private string backupDirectory = "Backups";
        
        private List<BackupInfo> backupList = new List<BackupInfo>();
        private string backupDirPath;
        
        // Events
        public event Action<BackupInfo> OnBackupCreated;
        public event Action<BackupInfo> OnBackupRestored;
        public event Action<BackupInfo> OnBackupDeleted;
        
        private void Awake()
        {
            backupDirPath = Path.Combine(Application.persistentDataPath, backupDirectory);
            
            if (!Directory.Exists(backupDirPath))
            {
                Directory.CreateDirectory(backupDirPath);
            }
            
            LoadBackupList();
            
            if (autoBackupOnSave)
            {
                SaveManager.Instance.OnSaveCompleted += OnSaveCompleted;
            }
        }
        
        private void OnDestroy()
        {
            if (SaveManager.Instance != null)
            {
                SaveManager.Instance.OnSaveCompleted -= OnSaveCompleted;
            }
        }
        
        private void OnSaveCompleted(SaveManager.SaveData data)
        {
            CreateBackup("autosave");
        }
        
        /// <summary>
        /// Create backup of save file
        /// </summary>
        public BackupInfo CreateBackup(string sourceFileName)
        {
            try
            {
                string sourcePath = Path.Combine(Application.persistentDataPath, sourceFileName + ".json");
                
                if (!File.Exists(sourcePath))
                {
                    Debug.LogError($"Source file not found: {sourcePath}");
                    return null;
                }
                
                // Generate backup filename
                string timestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds().ToString();
                string backupFileName = $"{sourceFileName}_backup_{timestamp}.json";
                string backupPath = Path.Combine(backupDirPath, backupFileName);
                
                // Copy file
                File.Copy(sourcePath, backupPath, true);
                
                FileInfo fileInfo = new FileInfo(backupPath);
                
                BackupInfo backup = new BackupInfo
                {
                    backupPath = backupPath,
                    timestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds(),
                    fileSize = fileInfo.Length,
                    originalFileName = sourceFileName
                };
                
                backupList.Add(backup);
                OnBackupCreated?.Invoke(backup);
                
                // Manage backup rotation
                if (backupList.Count > maxBackups)
                {
                    RemoveOldestBackup();
                }
                
                Debug.Log($"Backup created: {backupPath}");
                return backup;
            }
            catch (Exception e)
            {
                Debug.LogError($"Backup creation failed: {e.Message}");
                return null;
            }
        }
        
        /// <summary>
        /// Restore from backup
        /// </summary>
        public bool RestoreBackup(BackupInfo backup)
        {
            try
            {
                if (!File.Exists(backup.backupPath))
                {
                    Debug.LogError($"Backup file not found: {backup.backupPath}");
                    return false;
                }
                
                // Restore to original location
                string restorePath = Path.Combine(Application.persistentDataPath, backup.originalFileName + ".json");
                
                // Create backup of current save before restoring
                if (File.Exists(restorePath))
                {
                    CreateBackup(backup.originalFileName);
                }
                
                File.Copy(backup.backupPath, restorePath, true);
                
                OnBackupRestored?.Invoke(backup);
                
                Debug.Log($"Backup restored: {backup.backupPath}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Backup restore failed: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Delete specific backup
        /// </summary>
        public bool DeleteBackup(BackupInfo backup)
        {
            try
            {
                if (File.Exists(backup.backupPath))
                {
                    File.Delete(backup.backupPath);
                }
                
                backupList.Remove(backup);
                OnBackupDeleted?.Invoke(backup);
                
                Debug.Log($"Backup deleted: {backup.backupPath}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Backup deletion failed: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Get all backups
        /// </summary>
        public List<BackupInfo> GetAllBackups()
        {
            return new List<BackupInfo>(backupList);
        }
        
        /// <summary>
        /// Get backups for specific file
        /// </summary>
        public List<BackupInfo> GetBackupsForFile(string fileName)
        {
            return backupList.Where(b => b.originalFileName == fileName).ToList();
        }
        
        /// <summary>
        /// Get latest backup
        /// </summary>
        public BackupInfo GetLatestBackup()
        {
            if (backupList.Count == 0)
                return null;
            
            return backupList.OrderByDescending(b => b.timestamp).First();
        }
        
        /// <summary>
        /// Clear all backups
        /// </summary>
        public void ClearAllBackups()
        {
            foreach (BackupInfo backup in backupList.ToList())
            {
                DeleteBackup(backup);
            }
            
            backupList.Clear();
        }
        
        /// <summary>
        /// Validate backup integrity
        /// </summary>
        public bool ValidateBackup(BackupInfo backup)
        {
            try
            {
                if (!File.Exists(backup.backupPath))
                    return false;
                
                FileInfo fileInfo = new FileInfo(backup.backupPath);
                
                // Check file size matches
                if (fileInfo.Length != backup.fileSize)
                {
                    Debug.LogWarning($"Backup file size mismatch: {backup.backupPath}");
                    return false;
                }
                
                // Try to read and parse the file
                string json = File.ReadAllText(backup.backupPath);
                SaveManager.SaveData data = JsonUtility.FromJson<SaveManager.SaveData>(json);
                
                if (data == null)
                    return false;
                
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Backup validation failed: {e.Message}");
                return false;
            }
        }
        
        private void RemoveOldestBackup()
        {
            if (backupList.Count == 0)
                return;
            
            BackupInfo oldest = backupList.OrderBy(b => b.timestamp).First();
            DeleteBackup(oldest);
        }
        
        private void LoadBackupList()
        {
            backupList.Clear();
            
            if (!Directory.Exists(backupDirPath))
                return;
            
            string[] backupFiles = Directory.GetFiles(backupDirPath, "*_backup_*.json");
            
            foreach (string filePath in backupFiles)
            {
                try
                {
                    FileInfo fileInfo = new FileInfo(filePath);
                    string fileName = Path.GetFileNameWithoutExtension(filePath);
                    
                    // Parse timestamp from filename
                    string[] parts = fileName.Split('_');
                    if (parts.Length >= 3 && long.TryParse(parts[parts.Length - 1], out long timestamp))
                    {
                        string originalName = string.Join("_", parts.Take(parts.Length - 2));
                        
                        BackupInfo backup = new BackupInfo
                        {
                            backupPath = filePath,
                            timestamp = timestamp,
                            fileSize = fileInfo.Length,
                            originalFileName = originalName
                        };
                        
                        backupList.Add(backup);
                    }
                }
                catch (Exception e)
                {
                    Debug.LogError($"Failed to load backup info: {e.Message}");
                }
            }
            
            Debug.Log($"Loaded {backupList.Count} backup(s)");
        }
        
        /// <summary>
        /// Get total backup size
        /// </summary>
        public long GetTotalBackupSize()
        {
            return backupList.Sum(b => b.fileSize);
        }
    }
}'''
    
    def generate_save_state_tracker(self) -> str:
        """
        Generate SaveStateTracker
        
        Features:
        - Track save state changes
        - Dirty flag management
        - Change notifications
        - Save validation
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.SaveSystem
{
    /// <summary>
    /// Track save state and changes
    /// </summary>
    public class SaveStateTracker : MonoBehaviour
    {
        [System.Serializable]
        public class StateChange
        {
            public string propertyName;
            public object oldValue;
            public object newValue;
            public long timestamp;
        }
        
        [Header("Settings")]
        [SerializeField] private bool trackChanges = true;
        [SerializeField] private int maxChangeHistory = 100;
        [SerializeField] private bool autoMarkDirty = true;
        
        private bool isDirty = false;
        private List<StateChange> changeHistory = new List<StateChange>();
        private SaveManager.SaveData lastSavedState;
        private float lastChangeTime = 0f;
        
        // Events
        public event Action OnDirtyStateChanged;
        public event Action<StateChange> OnStateChanged;
        public event Action OnSaveRequired;
        
        private void Start()
        {
            // Subscribe to save events
            if (SaveManager.Instance != null)
            {
                SaveManager.Instance.OnSaveCompleted += OnSaveCompleted;
            }
        }
        
        private void OnDestroy()
        {
            if (SaveManager.Instance != null)
            {
                SaveManager.Instance.OnSaveCompleted -= OnSaveCompleted;
            }
        }
        
        private void OnSaveCompleted(SaveManager.SaveData data)
        {
            lastSavedState = data;
            ClearDirtyFlag();
            changeHistory.Clear();
        }
        
        /// <summary>
        /// Track a state change
        /// </summary>
        public void TrackChange(string propertyName, object oldValue, object newValue)
        {
            if (!trackChanges)
                return;
            
            StateChange change = new StateChange
            {
                propertyName = propertyName,
                oldValue = oldValue,
                newValue = newValue,
                timestamp = DateTimeOffset.UtcNow.ToUnixTimeSeconds()
            };
            
            changeHistory.Add(change);
            
            // Limit history size
            if (changeHistory.Count > maxChangeHistory)
            {
                changeHistory.RemoveAt(0);
            }
            
            lastChangeTime = Time.time;
            
            if (autoMarkDirty)
            {
                SetDirtyFlag(true);
            }
            
            OnStateChanged?.Invoke(change);
        }
        
        /// <summary>
        /// Set dirty flag
        /// </summary>
        public void SetDirtyFlag(bool dirty)
        {
            if (isDirty != dirty)
            {
                isDirty = dirty;
                OnDirtyStateChanged?.Invoke();
                
                if (dirty)
                {
                    OnSaveRequired?.Invoke();
                }
            }
        }
        
        /// <summary>
        /// Clear dirty flag
        /// </summary>
        public void ClearDirtyFlag()
        {
            SetDirtyFlag(false);
        }
        
        /// <summary>
        /// Check if save is needed
        /// </summary>
        public bool IsDirty()
        {
            return isDirty;
        }
        
        /// <summary>
        /// Get change history
        /// </summary>
        public List<StateChange> GetChangeHistory()
        {
            return new List<StateChange>(changeHistory);
        }
        
        /// <summary>
        /// Get recent changes
        /// </summary>
        public List<StateChange> GetRecentChanges(int count)
        {
            int startIndex = Mathf.Max(0, changeHistory.Count - count);
            return changeHistory.GetRange(startIndex, changeHistory.Count - startIndex);
        }
        
        /// <summary>
        /// Get time since last change
        /// </summary>
        public float GetTimeSinceLastChange()
        {
            return Time.time - lastChangeTime;
        }
        
        /// <summary>
        /// Validate current state
        /// </summary>
        public bool ValidateCurrentState()
        {
            try
            {
                SaveManager.SaveData currentData = SaveManager.Instance.GetCurrentSave();
                
                if (currentData == null)
                    return false;
                
                // Perform validation checks
                if (string.IsNullOrEmpty(currentData.saveVersion))
                    return false;
                
                if (currentData.timestamp <= 0)
                    return false;
                
                // Add custom validation
                
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"State validation failed: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Compare current state with last saved
        /// </summary>
        public bool HasChangedSinceLastSave()
        {
            if (lastSavedState == null)
                return true;
            
            SaveManager.SaveData currentData = SaveManager.Instance.GetCurrentSave();
            
            if (currentData == null)
                return false;
            
            // Compare relevant fields
            if (currentData.timestamp != lastSavedState.timestamp)
                return true;
            
            if (currentData.playTime != lastSavedState.playTime)
                return true;
            
            // Add more comparisons as needed
            
            return false;
        }
        
        /// <summary>
        /// Get change count
        /// </summary>
        public int GetChangeCount()
        {
            return changeHistory.Count;
        }
        
        /// <summary>
        /// Clear change history
        /// </summary>
        public void ClearChangeHistory()
        {
            changeHistory.Clear();
            lastChangeTime = 0f;
        }
        
        /// <summary>
        /// Get changes for property
        /// </summary>
        public List<StateChange> GetChangesForProperty(string propertyName)
        {
            List<StateChange> propertyChanges = new List<StateChange>();
            
            foreach (StateChange change in changeHistory)
            {
                if (change.propertyName == propertyName)
                {
                    propertyChanges.Add(change);
                }
            }
            
            return propertyChanges;
        }
    }
}'''
    
    def generate_all_auto_save_backup_systems(self) -> dict:
        """Generate all auto-save and backup systems"""
        
        return {
            "AutoSaveManager.cs": self.generate_auto_save_manager(),
            "BackupManager.cs": self.generate_backup_manager(),
            "SaveStateTracker.cs": self.generate_save_state_tracker()
        }


if __name__ == "__main__":
    generator = AutoSaveBackupGenerator()
    
    print("Unity Save System Intelligence - Auto-Save & Backup")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. AutoSaveManager - Automatic periodic saves")
    print("  2. BackupManager - Save file backups & restore")
    print("  3. SaveStateTracker - Track changes & dirty state")
    print("\n" + "=" * 60)
