# Unity UI Intelligence

**Module #170** - Comprehensive UI systems for Unity games

## Overview

Complete UI solution for Unity games, from screen management and menus to health bars, dialogue systems, and inventory with drag-and-drop support.

## Features

### 🖥️ UI Management (3 systems)
- **UIManager**: Screen stack management with transitions and input blocking
- **UIScreen**: Base screen class with fade/scale/slide transitions
- **MenuSystem**: Main menu, pause menu, settings navigation

### 💚 HUD Systems (4 systems)
- **HealthBar**: Smooth fill animation with damage flash and shake effects
- **ProgressBar**: Linear/radial progress bars with auto-hide and pulse
- **DamageNumbers**: Floating damage text with pooling and animations
- **Minimap**: Minimap with zoom, rotation, and icon tracking

### 💬 Dialogue Systems (3 systems)
- **DialogueSystem**: Character dialogue with typewriter effect and choices
- **NotificationManager**: Toast notifications with priority queue
- **TutorialPopup**: Step-by-step tutorials with UI highlighting

### 🎒 Inventory Systems (3 systems)
- **InventoryUI**: Grid-based inventory with sorting and filtering
- **ItemSlot**: Drag-and-drop item slots with stacking
- **TooltipManager**: Mouse-following tooltips with auto-positioning

## Quick Start

### 1. UI Management

```csharp
// Setup UIManager
UIManager.Instance.OpenScreen("MainMenu");
UIManager.Instance.SwitchToScreen("GameHUD");
UIManager.Instance.CloseScreen();

// Create custom screen
public class GameScreen : UIScreen
{
    protected override void OnShown()
    {
        Debug.Log("Game screen shown!");
    }
    
    protected override void OnHiding()
    {
        Debug.Log("Game screen hiding!");
    }
}

// Menu system
MenuSystem menu = GetComponent<MenuSystem>();
menu.Pause();
menu.Resume();
```

### 2. HUD Systems

```csharp
// Health bar
HealthBar healthBar = GetComponent<HealthBar>();
healthBar.Initialize(100f);
healthBar.SetHealth(75f);
healthBar.ModifyHealth(-10f); // Damage

// Progress bar
ProgressBar progress = GetComponent<ProgressBar>();
progress.SetLabel("Loading...");
progress.SetProgress(0.5f); // 50%

// Damage numbers
DamageNumbers damageSystem = GetComponent<DamageNumbers>();
damageSystem.ShowDamage(enemyPosition, 45f, isCritical: false);
damageSystem.ShowHeal(playerPosition, 20f);

// Minimap
Minimap minimap = GetComponent<Minimap>();
minimap.AddIcon(enemyTransform, enemyIcon, Color.red);
minimap.SetZoom(30f);
```

### 3. Dialogue & Notifications

```csharp
// Dialogue system
DialogueSystem dialogue = GetComponent<DialogueSystem>();

DialogueSystem.DialogueLine[] lines = new DialogueSystem.DialogueLine[]
{
    new DialogueSystem.DialogueLine
    {
        characterName = "Hero",
        characterPortrait = heroPortrait,
        text = "Hello! How can I help you?",
        voiceClip = helloClip
    }
};

dialogue.StartDialogue(lines);

// With choices
DialogueSystem.DialogueChoice[] choices = new DialogueSystem.DialogueChoice[]
{
    new DialogueSystem.DialogueChoice
    {
        choiceText = "Accept Quest",
        onSelected = new UnityEvent() // Add listener
    },
    new DialogueSystem.DialogueChoice
    {
        choiceText = "Decline",
        onSelected = new UnityEvent()
    }
};

dialogue.StartDialogue(lines, choices);

// Notifications
NotificationManager.Instance.ShowSuccess("Quest Completed!");
NotificationManager.Instance.ShowWarning("Low Health!");
NotificationManager.Instance.ShowError("Connection Lost");
NotificationManager.Instance.ShowInfo("New item unlocked");

// Tutorial
TutorialPopup tutorial = GetComponent<TutorialPopup>();

TutorialPopup.TutorialStep[] steps = new TutorialPopup.TutorialStep[]
{
    new TutorialPopup.TutorialStep
    {
        title = "Welcome!",
        description = "Click this button to continue",
        highlightTarget = button.GetComponent<RectTransform>()
    }
};

tutorial.StartTutorial(steps);
```

### 4. Inventory & Tooltips

```csharp
// Inventory system
InventoryUI inventory = GetComponent<InventoryUI>();

// Register items
inventory.RegisterItem(new InventoryUI.ItemData
{
    itemId = "sword_01",
    itemName = "Iron Sword",
    icon = swordSprite,
    stackSize = 1,
    description = "A basic iron sword",
    value = 50
});

// Add/remove items
inventory.AddItem("sword_01", 1);
inventory.RemoveItem("health_potion", 3);

bool hasSword = inventory.HasItem("sword_01");
int potionCount = inventory.GetItemCount("health_potion");

// Sort and clear
inventory.SortInventory();
inventory.ClearInventory();

// Toggle inventory
inventory.ToggleInventory();

// Tooltips (automatic with ItemSlot)
TooltipManager.Instance.ShowTooltip("Iron Sword", "A basic iron sword\nDamage: 15");
TooltipManager.Instance.HideTooltip();
```

## System Details

### UIManager
- **Screen Stack**: Push/pop screens with automatic transitions
- **Input Blocking**: Disable input during transitions
- **Transition Control**: Immediate or animated transitions
- **Screen Queries**: Check active screens, get current screen

### UIScreen
- **Transition Types**: None, Fade, Scale, SlideLeft/Right/Up/Down
- **Custom Curves**: AnimationCurve support for transitions
- **Event Hooks**: OnShown(), OnHiding() virtual methods
- **CanvasGroup**: Automatic alpha/interactable/raycast control

### MenuSystem
- **Pause Control**: Pause/resume with time scaling
- **Scene Management**: Load game/main menu scenes
- **ESC Key**: Automatic pause toggle on ESC
- **Settings Integration**: Open settings from any menu

### HealthBar
- **Smooth Fill**: Lerp-based fill animation
- **Damage Flash**: White flash on damage
- **Shake Effect**: Screen shake on damage
- **Color Gradient**: Health-based color (red→yellow→green)
- **Text Display**: Show health as numbers or percentage

### ProgressBar
- **Fill Modes**: Linear horizontal or radial 360°
- **Pulse Animation**: Pulsing effect during progress
- **Auto-Hide**: Hide when complete with fade
- **Color Lerp**: Color changes from incomplete to complete

### DamageNumbers
- **Object Pooling**: Reuses text objects to reduce GC
- **Float Animation**: Numbers float upward
- **Random Spread**: Random horizontal offset
- **Color Coding**: Normal/critical/heal colors
- **Bounce Effect**: Scale bounce animation

### Minimap
- **Camera Follow**: Orthographic camera follows player
- **Rotation**: Optional rotation with player
- **Icon System**: Add/remove icons dynamically
- **Zoom Control**: Adjustable zoom level
- **Range Culling**: Hides icons outside minimap range

### DialogueSystem
- **Typewriter Effect**: Character-by-character text reveal
- **Voice Audio**: Optional voice clip per line
- **Character Portraits**: Show character images
- **Choice Branches**: Multiple choice support with callbacks
- **Auto-Advance**: Optional timed auto-advance

### NotificationManager
- **Notification Queue**: Manages multiple notifications
- **Priority System**: Higher priority shown first
- **Type Styles**: Info/Success/Warning/Error with colors
- **Slide Animations**: Slide in from right, slide out
- **Max Visible**: Limits simultaneous notifications

### TutorialPopup
- **Step System**: Multi-step tutorials
- **UI Highlighting**: Highlights target UI elements
- **Overlay**: Darkens screen except highlighted area
- **Arrow Indicators**: Points to target
- **Progress Display**: Shows current step/total

### InventoryUI
- **Grid Layout**: Configurable rows/columns
- **Item Stacking**: Stack similar items up to stack size
- **Sort Function**: Sort items alphabetically
- **Item Database**: Central item data registry
- **Add/Remove**: Automatic slot finding and stacking

### ItemSlot
- **Drag & Drop**: Full drag-and-drop support
- **Swap Items**: Drag to swap between slots
- **Visual Feedback**: Highlight on hover
- **Right Click**: Use/drop items on right-click
- **Stack Display**: Shows item count if > 1

### TooltipManager
- **Mouse Follow**: Tooltip follows mouse cursor
- **Delay**: Configurable show delay
- **Auto-Position**: Stays within screen bounds
- **Fade Animation**: Smooth fade in/out
- **Rich Text**: Supports Unity rich text formatting

## Architecture

```
unity_ui/
├── __init__.py
├── ui_engine.py                 # Main orchestrator
├── generators/
│   ├── __init__.py
│   ├── ui_management.py         # UI management systems
│   ├── hud_systems.py           # HUD systems
│   ├── dialogue_systems.py      # Dialogue & notifications
│   └── inventory_systems.py     # Inventory & tooltips
└── README.md
```

## Use Cases

### Game HUD
```csharp
// Setup game HUD
healthBar.Initialize(playerMaxHealth);
minimap.AddIcon(player.transform, playerIcon, Color.blue);

// Update during gameplay
void TakeDamage(float damage)
{
    healthBar.ModifyHealth(-damage);
    damageNumbers.ShowDamage(transform.position, damage);
}

void UpdateProgress(float progress)
{
    skillBar.SetProgress(progress);
}
```

### Menu Flow
```csharp
// Main menu → Game
UIManager.Instance.SwitchToScreen("MainMenu");
// Click play
UIManager.Instance.SwitchToScreen("GameHUD");

// Pause menu
void Update()
{
    if (Input.GetKeyDown(KeyCode.Escape))
    {
        if (menuSystem.IsPaused())
            menuSystem.Resume();
        else
            menuSystem.Pause();
    }
}
```

### Dialogue Sequences
```csharp
// NPC interaction
void OnInteract()
{
    DialogueLine[] conversation = GetConversationLines();
    DialogueChoice[] choices = GetDialogueChoices();
    
    dialogueSystem.StartDialogue(conversation, choices);
}

// Quest completion
void OnQuestComplete()
{
    NotificationManager.Instance.ShowSuccess("Quest Completed!");
    inventory.AddItem("reward_gold", 100);
}
```

### Inventory Management
```csharp
// Pickup item
void OnPickup(string itemId)
{
    bool success = inventory.AddItem(itemId, 1);
    
    if (success)
    {
        NotificationManager.Instance.ShowSuccess($"Picked up {itemId}");
    }
    else
    {
        NotificationManager.Instance.ShowWarning("Inventory Full!");
    }
}

// Use item
void UseItem(string itemId)
{
    if (inventory.HasItem(itemId))
    {
        inventory.RemoveItem(itemId, 1);
        ApplyItemEffect(itemId);
    }
}
```

## Performance

- **Object Pooling**: DamageNumbers uses pooling to avoid GC
- **CanvasGroup**: Efficient show/hide with alpha instead of SetActive
- **Coroutines**: Smooth animations without Update overhead
- **Lazy Initialization**: Singletons initialize on first use
- **Event System**: Unity's EventSystem for efficient input

## Integration

All systems are standalone Unity components that can be used independently:

1. **UIManager**: Core system for screen management
2. **HUD Systems**: Attach to game UI canvas
3. **Dialogue**: Add to dialogue panel GameObject
4. **Inventory**: Attach to inventory panel with slot container
5. **Tooltips**: Singleton, automatically available globally

## Generated Code

The module generates **13 Unity C# systems** totaling **~5,000 lines of code**:
- Professional Unity component architecture
- Full inspector integration with SerializeField
- Coroutine-based animations
- Event system integration
- Comprehensive XML documentation

## Requirements

- Unity 2020.3+ (LTS)
- Unity UI (uGUI)
- TextMeshPro (optional, for better text rendering)

## License

Part of Stack Template Modules - Unity Game Development Toolkit
