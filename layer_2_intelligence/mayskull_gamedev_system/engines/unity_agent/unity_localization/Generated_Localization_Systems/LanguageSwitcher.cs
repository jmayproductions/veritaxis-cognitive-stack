using UnityEngine;
using UnityEngine.UI;
using TMPro;
using System.Collections.Generic;

/// <summary>
/// Language Switcher - UI component for language selection
/// Creates dropdown or button-based language selection interface
/// </summary>
public class LanguageSwitcher : MonoBehaviour
{
    [Header("UI References")]
    public TMP_Dropdown dropdown;
    public Button cycleButton;
    public TextMeshProUGUI currentLanguageText;
    
    [Header("Display Settings")]
    public bool showNativeNames = true;
    public bool showFlags = false;
    public Sprite[] languageFlags; // Order must match supportedLanguages
    
    [Header("Options")]
    public bool rememberSelection = true;
    public bool updateImmediately = true;
    
    private List<SystemLanguage> availableLanguages;
    private Dictionary<SystemLanguage, string> nativeNames;
    
    void Start()
    {
        InitializeNativeNames();
        SetupLanguageOptions();
        UpdateCurrentLanguageDisplay();
        
        // Setup listeners
        if (dropdown != null)
        {
            dropdown.onValueChanged.AddListener(OnDropdownChanged);
        }
        
        if (cycleButton != null)
        {
            cycleButton.onClick.AddListener(OnCycleButtonClicked);
        }
        
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
    }
    
    void InitializeNativeNames()
    {
        nativeNames = new Dictionary<SystemLanguage, string>
        {
            { SystemLanguage.English, "English" },
            { SystemLanguage.Spanish, "Español" },
            { SystemLanguage.French, "Français" },
            { SystemLanguage.German, "Deutsch" },
            { SystemLanguage.Italian, "Italiano" },
            { SystemLanguage.Japanese, "日本語" },
            { SystemLanguage.Korean, "한국어" },
            { SystemLanguage.Chinese, "中文" },
            { SystemLanguage.Portuguese, "Português" },
            { SystemLanguage.Russian, "Русский" },
            { SystemLanguage.Arabic, "العربية" }
        };
    }
    
    void SetupLanguageOptions()
    {
        if (LanguageManager.Instance == null)
        {
            Debug.LogError("LanguageManager not found!");
            return;
        }
        
        availableLanguages = LanguageManager.Instance.GetSupportedLanguages();
        
        if (dropdown != null)
        {
            dropdown.ClearOptions();
            List<TMP_Dropdown.OptionData> options = new List<TMP_Dropdown.OptionData>();
            
            for (int i = 0; i < availableLanguages.Count; i++)
            {
                SystemLanguage lang = availableLanguages[i];
                string displayName = GetDisplayName(lang);
                
                TMP_Dropdown.OptionData option = new TMP_Dropdown.OptionData();
                option.text = displayName;
                
                if (showFlags && languageFlags != null && i < languageFlags.Length)
                {
                    option.image = languageFlags[i];
                }
                
                options.Add(option);
            }
            
            dropdown.AddOptions(options);
            
            // Set current selection
            SystemLanguage current = LanguageManager.Instance.GetCurrentLanguage();
            int currentIndex = availableLanguages.IndexOf(current);
            if (currentIndex >= 0)
            {
                dropdown.SetValueWithoutNotify(currentIndex);
            }
        }
    }
    
    string GetDisplayName(SystemLanguage language)
    {
        if (showNativeNames && nativeNames.ContainsKey(language))
        {
            return nativeNames[language];
        }
        return language.ToString();
    }
    
    void OnDropdownChanged(int index)
    {
        if (index < 0 || index >= availableLanguages.Count)
            return;
        
        SystemLanguage selectedLanguage = availableLanguages[index];
        
        if (updateImmediately)
        {
            LanguageManager.Instance.SetLanguage(selectedLanguage, rememberSelection);
        }
    }
    
    void OnCycleButtonClicked()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.CycleLanguage();
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        UpdateCurrentLanguageDisplay();
        
        // Update dropdown selection
        if (dropdown != null && availableLanguages != null)
        {
            int index = availableLanguages.IndexOf(newLanguage);
            if (index >= 0)
            {
                dropdown.SetValueWithoutNotify(index);
            }
        }
    }
    
    void UpdateCurrentLanguageDisplay()
    {
        if (currentLanguageText != null && LanguageManager.Instance != null)
        {
            SystemLanguage current = LanguageManager.Instance.GetCurrentLanguage();
            currentLanguageText.text = GetDisplayName(current);
        }
    }
    
    public void SetLanguageByIndex(int index)
    {
        if (index >= 0 && index < availableLanguages.Count)
        {
            LanguageManager.Instance.SetLanguage(availableLanguages[index], rememberSelection);
        }
    }
    
    public void RefreshOptions()
    {
        SetupLanguageOptions();
    }
    
    void OnDestroy()
    {
        if (dropdown != null)
        {
            dropdown.onValueChanged.RemoveListener(OnDropdownChanged);
        }
        
        if (cycleButton != null)
        {
            cycleButton.onClick.RemoveListener(OnCycleButtonClicked);
        }
        
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.RemoveListener(OnLanguageChanged);
        }
    }
}

/*
USAGE EXAMPLE:

1. Dropdown Setup:
   - Add LanguageSwitcher to GameObject
   - Assign TMP_Dropdown reference
   - Dropdown will auto-populate with available languages

2. Cycle Button Setup:
   - Add LanguageSwitcher to GameObject
   - Assign Button reference
   - Button will cycle through languages on click

3. Display Current Language:
   - Assign TextMeshProUGUI reference
   - Text will update automatically when language changes

4. With Flags:
   - Set showFlags = true
   - Assign flag sprites in languageFlags array
   - Order must match LanguageManager.supportedLanguages

5. Custom Display:
   - Set showNativeNames = true for native language names
   - Set showNativeNames = false for English names
*/
