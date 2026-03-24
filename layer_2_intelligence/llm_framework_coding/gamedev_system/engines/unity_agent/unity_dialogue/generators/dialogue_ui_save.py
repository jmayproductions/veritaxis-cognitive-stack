"""
Unity Dialogue System - Dialogue UI & Save Generator
Module #179

Generates dialogue UI controller and save/load systems.
"""


class DialogueUISaveGenerator:
    """Generator for dialogue UI and save systems"""
    
    def generate_dialogue_ui(self) -> str:
        """
        Generate Dialogue UI Controller
        
        Complete UI management for dialogue display
        """
        return '''using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections;

/// <summary>
/// Dialogue UI Controller - Complete UI management for dialogue
/// Part of Module #179: Unity Dialogue System
/// </summary>
public class DialogueUIController : MonoBehaviour
{
    [Header("Panels")]
    [SerializeField] private GameObject dialoguePanel;
    [SerializeField] private CanvasGroup dialogueCanvasGroup;
    
    [Header("Text")]
    [SerializeField] private TextMeshProUGUI speakerNameText;
    [SerializeField] private TextMeshProUGUI dialogueText;
    [SerializeField] private Image dialogueBox;
    
    [Header("Character")]
    [SerializeField] private CharacterDisplayController leftCharacter;
    [SerializeField] private CharacterDisplayController rightCharacter;
    [SerializeField] private CharacterDisplayController centerCharacter;
    
    [Header("Choices")]
    [SerializeField] private ChoiceUISystem choiceSystem;
    
    [Header("Continue Indicator")]
    [SerializeField] private GameObject continueIndicator;
    [SerializeField] private float indicatorBlinkSpeed = 1f;
    
    [Header("Animation")]
    [SerializeField] private bool animatePanelEntry = true;
    [SerializeField] private float fadeInDuration = 0.3f;
    [SerializeField] private float fadeOutDuration = 0.3f;
    
    [Header("Input")]
    [SerializeField] private KeyCode advanceKey = KeyCode.Space;
    [SerializeField] private KeyCode skipKey = KeyCode.LeftControl;
    
    private ConversationManager conversationManager;
    private bool isShowing = false;
    private Coroutine blinkCoroutine;
    
    private void Awake()
    {
        conversationManager = FindObjectOfType<ConversationManager>();
        
        if (conversationManager != null)
        {
            conversationManager.OnConversationStart += HandleConversationStart;
            conversationManager.OnConversationEnd += HandleConversationEnd;
            conversationManager.OnNodeEnter += HandleNodeEnter;
            conversationManager.OnTextUpdate += HandleTextUpdate;
            conversationManager.OnChoicesPresented += HandleChoicesPresented;
        }
        
        if (choiceSystem != null)
        {
            choiceSystem.OnChoiceSelected += HandleChoiceSelected;
        }
        
        if (continueIndicator != null)
        {
            continueIndicator.SetActive(false);
        }
        
        Hide(instant: true);
    }
    
    private void OnDestroy()
    {
        if (conversationManager != null)
        {
            conversationManager.OnConversationStart -= HandleConversationStart;
            conversationManager.OnConversationEnd -= HandleConversationEnd;
            conversationManager.OnNodeEnter -= HandleNodeEnter;
            conversationManager.OnTextUpdate -= HandleTextUpdate;
            conversationManager.OnChoicesPresented -= HandleChoicesPresented;
        }
        
        if (choiceSystem != null)
        {
            choiceSystem.OnChoiceSelected -= HandleChoiceSelected;
        }
    }
    
    private void Update()
    {
        if (!isShowing)
        {
            return;
        }
        
        // Handle advance input
        if (Input.GetKeyDown(advanceKey))
        {
            conversationManager?.AdvanceDialogue();
        }
        
        // Handle skip input
        if (Input.GetKey(skipKey) && Input.GetKeyDown(advanceKey))
        {
            conversationManager?.EndConversation();
        }
    }
    
    /// <summary>
    /// Handle conversation start
    /// </summary>
    private void HandleConversationStart(DialogueTree tree)
    {
        Show();
    }
    
    /// <summary>
    /// Handle conversation end
    /// </summary>
    private void HandleConversationEnd()
    {
        Hide();
        
        // Hide all characters
        leftCharacter?.Hide();
        rightCharacter?.Hide();
        centerCharacter?.Hide();
    }
    
    /// <summary>
    /// Handle node enter
    /// </summary>
    private void HandleNodeEnter(DialogueNode node)
    {
        // Update speaker name
        if (speakerNameText != null)
        {
            speakerNameText.text = node.speakerName;
        }
        
        // Show character portrait
        ShowCharacter(node);
        
        // Hide continue indicator while typing
        if (continueIndicator != null)
        {
            continueIndicator.SetActive(false);
        }
        
        if (blinkCoroutine != null)
        {
            StopCoroutine(blinkCoroutine);
        }
    }
    
    /// <summary>
    /// Handle text update
    /// </summary>
    private void HandleTextUpdate(string text)
    {
        if (dialogueText != null)
        {
            dialogueText.text = text;
        }
        
        // Show continue indicator when done typing
        if (!conversationManager.IsTyping())
        {
            ShowContinueIndicator();
        }
    }
    
    /// <summary>
    /// Handle choices presented
    /// </summary>
    private void HandleChoicesPresented(System.Collections.Generic.List<DialogueChoice> choices)
    {
        if (choiceSystem != null)
        {
            choiceSystem.PresentChoices(choices);
        }
        
        // Hide continue indicator when choices shown
        if (continueIndicator != null)
        {
            continueIndicator.SetActive(false);
        }
        
        if (blinkCoroutine != null)
        {
            StopCoroutine(blinkCoroutine);
        }
    }
    
    /// <summary>
    /// Handle choice selected
    /// </summary>
    private void HandleChoiceSelected(int choiceIndex)
    {
        conversationManager?.SelectChoice(choiceIndex);
    }
    
    /// <summary>
    /// Show character portrait
    /// </summary>
    private void ShowCharacter(DialogueNode node)
    {
        if (string.IsNullOrEmpty(node.speakerId))
        {
            return;
        }
        
        // Get character data
        var characterDB = Resources.Load<CharacterDatabase>("CharacterDatabase");
        if (characterDB == null)
        {
            return;
        }
        
        var character = characterDB.GetCharacter(node.speakerId);
        if (character == null)
        {
            return;
        }
        
        // Determine which display to use (default to center)
        CharacterDisplayController display = centerCharacter;
        
        // Show character with emotion
        display?.ShowCharacter(character, node.emotionTag);
    }
    
    /// <summary>
    /// Show continue indicator
    /// </summary>
    private void ShowContinueIndicator()
    {
        if (continueIndicator != null)
        {
            continueIndicator.SetActive(true);
            blinkCoroutine = StartCoroutine(BlinkContinueIndicator());
        }
    }
    
    /// <summary>
    /// Blink continue indicator
    /// </summary>
    private IEnumerator BlinkContinueIndicator()
    {
        CanvasGroup cg = continueIndicator.GetComponent<CanvasGroup>();
        if (cg == null)
        {
            cg = continueIndicator.AddComponent<CanvasGroup>();
        }
        
        while (true)
        {
            float elapsed = 0f;
            
            // Fade out
            while (elapsed < indicatorBlinkSpeed / 2f)
            {
                elapsed += Time.unscaledDeltaTime;
                cg.alpha = 1f - (elapsed / (indicatorBlinkSpeed / 2f));
                yield return null;
            }
            
            elapsed = 0f;
            
            // Fade in
            while (elapsed < indicatorBlinkSpeed / 2f)
            {
                elapsed += Time.unscaledDeltaTime;
                cg.alpha = elapsed / (indicatorBlinkSpeed / 2f);
                yield return null;
            }
        }
    }
    
    /// <summary>
    /// Show dialogue UI
    /// </summary>
    public void Show()
    {
        if (isShowing)
        {
            return;
        }
        
        isShowing = true;
        
        if (dialoguePanel != null)
        {
            dialoguePanel.SetActive(true);
        }
        
        if (animatePanelEntry && dialogueCanvasGroup != null)
        {
            StartCoroutine(FadeIn());
        }
        else if (dialogueCanvasGroup != null)
        {
            dialogueCanvasGroup.alpha = 1f;
        }
    }
    
    /// <summary>
    /// Hide dialogue UI
    /// </summary>
    public void Hide(bool instant = false)
    {
        if (!isShowing && !instant)
        {
            return;
        }
        
        isShowing = false;
        
        if (instant)
        {
            if (dialoguePanel != null)
            {
                dialoguePanel.SetActive(false);
            }
            
            if (dialogueCanvasGroup != null)
            {
                dialogueCanvasGroup.alpha = 0f;
            }
        }
        else if (animatePanelEntry && dialogueCanvasGroup != null)
        {
            StartCoroutine(FadeOut());
        }
        else
        {
            if (dialoguePanel != null)
            {
                dialoguePanel.SetActive(false);
            }
        }
        
        if (choiceSystem != null)
        {
            choiceSystem.Hide();
        }
    }
    
    /// <summary>
    /// Fade in animation
    /// </summary>
    private IEnumerator FadeIn()
    {
        float elapsed = 0f;
        
        while (elapsed < fadeInDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            dialogueCanvasGroup.alpha = elapsed / fadeInDuration;
            yield return null;
        }
        
        dialogueCanvasGroup.alpha = 1f;
    }
    
    /// <summary>
    /// Fade out animation
    /// </summary>
    private IEnumerator FadeOut()
    {
        float elapsed = 0f;
        
        while (elapsed < fadeOutDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            dialogueCanvasGroup.alpha = 1f - (elapsed / fadeOutDuration);
            yield return null;
        }
        
        dialogueCanvasGroup.alpha = 0f;
        
        if (dialoguePanel != null)
        {
            dialoguePanel.SetActive(false);
        }
    }
    
    public bool IsShowing() => isShowing;
}
'''
    
    def generate_dialogue_save(self) -> str:
        """
        Generate Dialogue Save System
        
        Save and load dialogue state
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.IO;

/// <summary>
/// Dialogue Save System - Save and load dialogue state
/// Part of Module #179: Unity Dialogue System
/// </summary>
public class DialogueSaveSystem : MonoBehaviour
{
    [Header("Settings")]
    [SerializeField] private string saveFileName = "dialogue_state.json";
    [SerializeField] private bool autoSave = true;
    [SerializeField] private float autoSaveInterval = 60f;
    
    private string SaveFilePath => Path.Combine(Application.persistentDataPath, saveFileName);
    private float lastAutoSaveTime;
    
    // Events
    public event Action OnSaved;
    public event Action OnLoaded;
    
    private static DialogueSaveSystem instance;
    
    public static DialogueSaveSystem Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<DialogueSaveSystem>();
                
                if (instance == null)
                {
                    GameObject obj = new GameObject("DialogueSaveSystem");
                    instance = obj.AddComponent<DialogueSaveSystem>();
                }
            }
            return instance;
        }
    }
    
    private void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }
        
        instance = this;
        DontDestroyOnLoad(gameObject);
    }
    
    private void Update()
    {
        if (autoSave && Time.time - lastAutoSaveTime >= autoSaveInterval)
        {
            SaveDialogueState();
            lastAutoSaveTime = Time.time;
        }
    }
    
    /// <summary>
    /// Save dialogue state
    /// </summary>
    public void SaveDialogueState()
    {
        try
        {
            var saveData = new DialogueSaveData
            {
                timestamp = DateTime.Now.ToString(),
                completedDialogues = GetCompletedDialogues(),
                dialogueVariables = GetDialogueVariables(),
                characterRelationships = GetCharacterRelationships(),
                selectedChoices = GetSelectedChoices()
            };
            
            string json = JsonUtility.ToJson(saveData, true);
            File.WriteAllText(SaveFilePath, json);
            
            Debug.Log($"Dialogue state saved to: {SaveFilePath}");
            OnSaved?.Invoke();
        }
        catch (Exception e)
        {
            Debug.LogError($"Failed to save dialogue state: {e.Message}");
        }
    }
    
    /// <summary>
    /// Load dialogue state
    /// </summary>
    public void LoadDialogueState()
    {
        if (!File.Exists(SaveFilePath))
        {
            Debug.LogWarning("No dialogue save file found");
            return;
        }
        
        try
        {
            string json = File.ReadAllText(SaveFilePath);
            var saveData = JsonUtility.FromJson<DialogueSaveData>(json);
            
            // Restore state
            RestoreCompletedDialogues(saveData.completedDialogues);
            RestoreDialogueVariables(saveData.dialogueVariables);
            RestoreCharacterRelationships(saveData.characterRelationships);
            RestoreSelectedChoices(saveData.selectedChoices);
            
            Debug.Log($"Dialogue state loaded from: {SaveFilePath}");
            OnLoaded?.Invoke();
        }
        catch (Exception e)
        {
            Debug.LogError($"Failed to load dialogue state: {e.Message}");
        }
    }
    
    /// <summary>
    /// Delete save file
    /// </summary>
    public void DeleteSaveFile()
    {
        if (File.Exists(SaveFilePath))
        {
            File.Delete(SaveFilePath);
            Debug.Log("Dialogue save file deleted");
        }
    }
    
    /// <summary>
    /// Get completed dialogues
    /// </summary>
    private List<string> GetCompletedDialogues()
    {
        // TODO: Track completed dialogues
        return new List<string>();
    }
    
    /// <summary>
    /// Get dialogue variables
    /// </summary>
    private Dictionary<string, string> GetDialogueVariables()
    {
        var branchingSystem = FindObjectOfType<BranchingLogicSystem>();
        if (branchingSystem == null)
        {
            return new Dictionary<string, string>();
        }
        
        var variables = branchingSystem.GetAllVariables();
        var stringDict = new Dictionary<string, string>();
        
        foreach (var kvp in variables)
        {
            stringDict[kvp.Key] = kvp.Value?.ToString() ?? "";
        }
        
        return stringDict;
    }
    
    /// <summary>
    /// Get character relationships
    /// </summary>
    private Dictionary<string, float> GetCharacterRelationships()
    {
        var characterDB = Resources.Load<CharacterDatabase>("CharacterDatabase");
        if (characterDB == null)
        {
            return new Dictionary<string, float>();
        }
        
        var relationships = new Dictionary<string, float>();
        
        foreach (var character in characterDB.characters)
        {
            relationships[character.characterId] = character.relationshipValue;
        }
        
        return relationships;
    }
    
    /// <summary>
    /// Get selected choices
    /// </summary>
    private List<string> GetSelectedChoices()
    {
        // TODO: Track selected choices
        return new List<string>();
    }
    
    /// <summary>
    /// Restore completed dialogues
    /// </summary>
    private void RestoreCompletedDialogues(List<string> completedDialogues)
    {
        // TODO: Restore completed dialogues
    }
    
    /// <summary>
    /// Restore dialogue variables
    /// </summary>
    private void RestoreDialogueVariables(Dictionary<string, string> variables)
    {
        var branchingSystem = FindObjectOfType<BranchingLogicSystem>();
        if (branchingSystem == null)
        {
            return;
        }
        
        foreach (var kvp in variables)
        {
            // Try to parse as different types
            if (bool.TryParse(kvp.Value, out bool boolValue))
            {
                branchingSystem.SetVariable(kvp.Key, boolValue);
            }
            else if (float.TryParse(kvp.Value, out float floatValue))
            {
                branchingSystem.SetVariable(kvp.Key, floatValue);
            }
            else
            {
                branchingSystem.SetVariable(kvp.Key, kvp.Value);
            }
        }
    }
    
    /// <summary>
    /// Restore character relationships
    /// </summary>
    private void RestoreCharacterRelationships(Dictionary<string, float> relationships)
    {
        var characterDB = Resources.Load<CharacterDatabase>("CharacterDatabase");
        if (characterDB == null)
        {
            return;
        }
        
        foreach (var kvp in relationships)
        {
            var character = characterDB.GetCharacter(kvp.Key);
            if (character != null)
            {
                character.relationshipValue = kvp.Value;
            }
        }
    }
    
    /// <summary>
    /// Restore selected choices
    /// </summary>
    private void RestoreSelectedChoices(List<string> selectedChoices)
    {
        // TODO: Restore selected choices
    }
    
    /// <summary>
    /// Check if save file exists
    /// </summary>
    public bool SaveFileExists()
    {
        return File.Exists(SaveFilePath);
    }
    
    /// <summary>
    /// Get save file info
    /// </summary>
    public string GetSaveFileInfo()
    {
        if (!File.Exists(SaveFilePath))
        {
            return "No save file";
        }
        
        FileInfo fileInfo = new FileInfo(SaveFilePath);
        return $"Last saved: {fileInfo.LastWriteTime}";
    }
}

/// <summary>
/// Dialogue Save Data - Serializable save data
/// </summary>
[System.Serializable]
public class DialogueSaveData
{
    public string timestamp;
    public List<string> completedDialogues = new List<string>();
    public Dictionary<string, string> dialogueVariables = new Dictionary<string, string>();
    public Dictionary<string, float> characterRelationships = new Dictionary<string, float>();
    public List<string> selectedChoices = new List<string>();
}
'''
    
    def generate_all_dialogue_ui_save_systems(self) -> dict:
        """Generate all dialogue UI and save systems"""
        return {
            "DialogueUIController.cs": self.generate_dialogue_ui(),
            "DialogueSaveSystem.cs": self.generate_dialogue_save(),
        }
