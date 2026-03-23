# Unity Quest System Intelligence - Module #174

Comprehensive quest system for Unity games with objectives, tracking, rewards, and quest chains.

## Overview

This module provides 10 complete quest systems for Unity, covering all aspects of quest management:
- Quest definitions with ScriptableObjects
- Quest state management and tracking
- Objective evaluation and progress tracking
- Reward distribution with scaling
- Quest chains and storylines
- Quest journal and history

## Systems Included

### Quest Core (2 systems)
1. **QuestData** - ScriptableObject quest definitions with objectives, requirements, and rewards
2. **QuestManager** - Central quest state management, activation, and completion

### Quest Tracker (3 systems)
3. **QuestTracker** - Track active quests with waypoint markers and distance calculation
4. **ProgressTracker** - Overall progress statistics and milestone achievements
5. **QuestUIController** - UI display with quest lists, details, and notifications

### Reward & Completion (3 systems)
6. **RewardManager** - Reward distribution with difficulty scaling and bonus rewards
7. **QuestEvaluator** - Automatic objective evaluation and progress tracking
8. **CompletionHandler** - Quest turn-in handling with validation and effects

### Quest Chain & Journal (2 systems)
9. **QuestChainManager** - Quest chain management with sequential unlocking and branching
10. **QuestJournal** - Quest log with filtering, sorting, and history tracking

## Installation

```bash
cd unity_quest
python quest_engine.py
```

This will generate all 10 C# systems in the current directory.

## Quick Start

### Creating Quest Data

```csharp
// Create via Assets > Create > Quest System > Quest Data
// Configure in Inspector:
- Quest ID: "quest_001"
- Quest Name: "Defeat the Goblins"
- Description: "Clear the goblin camp"
- Quest Type: Side
- Difficulty: Normal
- Required Level: 5
- Objectives:
  - Kill 10 Goblins
  - Collect Goblin Chief's Key
- Rewards:
  - 100 XP
  - 50 Gold
  - Iron Sword
```

### Basic Quest Management

```csharp
using Game.QuestSystem;

// Start quest
QuestManager.Instance.StartQuest("quest_001");

// Update objective progress
QuestManager.Instance.UpdateObjectiveProgress("quest_001", "kill_goblins", 1);

// Complete quest
QuestManager.Instance.CompleteQuest("quest_001");

// Check quest status
bool isActive = QuestManager.Instance.IsQuestActive("quest_001");
bool isCompleted = QuestManager.Instance.IsQuestCompleted("quest_001");
```

### Quest Tracking

```csharp
using Game.QuestSystem;

// Track quest
QuestTracker tracker = FindObjectOfType<QuestTracker>();
tracker.TrackQuest("quest_001");

// Get distance to objective
float distance = tracker.GetDistanceToObjective("quest_001", "reach_camp");

// Untrack quest
tracker.UntrackQuest("quest_001");
```

### Objective Evaluation

```csharp
using Game.QuestSystem;

QuestEvaluator evaluator = FindObjectOfType<QuestEvaluator>();

// Register events
evaluator.RegisterEnemyKill("goblin");
evaluator.RegisterItemCollected("goblin_key");
evaluator.RegisterInteraction("npc_elder");

// Objectives are automatically updated
```

### Reward Management

```csharp
using Game.QuestSystem;

RewardManager rewardManager = FindObjectOfType<RewardManager>();

// Award quest rewards (called automatically)
rewardManager.AwardQuestRewards(questData);

// Set multipliers
rewardManager.SetExperienceMultiplier(2.0f); // Double XP
rewardManager.SetGoldMultiplier(1.5f); // 50% more gold

// Preview rewards
rewardManager.PreviewRewards(questData);
```

### Quest Chains

```csharp
using Game.QuestSystem;

QuestChainManager chainManager = FindObjectOfType<QuestChainManager>();

// Start quest chain
chainManager.StartChain("main_story_chapter1");

// Get chain progress
int progress = chainManager.GetChainProgress("main_story_chapter1");
float completion = chainManager.GetChainCompletionPercentage("main_story_chapter1");

// Subscribe to chain events
chainManager.OnChainCompleted += (chain) => {
    Debug.Log($"Chain completed: {chain.chainName}");
};
```

## Usage Examples

### Complete Quest System Setup

```csharp
using UnityEngine;
using Game.QuestSystem;

public class GameQuestController : MonoBehaviour
{
    private void Start()
    {
        // Setup quest manager
        QuestManager.Instance.OnQuestStarted += OnQuestStarted;
        QuestManager.Instance.OnQuestCompleted += OnQuestCompleted;
        QuestManager.Instance.OnObjectiveUpdated += OnObjectiveUpdated;
        
        // Setup quest tracker
        QuestTracker tracker = gameObject.AddComponent<QuestTracker>();
        
        // Setup quest evaluator
        QuestEvaluator evaluator = gameObject.AddComponent<QuestEvaluator>();
        
        // Setup reward manager
        RewardManager rewardManager = gameObject.AddComponent<RewardManager>();
        rewardManager.OnExperienceRewarded += OnExpRewarded;
        rewardManager.OnGoldRewarded += OnGoldRewarded;
        
        // Setup quest journal
        QuestJournal journal = gameObject.AddComponent<QuestJournal>();
        
        // Load quest database
        LoadQuestDatabase();
    }
    
    private void OnQuestStarted(QuestData quest)
    {
        Debug.Log($"Quest started: {quest.questName}");
        ShowNotification($"New Quest: {quest.questName}");
    }
    
    private void OnQuestCompleted(QuestData quest)
    {
        Debug.Log($"Quest completed: {quest.questName}");
        ShowNotification($"Quest Complete!");
    }
    
    private void OnObjectiveUpdated(QuestData quest, QuestObjective objective, int progress)
    {
        Debug.Log($"Objective updated: {objective.description} ({progress}/{objective.requiredCount})");
    }
    
    private void OnExpRewarded(int amount)
    {
        // Give player experience
        PlayerStats.AddExperience(amount);
    }
    
    private void OnGoldRewarded(int amount)
    {
        // Give player gold
        PlayerInventory.AddGold(amount);
    }
    
    private void LoadQuestDatabase()
    {
        // Load all quest ScriptableObjects
        QuestData[] quests = Resources.LoadAll<QuestData>("Quests");
        QuestManager.Instance.LoadQuestDatabase(new List<QuestData>(quests));
    }
}
```

### Enemy Integration

```csharp
using UnityEngine;
using Game.QuestSystem;

public class Enemy : MonoBehaviour
{
    [SerializeField] private string enemyId = "goblin";
    
    private void Die()
    {
        // Register kill for quest objectives
        QuestEvaluator evaluator = FindObjectOfType<QuestEvaluator>();
        if (evaluator != null)
        {
            evaluator.RegisterEnemyKill(enemyId);
        }
        
        Destroy(gameObject);
    }
}
```

### Item Collection Integration

```csharp
using UnityEngine;
using Game.QuestSystem;

public class CollectibleItem : MonoBehaviour
{
    [SerializeField] private string itemId = "goblin_key";
    
    private void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Player"))
        {
            // Register collection for quest objectives
            QuestEvaluator evaluator = FindObjectOfType<QuestEvaluator>();
            if (evaluator != null)
            {
                evaluator.RegisterItemCollected(itemId);
            }
            
            Destroy(gameObject);
        }
    }
}
```

### Quest NPC Interaction

```csharp
using UnityEngine;
using Game.QuestSystem;

public class QuestNPC : MonoBehaviour
{
    [SerializeField] private string npcId = "village_elder";
    [SerializeField] private string questToGive = "quest_001";
    
    public void Interact()
    {
        QuestData quest = QuestManager.Instance.GetQuestById(questToGive);
        
        if (quest != null)
        {
            // Check if quest is available
            if (!QuestManager.Instance.IsQuestActive(questToGive) &&
                !QuestManager.Instance.IsQuestCompleted(questToGive))
            {
                // Offer quest
                ShowQuestDialog(quest);
            }
            else if (QuestManager.Instance.IsQuestActive(questToGive))
            {
                // Check if quest can be turned in
                CompletionHandler handler = FindObjectOfType<CompletionHandler>();
                QuestState state = QuestManager.Instance.GetQuestState(questToGive);
                
                if (handler.CanTurnInQuest(state))
                {
                    handler.TurnInQuest(questToGive);
                }
                else
                {
                    ShowQuestProgress(state);
                }
            }
        }
        
        // Register interaction for quest objectives
        QuestEvaluator evaluator = FindObjectOfType<QuestEvaluator>();
        if (evaluator != null)
        {
            evaluator.RegisterInteraction(npcId);
        }
    }
    
    private void ShowQuestDialog(QuestData quest)
    {
        // Show UI to accept quest
    }
    
    private void ShowQuestProgress(QuestState state)
    {
        // Show current progress
    }
}
```

## API Reference

### QuestData (ScriptableObject)

**Properties:**
- `questId` - Unique quest identifier
- `questName` - Display name
- `description` - Quest description
- `questType` - Main, Side, Daily, Repeatable, Hidden
- `difficulty` - Easy, Normal, Hard, Epic, Legendary
- `requiredLevel` - Minimum player level
- `prerequisites` - Required completed quests
- `objectives` - List of quest objectives
- `rewards` - Experience, gold, items

**Methods:**
- `MeetsRequirements(level, completedQuests)` - Check if player can start
- `Validate()` - Validate quest data

### QuestManager

**Methods:**
- `StartQuest(questId)` - Start a quest
- `CompleteQuest(questId)` - Complete a quest
- `FailQuest(questId)` - Fail a quest
- `AbandonQuest(questId)` - Abandon a quest
- `UpdateObjectiveProgress(questId, objectiveId, amount)` - Update progress
- `SetObjectiveProgress(questId, objectiveId, progress)` - Set progress directly
- `GetQuestById(questId)` - Get quest data
- `GetQuestState(questId)` - Get quest state
- `IsQuestActive(questId)` - Check if active
- `IsQuestCompleted(questId)` - Check if completed
- `GetActiveQuests()` - Get all active quests
- `GetAvailableQuests()` - Get available quests for player

**Events:**
- `OnQuestStarted` - Quest started
- `OnQuestCompleted` - Quest completed
- `OnQuestFailed` - Quest failed
- `OnQuestAbandoned` - Quest abandoned
- `OnObjectiveUpdated` - Objective progress updated

### QuestTracker

**Methods:**
- `TrackQuest(questId)` - Track a quest
- `UntrackQuest(questId)` - Untrack a quest
- `ToggleQuestTracking(questId)` - Toggle tracking
- `IsQuestTracked(questId)` - Check if tracked
- `GetTrackedQuests()` - Get tracked quests
- `GetDistanceToObjective(questId, objectiveId)` - Get distance
- `GetNearestObjective(questId)` - Get nearest objective

**Events:**
- `OnQuestTracked` - Quest tracked
- `OnQuestUntracked` - Quest untracked

### ProgressTracker

**Methods:**
- `GetCompletionPercentage()` - Overall completion
- `GetCompletionPercentageByType(type)` - Completion by type
- `GetStatistics()` - Get all statistics
- `GetCompletedMilestones()` - Get completed milestones
- `GetNextMilestone()` - Get next milestone
- `ResetStatistics()` - Reset all stats

**Events:**
- `OnStatisticsUpdated` - Statistics updated
- `OnMilestoneCompleted` - Milestone completed

### QuestUIController

**Methods:**
- `RefreshQuestList()` - Refresh quest list
- `SelectQuest(questId)` - Select quest for details
- `ToggleQuestList()` - Toggle list visibility

### RewardManager

**Methods:**
- `AwardQuestRewards(quest)` - Award all rewards
- `SetExperienceMultiplier(multiplier)` - Set XP multiplier
- `SetGoldMultiplier(multiplier)` - Set gold multiplier
- `PreviewRewards(quest)` - Preview rewards

**Events:**
- `OnExperienceRewarded` - Experience awarded
- `OnGoldRewarded` - Gold awarded
- `OnItemRewarded` - Item awarded

### QuestEvaluator

**Methods:**
- `RegisterEnemyKill(enemyId)` - Register kill
- `RegisterItemCollected(itemId, amount)` - Register collection
- `RegisterInteraction(targetId)` - Register interaction
- `EvaluateAllQuests()` - Evaluate all active quests
- `GetKillCount(enemyId)` - Get kill count
- `GetCollectedCount(itemId)` - Get collected count

### CompletionHandler

**Methods:**
- `TurnInQuest(questId)` - Turn in quest
- `CanTurnInQuest(state)` - Check if can turn in
- `GetCompleteableQuests()` - Get all completeable quests
- `AutoTurnInQuests()` - Auto turn in all completeable

### QuestChainManager

**Methods:**
- `StartChain(chainId)` - Start quest chain
- `GetChain(chainId)` - Get chain data
- `GetChainProgress(chainId)` - Get progress index
- `GetChainCompletionPercentage(chainId)` - Get completion %
- `GetActiveChains()` - Get active chains
- `GetCompletedChains()` - Get completed chains
- `ResetChain(chainId)` - Reset chain progress

**Events:**
- `OnChainStarted` - Chain started
- `OnChainCompleted` - Chain completed
- `OnChainProgressed` - Chain progressed

### QuestJournal

**Methods:**
- `GetActiveEntries()` - Get active entries
- `GetCompletedEntries()` - Get completed entries
- `GetFailedEntries()` - Get failed entries
- `FilterByType(type)` - Filter by quest type
- `FilterByDifficulty(difficulty)` - Filter by difficulty
- `SortEntries(entries, sortMode)` - Sort entries
- `AddNoteToEntry(questId, note)` - Add note
- `SearchJournal(searchTerm)` - Search journal
- `GetStatistics()` - Get statistics
- `ClearHistory()` - Clear history

**Events:**
- `OnEntryAdded` - Entry added
- `OnEntryUpdated` - Entry updated

## Features

### Quest Core Features
- ScriptableObject-based quest definitions
- Multiple quest types (main, side, daily, repeatable, hidden)
- Difficulty levels with scaling
- Level and prerequisite requirements
- Multiple objective types
- Time-limited quests
- Quest validation

### Quest Tracker Features
- Track up to N quests simultaneously
- Waypoint markers for objectives
- Distance calculation
- Nearest objective detection
- Auto-tracking new quests
- Visual markers that update with progress

### Progress Tracker Features
- Overall completion statistics
- Quest type tracking (main, side, daily)
- Experience and gold tracking
- Milestone system
- Play time tracking
- Completion percentage calculations

### Reward Features
- Experience and gold rewards
- Item rewards with quantities
- Difficulty-based reward scaling
- Global reward multipliers
- Bonus rewards by quest type
- Reward preview system

### Evaluation Features
- Automatic objective tracking
- Kill tracking
- Item collection tracking
- Interaction tracking
- Location-based objectives (reach)
- Configurable evaluation interval

### Completion Features
- Quest turn-in validation
- Auto-completion option
- Completion effects and sounds
- Turn-in delay for polish
- Distance checking for turn-in

### Quest Chain Features
- Sequential quest unlocking
- Branching support
- Chain progress tracking
- Completion percentage
- Auto-start next quest (optional)

### Journal Features
- Active/completed/failed tracking
- Quest filtering and sorting
- Search functionality
- Note-taking system
- Statistics and history
- Export/import support

## Integration Notes

- Compatible with Unity 2020.3+
- Uses TextMeshPro for UI (can be replaced with Unity UI Text)
- ScriptableObject-based quest data
- Event-driven architecture
- Singleton patterns for manager access
- All systems work independently or together
- Easily integrates with existing player/inventory systems

## Performance Considerations

- Quest evaluation runs at configurable intervals
- Waypoint markers are pooled
- Dictionary-based lookups for fast quest access
- Event-based updates avoid polling
- Quest data is loaded once at startup
- Journal history has configurable max entries

## Example Project Structure

```
YourUnityProject/
├── Assets/
│   ├── Scripts/
│   │   └── QuestSystem/
│   │       ├── QuestData.cs
│   │       ├── QuestManager.cs
│   │       ├── QuestTracker.cs
│   │       ├── ProgressTracker.cs
│   │       ├── QuestUIController.cs
│   │       ├── RewardManager.cs
│   │       ├── QuestEvaluator.cs
│   │       ├── CompletionHandler.cs
│   │       ├── QuestChainManager.cs
│   │       └── QuestJournal.cs
│   └── Resources/
│       └── Quests/
│           ├── Quest_001.asset
│           ├── Quest_002.asset
│           └── ...
```

## License

Part of Unity Quest System Intelligence - Module #174
