"""
Unity Dialogue System Intelligence - Dialogue Branching Generator
Module #175

Generates dialogue branching systems including condition evaluator and variable manager.
"""


class DialogueBranchingGenerator:
    """Generator for dialogue branching systems"""
    
    def generate_condition_evaluator(self) -> str:
        """Generate ConditionEvaluator for evaluating dialogue conditions"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Evaluates dialogue conditions against game state
    /// </summary>
    public class ConditionEvaluator : MonoBehaviour
    {
        public static ConditionEvaluator Instance { get; private set; }
        
        [Header("Integration Points")]
        [SerializeField] private bool debugMode = false;
        
        // Cached references for condition checking
        private Dictionary<string, Func<string, string, bool>> conditionHandlers;
        
        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
                InitializeConditionHandlers();
            }
            else
            {
                Destroy(gameObject);
            }
        }
        
        /// <summary>
        /// Initialize condition handlers
        /// </summary>
        private void InitializeConditionHandlers()
        {
            conditionHandlers = new Dictionary<string, Func<string, string, bool>>
            {
                { "==", (a, b) => a == b },
                { "!=", (a, b) => a != b },
                { ">", (a, b) => CompareNumeric(a, b) > 0 },
                { "<", (a, b) => CompareNumeric(a, b) < 0 },
                { ">=", (a, b) => CompareNumeric(a, b) >= 0 },
                { "<=", (a, b) => CompareNumeric(a, b) <= 0 }
            };
        }
        
        /// <summary>
        /// Evaluate a dialogue condition
        /// </summary>
        public bool EvaluateCondition(DialogueCondition condition)
        {
            if (condition == null)
            {
                return true;
            }
            
            switch (condition.conditionType)
            {
                case DialogueCondition.ConditionType.QuestStatus:
                    return EvaluateQuestStatus(condition);
                
                case DialogueCondition.ConditionType.ItemInInventory:
                    return EvaluateItemInInventory(condition);
                
                case DialogueCondition.ConditionType.VariableValue:
                    return EvaluateVariable(condition);
                
                case DialogueCondition.ConditionType.Relationship:
                    return EvaluateRelationship(condition);
                
                case DialogueCondition.ConditionType.PlayerLevel:
                    return EvaluatePlayerLevel(condition);
                
                case DialogueCondition.ConditionType.TimeOfDay:
                    return EvaluateTimeOfDay(condition);
                
                case DialogueCondition.ConditionType.Custom:
                    return EvaluateCustom(condition);
                
                default:
                    Debug.LogWarning($"Unknown condition type: {condition.conditionType}");
                    return true;
            }
        }
        
        /// <summary>
        /// Evaluate quest status condition
        /// </summary>
        private bool EvaluateQuestStatus(DialogueCondition condition)
        {
            // TODO: Integration with quest system
            // Example: Check if quest is active, completed, or failed
            string questId = condition.targetId;
            string expectedStatus = condition.value; // "active", "completed", "failed"
            
            if (debugMode)
            {
                Debug.Log($"Checking quest status: {questId} should be {expectedStatus}");
            }
            
            // Placeholder - replace with actual quest system integration
            return true;
        }
        
        /// <summary>
        /// Evaluate item in inventory condition
        /// </summary>
        private bool EvaluateItemInInventory(DialogueCondition condition)
        {
            // TODO: Integration with inventory system
            string itemId = condition.targetId;
            int requiredAmount = int.TryParse(condition.value, out int amount) ? amount : 1;
            
            if (debugMode)
            {
                Debug.Log($"Checking inventory for {requiredAmount}x {itemId}");
            }
            
            // Placeholder - replace with actual inventory system integration
            return true;
        }
        
        /// <summary>
        /// Evaluate variable value condition
        /// </summary>
        private bool EvaluateVariable(DialogueCondition condition)
        {
            string variableName = condition.targetId;
            string actualValue = DialogueVariableManager.Instance.GetVariable(variableName);
            string expectedValue = condition.value;
            string op = condition.comparisonOperator;
            
            if (actualValue == null)
            {
                if (debugMode)
                {
                    Debug.Log($"Variable not found: {variableName}");
                }
                return false;
            }
            
            if (debugMode)
            {
                Debug.Log($"Comparing variable: {variableName} ({actualValue}) {op} {expectedValue}");
            }
            
            if (conditionHandlers.ContainsKey(op))
            {
                return conditionHandlers[op](actualValue, expectedValue);
            }
            
            Debug.LogWarning($"Unknown comparison operator: {op}");
            return false;
        }
        
        /// <summary>
        /// Evaluate relationship condition
        /// </summary>
        private bool EvaluateRelationship(DialogueCondition condition)
        {
            // TODO: Integration with relationship system
            string characterId = condition.targetId;
            int requiredLevel = int.TryParse(condition.value, out int level) ? level : 0;
            string op = condition.comparisonOperator;
            
            if (debugMode)
            {
                Debug.Log($"Checking relationship with {characterId}: level {op} {requiredLevel}");
            }
            
            // Placeholder - replace with actual relationship system integration
            return true;
        }
        
        /// <summary>
        /// Evaluate player level condition
        /// </summary>
        private bool EvaluatePlayerLevel(DialogueCondition condition)
        {
            // TODO: Integration with player stats system
            int requiredLevel = int.TryParse(condition.value, out int level) ? level : 0;
            string op = condition.comparisonOperator;
            
            if (debugMode)
            {
                Debug.Log($"Checking player level {op} {requiredLevel}");
            }
            
            // Placeholder - replace with actual player stats integration
            int playerLevel = 1; // Get from player stats
            
            if (conditionHandlers.ContainsKey(op))
            {
                return conditionHandlers[op](playerLevel.ToString(), requiredLevel.ToString());
            }
            
            return false;
        }
        
        /// <summary>
        /// Evaluate time of day condition
        /// </summary>
        private bool EvaluateTimeOfDay(DialogueCondition condition)
        {
            // TODO: Integration with day/night cycle system
            string expectedTime = condition.value; // "morning", "afternoon", "evening", "night"
            
            if (debugMode)
            {
                Debug.Log($"Checking time of day: {expectedTime}");
            }
            
            // Placeholder - replace with actual time system integration
            return true;
        }
        
        /// <summary>
        /// Evaluate custom condition
        /// </summary>
        private bool EvaluateCustom(DialogueCondition condition)
        {
            // TODO: Implement custom condition evaluation
            // This could trigger Unity events or call custom scripts
            
            if (debugMode)
            {
                Debug.Log($"Custom condition: {condition.targetId}");
            }
            
            return true;
        }
        
        /// <summary>
        /// Compare numeric values
        /// </summary>
        private int CompareNumeric(string a, string b)
        {
            if (float.TryParse(a, out float numA) && float.TryParse(b, out float numB))
            {
                return numA.CompareTo(numB);
            }
            
            // Fall back to string comparison
            return string.Compare(a, b, StringComparison.Ordinal);
        }
        
        /// <summary>
        /// Evaluate multiple conditions with AND logic
        /// </summary>
        public bool EvaluateAllConditions(List<DialogueCondition> conditions)
        {
            if (conditions == null || conditions.Count == 0)
            {
                return true;
            }
            
            foreach (var condition in conditions)
            {
                if (!EvaluateCondition(condition))
                {
                    return false;
                }
            }
            
            return true;
        }
        
        /// <summary>
        /// Evaluate multiple conditions with OR logic
        /// </summary>
        public bool EvaluateAnyCondition(List<DialogueCondition> conditions)
        {
            if (conditions == null || conditions.Count == 0)
            {
                return true;
            }
            
            foreach (var condition in conditions)
            {
                if (EvaluateCondition(condition))
                {
                    return true;
                }
            }
            
            return false;
        }
    }
}
'''
    
    def generate_variable_manager(self) -> str:
        """Generate DialogueVariableManager for managing dialogue variables"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Variable type
    /// </summary>
    public enum VariableType
    {
        String,
        Int,
        Float,
        Bool
    }
    
    /// <summary>
    /// Dialogue variable
    /// </summary>
    [Serializable]
    public class DialogueVariable
    {
        public string name;
        public VariableType type;
        public string value;
        public bool persistent = true; // Should variable persist between sessions
        
        public DialogueVariable(string name, string value, VariableType type = VariableType.String, bool persistent = true)
        {
            this.name = name;
            this.value = value;
            this.type = type;
            this.persistent = persistent;
        }
        
        /// <summary>
        /// Get value as int
        /// </summary>
        public int GetInt()
        {
            return int.TryParse(value, out int result) ? result : 0;
        }
        
        /// <summary>
        /// Get value as float
        /// </summary>
        public float GetFloat()
        {
            return float.TryParse(value, out float result) ? result : 0f;
        }
        
        /// <summary>
        /// Get value as bool
        /// </summary>
        public bool GetBool()
        {
            return bool.TryParse(value, out bool result) && result;
        }
        
        /// <summary>
        /// Set value from int
        /// </summary>
        public void SetInt(int newValue)
        {
            type = VariableType.Int;
            value = newValue.ToString();
        }
        
        /// <summary>
        /// Set value from float
        /// </summary>
        public void SetFloat(float newValue)
        {
            type = VariableType.Float;
            value = newValue.ToString("F2");
        }
        
        /// <summary>
        /// Set value from bool
        /// </summary>
        public void SetBool(bool newValue)
        {
            type = VariableType.Bool;
            value = newValue.ToString();
        }
    }
    
    /// <summary>
    /// Manages dialogue variables for branching and state tracking
    /// </summary>
    public class DialogueVariableManager : MonoBehaviour
    {
        public static DialogueVariableManager Instance { get; private set; }
        
        [Header("Variables")]
        [SerializeField] private List<DialogueVariable> globalVariables = new List<DialogueVariable>();
        
        [Header("Settings")]
        [SerializeField] private bool autoSave = true;
        [SerializeField] private string saveKey = "DialogueVariables";
        
        // Variable storage
        private Dictionary<string, DialogueVariable> variables = new Dictionary<string, DialogueVariable>();
        
        // Events
        public event Action<string, string> OnVariableChanged;
        
        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
                InitializeVariables();
                LoadVariables();
            }
            else
            {
                Destroy(gameObject);
            }
        }
        
        private void OnApplicationQuit()
        {
            if (autoSave)
            {
                SaveVariables();
            }
        }
        
        /// <summary>
        /// Initialize variables from inspector
        /// </summary>
        private void InitializeVariables()
        {
            foreach (var variable in globalVariables)
            {
                if (!variables.ContainsKey(variable.name))
                {
                    variables[variable.name] = variable;
                }
            }
        }
        
        /// <summary>
        /// Set a variable value
        /// </summary>
        public void SetVariable(string name, string value, VariableType type = VariableType.String, bool persistent = true)
        {
            if (!variables.ContainsKey(name))
            {
                variables[name] = new DialogueVariable(name, value, type, persistent);
            }
            else
            {
                variables[name].value = value;
                variables[name].type = type;
            }
            
            OnVariableChanged?.Invoke(name, value);
            
            if (autoSave && persistent)
            {
                SaveVariables();
            }
        }
        
        /// <summary>
        /// Get a variable value
        /// </summary>
        public string GetVariable(string name, string defaultValue = null)
        {
            if (variables.ContainsKey(name))
            {
                return variables[name].value;
            }
            
            return defaultValue;
        }
        
        /// <summary>
        /// Get variable as int
        /// </summary>
        public int GetInt(string name, int defaultValue = 0)
        {
            if (variables.ContainsKey(name))
            {
                return variables[name].GetInt();
            }
            
            return defaultValue;
        }
        
        /// <summary>
        /// Set variable as int
        /// </summary>
        public void SetInt(string name, int value, bool persistent = true)
        {
            if (!variables.ContainsKey(name))
            {
                variables[name] = new DialogueVariable(name, value.ToString(), VariableType.Int, persistent);
            }
            else
            {
                variables[name].SetInt(value);
            }
            
            OnVariableChanged?.Invoke(name, value.ToString());
            
            if (autoSave && persistent)
            {
                SaveVariables();
            }
        }
        
        /// <summary>
        /// Get variable as float
        /// </summary>
        public float GetFloat(string name, float defaultValue = 0f)
        {
            if (variables.ContainsKey(name))
            {
                return variables[name].GetFloat();
            }
            
            return defaultValue;
        }
        
        /// <summary>
        /// Set variable as float
        /// </summary>
        public void SetFloat(string name, float value, bool persistent = true)
        {
            if (!variables.ContainsKey(name))
            {
                variables[name] = new DialogueVariable(name, value.ToString("F2"), VariableType.Float, persistent);
            }
            else
            {
                variables[name].SetFloat(value);
            }
            
            OnVariableChanged?.Invoke(name, value.ToString("F2"));
            
            if (autoSave && persistent)
            {
                SaveVariables();
            }
        }
        
        /// <summary>
        /// Get variable as bool
        /// </summary>
        public bool GetBool(string name, bool defaultValue = false)
        {
            if (variables.ContainsKey(name))
            {
                return variables[name].GetBool();
            }
            
            return defaultValue;
        }
        
        /// <summary>
        /// Set variable as bool
        /// </summary>
        public void SetBool(string name, bool value, bool persistent = true)
        {
            if (!variables.ContainsKey(name))
            {
                variables[name] = new DialogueVariable(name, value.ToString(), VariableType.Bool, persistent);
            }
            else
            {
                variables[name].SetBool(value);
            }
            
            OnVariableChanged?.Invoke(name, value.ToString());
            
            if (autoSave && persistent)
            {
                SaveVariables();
            }
        }
        
        /// <summary>
        /// Check if variable exists
        /// </summary>
        public bool HasVariable(string name)
        {
            return variables.ContainsKey(name);
        }
        
        /// <summary>
        /// Remove a variable
        /// </summary>
        public void RemoveVariable(string name)
        {
            if (variables.ContainsKey(name))
            {
                variables.Remove(name);
                
                if (autoSave)
                {
                    SaveVariables();
                }
            }
        }
        
        /// <summary>
        /// Clear all variables
        /// </summary>
        public void ClearVariables()
        {
            variables.Clear();
            
            if (autoSave)
            {
                SaveVariables();
            }
        }
        
        /// <summary>
        /// Get all variables
        /// </summary>
        public Dictionary<string, DialogueVariable> GetAllVariables()
        {
            return new Dictionary<string, DialogueVariable>(variables);
        }
        
        /// <summary>
        /// Increment a numeric variable
        /// </summary>
        public void IncrementVariable(string name, int amount = 1)
        {
            int currentValue = GetInt(name, 0);
            SetInt(name, currentValue + amount);
        }
        
        /// <summary>
        /// Decrement a numeric variable
        /// </summary>
        public void DecrementVariable(string name, int amount = 1)
        {
            int currentValue = GetInt(name, 0);
            SetInt(name, currentValue - amount);
        }
        
        /// <summary>
        /// Save variables to PlayerPrefs
        /// </summary>
        public void SaveVariables()
        {
            // Save persistent variables only
            List<DialogueVariable> persistentVars = new List<DialogueVariable>();
            foreach (var kvp in variables)
            {
                if (kvp.Value.persistent)
                {
                    persistentVars.Add(kvp.Value);
                }
            }
            
            string json = JsonUtility.ToJson(new VariableList { variables = persistentVars });
            PlayerPrefs.SetString(saveKey, json);
            PlayerPrefs.Save();
            
            Debug.Log($"Saved {persistentVars.Count} dialogue variables");
        }
        
        /// <summary>
        /// Load variables from PlayerPrefs
        /// </summary>
        public void LoadVariables()
        {
            if (PlayerPrefs.HasKey(saveKey))
            {
                string json = PlayerPrefs.GetString(saveKey);
                VariableList loadedVars = JsonUtility.FromJson<VariableList>(json);
                
                if (loadedVars != null && loadedVars.variables != null)
                {
                    foreach (var variable in loadedVars.variables)
                    {
                        variables[variable.name] = variable;
                    }
                    
                    Debug.Log($"Loaded {loadedVars.variables.Count} dialogue variables");
                }
            }
        }
        
        [Serializable]
        private class VariableList
        {
            public List<DialogueVariable> variables;
        }
    }
}
'''
    
    def generate_action_executor(self) -> str:
        """Generate ActionExecutor for executing dialogue actions"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Executes dialogue actions
    /// </summary>
    public class ActionExecutor : MonoBehaviour
    {
        public static ActionExecutor Instance { get; private set; }
        
        [Header("Settings")]
        [SerializeField] private bool debugMode = false;
        
        // Events for integration
        public event Action<string> OnStartQuest;
        public event Action<string> OnCompleteQuest;
        public event Action<string, int> OnGiveItem;
        public event Action<string, int> OnRemoveItem;
        public event Action<string, int> OnChangeRelationship;
        public event Action<AudioClip> OnPlaySound;
        public event Action<string> OnTriggerEvent;
        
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
        /// Execute a dialogue action
        /// </summary>
        public void ExecuteAction(DialogueAction action)
        {
            if (action == null)
            {
                return;
            }
            
            switch (action.actionType)
            {
                case DialogueAction.ActionType.StartQuest:
                    ExecuteStartQuest(action);
                    break;
                
                case DialogueAction.ActionType.CompleteQuest:
                    ExecuteCompleteQuest(action);
                    break;
                
                case DialogueAction.ActionType.GiveItem:
                    ExecuteGiveItem(action);
                    break;
                
                case DialogueAction.ActionType.RemoveItem:
                    ExecuteRemoveItem(action);
                    break;
                
                case DialogueAction.ActionType.SetVariable:
                    ExecuteSetVariable(action);
                    break;
                
                case DialogueAction.ActionType.ChangeRelationship:
                    ExecuteChangeRelationship(action);
                    break;
                
                case DialogueAction.ActionType.PlaySound:
                    ExecutePlaySound(action);
                    break;
                
                case DialogueAction.ActionType.TriggerEvent:
                    ExecuteTriggerEvent(action);
                    break;
                
                case DialogueAction.ActionType.Custom:
                    ExecuteCustom(action);
                    break;
                
                default:
                    Debug.LogWarning($"Unknown action type: {action.actionType}");
                    break;
            }
        }
        
        /// <summary>
        /// Execute start quest action
        /// </summary>
        private void ExecuteStartQuest(DialogueAction action)
        {
            string questId = action.targetId;
            
            if (debugMode)
            {
                Debug.Log($"Starting quest: {questId}");
            }
            
            OnStartQuest?.Invoke(questId);
            
            // TODO: Integration with quest system
            // Example: QuestManager.Instance.StartQuest(questId);
        }
        
        /// <summary>
        /// Execute complete quest action
        /// </summary>
        private void ExecuteCompleteQuest(DialogueAction action)
        {
            string questId = action.targetId;
            
            if (debugMode)
            {
                Debug.Log($"Completing quest: {questId}");
            }
            
            OnCompleteQuest?.Invoke(questId);
            
            // TODO: Integration with quest system
            // Example: QuestManager.Instance.CompleteQuest(questId);
        }
        
        /// <summary>
        /// Execute give item action
        /// </summary>
        private void ExecuteGiveItem(DialogueAction action)
        {
            string itemId = action.targetId;
            int amount = int.TryParse(action.parameter, out int qty) ? qty : 1;
            
            if (debugMode)
            {
                Debug.Log($"Giving item: {itemId} x{amount}");
            }
            
            OnGiveItem?.Invoke(itemId, amount);
            
            // TODO: Integration with inventory system
            // Example: InventoryManager.Instance.AddItem(itemId, amount);
        }
        
        /// <summary>
        /// Execute remove item action
        /// </summary>
        private void ExecuteRemoveItem(DialogueAction action)
        {
            string itemId = action.targetId;
            int amount = int.TryParse(action.parameter, out int qty) ? qty : 1;
            
            if (debugMode)
            {
                Debug.Log($"Removing item: {itemId} x{amount}");
            }
            
            OnRemoveItem?.Invoke(itemId, amount);
            
            // TODO: Integration with inventory system
            // Example: InventoryManager.Instance.RemoveItem(itemId, amount);
        }
        
        /// <summary>
        /// Execute set variable action
        /// </summary>
        private void ExecuteSetVariable(DialogueAction action)
        {
            string variableName = action.targetId;
            string value = action.parameter;
            
            if (debugMode)
            {
                Debug.Log($"Setting variable: {variableName} = {value}");
            }
            
            DialogueVariableManager.Instance.SetVariable(variableName, value);
        }
        
        /// <summary>
        /// Execute change relationship action
        /// </summary>
        private void ExecuteChangeRelationship(DialogueAction action)
        {
            string characterId = action.targetId;
            int amount = int.TryParse(action.parameter, out int value) ? value : 0;
            
            if (debugMode)
            {
                Debug.Log($"Changing relationship with {characterId}: {(amount >= 0 ? "+" : "")}{amount}");
            }
            
            OnChangeRelationship?.Invoke(characterId, amount);
            
            // TODO: Integration with relationship system
            // Example: RelationshipManager.Instance.ChangeRelationship(characterId, amount);
        }
        
        /// <summary>
        /// Execute play sound action
        /// </summary>
        private void ExecutePlaySound(DialogueAction action)
        {
            // Load audio clip from resources
            AudioClip clip = Resources.Load<AudioClip>(action.targetId);
            
            if (clip != null)
            {
                if (debugMode)
                {
                    Debug.Log($"Playing sound: {action.targetId}");
                }
                
                OnPlaySound?.Invoke(clip);
                
                // Play directly if no handler subscribed
                if (OnPlaySound == null)
                {
                    AudioSource.PlayClipAtPoint(clip, Camera.main.transform.position);
                }
            }
            else
            {
                Debug.LogWarning($"Audio clip not found: {action.targetId}");
            }
        }
        
        /// <summary>
        /// Execute trigger event action
        /// </summary>
        private void ExecuteTriggerEvent(DialogueAction action)
        {
            string eventId = action.targetId;
            
            if (debugMode)
            {
                Debug.Log($"Triggering event: {eventId}");
            }
            
            OnTriggerEvent?.Invoke(eventId);
            
            // TODO: Integration with game event system
            // Example: EventManager.Instance.TriggerEvent(eventId, action.parameter);
        }
        
        /// <summary>
        /// Execute custom action
        /// </summary>
        private void ExecuteCustom(DialogueAction action)
        {
            if (debugMode)
            {
                Debug.Log($"Custom action: {action.targetId} - {action.parameter}");
            }
            
            // TODO: Implement custom action handling
            // This could use reflection or a custom action registry
        }
        
        /// <summary>
        /// Execute multiple actions
        /// </summary>
        public void ExecuteActions(List<DialogueAction> actions)
        {
            if (actions == null || actions.Count == 0)
            {
                return;
            }
            
            foreach (var action in actions)
            {
                ExecuteAction(action);
            }
        }
    }
}
'''
    
    def generate_all_dialogue_branching_systems(self) -> dict:
        """Generate all dialogue branching systems"""
        return {
            "ConditionEvaluator.cs": self.generate_condition_evaluator(),
            "DialogueVariableManager.cs": self.generate_variable_manager(),
            "ActionExecutor.cs": self.generate_action_executor(),
        }
