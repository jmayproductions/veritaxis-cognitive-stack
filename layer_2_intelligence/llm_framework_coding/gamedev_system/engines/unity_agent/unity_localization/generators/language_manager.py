"""
Language Manager Generators for Unity Localization
"""


class LanguageManagerGenerator:
    """Generates Unity language management systems"""
    
    @staticmethod
    def generate_language_manager():
        """Generate LanguageManager - Main language switching and management"""
        return """using UnityEngine;
using System.Collections.Generic;
using System.Linq;
using System;

/// <summary>
/// Language Manager - Main language switching and management system
/// Handles current language state and notifies all localized components
/// </summary>
public class LanguageManager : MonoBehaviour
{
    [Header("Configuration")]
    public List<SystemLanguage> supportedLanguages = new List<SystemLanguage> 
    { 
        SystemLanguage.English, 
        SystemLanguage.Spanish, 
        SystemLanguage.French,
        SystemLanguage.German,
        SystemLanguage.Japanese,
        SystemLanguage.Chinese
    };
    
    public SystemLanguage defaultLanguage = SystemLanguage.English;
    public bool autoDetectLanguage = true;
    public string languagePrefsKey = "SelectedLanguage";
    
    [Header("Events")]
    public UnityEngine.Events.UnityEvent<SystemLanguage> OnLanguageChanged;
    
    private static LanguageManager instance;
    private SystemLanguage currentLanguage;
    
    public static LanguageManager Instance
    {
        get
        {
            if (instance == null)
            {
                instance = FindObjectOfType<LanguageManager>();
                if (instance == null)
                {
                    GameObject go = new GameObject("LanguageManager");
                    instance = go.AddComponent<LanguageManager>();
                }
            }
            return instance;
        }
    }
    
    void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }
        
        instance = this;
        DontDestroyOnLoad(gameObject);
        
        InitializeLanguage();
    }
    
    void InitializeLanguage()
    {
        // Check for saved language preference
        if (PlayerPrefs.HasKey(languagePrefsKey))
        {
            string savedLang = PlayerPrefs.GetString(languagePrefsKey);
            if (Enum.TryParse(savedLang, out SystemLanguage lang))
            {
                SetLanguage(lang, false);
                return;
            }
        }
        
        // Auto-detect or use default
        if (autoDetectLanguage)
        {
            SystemLanguage detected = Application.systemLanguage;
            if (supportedLanguages.Contains(detected))
            {
                SetLanguage(detected, false);
                return;
            }
        }
        
        SetLanguage(defaultLanguage, false);
    }
    
    public void SetLanguage(SystemLanguage language, bool savePreference = true)
    {
        if (!supportedLanguages.Contains(language))
        {
            Debug.LogWarning($"Language {language} is not supported. Available: {string.Join(", ", supportedLanguages)}");
            return;
        }
        
        SystemLanguage previousLanguage = currentLanguage;
        currentLanguage = language;
        
        if (savePreference)
        {
            PlayerPrefs.SetString(languagePrefsKey, language.ToString());
            PlayerPrefs.Save();
        }
        
        Debug.Log($"Language changed: {previousLanguage} -> {currentLanguage}");
        OnLanguageChanged?.Invoke(currentLanguage);
    }
    
    public void SetLanguageByCode(string languageCode)
    {
        // Try to parse ISO codes (en, es, fr, etc.)
        SystemLanguage lang = ParseLanguageCode(languageCode);
        SetLanguage(lang);
    }
    
    public SystemLanguage GetCurrentLanguage()
    {
        return currentLanguage;
    }
    
    public string GetCurrentLanguageCode()
    {
        return GetLanguageCode(currentLanguage);
    }
    
    public bool IsLanguageSupported(SystemLanguage language)
    {
        return supportedLanguages.Contains(language);
    }
    
    public List<SystemLanguage> GetSupportedLanguages()
    {
        return new List<SystemLanguage>(supportedLanguages);
    }
    
    public void CycleLanguage()
    {
        int currentIndex = supportedLanguages.IndexOf(currentLanguage);
        int nextIndex = (currentIndex + 1) % supportedLanguages.Count;
        SetLanguage(supportedLanguages[nextIndex]);
    }
    
    private SystemLanguage ParseLanguageCode(string code)
    {
        code = code.ToLower();
        switch (code)
        {
            case "en": return SystemLanguage.English;
            case "es": return SystemLanguage.Spanish;
            case "fr": return SystemLanguage.French;
            case "de": return SystemLanguage.German;
            case "it": return SystemLanguage.Italian;
            case "ja": return SystemLanguage.Japanese;
            case "ko": return SystemLanguage.Korean;
            case "zh": case "cn": return SystemLanguage.Chinese;
            case "pt": return SystemLanguage.Portuguese;
            case "ru": return SystemLanguage.Russian;
            case "ar": return SystemLanguage.Arabic;
            default: 
                Debug.LogWarning($"Unknown language code: {code}");
                return defaultLanguage;
        }
    }
    
    private string GetLanguageCode(SystemLanguage language)
    {
        switch (language)
        {
            case SystemLanguage.English: return "en";
            case SystemLanguage.Spanish: return "es";
            case SystemLanguage.French: return "fr";
            case SystemLanguage.German: return "de";
            case SystemLanguage.Italian: return "it";
            case SystemLanguage.Japanese: return "ja";
            case SystemLanguage.Korean: return "ko";
            case SystemLanguage.Chinese: return "zh";
            case SystemLanguage.Portuguese: return "pt";
            case SystemLanguage.Russian: return "ru";
            case SystemLanguage.Arabic: return "ar";
            default: return "en";
        }
    }
}

/*
USAGE EXAMPLE:

// Get current language
SystemLanguage current = LanguageManager.Instance.GetCurrentLanguage();

// Change language
LanguageManager.Instance.SetLanguage(SystemLanguage.Spanish);

// Change language by code
LanguageManager.Instance.SetLanguageByCode("fr");

// Listen to language changes
LanguageManager.Instance.OnLanguageChanged.AddListener((lang) => {
    Debug.Log($"Language changed to: {lang}");
});

// Cycle through languages
LanguageManager.Instance.CycleLanguage();
*/
"""
    
    @staticmethod
    def generate_language_detector():
        """Generate LanguageDetector - Auto-detect system language"""
        return """using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Language Detector - Auto-detect system language with fallback logic
/// Detects user's preferred language from system settings
/// </summary>
public class LanguageDetector : MonoBehaviour
{
    [Header("Settings")]
    public bool detectOnStart = true;
    public bool useSystemLanguage = true;
    public bool useBrowserLanguage = true; // For WebGL builds
    
    [Header("Fallback Order")]
    public List<SystemLanguage> fallbackChain = new List<SystemLanguage>
    {
        SystemLanguage.English,
        SystemLanguage.Spanish,
        SystemLanguage.French
    };
    
    [Header("Debug")]
    public bool logDetection = true;
    
    private SystemLanguage detectedLanguage;
    
    void Start()
    {
        if (detectOnStart)
        {
            DetectAndApplyLanguage();
        }
    }
    
    public SystemLanguage DetectLanguage()
    {
        SystemLanguage detected = SystemLanguage.Unknown;
        
        // Try system language first
        if (useSystemLanguage)
        {
            detected = Application.systemLanguage;
            
            if (logDetection)
            {
                Debug.Log($"System language detected: {detected}");
            }
            
            if (detected != SystemLanguage.Unknown && IsSupported(detected))
            {
                detectedLanguage = detected;
                return detected;
            }
        }
        
        // Try browser language for WebGL
#if UNITY_WEBGL && !UNITY_EDITOR
        if (useBrowserLanguage)
        {
            detected = DetectBrowserLanguage();
            if (detected != SystemLanguage.Unknown && IsSupported(detected))
            {
                detectedLanguage = detected;
                return detected;
            }
        }
#endif
        
        // Use fallback chain
        foreach (var fallback in fallbackChain)
        {
            if (IsSupported(fallback))
            {
                if (logDetection)
                {
                    Debug.Log($"Using fallback language: {fallback}");
                }
                detectedLanguage = fallback;
                return fallback;
            }
        }
        
        // Last resort
        detectedLanguage = SystemLanguage.English;
        return detectedLanguage;
    }
    
    public void DetectAndApplyLanguage()
    {
        SystemLanguage detected = DetectLanguage();
        
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.SetLanguage(detected, true);
        }
        else
        {
            Debug.LogWarning("LanguageManager not found! Cannot apply detected language.");
        }
    }
    
    private bool IsSupported(SystemLanguage language)
    {
        if (LanguageManager.Instance == null)
            return false;
            
        return LanguageManager.Instance.IsLanguageSupported(language);
    }
    
#if UNITY_WEBGL && !UNITY_EDITOR
    private SystemLanguage DetectBrowserLanguage()
    {
        try
        {
            string browserLang = GetBrowserLanguage();
            return ParseBrowserLanguageCode(browserLang);
        }
        catch (System.Exception e)
        {
            Debug.LogWarning($"Failed to detect browser language: {e.Message}");
            return SystemLanguage.Unknown;
        }
    }
    
    [System.Runtime.InteropServices.DllImport("__Internal")]
    private static extern string GetBrowserLanguage();
    
    private SystemLanguage ParseBrowserLanguageCode(string code)
    {
        if (string.IsNullOrEmpty(code))
            return SystemLanguage.Unknown;
        
        code = code.ToLower().Substring(0, 2); // Get first 2 chars (en-US -> en)
        
        switch (code)
        {
            case "en": return SystemLanguage.English;
            case "es": return SystemLanguage.Spanish;
            case "fr": return SystemLanguage.French;
            case "de": return SystemLanguage.German;
            case "it": return SystemLanguage.Italian;
            case "ja": return SystemLanguage.Japanese;
            case "ko": return SystemLanguage.Korean;
            case "zh": return SystemLanguage.Chinese;
            case "pt": return SystemLanguage.Portuguese;
            case "ru": return SystemLanguage.Russian;
            default: return SystemLanguage.Unknown;
        }
    }
#else
    private SystemLanguage DetectBrowserLanguage()
    {
        return SystemLanguage.Unknown;
    }
#endif
    
    public SystemLanguage GetDetectedLanguage()
    {
        return detectedLanguage;
    }
    
    public void ForceDetection()
    {
        DetectAndApplyLanguage();
    }
}

/*
USAGE EXAMPLE:

// Auto-detect on start (default behavior)
// Add LanguageDetector component to scene

// Manual detection
LanguageDetector detector = GetComponent<LanguageDetector>();
SystemLanguage detected = detector.DetectLanguage();

// Force re-detection
detector.ForceDetection();

// Check what was detected
Debug.Log($"Detected language: {detector.GetDetectedLanguage()}");
*/

// For WebGL, add this to your HTML:
/*
<script>
mergeInto(LibraryManager.library, {
    GetBrowserLanguage: function() {
        var lang = navigator.language || navigator.userLanguage || 'en';
        var buffer = _malloc(lengthBytesUTF8(lang) + 1);
        stringToUTF8(lang, buffer, lengthBytesUTF8(lang) + 1);
        return buffer;
    }
});
</script>
*/
"""
    
    @staticmethod
    def generate_language_switcher():
        """Generate LanguageSwitcher - UI for language selection"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_all():
        """Generate all language manager systems"""
        return {
            'LanguageManager.cs': LanguageManagerGenerator.generate_language_manager(),
            'LanguageDetector.cs': LanguageManagerGenerator.generate_language_detector(),
            'LanguageSwitcher.cs': LanguageManagerGenerator.generate_language_switcher()
        }
