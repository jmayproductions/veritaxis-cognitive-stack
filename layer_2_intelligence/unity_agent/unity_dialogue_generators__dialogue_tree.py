"""
Unity Dialogue System - Dialogue Tree & Conversation Generator
Module #179

Generates dialogue tree management and conversation flow systems.
"""


class DialogueTreeGenerator:
    """Generator for dialogue tree and conversation systems"""
    
    def generate_dialogue_tree(self) -> str:
        """
        Generate Dialogue Tree System
        
        Manages branching dialogue structures
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Dialogue Tree - Manages branching dialogue structures
/// Part of Module #179: Unity Dialogue System
/// </summary>
[System.Serializable]
public class DialogueTree : ScriptableObject
{
    [Header("Tree Info")]
    public string treeId;
    public string treeName;
    [TextArea(2, 4)]
    public string description;
    
    [Header("Nodes")]
    public List<DialogueNode> nodes = new List<DialogueNode>();
    public DialogueNode rootNode;
    
    [Header("Settings")]
    public bool canSkip = true;
    public bool autoAdvance = false;
    public float autoAdvanceDelay = 3f;
    
    /// <summary>
    /// Get node by ID
    /// </summary>
    public DialogueNode GetNode(string nodeId)
    {
        return nodes.FirstOrDefault(n => n.nodeId == nodeId);
    }
    
    /// <summary>
    /// Get root node
    /// </summary>
    public DialogueNode GetRootNode()
    {
        return rootNode ?? nodes.FirstOrDefault();
    }
    
    /// <summary>
    /// Add node
    /// </summary>
    public void AddNode(DialogueNode node)
    {
        if (node != null && !nodes.Contains(node))
        {
            nodes.Add(node);
            
            if (rootNode == null)
            {
                rootNode = node;
            }
        }
    }
    
    /// <summary>
    /// Remove node
    /// </summary>
    public void RemoveNode(DialogueNode node)
    {
        if (nodes.Contains(node))
        {
            nodes.Remove(node);
            
            if (rootNode == node)
            {
                rootNode = nodes.FirstOrDefault();
            }
        }
    }
    
    /// <summary>
    /// Validate tree
    /// </summary>
    public bool ValidateTree(out List<string> errors)
    {
        errors = new List<string>();
        
        if (nodes.Count == 0)
        {
            errors.Add("Tree has no nodes");
            return false;
        }
        
        if (rootNode == null)
        {
            errors.Add("Tree has no root node");
        }
        
        // Check for orphaned nodes
        HashSet<string> reachableNodes = new HashSet<string>();
        TraverseTree(rootNode, reachableNodes);
        
        foreach (var node in nodes)
        {
            if (!reachableNodes.Contains(node.nodeId))
            {
                errors.Add($"Orphaned node: {node.nodeId}");
            }
        }
        
        return errors.Count == 0;
    }
    
    /// <summary>
    /// Traverse tree to find reachable nodes
    /// </summary>
    private void TraverseTree(DialogueNode node, HashSet<string> visited)
    {
        if (node == null || visited.Contains(node.nodeId))
        {
            return;
        }
        
        visited.Add(node.nodeId);
        
        foreach (var choice in node.choices)
        {
            var nextNode = GetNode(choice.nextNodeId);
            TraverseTree(nextNode, visited);
        }
    }
}

/// <summary>
/// Dialogue Node - Single node in dialogue tree
/// </summary>
[System.Serializable]
public class DialogueNode
{
    [Header("Node Info")]
    public string nodeId;
    public DialogueNodeType nodeType = DialogueNodeType.Dialogue;
    
    [Header("Speaker")]
    public string speakerId;
    public string speakerName;
    
    [Header("Content")]
    [TextArea(3, 6)]
    public string dialogueText;
    public string voiceLineId;
    public Sprite characterSprite;
    
    [Header("Animation")]
    public string emotionTag;
    public string animationTrigger;
    
    [Header("Choices")]
    public List<DialogueChoice> choices = new List<DialogueChoice>();
    
    [Header("Conditions")]
    public List<DialogueCondition> conditions = new List<DialogueCondition>();
    
    [Header("Events")]
    public List<string> onEnterEvents = new List<string>();
    public List<string> onExitEvents = new List<string>();
    
    [Header("Timing")]
    public float displayDuration = 0f; // 0 = wait for input
    public float textSpeed = 50f; // Characters per second
    
    public enum DialogueNodeType
    {
        Dialogue,
        Choice,
        Event,
        Branch,
        End
    }
    
    /// <summary>
    /// Check if node conditions are met
    /// </summary>
    public bool AreConditionsMet(Dictionary<string, object> context)
    {
        if (conditions.Count == 0)
        {
            return true;
        }
        
        return conditions.All(c => c.Evaluate(context));
    }
    
    /// <summary>
    /// Get available choices
    /// </summary>
    public List<DialogueChoice> GetAvailableChoices(Dictionary<string, object> context)
    {
        return choices.Where(c => c.IsAvailable(context)).ToList();
    }
}

/// <summary>
/// Dialogue Choice - Player choice option
/// </summary>
[System.Serializable]
public class DialogueChoice
{
    public string choiceId;
    
    [TextArea(1, 3)]
    public string choiceText;
    
    public string nextNodeId;
    
    public List<DialogueCondition> conditions = new List<DialogueCondition>();
    public List<string> onSelectEvents = new List<string>();
    
    public bool isAvailableOnce = false;
    public bool hasBeenSelected = false;
    
    /// <summary>
    /// Check if choice is available
    /// </summary>
    public bool IsAvailable(Dictionary<string, object> context)
    {
        if (isAvailableOnce && hasBeenSelected)
        {
            return false;
        }
        
        return conditions.All(c => c.Evaluate(context));
    }
    
    /// <summary>
    /// Mark as selected
    /// </summary>
    public void Select()
    {
        hasBeenSelected = true;
    }
}

/// <summary>
/// Dialogue Condition - Conditional logic for nodes/choices
/// </summary>
[System.Serializable]
public class DialogueCondition
{
    public string variableName;
    public ConditionOperator conditionOperator = ConditionOperator.Equals;
    public string compareValue;
    
    public enum ConditionOperator
    {
        Equals,
        NotEquals,
        GreaterThan,
        LessThan,
        GreaterOrEqual,
        LessOrEqual,
        Contains,
        HasFlag
    }
    
    /// <summary>
    /// Evaluate condition
    /// </summary>
    public bool Evaluate(Dictionary<string, object> context)
    {
        if (!context.ContainsKey(variableName))
        {
            return false;
        }
        
        object value = context[variableName];
        
        switch (conditionOperator)
        {
            case ConditionOperator.Equals:
                return value.ToString() == compareValue;
                
            case ConditionOperator.NotEquals:
                return value.ToString() != compareValue;
                
            case ConditionOperator.GreaterThan:
                return float.TryParse(value.ToString(), out float v1) &&
                       float.TryParse(compareValue, out float c1) &&
                       v1 > c1;
                
            case ConditionOperator.LessThan:
                return float.TryParse(value.ToString(), out float v2) &&
                       float.TryParse(compareValue, out float c2) &&
                       v2 < c2;
                
            case ConditionOperator.GreaterOrEqual:
                return float.TryParse(value.ToString(), out float v3) &&
                       float.TryParse(compareValue, out float c3) &&
                       v3 >= c3;
                
            case ConditionOperator.LessOrEqual:
                return float.TryParse(value.ToString(), out float v4) &&
                       float.TryParse(compareValue, out float c4) &&
                       v4 <= c4;
                
            case ConditionOperator.Contains:
                return value.ToString().Contains(compareValue);
                
            case ConditionOperator.HasFlag:
                return bool.TryParse(value.ToString(), out bool flag) && flag;
                
            default:
                return false;
        }
    }
}
'''
    
    def generate_conversation_manager(self) -> str:
        """
        Generate Conversation Manager
        
        Manages active dialogue conversations
        """
        return '''using UnityEngine;
using UnityEngine.Events;
using System;
using System.Collections;
using System.Collections.Generic;

/// <summary>
/// Conversation Manager - Manages active dialogue conversations
/// Part of Module #179: Unity Dialogue System
/// </summary>
public class ConversationManager : MonoBehaviour
{
    [Header("Settings")]
    [SerializeField] private bool pauseGameDuringDialogue = true;
    [SerializeField] private bool playerInputRequired = true;
    [SerializeField] private float typingSpeed = 50f; // Characters per second
    
    [Header("Audio")]
    [SerializeField] private AudioSource dialogueAudioSource;
    [SerializeField] private AudioClip typingSound;
    [SerializeField] private AudioClip choiceSound;
    
    // Current conversation state
    private DialogueTree currentTree;
    private DialogueNode currentNode;
    private Dictionary<string, object> conversationContext = new Dictionary<string, object>();
    private bool isInConversation = false;
    private bool isTyping = false;
    private string currentDisplayText = "";
    private Coroutine typingCoroutine;
    
    // Events
    public event Action<DialogueTree> OnConversationStart;
    public event Action OnConversationEnd;
    public event Action<DialogueNode> OnNodeEnter;
    public event Action<DialogueNode> OnNodeExit;
    public event Action<string> OnTextUpdate;
    public event Action<List<DialogueChoice>> OnChoicesPresented;
    public event Action<DialogueChoice> OnChoiceSelected;
    
    private void Awake()
    {
        if (dialogueAudioSource == null)
        {
            dialogueAudioSource = gameObject.AddComponent<AudioSource>();
        }
    }
    
    /// <summary>
    /// Start conversation
    /// </summary>
    public void StartConversation(DialogueTree tree)
    {
        if (tree == null)
        {
            Debug.LogError("Cannot start conversation with null tree");
            return;
        }
        
        if (isInConversation)
        {
            Debug.LogWarning("Already in conversation, ending current one");
            EndConversation();
        }
        
        currentTree = tree;
        currentNode = tree.GetRootNode();
        isInConversation = true;
        
        if (pauseGameDuringDialogue)
        {
            Time.timeScale = 0f;
        }
        
        OnConversationStart?.Invoke(tree);
        
        ProcessNode(currentNode);
    }
    
    /// <summary>
    /// End conversation
    /// </summary>
    public void EndConversation()
    {
        if (!isInConversation)
        {
            return;
        }
        
        if (typingCoroutine != null)
        {
            StopCoroutine(typingCoroutine);
        }
        
        isInConversation = false;
        isTyping = false;
        
        if (pauseGameDuringDialogue)
        {
            Time.timeScale = 1f;
        }
        
        OnConversationEnd?.Invoke();
        
        currentTree = null;
        currentNode = null;
        currentDisplayText = "";
        conversationContext.Clear();
    }
    
    /// <summary>
    /// Process dialogue node
    /// </summary>
    private void ProcessNode(DialogueNode node)
    {
        if (node == null)
        {
            EndConversation();
            return;
        }
        
        // Check conditions
        if (!node.AreConditionsMet(conversationContext))
        {
            // Skip to next node if conditions not met
            var choices = node.GetAvailableChoices(conversationContext);
            if (choices.Count > 0)
            {
                ProcessChoice(choices[0]);
            }
            else
            {
                EndConversation();
            }
            return;
        }
        
        currentNode = node;
        
        // Fire enter events
        OnNodeEnter?.Invoke(node);
        
        foreach (var eventId in node.onEnterEvents)
        {
            TriggerEvent(eventId);
        }
        
        // Handle node type
        switch (node.nodeType)
        {
            case DialogueNode.DialogueNodeType.Dialogue:
                DisplayDialogue(node);
                break;
                
            case DialogueNode.DialogueNodeType.Choice:
                PresentChoices(node);
                break;
                
            case DialogueNode.DialogueNodeType.Event:
                // Execute events and continue
                ProcessNextNode();
                break;
                
            case DialogueNode.DialogueNodeType.Branch:
                // Evaluate branch condition and follow path
                ProcessBranch(node);
                break;
                
            case DialogueNode.DialogueNodeType.End:
                EndConversation();
                break;
        }
    }
    
    /// <summary>
    /// Display dialogue text
    /// </summary>
    private void DisplayDialogue(DialogueNode node)
    {
        if (typingCoroutine != null)
        {
            StopCoroutine(typingCoroutine);
        }
        
        typingCoroutine = StartCoroutine(TypeText(node.dialogueText, node.textSpeed));
    }
    
    /// <summary>
    /// Type text with animation
    /// </summary>
    private IEnumerator TypeText(string text, float speed)
    {
        isTyping = true;
        currentDisplayText = "";
        
        float charactersPerSecond = speed > 0 ? speed : typingSpeed;
        float delay = 1f / charactersPerSecond;
        
        for (int i = 0; i < text.Length; i++)
        {
            currentDisplayText += text[i];
            OnTextUpdate?.Invoke(currentDisplayText);
            
            // Play typing sound
            if (typingSound != null && dialogueAudioSource != null)
            {
                dialogueAudioSource.PlayOneShot(typingSound, 0.3f);
            }
            
            yield return new WaitForSecondsRealtime(delay);
        }
        
        isTyping = false;
        
        // Auto-advance if configured
        if (currentNode.displayDuration > 0 || currentTree.autoAdvance)
        {
            float waitTime = currentNode.displayDuration > 0 ?
                currentNode.displayDuration :
                currentTree.autoAdvanceDelay;
            
            yield return new WaitForSecondsRealtime(waitTime);
            ProcessNextNode();
        }
    }
    
    /// <summary>
    /// Present choices to player
    /// </summary>
    private void PresentChoices(DialogueNode node)
    {
        var availableChoices = node.GetAvailableChoices(conversationContext);
        
        if (availableChoices.Count == 0)
        {
            // No choices available, end conversation
            EndConversation();
            return;
        }
        
        OnChoicesPresented?.Invoke(availableChoices);
    }
    
    /// <summary>
    /// Process branch node
    /// </summary>
    private void ProcessBranch(DialogueNode node)
    {
        var availableChoices = node.GetAvailableChoices(conversationContext);
        
        if (availableChoices.Count > 0)
        {
            // Take first valid branch
            ProcessChoice(availableChoices[0]);
        }
        else
        {
            EndConversation();
        }
    }
    
    /// <summary>
    /// Process next node (auto-advance)
    /// </summary>
    private void ProcessNextNode()
    {
        if (currentNode == null || currentNode.choices.Count == 0)
        {
            EndConversation();
            return;
        }
        
        var firstChoice = currentNode.choices[0];
        ProcessChoice(firstChoice);
    }
    
    /// <summary>
    /// Player selects a choice
    /// </summary>
    public void SelectChoice(int choiceIndex)
    {
        if (!isInConversation || currentNode == null)
        {
            return;
        }
        
        var choices = currentNode.GetAvailableChoices(conversationContext);
        
        if (choiceIndex < 0 || choiceIndex >= choices.Count)
        {
            Debug.LogError($"Invalid choice index: {choiceIndex}");
            return;
        }
        
        var choice = choices[choiceIndex];
        
        // Play choice sound
        if (choiceSound != null && dialogueAudioSource != null)
        {
            dialogueAudioSource.PlayOneShot(choiceSound);
        }
        
        OnChoiceSelected?.Invoke(choice);
        ProcessChoice(choice);
    }
    
    /// <summary>
    /// Process choice selection
    /// </summary>
    private void ProcessChoice(DialogueChoice choice)
    {
        if (choice == null)
        {
            EndConversation();
            return;
        }
        
        // Fire exit events
        if (currentNode != null)
        {
            OnNodeExit?.Invoke(currentNode);
            
            foreach (var eventId in currentNode.onExitEvents)
            {
                TriggerEvent(eventId);
            }
        }
        
        // Fire choice events
        foreach (var eventId in choice.onSelectEvents)
        {
            TriggerEvent(eventId);
        }
        
        // Mark choice as selected
        choice.Select();
        
        // Move to next node
        var nextNode = currentTree.GetNode(choice.nextNodeId);
        ProcessNode(nextNode);
    }
    
    /// <summary>
    /// Advance dialogue (skip typing or continue)
    /// </summary>
    public void AdvanceDialogue()
    {
        if (!isInConversation)
        {
            return;
        }
        
        if (isTyping)
        {
            // Skip typing animation
            if (typingCoroutine != null)
            {
                StopCoroutine(typingCoroutine);
            }
            
            currentDisplayText = currentNode.dialogueText;
            OnTextUpdate?.Invoke(currentDisplayText);
            isTyping = false;
        }
        else if (playerInputRequired && currentNode.choices.Count > 0)
        {
            // Don't auto-advance if choices are present
            PresentChoices(currentNode);
        }
        else
        {
            // Continue to next node
            ProcessNextNode();
        }
    }
    
    /// <summary>
    /// Set context variable
    /// </summary>
    public void SetContextVariable(string name, object value)
    {
        conversationContext[name] = value;
    }
    
    /// <summary>
    /// Get context variable
    /// </summary>
    public object GetContextVariable(string name)
    {
        return conversationContext.ContainsKey(name) ? conversationContext[name] : null;
    }
    
    /// <summary>
    /// Trigger event
    /// </summary>
    private void TriggerEvent(string eventId)
    {
        // TODO: Integrate with event system
        Debug.Log($"Triggering dialogue event: {eventId}");
    }
    
    public bool IsInConversation() => isInConversation;
    public bool IsTyping() => isTyping;
    public DialogueNode GetCurrentNode() => currentNode;
    public DialogueTree GetCurrentTree() => currentTree;
    public string GetCurrentText() => currentDisplayText;
}
'''
    
    def generate_all_dialogue_tree_systems(self) -> dict:
        """Generate all dialogue tree systems"""
        return {
            "DialogueTree.cs": self.generate_dialogue_tree(),
            "ConversationManager.cs": self.generate_conversation_manager(),
        }
