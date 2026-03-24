"""
Unity UI Intelligence - Inventory & Tooltip Systems
Module #170

Generates Unity C# code for inventory UI and tooltips:
- Inventory system
- Item slots
- Drag & drop
- Tooltip system
"""


class InventorySystemsGenerator:
    """Generate Unity C# code for inventory and tooltip systems"""
    
    def __init__(self):
        self.namespace = "Game.UI"
    
    def generate_inventory_ui(self) -> str:
        """
        Generate InventoryUI
        
        Features:
        - Grid layout
        - Item slots
        - Stack display
        - Sort/filter
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

namespace Game.UI
{
    /// <summary>
    /// Inventory UI system
    /// </summary>
    public class InventoryUI : MonoBehaviour
    {
        [System.Serializable]
        public class ItemData
        {
            public string itemId;
            public string itemName;
            public Sprite icon;
            public int stackSize;
            public string description;
            public int value;
        }
        
        [Header("UI Elements")]
        [SerializeField] private GameObject inventoryPanel;
        [SerializeField] private Transform slotsContainer;
        [SerializeField] private GameObject slotPrefab;
        
        [Header("Settings")]
        [SerializeField] private int inventorySize = 20;
        [SerializeField] private int columns = 5;
        
        [Header("Buttons")]
        [SerializeField] private Button sortButton;
        [SerializeField] private Button closeButton;
        
        private List<ItemSlot> slots = new List<ItemSlot>();
        private Dictionary<string, ItemData> itemDatabase = new Dictionary<string, ItemData>();
        
        private void Start()
        {
            CreateInventorySlots();
            
            if (sortButton != null)
            {
                sortButton.onClick.AddListener(SortInventory);
            }
            
            if (closeButton != null)
            {
                closeButton.onClick.AddListener(CloseInventory);
            }
            
            CloseInventory();
        }
        
        private void CreateInventorySlots()
        {
            for (int i = 0; i < inventorySize; i++)
            {
                GameObject slotObj = Instantiate(slotPrefab, slotsContainer);
                ItemSlot slot = slotObj.GetComponent<ItemSlot>();
                
                if (slot != null)
                {
                    slot.Initialize(i);
                    slots.Add(slot);
                }
            }
        }
        
        /// <summary>
        /// Add item to inventory
        /// </summary>
        public bool AddItem(string itemId, int amount = 1)
        {
            if (!itemDatabase.ContainsKey(itemId))
            {
                Debug.LogWarning($"Item {itemId} not in database");
                return false;
            }
            
            ItemData itemData = itemDatabase[itemId];
            
            // Try to stack with existing
            foreach (var slot in slots)
            {
                if (slot.ItemId == itemId && slot.CanAddToStack(amount, itemData.stackSize))
                {
                    slot.AddToStack(amount);
                    return true;
                }
            }
            
            // Find empty slot
            foreach (var slot in slots)
            {
                if (slot.IsEmpty())
                {
                    slot.SetItem(itemData, amount);
                    return true;
                }
            }
            
            Debug.LogWarning("Inventory full");
            return false;
        }
        
        /// <summary>
        /// Remove item from inventory
        /// </summary>
        public bool RemoveItem(string itemId, int amount = 1)
        {
            int remaining = amount;
            
            for (int i = slots.Count - 1; i >= 0; i--)
            {
                if (slots[i].ItemId == itemId)
                {
                    int removed = slots[i].RemoveFromStack(remaining);
                    remaining -= removed;
                    
                    if (slots[i].IsEmpty())
                    {
                        slots[i].ClearSlot();
                    }
                    
                    if (remaining <= 0)
                    {
                        return true;
                    }
                }
            }
            
            return remaining == 0;
        }
        
        /// <summary>
        /// Get item count
        /// </summary>
        public int GetItemCount(string itemId)
        {
            int count = 0;
            foreach (var slot in slots)
            {
                if (slot.ItemId == itemId)
                {
                    count += slot.GetAmount();
                }
            }
            return count;
        }
        
        /// <summary>
        /// Has item
        /// </summary>
        public bool HasItem(string itemId, int amount = 1)
        {
            return GetItemCount(itemId) >= amount;
        }
        
        /// <summary>
        /// Sort inventory
        /// </summary>
        public void SortInventory()
        {
            // Collect all items
            List<(ItemData data, int amount)> items = new List<(ItemData, int)>();
            
            foreach (var slot in slots)
            {
                if (!slot.IsEmpty())
                {
                    items.Add((slot.GetItemData(), slot.GetAmount()));
                    slot.ClearSlot();
                }
            }
            
            // Sort by name
            items.Sort((a, b) => a.data.itemName.CompareTo(b.data.itemName));
            
            // Re-add items
            int slotIndex = 0;
            foreach (var item in items)
            {
                if (slotIndex < slots.Count)
                {
                    slots[slotIndex].SetItem(item.data, item.amount);
                    slotIndex++;
                }
            }
        }
        
        /// <summary>
        /// Clear inventory
        /// </summary>
        public void ClearInventory()
        {
            foreach (var slot in slots)
            {
                slot.ClearSlot();
            }
        }
        
        /// <summary>
        /// Register item in database
        /// </summary>
        public void RegisterItem(ItemData itemData)
        {
            itemDatabase[itemData.itemId] = itemData;
        }
        
        /// <summary>
        /// Open inventory
        /// </summary>
        public void OpenInventory()
        {
            inventoryPanel.SetActive(true);
        }
        
        /// <summary>
        /// Close inventory
        /// </summary>
        public void CloseInventory()
        {
            inventoryPanel.SetActive(false);
        }
        
        /// <summary>
        /// Toggle inventory
        /// </summary>
        public void ToggleInventory()
        {
            inventoryPanel.SetActive(!inventoryPanel.activeSelf);
        }
    }
}'''
    
    def generate_item_slot(self) -> str:
        """
        Generate ItemSlot
        
        Features:
        - Drag & drop support
        - Stack display
        - Visual feedback
        - Click events
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace Game.UI
{
    /// <summary>
    /// Inventory item slot with drag & drop
    /// </summary>
    public class ItemSlot : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler, 
        IPointerClickHandler, IBeginDragHandler, IDragHandler, IEndDragHandler, IDropHandler
    {
        [Header("UI Elements")]
        [SerializeField] private Image iconImage;
        [SerializeField] private Text amountText;
        [SerializeField] private Image backgroundImage;
        
        [Header("Colors")]
        [SerializeField] private Color normalColor = Color.white;
        [SerializeField] private Color highlightColor = Color.yellow;
        [SerializeField] private Color emptyColor = new Color(1, 1, 1, 0.3f);
        
        private InventoryUI.ItemData itemData;
        private int amount;
        private int slotIndex;
        private bool isEmpty = true;
        
        private Canvas canvas;
        private RectTransform draggedIcon;
        private CanvasGroup canvasGroup;
        
        private void Awake()
        {
            canvas = GetComponentInParent<Canvas>();
            canvasGroup = GetComponent<CanvasGroup>();
            if (canvasGroup == null)
            {
                canvasGroup = gameObject.AddComponent<CanvasGroup>();
            }
        }
        
        /// <summary>
        /// Initialize slot
        /// </summary>
        public void Initialize(int index)
        {
            slotIndex = index;
            ClearSlot();
        }
        
        /// <summary>
        /// Set item in slot
        /// </summary>
        public void SetItem(InventoryUI.ItemData data, int itemAmount)
        {
            itemData = data;
            amount = itemAmount;
            isEmpty = false;
            
            UpdateDisplay();
        }
        
        /// <summary>
        /// Clear slot
        /// </summary>
        public void ClearSlot()
        {
            itemData = null;
            amount = 0;
            isEmpty = true;
            
            UpdateDisplay();
        }
        
        /// <summary>
        /// Add to stack
        /// </summary>
        public void AddToStack(int addAmount)
        {
            amount += addAmount;
            UpdateDisplay();
        }
        
        /// <summary>
        /// Remove from stack
        /// </summary>
        public int RemoveFromStack(int removeAmount)
        {
            int removed = Mathf.Min(amount, removeAmount);
            amount -= removed;
            
            if (amount <= 0)
            {
                ClearSlot();
            }
            else
            {
                UpdateDisplay();
            }
            
            return removed;
        }
        
        /// <summary>
        /// Can add to stack
        /// </summary>
        public bool CanAddToStack(int addAmount, int maxStack)
        {
            return !isEmpty && (amount + addAmount) <= maxStack;
        }
        
        private void UpdateDisplay()
        {
            if (isEmpty)
            {
                iconImage.sprite = null;
                iconImage.color = emptyColor;
                amountText.text = "";
                backgroundImage.color = normalColor;
            }
            else
            {
                iconImage.sprite = itemData.icon;
                iconImage.color = Color.white;
                amountText.text = amount > 1 ? amount.ToString() : "";
                backgroundImage.color = normalColor;
            }
        }
        
        // Pointer Events
        public void OnPointerEnter(PointerEventData eventData)
        {
            if (!isEmpty)
            {
                backgroundImage.color = highlightColor;
                TooltipManager.Instance?.ShowTooltip(itemData.itemName, itemData.description);
            }
        }
        
        public void OnPointerExit(PointerEventData eventData)
        {
            backgroundImage.color = normalColor;
            TooltipManager.Instance?.HideTooltip();
        }
        
        public void OnPointerClick(PointerEventData eventData)
        {
            if (eventData.button == PointerEventData.InputButton.Right && !isEmpty)
            {
                // Right click to use/drop
                Debug.Log($"Use item: {itemData.itemName}");
            }
        }
        
        // Drag & Drop
        public void OnBeginDrag(PointerEventData eventData)
        {
            if (isEmpty)
                return;
            
            // Create dragged icon
            GameObject dragObj = new GameObject("DraggedIcon");
            dragObj.transform.SetParent(canvas.transform);
            
            draggedIcon = dragObj.AddComponent<RectTransform>();
            Image dragImage = dragObj.AddComponent<Image>();
            dragImage.sprite = itemData.icon;
            dragImage.raycastTarget = false;
            
            draggedIcon.sizeDelta = iconImage.rectTransform.sizeDelta;
            draggedIcon.position = eventData.position;
            
            canvasGroup.alpha = 0.6f;
        }
        
        public void OnDrag(PointerEventData eventData)
        {
            if (draggedIcon != null)
            {
                draggedIcon.position = eventData.position;
            }
        }
        
        public void OnEndDrag(PointerEventData eventData)
        {
            if (draggedIcon != null)
            {
                Destroy(draggedIcon.gameObject);
                draggedIcon = null;
            }
            
            canvasGroup.alpha = 1f;
        }
        
        public void OnDrop(PointerEventData eventData)
        {
            ItemSlot sourceSlot = eventData.pointerDrag?.GetComponent<ItemSlot>();
            
            if (sourceSlot != null && sourceSlot != this)
            {
                SwapItems(sourceSlot);
            }
        }
        
        private void SwapItems(ItemSlot other)
        {
            // Store this slot's data
            InventoryUI.ItemData tempData = itemData;
            int tempAmount = amount;
            bool tempEmpty = isEmpty;
            
            // Copy other slot's data
            if (other.isEmpty)
            {
                ClearSlot();
            }
            else
            {
                SetItem(other.itemData, other.amount);
            }
            
            // Set other slot's data
            if (tempEmpty)
            {
                other.ClearSlot();
            }
            else
            {
                other.SetItem(tempData, tempAmount);
            }
        }
        
        // Getters
        public bool IsEmpty() => isEmpty;
        public string ItemId => itemData?.itemId ?? "";
        public int GetAmount() => amount;
        public InventoryUI.ItemData GetItemData() => itemData;
    }
}'''
    
    def generate_tooltip_manager(self) -> str:
        """
        Generate TooltipManager
        
        Features:
        - Mouse follow
        - Auto-positioning
        - Fade animations
        - Rich text support
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;

namespace Game.UI
{
    /// <summary>
    /// Tooltip manager
    /// </summary>
    public class TooltipManager : MonoBehaviour
    {
        private static TooltipManager instance;
        public static TooltipManager Instance
        {
            get
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<TooltipManager>();
                }
                return instance;
            }
        }
        
        [Header("UI Elements")]
        [SerializeField] private GameObject tooltipPanel;
        [SerializeField] private Text headerText;
        [SerializeField] private Text contentText;
        [SerializeField] private LayoutElement layoutElement;
        
        [Header("Settings")]
        [SerializeField] private float showDelay = 0.5f;
        [SerializeField] private float fadeDuration = 0.2f;
        [SerializeField] private int characterWrapLimit = 50;
        [SerializeField] private Vector2 offset = new Vector2(10f, -10f);
        
        private CanvasGroup canvasGroup;
        private RectTransform rectTransform;
        private Coroutine showCoroutine;
        private bool isVisible = false;
        
        private void Awake()
        {
            if (instance == null)
            {
                instance = this;
            }
            else if (instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            rectTransform = tooltipPanel.GetComponent<RectTransform>();
            canvasGroup = tooltipPanel.GetComponent<CanvasGroup>();
            
            if (canvasGroup == null)
            {
                canvasGroup = tooltipPanel.AddComponent<CanvasGroup>();
            }
            
            HideTooltip();
        }
        
        private void Update()
        {
            if (isVisible)
            {
                UpdatePosition();
            }
        }
        
        /// <summary>
        /// Show tooltip
        /// </summary>
        public void ShowTooltip(string header, string content = "")
        {
            if (showCoroutine != null)
            {
                StopCoroutine(showCoroutine);
            }
            
            showCoroutine = StartCoroutine(ShowTooltipDelayed(header, content));
        }
        
        private IEnumerator ShowTooltipDelayed(string header, string content)
        {
            yield return new WaitForSeconds(showDelay);
            
            // Set text
            if (headerText != null)
            {
                headerText.text = header;
                headerText.gameObject.SetActive(!string.IsNullOrEmpty(header));
            }
            
            if (contentText != null)
            {
                contentText.text = content;
                contentText.gameObject.SetActive(!string.IsNullOrEmpty(content));
            }
            
            // Handle layout
            int headerLength = header.Length;
            int contentLength = content.Length;
            
            if (layoutElement != null)
            {
                layoutElement.enabled = (headerLength > characterWrapLimit || 
                    contentLength > characterWrapLimit);
            }
            
            tooltipPanel.SetActive(true);
            
            // Fade in
            yield return StartCoroutine(FadeIn());
            
            isVisible = true;
        }
        
        /// <summary>
        /// Hide tooltip
        /// </summary>
        public void HideTooltip()
        {
            if (showCoroutine != null)
            {
                StopCoroutine(showCoroutine);
                showCoroutine = null;
            }
            
            if (isVisible)
            {
                StartCoroutine(FadeOut());
            }
            else
            {
                tooltipPanel.SetActive(false);
            }
            
            isVisible = false;
        }
        
        private void UpdatePosition()
        {
            Vector2 mousePos = Input.mousePosition;
            
            // Apply offset
            Vector2 tooltipPos = mousePos + offset;
            
            // Keep within screen bounds
            Vector2 tooltipSize = rectTransform.sizeDelta;
            
            if (tooltipPos.x + tooltipSize.x > Screen.width)
            {
                tooltipPos.x = mousePos.x - tooltipSize.x - offset.x;
            }
            
            if (tooltipPos.y - tooltipSize.y < 0)
            {
                tooltipPos.y = mousePos.y + tooltipSize.y - offset.y;
            }
            
            rectTransform.position = tooltipPos;
        }
        
        private IEnumerator FadeIn()
        {
            float elapsed = 0f;
            
            while (elapsed < fadeDuration)
            {
                elapsed += Time.deltaTime;
                canvasGroup.alpha = Mathf.Lerp(0f, 1f, elapsed / fadeDuration);
                yield return null;
            }
            
            canvasGroup.alpha = 1f;
        }
        
        private IEnumerator FadeOut()
        {
            float elapsed = 0f;
            float startAlpha = canvasGroup.alpha;
            
            while (elapsed < fadeDuration)
            {
                elapsed += Time.deltaTime;
                canvasGroup.alpha = Mathf.Lerp(startAlpha, 0f, elapsed / fadeDuration);
                yield return null;
            }
            
            canvasGroup.alpha = 0f;
            tooltipPanel.SetActive(false);
        }
        
        /// <summary>
        /// Show tooltip immediately (no delay)
        /// </summary>
        public void ShowTooltipImmediate(string header, string content = "")
        {
            if (showCoroutine != null)
            {
                StopCoroutine(showCoroutine);
            }
            
            if (headerText != null)
            {
                headerText.text = header;
            }
            
            if (contentText != null)
            {
                contentText.text = content;
            }
            
            tooltipPanel.SetActive(true);
            canvasGroup.alpha = 1f;
            isVisible = true;
            
            UpdatePosition();
        }
    }
}'''
    
    def generate_all_inventory_systems(self) -> dict:
        """Generate all inventory and tooltip systems"""
        
        return {
            "InventoryUI.cs": self.generate_inventory_ui(),
            "ItemSlot.cs": self.generate_item_slot(),
            "TooltipManager.cs": self.generate_tooltip_manager()
        }


if __name__ == "__main__":
    generator = InventorySystemsGenerator()
    
    print("Unity UI Intelligence - Inventory & Tooltip Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. InventoryUI - Inventory system with grid")
    print("  2. ItemSlot - Drag & drop item slots")
    print("  3. TooltipManager - Mouse-following tooltips")
    print("\n" + "=" * 60)
