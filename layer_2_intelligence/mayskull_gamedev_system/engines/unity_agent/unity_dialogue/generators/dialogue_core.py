"""
Unity Dialogue System Intelligence - Dialogue Core Generator
Module #175

Generates dialogue core systems including dialogue data and conversation manager.
"""


class DialogueCoreGenerator:
    """Generator for dialogue core systems"""
    
    def generate_dialogue_data(self) -> str:
        """Generate DialogueData ScriptableObject"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Dialogue node types
    /// </summary>
    public enum DialogueNodeType
    {
        Standard,      // Regular dialogue
        Question,      // Player makes a choice
        Branching,     // Branches based on conditions
        Action,        // Triggers an action
        End            // Ends conversation
    }
    
    /// <summary>
    /// Speaker position in dialogue UI
    /// </summary>
    public enum SpeakerPosition
    {
        Left,
        Center,
        Right
    }
    
    /// <summary>
    /// Dialogue node in a conversation
    /// </summary>
    [Serializable]
    public class DialogueNode
    {
        [Header("Node Info")]
        public string nodeId;
        public DialogueNodeType nodeType = DialogueNodeType.Standard;
        
        [Header("Speaker")]
        public string speakerName;
        public Sprite speakerPortrait;
        public SpeakerPosition speakerPosition = SpeakerPosition.Left;
        
        [Header("Dialogue Content")]
        [TextArea(3, 10)]
        public string dialogueText;
        public AudioClip voiceClip;
        
        [Header("Choices (for Question nodes)")]
        public List<DialogueChoice> choices = new List<DialogueChoice>();
        
        [Header("Next Nodes")]
        public List<string> nextNodeIds = new List<string>();
        
        [Header("Conditions")]
        public List<DialogueCondition> conditions = new List<DialogueCondition>();
        
        [Header("Actions")]
        public List<DialogueAction> actions = new List<DialogueAction>();
        
        [Header("Timing")]
        public float displayDuration = 0f; // 0 = wait for input
        public float characterDelay = 0.05f; // Delay between characters for typewriter effect
        
        [Header("Camera & Animation")]
        public string cameraAngle;
        public string speakerAnimation;
        public string listenerAnimation;
        
        /// <summary>
        /// Check if this node's conditions are met
        /// </summary>
        public bool AreConditionsMet()
        {
            foreach (var condition in conditions)
            {
                if (!condition.Evaluate())
                {
                    return false;
                }
            }
            return true;
        }
        
        /// <summary>
        /// Execute all actions associated with this node
        /// </summary>
        public void ExecuteActions()
        {
            foreach (var action in actions)
            {
                action.Execute();
            }
        }
        
        /// <summary>
        /// Get valid next nodes (conditions met)
        /// </summary>
        public List<string> GetValidNextNodes()
        {
            // For standard nodes, return all next nodes if conditions met
            if (nodeType != DialogueNodeType.Branching)
            {
                return AreConditionsMet() ? nextNodeIds : new List<string>();
            }
            
            // For branching nodes, evaluate each path
            List<string> validNodes = new List<string>();
            foreach (var nodeId in nextNodeIds)
            {
                // TODO: Check individual branch conditions
                validNodes.Add(nodeId);
            }
            return validNodes;
        }
    }
    
    /// <summary>
    /// Player choice in dialogue
    /// </summary>
    [Serializable]
    public class DialogueChoice
    {
        public string choiceId;
        
        [TextArea(1, 3)]
        public string choiceText;
        
        public string nextNodeId;
        
        public List<DialogueCondition> conditions = new List<DialogueCondition>();
        
        [Header("Choice Feedback")]
        public Sprite choiceIcon;
        public Color choiceColor = Color.white;
        public bool isDisabledIfConditionsNotMet = true;
        
        /// <summary>
        /// Check if this choice is available
        /// </summary>
        public bool IsAvailable()
        {
            foreach (var condition in conditions)
            {
                if (!condition.Evaluate())
                {
                    return false;
                }
            }
            return true;
        }
    }
    
    /// <summary>
    /// Condition for dialogue branching
    /// </summary>
    [Serializable]
    public class DialogueCondition
    {
        public enum ConditionType
        {
            QuestStatus,        // Check quest status
            ItemInInventory,    // Check if player has item
            VariableValue,      // Check dialogue variable
            Relationship,       // Check relationship level
            PlayerLevel,        // Check player level
            TimeOfDay,          // Check game time
            Custom              // Custom condition
        }
        
        public ConditionType conditionType;
        public string targetId;
        public string comparisonOperator = "=="; // ==, !=, >, <, >=, <=
        public string value;
        
        /// <summary>
        /// Evaluate this condition
        /// </summary>
        public bool Evaluate()
        {
            // TODO: Implement condition evaluation
            // This would check against game state
            Debug.Log($"Evaluating condition: {conditionType} - {targetId} {comparisonOperator} {value}");
            return true; // Placeholder
        }
    }
    
    /// <summary>
    /// Action to execute during dialogue
    /// </summary>
    [Serializable]
    public class DialogueAction
    {
        public enum ActionType
        {
            StartQuest,         // Start a quest
            CompleteQuest,      // Complete a quest
            GiveItem,           // Give player an item
            RemoveItem,         // Remove item from player
            SetVariable,        // Set dialogue variable
            ChangeRelationship, // Change relationship value
            PlaySound,          // Play sound effect
            TriggerEvent,       // Trigger game event
            Custom              // Custom action
        }
        
        public ActionType actionType;
        public string targetId;
        public string parameter;
        
        /// <summary>
        /// Execute this action
        /// </summary>
        public void Execute()
        {
            // TODO: Implement action execution
            Debug.Log($"Executing action: {actionType} - {targetId} - {parameter}");
        }
    }
    
    /// <summary>
    /// Scriptable object for dialogue data
    /// </summary>
    [CreateAssetMenu(fileName = "New Dialogue", menuName = "Dialogue System/Dialogue Data")]
    public class DialogueData : ScriptableObject
    {
        [Header("Conversation Info")]
        public string conversationId;
        public string conversationTitle;
        
        [TextArea(2, 5)]
        public string description;
        
        [Header("Participants")]
        public List<string> participantNames = new List<string>();
        
        [Header("Nodes")]
        public List<DialogueNode> nodes = new List<DialogueNode>();
        
        [Header("Entry Point")]
        public string startNodeId;
        
        [Header("Settings")]
        public bool canBeRepeated = true;
        public bool saveHistory = true;
        public int priority = 0; // Higher priority dialogues shown first
        
        /// <summary>
        /// Get a node by ID
        /// </summary>
        public DialogueNode GetNode(string nodeId)
        {
            return nodes.Find(n => n.nodeId == nodeId);
        }
        
        /// <summary>
        /// Get the starting node
        /// </summary>
        public DialogueNode GetStartNode()
        {
            return GetNode(startNodeId);
        }
        
        /// <summary>
        /// Validate dialogue data
        /// </summary>
        public bool Validate()
        {
            if (string.IsNullOrEmpty(conversationId))
            {
                Debug.LogError("Dialogue must have a conversation ID");
                return false;
            }
            
            if (nodes.Count == 0)
            {
                Debug.LogError("Dialogue must have at least one node");
                return false;
            }
            
            if (GetStartNode() == null)
            {
                Debug.LogError($"Start node '{startNodeId}' not found");
                return false;
            }
            
            // Check for duplicate node IDs
            HashSet<string> nodeIds = new HashSet<string>();
            foreach (var node in nodes)
            {
                if (string.IsNullOrEmpty(node.nodeId))
                {
                    Debug.LogError("All nodes must have an ID");
                    return false;
                }
                
                if (nodeIds.Contains(node.nodeId))
                {
                    Debug.LogError($"Duplicate node ID: {node.nodeId}");
                    return false;
                }
                
                nodeIds.Add(node.nodeId);
            }
            
            return true;
        }
        
        /// <summary>
        /// Get all nodes that reference a specific node
        /// </summary>
        public List<DialogueNode> GetNodesReferencingNode(string nodeId)
        {
            List<DialogueNode> referencing = new List<DialogueNode>();
            foreach (var node in nodes)
            {
                if (node.nextNodeIds.Contains(nodeId))
                {
                    referencing.Add(node);
                }
                
                foreach (var choice in node.choices)
                {
                    if (choice.nextNodeId == nodeId)
                    {
                        referencing.Add(node);
                        break;
                    }
                }
            }
            return referencing;
        }
    }
}
'''
    
    def generate_conversation_manager(self) -> str:
        """Generate ConversationManager singleton"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Conversation state
    /// </summary>
    public class ConversationState
    {
        public string conversationId;
        public string currentNodeId;
        public DialogueNode currentNode;
        public List<string> visitedNodes = new List<string>();
        public Dictionary<string, string> variables = new Dictionary<string, string>();
        public float startTime;
        public bool isActive;
        
        public ConversationState(string convId, string startNodeId)
        {
            conversationId = convId;
            currentNodeId = startNodeId;
            startTime = Time.time;
            isActive = true;
        }
        
        /// <summary>
        /// Check if a node has been visited
        /// </summary>
        public bool HasVisitedNode(string nodeId)
        {
            return visitedNodes.Contains(nodeId);
        }
        
        /// <summary>
        /// Mark node as visited
        /// </summary>
        public void VisitNode(string nodeId)
        {
            if (!visitedNodes.Contains(nodeId))
            {
                visitedNodes.Add(nodeId);
            }
        }
        
        /// <summary>
        /// Set a conversation variable
        /// </summary>
        public void SetVariable(string key, string value)
        {
            variables[key] = value;
        }
        
        /// <summary>
        /// Get a conversation variable
        /// </summary>
        public string GetVariable(string key)
        {
            return variables.ContainsKey(key) ? variables[key] : null;
        }
        
        /// <summary>
        /// Get elapsed conversation time
        /// </summary>
        public float GetElapsedTime()
        {
            return Time.time - startTime;
        }
    }
    
    /// <summary>
    /// Manages active conversations and dialogue flow
    /// </summary>
    public class ConversationManager : MonoBehaviour
    {
        public static ConversationManager Instance { get; private set; }
        
        [Header("Dialogue Database")]
        [SerializeField] private List<DialogueData> dialogueDatabase = new List<DialogueData>();
        
        [Header("Settings")]
        [SerializeField] private bool allowMultipleConversations = false;
        [SerializeField] private bool pauseGameDuringDialogue = true;
        [SerializeField] private float defaultChoiceTimeout = 0f; // 0 = no timeout
        
        // Active conversations
        private ConversationState activeConversation;
        private Dictionary<string, int> conversationCounts = new Dictionary<string, int>(); // Track how many times each conversation has been played
        
        // Events
        public event Action<DialogueData> OnConversationStarted;
        public event Action<DialogueData> OnConversationEnded;
        public event Action<DialogueNode> OnNodeEntered;
        public event Action<DialogueNode> OnNodeExited;
        public event Action<DialogueChoice> OnChoiceSelected;
        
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
        /// Start a conversation
        /// </summary>
        public bool StartConversation(string conversationId)
        {
            DialogueData dialogue = GetDialogueById(conversationId);
            if (dialogue == null)
            {
                Debug.LogError($"Dialogue not found: {conversationId}");
                return false;
            }
            
            return StartConversation(dialogue);
        }
        
        /// <summary>
        /// Start a conversation with dialogue data
        /// </summary>
        public bool StartConversation(DialogueData dialogue)
        {
            if (dialogue == null)
            {
                Debug.LogError("Cannot start conversation with null dialogue");
                return false;
            }
            
            if (!dialogue.Validate())
            {
                Debug.LogError($"Dialogue validation failed: {dialogue.conversationId}");
                return false;
            }
            
            // Check if already in conversation
            if (activeConversation != null && !allowMultipleConversations)
            {
                Debug.LogWarning("Already in an active conversation");
                return false;
            }
            
            // Check if can be repeated
            if (!dialogue.canBeRepeated && HasPlayedConversation(dialogue.conversationId))
            {
                Debug.Log($"Conversation {dialogue.conversationId} cannot be repeated");
                return false;
            }
            
            // Create conversation state
            activeConversation = new ConversationState(dialogue.conversationId, dialogue.startNodeId);
            
            // Pause game if needed
            if (pauseGameDuringDialogue)
            {
                Time.timeScale = 0f;
            }
            
            // Track conversation count
            if (!conversationCounts.ContainsKey(dialogue.conversationId))
            {
                conversationCounts[dialogue.conversationId] = 0;
            }
            conversationCounts[dialogue.conversationId]++;
            
            // Start at first node
            DialogueNode startNode = dialogue.GetStartNode();
            EnterNode(startNode);
            
            OnConversationStarted?.Invoke(dialogue);
            Debug.Log($"Started conversation: {dialogue.conversationTitle}");
            
            return true;
        }
        
        /// <summary>
        /// End the active conversation
        /// </summary>
        public void EndConversation()
        {
            if (activeConversation == null)
            {
                return;
            }
            
            DialogueData dialogue = GetDialogueById(activeConversation.conversationId);
            
            // Exit current node
            if (activeConversation.currentNode != null)
            {
                ExitNode(activeConversation.currentNode);
            }
            
            // Resume game if paused
            if (pauseGameDuringDialogue)
            {
                Time.timeScale = 1f;
            }
            
            activeConversation.isActive = false;
            activeConversation = null;
            
            OnConversationEnded?.Invoke(dialogue);
            Debug.Log($"Ended conversation: {dialogue.conversationTitle}");
        }
        
        /// <summary>
        /// Progress to the next dialogue node
        /// </summary>
        public bool ProgressDialogue()
        {
            if (activeConversation == null)
            {
                Debug.LogWarning("No active conversation");
                return false;
            }
            
            DialogueNode currentNode = activeConversation.currentNode;
            if (currentNode == null)
            {
                EndConversation();
                return false;
            }
            
            // Handle end nodes
            if (currentNode.nodeType == DialogueNodeType.End)
            {
                EndConversation();
                return false;
            }
            
            // Handle question nodes (requires choice)
            if (currentNode.nodeType == DialogueNodeType.Question)
            {
                Debug.Log("Waiting for player choice");
                return false;
            }
            
            // Get valid next nodes
            List<string> validNextNodes = currentNode.GetValidNextNodes();
            
            if (validNextNodes.Count == 0)
            {
                EndConversation();
                return false;
            }
            
            // Move to next node (use first valid node)
            string nextNodeId = validNextNodes[0];
            DialogueData dialogue = GetDialogueById(activeConversation.conversationId);
            DialogueNode nextNode = dialogue.GetNode(nextNodeId);
            
            if (nextNode == null)
            {
                Debug.LogError($"Next node not found: {nextNodeId}");
                EndConversation();
                return false;
            }
            
            ExitNode(currentNode);
            EnterNode(nextNode);
            
            return true;
        }
        
        /// <summary>
        /// Select a dialogue choice
        /// </summary>
        public bool SelectChoice(string choiceId)
        {
            if (activeConversation == null || activeConversation.currentNode == null)
            {
                Debug.LogWarning("No active conversation or node");
                return false;
            }
            
            DialogueNode currentNode = activeConversation.currentNode;
            DialogueChoice choice = currentNode.choices.Find(c => c.choiceId == choiceId);
            
            if (choice == null)
            {
                Debug.LogError($"Choice not found: {choiceId}");
                return false;
            }
            
            if (!choice.IsAvailable())
            {
                Debug.Log($"Choice not available: {choice.choiceText}");
                return false;
            }
            
            OnChoiceSelected?.Invoke(choice);
            
            // Move to next node based on choice
            DialogueData dialogue = GetDialogueById(activeConversation.conversationId);
            DialogueNode nextNode = dialogue.GetNode(choice.nextNodeId);
            
            if (nextNode == null)
            {
                Debug.LogError($"Next node not found: {choice.nextNodeId}");
                EndConversation();
                return false;
            }
            
            ExitNode(currentNode);
            EnterNode(nextNode);
            
            return true;
        }
        
        /// <summary>
        /// Enter a dialogue node
        /// </summary>
        private void EnterNode(DialogueNode node)
        {
            if (node == null) return;
            
            activeConversation.currentNode = node;
            activeConversation.currentNodeId = node.nodeId;
            activeConversation.VisitNode(node.nodeId);
            
            // Execute node actions
            node.ExecuteActions();
            
            OnNodeEntered?.Invoke(node);
            Debug.Log($"Entered node: {node.nodeId} - {node.dialogueText}");
        }
        
        /// <summary>
        /// Exit a dialogue node
        /// </summary>
        private void ExitNode(DialogueNode node)
        {
            if (node == null) return;
            
            OnNodeExited?.Invoke(node);
        }
        
        /// <summary>
        /// Get dialogue by ID
        /// </summary>
        public DialogueData GetDialogueById(string conversationId)
        {
            return dialogueDatabase.Find(d => d.conversationId == conversationId);
        }
        
        /// <summary>
        /// Get active conversation state
        /// </summary>
        public ConversationState GetActiveConversation()
        {
            return activeConversation;
        }
        
        /// <summary>
        /// Check if currently in a conversation
        /// </summary>
        public bool IsInConversation()
        {
            return activeConversation != null && activeConversation.isActive;
        }
        
        /// <summary>
        /// Check if a conversation has been played
        /// </summary>
        public bool HasPlayedConversation(string conversationId)
        {
            return conversationCounts.ContainsKey(conversationId) && conversationCounts[conversationId] > 0;
        }
        
        /// <summary>
        /// Get how many times a conversation has been played
        /// </summary>
        public int GetConversationPlayCount(string conversationId)
        {
            return conversationCounts.ContainsKey(conversationId) ? conversationCounts[conversationId] : 0;
        }
        
        /// <summary>
        /// Load dialogue database
        /// </summary>
        public void LoadDialogueDatabase(List<DialogueData> dialogues)
        {
            dialogueDatabase = new List<DialogueData>(dialogues);
            Debug.Log($"Loaded {dialogueDatabase.Count} dialogues");
        }
        
        /// <summary>
        /// Set conversation variable
        /// </summary>
        public void SetConversationVariable(string key, string value)
        {
            if (activeConversation != null)
            {
                activeConversation.SetVariable(key, value);
            }
        }
        
        /// <summary>
        /// Get conversation variable
        /// </summary>
        public string GetConversationVariable(string key)
        {
            return activeConversation?.GetVariable(key);
        }
    }
}
'''
    
    def generate_all_dialogue_core_systems(self) -> dict:
        """Generate all dialogue core systems"""
        return {
            "DialogueData.cs": self.generate_dialogue_data(),
            "ConversationManager.cs": self.generate_conversation_manager(),
        }
