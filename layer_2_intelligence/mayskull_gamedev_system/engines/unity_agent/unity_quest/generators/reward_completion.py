"""
Unity Quest System Intelligence - Reward & Completion Generators
Module #174

Generates Unity C# code for reward and quest completion systems:
- Reward manager
- Quest evaluator
- Completion handler
"""


class RewardCompletionGenerator:
    """Generate Unity C# code for reward and completion systems"""
    
    def __init__(self):
        self.namespace = "Game.QuestSystem"
    
    def generate_reward_manager(self) -> str:
        """
        Generate RewardManager
        
        Features:
        - Reward distribution
        - Reward scaling
        - Bonus rewards
        - Reward validation
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.QuestSystem
{
    /// <summary>
    /// Manage quest rewards and distribution
    /// </summary>
    public class RewardManager : MonoBehaviour
    {
        [System.Serializable]
        public class RewardMultipliers
        {
            public float experienceMultiplier = 1f;
            public float goldMultiplier = 1f;
            public float itemDropMultiplier = 1f;
        }
        
        [Header("Settings")]
        [SerializeField] private RewardMultipliers globalMultipliers = new RewardMultipliers();
        [SerializeField] private bool scaleToDifficulty = true;
        [SerializeField] private bool giveBonusRewards = true;
        
        // Events
        public event System.Action<int> OnExperienceRewarded;
        public event System.Action<int> OnGoldRewarded;
        public event System.Action<string, int> OnItemRewarded;
        
        /// <summary>
        /// Award quest rewards
        /// </summary>
        public void AwardQuestRewards(QuestData quest)
        {
            if (quest == null)
                return;
            
            // Calculate scaled rewards
            int experience = CalculateExperienceReward(quest);
            int gold = CalculateGoldReward(quest);
            
            // Award experience
            if (experience > 0)
            {
                AwardExperience(experience);
            }
            
            // Award gold
            if (gold > 0)
            {
                AwardGold(gold);
            }
            
            // Award items
            foreach (ItemReward item in quest.itemRewards)
            {
                AwardItem(item.itemId, item.quantity);
            }
            
            // Bonus rewards
            if (giveBonusRewards)
            {
                AwardBonusRewards(quest);
            }
        }
        
        /// <summary>
        /// Calculate experience reward with scaling
        /// </summary>
        private int CalculateExperienceReward(QuestData quest)
        {
            float baseExp = quest.experienceReward;
            
            // Apply global multiplier
            baseExp *= globalMultipliers.experienceMultiplier;
            
            // Scale by difficulty
            if (scaleToDifficulty)
            {
                baseExp *= GetDifficultyMultiplier(quest.difficulty);
            }
            
            return Mathf.RoundToInt(baseExp);
        }
        
        /// <summary>
        /// Calculate gold reward with scaling
        /// </summary>
        private int CalculateGoldReward(QuestData quest)
        {
            float baseGold = quest.goldReward;
            
            // Apply global multiplier
            baseGold *= globalMultipliers.goldMultiplier;
            
            // Scale by difficulty
            if (scaleToDifficulty)
            {
                baseGold *= GetDifficultyMultiplier(quest.difficulty);
            }
            
            return Mathf.RoundToInt(baseGold);
        }
        
        /// <summary>
        /// Get difficulty multiplier
        /// </summary>
        private float GetDifficultyMultiplier(QuestData.QuestDifficulty difficulty)
        {
            switch (difficulty)
            {
                case QuestData.QuestDifficulty.Easy:
                    return 0.8f;
                case QuestData.QuestDifficulty.Normal:
                    return 1.0f;
                case QuestData.QuestDifficulty.Hard:
                    return 1.5f;
                case QuestData.QuestDifficulty.Epic:
                    return 2.0f;
                case QuestData.QuestDifficulty.Legendary:
                    return 3.0f;
                default:
                    return 1.0f;
            }
        }
        
        /// <summary>
        /// Award bonus rewards
        /// </summary>
        private void AwardBonusRewards(QuestData quest)
        {
            // Award bonus based on quest type
            switch (quest.questType)
            {
                case QuestData.QuestType.Main:
                    // Main quests give bonus experience
                    AwardExperience(Mathf.RoundToInt(quest.experienceReward * 0.2f));
                    break;
                
                case QuestData.QuestType.Daily:
                    // Daily quests give bonus gold
                    AwardGold(Mathf.RoundToInt(quest.goldReward * 0.5f));
                    break;
            }
        }
        
        /// <summary>
        /// Award experience
        /// </summary>
        private void AwardExperience(int amount)
        {
            OnExperienceRewarded?.Invoke(amount);
            Debug.Log($"Awarded {amount} experience");
            
            // TODO: Integrate with player experience system
        }
        
        /// <summary>
        /// Award gold
        /// </summary>
        private void AwardGold(int amount)
        {
            OnGoldRewarded?.Invoke(amount);
            Debug.Log($"Awarded {amount} gold");
            
            // TODO: Integrate with player currency system
        }
        
        /// <summary>
        /// Award item
        /// </summary>
        private void AwardItem(string itemId, int quantity)
        {
            OnItemRewarded?.Invoke(itemId, quantity);
            Debug.Log($"Awarded {quantity}x {itemId}");
            
            // TODO: Integrate with inventory system
        }
        
        /// <summary>
        /// Set global experience multiplier
        /// </summary>
        public void SetExperienceMultiplier(float multiplier)
        {
            globalMultipliers.experienceMultiplier = multiplier;
        }
        
        /// <summary>
        /// Set global gold multiplier
        /// </summary>
        public void SetGoldMultiplier(float multiplier)
        {
            globalMultipliers.goldMultiplier = multiplier;
        }
        
        /// <summary>
        /// Preview quest rewards
        /// </summary>
        public void PreviewRewards(QuestData quest)
        {
            int exp = CalculateExperienceReward(quest);
            int gold = CalculateGoldReward(quest);
            
            Debug.Log($"Quest: {quest.questName}");
            Debug.Log($"  Experience: {exp}");
            Debug.Log($"  Gold: {gold}");
            Debug.Log($"  Items: {quest.itemRewards.Count}");
        }
    }
}'''
    
    def generate_quest_evaluator(self) -> str:
        """
        Generate QuestEvaluator
        
        Features:
        - Objective evaluation
        - Automatic detection
        - Condition checking
        - Event listeners
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.QuestSystem
{
    /// <summary>
    /// Evaluate quest objectives automatically
    /// </summary>
    public class QuestEvaluator : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private bool autoEvaluate = true;
        [SerializeField] private float evaluationInterval = 1f;
        
        private float nextEvaluationTime = 0f;
        
        // Tracking dictionaries
        private Dictionary<string, int> enemyKills = new Dictionary<string, int>();
        private Dictionary<string, int> itemsCollected = new Dictionary<string, int>();
        private Dictionary<string, int> interactionsCompleted = new Dictionary<string, int>();
        
        private void Update()
        {
            if (autoEvaluate && Time.time >= nextEvaluationTime)
            {
                EvaluateAllQuests();
                nextEvaluationTime = Time.time + evaluationInterval;
            }
        }
        
        /// <summary>
        /// Evaluate all active quests
        /// </summary>
        public void EvaluateAllQuests()
        {
            List<QuestState> activeQuests = QuestManager.Instance.GetActiveQuests();
            
            foreach (QuestState state in activeQuests)
            {
                EvaluateQuest(state);
            }
        }
        
        /// <summary>
        /// Evaluate specific quest
        /// </summary>
        public void EvaluateQuest(QuestState state)
        {
            foreach (QuestObjective objective in state.questData.objectives)
            {
                if (state.IsObjectiveComplete(objective.objectiveId))
                    continue;
                
                EvaluateObjective(state, objective);
            }
        }
        
        /// <summary>
        /// Evaluate specific objective
        /// </summary>
        private void EvaluateObjective(QuestState state, QuestObjective objective)
        {
            switch (objective.type)
            {
                case QuestObjective.ObjectiveType.Kill:
                    EvaluateKillObjective(state, objective);
                    break;
                
                case QuestObjective.ObjectiveType.Collect:
                    EvaluateCollectObjective(state, objective);
                    break;
                
                case QuestObjective.ObjectiveType.Interact:
                    EvaluateInteractObjective(state, objective);
                    break;
                
                case QuestObjective.ObjectiveType.Reach:
                    EvaluateReachObjective(state, objective);
                    break;
            }
        }
        
        /// <summary>
        /// Evaluate kill objective
        /// </summary>
        private void EvaluateKillObjective(QuestState state, QuestObjective objective)
        {
            if (enemyKills.TryGetValue(objective.targetId, out int killCount))
            {
                QuestManager.Instance.SetObjectiveProgress(
                    state.questData.questId,
                    objective.objectiveId,
                    killCount
                );
            }
        }
        
        /// <summary>
        /// Evaluate collect objective
        /// </summary>
        private void EvaluateCollectObjective(QuestState state, QuestObjective objective)
        {
            if (itemsCollected.TryGetValue(objective.targetId, out int itemCount))
            {
                QuestManager.Instance.SetObjectiveProgress(
                    state.questData.questId,
                    objective.objectiveId,
                    itemCount
                );
            }
        }
        
        /// <summary>
        /// Evaluate interact objective
        /// </summary>
        private void EvaluateInteractObjective(QuestState state, QuestObjective objective)
        {
            if (interactionsCompleted.TryGetValue(objective.targetId, out int interactCount))
            {
                QuestManager.Instance.SetObjectiveProgress(
                    state.questData.questId,
                    objective.objectiveId,
                    interactCount
                );
            }
        }
        
        /// <summary>
        /// Evaluate reach objective
        /// </summary>
        private void EvaluateReachObjective(QuestState state, QuestObjective objective)
        {
            // TODO: Get player position
            Vector3 playerPos = Vector3.zero; // Replace with actual player position
            
            float distance = Vector3.Distance(playerPos, objective.targetLocation);
            
            if (distance <= objective.locationRadius)
            {
                QuestManager.Instance.SetObjectiveProgress(
                    state.questData.questId,
                    objective.objectiveId,
                    objective.requiredCount
                );
            }
        }
        
        /// <summary>
        /// Register enemy kill
        /// </summary>
        public void RegisterEnemyKill(string enemyId)
        {
            if (!enemyKills.ContainsKey(enemyId))
            {
                enemyKills[enemyId] = 0;
            }
            enemyKills[enemyId]++;
            
            // Update relevant quests immediately
            UpdateKillQuests(enemyId);
        }
        
        /// <summary>
        /// Register item collection
        /// </summary>
        public void RegisterItemCollected(string itemId, int amount = 1)
        {
            if (!itemsCollected.ContainsKey(itemId))
            {
                itemsCollected[itemId] = 0;
            }
            itemsCollected[itemId] += amount;
            
            // Update relevant quests immediately
            UpdateCollectQuests(itemId);
        }
        
        /// <summary>
        /// Register interaction
        /// </summary>
        public void RegisterInteraction(string targetId)
        {
            if (!interactionsCompleted.ContainsKey(targetId))
            {
                interactionsCompleted[targetId] = 0;
            }
            interactionsCompleted[targetId]++;
            
            // Update relevant quests immediately
            UpdateInteractQuests(targetId);
        }
        
        /// <summary>
        /// Update kill quest objectives
        /// </summary>
        private void UpdateKillQuests(string enemyId)
        {
            List<QuestState> activeQuests = QuestManager.Instance.GetActiveQuests();
            
            foreach (QuestState state in activeQuests)
            {
                foreach (QuestObjective objective in state.questData.objectives)
                {
                    if (objective.type == QuestObjective.ObjectiveType.Kill &&
                        objective.targetId == enemyId)
                    {
                        QuestManager.Instance.UpdateObjectiveProgress(
                            state.questData.questId,
                            objective.objectiveId,
                            1
                        );
                    }
                }
            }
        }
        
        /// <summary>
        /// Update collect quest objectives
        /// </summary>
        private void UpdateCollectQuests(string itemId)
        {
            List<QuestState> activeQuests = QuestManager.Instance.GetActiveQuests();
            
            foreach (QuestState state in activeQuests)
            {
                foreach (QuestObjective objective in state.questData.objectives)
                {
                    if (objective.type == QuestObjective.ObjectiveType.Collect &&
                        objective.targetId == itemId)
                    {
                        QuestManager.Instance.UpdateObjectiveProgress(
                            state.questData.questId,
                            objective.objectiveId,
                            1
                        );
                    }
                }
            }
        }
        
        /// <summary>
        /// Update interact quest objectives
        /// </summary>
        private void UpdateInteractQuests(string targetId)
        {
            List<QuestState> activeQuests = QuestManager.Instance.GetActiveQuests();
            
            foreach (QuestState state in activeQuests)
            {
                foreach (QuestObjective objective in state.questData.objectives)
                {
                    if (objective.type == QuestObjective.ObjectiveType.Interact &&
                        objective.targetId == targetId)
                    {
                        QuestManager.Instance.UpdateObjectiveProgress(
                            state.questData.questId,
                            objective.objectiveId,
                            1
                        );
                    }
                }
            }
        }
        
        /// <summary>
        /// Reset tracking data
        /// </summary>
        public void ResetTrackingData()
        {
            enemyKills.Clear();
            itemsCollected.Clear();
            interactionsCompleted.Clear();
        }
        
        /// <summary>
        /// Get kill count for enemy
        /// </summary>
        public int GetKillCount(string enemyId)
        {
            return enemyKills.ContainsKey(enemyId) ? enemyKills[enemyId] : 0;
        }
        
        /// <summary>
        /// Get collected count for item
        /// </summary>
        public int GetCollectedCount(string itemId)
        {
            return itemsCollected.ContainsKey(itemId) ? itemsCollected[itemId] : 0;
        }
    }
}'''
    
    def generate_completion_handler(self) -> str:
        """
        Generate CompletionHandler
        
        Features:
        - Auto-completion
        - Turn-in handling
        - Completion validation
        - Completion effects
        """
        
        return '''using UnityEngine;
using System.Collections;

namespace Game.QuestSystem
{
    /// <summary>
    /// Handle quest completion and turn-in
    /// </summary>
    public class CompletionHandler : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private bool autoCompleteQuests = false;
        [SerializeField] private bool requireTurnIn = true;
        [SerializeField] private float completionDelay = 0.5f;
        
        [Header("Effects")]
        [SerializeField] private GameObject completionEffectPrefab;
        [SerializeField] private AudioClip completionSound;
        
        private void Start()
        {
            // Subscribe to objective updates
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnObjectiveUpdated += OnObjectiveUpdated;
            }
        }
        
        private void OnDestroy()
        {
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnObjectiveUpdated -= OnObjectiveUpdated;
            }
        }
        
        private void OnObjectiveUpdated(QuestData quest, QuestObjective objective, int newProgress)
        {
            if (autoCompleteQuests && !requireTurnIn)
            {
                QuestState state = QuestManager.Instance.GetQuestState(quest.questId);
                
                if (state != null && state.AreAllRequiredObjectivesComplete())
                {
                    StartCoroutine(CompleteQuestDelayed(quest.questId));
                }
            }
        }
        
        /// <summary>
        /// Attempt to turn in quest
        /// </summary>
        public bool TurnInQuest(string questId)
        {
            QuestState state = QuestManager.Instance.GetQuestState(questId);
            
            if (state == null)
            {
                Debug.LogWarning($"Quest not active: {questId}");
                return false;
            }
            
            if (!CanTurnInQuest(state))
            {
                Debug.LogWarning($"Quest cannot be turned in: {questId}");
                return false;
            }
            
            StartCoroutine(TurnInQuestCoroutine(state));
            return true;
        }
        
        /// <summary>
        /// Check if quest can be turned in
        /// </summary>
        public bool CanTurnInQuest(QuestState state)
        {
            if (state == null)
                return false;
            
            // Check if all required objectives are complete
            if (!state.AreAllRequiredObjectivesComplete())
                return false;
            
            // Check if player is near quest giver (if required)
            if (requireTurnIn && !string.IsNullOrEmpty(state.questData.questGiverNPC))
            {
                // TODO: Check distance to quest giver
                // For now, assume player is in range
            }
            
            return true;
        }
        
        /// <summary>
        /// Turn in quest coroutine
        /// </summary>
        private IEnumerator TurnInQuestCoroutine(QuestState state)
        {
            // Play completion effects
            PlayCompletionEffects(state.questData);
            
            // Delay for effect
            yield return new WaitForSeconds(completionDelay);
            
            // Complete quest
            bool success = QuestManager.Instance.CompleteQuest(state.questData.questId);
            
            if (success)
            {
                Debug.Log($"Quest turned in: {state.questData.questName}");
            }
        }
        
        /// <summary>
        /// Complete quest with delay
        /// </summary>
        private IEnumerator CompleteQuestDelayed(string questId)
        {
            yield return new WaitForSeconds(completionDelay);
            
            QuestManager.Instance.CompleteQuest(questId);
        }
        
        /// <summary>
        /// Play completion effects
        /// </summary>
        private void PlayCompletionEffects(QuestData quest)
        {
            // Spawn visual effect
            if (completionEffectPrefab != null)
            {
                GameObject effect = Instantiate(completionEffectPrefab, transform.position, Quaternion.identity);
                Destroy(effect, 3f);
            }
            
            // Play sound
            if (completionSound != null)
            {
                AudioSource.PlayClipAtPoint(completionSound, transform.position);
            }
        }
        
        /// <summary>
        /// Get all completeable quests
        /// </summary>
        public System.Collections.Generic.List<QuestState> GetCompleteableQuests()
        {
            System.Collections.Generic.List<QuestState> completeable = new System.Collections.Generic.List<QuestState>();
            
            System.Collections.Generic.List<QuestState> activeQuests = QuestManager.Instance.GetActiveQuests();
            
            foreach (QuestState state in activeQuests)
            {
                if (CanTurnInQuest(state))
                {
                    completeable.Add(state);
                }
            }
            
            return completeable;
        }
        
        /// <summary>
        /// Auto-turn in all completeable quests
        /// </summary>
        public void AutoTurnInQuests()
        {
            System.Collections.Generic.List<QuestState> completeable = GetCompleteableQuests();
            
            foreach (QuestState state in completeable)
            {
                TurnInQuest(state.questData.questId);
            }
        }
    }
}'''
    
    def generate_all_reward_completion_systems(self) -> dict:
        """Generate all reward and completion systems"""
        
        return {
            "RewardManager.cs": self.generate_reward_manager(),
            "QuestEvaluator.cs": self.generate_quest_evaluator(),
            "CompletionHandler.cs": self.generate_completion_handler()
        }


if __name__ == "__main__":
    generator = RewardCompletionGenerator()
    
    print("Unity Quest System Intelligence - Reward & Completion")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. RewardManager - Reward distribution & scaling")
    print("  2. QuestEvaluator - Objective evaluation & tracking")
    print("  3. CompletionHandler - Quest turn-in & completion")
    print("\n" + "=" * 60)
