using UnityEngine;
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
