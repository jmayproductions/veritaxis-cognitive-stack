using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Localized Asset - Generic asset localization system
/// Supports any UnityEngine.Object type (sprites, prefabs, materials, etc.)
/// </summary>
public class LocalizedAsset : MonoBehaviour
{
    [Header("Asset Key")]
    [Tooltip("Key to look up localized asset")]
    public string assetKey;
    
    [Header("Asset Reference")]
    public Object targetObject;
    public bool autoApplyOnLanguageChange = true;
    
    [Header("Fallback")]
    public Object fallbackAsset;
    
    private Object currentAsset;
    
    void OnEnable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
        
        LoadLocalizedAsset();
    }
    
    void OnDisable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.RemoveListener(OnLanguageChanged);
        }
    }
    
    public void SetKey(string key)
    {
        assetKey = key;
        LoadLocalizedAsset();
    }
    
    void LoadLocalizedAsset()
    {
        if (string.IsNullOrEmpty(assetKey))
        {
            currentAsset = fallbackAsset;
            ApplyAsset(currentAsset);
            return;
        }
        
        SystemLanguage currentLang = SystemLanguage.English;
        if (LanguageManager.Instance != null)
        {
            currentLang = LanguageManager.Instance.GetCurrentLanguage();
        }
        
        // Try to load from Resources
        string langCode = GetLanguageCode(currentLang);
        string resourcePath = $"Localization/{langCode}/{assetKey}";
        
        Object loadedAsset = Resources.Load(resourcePath);
        
        if (loadedAsset != null)
        {
            currentAsset = loadedAsset;
            ApplyAsset(currentAsset);
        }
        else
        {
            // Try fallback
            if (fallbackAsset != null)
            {
                currentAsset = fallbackAsset;
                ApplyAsset(currentAsset);
            }
            else
            {
                Debug.LogWarning($"Could not load localized asset: {resourcePath}");
            }
        }
    }
    
    void ApplyAsset(Object asset)
    {
        if (targetObject != null)
        {
            // This is a placeholder - specific components should override
            Debug.Log($"Loaded localized asset: {asset?.name}");
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        if (autoApplyOnLanguageChange)
        {
            LoadLocalizedAsset();
        }
    }
    
    string GetLanguageCode(SystemLanguage language)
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
            default: return "en";
        }
    }
    
    public Object GetCurrentAsset()
    {
        return currentAsset;
    }
    
    public T GetCurrentAsset<T>() where T : Object
    {
        return currentAsset as T;
    }
}

/*
USAGE EXAMPLE:

1. Basic Setup:
   - Add LocalizedAsset to GameObject
   - Set assetKey (e.g., "ui/button_icon")
   - Place assets in Resources/Localization/{langCode}/ui/button_icon

2. Folder Structure:
   Resources/
     Localization/
       en/
         ui/
           button_icon.png
       es/
         ui/
           button_icon.png

3. Runtime Access:
   LocalizedAsset localAsset = GetComponent<LocalizedAsset>();
   Sprite sprite = localAsset.GetCurrentAsset<Sprite>();

4. Dynamic Key Change:
   localAsset.SetKey("ui/new_icon");
*/
