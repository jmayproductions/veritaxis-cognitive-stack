"""
Unity Dialogue System - Character & Localization Generator
Module #179

Generates character management and localization systems.
"""


class CharacterLocalizationGenerator:
    """Generator for character and localization systems"""
    
    def generate_character_system(self) -> str:
        """
        Generate Character System
        
        Manages dialogue characters and their properties
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

/// <summary>
/// Character System - Manages dialogue characters
/// Part of Module #179: Unity Dialogue System
/// </summary>
[CreateAssetMenu(fileName = "CharacterDatabase", menuName = "Dialogue/Character Database")]
public class CharacterDatabase : ScriptableObject
{
    [Header("Characters")]
    public List<DialogueCharacter> characters = new List<DialogueCharacter>();
    
    /// <summary>
    /// Get character by ID
    /// </summary>
    public DialogueCharacter GetCharacter(string characterId)
    {
        return characters.Find(c => c.characterId == characterId);
    }
    
    /// <summary>
    /// Add character
    /// </summary>
    public void AddCharacter(DialogueCharacter character)
    {
        if (character != null && !characters.Contains(character))
        {
            characters.Add(character);
        }
    }
    
    /// <summary>
    /// Remove character
    /// </summary>
    public void RemoveCharacter(string characterId)
    {
        characters.RemoveAll(c => c.characterId == characterId);
    }
}

/// <summary>
/// Dialogue Character - Character data for dialogue
/// </summary>
[System.Serializable]
public class DialogueCharacter
{
    [Header("Identity")]
    public string characterId;
    public string characterName;
    [TextArea(2, 3)]
    public string description;
    
    [Header("Visuals")]
    public Sprite defaultPortrait;
    public List<CharacterEmotion> emotions = new List<CharacterEmotion>();
    public Color nameColor = Color.white;
    
    [Header("Audio")]
    public AudioClip voiceClip;
    public float voicePitch = 1f;
    public VoiceType voiceType = VoiceType.Normal;
    
    [Header("Relationships")]
    public float relationshipValue = 0f; // -1 to 1
    public RelationshipLevel relationshipLevel = RelationshipLevel.Neutral;
    
    [Header("Metadata")]
    public string faction;
    public List<string> tags = new List<string>();
    
    public enum VoiceType
    {
        Normal,
        Deep,
        High,
        Robotic,
        Monster
    }
    
    public enum RelationshipLevel
    {
        Hostile = -2,
        Unfriendly = -1,
        Neutral = 0,
        Friendly = 1,
        Ally = 2
    }
    
    /// <summary>
    /// Get emotion sprite
    /// </summary>
    public Sprite GetEmotionSprite(string emotionTag)
    {
        var emotion = emotions.Find(e => e.emotionTag == emotionTag);
        return emotion != null ? emotion.sprite : defaultPortrait;
    }
    
    /// <summary>
    /// Update relationship
    /// </summary>
    public void UpdateRelationship(float change)
    {
        relationshipValue = Mathf.Clamp(relationshipValue + change, -1f, 1f);
        
        // Update relationship level
        if (relationshipValue >= 0.75f)
            relationshipLevel = RelationshipLevel.Ally;
        else if (relationshipValue >= 0.25f)
            relationshipLevel = RelationshipLevel.Friendly;
        else if (relationshipValue >= -0.25f)
            relationshipLevel = RelationshipLevel.Neutral;
        else if (relationshipValue >= -0.75f)
            relationshipLevel = RelationshipLevel.Unfriendly;
        else
            relationshipLevel = RelationshipLevel.Hostile;
    }
    
    /// <summary>
    /// Has tag
    /// </summary>
    public bool HasTag(string tag)
    {
        return tags.Contains(tag);
    }
}

/// <summary>
/// Character Emotion - Emotion sprite for character
/// </summary>
[System.Serializable]
public class CharacterEmotion
{
    public string emotionTag;
    public Sprite sprite;
    
    [Header("Animation")]
    public string animationTrigger;
    public AnimationCurve transitionCurve = AnimationCurve.Linear(0, 0, 1, 1);
}

/// <summary>
/// Character Display Controller - Controls character visuals in dialogue
/// </summary>
public class CharacterDisplayController : MonoBehaviour
{
    [Header("UI References")]
    [SerializeField] private UnityEngine.UI.Image portraitImage;
    [SerializeField] private TMPro.TextMeshProUGUI nameText;
    [SerializeField] private GameObject characterPanel;
    
    [Header("Animation")]
    [SerializeField] private Animator characterAnimator;
    [SerializeField] private bool animatePortrait = true;
    [SerializeField] private float transitionDuration = 0.3f;
    
    [Header("Position")]
    [SerializeField] private CharacterPosition currentPosition = CharacterPosition.Center;
    [SerializeField] private float leftPosition = -300f;
    [SerializeField] private float centerPosition = 0f;
    [SerializeField] private float rightPosition = 300f;
    
    private DialogueCharacter currentCharacter;
    private string currentEmotion;
    
    public enum CharacterPosition
    {
        Left,
        Center,
        Right,
        Hidden
    }
    
    /// <summary>
    /// Show character
    /// </summary>
    public void ShowCharacter(DialogueCharacter character, string emotionTag = null)
    {
        if (character == null)
        {
            Hide();
            return;
        }
        
        currentCharacter = character;
        currentEmotion = emotionTag;
        
        // Update name
        if (nameText != null)
        {
            nameText.text = character.characterName;
            nameText.color = character.nameColor;
        }
        
        // Update portrait
        if (portraitImage != null)
        {
            Sprite portrait = string.IsNullOrEmpty(emotionTag) ?
                character.defaultPortrait :
                character.GetEmotionSprite(emotionTag);
            
            if (animatePortrait)
            {
                StartCoroutine(AnimatePortraitTransition(portrait));
            }
            else
            {
                portraitImage.sprite = portrait;
            }
        }
        
        // Trigger animation
        if (characterAnimator != null && !string.IsNullOrEmpty(emotionTag))
        {
            var emotion = character.emotions.Find(e => e.emotionTag == emotionTag);
            if (emotion != null && !string.IsNullOrEmpty(emotion.animationTrigger))
            {
                characterAnimator.SetTrigger(emotion.animationTrigger);
            }
        }
        
        // Show panel
        if (characterPanel != null)
        {
            characterPanel.SetActive(true);
        }
    }
    
    /// <summary>
    /// Animate portrait transition
    /// </summary>
    private System.Collections.IEnumerator AnimatePortraitTransition(Sprite newSprite)
    {
        if (portraitImage == null || newSprite == null)
        {
            yield break;
        }
        
        // Fade out
        float elapsed = 0f;
        Color startColor = portraitImage.color;
        
        while (elapsed < transitionDuration / 2f)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / (transitionDuration / 2f);
            portraitImage.color = Color.Lerp(startColor, new Color(startColor.r, startColor.g, startColor.b, 0), t);
            yield return null;
        }
        
        // Change sprite
        portraitImage.sprite = newSprite;
        
        // Fade in
        elapsed = 0f;
        
        while (elapsed < transitionDuration / 2f)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / (transitionDuration / 2f);
            portraitImage.color = Color.Lerp(new Color(startColor.r, startColor.g, startColor.b, 0), startColor, t);
            yield return null;
        }
        
        portraitImage.color = startColor;
    }
    
    /// <summary>
    /// Set emotion
    /// </summary>
    public void SetEmotion(string emotionTag)
    {
        if (currentCharacter != null)
        {
            ShowCharacter(currentCharacter, emotionTag);
        }
    }
    
    /// <summary>
    /// Set position
    /// </summary>
    public void SetPosition(CharacterPosition position)
    {
        currentPosition = position;
        
        if (characterPanel == null)
        {
            return;
        }
        
        RectTransform rectTransform = characterPanel.GetComponent<RectTransform>();
        if (rectTransform == null)
        {
            return;
        }
        
        Vector2 anchoredPos = rectTransform.anchoredPosition;
        
        switch (position)
        {
            case CharacterPosition.Left:
                anchoredPos.x = leftPosition;
                characterPanel.SetActive(true);
                break;
                
            case CharacterPosition.Center:
                anchoredPos.x = centerPosition;
                characterPanel.SetActive(true);
                break;
                
            case CharacterPosition.Right:
                anchoredPos.x = rightPosition;
                characterPanel.SetActive(true);
                break;
                
            case CharacterPosition.Hidden:
                characterPanel.SetActive(false);
                return;
        }
        
        StartCoroutine(AnimatePosition(rectTransform, anchoredPos));
    }
    
    /// <summary>
    /// Animate position change
    /// </summary>
    private System.Collections.IEnumerator AnimatePosition(RectTransform rect, Vector2 targetPos)
    {
        Vector2 startPos = rect.anchoredPosition;
        float elapsed = 0f;
        
        while (elapsed < transitionDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = elapsed / transitionDuration;
            rect.anchoredPosition = Vector2.Lerp(startPos, targetPos, t);
            yield return null;
        }
        
        rect.anchoredPosition = targetPos;
    }
    
    /// <summary>
    /// Hide character
    /// </summary>
    public void Hide()
    {
        if (characterPanel != null)
        {
            characterPanel.SetActive(false);
        }
        
        currentCharacter = null;
    }
    
    public DialogueCharacter GetCurrentCharacter() => currentCharacter;
    public bool IsVisible() => characterPanel != null && characterPanel.activeSelf;
}
'''
    
    def generate_localization_system(self) -> str:
        """
        Generate Localization System
        
        Multi-language support for dialogue
        """
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Localization System - Multi-language dialogue support
/// Part of Module #179: Unity Dialogue System
/// </summary>
public class LocalizationSystem : MonoBehaviour
{
    [Header("Settings")]
    [SerializeField] private SystemLanguage currentLanguage = SystemLanguage.English;
    [SerializeField] private SystemLanguage fallbackLanguage = SystemLanguage.English;
    [SerializeField] private bool autoDetectLanguage = true;
    
    [Header("Data")]
    [SerializeField] private List<LocalizationTable> localizationTables = new List<LocalizationTable>();
    
    // Cache
    private Dictionary<SystemLanguage, Dictionary<string, string>> cache = 
        new Dictionary<SystemLanguage, Dictionary<string, string>>();
    
    // Events
    public event Action<SystemLanguage> OnLanguageChanged;
    
    private static LocalizationSystem instance;
    
    public static LocalizationSystem Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<LocalizationSystem>();
                
                if (instance == null)
                {
                    GameObject obj = new GameObject("LocalizationSystem");
                    instance = obj.AddComponent<LocalizationSystem>();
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
        
        Initialize();
    }
    
    /// <summary>
    /// Initialize localization system
    /// </summary>
    private void Initialize()
    {
        // Auto-detect language
        if (autoDetectLanguage)
        {
            currentLanguage = Application.systemLanguage;
        }
        
        // Build cache
        BuildCache();
    }
    
    /// <summary>
    /// Build localization cache
    /// </summary>
    private void BuildCache()
    {
        cache.Clear();
        
        foreach (var table in localizationTables)
        {
            if (table == null)
            {
                continue;
            }
            
            if (!cache.ContainsKey(table.language))
            {
                cache[table.language] = new Dictionary<string, string>();
            }
            
            foreach (var entry in table.entries)
            {
                cache[table.language][entry.key] = entry.value;
            }
        }
    }
    
    /// <summary>
    /// Get localized text
    /// </summary>
    public string GetText(string key)
    {
        // Try current language
        if (cache.ContainsKey(currentLanguage) && 
            cache[currentLanguage].ContainsKey(key))
        {
            return cache[currentLanguage][key];
        }
        
        // Try fallback language
        if (cache.ContainsKey(fallbackLanguage) && 
            cache[fallbackLanguage].ContainsKey(key))
        {
            return cache[fallbackLanguage][key];
        }
        
        // Return key if not found
        return $"[{key}]";
    }
    
    /// <summary>
    /// Get localized text with formatting
    /// </summary>
    public string GetTextFormatted(string key, params object[] args)
    {
        string text = GetText(key);
        
        try
        {
            return string.Format(text, args);
        }
        catch (Exception e)
        {
            Debug.LogError($"Localization format error for key '{key}': {e.Message}");
            return text;
        }
    }
    
    /// <summary>
    /// Set language
    /// </summary>
    public void SetLanguage(SystemLanguage language)
    {
        if (currentLanguage != language)
        {
            currentLanguage = language;
            OnLanguageChanged?.Invoke(language);
        }
    }
    
    /// <summary>
    /// Add localization table
    /// </summary>
    public void AddTable(LocalizationTable table)
    {
        if (table != null && !localizationTables.Contains(table))
        {
            localizationTables.Add(table);
            BuildCache();
        }
    }
    
    /// <summary>
    /// Check if key exists
    /// </summary>
    public bool HasKey(string key)
    {
        return cache.ContainsKey(currentLanguage) && 
               cache[currentLanguage].ContainsKey(key);
    }
    
    /// <summary>
    /// Get available languages
    /// </summary>
    public List<SystemLanguage> GetAvailableLanguages()
    {
        return cache.Keys.ToList();
    }
    
    /// <summary>
    /// Export to JSON
    /// </summary>
    public string ExportToJSON()
    {
        var data = new LocalizationExport
        {
            currentLanguage = currentLanguage.ToString(),
            tables = localizationTables
        };
        
        return JsonUtility.ToJson(data, true);
    }
    
    /// <summary>
    /// Import from JSON
    /// </summary>
    public void ImportFromJSON(string json)
    {
        try
        {
            var data = JsonUtility.FromJson<LocalizationExport>(json);
            
            if (Enum.TryParse(data.currentLanguage, out SystemLanguage lang))
            {
                currentLanguage = lang;
            }
            
            localizationTables = data.tables;
            BuildCache();
        }
        catch (Exception e)
        {
            Debug.LogError($"Failed to import localization JSON: {e.Message}");
        }
    }
    
    public SystemLanguage GetCurrentLanguage() => currentLanguage;
    public SystemLanguage GetFallbackLanguage() => fallbackLanguage;
}

/// <summary>
/// Localization Table - Stores translations for one language
/// </summary>
[CreateAssetMenu(fileName = "LocalizationTable", menuName = "Dialogue/Localization Table")]
public class LocalizationTable : ScriptableObject
{
    public SystemLanguage language = SystemLanguage.English;
    public List<LocalizationEntry> entries = new List<LocalizationEntry>();
    
    /// <summary>
    /// Get entry by key
    /// </summary>
    public string GetEntry(string key)
    {
        var entry = entries.Find(e => e.key == key);
        return entry != null ? entry.value : null;
    }
    
    /// <summary>
    /// Add entry
    /// </summary>
    public void AddEntry(string key, string value)
    {
        var existing = entries.Find(e => e.key == key);
        
        if (existing != null)
        {
            existing.value = value;
        }
        else
        {
            entries.Add(new LocalizationEntry { key = key, value = value });
        }
    }
}

/// <summary>
/// Localization Entry - Single translation entry
/// </summary>
[System.Serializable]
public class LocalizationEntry
{
    public string key;
    
    [TextArea(2, 4)]
    public string value;
    
    public string context; // Optional context for translators
}

/// <summary>
/// Localization Export - Data structure for JSON export
/// </summary>
[System.Serializable]
public class LocalizationExport
{
    public string currentLanguage;
    public List<LocalizationTable> tables;
}

/// <summary>
/// Localized Text Component - Auto-updates text with localization
/// </summary>
public class LocalizedText : MonoBehaviour
{
    [Header("Settings")]
    [SerializeField] private string localizationKey;
    [SerializeField] private bool formatWithArguments = false;
    [SerializeField] private string[] formatArguments;
    
    private TMPro.TextMeshProUGUI textComponent;
    
    private void Awake()
    {
        textComponent = GetComponent<TMPro.TextMeshProUGUI>();
        
        if (LocalizationSystem.Instance != null)
        {
            LocalizationSystem.Instance.OnLanguageChanged += HandleLanguageChanged;
        }
    }
    
    private void Start()
    {
        UpdateText();
    }
    
    private void OnDestroy()
    {
        if (LocalizationSystem.Instance != null)
        {
            LocalizationSystem.Instance.OnLanguageChanged -= HandleLanguageChanged;
        }
    }
    
    /// <summary>
    /// Handle language change
    /// </summary>
    private void HandleLanguageChanged(SystemLanguage newLanguage)
    {
        UpdateText();
    }
    
    /// <summary>
    /// Update text with localization
    /// </summary>
    public void UpdateText()
    {
        if (textComponent == null || string.IsNullOrEmpty(localizationKey))
        {
            return;
        }
        
        if (formatWithArguments && formatArguments != null && formatArguments.Length > 0)
        {
            textComponent.text = LocalizationSystem.Instance.GetTextFormatted(
                localizationKey,
                formatArguments);
        }
        else
        {
            textComponent.text = LocalizationSystem.Instance.GetText(localizationKey);
        }
    }
    
    /// <summary>
    /// Set localization key
    /// </summary>
    public void SetKey(string key)
    {
        localizationKey = key;
        UpdateText();
    }
}
'''
    
    def generate_all_character_localization_systems(self) -> dict:
        """Generate all character and localization systems"""
        return {
            "CharacterDatabase.cs": self.generate_character_system(),
            "LocalizationSystem.cs": self.generate_localization_system(),
        }
