"""
Unity Inventory System Intelligence - Inventory Core Generator
Module #176

Generates inventory core systems including item data and inventory manager.
"""


class InventoryCoreGenerator:
    """Generator for inventory core systems"""
    
    def generate_item_data(self) -> str:
        """Generate ItemData ScriptableObject"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.InventorySystem
{
    /// <summary>
    /// Item category
    /// </summary>
    public enum ItemCategory
    {
        Weapon,
        Armor,
        Consumable,
        Material,
        QuestItem,
        Misc
    }
    
    /// <summary>
    /// Item rarity
    /// </summary>
    public enum ItemRarity
    {
        Common,
        Uncommon,
        Rare,
        Epic,
        Legendary,
        Mythic
    }
    
    /// <summary>
    /// Item stat modifier
    /// </summary>
    [Serializable]
    public class ItemStat
    {
        public string statName; // "Health", "Damage", "Defense", etc.
        public float value;
        public bool isPercentage = false;
        
        public string GetDisplayText()
        {
            if (isPercentage)
            {
                return $"{statName}: {value}%";
            }
            return $"{statName}: {(value >= 0 ? "+" : "")}{value}";
        }
    }
    
    /// <summary>
    /// Scriptable object for item data
    /// </summary>
    [CreateAssetMenu(fileName = "New Item", menuName = "Inventory System/Item Data")]
    public class ItemData : ScriptableObject
    {
        [Header("Basic Info")]
        public string itemId;
        public string itemName;
        
        [TextArea(2, 5)]
        public string description;
        
        public Sprite icon;
        public GameObject prefab; // For world items
        
        [Header("Category")]
        public ItemCategory category = ItemCategory.Misc;
        public ItemRarity rarity = ItemRarity.Common;
        
        [Header("Stack Settings")]
        public bool isStackable = true;
        public int maxStackSize = 99;
        
        [Header("Value")]
        public int buyPrice = 10;
        public int sellPrice = 5;
        
        [Header("Usage")]
        public bool isUsable = false;
        public bool isConsumable = false;
        public bool isDroppable = true;
        public bool isTradeable = true;
        
        [Header("Stats")]
        public List<ItemStat> stats = new List<ItemStat>();
        
        [Header("Requirements")]
        public int requiredLevel = 1;
        public List<string> requiredClasses = new List<string>();
        
        [Header("Effects")]
        public string useEffectId; // ID for effect when used
        public AudioClip useSound;
        public GameObject useEffectPrefab;
        
        /// <summary>
        /// Get rarity color
        /// </summary>
        public Color GetRarityColor()
        {
            return rarity switch
            {
                ItemRarity.Common => new Color(0.8f, 0.8f, 0.8f), // Gray
                ItemRarity.Uncommon => new Color(0.2f, 1f, 0.2f), // Green
                ItemRarity.Rare => new Color(0.2f, 0.5f, 1f), // Blue
                ItemRarity.Epic => new Color(0.7f, 0.2f, 1f), // Purple
                ItemRarity.Legendary => new Color(1f, 0.6f, 0f), // Orange
                ItemRarity.Mythic => new Color(1f, 0.2f, 0.2f), // Red
                _ => Color.white
            };
        }
        
        /// <summary>
        /// Get display name with rarity
        /// </summary>
        public string GetDisplayName()
        {
            return $"[{rarity}] {itemName}";
        }
        
        /// <summary>
        /// Get stat value by name
        /// </summary>
        public float GetStatValue(string statName)
        {
            ItemStat stat = stats.Find(s => s.statName == statName);
            return stat != null ? stat.value : 0f;
        }
        
        /// <summary>
        /// Check if player meets requirements
        /// </summary>
        public bool MeetsRequirements(int playerLevel, string playerClass)
        {
            if (playerLevel < requiredLevel)
            {
                return false;
            }
            
            if (requiredClasses.Count > 0 && !requiredClasses.Contains(playerClass))
            {
                return false;
            }
            
            return true;
        }
        
        /// <summary>
        /// Validate item data
        /// </summary>
        public bool Validate()
        {
            if (string.IsNullOrEmpty(itemId))
            {
                Debug.LogError($"Item must have an ID: {name}");
                return false;
            }
            
            if (string.IsNullOrEmpty(itemName))
            {
                Debug.LogError($"Item must have a name: {itemId}");
                return false;
            }
            
            if (maxStackSize < 1)
            {
                Debug.LogError($"Max stack size must be at least 1: {itemId}");
                return false;
            }
            
            if (sellPrice > buyPrice)
            {
                Debug.LogWarning($"Sell price is higher than buy price: {itemId}");
            }
            
            return true;
        }
    }
}
'''
    
    def generate_inventory_manager(self) -> str:
        """Generate InventoryManager singleton"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

namespace Game.InventorySystem
{
    /// <summary>
    /// Inventory item instance
    /// </summary>
    [Serializable]
    public class InventoryItem
    {
        public ItemData itemData;
        public int quantity = 1;
        public string uniqueId; // For non-stackable items with different stats
        public Dictionary<string, float> customStats = new Dictionary<string, float>(); // Override stats
        
        public InventoryItem(ItemData data, int qty = 1)
        {
            itemData = data;
            quantity = qty;
            uniqueId = Guid.NewGuid().ToString();
        }
        
        /// <summary>
        /// Get effective stat value (with custom overrides)
        /// </summary>
        public float GetStatValue(string statName)
        {
            if (customStats.ContainsKey(statName))
            {
                return customStats[statName];
            }
            
            return itemData.GetStatValue(statName);
        }
        
        /// <summary>
        /// Clone this item
        /// </summary>
        public InventoryItem Clone()
        {
            InventoryItem clone = new InventoryItem(itemData, quantity);
            clone.customStats = new Dictionary<string, float>(customStats);
            return clone;
        }
    }
    
    /// <summary>
    /// Manages player inventory
    /// </summary>
    public class InventoryManager : MonoBehaviour
    {
        public static InventoryManager Instance { get; private set; }
        
        [Header("Settings")]
        [SerializeField] private int inventorySize = 50;
        [SerializeField] private bool unlimitedInventory = false;
        [SerializeField] private int currency = 0;
        
        [Header("Item Database")]
        [SerializeField] private List<ItemData> itemDatabase = new List<ItemData>();
        
        // Inventory storage
        private List<InventoryItem> items = new List<InventoryItem>();
        
        // Events
        public event Action<InventoryItem> OnItemAdded;
        public event Action<InventoryItem, int> OnItemRemoved;
        public event Action<InventoryItem, int> OnItemQuantityChanged;
        public event Action<InventoryItem> OnItemUsed;
        public event Action<int> OnCurrencyChanged;
        public event Action OnInventoryChanged;
        
        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else
            {
                Destroy(gameObject);
            }
        }
        
        /// <summary>
        /// Add item to inventory
        /// </summary>
        public bool AddItem(ItemData itemData, int quantity = 1)
        {
            if (itemData == null || quantity <= 0)
            {
                return false;
            }
            
            // Check if stackable
            if (itemData.isStackable)
            {
                // Find existing stack
                InventoryItem existingItem = items.Find(i => i.itemData == itemData);
                
                if (existingItem != null)
                {
                    // Add to existing stack
                    int oldQuantity = existingItem.quantity;
                    existingItem.quantity += quantity;
                    
                    // Handle max stack size
                    if (existingItem.quantity > itemData.maxStackSize)
                    {
                        int overflow = existingItem.quantity - itemData.maxStackSize;
                        existingItem.quantity = itemData.maxStackSize;
                        
                        // Create new stack for overflow
                        if (overflow > 0)
                        {
                            AddItem(itemData, overflow);
                        }
                    }
                    
                    OnItemQuantityChanged?.Invoke(existingItem, existingItem.quantity - oldQuantity);
                    OnInventoryChanged?.Invoke();
                    return true;
                }
            }
            
            // Check inventory space
            if (!unlimitedInventory && items.Count >= inventorySize)
            {
                Debug.Log("Inventory is full!");
                return false;
            }
            
            // Add new item
            InventoryItem newItem = new InventoryItem(itemData, quantity);
            items.Add(newItem);
            
            OnItemAdded?.Invoke(newItem);
            OnInventoryChanged?.Invoke();
            
            Debug.Log($"Added {quantity}x {itemData.itemName}");
            return true;
        }
        
        /// <summary>
        /// Add item by ID
        /// </summary>
        public bool AddItem(string itemId, int quantity = 1)
        {
            ItemData itemData = GetItemDataById(itemId);
            if (itemData == null)
            {
                Debug.LogError($"Item not found: {itemId}");
                return false;
            }
            
            return AddItem(itemData, quantity);
        }
        
        /// <summary>
        /// Remove item from inventory
        /// </summary>
        public bool RemoveItem(ItemData itemData, int quantity = 1)
        {
            if (itemData == null || quantity <= 0)
            {
                return false;
            }
            
            InventoryItem item = items.Find(i => i.itemData == itemData);
            if (item == null)
            {
                Debug.Log($"Item not found in inventory: {itemData.itemName}");
                return false;
            }
            
            if (item.quantity < quantity)
            {
                Debug.Log($"Not enough {itemData.itemName} (have {item.quantity}, need {quantity})");
                return false;
            }
            
            item.quantity -= quantity;
            
            if (item.quantity <= 0)
            {
                items.Remove(item);
            }
            
            OnItemRemoved?.Invoke(item, quantity);
            OnInventoryChanged?.Invoke();
            
            Debug.Log($"Removed {quantity}x {itemData.itemName}");
            return true;
        }
        
        /// <summary>
        /// Remove item by ID
        /// </summary>
        public bool RemoveItem(string itemId, int quantity = 1)
        {
            ItemData itemData = GetItemDataById(itemId);
            if (itemData == null)
            {
                Debug.LogError($"Item not found: {itemId}");
                return false;
            }
            
            return RemoveItem(itemData, quantity);
        }
        
        /// <summary>
        /// Remove specific item instance
        /// </summary>
        public bool RemoveItemInstance(InventoryItem item)
        {
            if (items.Contains(item))
            {
                items.Remove(item);
                OnItemRemoved?.Invoke(item, item.quantity);
                OnInventoryChanged?.Invoke();
                return true;
            }
            
            return false;
        }
        
        /// <summary>
        /// Use an item
        /// </summary>
        public bool UseItem(InventoryItem item)
        {
            if (item == null || !item.itemData.isUsable)
            {
                return false;
            }
            
            // TODO: Implement item effects
            Debug.Log($"Using item: {item.itemData.itemName}");
            
            // Play sound
            if (item.itemData.useSound != null)
            {
                AudioSource.PlayClipAtPoint(item.itemData.useSound, Camera.main.transform.position);
            }
            
            // Spawn effect
            if (item.itemData.useEffectPrefab != null)
            {
                Instantiate(item.itemData.useEffectPrefab, transform.position, Quaternion.identity);
            }
            
            OnItemUsed?.Invoke(item);
            
            // Remove if consumable
            if (item.itemData.isConsumable)
            {
                RemoveItem(item.itemData, 1);
            }
            
            return true;
        }
        
        /// <summary>
        /// Check if inventory has item
        /// </summary>
        public bool HasItem(ItemData itemData, int quantity = 1)
        {
            if (itemData == null)
            {
                return false;
            }
            
            InventoryItem item = items.Find(i => i.itemData == itemData);
            return item != null && item.quantity >= quantity;
        }
        
        /// <summary>
        /// Check if inventory has item by ID
        /// </summary>
        public bool HasItem(string itemId, int quantity = 1)
        {
            ItemData itemData = GetItemDataById(itemId);
            return itemData != null && HasItem(itemData, quantity);
        }
        
        /// <summary>
        /// Get item quantity
        /// </summary>
        public int GetItemQuantity(ItemData itemData)
        {
            if (itemData == null)
            {
                return 0;
            }
            
            InventoryItem item = items.Find(i => i.itemData == itemData);
            return item != null ? item.quantity : 0;
        }
        
        /// <summary>
        /// Get item quantity by ID
        /// </summary>
        public int GetItemQuantity(string itemId)
        {
            ItemData itemData = GetItemDataById(itemId);
            return itemData != null ? GetItemQuantity(itemData) : 0;
        }
        
        /// <summary>
        /// Get all items
        /// </summary>
        public List<InventoryItem> GetItems()
        {
            return new List<InventoryItem>(items);
        }
        
        /// <summary>
        /// Get items by category
        /// </summary>
        public List<InventoryItem> GetItemsByCategory(ItemCategory category)
        {
            return items.Where(i => i.itemData.category == category).ToList();
        }
        
        /// <summary>
        /// Get items by rarity
        /// </summary>
        public List<InventoryItem> GetItemsByRarity(ItemRarity rarity)
        {
            return items.Where(i => i.itemData.rarity == rarity).ToList();
        }
        
        /// <summary>
        /// Sort inventory
        /// </summary>
        public void SortInventory(string sortBy = "name")
        {
            switch (sortBy.ToLower())
            {
                case "name":
                    items = items.OrderBy(i => i.itemData.itemName).ToList();
                    break;
                
                case "category":
                    items = items.OrderBy(i => i.itemData.category).ThenBy(i => i.itemData.itemName).ToList();
                    break;
                
                case "rarity":
                    items = items.OrderByDescending(i => i.itemData.rarity).ThenBy(i => i.itemData.itemName).ToList();
                    break;
                
                case "value":
                    items = items.OrderByDescending(i => i.itemData.buyPrice).ToList();
                    break;
                
                case "quantity":
                    items = items.OrderByDescending(i => i.quantity).ToList();
                    break;
            }
            
            OnInventoryChanged?.Invoke();
        }
        
        /// <summary>
        /// Clear inventory
        /// </summary>
        public void ClearInventory()
        {
            items.Clear();
            OnInventoryChanged?.Invoke();
        }
        
        /// <summary>
        /// Get available inventory space
        /// </summary>
        public int GetAvailableSpace()
        {
            if (unlimitedInventory)
            {
                return int.MaxValue;
            }
            
            return inventorySize - items.Count;
        }
        
        /// <summary>
        /// Check if inventory is full
        /// </summary>
        public bool IsInventoryFull()
        {
            return !unlimitedInventory && items.Count >= inventorySize;
        }
        
        /// <summary>
        /// Add currency
        /// </summary>
        public void AddCurrency(int amount)
        {
            if (amount <= 0)
            {
                return;
            }
            
            currency += amount;
            OnCurrencyChanged?.Invoke(currency);
            Debug.Log($"Added {amount} currency. Total: {currency}");
        }
        
        /// <summary>
        /// Remove currency
        /// </summary>
        public bool RemoveCurrency(int amount)
        {
            if (amount <= 0 || currency < amount)
            {
                return false;
            }
            
            currency -= amount;
            OnCurrencyChanged?.Invoke(currency);
            Debug.Log($"Removed {amount} currency. Total: {currency}");
            return true;
        }
        
        /// <summary>
        /// Get currency
        /// </summary>
        public int GetCurrency()
        {
            return currency;
        }
        
        /// <summary>
        /// Load item database
        /// </summary>
        public void LoadItemDatabase(List<ItemData> items)
        {
            itemDatabase = new List<ItemData>(items);
            Debug.Log($"Loaded {itemDatabase.Count} items into database");
        }
        
        /// <summary>
        /// Get item data by ID
        /// </summary>
        public ItemData GetItemDataById(string itemId)
        {
            return itemDatabase.Find(i => i.itemId == itemId);
        }
        
        /// <summary>
        /// Get total inventory weight (if needed)
        /// </summary>
        public int GetTotalWeight()
        {
            // TODO: Implement weight system if needed
            return items.Sum(i => i.quantity);
        }
    }
}
'''
    
    def generate_all_inventory_core_systems(self) -> dict:
        """Generate all inventory core systems"""
        return {
            "ItemData.cs": self.generate_item_data(),
            "InventoryManager.cs": self.generate_inventory_manager(),
        }
