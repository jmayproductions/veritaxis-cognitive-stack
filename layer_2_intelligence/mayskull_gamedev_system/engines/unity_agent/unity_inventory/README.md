# Unity Inventory System Intelligence - Module #176

Comprehensive inventory system for Unity games with items, equipment, crafting, trading, loot tables, and containers.

## Overview

This module generates 10 complete Unity C# inventory systems:

### Inventory Core (2 systems)
- **ItemData** - ScriptableObject for item definitions
- **InventoryManager** - Singleton managing player inventory

### UI & Equipment (3 systems)
- **InventoryUI** - Complete inventory interface
- **EquipmentManager** - Equipment system with visuals
- **ItemPickup** - World item pickups

### Crafting & Trading (2 systems)
- **CraftingSystem** - Recipe-based crafting with stations
- **TradingSystem** - Merchant trading with dynamic pricing

### Loot & Container (3 systems)
- **LootTable** - Weighted random loot generation
- **LootDropper** - Component for dropping loot
- **ItemContainer** - Interactive containers with locks

## Installation

```python
from unity_inventory import InventoryEngine

engine = InventoryEngine()
systems = engine.generate_all_inventory_systems()

# Save systems to Unity project
for filename, code in systems.items():
    with open(f"Assets/Scripts/Inventory/{filename}", "w") as f:
        f.write(code)
```

## Quick Start

### Creating Items

```csharp
// Create item ScriptableObject: Assets/Items/HealthPotion.asset
ItemData healthPotion = ScriptableObject.CreateInstance<ItemData>();
healthPotion.itemId = "health_potion";
healthPotion.itemName = "Health Potion";
healthPotion.description = "Restores 50 HP";
healthPotion.category = ItemCategory.Consumable;
healthPotion.rarity = ItemRarity.Common;
healthPotion.isStackable = true;
healthPotion.maxStackSize = 99;
healthPotion.isUsable = true;
healthPotion.isConsumable = true;
healthPotion.buyPrice = 50;
healthPotion.sellPrice = 25;

// Create weapon with stats
ItemData sword = ScriptableObject.CreateInstance<ItemData>();
sword.itemId = "iron_sword";
sword.itemName = "Iron Sword";
sword.category = ItemCategory.Weapon;
sword.rarity = ItemRarity.Uncommon;
sword.stats = new List<ItemStat> {
    new ItemStat { statName = "Damage", value = 15 },
    new ItemStat { statName = "Attack Speed", value = 1.2f }
};
sword.requiredLevel = 5;
```

### Using Inventory

```csharp
// Add items
InventoryManager.Instance.AddItem(healthPotion, 5); // Add 5 potions
InventoryManager.Instance.AddItem(sword); // Add sword

// Check items
if (InventoryManager.Instance.HasItem("health_potion", 3)) {
    // Player has at least 3 health potions
}

// Use item
InventoryManager.Instance.UseItem(healthPotion);

// Remove items
InventoryManager.Instance.RemoveItem("iron_sword", 1);

// Get items by category
var weapons = InventoryManager.Instance.GetItemsByCategory(ItemCategory.Weapon);
var legendaries = InventoryManager.Instance.GetItemsByRarity(ItemRarity.Legendary);

// Sort inventory
InventoryManager.Instance.SortInventory("rarity"); // name, category, rarity, value, quantity

// Currency
InventoryManager.Instance.AddCurrency(100);
int gold = InventoryManager.Instance.GetCurrency();
```

### Equipment System

```csharp
// Create equipment data
EquipmentData helmet = ScriptableObject.CreateInstance<EquipmentData>();
helmet.itemId = "iron_helmet";
helmet.itemName = "Iron Helmet";
helmet.category = ItemCategory.Armor;
helmet.equipmentSlot = EquipmentSlot.Head;
helmet.stats = new List<ItemStat> {
    new ItemStat { statName = "Defense", value = 10 },
    new ItemStat { statName = "Max HP", value = 25 }
};
helmet.equippedPrefab = helmetPrefab; // Prefab to spawn when equipped

// Equip item
EquipmentManager.Instance.EquipItem(helmet);

// Unequip
EquipmentManager.Instance.UnequipItem(EquipmentSlot.Head);

// Check equipment
if (EquipmentManager.Instance.IsSlotOccupied(EquipmentSlot.Head)) {
    var headItem = EquipmentManager.Instance.GetEquippedItem(EquipmentSlot.Head);
}

// Get total stats from all equipment
Dictionary<string, float> totalStats = EquipmentManager.Instance.GetTotalStats();
float totalDefense = totalStats.ContainsKey("Defense") ? totalStats["Defense"] : 0;

// Power level
float powerLevel = EquipmentManager.Instance.GetEquipmentPowerLevel();
```

### Item Pickups

```csharp
// Create pickup in world
GameObject pickupObj = new GameObject("ItemPickup");
ItemPickup pickup = pickupObj.AddComponent<ItemPickup>();
pickup.itemData = healthPotion;
pickup.quantity = 3;
pickup.pickupRange = 2f;
pickup.pickupKey = KeyCode.E;
pickup.pickupSound = pickupSoundClip;
pickup.pickupEffect = pickupEffectPrefab;

// Player walks near pickup, presses E, item added to inventory automatically
```

### Crafting System

```csharp
// Create crafting recipe
CraftingRecipe swordRecipe = ScriptableObject.CreateInstance<CraftingRecipe>();
swordRecipe.recipeId = "iron_sword_recipe";
swordRecipe.recipeName = "Iron Sword";
swordRecipe.ingredients = new List<CraftingIngredient> {
    new CraftingIngredient(ironIngotItem, 3),
    new CraftingIngredient(leatherItem, 1)
};
swordRecipe.resultItem = ironSwordItem;
swordRecipe.resultQuantity = 1;
swordRecipe.requiredStation = "Forge";
swordRecipe.craftingTime = 3f; // 3 seconds
swordRecipe.experienceGained = 25;

// Learn recipe
CraftingSystem.Instance.LearnRecipe(swordRecipe);

// Check if can craft
if (swordRecipe.HasIngredients()) {
    // Set station and craft
    CraftingSystem.Instance.SetCraftingStation("Forge");
    CraftingSystem.Instance.StartCrafting(swordRecipe);
}

// Check progress
float progress = CraftingSystem.Instance.GetCraftingProgress(); // 0.0 to 1.0

// Get craftable recipes
var craftable = CraftingSystem.Instance.GetCraftableRecipes();
```

### Trading System

```csharp
// Setup merchant
TradingSystem merchant = merchantNPC.GetComponent<TradingSystem>();
merchant.merchantName = "Blacksmith";
merchant.buyPriceMultiplier = 1.2f; // 20% markup
merchant.sellPriceMultiplier = 0.5f; // 50% of base price
merchant.canSellToMerchant = true;
merchant.restockOverTime = true;
merchant.restockInterval = 3600f; // 1 hour

// Add merchant inventory
merchant.AddMerchantItem(ironSwordItem, stock: 5, buyPriceOverride: 100, isUnlocked: true);
merchant.AddMerchantItem(healthPotionItem, stock: -1, buyPriceOverride: 50); // Infinite stock

// Start trading
merchant.StartTrading();

// Buy item
bool success = merchant.BuyItem(ironSwordItem, quantity: 1);
if (success) {
    // Item purchased, currency deducted
}

// Sell item
success = merchant.SellItem(oldWeaponItem, quantity: 1);
if (success) {
    // Item sold, currency added
}

// End trading
merchant.EndTrading();
```

### Loot System

```csharp
// Create loot table
LootTable enemyLoot = ScriptableObject.CreateInstance<LootTable>();
enemyLoot.lootTableId = "goblin_loot";
enemyLoot.tableName = "Goblin Loot";
enemyLoot.possibleDrops = new List<LootDrop> {
    new LootDrop { 
        itemData = goldCoinItem, 
        dropChance = 80f, 
        minQuantity = 5, 
        maxQuantity = 15,
        weight = 10
    },
    new LootDrop { 
        itemData = healthPotionItem, 
        dropChance = 50f, 
        minQuantity = 1, 
        maxQuantity = 2,
        weight = 5
    },
    new LootDrop { 
        itemData = rareGemItem, 
        dropChance = 10f, 
        minQuantity = 1, 
        maxQuantity = 1,
        weight = 1
    }
};
enemyLoot.minCurrency = 10;
enemyLoot.maxCurrency = 50;
enemyLoot.guaranteedDrops = 1; // At least 1 drop guaranteed
enemyLoot.maxDrops = 3;
enemyLoot.allowDuplicates = false;

// Add to enemy
LootDropper dropper = enemyGameObject.AddComponent<LootDropper>();
dropper.lootTable = enemyLoot;
dropper.dropOnDestroy = true;
dropper.dropRadius = 2f;
dropper.lootDropPrefab = itemPickupPrefab;
dropper.dropSound = dropSoundClip;
dropper.dropEffect = dropEffectPrefab;

// When enemy dies (destroyed), loot spawns automatically
// Or manually drop:
List<InventoryItem> loot = enemyLoot.GenerateLoot();
int currency = enemyLoot.GenerateCurrency();
```

### Container System

```csharp
// Create chest
GameObject chestObj = new GameObject("Chest");
ItemContainer chest = chestObj.AddComponent<ItemContainer>();
chest.containerName = "Treasure Chest";
chest.containerSize = 20;
chest.interactionRange = 3f;
chest.interactKey = KeyCode.E;
chest.isLocked = true;
chest.requiredKeyId = "iron_key";
chest.openSound = chestOpenSound;
chest.closeSound = chestCloseSound;

// Add starting items
chest.startingItems = new List<ItemData> { goldBarsItem, healthPotionItem, magicScrollItem };

// Player interaction (automatic when in range and pressing E)
// Container checks for key, opens if player has it

// Manually manipulate
chest.AddItem(newItem);
chest.RemoveItem(oldItem);
chest.TransferToPlayer(itemToTransfer); // Move to player inventory
chest.TransferFromPlayer(itemFromPlayer); // Move from player to chest

// Container management
bool isFull = chest.IsFull();
int space = chest.GetAvailableSpace();
var items = chest.GetItems();

// Lock/unlock
chest.Unlock();
chest.Lock();
```

## Events

All systems provide events for integration:

```csharp
// Inventory events
InventoryManager.Instance.OnItemAdded += (item, quantity) => Debug.Log($"Added {quantity}x {item.itemName}");
InventoryManager.Instance.OnItemRemoved += (item, quantity) => Debug.Log($"Removed {quantity}x {item.itemName}");
InventoryManager.Instance.OnItemUsed += (item) => Debug.Log($"Used {item.itemName}");
InventoryManager.Instance.OnCurrencyChanged += (amount) => UpdateGoldUI(amount);

// Equipment events
EquipmentManager.Instance.OnItemEquipped += (slot, item) => UpdateCharacterVisuals();
EquipmentManager.Instance.OnItemUnequipped += (slot, item) => UpdateCharacterVisuals();

// Crafting events
CraftingSystem.Instance.OnCraftingStarted += (recipe) => ShowCraftingUI();
CraftingSystem.Instance.OnCraftingCompleted += (recipe, result) => PlaySuccessSound();
CraftingSystem.Instance.OnCraftingProgress += (progress) => UpdateProgressBar(progress);

// Trading events
merchant.OnItemPurchased += (item, quantity, cost) => PlayPurchaseSound();
merchant.OnItemSold += (item, quantity, value) => PlaySellSound();

// Container events
chest.OnContainerOpened += () => ShowContainerUI();
chest.OnContainerClosed += () => HideContainerUI();
chest.OnItemAdded += (item) => RefreshContainerDisplay();
```

## Integration

### With Quest System (Module #174)

```csharp
// Quest: Collect 10 health potions
void CheckQuestProgress() {
    int potionCount = InventoryManager.Instance.GetItemQuantity("health_potion");
    if (potionCount >= 10) {
        QuestManager.Instance.CompleteObjective(questId, "collect_potions");
    }
}

// Listen for item additions
InventoryManager.Instance.OnItemAdded += (item, quantity) => {
    if (item.itemId == "health_potion") {
        CheckQuestProgress();
    }
};

// Quest reward: Give item
void CompleteQuest() {
    InventoryManager.Instance.AddItem(rewardWeaponItem);
    InventoryManager.Instance.AddCurrency(500);
}
```

### With Dialogue System (Module #175)

```csharp
// Dialogue condition: Has item
public class HasItemCondition : DialogueCondition {
    public string itemId;
    public int quantity = 1;
    
    public override bool Evaluate() {
        return InventoryManager.Instance.HasItem(itemId, quantity);
    }
}

// Dialogue action: Give/take items
public class GiveItemAction : DialogueAction {
    public ItemData item;
    public int quantity;
    
    public override void Execute() {
        InventoryManager.Instance.AddItem(item, quantity);
    }
}

public class TakeItemAction : DialogueAction {
    public string itemId;
    public int quantity;
    
    public override void Execute() {
        InventoryManager.Instance.RemoveItem(itemId, quantity);
    }
}
```

### With Save System (Module #173)

```csharp
[System.Serializable]
public class InventorySaveData {
    public List<InventoryItemData> items;
    public int currency;
    public Dictionary<string, InventoryItemData> equippedItems;
    public List<string> knownRecipes;
}

public void SaveInventory() {
    var saveData = new InventorySaveData {
        items = SerializeInventoryItems(),
        currency = InventoryManager.Instance.GetCurrency(),
        equippedItems = SerializeEquippedItems(),
        knownRecipes = GetKnownRecipeIds()
    };
    SaveSystem.Instance.SaveData("inventory", saveData);
}

public void LoadInventory() {
    var saveData = SaveSystem.Instance.LoadData<InventorySaveData>("inventory");
    if (saveData != null) {
        RestoreInventoryItems(saveData.items);
        InventoryManager.Instance.AddCurrency(saveData.currency);
        RestoreEquippedItems(saveData.equippedItems);
        RestoreKnownRecipes(saveData.knownRecipes);
    }
}
```

## System Requirements

- Unity 2020.3 or higher
- TextMeshPro (for UI)
- Input System (optional, can use legacy input)

## Architecture

- **ScriptableObject Pattern**: Data-driven design for items, recipes, and loot
- **Singleton Pattern**: Global managers for easy access
- **Event-Driven**: Loose coupling with C# events
- **Dictionary Storage**: Fast lookups for equipped items and stats
- **LINQ Integration**: Filtering and sorting capabilities
- **Weighted Random**: Fair loot distribution with weight system

## Features

### ItemData System
- Multiple item categories (Weapon, Armor, Consumable, Material, Quest, Misc)
- 6 rarity levels with color coding
- Stackable items with max stack size
- Item stats with percentage support
- Level and class requirements
- Use effects and sounds
- Validation system

### Inventory Management
- Configurable size or unlimited
- Automatic stacking with overflow
- Currency tracking
- Category and rarity filtering
- Multi-criteria sorting
- Weight calculation
- Comprehensive events

### Equipment System
- 11 equipment slots
- Two-handed weapon support
- Visual prefab spawning
- Stat aggregation
- Power level calculation
- Slot transforms for visual attachment

### Crafting
- Recipe-based with ingredients
- Crafting station requirements
- Time-based progression
- Experience rewards
- Recipe learning system
- Station validation

### Trading
- Dynamic pricing with multipliers
- Stock management with limits
- Infinite stock option
- Unlock system for items
- Auto-restocking
- Purchase validation

### Loot System
- Weighted random selection
- Drop chance percentages
- Quantity ranges
- Guaranteed drops
- Duplicate control
- Currency generation
- Auto-drop on destroy

### Containers
- Lock system with keys
- Lockpicking support (extensible)
- Size limits
- Starting items
- Transfer mechanics
- Interaction prompts
- Animation and sound integration

## Performance

- Dictionary-based lookups: O(1)
- LINQ queries optimized for readability
- Event-driven updates minimize polling
- Object pooling recommended for item pickups
- ScriptableObjects shared in memory

## License

Part of the AI Logic System - Module #176

---

**Module #176: Unity Inventory System Intelligence**  
*10 comprehensive inventory systems for Unity games*
