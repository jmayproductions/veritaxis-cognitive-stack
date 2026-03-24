"""
Unity Quest System Intelligence - Quest Tracker Generators
Module #174

Generates Unity C# code for quest tracking systems:
- Quest tracker
- Progress tracker
- Quest UI controller
"""


class QuestTrackerGenerator:
    """Generate Unity C# code for quest tracking systems"""
    
    def __init__(self):
        self.namespace = "Game.QuestSystem"
    
    def generate_quest_tracker(self) -> str:
        """
        Generate QuestTracker
        
        Features:
        - Track active quests
        - Objective monitoring
        - Distance tracking
        - Waypoint markers
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.QuestSystem
{
    /// <summary>
    /// Track quests and objectives for player
    /// </summary>
    public class QuestTracker : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private int maxTrackedQuests = 5;
        [SerializeField] private bool autoTrackNewQuests = true;
        [SerializeField] private Transform playerTransform;
        
        private List<string> trackedQuestIds = new List<string>();
        private Dictionary<string, GameObject> questMarkers = new Dictionary<string, GameObject>();
        
        [Header("Prefabs")]
        [SerializeField] private GameObject questMarkerPrefab;
        [SerializeField] private GameObject objectiveMarkerPrefab;
        
        // Events
        public event System.Action<string> OnQuestTracked;
        public event System.Action<string> OnQuestUntracked;
        
        private void Start()
        {
            // Subscribe to quest manager events
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestStarted += OnQuestStarted;
                QuestManager.Instance.OnQuestCompleted += OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed += OnQuestEnded;
                QuestManager.Instance.OnQuestAbandoned += OnQuestEnded;
            }
            
            if (playerTransform == null)
            {
                playerTransform = transform;
            }
        }
        
        private void OnDestroy()
        {
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestStarted -= OnQuestStarted;
                QuestManager.Instance.OnQuestCompleted -= OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed -= OnQuestEnded;
                QuestManager.Instance.OnQuestAbandoned -= OnQuestEnded;
            }
        }
        
        private void Update()
        {
            UpdateQuestMarkers();
        }
        
        private void OnQuestStarted(QuestData quest)
        {
            if (autoTrackNewQuests && trackedQuestIds.Count < maxTrackedQuests)
            {
                TrackQuest(quest.questId);
            }
        }
        
        private void OnQuestCompleted(QuestData quest)
        {
            UntrackQuest(quest.questId);
        }
        
        private void OnQuestEnded(QuestData quest)
        {
            UntrackQuest(quest.questId);
        }
        
        /// <summary>
        /// Track a quest
        /// </summary>
        public bool TrackQuest(string questId)
        {
            if (trackedQuestIds.Contains(questId))
                return false;
            
            if (trackedQuestIds.Count >= maxTrackedQuests)
            {
                Debug.LogWarning("Max tracked quests reached");
                return false;
            }
            
            if (!QuestManager.Instance.IsQuestActive(questId))
            {
                Debug.LogWarning($"Quest not active: {questId}");
                return false;
            }
            
            trackedQuestIds.Add(questId);
            CreateQuestMarkers(questId);
            OnQuestTracked?.Invoke(questId);
            
            return true;
        }
        
        /// <summary>
        /// Untrack a quest
        /// </summary>
        public bool UntrackQuest(string questId)
        {
            if (!trackedQuestIds.Contains(questId))
                return false;
            
            trackedQuestIds.Remove(questId);
            RemoveQuestMarkers(questId);
            OnQuestUntracked?.Invoke(questId);
            
            return true;
        }
        
        /// <summary>
        /// Toggle quest tracking
        /// </summary>
        public void ToggleQuestTracking(string questId)
        {
            if (trackedQuestIds.Contains(questId))
            {
                UntrackQuest(questId);
            }
            else
            {
                TrackQuest(questId);
            }
        }
        
        /// <summary>
        /// Check if quest is tracked
        /// </summary>
        public bool IsQuestTracked(string questId)
        {
            return trackedQuestIds.Contains(questId);
        }
        
        /// <summary>
        /// Get tracked quests
        /// </summary>
        public List<string> GetTrackedQuests()
        {
            return new List<string>(trackedQuestIds);
        }
        
        /// <summary>
        /// Get distance to quest objective
        /// </summary>
        public float GetDistanceToObjective(string questId, string objectiveId)
        {
            QuestState state = QuestManager.Instance.GetQuestState(questId);
            if (state == null)
                return float.MaxValue;
            
            QuestObjective objective = state.GetObjective(objectiveId);
            if (objective == null)
                return float.MaxValue;
            
            if (objective.type == QuestObjective.ObjectiveType.Reach)
            {
                return Vector3.Distance(playerTransform.position, objective.targetLocation);
            }
            
            return float.MaxValue;
        }
        
        /// <summary>
        /// Get nearest quest objective
        /// </summary>
        public QuestObjective GetNearestObjective(string questId)
        {
            QuestState state = QuestManager.Instance.GetQuestState(questId);
            if (state == null)
                return null;
            
            QuestObjective nearest = null;
            float nearestDistance = float.MaxValue;
            
            foreach (QuestObjective objective in state.questData.objectives)
            {
                if (state.IsObjectiveComplete(objective.objectiveId))
                    continue;
                
                float distance = GetDistanceToObjective(questId, objective.objectiveId);
                if (distance < nearestDistance)
                {
                    nearest = objective;
                    nearestDistance = distance;
                }
            }
            
            return nearest;
        }
        
        private void CreateQuestMarkers(string questId)
        {
            QuestState state = QuestManager.Instance.GetQuestState(questId);
            if (state == null)
                return;
            
            foreach (QuestObjective objective in state.questData.objectives)
            {
                if (objective.type == QuestObjective.ObjectiveType.Reach && objectiveMarkerPrefab != null)
                {
                    string markerKey = $"{questId}_{objective.objectiveId}";
                    
                    if (!questMarkers.ContainsKey(markerKey))
                    {
                        GameObject marker = Instantiate(objectiveMarkerPrefab, objective.targetLocation, Quaternion.identity);
                        marker.name = $"Marker_{markerKey}";
                        questMarkers[markerKey] = marker;
                    }
                }
            }
        }
        
        private void RemoveQuestMarkers(string questId)
        {
            List<string> markersToRemove = new List<string>();
            
            foreach (var kvp in questMarkers)
            {
                if (kvp.Key.StartsWith(questId + "_"))
                {
                    if (kvp.Value != null)
                    {
                        Destroy(kvp.Value);
                    }
                    markersToRemove.Add(kvp.Key);
                }
            }
            
            foreach (string key in markersToRemove)
            {
                questMarkers.Remove(key);
            }
        }
        
        private void UpdateQuestMarkers()
        {
            foreach (var kvp in questMarkers)
            {
                if (kvp.Value == null)
                    continue;
                
                // Update marker visibility based on objective completion
                string[] parts = kvp.Key.Split('_');
                if (parts.Length == 2)
                {
                    string questId = parts[0];
                    string objectiveId = parts[1];
                    
                    QuestState state = QuestManager.Instance.GetQuestState(questId);
                    if (state != null)
                    {
                        bool isComplete = state.IsObjectiveComplete(objectiveId);
                        kvp.Value.SetActive(!isComplete);
                    }
                }
            }
        }
        
        /// <summary>
        /// Clear all tracked quests
        /// </summary>
        public void ClearTrackedQuests()
        {
            List<string> quests = new List<string>(trackedQuestIds);
            foreach (string questId in quests)
            {
                UntrackQuest(questId);
            }
        }
    }
}'''
    
    def generate_progress_tracker(self) -> str:
        """
        Generate ProgressTracker
        
        Features:
        - Progress calculation
        - Milestone tracking
        - Statistics
        - Progress events
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.QuestSystem
{
    /// <summary>
    /// Track overall quest progress and statistics
    /// </summary>
    public class ProgressTracker : MonoBehaviour
    {
        [System.Serializable]
        public class QuestStatistics
        {
            public int totalQuestsCompleted;
            public int totalQuestsFailed;
            public int totalQuestsAbandoned;
            public int mainQuestsCompleted;
            public int sideQuestsCompleted;
            public int dailyQuestsCompleted;
            public float totalPlayTime;
            public int totalExperienceEarned;
            public int totalGoldEarned;
        }
        
        [System.Serializable]
        public class Milestone
        {
            public string milestoneId;
            public string description;
            public int requiredQuestCount;
            public bool isCompleted;
        }
        
        [Header("Statistics")]
        [SerializeField] private QuestStatistics statistics = new QuestStatistics();
        
        [Header("Milestones")]
        [SerializeField] private List<Milestone> milestones = new List<Milestone>();
        
        // Events
        public event System.Action<QuestStatistics> OnStatisticsUpdated;
        public event System.Action<Milestone> OnMilestoneCompleted;
        
        private float sessionStartTime;
        
        private void Start()
        {
            sessionStartTime = Time.time;
            
            // Subscribe to quest manager events
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestCompleted += OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed += OnQuestFailed;
                QuestManager.Instance.OnQuestAbandoned += OnQuestAbandoned;
            }
        }
        
        private void OnDestroy()
        {
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestCompleted -= OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed -= OnQuestFailed;
                QuestManager.Instance.OnQuestAbandoned -= OnQuestAbandoned;
            }
        }
        
        private void OnQuestCompleted(QuestData quest)
        {
            statistics.totalQuestsCompleted++;
            
            // Track by type
            switch (quest.questType)
            {
                case QuestData.QuestType.Main:
                    statistics.mainQuestsCompleted++;
                    break;
                case QuestData.QuestType.Side:
                    statistics.sideQuestsCompleted++;
                    break;
                case QuestData.QuestType.Daily:
                    statistics.dailyQuestsCompleted++;
                    break;
            }
            
            // Track rewards
            statistics.totalExperienceEarned += quest.experienceReward;
            statistics.totalGoldEarned += quest.goldReward;
            
            CheckMilestones();
            OnStatisticsUpdated?.Invoke(statistics);
        }
        
        private void OnQuestFailed(QuestData quest)
        {
            statistics.totalQuestsFailed++;
            OnStatisticsUpdated?.Invoke(statistics);
        }
        
        private void OnQuestAbandoned(QuestData quest)
        {
            statistics.totalQuestsAbandoned++;
            OnStatisticsUpdated?.Invoke(statistics);
        }
        
        /// <summary>
        /// Get quest completion percentage
        /// </summary>
        public float GetCompletionPercentage()
        {
            int totalQuests = GetTotalQuestCount();
            if (totalQuests == 0)
                return 0f;
            
            return (float)statistics.totalQuestsCompleted / totalQuests * 100f;
        }
        
        /// <summary>
        /// Get completion percentage by type
        /// </summary>
        public float GetCompletionPercentageByType(QuestData.QuestType type)
        {
            int totalOfType = GetQuestCountByType(type);
            if (totalOfType == 0)
                return 0f;
            
            int completedOfType = 0;
            switch (type)
            {
                case QuestData.QuestType.Main:
                    completedOfType = statistics.mainQuestsCompleted;
                    break;
                case QuestData.QuestType.Side:
                    completedOfType = statistics.sideQuestsCompleted;
                    break;
                case QuestData.QuestType.Daily:
                    completedOfType = statistics.dailyQuestsCompleted;
                    break;
            }
            
            return (float)completedOfType / totalOfType * 100f;
        }
        
        /// <summary>
        /// Get total quest count
        /// </summary>
        private int GetTotalQuestCount()
        {
            // TODO: Get from quest database
            return 100;
        }
        
        /// <summary>
        /// Get quest count by type
        /// </summary>
        private int GetQuestCountByType(QuestData.QuestType type)
        {
            // TODO: Get from quest database
            return 30;
        }
        
        /// <summary>
        /// Get statistics
        /// </summary>
        public QuestStatistics GetStatistics()
        {
            statistics.totalPlayTime = Time.time - sessionStartTime;
            return statistics;
        }
        
        /// <summary>
        /// Check and complete milestones
        /// </summary>
        private void CheckMilestones()
        {
            foreach (Milestone milestone in milestones)
            {
                if (milestone.isCompleted)
                    continue;
                
                if (statistics.totalQuestsCompleted >= milestone.requiredQuestCount)
                {
                    milestone.isCompleted = true;
                    OnMilestoneCompleted?.Invoke(milestone);
                    Debug.Log($"Milestone completed: {milestone.description}");
                }
            }
        }
        
        /// <summary>
        /// Get completed milestones
        /// </summary>
        public List<Milestone> GetCompletedMilestones()
        {
            return milestones.Where(m => m.isCompleted).ToList();
        }
        
        /// <summary>
        /// Get next milestone
        /// </summary>
        public Milestone GetNextMilestone()
        {
            return milestones.FirstOrDefault(m => !m.isCompleted);
        }
        
        /// <summary>
        /// Reset statistics
        /// </summary>
        public void ResetStatistics()
        {
            statistics = new QuestStatistics();
            sessionStartTime = Time.time;
            
            foreach (Milestone milestone in milestones)
            {
                milestone.isCompleted = false;
            }
            
            OnStatisticsUpdated?.Invoke(statistics);
        }
    }
}'''
    
    def generate_quest_ui_controller(self) -> str:
        """
        Generate QuestUIController
        
        Features:
        - UI updates
        - Quest display
        - Progress bars
        - Notifications
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;
using TMPro;

namespace Game.QuestSystem
{
    /// <summary>
    /// Control quest UI display
    /// </summary>
    public class QuestUIController : MonoBehaviour
    {
        [Header("UI References")]
        [SerializeField] private GameObject questPanelPrefab;
        [SerializeField] private Transform questListContainer;
        [SerializeField] private TextMeshProUGUI questTitleText;
        [SerializeField] private TextMeshProUGUI questDescriptionText;
        [SerializeField] private GameObject objectiveItemPrefab;
        [SerializeField] private Transform objectiveListContainer;
        
        [Header("Notifications")]
        [SerializeField] private GameObject notificationPanel;
        [SerializeField] private TextMeshProUGUI notificationText;
        [SerializeField] private float notificationDuration = 3f;
        
        private Dictionary<string, GameObject> questUIElements = new Dictionary<string, GameObject>();
        private string selectedQuestId;
        
        private void Start()
        {
            // Subscribe to quest manager events
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestStarted += OnQuestStarted;
                QuestManager.Instance.OnQuestCompleted += OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed += OnQuestFailed;
                QuestManager.Instance.OnObjectiveUpdated += OnObjectiveUpdated;
            }
            
            RefreshQuestList();
            
            if (notificationPanel != null)
            {
                notificationPanel.SetActive(false);
            }
        }
        
        private void OnDestroy()
        {
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestStarted -= OnQuestStarted;
                QuestManager.Instance.OnQuestCompleted -= OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed -= OnQuestFailed;
                QuestManager.Instance.OnObjectiveUpdated -= OnObjectiveUpdated;
            }
        }
        
        private void OnQuestStarted(QuestData quest)
        {
            AddQuestToList(quest);
            ShowNotification($"New Quest: {quest.questName}");
        }
        
        private void OnQuestCompleted(QuestData quest)
        {
            RemoveQuestFromList(quest.questId);
            ShowNotification($"Quest Completed: {quest.questName}");
        }
        
        private void OnQuestFailed(QuestData quest)
        {
            RemoveQuestFromList(quest.questId);
            ShowNotification($"Quest Failed: {quest.questName}");
        }
        
        private void OnObjectiveUpdated(QuestData quest, QuestObjective objective, int newProgress)
        {
            UpdateQuestDisplay(quest.questId);
            
            if (newProgress >= objective.requiredCount)
            {
                ShowNotification($"Objective Complete: {objective.description}");
            }
        }
        
        /// <summary>
        /// Refresh quest list display
        /// </summary>
        public void RefreshQuestList()
        {
            // Clear existing
            foreach (var kvp in questUIElements)
            {
                if (kvp.Value != null)
                {
                    Destroy(kvp.Value);
                }
            }
            questUIElements.Clear();
            
            // Add active quests
            List<QuestState> activeQuests = QuestManager.Instance.GetActiveQuests();
            foreach (QuestState state in activeQuests)
            {
                AddQuestToList(state.questData);
            }
        }
        
        /// <summary>
        /// Add quest to UI list
        /// </summary>
        private void AddQuestToList(QuestData quest)
        {
            if (questPanelPrefab == null || questListContainer == null)
                return;
            
            if (questUIElements.ContainsKey(quest.questId))
                return;
            
            GameObject questPanel = Instantiate(questPanelPrefab, questListContainer);
            questUIElements[quest.questId] = questPanel;
            
            // Setup quest panel
            TextMeshProUGUI titleText = questPanel.GetComponentInChildren<TextMeshProUGUI>();
            if (titleText != null)
            {
                titleText.text = quest.questName;
                titleText.color = quest.questColor;
            }
            
            // Add click handler
            Button button = questPanel.GetComponent<Button>();
            if (button != null)
            {
                button.onClick.AddListener(() => SelectQuest(quest.questId));
            }
            
            UpdateQuestDisplay(quest.questId);
        }
        
        /// <summary>
        /// Remove quest from UI list
        /// </summary>
        private void RemoveQuestFromList(string questId)
        {
            if (questUIElements.TryGetValue(questId, out GameObject questPanel))
            {
                Destroy(questPanel);
                questUIElements.Remove(questId);
            }
            
            if (selectedQuestId == questId)
            {
                ClearQuestDetails();
            }
        }
        
        /// <summary>
        /// Update quest display
        /// </summary>
        private void UpdateQuestDisplay(string questId)
        {
            if (!questUIElements.TryGetValue(questId, out GameObject questPanel))
                return;
            
            QuestState state = QuestManager.Instance.GetQuestState(questId);
            if (state == null)
                return;
            
            // Update progress bar
            Slider progressBar = questPanel.GetComponentInChildren<Slider>();
            if (progressBar != null)
            {
                progressBar.value = state.GetProgress();
            }
            
            // Update if this is the selected quest
            if (selectedQuestId == questId)
            {
                DisplayQuestDetails(state);
            }
        }
        
        /// <summary>
        /// Select quest to display details
        /// </summary>
        public void SelectQuest(string questId)
        {
            selectedQuestId = questId;
            
            QuestState state = QuestManager.Instance.GetQuestState(questId);
            if (state != null)
            {
                DisplayQuestDetails(state);
            }
        }
        
        /// <summary>
        /// Display quest details
        /// </summary>
        private void DisplayQuestDetails(QuestState state)
        {
            // Update title and description
            if (questTitleText != null)
            {
                questTitleText.text = state.questData.questName;
            }
            
            if (questDescriptionText != null)
            {
                questDescriptionText.text = state.questData.description;
            }
            
            // Clear existing objectives
            if (objectiveListContainer != null)
            {
                foreach (Transform child in objectiveListContainer)
                {
                    Destroy(child.gameObject);
                }
                
                // Add objectives
                foreach (QuestObjective objective in state.questData.objectives)
                {
                    if (objective.isHidden && !state.IsObjectiveComplete(objective.objectiveId))
                        continue;
                    
                    GameObject objItem = Instantiate(objectiveItemPrefab, objectiveListContainer);
                    
                    TextMeshProUGUI objText = objItem.GetComponentInChildren<TextMeshProUGUI>();
                    if (objText != null)
                    {
                        int progress = state.GetObjectiveProgress(objective.objectiveId);
                        objText.text = objective.GetProgressText(progress);
                        
                        // Strike through completed objectives
                        if (state.IsObjectiveComplete(objective.objectiveId))
                        {
                            objText.fontStyle = FontStyles.Strikethrough;
                            objText.color = Color.gray;
                        }
                    }
                    
                    // Add checkmark for completed
                    Toggle toggle = objItem.GetComponentInChildren<Toggle>();
                    if (toggle != null)
                    {
                        toggle.isOn = state.IsObjectiveComplete(objective.objectiveId);
                        toggle.interactable = false;
                    }
                }
            }
        }
        
        /// <summary>
        /// Clear quest details
        /// </summary>
        private void ClearQuestDetails()
        {
            selectedQuestId = null;
            
            if (questTitleText != null)
                questTitleText.text = "";
            
            if (questDescriptionText != null)
                questDescriptionText.text = "";
            
            if (objectiveListContainer != null)
            {
                foreach (Transform child in objectiveListContainer)
                {
                    Destroy(child.gameObject);
                }
            }
        }
        
        /// <summary>
        /// Show notification
        /// </summary>
        private void ShowNotification(string message)
        {
            if (notificationPanel == null || notificationText == null)
                return;
            
            notificationText.text = message;
            notificationPanel.SetActive(true);
            
            CancelInvoke(nameof(HideNotification));
            Invoke(nameof(HideNotification), notificationDuration);
        }
        
        private void HideNotification()
        {
            if (notificationPanel != null)
            {
                notificationPanel.SetActive(false);
            }
        }
        
        /// <summary>
        /// Toggle quest list visibility
        /// </summary>
        public void ToggleQuestList()
        {
            if (questListContainer != null)
            {
                questListContainer.gameObject.SetActive(!questListContainer.gameObject.activeSelf);
            }
        }
    }
}'''
    
    def generate_all_quest_tracker_systems(self) -> dict:
        """Generate all quest tracker systems"""
        
        return {
            "QuestTracker.cs": self.generate_quest_tracker(),
            "ProgressTracker.cs": self.generate_progress_tracker(),
            "QuestUIController.cs": self.generate_quest_ui_controller()
        }


if __name__ == "__main__":
    generator = QuestTrackerGenerator()
    
    print("Unity Quest System Intelligence - Quest Tracker")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. QuestTracker - Track quests & waypoints")
    print("  2. ProgressTracker - Statistics & milestones")
    print("  3. QuestUIController - UI display & notifications")
    print("\n" + "=" * 60)
