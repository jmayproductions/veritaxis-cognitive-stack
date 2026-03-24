using UnityEngine;
using TMPro;
using UnityEngine.UI;

/// <summary>
/// Localized Text - Text component that automatically updates on language change
/// Supports both TextMeshPro and legacy UI Text
/// </summary>
[ExecuteInEditMode]
public class LocalizedText : MonoBehaviour
{
    [Header("Localization Key")]
    [Tooltip("Key to look up in the string table")]
    public string localizationKey;
    
    [Header("Text Component")]
    public TextMeshProUGUI tmpText;
    public Text legacyText;
    
    [Header("Options")]
    public bool autoFindTextComponent = true;
    public bool updateInEditMode = false;
    
    [Header("Fallback")]
    public string fallbackText = "";
    public bool showKeyIfMissing = true;
    
    void Awake()
    {
        if (autoFindTextComponent)
        {
            FindTextComponent();
        }
    }
    
    void OnEnable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
        
        UpdateText();
    }
    
    void OnDisable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.RemoveListener(OnLanguageChanged);
        }
    }
    
#if UNITY_EDITOR
    void Update()
    {
        if (updateInEditMode && !Application.isPlaying)
        {
            UpdateText();
        }
    }
#endif
    
    void FindTextComponent()
    {
        if (tmpText == null)
        {
            tmpText = GetComponent<TextMeshProUGUI>();
        }
        
        if (legacyText == null && tmpText == null)
        {
            legacyText = GetComponent<Text>();
        }
    }
    
    public void SetKey(string key)
    {
        localizationKey = key;
        UpdateText();
    }
    
    public void UpdateText()
    {
        if (string.IsNullOrEmpty(localizationKey))
        {
            SetTextValue(fallbackText);
            return;
        }
        
        string localizedString = GetLocalizedString();
        SetTextValue(localizedString);
    }
    
    string GetLocalizedString()
    {
        if (LocalizedStringTable.Instance != null)
        {
            string result = LocalizedStringTable.Instance.GetString(localizationKey);
            
            if (!string.IsNullOrEmpty(result))
            {
                return result;
            }
        }
        
        // Fallback logic
        if (!string.IsNullOrEmpty(fallbackText))
        {
            return fallbackText;
        }
        
        if (showKeyIfMissing)
        {
            return $"[{localizationKey}]";
        }
        
        return "";
    }
    
    void SetTextValue(string value)
    {
        if (tmpText != null)
        {
            tmpText.text = value;
        }
        else if (legacyText != null)
        {
            legacyText.text = value;
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        UpdateText();
    }
    
    public string GetCurrentText()
    {
        if (tmpText != null)
            return tmpText.text;
        if (legacyText != null)
            return legacyText.text;
        return "";
    }
}

/*
USAGE EXAMPLE:

1. Simple Setup:
   - Add LocalizedText to TextMeshProUGUI or Text object
   - Set localizationKey (e.g., "ui.button.start")
   - Text updates automatically on language change

2. Runtime Key Change:
   LocalizedText localizedText = GetComponent<LocalizedText>();
   localizedText.SetKey("ui.button.cancel");

3. With Fallback:
   - Set fallbackText for missing translations
   - Set showKeyIfMissing = true to show key when translation missing

4. Multiple Text Components:
   - Priority: TextMeshProUGUI > Legacy Text
   - Can manually assign specific component
*/
