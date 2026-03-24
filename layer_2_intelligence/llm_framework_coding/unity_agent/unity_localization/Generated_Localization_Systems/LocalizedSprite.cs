using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

/// <summary>
/// Localized Sprite - Sprite/texture localization for UI and SpriteRenderer
/// Automatically updates sprites based on language for signs, UI elements, etc.
/// </summary>
public class LocalizedSprite : MonoBehaviour
{
    [Header("Sprite Key")]
    public string spriteKey;
    
    [Header("Target Component")]
    public SpriteRenderer spriteRenderer;
    public Image uiImage;
    public bool autoFindComponent = true;
    
    [Header("Settings")]
    public bool loadFromResources = true;
    public string resourcesPath = "Localization/Sprites/";
    public bool preserveNativeSize = false;
    
    [Header("Manual Sprites")]
    public SpriteLanguageMap[] manualSprites;
    
    [Header("Fallback")]
    public Sprite fallbackSprite;
    
    private Dictionary<SystemLanguage, Sprite> spriteMap;
    private Sprite currentSprite;
    
    void Awake()
    {
        if (autoFindComponent)
        {
            if (spriteRenderer == null)
                spriteRenderer = GetComponent<SpriteRenderer>();
            
            if (uiImage == null)
                uiImage = GetComponent<Image>();
        }
        
        BuildSpriteMap();
    }
    
    void OnEnable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
        
        LoadLocalizedSprite();
    }
    
    void OnDisable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.RemoveListener(OnLanguageChanged);
        }
    }
    
    void BuildSpriteMap()
    {
        spriteMap = new Dictionary<SystemLanguage, Sprite>();
        
        if (manualSprites != null)
        {
            foreach (var mapping in manualSprites)
            {
                if (mapping.sprite != null)
                {
                    spriteMap[mapping.language] = mapping.sprite;
                }
            }
        }
    }
    
    public void SetSpriteKey(string key)
    {
        spriteKey = key;
        LoadLocalizedSprite();
    }
    
    void LoadLocalizedSprite()
    {
        if (string.IsNullOrEmpty(spriteKey) && spriteMap.Count == 0)
        {
            SetSprite(fallbackSprite);
            return;
        }
        
        SystemLanguage currentLang = SystemLanguage.English;
        if (LanguageManager.Instance != null)
        {
            currentLang = LanguageManager.Instance.GetCurrentLanguage();
        }
        
        Sprite sprite = GetSpriteForLanguage(currentLang);
        
        if (sprite != null)
        {
            SetSprite(sprite);
        }
        else if (fallbackSprite != null)
        {
            SetSprite(fallbackSprite);
        }
        else
        {
            Debug.LogWarning($"No localized sprite found for key: {spriteKey}, language: {currentLang}");
        }
    }
    
    Sprite GetSpriteForLanguage(SystemLanguage language)
    {
        // Check manual sprites first
        if (spriteMap.ContainsKey(language))
        {
            return spriteMap[language];
        }
        
        // Try loading from Resources
        if (loadFromResources && !string.IsNullOrEmpty(spriteKey))
        {
            string langCode = GetLanguageCode(language);
            string path = $"{resourcesPath}{langCode}/{spriteKey}";
            
            Sprite loadedSprite = Resources.Load<Sprite>(path);
            if (loadedSprite != null)
            {
                return loadedSprite;
            }
            
            // Try as Texture2D and convert
            Texture2D tex = Resources.Load<Texture2D>(path);
            if (tex != null)
            {
                return Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f));
            }
        }
        
        return null;
    }
    
    void SetSprite(Sprite sprite)
    {
        if (sprite == null) return;
        
        currentSprite = sprite;
        
        if (spriteRenderer != null)
        {
            spriteRenderer.sprite = sprite;
        }
        
        if (uiImage != null)
        {
            uiImage.sprite = sprite;
            
            if (preserveNativeSize)
            {
                uiImage.SetNativeSize();
            }
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        LoadLocalizedSprite();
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
    
    public Sprite GetCurrentSprite()
    {
        return currentSprite;
    }
    
    public void AddSpriteForLanguage(SystemLanguage language, Sprite sprite)
    {
        if (spriteMap == null)
        {
            spriteMap = new Dictionary<SystemLanguage, Sprite>();
        }
        spriteMap[language] = sprite;
    }
}

[System.Serializable]
public class SpriteLanguageMap
{
    public SystemLanguage language;
    public Sprite sprite;
}

/*
USAGE EXAMPLE:

1. UI Image Localization:
   - Add LocalizedSprite to UI Image GameObject
   - Set spriteKey (e.g., "ui/logo")
   - Place sprites in Resources/Localization/Sprites/{langCode}/ui/logo.png

2. SpriteRenderer (Signs, Billboards):
   - Add LocalizedSprite to GameObject with SpriteRenderer
   - Set spriteKey (e.g., "signs/shop_sign")
   - Useful for in-game signs with text in different languages

3. Folder Structure:
   Resources/
     Localization/
       Sprites/
         en/
           ui/
             logo.png
           signs/
             shop_sign.png
         es/
           ui/
             logo.png
           signs/
             shop_sign.png

4. Manual Assignment:
   - Add entries to manualSprites array
   - Assign Sprite for each language
   - Good for small sets of images

5. Common Use Cases:
   - Logo variations per region
   - Tutorial images with text
   - Signs and posters in game world
   - UI buttons with text in graphics
   - Screenshots or promotional images

6. Runtime Control:
   LocalizedSprite localSprite = GetComponent<LocalizedSprite>();
   localSprite.SetSpriteKey("ui/new_banner");
*/
