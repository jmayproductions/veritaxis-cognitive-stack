"""
Unity Inventory System Intelligence - Inventory UI & Equipment Generator
Module #176

Generates inventory UI and equipment systems.
"""


class InventoryUIEquipmentGenerator:
    """Generator for inventory UI and equipment systems"""
    
    def generate_inventory_ui(self) -> str:
        """Generate InventoryUI controller"""
        return '''using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections.Generic;

namespace Game.InventorySystem
{
    /// <summary>
    /// Inventory UI controller
    /// </summary>
    public class InventoryUI : MonoBehaviour
    {
        [Header("UI References")]
        [SerializeField] private GameObject inventoryPanel;
        [SerializeField] private Transform itemsContainer;
        [SerializeField] private GameObject itemSlotPrefab;
        
        [Header("Details Panel")]
        [SerializeField] private GameObject detailsPanel;
        [SerializeField] private TextMeshProUGUI itemNameText;
        [SerializeField] private TextMeshProUGUI itemDescriptionText;
        [SerializeField] private Image itemIconImage;
        [SerializeField] private TextMeshProUGUI itemStatsText;
        [SerializeField] private Button useButton;
        [SerializeField] private Button dropButton;
        [SerializeField] private Button sellButton;
        
        [Header("Currency")]
        [SerializeField] private TextMeshProUGUI currencyText;
        
        [Header("Sorting")]
        [SerializeField] private TMP_Dropdown sortDropdown;
        
        [Header("Settings")]
        [SerializeField] private KeyCode toggleKey = KeyCode.I;
        [SerializeField] private bool startHidden = true;
        
        private List<GameObject> itemSlots = new List<GameObject>();
        private InventoryItem selectedItem;
        
        private void Start()
        {
            // Subscribe to inventory events
            InventoryManager.Instance.OnInventoryChanged += RefreshInventory;
            InventoryManager.Instance.OnCurrencyChanged += UpdateCurrency;
            
            // Setup sort dropdown
            if (sortDropdown != null)
            {
                sortDropdown.onValueChanged.AddListener(OnSortChanged);
            }
            
            // Setup buttons
            if (useButton != null)
            {
                useButton.onClick.AddListener(OnUseButtonClicked);
            }
            
            if (dropButton != null)
            {
                dropButton.onClick.AddListener(OnDropButtonClicked);
            }
            
            if (sellButton != null)
            {
                sellButton.onClick.AddListener(OnSellButtonClicked);
            }
            
            // Initial state
            if (startHidden)
            {
                HideInventory();
            }
            else
            {
                RefreshInventory();
            }
            
            UpdateCurrency(InventoryManager.Instance.GetCurrency());
        }
        
        private void OnDestroy()
        {
            if (InventoryManager.Instance != null)
            {
                InventoryManager.Instance.OnInventoryChanged -= RefreshInventory;
                InventoryManager.Instance.OnCurrencyChanged -= UpdateCurrency;
            }
        }
        
        private void Update()
        {
            // Toggle inventory
            if (Input.GetKeyDown(toggleKey))
            {
                ToggleInventory();
            }
        }
        
        /// <summary>
        /// Refresh inventory display
        /// </summary>
        public void RefreshInventory()
        {
            // Clear existing slots
            ClearSlots();
            
            // Get items from inventory
            List<InventoryItem> items = InventoryManager.Instance.GetItems();
            
            // Create slot for each item
            foreach (var item in items)
            {
                CreateItemSlot(item);
            }
        }
        
        /// <summary>
        /// Clear all item slots
        /// </summary>
        private void ClearSlots()
        {
            foreach (var slot in itemSlots)
            {
                Destroy(slot);
            }
            itemSlots.Clear();
        }
        
        /// <summary>
        /// Create item slot
        /// </summary>
        private void CreateItemSlot(InventoryItem item)
        {
            GameObject slot = Instantiate(itemSlotPrefab, itemsContainer);
            itemSlots.Add(slot);
            
            // Setup icon
            Image iconImage = slot.transform.Find("Icon")?.GetComponent<Image>();
            if (iconImage != null && item.itemData.icon != null)
            {
                iconImage.sprite = item.itemData.icon;
                iconImage.color = Color.white;
            }
            
            // Setup quantity
            if (item.itemData.isStackable && item.quantity > 1)
            {
                TextMeshProUGUI quantityText = slot.transform.Find("Quantity")?.GetComponent<TextMeshProUGUI>();
                if (quantityText != null)
                {
                    quantityText.text = item.quantity.ToString();
                }
            }
            
            // Setup rarity border
            Image rarityBorder = slot.transform.Find("RarityBorder")?.GetComponent<Image>();
            if (rarityBorder != null)
            {
                rarityBorder.color = item.itemData.GetRarityColor();
            }
            
            // Setup button
            Button button = slot.GetComponent<Button>();
            if (button != null)
            {
                button.onClick.AddListener(() => OnItemSlotClicked(item));
            }
        }
        
        /// <summary>
        /// Handle item slot click
        /// </summary>
        private void OnItemSlotClicked(InventoryItem item)
        {
            selectedItem = item;
            ShowItemDetails(item);
        }
        
        /// <summary>
        /// Show item details
        /// </summary>
        private void ShowItemDetails(InventoryItem item)
        {
            if (detailsPanel != null)
            {
                detailsPanel.SetActive(true);
            }
            
            // Update name
            if (itemNameText != null)
            {
                itemNameText.text = item.itemData.GetDisplayName();
                itemNameText.color = item.itemData.GetRarityColor();
            }
            
            // Update description
            if (itemDescriptionText != null)
            {
                itemDescriptionText.text = item.itemData.description;
            }
            
            // Update icon
            if (itemIconImage != null && item.itemData.icon != null)
            {
                itemIconImage.sprite = item.itemData.icon;
            }
            
            // Update stats
            if (itemStatsText != null)
            {
                string statsString = "";
                foreach (var stat in item.itemData.stats)
                {
                    statsString += stat.GetDisplayText() + "\n";
                }
                
                // Add price info
                if (item.itemData.buyPrice > 0)
                {
                    statsString += $"\nBuy: {item.itemData.buyPrice} gold";
                }
                if (item.itemData.sellPrice > 0)
                {
                    statsString += $"\nSell: {item.itemData.sellPrice} gold";
                }
                
                // Add requirements
                if (item.itemData.requiredLevel > 1)
                {
                    statsString += $"\nRequired Level: {item.itemData.requiredLevel}";
                }
                
                itemStatsText.text = statsString;
            }
            
            // Update button states
            if (useButton != null)
            {
                useButton.gameObject.SetActive(item.itemData.isUsable);
            }
            
            if (dropButton != null)
            {
                dropButton.gameObject.SetActive(item.itemData.isDroppable);
            }
            
            if (sellButton != null)
            {
                sellButton.gameObject.SetActive(item.itemData.isTradeable && item.itemData.sellPrice > 0);
            }
        }
        
        /// <summary>
        /// Hide item details
        /// </summary>
        private void HideItemDetails()
        {
            if (detailsPanel != null)
            {
                detailsPanel.SetActive(false);
            }
            selectedItem = null;
        }
        
        /// <summary>
        /// Handle use button
        /// </summary>
        private void OnUseButtonClicked()
        {
            if (selectedItem != null)
            {
                InventoryManager.Instance.UseItem(selectedItem);
                HideItemDetails();
            }
        }
        
        /// <summary>
        /// Handle drop button
        /// </summary>
        private void OnDropButtonClicked()
        {
            if (selectedItem != null)
            {
                // TODO: Spawn item in world
                InventoryManager.Instance.RemoveItem(selectedItem.itemData, 1);
                Debug.Log($"Dropped {selectedItem.itemData.itemName}");
                HideItemDetails();
            }
        }
        
        /// <summary>
        /// Handle sell button
        /// </summary>
        private void OnSellButtonClicked()
        {
            if (selectedItem != null)
            {
                int sellValue = selectedItem.itemData.sellPrice;
                InventoryManager.Instance.RemoveCurrency(sellValue);
                InventoryManager.Instance.RemoveItem(selectedItem.itemData, 1);
                Debug.Log($"Sold {selectedItem.itemData.itemName} for {sellValue} gold");
                HideItemDetails();
            }
        }
        
        /// <summary>
        /// Handle sort dropdown
        /// </summary>
        private void OnSortChanged(int index)
        {
            string[] sortOptions = { "name", "category", "rarity", "value", "quantity" };
            if (index >= 0 && index < sortOptions.Length)
            {
                InventoryManager.Instance.SortInventory(sortOptions[index]);
            }
        }
        
        /// <summary>
        /// Update currency display
        /// </summary>
        private void UpdateCurrency(int amount)
        {
            if (currencyText != null)
            {
                currencyText.text = $"Gold: {amount}";
            }
        }
        
        /// <summary>
        /// Toggle inventory visibility
        /// </summary>
        public void ToggleInventory()
        {
            if (inventoryPanel.activeSelf)
            {
                HideInventory();
            }
            else
            {
                ShowInventory();
            }
        }
        
        /// <summary>
        /// Show inventory
        /// </summary>
        public void ShowInventory()
        {
            inventoryPanel.SetActive(true);
            RefreshInventory();
        }
        
        /// <summary>
        /// Hide inventory
        /// </summary>
        public void HideInventory()
        {
            inventoryPanel.SetActive(false);
            HideItemDetails();
        }
    }
}
'''
    
    def generate_equipment_manager(self) -> str:
        """Generate EquipmentManager for equippable items"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.InventorySystem
{
    /// <summary>
    /// Equipment slot type
    /// </summary>
    public enum EquipmentSlot
    {
        Head,
        Chest,
        Legs,
        Feet,
        Hands,
        MainHand,
        OffHand,
        Ring1,
        Ring2,
        Necklace,
        Cloak
    }
    
    /// <summary>
    /// Equippable item data
    /// </summary>
    [CreateAssetMenu(fileName = "New Equipment", menuName = "Inventory System/Equipment Data")]
    public class EquipmentData : ItemData
    {
        [Header("Equipment")]
        public EquipmentSlot equipmentSlot = EquipmentSlot.MainHand;
        public bool isTwoHanded = false;
        
        [Header("Visuals")]
        public GameObject equippedPrefab; // Visual prefab when equipped
        public RuntimeAnimatorController animatorOverride;
    }
    
    /// <summary>
    /// Manages equipped items
    /// </summary>
    public class EquipmentManager : MonoBehaviour
    {
        public static EquipmentManager Instance { get; private set; }
        
        [Header("Equipment Slots")]
        [SerializeField] private Transform headSlot;
        [SerializeField] private Transform chestSlot;
        [SerializeField] private Transform legsSlot;
        [SerializeField] private Transform feetSlot;
        [SerializeField] private Transform handsSlot;
        [SerializeField] private Transform mainHandSlot;
        [SerializeField] private Transform offHandSlot;
        [SerializeField] private Transform ring1Slot;
        [SerializeField] private Transform ring2Slot;
        [SerializeField] private Transform necklaceSlot;
        [SerializeField] private Transform cloakSlot;
        
        // Equipped items
        private Dictionary<EquipmentSlot, InventoryItem> equippedItems = new Dictionary<EquipmentSlot, InventoryItem>();
        private Dictionary<EquipmentSlot, GameObject> equippedVisuals = new Dictionary<EquipmentSlot, GameObject>();
        
        // Events
        public event Action<EquipmentSlot, InventoryItem> OnItemEquipped;
        public event Action<EquipmentSlot, InventoryItem> OnItemUnequipped;
        public event Action OnEquipmentChanged;
        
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
        /// Equip an item
        /// </summary>
        public bool EquipItem(InventoryItem item)
        {
            if (item == null || item.itemData.category != ItemCategory.Weapon && item.itemData.category != ItemCategory.Armor)
            {
                return false;
            }
            
            EquipmentData equipData = item.itemData as EquipmentData;
            if (equipData == null)
            {
                Debug.LogWarning($"Item {item.itemData.itemName} is not equippable");
                return false;
            }
            
            EquipmentSlot slot = equipData.equipmentSlot;
            
            // Unequip current item in slot
            if (IsSlotOccupied(slot))
            {
                UnequipItem(slot);
            }
            
            // Handle two-handed weapons
            if (equipData.isTwoHanded && slot == EquipmentSlot.MainHand)
            {
                if (IsSlotOccupied(EquipmentSlot.OffHand))
                {
                    UnequipItem(EquipmentSlot.OffHand);
                }
            }
            
            // Equip new item
            equippedItems[slot] = item;
            
            // Spawn visual
            Transform slotTransform = GetSlotTransform(slot);
            if (slotTransform != null && equipData.equippedPrefab != null)
            {
                GameObject visual = Instantiate(equipData.equippedPrefab, slotTransform);
                visual.transform.localPosition = Vector3.zero;
                visual.transform.localRotation = Quaternion.identity;
                equippedVisuals[slot] = visual;
            }
            
            // Apply stats
            ApplyItemStats(item, true);
            
            OnItemEquipped?.Invoke(slot, item);
            OnEquipmentChanged?.Invoke();
            
            Debug.Log($"Equipped {item.itemData.itemName} in {slot} slot");
            return true;
        }
        
        /// <summary>
        /// Unequip item from slot
        /// </summary>
        public bool UnequipItem(EquipmentSlot slot)
        {
            if (!IsSlotOccupied(slot))
            {
                return false;
            }
            
            InventoryItem item = equippedItems[slot];
            
            // Remove visual
            if (equippedVisuals.ContainsKey(slot))
            {
                Destroy(equippedVisuals[slot]);
                equippedVisuals.Remove(slot);
            }
            
            // Remove stats
            ApplyItemStats(item, false);
            
            // Return to inventory
            InventoryManager.Instance.AddItem(item.itemData, 1);
            
            equippedItems.Remove(slot);
            
            OnItemUnequipped?.Invoke(slot, item);
            OnEquipmentChanged?.Invoke();
            
            Debug.Log($"Unequipped {item.itemData.itemName} from {slot} slot");
            return true;
        }
        
        /// <summary>
        /// Check if slot is occupied
        /// </summary>
        public bool IsSlotOccupied(EquipmentSlot slot)
        {
            return equippedItems.ContainsKey(slot);
        }
        
        /// <summary>
        /// Get equipped item in slot
        /// </summary>
        public InventoryItem GetEquippedItem(EquipmentSlot slot)
        {
            return equippedItems.ContainsKey(slot) ? equippedItems[slot] : null;
        }
        
        /// <summary>
        /// Get all equipped items
        /// </summary>
        public Dictionary<EquipmentSlot, InventoryItem> GetAllEquippedItems()
        {
            return new Dictionary<EquipmentSlot, InventoryItem>(equippedItems);
        }
        
        /// <summary>
        /// Get total stats from all equipment
        /// </summary>
        public Dictionary<string, float> GetTotalStats()
        {
            Dictionary<string, float> totalStats = new Dictionary<string, float>();
            
            foreach (var kvp in equippedItems)
            {
                foreach (var stat in kvp.Value.itemData.stats)
                {
                    if (!totalStats.ContainsKey(stat.statName))
                    {
                        totalStats[stat.statName] = 0f;
                    }
                    
                    totalStats[stat.statName] += stat.value;
                }
            }
            
            return totalStats;
        }
        
        /// <summary>
        /// Apply or remove item stats
        /// </summary>
        private void ApplyItemStats(InventoryItem item, bool apply)
        {
            // TODO: Integration with player stats system
            float multiplier = apply ? 1f : -1f;
            
            foreach (var stat in item.itemData.stats)
            {
                float value = stat.value * multiplier;
                Debug.Log($"{(apply ? "Adding" : "Removing")} stat: {stat.statName} {value}");
                
                // Example integration:
                // PlayerStats.Instance.ModifyStat(stat.statName, value);
            }
        }
        
        /// <summary>
        /// Get slot transform
        /// </summary>
        private Transform GetSlotTransform(EquipmentSlot slot)
        {
            return slot switch
            {
                EquipmentSlot.Head => headSlot,
                EquipmentSlot.Chest => chestSlot,
                EquipmentSlot.Legs => legsSlot,
                EquipmentSlot.Feet => feetSlot,
                EquipmentSlot.Hands => handsSlot,
                EquipmentSlot.MainHand => mainHandSlot,
                EquipmentSlot.OffHand => offHandSlot,
                EquipmentSlot.Ring1 => ring1Slot,
                EquipmentSlot.Ring2 => ring2Slot,
                EquipmentSlot.Necklace => necklaceSlot,
                EquipmentSlot.Cloak => cloakSlot,
                _ => null
            };
        }
        
        /// <summary>
        /// Unequip all items
        /// </summary>
        public void UnequipAll()
        {
            List<EquipmentSlot> slots = new List<EquipmentSlot>(equippedItems.Keys);
            foreach (var slot in slots)
            {
                UnequipItem(slot);
            }
        }
        
        /// <summary>
        /// Get equipment power level
        /// </summary>
        public float GetEquipmentPowerLevel()
        {
            float powerLevel = 0f;
            
            foreach (var kvp in equippedItems)
            {
                // Calculate based on rarity and stats
                float itemPower = kvp.Value.itemData.buyPrice * 0.1f;
                itemPower += (int)kvp.Value.itemData.rarity * 10f;
                powerLevel += itemPower;
            }
            
            return powerLevel;
        }
    }
}
'''
    
    def generate_item_pickup(self) -> str:
        """Generate ItemPickup for world items"""
        return '''using UnityEngine;

namespace Game.InventorySystem
{
    /// <summary>
    /// Pickup-able item in the world
    /// </summary>
    public class ItemPickup : MonoBehaviour
    {
        [Header("Item")]
        [SerializeField] private ItemData itemData;
        [SerializeField] private int quantity = 1;
        
        [Header("Interaction")]
        [SerializeField] private float pickupRange = 2f;
        [SerializeField] private KeyCode pickupKey = KeyCode.E;
        [SerializeField] private LayerMask playerLayer;
        
        [Header("UI")]
        [SerializeField] private GameObject pickupPrompt;
        [SerializeField] private Transform promptPosition;
        
        [Header("Effects")]
        [SerializeField] private AudioClip pickupSound;
        [SerializeField] private GameObject pickupEffect;
        
        private Transform playerTransform;
        private bool playerInRange = false;
        
        private void Start()
        {
            // Find player
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player != null)
            {
                playerTransform = player.transform;
            }
            
            // Hide prompt
            if (pickupPrompt != null)
            {
                pickupPrompt.SetActive(false);
            }
        }
        
        private void Update()
        {
            // Check distance to player
            CheckPlayerDistance();
            
            // Handle pickup input
            if (playerInRange && Input.GetKeyDown(pickupKey))
            {
                Pickup();
            }
        }
        
        /// <summary>
        /// Check distance to player
        /// </summary>
        private void CheckPlayerDistance()
        {
            if (playerTransform == null) return;
            
            float distance = Vector3.Distance(transform.position, playerTransform.position);
            bool inRange = distance <= pickupRange;
            
            if (inRange != playerInRange)
            {
                playerInRange = inRange;
                UpdatePickupPrompt();
            }
        }
        
        /// <summary>
        /// Update pickup prompt visibility
        /// </summary>
        private void UpdatePickupPrompt()
        {
            if (pickupPrompt != null)
            {
                pickupPrompt.SetActive(playerInRange);
                
                // Position prompt above item
                if (promptPosition != null)
                {
                    pickupPrompt.transform.position = promptPosition.position;
                }
            }
        }
        
        /// <summary>
        /// Pickup item
        /// </summary>
        public void Pickup()
        {
            if (itemData == null)
            {
                Debug.LogError("ItemPickup has no ItemData assigned!");
                return;
            }
            
            // Try to add to inventory
            bool success = InventoryManager.Instance.AddItem(itemData, quantity);
            
            if (success)
            {
                // Play sound
                if (pickupSound != null)
                {
                    AudioSource.PlayClipAtPoint(pickupSound, transform.position);
                }
                
                // Spawn effect
                if (pickupEffect != null)
                {
                    Instantiate(pickupEffect, transform.position, Quaternion.identity);
                }
                
                Debug.Log($"Picked up {quantity}x {itemData.itemName}");
                
                // Destroy pickup
                Destroy(gameObject);
            }
            else
            {
                Debug.Log("Inventory is full!");
            }
        }
        
        /// <summary>
        /// Set item data
        /// </summary>
        public void SetItemData(ItemData data, int qty = 1)
        {
            itemData = data;
            quantity = qty;
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw pickup range
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, pickupRange);
        }
    }
}
'''
    
    def generate_all_inventory_ui_equipment_systems(self) -> dict:
        """Generate all inventory UI and equipment systems"""
        return {
            "InventoryUI.cs": self.generate_inventory_ui(),
            "EquipmentManager.cs": self.generate_equipment_manager(),
            "ItemPickup.cs": self.generate_item_pickup(),
        }
