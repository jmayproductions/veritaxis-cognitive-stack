"""
Unity Dialogue System - Choice & Branching Generator
Module #179

Generates choice UI and branching logic systems.
"""


class ChoiceBranchingGenerator:
    """Generator for choice UI and branching systems"""
    
    def generate_choice_ui(self) -> str:
        """
        Generate Choice UI System
        
        Manages player choice presentation and input
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Events;
using System.Collections.Generic;
using TMPro;

/// <summary>
/// Choice UI System - Manages player choice presentation
/// Part of Module #179: Unity Dialogue System
/// </summary>
public class ChoiceUISystem : MonoBehaviour
{
    [Header("UI References")]
    [SerializeField] private GameObject choicePanel;
    [SerializeField] private Transform choiceContainer;
    [SerializeField] private GameObject choiceButtonPrefab;
    [SerializeField] private float choiceSpacing = 10f;
    
    [Header("Animation")]
    [SerializeField] private bool animateChoices = true;
    [SerializeField] private float animationDuration = 0.3f;
    [SerializeField] private AnimationCurve animationCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    
    [Header("Input")]
    [SerializeField] private bool keyboardNavigation = true;
    [SerializeField] private KeyCode selectKey = KeyCode.Return;
    [SerializeField] private KeyCode upKey = KeyCode.UpArrow;
    [SerializeField] private KeyCode downKey = KeyCode.DownArrow;
    
    [Header("Audio")]
    [SerializeField] private AudioClip hoverSound;
    [SerializeField] private AudioClip selectSound;
    
    // State
    private List<ChoiceButton> activeChoices = new List<ChoiceButton>();
    private int selectedIndex = 0;
    private bool isActive = false;
    
    // Events
    public event System.Action<int> OnChoiceSelected;
    public event System.Action<int> OnChoiceHovered;
    
    private AudioSource audioSource;
    
    private void Awake()
    {
        audioSource = gameObject.AddComponent<AudioSource>();
        
        if (choicePanel != null)
        {
            choicePanel.SetActive(false);
        }
    }
    
    private void Update()
    {
        if (!isActive || !keyboardNavigation)
        {
            return;
        }
        
        HandleKeyboardInput();
    }
    
    /// <summary>
    /// Present choices to player
    /// </summary>
    public void PresentChoices(List<DialogueChoice> choices)
    {
        if (choices == null || choices.Count == 0)
        {
            Hide();
            return;
        }
        
        ClearChoices();
        
        isActive = true;
        selectedIndex = 0;
        
        if (choicePanel != null)
        {
            choicePanel.SetActive(true);
        }
        
        // Create choice buttons
        for (int i = 0; i < choices.Count; i++)
        {
            CreateChoiceButton(choices[i], i);
        }
        
        // Select first choice
        if (activeChoices.Count > 0)
        {
            SelectChoice(0);
        }
    }
    
    /// <summary>
    /// Create choice button
    /// </summary>
    private void CreateChoiceButton(DialogueChoice choice, int index)
    {
        if (choiceButtonPrefab == null || choiceContainer == null)
        {
            Debug.LogError("Choice button prefab or container not set");
            return;
        }
        
        GameObject buttonObj = Instantiate(choiceButtonPrefab, choiceContainer);
        ChoiceButton choiceButton = buttonObj.GetComponent<ChoiceButton>();
        
        if (choiceButton == null)
        {
            choiceButton = buttonObj.AddComponent<ChoiceButton>();
        }
        
        choiceButton.Initialize(choice, index);
        choiceButton.OnClick += HandleChoiceClick;
        choiceButton.OnHover += HandleChoiceHover;
        
        activeChoices.Add(choiceButton);
        
        // Animate appearance
        if (animateChoices)
        {
            StartCoroutine(AnimateChoiceAppearance(choiceButton, index));
        }
    }
    
    /// <summary>
    /// Animate choice appearance
    /// </summary>
    private System.Collections.IEnumerator AnimateChoiceAppearance(ChoiceButton button, int index)
    {
        CanvasGroup canvasGroup = button.GetComponent<CanvasGroup>();
        if (canvasGroup == null)
        {
            canvasGroup = button.gameObject.AddComponent<CanvasGroup>();
        }
        
        canvasGroup.alpha = 0f;
        
        float delay = index * 0.1f;
        yield return new WaitForSecondsRealtime(delay);
        
        float elapsed = 0f;
        
        while (elapsed < animationDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / animationDuration;
            canvasGroup.alpha = animationCurve.Evaluate(t);
            
            yield return null;
        }
        
        canvasGroup.alpha = 1f;
    }
    
    /// <summary>
    /// Handle keyboard input
    /// </summary>
    private void HandleKeyboardInput()
    {
        if (Input.GetKeyDown(upKey))
        {
            SelectChoice((selectedIndex - 1 + activeChoices.Count) % activeChoices.Count);
        }
        else if (Input.GetKeyDown(downKey))
        {
            SelectChoice((selectedIndex + 1) % activeChoices.Count);
        }
        else if (Input.GetKeyDown(selectKey))
        {
            ConfirmChoice();
        }
    }
    
    /// <summary>
    /// Select choice by index
    /// </summary>
    private void SelectChoice(int index)
    {
        if (index < 0 || index >= activeChoices.Count)
        {
            return;
        }
        
        // Deselect previous
        if (selectedIndex >= 0 && selectedIndex < activeChoices.Count)
        {
            activeChoices[selectedIndex].Deselect();
        }
        
        selectedIndex = index;
        
        // Select new
        activeChoices[selectedIndex].Select();
        
        OnChoiceHovered?.Invoke(selectedIndex);
        
        // Play hover sound
        if (hoverSound != null)
        {
            audioSource.PlayOneShot(hoverSound);
        }
    }
    
    /// <summary>
    /// Confirm selected choice
    /// </summary>
    private void ConfirmChoice()
    {
        if (selectedIndex >= 0 && selectedIndex < activeChoices.Count)
        {
            HandleChoiceClick(selectedIndex);
        }
    }
    
    /// <summary>
    /// Handle choice click
    /// </summary>
    private void HandleChoiceClick(int index)
    {
        if (!isActive)
        {
            return;
        }
        
        // Play select sound
        if (selectSound != null)
        {
            audioSource.PlayOneShot(selectSound);
        }
        
        OnChoiceSelected?.Invoke(index);
        
        Hide();
    }
    
    /// <summary>
    /// Handle choice hover
    /// </summary>
    private void HandleChoiceHover(int index)
    {
        SelectChoice(index);
    }
    
    /// <summary>
    /// Clear all choices
    /// </summary>
    private void ClearChoices()
    {
        foreach (var choice in activeChoices)
        {
            if (choice != null)
            {
                Destroy(choice.gameObject);
            }
        }
        
        activeChoices.Clear();
    }
    
    /// <summary>
    /// Hide choice UI
    /// </summary>
    public void Hide()
    {
        isActive = false;
        
        if (choicePanel != null)
        {
            choicePanel.SetActive(false);
        }
        
        ClearChoices();
    }
    
    public bool IsActive() => isActive;
    public int GetSelectedIndex() => selectedIndex;
}

/// <summary>
/// Choice Button - Individual choice button component
/// </summary>
public class ChoiceButton : MonoBehaviour
{
    [Header("UI References")]
    [SerializeField] private TextMeshProUGUI choiceText;
    [SerializeField] private Image background;
    [SerializeField] private Image selectionIndicator;
    
    [Header("Colors")]
    [SerializeField] private Color normalColor = Color.white;
    [SerializeField] private Color hoverColor = Color.yellow;
    [SerializeField] private Color selectedColor = Color.green;
    
    private DialogueChoice choice;
    private int index;
    private bool isSelected = false;
    
    public event System.Action<int> OnClick;
    public event System.Action<int> OnHover;
    
    private Button button;
    
    private void Awake()
    {
        button = GetComponent<Button>();
        if (button == null)
        {
            button = gameObject.AddComponent<Button>();
        }
        
        button.onClick.AddListener(HandleClick);
        
        // Find UI components if not assigned
        if (choiceText == null)
        {
            choiceText = GetComponentInChildren<TextMeshProUGUI>();
        }
        
        if (background == null)
        {
            background = GetComponent<Image>();
        }
        
        if (selectionIndicator != null)
        {
            selectionIndicator.gameObject.SetActive(false);
        }
    }
    
    /// <summary>
    /// Initialize button
    /// </summary>
    public void Initialize(DialogueChoice dialogueChoice, int buttonIndex)
    {
        choice = dialogueChoice;
        index = buttonIndex;
        
        if (choiceText != null)
        {
            choiceText.text = dialogueChoice.choiceText;
        }
        
        Deselect();
    }
    
    /// <summary>
    /// Select button
    /// </summary>
    public void Select()
    {
        isSelected = true;
        
        if (background != null)
        {
            background.color = selectedColor;
        }
        
        if (selectionIndicator != null)
        {
            selectionIndicator.gameObject.SetActive(true);
        }
    }
    
    /// <summary>
    /// Deselect button
    /// </summary>
    public void Deselect()
    {
        isSelected = false;
        
        if (background != null)
        {
            background.color = normalColor;
        }
        
        if (selectionIndicator != null)
        {
            selectionIndicator.gameObject.SetActive(false);
        }
    }
    
    /// <summary>
    /// Handle pointer enter
    /// </summary>
    public void OnPointerEnter()
    {
        if (!isSelected && background != null)
        {
            background.color = hoverColor;
        }
        
        OnHover?.Invoke(index);
    }
    
    /// <summary>
    /// Handle pointer exit
    /// </summary>
    public void OnPointerExit()
    {
        if (!isSelected && background != null)
        {
            background.color = normalColor;
        }
    }
    
    /// <summary>
    /// Handle click
    /// </summary>
    private void HandleClick()
    {
        OnClick?.Invoke(index);
    }
    
    public DialogueChoice GetChoice() => choice;
    public int GetIndex() => index;
}
'''
    
    def generate_branching_logic(self) -> str:
        """
        Generate Branching Logic System
        
        Advanced conditional branching for dialogue
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Branching Logic System - Advanced conditional dialogue branching
/// Part of Module #179: Unity Dialogue System
/// </summary>
public class BranchingLogicSystem : MonoBehaviour
{
    [Header("Variables")]
    [SerializeField] private Dictionary<string, DialogueVariable> variables = new Dictionary<string, DialogueVariable>();
    
    [Header("Quest Integration")]
    [SerializeField] private bool integrateWithQuests = true;
    
    [Header("Relationship Integration")]
    [SerializeField] private bool integrateWithRelationships = true;
    
    // Events
    public event Action<string, object> OnVariableChanged;
    
    /// <summary>
    /// Evaluate condition
    /// </summary>
    public bool EvaluateCondition(DialogueCondition condition)
    {
        if (condition == null)
        {
            return true;
        }
        
        // Get variable value
        object value = GetVariable(condition.variableName);
        
        if (value == null)
        {
            return false;
        }
        
        return CompareValues(value, condition.compareValue, condition.conditionOperator);
    }
    
    /// <summary>
    /// Evaluate multiple conditions
    /// </summary>
    public bool EvaluateConditions(List<DialogueCondition> conditions, BranchLogicMode mode = BranchLogicMode.And)
    {
        if (conditions == null || conditions.Count == 0)
        {
            return true;
        }
        
        switch (mode)
        {
            case BranchLogicMode.And:
                return conditions.All(c => EvaluateCondition(c));
                
            case BranchLogicMode.Or:
                return conditions.Any(c => EvaluateCondition(c));
                
            case BranchLogicMode.Xor:
                int trueCount = conditions.Count(c => EvaluateCondition(c));
                return trueCount == 1;
                
            default:
                return false;
        }
    }
    
    /// <summary>
    /// Compare values based on operator
    /// </summary>
    private bool CompareValues(object value, string compareValue, DialogueCondition.ConditionOperator op)
    {
        switch (op)
        {
            case DialogueCondition.ConditionOperator.Equals:
                return value.ToString() == compareValue;
                
            case DialogueCondition.ConditionOperator.NotEquals:
                return value.ToString() != compareValue;
                
            case DialogueCondition.ConditionOperator.GreaterThan:
                return CompareNumeric(value, compareValue, (a, b) => a > b);
                
            case DialogueCondition.ConditionOperator.LessThan:
                return CompareNumeric(value, compareValue, (a, b) => a < b);
                
            case DialogueCondition.ConditionOperator.GreaterOrEqual:
                return CompareNumeric(value, compareValue, (a, b) => a >= b);
                
            case DialogueCondition.ConditionOperator.LessOrEqual:
                return CompareNumeric(value, compareValue, (a, b) => a <= b);
                
            case DialogueCondition.ConditionOperator.Contains:
                return value.ToString().Contains(compareValue);
                
            case DialogueCondition.ConditionOperator.HasFlag:
                return bool.TryParse(value.ToString(), out bool flag) && flag;
                
            default:
                return false;
        }
    }
    
    /// <summary>
    /// Compare numeric values
    /// </summary>
    private bool CompareNumeric(object value, string compareValue, Func<float, float, bool> comparison)
    {
        if (float.TryParse(value.ToString(), out float v) &&
            float.TryParse(compareValue, out float c))
        {
            return comparison(v, c);
        }
        
        return false;
    }
    
    /// <summary>
    /// Set variable
    /// </summary>
    public void SetVariable(string name, object value)
    {
        if (!variables.ContainsKey(name))
        {
            variables[name] = new DialogueVariable { name = name };
        }
        
        variables[name].value = value;
        variables[name].lastModified = Time.time;
        
        OnVariableChanged?.Invoke(name, value);
    }
    
    /// <summary>
    /// Get variable
    /// </summary>
    public object GetVariable(string name)
    {
        // Check dialogue variables
        if (variables.ContainsKey(name))
        {
            return variables[name].value;
        }
        
        // Check quest integration
        if (integrateWithQuests && name.StartsWith("quest_"))
        {
            return GetQuestVariable(name);
        }
        
        // Check relationship integration
        if (integrateWithRelationships && name.StartsWith("relationship_"))
        {
            return GetRelationshipVariable(name);
        }
        
        return null;
    }
    
    /// <summary>
    /// Get quest variable (integrate with Module #174)
    /// </summary>
    private object GetQuestVariable(string name)
    {
        // TODO: Integrate with QuestManager
        // Example: quest_mainquest_1_completed
        string questId = name.Replace("quest_", "").Replace("_completed", "");
        
        // Placeholder
        return false;
    }
    
    /// <summary>
    /// Get relationship variable (integrate with relationship system)
    /// </summary>
    private object GetRelationshipVariable(string name)
    {
        // TODO: Integrate with RelationshipSystem
        // Example: relationship_npc_blacksmith
        string characterId = name.Replace("relationship_", "");
        
        // Placeholder
        return 0;
    }
    
    /// <summary>
    /// Increment variable
    /// </summary>
    public void IncrementVariable(string name, float amount = 1f)
    {
        object current = GetVariable(name);
        
        if (current != null && float.TryParse(current.ToString(), out float value))
        {
            SetVariable(name, value + amount);
        }
        else
        {
            SetVariable(name, amount);
        }
    }
    
    /// <summary>
    /// Toggle boolean variable
    /// </summary>
    public void ToggleVariable(string name)
    {
        object current = GetVariable(name);
        
        if (current != null && bool.TryParse(current.ToString(), out bool value))
        {
            SetVariable(name, !value);
        }
        else
        {
            SetVariable(name, true);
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
    /// Clear variable
    /// </summary>
    public void ClearVariable(string name)
    {
        if (variables.ContainsKey(name))
        {
            variables.Remove(name);
        }
    }
    
    /// <summary>
    /// Clear all variables
    /// </summary>
    public void ClearAllVariables()
    {
        variables.Clear();
    }
    
    /// <summary>
    /// Get all variables
    /// </summary>
    public Dictionary<string, object> GetAllVariables()
    {
        return variables.ToDictionary(
            kvp => kvp.Key,
            kvp => kvp.Value.value
        );
    }
    
    public enum BranchLogicMode
    {
        And,  // All conditions must be true
        Or,   // At least one condition must be true
        Xor   // Exactly one condition must be true
    }
}

/// <summary>
/// Dialogue Variable - Stores dialogue state variable
/// </summary>
[System.Serializable]
public class DialogueVariable
{
    public string name;
    public object value;
    public float lastModified;
    
    public T GetValue<T>()
    {
        try
        {
            return (T)Convert.ChangeType(value, typeof(T));
        }
        catch
        {
            return default(T);
        }
    }
}
'''
    
    def generate_all_choice_branching_systems(self) -> dict:
        """Generate all choice and branching systems"""
        return {
            "ChoiceUISystem.cs": self.generate_choice_ui(),
            "BranchingLogicSystem.cs": self.generate_branching_logic(),
        }
