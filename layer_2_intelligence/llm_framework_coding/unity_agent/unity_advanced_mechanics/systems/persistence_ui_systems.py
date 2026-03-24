"""
Persistence & UI Systems Generator for Unity

Generates advanced persistence & UI systems:
- Save/load system
- Inventory system
- Dialogue system
- Quest system
- HUD framework
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class SystemType(Enum):
    """System types"""
    SAVE_LOAD = "save_load"
    INVENTORY = "inventory"
    DIALOGUE = "dialogue"
    QUEST = "quest"
    HUD = "hud"


@dataclass
class SystemScript:
    """Generated system script"""
    filename: str
    namespace: str
    class_name: str
    base_class: str
    code: str
    dependencies: List[str]


class PersistenceUIGenerator:
    """Generates Unity persistence & UI systems"""
    
    def __init__(self):
        pass
    
    def generate_save_system(self, project_name: str) -> SystemScript:
        """Generate save/load system with JSON serialization"""
        
        code = '''    [System.Serializable]
    public class SaveData
    {
        public string playerName;
        public float playTime;
        public Vector3 playerPosition;
        public Quaternion playerRotation;
        public int playerHealth;
        public int playerLevel;
        public List<string> inventory = new List<string>();
        public Dictionary<string, bool> questFlags = new Dictionary<string, bool>();
        
        public SaveData()
        {
            playerName = "Player";
            playTime = 0f;
            playerPosition = Vector3.zero;
            playerRotation = Quaternion.identity;
            playerHealth = 100;
            playerLevel = 1;
        }
    }
    
    public class SaveSystem : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private string saveFileName = "savegame";
        [SerializeField] private bool autoSave = true;
        [SerializeField] private float autoSaveInterval = 300f;  // 5 minutes
        
        private static SaveSystem instance;
        public static SaveSystem Instance => instance;
        
        private SaveData currentSave;
        private float autoSaveTimer = 0f;
        private string SavePath => Path.Combine(Application.persistentDataPath, saveFileName + ".json");
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
            DontDestroyOnLoad(gameObject);
            
            currentSave = new SaveData();
        }
        
        private void Update()
        {
            if (autoSave)
            {
                autoSaveTimer += Time.deltaTime;
                
                if (autoSaveTimer >= autoSaveInterval)
                {
                    Save();
                    autoSaveTimer = 0f;
                }
            }
        }
        
        public void Save()
        {
            try
            {
                // Gather save data
                GatherSaveData();
                
                // Serialize to JSON
                string json = JsonUtility.ToJson(currentSave, true);
                
                // Write to file
                File.WriteAllText(SavePath, json);
                
                Debug.Log($"Game saved to: {SavePath}");
            }
            catch (System.Exception e)
            {
                Debug.LogError($"Failed to save game: {e.Message}");
            }
        }
        
        public bool Load()
        {
            try
            {
                if (!File.Exists(SavePath))
                {
                    Debug.LogWarning("No save file found");
                    return false;
                }
                
                // Read from file
                string json = File.ReadAllText(SavePath);
                
                // Deserialize
                currentSave = JsonUtility.FromJson<SaveData>(json);
                
                // Apply save data
                ApplySaveData();
                
                Debug.Log("Game loaded successfully");
                return true;
            }
            catch (System.Exception e)
            {
                Debug.LogError($"Failed to load game: {e.Message}");
                return false;
            }
        }
        
        public void DeleteSave()
        {
            try
            {
                if (File.Exists(SavePath))
                {
                    File.Delete(SavePath);
                    Debug.Log("Save file deleted");
                }
            }
            catch (System.Exception e)
            {
                Debug.LogError($"Failed to delete save: {e.Message}");
            }
        }
        
        public bool SaveExists()
        {
            return File.Exists(SavePath);
        }
        
        private void GatherSaveData()
        {
            // Find player
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player != null)
            {
                currentSave.playerPosition = player.transform.position;
                currentSave.playerRotation = player.transform.rotation;
                
                // Get player components
                // (In real implementation, would query player scripts)
            }
            
            // Update play time
            currentSave.playTime += Time.time;
        }
        
        private void ApplySaveData()
        {
            // Find player
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player != null)
            {
                player.transform.position = currentSave.playerPosition;
                player.transform.rotation = currentSave.playerRotation;
                
                // Apply to player components
                // (In real implementation, would update player scripts)
            }
        }
        
        // Public API
        public SaveData GetCurrentSave() => currentSave;
        
        public void SetPlayerData(Vector3 position, Quaternion rotation, int health, int level)
        {
            currentSave.playerPosition = position;
            currentSave.playerRotation = rotation;
            currentSave.playerHealth = health;
            currentSave.playerLevel = level;
        }
        
        public void AddToInventory(string itemId)
        {
            if (!currentSave.inventory.Contains(itemId))
            {
                currentSave.inventory.Add(itemId);
            }
        }
        
        public void SetQuestFlag(string questId, bool completed)
        {
            currentSave.questFlags[questId] = completed;
        }
        
        public bool GetQuestFlag(string questId)
        {
            return currentSave.questFlags.ContainsKey(questId) && currentSave.questFlags[questId];
        }
    }'''
        
        return SystemScript(
            filename="SaveSystem.cs",
            namespace=f"{project_name}.Systems",
            class_name="SaveSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "System.Collections.Generic",
                "System.IO"
            ]
        )
    
    def generate_inventory_system(self, project_name: str) -> SystemScript:
        """Generate inventory system with items and slots"""
        
        code = '''    [System.Serializable]
    public class Item
    {
        public string id;
        public string name;
        public string description;
        public Sprite icon;
        public int maxStack = 99;
        public bool consumable = false;
        
        public Item(string id, string name)
        {
            this.id = id;
            this.name = name;
        }
    }
    
    [System.Serializable]
    public class InventorySlot
    {
        public Item item;
        public int quantity;
        
        public bool IsEmpty => item == null || quantity <= 0;
        public bool IsFull => item != null && quantity >= item.maxStack;
        
        public InventorySlot()
        {
            item = null;
            quantity = 0;
        }
    }
    
    public class InventorySystem : MonoBehaviour
    {
        [Header("Settings")]
        [SerializeField] private int inventorySize = 20;
        
        [Header("Events")]
        public UnityEvent<Item, int> onItemAdded;
        public UnityEvent<Item, int> onItemRemoved;
        public UnityEvent onInventoryChanged;
        
        private static InventorySystem instance;
        public static InventorySystem Instance => instance;
        
        private List<InventorySlot> slots;
        private Dictionary<string, Item> itemDatabase = new Dictionary<string, Item>();
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
            
            // Initialize slots
            slots = new List<InventorySlot>();
            for (int i = 0; i < inventorySize; i++)
            {
                slots.Add(new InventorySlot());
            }
            
            // Initialize item database (would load from ScriptableObjects in real impl)
            InitializeItemDatabase();
        }
        
        private void InitializeItemDatabase()
        {
            // Example items
            itemDatabase.Add("health_potion", new Item("health_potion", "Health Potion")
            {
                description = "Restores 50 HP",
                maxStack = 10,
                consumable = true
            });
            
            itemDatabase.Add("sword", new Item("sword", "Iron Sword")
            {
                description = "A basic sword",
                maxStack = 1,
                consumable = false
            });
        }
        
        public bool AddItem(string itemId, int quantity = 1)
        {
            if (!itemDatabase.ContainsKey(itemId))
            {
                Debug.LogError($"Item not found: {itemId}");
                return false;
            }
            
            Item item = itemDatabase[itemId];
            int remaining = quantity;
            
            // Try to stack with existing items
            foreach (var slot in slots)
            {
                if (slot.item != null && slot.item.id == itemId && !slot.IsFull)
                {
                    int spaceInSlot = slot.item.maxStack - slot.quantity;
                    int toAdd = Mathf.Min(remaining, spaceInSlot);
                    
                    slot.quantity += toAdd;
                    remaining -= toAdd;
                    
                    if (remaining <= 0) break;
                }
            }
            
            // Add to empty slots
            while (remaining > 0)
            {
                InventorySlot emptySlot = FindEmptySlot();
                if (emptySlot == null)
                {
                    Debug.LogWarning("Inventory full!");
                    return false;
                }
                
                int toAdd = Mathf.Min(remaining, item.maxStack);
                emptySlot.item = item;
                emptySlot.quantity = toAdd;
                remaining -= toAdd;
            }
            
            onItemAdded?.Invoke(item, quantity);
            onInventoryChanged?.Invoke();
            
            return true;
        }
        
        public bool RemoveItem(string itemId, int quantity = 1)
        {
            int remaining = quantity;
            
            // Remove from slots
            for (int i = slots.Count - 1; i >= 0; i--)
            {
                var slot = slots[i];
                
                if (slot.item != null && slot.item.id == itemId)
                {
                    int toRemove = Mathf.Min(remaining, slot.quantity);
                    slot.quantity -= toRemove;
                    remaining -= toRemove;
                    
                    if (slot.quantity <= 0)
                    {
                        Item removedItem = slot.item;
                        slot.item = null;
                        slot.quantity = 0;
                    }
                    
                    if (remaining <= 0) break;
                }
            }
            
            if (remaining > 0)
            {
                Debug.LogWarning($"Not enough {itemId} to remove");
                return false;
            }
            
            onItemRemoved?.Invoke(itemDatabase[itemId], quantity);
            onInventoryChanged?.Invoke();
            
            return true;
        }
        
        public bool HasItem(string itemId, int quantity = 1)
        {
            int count = 0;
            
            foreach (var slot in slots)
            {
                if (slot.item != null && slot.item.id == itemId)
                {
                    count += slot.quantity;
                    
                    if (count >= quantity)
                        return true;
                }
            }
            
            return false;
        }
        
        public int GetItemCount(string itemId)
        {
            int count = 0;
            
            foreach (var slot in slots)
            {
                if (slot.item != null && slot.item.id == itemId)
                {
                    count += slot.quantity;
                }
            }
            
            return count;
        }
        
        public void UseItem(int slotIndex)
        {
            if (slotIndex < 0 || slotIndex >= slots.Count)
                return;
            
            var slot = slots[slotIndex];
            
            if (slot.IsEmpty || !slot.item.consumable)
                return;
            
            // Use item (implement item effects here)
            Debug.Log($"Used {slot.item.name}");
            
            // Remove one
            slot.quantity--;
            
            if (slot.quantity <= 0)
            {
                slot.item = null;
            }
            
            onInventoryChanged?.Invoke();
        }
        
        public void SwapSlots(int slotA, int slotB)
        {
            if (slotA < 0 || slotA >= slots.Count || slotB < 0 || slotB >= slots.Count)
                return;
            
            var temp = slots[slotA];
            slots[slotA] = slots[slotB];
            slots[slotB] = temp;
            
            onInventoryChanged?.Invoke();
        }
        
        private InventorySlot FindEmptySlot()
        {
            foreach (var slot in slots)
            {
                if (slot.IsEmpty)
                    return slot;
            }
            return null;
        }
        
        public List<InventorySlot> GetAllSlots() => slots;
        public InventorySlot GetSlot(int index) => slots[index];
    }'''
        
        return SystemScript(
            filename="InventorySystem.cs",
            namespace=f"{project_name}.Systems",
            class_name="InventorySystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.Events",
                "System.Collections.Generic"
            ]
        )
    
    def generate_dialogue_system(self, project_name: str) -> SystemScript:
        """Generate dialogue system with branching conversations"""
        
        code = '''    [System.Serializable]
    public class DialogueNode
    {
        public string id;
        public string speaker;
        public string text;
        public List<DialogueChoice> choices = new List<DialogueChoice>();
        
        public bool IsEndNode => choices == null || choices.Count == 0;
    }
    
    [System.Serializable]
    public class DialogueChoice
    {
        public string text;
        public string nextNodeId;
        public string requiredFlag;  // Optional requirement
        
        public DialogueChoice(string text, string nextNodeId)
        {
            this.text = text;
            this.nextNodeId = nextNodeId;
        }
    }
    
    [CreateAssetMenu(fileName = "NewDialogue", menuName = "Dialogue/Conversation")]
    public class Dialogue : ScriptableObject
    {
        public string conversationId;
        public List<DialogueNode> nodes = new List<DialogueNode>();
        
        public DialogueNode GetNode(string nodeId)
        {
            return nodes.Find(n => n.id == nodeId);
        }
    }
    
    public class DialogueSystem : MonoBehaviour
    {
        [Header("UI References")]
        [SerializeField] private GameObject dialoguePanel;
        [SerializeField] private TMPro.TextMeshProUGUI speakerText;
        [SerializeField] private TMPro.TextMeshProUGUI dialogueText;
        [SerializeField] private GameObject choiceButtonPrefab;
        [SerializeField] private Transform choiceContainer;
        
        [Header("Settings")]
        [SerializeField] private float typingSpeed = 0.05f;
        [SerializeField] private bool skipTyping = false;
        
        public UnityEvent<string> onDialogueStart;
        public UnityEvent onDialogueEnd;
        
        private static DialogueSystem instance;
        public static DialogueSystem Instance => instance;
        
        private Dialogue currentDialogue;
        private DialogueNode currentNode;
        private bool isTyping = false;
        private Coroutine typingCoroutine;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
        }
        
        private void Start()
        {
            if (dialoguePanel != null)
            {
                dialoguePanel.SetActive(false);
            }
        }
        
        public void StartDialogue(Dialogue dialogue, string startNodeId = null)
        {
            currentDialogue = dialogue;
            
            if (dialogue == null || dialogue.nodes.Count == 0)
            {
                Debug.LogError("Invalid dialogue");
                return;
            }
            
            // Get start node
            if (string.IsNullOrEmpty(startNodeId))
            {
                currentNode = dialogue.nodes[0];
            }
            else
            {
                currentNode = dialogue.GetNode(startNodeId);
            }
            
            if (currentNode == null)
            {
                Debug.LogError($"Node not found: {startNodeId}");
                return;
            }
            
            // Show dialogue panel
            if (dialoguePanel != null)
            {
                dialoguePanel.SetActive(true);
            }
            
            onDialogueStart?.Invoke(dialogue.conversationId);
            
            DisplayNode(currentNode);
        }
        
        public void EndDialogue()
        {
            if (dialoguePanel != null)
            {
                dialoguePanel.SetActive(false);
            }
            
            currentDialogue = null;
            currentNode = null;
            
            onDialogueEnd?.Invoke();
        }
        
        private void DisplayNode(DialogueNode node)
        {
            if (node == null) return;
            
            // Set speaker name
            if (speakerText != null)
            {
                speakerText.text = node.speaker;
            }
            
            // Type dialogue text
            if (skipTyping)
            {
                if (dialogueText != null)
                {
                    dialogueText.text = node.text;
                }
                ShowChoices(node);
            }
            else
            {
                if (typingCoroutine != null)
                {
                    StopCoroutine(typingCoroutine);
                }
                typingCoroutine = StartCoroutine(TypeText(node));
            }
        }
        
        private IEnumerator TypeText(DialogueNode node)
        {
            isTyping = true;
            
            if (dialogueText != null)
            {
                dialogueText.text = "";
            }
            
            foreach (char c in node.text)
            {
                if (dialogueText != null)
                {
                    dialogueText.text += c;
                }
                yield return new WaitForSeconds(typingSpeed);
            }
            
            isTyping = false;
            ShowChoices(node);
        }
        
        private void ShowChoices(DialogueNode node)
        {
            // Clear existing choices
            if (choiceContainer != null)
            {
                foreach (Transform child in choiceContainer)
                {
                    Destroy(child.gameObject);
                }
            }
            
            // Check if end node
            if (node.IsEndNode)
            {
                // Auto-close after delay or show continue button
                StartCoroutine(AutoCloseDialogue());
                return;
            }
            
            // Create choice buttons
            foreach (var choice in node.choices)
            {
                // Check requirements
                if (!string.IsNullOrEmpty(choice.requiredFlag))
                {
                    // Check if player has flag (would integrate with quest/flag system)
                    // Skip if requirement not met
                    continue;
                }
                
                if (choiceButtonPrefab != null && choiceContainer != null)
                {
                    GameObject buttonObj = Instantiate(choiceButtonPrefab, choiceContainer);
                    
                    var buttonText = buttonObj.GetComponentInChildren<TMPro.TextMeshProUGUI>();
                    if (buttonText != null)
                    {
                        buttonText.text = choice.text;
                    }
                    
                    var button = buttonObj.GetComponent<UnityEngine.UI.Button>();
                    if (button != null)
                    {
                        string nextNodeId = choice.nextNodeId;
                        button.onClick.AddListener(() => OnChoiceSelected(nextNodeId));
                    }
                }
            }
        }
        
        private void OnChoiceSelected(string nextNodeId)
        {
            if (currentDialogue == null) return;
            
            DialogueNode nextNode = currentDialogue.GetNode(nextNodeId);
            
            if (nextNode == null)
            {
                Debug.LogWarning($"Next node not found: {nextNodeId}");
                EndDialogue();
                return;
            }
            
            currentNode = nextNode;
            DisplayNode(currentNode);
        }
        
        private IEnumerator AutoCloseDialogue()
        {
            yield return new WaitForSeconds(2f);
            EndDialogue();
        }
        
        public void SkipTyping()
        {
            if (isTyping && typingCoroutine != null)
            {
                StopCoroutine(typingCoroutine);
                
                if (dialogueText != null && currentNode != null)
                {
                    dialogueText.text = currentNode.text;
                }
                
                isTyping = false;
                ShowChoices(currentNode);
            }
        }
    }'''
        
        return SystemScript(
            filename="DialogueSystem.cs",
            namespace=f"{project_name}.Systems",
            class_name="DialogueSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.Events",
                "UnityEngine.UI",
                "TMPro",
                "System.Collections",
                "System.Collections.Generic"
            ]
        )
    
    def generate_quest_system(self, project_name: str) -> SystemScript:
        """Generate quest system with objectives"""
        
        code = '''    public enum QuestStatus
    {
        NotStarted,
        InProgress,
        Completed,
        Failed
    }
    
    [System.Serializable]
    public class QuestObjective
    {
        public string description;
        public bool completed;
        public int currentProgress;
        public int targetProgress;
        
        public bool IsComplete => completed || currentProgress >= targetProgress;
        
        public QuestObjective(string description, int targetProgress)
        {
            this.description = description;
            this.targetProgress = targetProgress;
            this.currentProgress = 0;
            this.completed = false;
        }
    }
    
    [CreateAssetMenu(fileName = "NewQuest", menuName = "Quests/Quest")]
    public class Quest : ScriptableObject
    {
        public string questId;
        public string questName;
        public string description;
        public List<QuestObjective> objectives = new List<QuestObjective>();
        public int experienceReward;
        public List<string> itemRewards = new List<string>();
        
        [HideInInspector]
        public QuestStatus status = QuestStatus.NotStarted;
        
        public bool AllObjectivesComplete()
        {
            foreach (var objective in objectives)
            {
                if (!objective.IsComplete)
                    return false;
            }
            return true;
        }
    }
    
    public class QuestSystem : MonoBehaviour
    {
        [Header("Events")]
        public UnityEvent<Quest> onQuestStarted;
        public UnityEvent<Quest> onQuestCompleted;
        public UnityEvent<Quest, QuestObjective> onObjectiveUpdated;
        
        private static QuestSystem instance;
        public static QuestSystem Instance => instance;
        
        private List<Quest> activeQuests = new List<Quest>();
        private List<Quest> completedQuests = new List<Quest>();
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
        }
        
        public void StartQuest(Quest quest)
        {
            if (quest == null)
            {
                Debug.LogError("Quest is null");
                return;
            }
            
            if (activeQuests.Contains(quest))
            {
                Debug.LogWarning($"Quest already active: {quest.questName}");
                return;
            }
            
            quest.status = QuestStatus.InProgress;
            activeQuests.Add(quest);
            
            onQuestStarted?.Invoke(quest);
            
            Debug.Log($"Quest started: {quest.questName}");
        }
        
        public void CompleteQuest(Quest quest)
        {
            if (!activeQuests.Contains(quest))
            {
                Debug.LogWarning($"Quest not active: {quest.questName}");
                return;
            }
            
            quest.status = QuestStatus.Completed;
            activeQuests.Remove(quest);
            completedQuests.Add(quest);
            
            // Give rewards
            GiveRewards(quest);
            
            onQuestCompleted?.Invoke(quest);
            
            Debug.Log($"Quest completed: {quest.questName}");
        }
        
        public void UpdateObjective(Quest quest, int objectiveIndex, int progress)
        {
            if (!activeQuests.Contains(quest))
                return;
            
            if (objectiveIndex < 0 || objectiveIndex >= quest.objectives.Count)
                return;
            
            var objective = quest.objectives[objectiveIndex];
            objective.currentProgress = Mathf.Min(progress, objective.targetProgress);
            
            if (objective.IsComplete)
            {
                objective.completed = true;
                Debug.Log($"Objective completed: {objective.description}");
            }
            
            onObjectiveUpdated?.Invoke(quest, objective);
            
            // Check if all objectives complete
            if (quest.AllObjectivesComplete())
            {
                CompleteQuest(quest);
            }
        }
        
        public void IncrementObjective(Quest quest, int objectiveIndex, int amount = 1)
        {
            if (!activeQuests.Contains(quest))
                return;
            
            if (objectiveIndex < 0 || objectiveIndex >= quest.objectives.Count)
                return;
            
            var objective = quest.objectives[objectiveIndex];
            UpdateObjective(quest, objectiveIndex, objective.currentProgress + amount);
        }
        
        private void GiveRewards(Quest quest)
        {
            // Give experience
            if (quest.experienceReward > 0)
            {
                Debug.Log($"Gained {quest.experienceReward} XP");
                // Would integrate with player stats system
            }
            
            // Give items
            foreach (var itemId in quest.itemRewards)
            {
                Debug.Log($"Received item: {itemId}");
                // Would integrate with inventory system
                if (InventorySystem.Instance != null)
                {
                    InventorySystem.Instance.AddItem(itemId);
                }
            }
        }
        
        public void FailQuest(Quest quest)
        {
            if (!activeQuests.Contains(quest))
                return;
            
            quest.status = QuestStatus.Failed;
            activeQuests.Remove(quest);
            
            Debug.Log($"Quest failed: {quest.questName}");
        }
        
        public bool IsQuestActive(string questId)
        {
            return activeQuests.Find(q => q.questId == questId) != null;
        }
        
        public bool IsQuestCompleted(string questId)
        {
            return completedQuests.Find(q => q.questId == questId) != null;
        }
        
        public List<Quest> GetActiveQuests() => new List<Quest>(activeQuests);
        public List<Quest> GetCompletedQuests() => new List<Quest>(completedQuests);
    }'''
        
        return SystemScript(
            filename="QuestSystem.cs",
            namespace=f"{project_name}.Systems",
            class_name="QuestSystem",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.Events",
                "System.Collections.Generic"
            ]
        )
