"""
Unity Inventory System Intelligence - Loot & Container Generator
Module #176

Generates loot table and container systems.
"""


class LootContainerGenerator:
    """Generator for loot and container systems"""
    
    def generate_loot_table(self) -> str:
        """Generate LootTable system"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

namespace Game.InventorySystem
{
    /// <summary>
    /// Loot drop entry
    /// </summary>
    [Serializable]
    public class LootDrop
    {
        public ItemData itemData;
        
        [Range(0f, 100f)]
        public float dropChance = 50f; // Percentage
        
        public int minQuantity = 1;
        public int maxQuantity = 1;
        
        public int weight = 1; // For weighted random selection
        
        /// <summary>
        /// Roll for drop
        /// </summary>
        public bool ShouldDrop()
        {
            return UnityEngine.Random.Range(0f, 100f) <= dropChance;
        }
        
        /// <summary>
        /// Get random quantity
        /// </summary>
        public int GetRandomQuantity()
        {
            return UnityEngine.Random.Range(minQuantity, maxQuantity + 1);
        }
    }
    
    /// <summary>
    /// Loot table ScriptableObject
    /// </summary>
    [CreateAssetMenu(fileName = "New Loot Table", menuName = "Inventory System/Loot Table")]
    public class LootTable : ScriptableObject
    {
        [Header("Loot Table Info")]
        public string lootTableId;
        public string tableName;
        
        [Header("Drops")]
        public List<LootDrop> possibleDrops = new List<LootDrop>();
        
        [Header("Currency")]
        public int minCurrency = 0;
        public int maxCurrency = 0;
        
        [Header("Settings")]
        public int guaranteedDrops = 0; // Minimum number of items to drop
        public int maxDrops = 5; // Maximum number of items to drop
        public bool allowDuplicates = true;
        
        /// <summary>
        /// Generate loot
        /// </summary>
        public List<InventoryItem> GenerateLoot()
        {
            List<InventoryItem> loot = new List<InventoryItem>();
            List<LootDrop> availableDrops = new List<LootDrop>(possibleDrops);
            
            int dropCount = 0;
            
            // Guaranteed drops
            for (int i = 0; i < guaranteedDrops && availableDrops.Count > 0; i++)
            {
                LootDrop drop = GetWeightedRandomDrop(availableDrops);
                if (drop != null)
                {
                    int quantity = drop.GetRandomQuantity();
                    loot.Add(new InventoryItem(drop.itemData, quantity));
                    dropCount++;
                    
                    if (!allowDuplicates)
                    {
                        availableDrops.Remove(drop);
                    }
                }
            }
            
            // Random drops
            while (dropCount < maxDrops && availableDrops.Count > 0)
            {
                LootDrop drop = GetWeightedRandomDrop(availableDrops);
                
                if (drop != null && drop.ShouldDrop())
                {
                    int quantity = drop.GetRandomQuantity();
                    loot.Add(new InventoryItem(drop.itemData, quantity));
                    dropCount++;
                    
                    if (!allowDuplicates)
                    {
                        availableDrops.Remove(drop);
                    }
                }
                else
                {
                    break; // Stop rolling
                }
            }
            
            return loot;
        }
        
        /// <summary>
        /// Get weighted random drop
        /// </summary>
        private LootDrop GetWeightedRandomDrop(List<LootDrop> drops)
        {
            if (drops.Count == 0) return null;
            
            int totalWeight = drops.Sum(d => d.weight);
            int randomValue = UnityEngine.Random.Range(0, totalWeight);
            
            int currentWeight = 0;
            foreach (var drop in drops)
            {
                currentWeight += drop.weight;
                if (randomValue < currentWeight)
                {
                    return drop;
                }
            }
            
            return drops[drops.Count - 1];
        }
        
        /// <summary>
        /// Generate currency
        /// </summary>
        public int GenerateCurrency()
        {
            if (minCurrency >= maxCurrency)
            {
                return minCurrency;
            }
            
            return UnityEngine.Random.Range(minCurrency, maxCurrency + 1);
        }
    }
    
    /// <summary>
    /// Loot dropper component
    /// </summary>
    public class LootDropper : MonoBehaviour
    {
        [Header("Loot Table")]
        [SerializeField] private LootTable lootTable;
        
        [Header("Drop Settings")]
        [SerializeField] private bool dropOnDestroy = true;
        [SerializeField] private Transform dropPosition;
        [SerializeField] private float dropRadius = 1f;
        [SerializeField] private GameObject lootDropPrefab;
        
        [Header("Effects")]
        [SerializeField] private AudioClip dropSound;
        [SerializeField] private GameObject dropEffect;
        
        private void OnDestroy()
        {
            if (dropOnDestroy && lootTable != null)
            {
                DropLoot();
            }
        }
        
        /// <summary>
        /// Drop loot
        /// </summary>
        public void DropLoot()
        {
            if (lootTable == null)
            {
                return;
            }
            
            // Generate loot
            List<InventoryItem> loot = lootTable.GenerateLoot();
            
            // Drop position
            Vector3 basePosition = dropPosition != null ? dropPosition.position : transform.position;
            
            // Spawn loot items
            foreach (var item in loot)
            {
                SpawnLootItem(item, basePosition);
            }
            
            // Drop currency
            int currency = lootTable.GenerateCurrency();
            if (currency > 0)
            {
                // TODO: Spawn currency pickup
                Debug.Log($"Dropped {currency} gold");
            }
            
            // Play effects
            if (dropSound != null)
            {
                AudioSource.PlayClipAtPoint(dropSound, basePosition);
            }
            
            if (dropEffect != null)
            {
                Instantiate(dropEffect, basePosition, Quaternion.identity);
            }
            
            Debug.Log($"Dropped {loot.Count} items");
        }
        
        /// <summary>
        /// Spawn loot item in world
        /// </summary>
        private void SpawnLootItem(InventoryItem item, Vector3 basePosition)
        {
            // Random position within radius
            Vector2 randomCircle = UnityEngine.Random.insideUnitCircle * dropRadius;
            Vector3 spawnPosition = basePosition + new Vector3(randomCircle.x, 0, randomCircle.y);
            
            // Use item's prefab or generic loot prefab
            GameObject prefab = item.itemData.prefab != null ? item.itemData.prefab : lootDropPrefab;
            
            if (prefab != null)
            {
                GameObject lootObject = Instantiate(prefab, spawnPosition, Quaternion.identity);
                
                // Setup ItemPickup component
                ItemPickup pickup = lootObject.GetComponent<ItemPickup>();
                if (pickup == null)
                {
                    pickup = lootObject.AddComponent<ItemPickup>();
                }
                
                pickup.SetItemData(item.itemData, item.quantity);
            }
        }
        
        /// <summary>
        /// Set loot table
        /// </summary>
        public void SetLootTable(LootTable table)
        {
            lootTable = table;
        }
    }
}
'''
    
    def generate_container_system(self) -> str:
        """Generate ContainerSystem"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.InventorySystem
{
    /// <summary>
    /// Item container (chest, crate, etc.)
    /// </summary>
    public class ItemContainer : MonoBehaviour
    {
        [Header("Container Info")]
        [SerializeField] private string containerName = "Container";
        [SerializeField] private int containerSize = 20;
        
        [Header("Starting Items")]
        [SerializeField] private List<ItemData> startingItems = new List<ItemData>();
        
        [Header("Interaction")]
        [SerializeField] private float interactionRange = 2f;
        [SerializeField] private KeyCode interactKey = KeyCode.E;
        [SerializeField] private LayerMask playerLayer;
        
        [Header("Lock Settings")]
        [SerializeField] private bool isLocked = false;
        [SerializeField] private string requiredKeyId;
        [SerializeField] private int requiredLockpickLevel = 0;
        
        [Header("UI")]
        [SerializeField] private GameObject interactionPrompt;
        [SerializeField] private Transform promptPosition;
        
        [Header("Effects")]
        [SerializeField] private AudioClip openSound;
        [SerializeField] private AudioClip closeSound;
        [SerializeField] private Animator containerAnimator;
        [SerializeField] private string openTrigger = "Open";
        [SerializeField] private string closeTrigger = "Close";
        
        // Container storage
        private List<InventoryItem> containerItems = new List<InventoryItem>();
        private Transform playerTransform;
        private bool playerInRange = false;
        private bool isOpen = false;
        
        // Events
        public event Action<ItemContainer> OnContainerOpened;
        public event Action<ItemContainer> OnContainerClosed;
        public event Action<ItemData, int> OnItemAdded;
        public event Action<ItemData, int> OnItemRemoved;
        
        private void Start()
        {
            // Find player
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player != null)
            {
                playerTransform = player.transform;
            }
            
            // Add starting items
            foreach (var itemData in startingItems)
            {
                AddItem(new InventoryItem(itemData, 1));
            }
            
            // Hide prompt
            if (interactionPrompt != null)
            {
                interactionPrompt.SetActive(false);
            }
        }
        
        private void Update()
        {
            // Check distance to player
            CheckPlayerDistance();
            
            // Handle interaction input
            if (playerInRange && !isOpen && Input.GetKeyDown(interactKey))
            {
                Open();
            }
        }
        
        /// <summary>
        /// Check distance to player
        /// </summary>
        private void CheckPlayerDistance()
        {
            if (playerTransform == null) return;
            
            float distance = Vector3.Distance(transform.position, playerTransform.position);
            bool inRange = distance <= interactionRange;
            
            if (inRange != playerInRange)
            {
                playerInRange = inRange;
                UpdateInteractionPrompt();
            }
        }
        
        /// <summary>
        /// Update interaction prompt
        /// </summary>
        private void UpdateInteractionPrompt()
        {
            if (interactionPrompt != null)
            {
                bool showPrompt = playerInRange && !isOpen;
                interactionPrompt.SetActive(showPrompt);
                
                if (showPrompt && promptPosition != null)
                {
                    interactionPrompt.transform.position = promptPosition.position;
                }
            }
        }
        
        /// <summary>
        /// Open container
        /// </summary>
        public bool Open()
        {
            if (isOpen)
            {
                return false;
            }
            
            // Check lock
            if (isLocked)
            {
                if (!string.IsNullOrEmpty(requiredKeyId))
                {
                    if (!InventoryManager.Instance.HasItem(requiredKeyId))
                    {
                        Debug.Log("Container is locked. Need key: " + requiredKeyId);
                        return false;
                    }
                }
                else if (requiredLockpickLevel > 0)
                {
                    // TODO: Implement lockpicking minigame
                    Debug.Log($"Container requires lockpicking level {requiredLockpickLevel}");
                    return false;
                }
            }
            
            isOpen = true;
            
            // Play animation
            if (containerAnimator != null)
            {
                containerAnimator.SetTrigger(openTrigger);
            }
            
            // Play sound
            if (openSound != null)
            {
                AudioSource.PlayClipAtPoint(openSound, transform.position);
            }
            
            OnContainerOpened?.Invoke(this);
            Debug.Log($"Opened {containerName}");
            
            return true;
        }
        
        /// <summary>
        /// Close container
        /// </summary>
        public void Close()
        {
            if (!isOpen)
            {
                return;
            }
            
            isOpen = false;
            
            // Play animation
            if (containerAnimator != null)
            {
                containerAnimator.SetTrigger(closeTrigger);
            }
            
            // Play sound
            if (closeSound != null)
            {
                AudioSource.PlayClipAtPoint(closeSound, transform.position);
            }
            
            OnContainerClosed?.Invoke(this);
            Debug.Log($"Closed {containerName}");
        }
        
        /// <summary>
        /// Add item to container
        /// </summary>
        public bool AddItem(InventoryItem item)
        {
            if (item == null)
            {
                return false;
            }
            
            // Check space
            if (containerItems.Count >= containerSize)
            {
                Debug.Log("Container is full");
                return false;
            }
            
            // Check if stackable
            if (item.itemData.isStackable)
            {
                InventoryItem existingItem = containerItems.Find(i => i.itemData == item.itemData);
                if (existingItem != null)
                {
                    existingItem.quantity += item.quantity;
                    OnItemAdded?.Invoke(item.itemData, item.quantity);
                    return true;
                }
            }
            
            containerItems.Add(item);
            OnItemAdded?.Invoke(item.itemData, item.quantity);
            
            return true;
        }
        
        /// <summary>
        /// Remove item from container
        /// </summary>
        public bool RemoveItem(InventoryItem item)
        {
            if (item == null || !containerItems.Contains(item))
            {
                return false;
            }
            
            containerItems.Remove(item);
            OnItemRemoved?.Invoke(item.itemData, item.quantity);
            
            return true;
        }
        
        /// <summary>
        /// Transfer item to player inventory
        /// </summary>
        public bool TransferToPlayer(InventoryItem item)
        {
            if (item == null)
            {
                return false;
            }
            
            bool added = InventoryManager.Instance.AddItem(item.itemData, item.quantity);
            
            if (added)
            {
                RemoveItem(item);
                Debug.Log($"Took {item.quantity}x {item.itemData.itemName}");
                return true;
            }
            
            return false;
        }
        
        /// <summary>
        /// Transfer item from player inventory
        /// </summary>
        public bool TransferFromPlayer(ItemData itemData, int quantity)
        {
            if (itemData == null || quantity <= 0)
            {
                return false;
            }
            
            if (!InventoryManager.Instance.HasItem(itemData, quantity))
            {
                return false;
            }
            
            bool removed = InventoryManager.Instance.RemoveItem(itemData, quantity);
            
            if (removed)
            {
                AddItem(new InventoryItem(itemData, quantity));
                Debug.Log($"Stored {quantity}x {itemData.itemName}");
                return true;
            }
            
            return false;
        }
        
        /// <summary>
        /// Get container items
        /// </summary>
        public List<InventoryItem> GetItems()
        {
            return new List<InventoryItem>(containerItems);
        }
        
        /// <summary>
        /// Get container size
        /// </summary>
        public int GetContainerSize()
        {
            return containerSize;
        }
        
        /// <summary>
        /// Get available space
        /// </summary>
        public int GetAvailableSpace()
        {
            return containerSize - containerItems.Count;
        }
        
        /// <summary>
        /// Check if container is full
        /// </summary>
        public bool IsFull()
        {
            return containerItems.Count >= containerSize;
        }
        
        /// <summary>
        /// Check if container is empty
        /// </summary>
        public bool IsEmpty()
        {
            return containerItems.Count == 0;
        }
        
        /// <summary>
        /// Unlock container
        /// </summary>
        public void Unlock()
        {
            isLocked = false;
            Debug.Log($"Unlocked {containerName}");
        }
        
        /// <summary>
        /// Lock container
        /// </summary>
        public void Lock()
        {
            isLocked = true;
            Debug.Log($"Locked {containerName}");
        }
        
        /// <summary>
        /// Check if container is locked
        /// </summary>
        public bool IsLocked()
        {
            return isLocked;
        }
        
        /// <summary>
        /// Check if container is open
        /// </summary>
        public bool IsOpen()
        {
            return isOpen;
        }
        
        /// <summary>
        /// Get container name
        /// </summary>
        public string GetContainerName()
        {
            return containerName;
        }
        
        private void OnDrawGizmosSelected()
        {
            // Draw interaction range
            Gizmos.color = Color.cyan;
            Gizmos.DrawWireSphere(transform.position, interactionRange);
        }
    }
}
'''
    
    def generate_all_loot_container_systems(self) -> dict:
        """Generate all loot and container systems"""
        return {
            "LootTable.cs": self.generate_loot_table(),
            "ItemContainer.cs": self.generate_container_system(),
        }
