# Unity Dialogue System Intelligence - Module #175

Comprehensive dialogue system for Unity games with branching conversations, conditions, variables, audio, and localization.

## Overview

This module provides 10 complete dialogue systems for Unity, covering all aspects of interactive conversations:
- Dialogue data with ScriptableObjects
- Conversation state management
- Interactive UI with typewriter effects
- Branching logic with conditions
- Variable tracking and persistence
- Action execution system
- Voice acting and audio
- Multi-language localization

## Systems Included

### Dialogue Core (2 systems)
1. **DialogueData** - ScriptableObject dialogue definitions with nodes, choices, and actions
2. **ConversationManager** - Conversation state management and flow control

### Dialogue UI (3 systems)
3. **DialogueDisplay** - Main UI controller with typewriter effect and choice display
4. **DialogueNPC** - NPC interaction and dialogue triggering
5. **SubtitleController** - Subtitle display for voice lines

### Dialogue Branching (3 systems)
6. **ConditionEvaluator** - Evaluate conditions for dialogue branching
7. **DialogueVariableManager** - Track and manage dialogue variables
8. **ActionExecutor** - Execute dialogue actions (quests, items, etc.)

### Audio & Localization (2 systems)
9. **DialogueAudioManager** - Voice acting and sound effect management
10. **LocalizationManager** - Multi-language support with voice clips

## Installation

```bash
cd unity_dialogue
python dialogue_engine.py
```

This will generate all 10 C# systems in the current directory.

## Quick Start

### Creating Dialogue Data

```csharp
// Create via Assets > Create > Dialogue System > Dialogue Data
// Configure in Inspector:
- Conversation ID: "intro_dialogue"
- Title: "Meeting the Elder"
- Start Node ID: "node_001"
- Nodes:
  - Node 001:
    - ID: "node_001"
    - Type: Standard
    - Speaker: "Elder"
    - Text: "Welcome, traveler!"
    - Next Node: "node_002"
  - Node 002:
    - ID: "node_002"
    - Type: Question
    - Speaker: "Elder"
    - Text: "How can I help you?"
    - Choices:
      - "Tell me about the village"
      - "I need a quest"
      - "Goodbye"
```

### Basic Conversation

```csharp
using Game.DialogueSystem;

// Start conversation
ConversationManager.Instance.StartConversation("intro_dialogue");

// Check if in conversation
bool inConvo = ConversationManager.Instance.IsInConversation();

// Progress dialogue (for standard nodes)
ConversationManager.Instance.ProgressDialogue();

// Select choice (for question nodes)
ConversationManager.Instance.SelectChoice("choice_001");

// End conversation
ConversationManager.Instance.EndConversation();
```

### NPC Dialogue Setup

```csharp
using UnityEngine;
using Game.DialogueSystem;

public class VillageElder : MonoBehaviour
{
    [SerializeField] private DialogueData introDialogue;
    [SerializeField] private DialogueData questDialogue;
    
    private DialogueNPC npcComponent;
    
    private void Start()
    {
        npcComponent = GetComponent<DialogueNPC>();
        
        // Add dialogues to NPC
        npcComponent.AddDialogue(introDialogue);
        
        // Subscribe to quest events
        ActionExecutor.Instance.OnStartQuest += OnQuestStarted;
    }
    
    private void OnQuestStarted(string questId)
    {
        if (questId == "elder_quest")
        {
            // Replace intro dialogue with quest dialogue
            npcComponent.RemoveDialogue(introDialogue);
            npcComponent.AddDialogue(questDialogue);
        }
    }
}
```

### Dialogue with Conditions

```csharp
// In DialogueData ScriptableObject:
- Node with conditions:
  - Conditions:
    - Type: PlayerLevel
    - Operator: >=
    - Value: 5
    
    - Type: QuestStatus
    - Target: "quest_001"
    - Value: "completed"
    
    - Type: VariableValue
    - Target: "met_elder"
    - Value: "true"
```

### Dialogue Actions

```csharp
// In DialogueData ScriptableObject:
- Node with actions:
  - Actions:
    - Type: StartQuest
    - Target: "quest_elder_001"
    
    - Type: GiveItem
    - Target: "health_potion"
    - Parameter: "3"
    
    - Type: SetVariable
    - Target: "met_elder"
    - Parameter: "true"
    
    - Type: ChangeRelationship
    - Target: "elder"
    - Parameter: "10"
```

## Usage Examples

### Complete Dialogue System Setup

```csharp
using UnityEngine;
using Game.DialogueSystem;

public class GameDialogueController : MonoBehaviour
{
    private void Start()
    {
        // Setup conversation manager
        ConversationManager.Instance.OnConversationStarted += OnConversationStarted;
        ConversationManager.Instance.OnConversationEnded += OnConversationEnded;
        ConversationManager.Instance.OnNodeEntered += OnNodeEntered;
        ConversationManager.Instance.OnChoiceSelected += OnChoiceSelected;
        
        // Setup dialogue display
        DialogueDisplay display = gameObject.AddComponent<DialogueDisplay>();
        
        // Setup audio manager
        DialogueAudioManager audioManager = gameObject.AddComponent<DialogueAudioManager>();
        
        // Setup localization
        LocalizationManager localization = gameObject.AddComponent<LocalizationManager>();
        
        // Setup condition evaluator
        ConditionEvaluator conditions = gameObject.AddComponent<ConditionEvaluator>();
        
        // Setup variable manager
        DialogueVariableManager variables = gameObject.AddComponent<DialogueVariableManager>();
        
        // Setup action executor
        ActionExecutor actions = gameObject.AddComponent<ActionExecutor>();
        actions.OnStartQuest += OnQuestAction;
        actions.OnGiveItem += OnItemAction;
        
        // Load dialogue database
        LoadDialogues();
    }
    
    private void OnConversationStarted(DialogueData dialogue)
    {
        Debug.Log($"Started: {dialogue.conversationTitle}");
        // Pause game, hide HUD, etc.
    }
    
    private void OnConversationEnded(DialogueData dialogue)
    {
        Debug.Log($"Ended: {dialogue.conversationTitle}");
        // Resume game, show HUD, etc.
    }
    
    private void OnNodeEntered(DialogueNode node)
    {
        Debug.Log($"Node: {node.speakerName}: {node.dialogueText}");
    }
    
    private void OnChoiceSelected(DialogueChoice choice)
    {
        Debug.Log($"Choice: {choice.choiceText}");
    }
    
    private void OnQuestAction(string questId)
    {
        // Integration with quest system
        // QuestManager.Instance.StartQuest(questId);
    }
    
    private void OnItemAction(string itemId, int amount)
    {
        // Integration with inventory system
        // InventoryManager.Instance.AddItem(itemId, amount);
    }
    
    private void LoadDialogues()
    {
        DialogueData[] dialogues = Resources.LoadAll<DialogueData>("Dialogues");
        ConversationManager.Instance.LoadDialogueDatabase(new List<DialogueData>(dialogues));
    }
}
```

### Custom Condition Evaluation

```csharp
using Game.DialogueSystem;

// Override condition evaluation
public class CustomConditionEvaluator : ConditionEvaluator
{
    // Add custom evaluation logic by subscribing to dialogue events
    private void Start()
    {
        // Example: Check player stats
        ConversationManager.Instance.OnNodeEntered += node =>
        {
            foreach (var condition in node.conditions)
            {
                if (condition.conditionType == DialogueCondition.ConditionType.Custom)
                {
                    // Custom evaluation
                    bool result = EvaluateCustomCondition(condition);
                    Debug.Log($"Custom condition '{condition.targetId}': {result}");
                }
            }
        };
    }
    
    private bool EvaluateCustomCondition(DialogueCondition condition)
    {
        // Your custom logic here
        return true;
    }
}
```

### Branching Dialogue Example

```csharp
// Dialogue structure with branching:
/*
Node 1 (Start):
  "Hello, traveler!"
  → Node 2

Node 2 (Question):
  "What brings you here?"
  Choices:
    - "Looking for work" → Node 3
    - "Just passing through" → Node 4
    - "None of your business" → Node 5

Node 3 (with condition):
  Condition: PlayerLevel >= 5
  "I have a dangerous quest for you."
  Action: StartQuest("quest_001")
  → Node 6

Node 4:
  "Safe travels, friend."
  → End

Node 5:
  "How rude!"
  Action: ChangeRelationship("npc", -10)
  → End

Node 6 (End):
  "Good luck!"
*/
```

### Localization Example

```csharp
using Game.DialogueSystem;

// Setup localization
void SetupLocalization()
{
    LocalizationManager loc = LocalizationManager.Instance;
    
    // Add English dialogue
    loc.AddLocalizedDialogue(new LocalizedDialogue
    {
        dialogueId = "node_001",
        languageCode = "en",
        speakerName = "Elder",
        dialogueText = "Welcome, traveler!",
        voiceClip = englishVoiceClip
    });
    
    // Add Spanish dialogue
    loc.AddLocalizedDialogue(new LocalizedDialogue
    {
        dialogueId = "node_001",
        languageCode = "es",
        speakerName = "Anciano",
        dialogueText = "¡Bienvenido, viajero!",
        voiceClip = spanishVoiceClip
    });
    
    // Change language
    loc.SetLanguage("es");
}
```

### Audio Integration

```csharp
using Game.DialogueSystem;

// Configure audio
void SetupDialogueAudio()
{
    DialogueAudioManager audio = DialogueAudioManager.Instance;
    
    // Set volumes
    audio.SetVoiceVolume(0.8f);
    audio.SetSFXVolume(0.6f);
    
    // Enable/disable voice acting
    audio.SetVoiceActingEnabled(true);
    
    // Audio is automatically played when nodes are entered
}
```

## API Reference

### ConversationManager

**Methods:**
- `StartConversation(conversationId)` - Start a conversation
- `StartConversation(dialogueData)` - Start with dialogue data
- `EndConversation()` - End active conversation
- `ProgressDialogue()` - Move to next node
- `SelectChoice(choiceId)` - Select a dialogue choice
- `IsInConversation()` - Check if in conversation
- `HasPlayedConversation(conversationId)` - Check if played before
- `GetConversationPlayCount(conversationId)` - Get play count
- `SetConversationVariable(key, value)` - Set conversation variable
- `GetConversationVariable(key)` - Get conversation variable

**Events:**
- `OnConversationStarted` - Conversation started
- `OnConversationEnded` - Conversation ended
- `OnNodeEntered` - Dialogue node entered
- `OnNodeExited` - Dialogue node exited
- `OnChoiceSelected` - Choice selected

### DialogueData

**Properties:**
- `conversationId` - Unique conversation ID
- `conversationTitle` - Display title
- `nodes` - List of dialogue nodes
- `startNodeId` - Entry point node ID
- `canBeRepeated` - Can replay conversation
- `priority` - Display priority

**Methods:**
- `GetNode(nodeId)` - Get node by ID
- `GetStartNode()` - Get starting node
- `Validate()` - Validate dialogue data

### DialogueNode

**Properties:**
- `nodeId` - Unique node identifier
- `nodeType` - Standard, Question, Branching, Action, End
- `speakerName` - Speaker name
- `speakerPortrait` - Speaker sprite
- `dialogueText` - Dialogue content
- `voiceClip` - Voice audio clip
- `choices` - Dialogue choices (for Question nodes)
- `nextNodeIds` - Next node IDs
- `conditions` - Conditions for this node
- `actions` - Actions to execute
- `displayDuration` - Auto-progress timer

**Methods:**
- `AreConditionsMet()` - Check conditions
- `ExecuteActions()` - Execute actions
- `GetValidNextNodes()` - Get valid next nodes

### ConditionEvaluator

**Methods:**
- `EvaluateCondition(condition)` - Evaluate single condition
- `EvaluateAllConditions(conditions)` - AND logic
- `EvaluateAnyCondition(conditions)` - OR logic

### DialogueVariableManager

**Methods:**
- `SetVariable(name, value, type, persistent)` - Set variable
- `GetVariable(name, defaultValue)` - Get variable as string
- `SetInt/GetInt` - Integer variables
- `SetFloat/GetFloat` - Float variables
- `SetBool/GetBool` - Boolean variables
- `HasVariable(name)` - Check existence
- `RemoveVariable(name)` - Remove variable
- `IncrementVariable(name, amount)` - Increment numeric
- `SaveVariables()` - Save to disk
- `LoadVariables()` - Load from disk

**Events:**
- `OnVariableChanged` - Variable value changed

### ActionExecutor

**Methods:**
- `ExecuteAction(action)` - Execute single action
- `ExecuteActions(actions)` - Execute multiple actions

**Events:**
- `OnStartQuest` - Quest started
- `OnCompleteQuest` - Quest completed
- `OnGiveItem` - Item given
- `OnRemoveItem` - Item removed
- `OnChangeRelationship` - Relationship changed
- `OnPlaySound` - Sound played
- `OnTriggerEvent` - Event triggered

### DialogueAudioManager

**Methods:**
- `PlayVoiceLine(clip)` - Play voice clip
- `StopVoice()` - Stop voice playback
- `PlaySFX(clip)` - Play sound effect
- `PlayTypewriterSound()` - Play typewriter SFX
- `SetVoiceVolume(volume)` - Set voice volume
- `SetSFXVolume(volume)` - Set SFX volume
- `SetVoiceActingEnabled(enabled)` - Enable/disable voice
- `IsVoicePlaying()` - Check if voice is playing

### LocalizationManager

**Methods:**
- `SetLanguage(languageCode)` - Change language
- `GetCurrentLanguage()` - Get current language
- `GetLocalizedDialogue(dialogueId, languageCode)` - Get localized dialogue
- `GetLocalizedChoice(choiceId, languageCode)` - Get localized choice
- `GetDialogueText(dialogueId, fallback)` - Get dialogue text
- `GetChoiceText(choiceId, fallback)` - Get choice text
- `IsLanguageSupported(languageCode)` - Check support
- `GetSupportedLanguages()` - Get supported languages
- `IsCurrentLanguageRTL()` - Check if right-to-left

**Events:**
- `OnLanguageChanged` - Language changed

## Features

### Dialogue Core Features
- ScriptableObject-based dialogue data
- Multiple node types (standard, question, branching, action, end)
- Dialogue validation
- Conversation state tracking
- Conversation replay counting
- Play count tracking

### UI Features
- Typewriter text effect with configurable speed
- Speaker portraits (left, center, right positions)
- Choice buttons with icons and colors
- Continue button and keyboard input
- Auto-progress for timed nodes
- Smooth animations
- Subtitle display with fade effects

### Branching Features
- Condition system (quest, inventory, variables, relationships, player level, time)
- Dialogue variable tracking
- Persistent variables
- Variable types (string, int, float, bool)
- Action system (quests, items, variables, relationships, sounds, events)
- Custom condition and action support

### Audio Features
- Voice acting with auto-play
- Sound effects (dialogue open/close, choice select, typewriter)
- Music volume lowering during dialogue
- Smooth volume fading
- Audio volume controls

### Localization Features
- Multi-language support
- System language auto-detection
- Localized text and voice clips
- Right-to-left language support
- Custom fonts per language
- Language preference saving

## Integration Notes

- Compatible with Unity 2020.3+
- Uses TextMeshPro for UI text
- ScriptableObject-based dialogue data
- Event-driven architecture
- Singleton managers for global access
- Easy integration with quest, inventory, and relationship systems
- Supports pause during dialogue
- Works with both 2D and 3D games

## Performance Considerations

- Dialogue data loaded once at startup
- Dictionary-based lookups for fast access
- Event-based updates avoid polling
- Variables saved incrementally
- Audio clips streamed or loaded on-demand
- Localization data cached in memory

## Example Project Structure

```
YourUnityProject/
├── Assets/
│   ├── Scripts/
│   │   └── DialogueSystem/
│   │       ├── DialogueData.cs
│   │       ├── ConversationManager.cs
│   │       ├── DialogueDisplay.cs
│   │       ├── DialogueNPC.cs
│   │       ├── SubtitleController.cs
│   │       ├── ConditionEvaluator.cs
│   │       ├── DialogueVariableManager.cs
│   │       ├── ActionExecutor.cs
│   │       ├── DialogueAudioManager.cs
│   │       └── LocalizationManager.cs
│   └── Resources/
│       ├── Dialogues/
│       │   ├── Elder_Intro.asset
│       │   ├── Guard_Quest.asset
│       │   └── ...
│       └── Localization/
│           ├── EN/
│           ├── ES/
│           └── FR/
```

## License

Part of Unity Dialogue System Intelligence - Module #175
