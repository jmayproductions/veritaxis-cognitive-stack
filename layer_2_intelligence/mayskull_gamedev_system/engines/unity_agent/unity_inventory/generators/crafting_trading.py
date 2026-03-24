"""
Unity Inventory System Intelligence - Crafting & Trading Generator
Module #176

Generates crafting and trading systems.
"""


class CraftingTradingGenerator:
    """Generator for crafting and trading systems"""
    
    def generate_crafting_system(self) -> str:
        """Generate CraftingSystem"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

namespace Game.InventorySystem
{
    /// <summary>
    /// Crafting recipe ingredient
    /// </summary>
    [Serializable]
    public class CraftingIngredient
    {
        public ItemData itemData;
        public int quantity = 1;
        
        public CraftingIngredient(ItemData data, int qty)
        {
            itemData = data;
            quantity = qty;
        }
    }
    
    /// <summary>
    /// Crafting recipe
    /// </summary>
    [CreateAssetMenu(fileName = "New Recipe", menuName = "Inventory System/Crafting Recipe")]
    public class CraftingRecipe : ScriptableObject
    {
        [Header("Recipe Info")]
        public string recipeId;
        public string recipeName;
        
        [TextArea(2, 4)]
        public string description;
        
        public Sprite icon;
        
        [Header("Ingredients")]
        public List<CraftingIngredient> ingredients = new List<CraftingIngredient>();
        
        [Header("Result")]
        public ItemData resultItem;
        public int resultQuantity = 1;
        
        [Header("Requirements")]
        public int requiredLevel = 1;
        public string requiredStation; // "Workbench", "Forge", "Alchemy Table", etc.
        
        [Header("Crafting")]
        public float craftingTime = 1f;
        public int experienceGained = 10;
        
        /// <summary>
        /// Check if player has ingredients
        /// </summary>
        public bool HasIngredients()
        {
            foreach (var ingredient in ingredients)
            {
                if (!InventoryManager.Instance.HasItem(ingredient.itemData, ingredient.quantity))
                {
                    return false;
                }
            }
            return true;
        }
        
        /// <summary>
        /// Get missing ingredients
        /// </summary>
        public List<CraftingIngredient> GetMissingIngredients()
        {
            List<CraftingIngredient> missing = new List<CraftingIngredient>();
            
            foreach (var ingredient in ingredients)
            {
                int hasQuantity = InventoryManager.Instance.GetItemQuantity(ingredient.itemData);
                if (hasQuantity < ingredient.quantity)
                {
                    int missingAmount = ingredient.quantity - hasQuantity;
                    missing.Add(new CraftingIngredient(ingredient.itemData, missingAmount));
                }
            }
            
            return missing;
        }
        
        /// <summary>
        /// Validate recipe
        /// </summary>
        public bool Validate()
        {
            if (string.IsNullOrEmpty(recipeId))
            {
                Debug.LogError("Recipe must have an ID");
                return false;
            }
            
            if (ingredients.Count == 0)
            {
                Debug.LogError($"Recipe {recipeId} has no ingredients");
                return false;
            }
            
            if (resultItem == null)
            {
                Debug.LogError($"Recipe {recipeId} has no result item");
                return false;
            }
            
            return true;
        }
    }
    
    /// <summary>
    /// Crafting system manager
    /// </summary>
    public class CraftingSystem : MonoBehaviour
    {
        public static CraftingSystem Instance { get; private set; }
        
        [Header("Recipes")]
        [SerializeField] private List<CraftingRecipe> availableRecipes = new List<CraftingRecipe>();
        
        [Header("Settings")]
        [SerializeField] private bool requireCraftingStation = true;
        [SerializeField] private string currentStation = "";
        
        // Crafting state
        private CraftingRecipe currentRecipe;
        private float craftingProgress = 0f;
        private bool isCrafting = false;
        
        // Events
        public event Action<CraftingRecipe> OnCraftingStarted;
        public event Action<CraftingRecipe, ItemData> OnCraftingCompleted;
        public event Action<CraftingRecipe> OnCraftingFailed;
        public event Action<float> OnCraftingProgress;
        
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
        
        private void Update()
        {
            // Update crafting progress
            if (isCrafting && currentRecipe != null)
            {
                craftingProgress += Time.deltaTime;
                
                float progress = craftingProgress / currentRecipe.craftingTime;
                OnCraftingProgress?.Invoke(progress);
                
                if (craftingProgress >= currentRecipe.craftingTime)
                {
                    CompleteCrafting();
                }
            }
        }
        
        /// <summary>
        /// Start crafting a recipe
        /// </summary>
        public bool StartCrafting(CraftingRecipe recipe)
        {
            if (recipe == null || !recipe.Validate())
            {
                Debug.LogError("Invalid recipe");
                return false;
            }
            
            if (isCrafting)
            {
                Debug.Log("Already crafting");
                return false;
            }
            
            // Check station requirement
            if (requireCraftingStation && !string.IsNullOrEmpty(recipe.requiredStation))
            {
                if (currentStation != recipe.requiredStation)
                {
                    Debug.Log($"Requires crafting station: {recipe.requiredStation}");
                    OnCraftingFailed?.Invoke(recipe);
                    return false;
                }
            }
            
            // Check ingredients
            if (!recipe.HasIngredients())
            {
                Debug.Log("Missing ingredients");
                var missing = recipe.GetMissingIngredients();
                foreach (var ingredient in missing)
                {
                    Debug.Log($"Missing: {ingredient.quantity}x {ingredient.itemData.itemName}");
                }
                OnCraftingFailed?.Invoke(recipe);
                return false;
            }
            
            // Consume ingredients
            foreach (var ingredient in recipe.ingredients)
            {
                InventoryManager.Instance.RemoveItem(ingredient.itemData, ingredient.quantity);
            }
            
            // Start crafting
            currentRecipe = recipe;
            craftingProgress = 0f;
            isCrafting = true;
            
            OnCraftingStarted?.Invoke(recipe);
            Debug.Log($"Started crafting: {recipe.recipeName}");
            
            return true;
        }
        
        /// <summary>
        /// Complete crafting
        /// </summary>
        private void CompleteCrafting()
        {
            if (currentRecipe == null) return;
            
            // Add result to inventory
            bool success = InventoryManager.Instance.AddItem(currentRecipe.resultItem, currentRecipe.resultQuantity);
            
            if (success)
            {
                Debug.Log($"Crafted {currentRecipe.resultQuantity}x {currentRecipe.resultItem.itemName}");
                OnCraftingCompleted?.Invoke(currentRecipe, currentRecipe.resultItem);
                
                // TODO: Add crafting experience
                // PlayerStats.Instance.AddExperience(currentRecipe.experienceGained);
            }
            else
            {
                Debug.LogError("Failed to add crafted item to inventory (inventory full?)");
                OnCraftingFailed?.Invoke(currentRecipe);
            }
            
            // Reset state
            currentRecipe = null;
            craftingProgress = 0f;
            isCrafting = false;
        }
        
        /// <summary>
        /// Cancel crafting
        /// </summary>
        public void CancelCrafting()
        {
            if (!isCrafting) return;
            
            Debug.Log("Crafting cancelled");
            
            // Optionally refund ingredients
            // TODO: Implement partial refund based on progress
            
            currentRecipe = null;
            craftingProgress = 0f;
            isCrafting = false;
        }
        
        /// <summary>
        /// Get available recipes
        /// </summary>
        public List<CraftingRecipe> GetAvailableRecipes()
        {
            return new List<CraftingRecipe>(availableRecipes);
        }
        
        /// <summary>
        /// Get craftable recipes (has ingredients)
        /// </summary>
        public List<CraftingRecipe> GetCraftableRecipes()
        {
            return availableRecipes.Where(r => r.HasIngredients()).ToList();
        }
        
        /// <summary>
        /// Learn a new recipe
        /// </summary>
        public void LearnRecipe(CraftingRecipe recipe)
        {
            if (recipe != null && !availableRecipes.Contains(recipe))
            {
                availableRecipes.Add(recipe);
                Debug.Log($"Learned recipe: {recipe.recipeName}");
            }
        }
        
        /// <summary>
        /// Check if recipe is known
        /// </summary>
        public bool KnowsRecipe(CraftingRecipe recipe)
        {
            return availableRecipes.Contains(recipe);
        }
        
        /// <summary>
        /// Set current crafting station
        /// </summary>
        public void SetCraftingStation(string stationName)
        {
            currentStation = stationName;
            Debug.Log($"Using crafting station: {stationName}");
        }
        
        /// <summary>
        /// Clear crafting station
        /// </summary>
        public void ClearCraftingStation()
        {
            currentStation = "";
        }
        
        /// <summary>
        /// Check if currently crafting
        /// </summary>
        public bool IsCrafting()
        {
            return isCrafting;
        }
        
        /// <summary>
        /// Get current recipe
        /// </summary>
        public CraftingRecipe GetCurrentRecipe()
        {
            return currentRecipe;
        }
        
        /// <summary>
        /// Get crafting progress
        /// </summary>
        public float GetCraftingProgress()
        {
            return currentRecipe != null ? craftingProgress / currentRecipe.craftingTime : 0f;
        }
    }
}
'''
    
    def generate_trading_system(self) -> str:
        """Generate TradingSystem"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.InventorySystem
{
    /// <summary>
    /// Merchant item for sale
    /// </summary>
    [Serializable]
    public class MerchantItem
    {
        public ItemData itemData;
        public int stock = -1; // -1 = infinite
        public int buyPrice; // Override item's buy price
        public bool isUnlocked = true;
        
        public MerchantItem(ItemData data, int price = -1, int stockAmount = -1)
        {
            itemData = data;
            buyPrice = price > 0 ? price : data.buyPrice;
            stock = stockAmount;
        }
        
        /// <summary>
        /// Check if in stock
        /// </summary>
        public bool IsInStock()
        {
            return stock < 0 || stock > 0;
        }
        
        /// <summary>
        /// Purchase item
        /// </summary>
        public bool Purchase()
        {
            if (!IsInStock())
            {
                return false;
            }
            
            if (stock > 0)
            {
                stock--;
            }
            
            return true;
        }
        
        /// <summary>
        /// Restock item
        /// </summary>
        public void Restock(int amount)
        {
            if (stock >= 0)
            {
                stock += amount;
            }
        }
    }
    
    /// <summary>
    /// Merchant/Shop system
    /// </summary>
    public class TradingSystem : MonoBehaviour
    {
        [Header("Merchant Info")]
        [SerializeField] private string merchantName = "Merchant";
        [SerializeField] private Sprite merchantIcon;
        
        [Header("Inventory")]
        [SerializeField] private List<MerchantItem> merchantInventory = new List<MerchantItem>();
        
        [Header("Settings")]
        [SerializeField] private float buyPriceMultiplier = 1.0f;
        [SerializeField] private float sellPriceMultiplier = 0.5f;
        [SerializeField] private bool canSellToMerchant = true;
        [SerializeField] private bool restockOverTime = false;
        [SerializeField] private float restockInterval = 3600f; // 1 hour
        
        private float lastRestockTime;
        private bool isTradingActive = false;
        
        // Events
        public event Action OnTradingStarted;
        public event Action OnTradingEnded;
        public event Action<ItemData, int, int> OnItemPurchased; // item, quantity, total cost
        public event Action<ItemData, int, int> OnItemSold; // item, quantity, total value
        
        private void Start()
        {
            lastRestockTime = Time.time;
        }
        
        private void Update()
        {
            // Auto restock
            if (restockOverTime && Time.time - lastRestockTime >= restockInterval)
            {
                RestockAll();
                lastRestockTime = Time.time;
            }
        }
        
        /// <summary>
        /// Open trading interface
        /// </summary>
        public void StartTrading()
        {
            isTradingActive = true;
            OnTradingStarted?.Invoke();
            Debug.Log($"Trading with {merchantName}");
        }
        
        /// <summary>
        /// Close trading interface
        /// </summary>
        public void EndTrading()
        {
            isTradingActive = false;
            OnTradingEnded?.Invoke();
            Debug.Log("Trading ended");
        }
        
        /// <summary>
        /// Buy item from merchant
        /// </summary>
        public bool BuyItem(ItemData itemData, int quantity = 1)
        {
            if (itemData == null || quantity <= 0)
            {
                return false;
            }
            
            MerchantItem merchantItem = merchantInventory.Find(i => i.itemData == itemData);
            
            if (merchantItem == null)
            {
                Debug.Log($"{merchantName} doesn't sell {itemData.itemName}");
                return false;
            }
            
            if (!merchantItem.IsInStock())
            {
                Debug.Log($"{itemData.itemName} is out of stock");
                return false;
            }
            
            if (!merchantItem.isUnlocked)
            {
                Debug.Log($"{itemData.itemName} is not yet available");
                return false;
            }
            
            // Calculate cost
            int unitPrice = Mathf.RoundToInt(merchantItem.buyPrice * buyPriceMultiplier);
            int totalCost = unitPrice * quantity;
            
            // Check if player has enough currency
            if (InventoryManager.Instance.GetCurrency() < totalCost)
            {
                Debug.Log($"Not enough gold (need {totalCost}, have {InventoryManager.Instance.GetCurrency()})");
                return false;
            }
            
            // Check inventory space
            if (InventoryManager.Instance.IsInventoryFull() && !itemData.isStackable)
            {
                Debug.Log("Inventory is full");
                return false;
            }
            
            // Process purchase
            InventoryManager.Instance.RemoveCurrency(totalCost);
            
            bool success = InventoryManager.Instance.AddItem(itemData, quantity);
            
            if (success)
            {
                merchantItem.Purchase();
                OnItemPurchased?.Invoke(itemData, quantity, totalCost);
                Debug.Log($"Bought {quantity}x {itemData.itemName} for {totalCost} gold");
                return true;
            }
            else
            {
                // Refund if failed to add to inventory
                InventoryManager.Instance.AddCurrency(totalCost);
                Debug.LogError("Failed to add purchased item to inventory");
                return false;
            }
        }
        
        /// <summary>
        /// Sell item to merchant
        /// </summary>
        public bool SellItem(ItemData itemData, int quantity = 1)
        {
            if (!canSellToMerchant)
            {
                Debug.Log($"{merchantName} doesn't buy items");
                return false;
            }
            
            if (itemData == null || quantity <= 0)
            {
                return false;
            }
            
            if (!itemData.isTradeable)
            {
                Debug.Log($"{itemData.itemName} cannot be sold");
                return false;
            }
            
            // Check if player has the item
            if (!InventoryManager.Instance.HasItem(itemData, quantity))
            {
                Debug.Log($"Don't have {quantity}x {itemData.itemName}");
                return false;
            }
            
            // Calculate value
            int unitValue = Mathf.RoundToInt(itemData.sellPrice * sellPriceMultiplier);
            int totalValue = unitValue * quantity;
            
            // Remove from inventory
            bool removed = InventoryManager.Instance.RemoveItem(itemData, quantity);
            
            if (removed)
            {
                InventoryManager.Instance.AddCurrency(totalValue);
                OnItemSold?.Invoke(itemData, quantity, totalValue);
                Debug.Log($"Sold {quantity}x {itemData.itemName} for {totalValue} gold");
                return true;
            }
            
            return false;
        }
        
        /// <summary>
        /// Get merchant inventory
        /// </summary>
        public List<MerchantItem> GetMerchantInventory()
        {
            return new List<MerchantItem>(merchantInventory);
        }
        
        /// <summary>
        /// Get available items (in stock and unlocked)
        /// </summary>
        public List<MerchantItem> GetAvailableItems()
        {
            List<MerchantItem> available = new List<MerchantItem>();
            
            foreach (var item in merchantInventory)
            {
                if (item.isUnlocked && item.IsInStock())
                {
                    available.Add(item);
                }
            }
            
            return available;
        }
        
        /// <summary>
        /// Add item to merchant inventory
        /// </summary>
        public void AddMerchantItem(ItemData itemData, int price = -1, int stock = -1)
        {
            MerchantItem item = new MerchantItem(itemData, price, stock);
            merchantInventory.Add(item);
        }
        
        /// <summary>
        /// Unlock merchant item
        /// </summary>
        public void UnlockItem(ItemData itemData)
        {
            MerchantItem item = merchantInventory.Find(i => i.itemData == itemData);
            if (item != null)
            {
                item.isUnlocked = true;
                Debug.Log($"Unlocked {itemData.itemName} at {merchantName}");
            }
        }
        
        /// <summary>
        /// Restock all items
        /// </summary>
        public void RestockAll()
        {
            foreach (var item in merchantInventory)
            {
                if (item.stock >= 0)
                {
                    item.Restock(10); // Restock with 10 items
                }
            }
            
            Debug.Log($"{merchantName} restocked inventory");
        }
        
        /// <summary>
        /// Get buy price for item
        /// </summary>
        public int GetBuyPrice(ItemData itemData)
        {
            MerchantItem item = merchantInventory.Find(i => i.itemData == itemData);
            if (item != null)
            {
                return Mathf.RoundToInt(item.buyPrice * buyPriceMultiplier);
            }
            return Mathf.RoundToInt(itemData.buyPrice * buyPriceMultiplier);
        }
        
        /// <summary>
        /// Get sell price for item
        /// </summary>
        public int GetSellPrice(ItemData itemData)
        {
            return Mathf.RoundToInt(itemData.sellPrice * sellPriceMultiplier);
        }
        
        /// <summary>
        /// Check if trading is active
        /// </summary>
        public bool IsTradingActive()
        {
            return isTradingActive;
        }
    }
}
'''
    
    def generate_all_crafting_trading_systems(self) -> dict:
        """Generate all crafting and trading systems"""
        return {
            "CraftingSystem.cs": self.generate_crafting_system(),
            "TradingSystem.cs": self.generate_trading_system(),
        }
