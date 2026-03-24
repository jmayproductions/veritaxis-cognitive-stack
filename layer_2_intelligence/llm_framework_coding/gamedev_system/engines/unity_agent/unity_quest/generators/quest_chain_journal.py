"""
Unity Quest System Intelligence - Quest Chain & Journal Generators
Module #174

Generates Unity C# code for quest chain and journal systems:
- Quest chain manager
- Quest journal
"""


class QuestChainJournalGenerator:
    """Generate Unity C# code for quest chain and journal systems"""
    
    def __init__(self):
        self.namespace = "Game.QuestSystem"
    
    def generate_quest_chain_manager(self) -> str:
        """
        Generate QuestChainManager
        
        Features:
        - Quest chains/storylines
        - Sequential unlocking
        - Branch handling
        - Chain progress
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.QuestSystem
{
    /// <summary>
    /// Manage quest chains and storylines
    /// </summary>
    public class QuestChainManager : MonoBehaviour
    {
        [System.Serializable]
        public class QuestChain
        {
            public string chainId;
            public string chainName;
            public string description;
            public List<string> questSequence = new List<string>();
            public bool allowBranching = false;
            public List<string> branchQuests = new List<string>();
        }
        
        [Header("Quest Chains")]
        [SerializeField] private List<QuestChain> questChains = new List<QuestChain>();
        
        private Dictionary<string, int> chainProgress = new Dictionary<string, int>();
        
        // Events
        public event System.Action<QuestChain> OnChainStarted;
        public event System.Action<QuestChain> OnChainCompleted;
        public event System.Action<QuestChain, int> OnChainProgressed;
        
        private void Start()
        {
            // Subscribe to quest manager events
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestCompleted += OnQuestCompleted;
            }
        }
        
        private void OnDestroy()
        {
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestCompleted -= OnQuestCompleted;
            }
        }
        
        private void OnQuestCompleted(QuestData quest)
        {
            // Check if this quest is part of any chains
            foreach (QuestChain chain in questChains)
            {
                if (IsQuestInChain(chain, quest.questId))
                {
                    UpdateChainProgress(chain, quest.questId);
                }
            }
        }
        
        /// <summary>
        /// Start quest chain
        /// </summary>
        public bool StartChain(string chainId)
        {
            QuestChain chain = GetChain(chainId);
            if (chain == null)
            {
                Debug.LogError($"Chain not found: {chainId}");
                return false;
            }
            
            if (chain.questSequence.Count == 0)
            {
                Debug.LogError($"Chain has no quests: {chainId}");
                return false;
            }
            
            // Start first quest in chain
            string firstQuestId = chain.questSequence[0];
            bool started = QuestManager.Instance.StartQuest(firstQuestId);
            
            if (started)
            {
                chainProgress[chainId] = 0;
                OnChainStarted?.Invoke(chain);
                Debug.Log($"Chain started: {chain.chainName}");
            }
            
            return started;
        }
        
        /// <summary>
        /// Update chain progress
        /// </summary>
        private void UpdateChainProgress(QuestChain chain, string completedQuestId)
        {
            if (!chainProgress.ContainsKey(chain.chainId))
            {
                chainProgress[chain.chainId] = 0;
            }
            
            int currentIndex = chainProgress[chain.chainId];
            
            // Check if completed quest is the current one in sequence
            if (currentIndex < chain.questSequence.Count &&
                chain.questSequence[currentIndex] == completedQuestId)
            {
                chainProgress[chain.chainId]++;
                OnChainProgressed?.Invoke(chain, chainProgress[chain.chainId]);
                
                // Check if chain is complete
                if (chainProgress[chain.chainId] >= chain.questSequence.Count)
                {
                    OnChainCompleted?.Invoke(chain);
                    Debug.Log($"Chain completed: {chain.chainName}");
                }
                else
                {
                    // Start next quest in chain
                    UnlockNextQuest(chain);
                }
            }
            // Check if completed quest is a branch quest
            else if (chain.allowBranching && chain.branchQuests.Contains(completedQuestId))
            {
                // Branch completed, rejoin main chain
                RejoinMainChain(chain);
            }
        }
        
        /// <summary>
        /// Unlock next quest in chain
        /// </summary>
        private void UnlockNextQuest(QuestChain chain)
        {
            int nextIndex = chainProgress[chain.chainId];
            
            if (nextIndex < chain.questSequence.Count)
            {
                string nextQuestId = chain.questSequence[nextIndex];
                
                // Auto-start next quest (optional)
                // QuestManager.Instance.StartQuest(nextQuestId);
                
                Debug.Log($"Next quest unlocked: {nextQuestId}");
            }
        }
        
        /// <summary>
        /// Rejoin main chain after branch
        /// </summary>
        private void RejoinMainChain(QuestChain chain)
        {
            // Resume from current position in main chain
            UnlockNextQuest(chain);
        }
        
        /// <summary>
        /// Get quest chain
        /// </summary>
        public QuestChain GetChain(string chainId)
        {
            return questChains.FirstOrDefault(c => c.chainId == chainId);
        }
        
        /// <summary>
        /// Get chain progress
        /// </summary>
        public int GetChainProgress(string chainId)
        {
            return chainProgress.ContainsKey(chainId) ? chainProgress[chainId] : 0;
        }
        
        /// <summary>
        /// Get chain completion percentage
        /// </summary>
        public float GetChainCompletionPercentage(string chainId)
        {
            QuestChain chain = GetChain(chainId);
            if (chain == null || chain.questSequence.Count == 0)
                return 0f;
            
            int progress = GetChainProgress(chainId);
            return (float)progress / chain.questSequence.Count * 100f;
        }
        
        /// <summary>
        /// Check if quest is in chain
        /// </summary>
        private bool IsQuestInChain(QuestChain chain, string questId)
        {
            return chain.questSequence.Contains(questId) || chain.branchQuests.Contains(questId);
        }
        
        /// <summary>
        /// Get active chains
        /// </summary>
        public List<QuestChain> GetActiveChains()
        {
            List<QuestChain> activeChains = new List<QuestChain>();
            
            foreach (QuestChain chain in questChains)
            {
                if (chainProgress.ContainsKey(chain.chainId))
                {
                    int progress = chainProgress[chain.chainId];
                    
                    if (progress > 0 && progress < chain.questSequence.Count)
                    {
                        activeChains.Add(chain);
                    }
                }
            }
            
            return activeChains;
        }
        
        /// <summary>
        /// Get completed chains
        /// </summary>
        public List<QuestChain> GetCompletedChains()
        {
            List<QuestChain> completedChains = new List<QuestChain>();
            
            foreach (QuestChain chain in questChains)
            {
                if (chainProgress.ContainsKey(chain.chainId))
                {
                    if (chainProgress[chain.chainId] >= chain.questSequence.Count)
                    {
                        completedChains.Add(chain);
                    }
                }
            }
            
            return completedChains;
        }
        
        /// <summary>
        /// Get all chains
        /// </summary>
        public List<QuestChain> GetAllChains()
        {
            return new List<QuestChain>(questChains);
        }
        
        /// <summary>
        /// Reset chain progress
        /// </summary>
        public void ResetChain(string chainId)
        {
            chainProgress.Remove(chainId);
        }
    }
}'''
    
    def generate_quest_journal(self) -> str:
        """
        Generate QuestJournal
        
        Features:
        - Quest log/history
        - Quest filtering
        - Quest sorting
        - Save/load journal
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.QuestSystem
{
    /// <summary>
    /// Quest journal for player's quest history
    /// </summary>
    public class QuestJournal : MonoBehaviour
    {
        [System.Serializable]
        public class JournalEntry
        {
            public string questId;
            public string questName;
            public long startTimestamp;
            public long completionTimestamp;
            public bool isCompleted;
            public bool isFailed;
            public string notes;
        }
        
        public enum SortMode
        {
            Name,
            Type,
            Difficulty,
            Progress,
            StartDate
        }
        
        [Header("Settings")]
        [SerializeField] private int maxHistoryEntries = 100;
        
        private List<JournalEntry> activeEntries = new List<JournalEntry>();
        private List<JournalEntry> completedEntries = new List<JournalEntry>();
        private List<JournalEntry> failedEntries = new List<JournalEntry>();
        
        // Events
        public event System.Action<JournalEntry> OnEntryAdded;
        public event System.Action<JournalEntry> OnEntryUpdated;
        
        private void Start()
        {
            // Subscribe to quest manager events
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestStarted += OnQuestStarted;
                QuestManager.Instance.OnQuestCompleted += OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed += OnQuestFailed;
                QuestManager.Instance.OnQuestAbandoned += OnQuestAbandoned;
            }
        }
        
        private void OnDestroy()
        {
            if (QuestManager.Instance != null)
            {
                QuestManager.Instance.OnQuestStarted -= OnQuestStarted;
                QuestManager.Instance.OnQuestCompleted -= OnQuestCompleted;
                QuestManager.Instance.OnQuestFailed -= OnQuestFailed;
                QuestManager.Instance.OnQuestAbandoned -= OnQuestAbandoned;
            }
        }
        
        private void OnQuestStarted(QuestData quest)
        {
            JournalEntry entry = new JournalEntry
            {
                questId = quest.questId,
                questName = quest.questName,
                startTimestamp = System.DateTimeOffset.UtcNow.ToUnixTimeSeconds(),
                isCompleted = false,
                isFailed = false
            };
            
            activeEntries.Add(entry);
            OnEntryAdded?.Invoke(entry);
        }
        
        private void OnQuestCompleted(QuestData quest)
        {
            JournalEntry entry = GetActiveEntry(quest.questId);
            if (entry != null)
            {
                entry.isCompleted = true;
                entry.completionTimestamp = System.DateTimeOffset.UtcNow.ToUnixTimeSeconds();
                
                activeEntries.Remove(entry);
                completedEntries.Add(entry);
                
                // Limit history size
                if (completedEntries.Count > maxHistoryEntries)
                {
                    completedEntries.RemoveAt(0);
                }
                
                OnEntryUpdated?.Invoke(entry);
            }
        }
        
        private void OnQuestFailed(QuestData quest)
        {
            JournalEntry entry = GetActiveEntry(quest.questId);
            if (entry != null)
            {
                entry.isFailed = true;
                entry.completionTimestamp = System.DateTimeOffset.UtcNow.ToUnixTimeSeconds();
                
                activeEntries.Remove(entry);
                failedEntries.Add(entry);
                
                OnEntryUpdated?.Invoke(entry);
            }
        }
        
        private void OnQuestAbandoned(QuestData quest)
        {
            JournalEntry entry = GetActiveEntry(quest.questId);
            if (entry != null)
            {
                activeEntries.Remove(entry);
                OnEntryUpdated?.Invoke(entry);
            }
        }
        
        /// <summary>
        /// Get active journal entry
        /// </summary>
        private JournalEntry GetActiveEntry(string questId)
        {
            return activeEntries.FirstOrDefault(e => e.questId == questId);
        }
        
        /// <summary>
        /// Get all active entries
        /// </summary>
        public List<JournalEntry> GetActiveEntries()
        {
            return new List<JournalEntry>(activeEntries);
        }
        
        /// <summary>
        /// Get completed entries
        /// </summary>
        public List<JournalEntry> GetCompletedEntries()
        {
            return new List<JournalEntry>(completedEntries);
        }
        
        /// <summary>
        /// Get failed entries
        /// </summary>
        public List<JournalEntry> GetFailedEntries()
        {
            return new List<JournalEntry>(failedEntries);
        }
        
        /// <summary>
        /// Filter quests by type
        /// </summary>
        public List<JournalEntry> FilterByType(QuestData.QuestType type)
        {
            List<JournalEntry> filtered = new List<JournalEntry>();
            
            foreach (JournalEntry entry in activeEntries)
            {
                QuestData quest = QuestManager.Instance.GetQuestById(entry.questId);
                if (quest != null && quest.questType == type)
                {
                    filtered.Add(entry);
                }
            }
            
            return filtered;
        }
        
        /// <summary>
        /// Filter quests by difficulty
        /// </summary>
        public List<JournalEntry> FilterByDifficulty(QuestData.QuestDifficulty difficulty)
        {
            List<JournalEntry> filtered = new List<JournalEntry>();
            
            foreach (JournalEntry entry in activeEntries)
            {
                QuestData quest = QuestManager.Instance.GetQuestById(entry.questId);
                if (quest != null && quest.difficulty == difficulty)
                {
                    filtered.Add(entry);
                }
            }
            
            return filtered;
        }
        
        /// <summary>
        /// Sort entries
        /// </summary>
        public List<JournalEntry> SortEntries(List<JournalEntry> entries, SortMode sortMode)
        {
            switch (sortMode)
            {
                case SortMode.Name:
                    return entries.OrderBy(e => e.questName).ToList();
                
                case SortMode.StartDate:
                    return entries.OrderByDescending(e => e.startTimestamp).ToList();
                
                case SortMode.Type:
                    return entries.OrderBy(e =>
                    {
                        QuestData quest = QuestManager.Instance.GetQuestById(e.questId);
                        return quest != null ? quest.questType : QuestData.QuestType.Side;
                    }).ToList();
                
                case SortMode.Difficulty:
                    return entries.OrderBy(e =>
                    {
                        QuestData quest = QuestManager.Instance.GetQuestById(e.questId);
                        return quest != null ? quest.difficulty : QuestData.QuestDifficulty.Normal;
                    }).ToList();
                
                case SortMode.Progress:
                    return entries.OrderByDescending(e =>
                    {
                        QuestState state = QuestManager.Instance.GetQuestState(e.questId);
                        return state != null ? state.GetProgress() : 0f;
                    }).ToList();
                
                default:
                    return entries;
            }
        }
        
        /// <summary>
        /// Add note to entry
        /// </summary>
        public void AddNoteToEntry(string questId, string note)
        {
            JournalEntry entry = GetActiveEntry(questId);
            if (entry != null)
            {
                entry.notes = note;
                OnEntryUpdated?.Invoke(entry);
            }
        }
        
        /// <summary>
        /// Search journal
        /// </summary>
        public List<JournalEntry> SearchJournal(string searchTerm)
        {
            List<JournalEntry> results = new List<JournalEntry>();
            string lowerSearch = searchTerm.ToLower();
            
            foreach (JournalEntry entry in activeEntries)
            {
                if (entry.questName.ToLower().Contains(lowerSearch) ||
                    (entry.notes != null && entry.notes.ToLower().Contains(lowerSearch)))
                {
                    results.Add(entry);
                }
            }
            
            return results;
        }
        
        /// <summary>
        /// Get total quest count
        /// </summary>
        public int GetTotalQuestCount()
        {
            return activeEntries.Count + completedEntries.Count + failedEntries.Count;
        }
        
        /// <summary>
        /// Get completion statistics
        /// </summary>
        public void GetStatistics(out int total, out int completed, out int failed, out int active)
        {
            total = GetTotalQuestCount();
            completed = completedEntries.Count;
            failed = failedEntries.Count;
            active = activeEntries.Count;
        }
        
        /// <summary>
        /// Clear journal history
        /// </summary>
        public void ClearHistory()
        {
            completedEntries.Clear();
            failedEntries.Clear();
        }
        
        /// <summary>
        /// Export journal to string (for saving)
        /// </summary>
        public string ExportJournal()
        {
            // TODO: Implement serialization
            return JsonUtility.ToJson(this);
        }
        
        /// <summary>
        /// Import journal from string (for loading)
        /// </summary>
        public void ImportJournal(string journalData)
        {
            // TODO: Implement deserialization
            JsonUtility.FromJsonOverwrite(journalData, this);
        }
    }
}'''
    
    def generate_all_quest_chain_journal_systems(self) -> dict:
        """Generate all quest chain and journal systems"""
        
        return {
            "QuestChainManager.cs": self.generate_quest_chain_manager(),
            "QuestJournal.cs": self.generate_quest_journal()
        }


if __name__ == "__main__":
    generator = QuestChainJournalGenerator()
    
    print("Unity Quest System Intelligence - Quest Chain & Journal")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. QuestChainManager - Quest chains & storylines")
    print("  2. QuestJournal - Quest log & history tracking")
    print("\n" + "=" * 60)
