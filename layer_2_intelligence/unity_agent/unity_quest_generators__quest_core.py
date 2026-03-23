"""
Unity Quest System Intelligence - Quest Core Generators
Module #174

Generates Unity C# code for core quest systems:
- Quest data
- Quest manager
- Quest objective
"""


class QuestCoreGenerator:
    """Generate Unity C# code for quest core systems"""
    
    def __init__(self):
        self.namespace = "Game.QuestSystem"
    
    def generate_quest_data(self) -> str:
        """
        Generate QuestData
        
        Features:
        - Quest definitions
        - Quest metadata
        - Serialization support
        - Quest types
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.QuestSystem
{
    /// <summary>
    /// Quest data and definition
    /// </summary>
    [CreateAssetMenu(fileName = "NewQuest", menuName = "Quest System/Quest Data")]
    public class QuestData : ScriptableObject
    {
        public enum QuestType
        {
            Main,
            Side,
            Daily,
            Repeatable,
            Hidden
        }
        
        public enum QuestDifficulty
        {
            Easy,
            Normal,
            Hard,
            Epic,
            Legendary
        }
        
        [Header("Basic Info")]
        public string questId;
        public string questName;
        [TextArea(3, 6)]
        public string description;
        public QuestType questType = QuestType.Side;
        public QuestDifficulty difficulty = QuestDifficulty.Normal;
        
        [Header("Requirements")]
        public int requiredLevel = 1;
        public List<string> prerequisiteQuestIds = new List<string>();
        public bool canAbandon = true;
        public bool isRepeatable = false;
        public float repeatCooldown = 0f; // In seconds
        
        [Header("Objectives")]
        public List<QuestObjective> objectives = new List<QuestObjective>();
        
        [Header("Rewards")]
        public int experienceReward = 0;
        public int goldReward = 0;
        public List<ItemReward> itemRewards = new List<ItemReward>();
        
        [Header("Display")]
        public Sprite questIcon;
        public Color questColor = Color.white;
        public bool trackByDefault = true;
        
        [Header("Timing")]
        public bool hasTimeLimit = false;
        public float timeLimitSeconds = 0f;
        
        [Header("Location")]
        public string questGiverNPC;
        public Vector3 questGiverLocation;
        
        /// <summary>
        /// Check if player meets requirements
        /// </summary>
        public bool MeetsRequirements(int playerLevel, List<string> completedQuests)
        {
            if (playerLevel < requiredLevel)
                return false;
            
            foreach (string prereqId in prerequisiteQuestIds)
            {
                if (!completedQuests.Contains(prereqId))
                    return false;
            }
            
            return true;
        }
        
        /// <summary>
        /// Get total objective count
        /// </summary>
        public int GetObjectiveCount()
        {
            return objectives.Count;
        }
        
        /// <summary>
        /// Validate quest data
        /// </summary>
        public bool Validate()
        {
            if (string.IsNullOrEmpty(questId))
            {
                Debug.LogError($"Quest {questName} has no ID");
                return false;
            }
            
            if (objectives.Count == 0)
            {
                Debug.LogError($"Quest {questName} has no objectives");
                return false;
            }
            
            return true;
        }
    }
    
    /// <summary>
    /// Quest objective definition
    /// </summary>
    [System.Serializable]
    public class QuestObjective
    {
        public enum ObjectiveType
        {
            Kill,
            Collect,
            Interact,
            Reach,
            Escort,
            Protect,
            Craft,
            Dialog,
            Custom
        }
        
        public string objectiveId;
        public string description;
        public ObjectiveType type;
        
        // Target information
        public string targetId; // Enemy ID, item ID, NPC ID, etc.
        public int requiredCount = 1;
        
        // Location (for Reach objectives)
        public Vector3 targetLocation;
        public float locationRadius = 5f;
        
        // Optional
        public bool isOptional = false;
        public bool isHidden = false;
        
        /// <summary>
        /// Get objective progress text
        /// </summary>
        public string GetProgressText(int currentCount)
        {
            return $"{description} ({currentCount}/{requiredCount})";
        }
    }
    
    /// <summary>
    /// Item reward definition
    /// </summary>
    [System.Serializable]
    public class ItemReward
    {
        public string itemId;
        public int quantity = 1;
        public Sprite icon;
    }
}'''
    
    def generate_quest_manager(self) -> str:
        """
        Generate QuestManager
        
        Features:
        - Quest tracking
        - Quest activation
        - Quest completion
        - Quest state management
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

namespace Game.QuestSystem
{
    /// <summary>
    /// Central quest management system
    /// </summary>
    public class QuestManager : MonoBehaviour
    {
        private static QuestManager instance;
        public static QuestManager Instance
        {
            get
            {
                if (instance == null)
                {
                    GameObject go = new GameObject("QuestManager");
                    instance = go.AddComponent<QuestManager>();
                }
                return instance;
            }
        }
        
        [Header("Quest Database")]
        [SerializeField] private List<QuestData> allQuests = new List<QuestData>();
        
        private Dictionary<string, QuestState> activeQuests = new Dictionary<string, QuestState>();
        private List<string> completedQuests = new List<string>();
        private List<string> failedQuests = new List<string>();
        private Dictionary<string, float> repeatCooldowns = new Dictionary<string, float>();
        
        // Player data
        private int playerLevel = 1;
        
        // Events
        public event Action<QuestData> OnQuestStarted;
        public event Action<QuestData> OnQuestCompleted;
        public event Action<QuestData> OnQuestFailed;
        public event Action<QuestData> OnQuestAbandoned;
        public event Action<QuestData, QuestObjective, int> OnObjectiveUpdated;
        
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
            }
        }
        
        private void Update()
        {
            UpdateQuestTimers();
            UpdateRepeatCooldowns();
        }
        
        /// <summary>
        /// Start a quest
        /// </summary>
        public bool StartQuest(string questId)
        {
            QuestData quest = GetQuestById(questId);
            if (quest == null)
            {
                Debug.LogError($"Quest not found: {questId}");
                return false;
            }
            
            // Check if already active
            if (activeQuests.ContainsKey(questId))
            {
                Debug.LogWarning($"Quest already active: {questId}");
                return false;
            }
            
            // Check if already completed (non-repeatable)
            if (completedQuests.Contains(questId) && !quest.isRepeatable)
            {
                Debug.LogWarning($"Quest already completed: {questId}");
                return false;
            }
            
            // Check repeat cooldown
            if (repeatCooldowns.ContainsKey(questId) && repeatCooldowns[questId] > 0)
            {
                Debug.LogWarning($"Quest on cooldown: {questId}");
                return false;
            }
            
            // Check requirements
            if (!quest.MeetsRequirements(playerLevel, completedQuests))
            {
                Debug.LogWarning($"Quest requirements not met: {questId}");
                return false;
            }
            
            // Create quest state
            QuestState state = new QuestState(quest);
            activeQuests[questId] = state;
            
            OnQuestStarted?.Invoke(quest);
            
            Debug.Log($"Quest started: {quest.questName}");
            return true;
        }
        
        /// <summary>
        /// Complete a quest
        /// </summary>
        public bool CompleteQuest(string questId)
        {
            if (!activeQuests.TryGetValue(questId, out QuestState state))
            {
                Debug.LogError($"Quest not active: {questId}");
                return false;
            }
            
            // Check if all required objectives are complete
            if (!state.AreAllRequiredObjectivesComplete())
            {
                Debug.LogWarning($"Not all objectives complete: {questId}");
                return false;
            }
            
            // Mark as completed
            activeQuests.Remove(questId);
            
            if (!completedQuests.Contains(questId))
            {
                completedQuests.Add(questId);
            }
            
            // Set repeat cooldown if repeatable
            if (state.questData.isRepeatable && state.questData.repeatCooldown > 0)
            {
                repeatCooldowns[questId] = state.questData.repeatCooldown;
            }
            
            // Award rewards
            AwardQuestRewards(state.questData);
            
            OnQuestCompleted?.Invoke(state.questData);
            
            Debug.Log($"Quest completed: {state.questData.questName}");
            return true;
        }
        
        /// <summary>
        /// Fail a quest
        /// </summary>
        public void FailQuest(string questId)
        {
            if (!activeQuests.TryGetValue(questId, out QuestState state))
                return;
            
            activeQuests.Remove(questId);
            
            if (!failedQuests.Contains(questId))
            {
                failedQuests.Add(questId);
            }
            
            OnQuestFailed?.Invoke(state.questData);
            
            Debug.Log($"Quest failed: {state.questData.questName}");
        }
        
        /// <summary>
        /// Abandon a quest
        /// </summary>
        public bool AbandonQuest(string questId)
        {
            if (!activeQuests.TryGetValue(questId, out QuestState state))
                return false;
            
            if (!state.questData.canAbandon)
            {
                Debug.LogWarning($"Quest cannot be abandoned: {questId}");
                return false;
            }
            
            activeQuests.Remove(questId);
            OnQuestAbandoned?.Invoke(state.questData);
            
            Debug.Log($"Quest abandoned: {state.questData.questName}");
            return true;
        }
        
        /// <summary>
        /// Update objective progress
        /// </summary>
        public void UpdateObjectiveProgress(string questId, string objectiveId, int amount = 1)
        {
            if (!activeQuests.TryGetValue(questId, out QuestState state))
                return;
            
            QuestObjective objective = state.GetObjective(objectiveId);
            if (objective == null)
                return;
            
            int oldProgress = state.GetObjectiveProgress(objectiveId);
            state.UpdateObjectiveProgress(objectiveId, amount);
            int newProgress = state.GetObjectiveProgress(objectiveId);
            
            OnObjectiveUpdated?.Invoke(state.questData, objective, newProgress);
            
            // Check if quest is now complete
            if (state.AreAllRequiredObjectivesComplete())
            {
                Debug.Log($"All objectives complete for quest: {state.questData.questName}");
            }
        }
        
        /// <summary>
        /// Set objective progress directly
        /// </summary>
        public void SetObjectiveProgress(string questId, string objectiveId, int progress)
        {
            if (!activeQuests.TryGetValue(questId, out QuestState state))
                return;
            
            state.SetObjectiveProgress(objectiveId, progress);
            
            QuestObjective objective = state.GetObjective(objectiveId);
            if (objective != null)
            {
                OnObjectiveUpdated?.Invoke(state.questData, objective, progress);
            }
        }
        
        /// <summary>
        /// Get quest by ID
        /// </summary>
        public QuestData GetQuestById(string questId)
        {
            return allQuests.FirstOrDefault(q => q.questId == questId);
        }
        
        /// <summary>
        /// Get active quest state
        /// </summary>
        public QuestState GetQuestState(string questId)
        {
            activeQuests.TryGetValue(questId, out QuestState state);
            return state;
        }
        
        /// <summary>
        /// Check if quest is active
        /// </summary>
        public bool IsQuestActive(string questId)
        {
            return activeQuests.ContainsKey(questId);
        }
        
        /// <summary>
        /// Check if quest is completed
        /// </summary>
        public bool IsQuestCompleted(string questId)
        {
            return completedQuests.Contains(questId);
        }
        
        /// <summary>
        /// Get all active quests
        /// </summary>
        public List<QuestState> GetActiveQuests()
        {
            return new List<QuestState>(activeQuests.Values);
        }
        
        /// <summary>
        /// Get available quests for player
        /// </summary>
        public List<QuestData> GetAvailableQuests()
        {
            List<QuestData> available = new List<QuestData>();
            
            foreach (QuestData quest in allQuests)
            {
                if (IsQuestActive(quest.questId))
                    continue;
                
                if (IsQuestCompleted(quest.questId) && !quest.isRepeatable)
                    continue;
                
                if (repeatCooldowns.ContainsKey(quest.questId) && repeatCooldowns[quest.questId] > 0)
                    continue;
                
                if (quest.MeetsRequirements(playerLevel, completedQuests))
                {
                    available.Add(quest);
                }
            }
            
            return available;
        }
        
        private void UpdateQuestTimers()
        {
            List<string> questsToFail = new List<string>();
            
            foreach (var kvp in activeQuests)
            {
                QuestState state = kvp.Value;
                
                if (state.questData.hasTimeLimit)
                {
                    state.elapsedTime += Time.deltaTime;
                    
                    if (state.elapsedTime >= state.questData.timeLimitSeconds)
                    {
                        questsToFail.Add(kvp.Key);
                    }
                }
            }
            
            foreach (string questId in questsToFail)
            {
                FailQuest(questId);
            }
        }
        
        private void UpdateRepeatCooldowns()
        {
            List<string> cooldownsToRemove = new List<string>();
            
            foreach (var kvp in repeatCooldowns.ToList())
            {
                repeatCooldowns[kvp.Key] -= Time.deltaTime;
                
                if (repeatCooldowns[kvp.Key] <= 0)
                {
                    cooldownsToRemove.Add(kvp.Key);
                }
            }
            
            foreach (string questId in cooldownsToRemove)
            {
                repeatCooldowns.Remove(questId);
            }
        }
        
        private void AwardQuestRewards(QuestData quest)
        {
            // Award experience
            if (quest.experienceReward > 0)
            {
                Debug.Log($"Awarded {quest.experienceReward} experience");
                // TODO: Integrate with player experience system
            }
            
            // Award gold
            if (quest.goldReward > 0)
            {
                Debug.Log($"Awarded {quest.goldReward} gold");
                // TODO: Integrate with player currency system
            }
            
            // Award items
            foreach (ItemReward item in quest.itemRewards)
            {
                Debug.Log($"Awarded {item.quantity}x {item.itemId}");
                // TODO: Integrate with inventory system
            }
        }
        
        /// <summary>
        /// Set player level
        /// </summary>
        public void SetPlayerLevel(int level)
        {
            playerLevel = level;
        }
        
        /// <summary>
        /// Load quest database
        /// </summary>
        public void LoadQuestDatabase(List<QuestData> quests)
        {
            allQuests = quests;
        }
    }
    
    /// <summary>
    /// Runtime quest state
    /// </summary>
    public class QuestState
    {
        public QuestData questData;
        public Dictionary<string, int> objectiveProgress = new Dictionary<string, int>();
        public float elapsedTime = 0f;
        public bool isTracked = true;
        
        public QuestState(QuestData data)
        {
            questData = data;
            isTracked = data.trackByDefault;
            
            // Initialize objective progress
            foreach (QuestObjective objective in data.objectives)
            {
                objectiveProgress[objective.objectiveId] = 0;
            }
        }
        
        public void UpdateObjectiveProgress(string objectiveId, int amount)
        {
            if (objectiveProgress.ContainsKey(objectiveId))
            {
                objectiveProgress[objectiveId] += amount;
                
                QuestObjective objective = GetObjective(objectiveId);
                if (objective != null)
                {
                    objectiveProgress[objectiveId] = Mathf.Min(objectiveProgress[objectiveId], objective.requiredCount);
                }
            }
        }
        
        public void SetObjectiveProgress(string objectiveId, int progress)
        {
            objectiveProgress[objectiveId] = progress;
        }
        
        public int GetObjectiveProgress(string objectiveId)
        {
            return objectiveProgress.ContainsKey(objectiveId) ? objectiveProgress[objectiveId] : 0;
        }
        
        public QuestObjective GetObjective(string objectiveId)
        {
            return questData.objectives.FirstOrDefault(o => o.objectiveId == objectiveId);
        }
        
        public bool IsObjectiveComplete(string objectiveId)
        {
            QuestObjective objective = GetObjective(objectiveId);
            if (objective == null)
                return false;
            
            int progress = GetObjectiveProgress(objectiveId);
            return progress >= objective.requiredCount;
        }
        
        public bool AreAllRequiredObjectivesComplete()
        {
            foreach (QuestObjective objective in questData.objectives)
            {
                if (!objective.isOptional && !IsObjectiveComplete(objective.objectiveId))
                {
                    return false;
                }
            }
            return true;
        }
        
        public float GetProgress()
        {
            int completed = 0;
            int total = questData.objectives.Count;
            
            foreach (QuestObjective objective in questData.objectives)
            {
                if (IsObjectiveComplete(objective.objectiveId))
                {
                    completed++;
                }
            }
            
            return total > 0 ? (float)completed / total : 0f;
        }
    }
}'''
    
    def generate_all_quest_core_systems(self) -> dict:
        """Generate all quest core systems"""
        
        return {
            "QuestData.cs": self.generate_quest_data(),
            "QuestManager.cs": self.generate_quest_manager()
        }


if __name__ == "__main__":
    generator = QuestCoreGenerator()
    
    print("Unity Quest System Intelligence - Quest Core")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. QuestData - Quest definitions & metadata")
    print("  2. QuestManager - Quest tracking & state management")
    print("\n" + "=" * 60)
