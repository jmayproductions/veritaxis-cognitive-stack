"""
Asset Localization Generators for Unity Localization
"""


class AssetLocalizationGenerator:
    """Generates Unity asset localization systems"""
    
    @staticmethod
    def generate_localized_asset():
        """Generate LocalizedAsset - Generic asset localization"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_localized_audio():
        """Generate LocalizedAudio - Audio clip localization"""
        return """using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Localized Audio - Audio clip localization with AudioSource integration
/// Automatically swaps audio clips based on current language
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class LocalizedAudio : MonoBehaviour
{
    [Header("Audio Key")]
    public string audioKey;
    
    [Header("Settings")]
    public bool playOnLanguageChange = false;
    public bool loadFromResources = true;
    public string resourcesPath = "Localization/Audio/";
    
    [Header("Manual Clips")]
    public AudioClipLanguageMap[] manualClips;
    
    [Header("Fallback")]
    public AudioClip fallbackClip;
    
    private AudioSource audioSource;
    private Dictionary<SystemLanguage, AudioClip> clipMap;
    
    void Awake()
    {
        audioSource = GetComponent<AudioSource>();
        BuildClipMap();
    }
    
    void OnEnable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.AddListener(OnLanguageChanged);
        }
        
        LoadLocalizedAudio();
    }
    
    void OnDisable()
    {
        if (LanguageManager.Instance != null)
        {
            LanguageManager.Instance.OnLanguageChanged.RemoveListener(OnLanguageChanged);
        }
    }
    
    void BuildClipMap()
    {
        clipMap = new Dictionary<SystemLanguage, AudioClip>();
        
        if (manualClips != null)
        {
            foreach (var mapping in manualClips)
            {
                if (mapping.clip != null)
                {
                    clipMap[mapping.language] = mapping.clip;
                }
            }
        }
    }
    
    public void SetAudioKey(string key)
    {
        audioKey = key;
        LoadLocalizedAudio();
    }
    
    void LoadLocalizedAudio()
    {
        if (string.IsNullOrEmpty(audioKey) && clipMap.Count == 0)
        {
            SetAudioClip(fallbackClip);
            return;
        }
        
        SystemLanguage currentLang = SystemLanguage.English;
        if (LanguageManager.Instance != null)
        {
            currentLang = LanguageManager.Instance.GetCurrentLanguage();
        }
        
        AudioClip clip = GetClipForLanguage(currentLang);
        
        if (clip != null)
        {
            SetAudioClip(clip);
        }
        else if (fallbackClip != null)
        {
            SetAudioClip(fallbackClip);
        }
        else
        {
            Debug.LogWarning($"No localized audio found for key: {audioKey}, language: {currentLang}");
        }
    }
    
    AudioClip GetClipForLanguage(SystemLanguage language)
    {
        // Check manual clips first
        if (clipMap.ContainsKey(language))
        {
            return clipMap[language];
        }
        
        // Try loading from Resources
        if (loadFromResources && !string.IsNullOrEmpty(audioKey))
        {
            string langCode = GetLanguageCode(language);
            string path = $"{resourcesPath}{langCode}/{audioKey}";
            
            AudioClip loadedClip = Resources.Load<AudioClip>(path);
            if (loadedClip != null)
            {
                return loadedClip;
            }
            
            // Try without language code (shared audio)
            path = $"{resourcesPath}{audioKey}";
            loadedClip = Resources.Load<AudioClip>(path);
            if (loadedClip != null)
            {
                return loadedClip;
            }
        }
        
        return null;
    }
    
    void SetAudioClip(AudioClip clip)
    {
        if (audioSource != null && clip != null)
        {
            bool wasPlaying = audioSource.isPlaying;
            audioSource.clip = clip;
            
            if (playOnLanguageChange && wasPlaying)
            {
                audioSource.Play();
            }
        }
    }
    
    void OnLanguageChanged(SystemLanguage newLanguage)
    {
        LoadLocalizedAudio();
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
    
    public void Play()
    {
        if (audioSource != null)
        {
            audioSource.Play();
        }
    }
    
    public AudioClip GetCurrentClip()
    {
        return audioSource?.clip;
    }
    
    public void AddClipForLanguage(SystemLanguage language, AudioClip clip)
    {
        if (clipMap == null)
        {
            clipMap = new Dictionary<SystemLanguage, AudioClip>();
        }
        clipMap[language] = clip;
    }
}

[System.Serializable]
public class AudioClipLanguageMap
{
    public SystemLanguage language;
    public AudioClip clip;
}

/*
USAGE EXAMPLE:

1. Resources-Based:
   - Add LocalizedAudio to GameObject with AudioSource
   - Set audioKey (e.g., "voiceover/intro")
   - Place audio files in Resources/Localization/Audio/{langCode}/voiceover/intro.wav

2. Manual Assignment:
   - Add LocalizedAudio to GameObject
   - Add entries to manualClips array
   - Assign AudioClip for each language

3. Folder Structure:
   Resources/
     Localization/
       Audio/
         en/
           voiceover/
             intro.wav
         es/
           voiceover/
             intro.wav

4. Runtime Control:
   LocalizedAudio localAudio = GetComponent<LocalizedAudio>();
   localAudio.SetAudioKey("voiceover/level_complete");
   localAudio.Play();

5. Voice Lines with Different Actors:
   - Each language can have completely different audio
   - Useful for narration, dialogue, voice acting
*/
"""
    
    @staticmethod
    def generate_localized_sprite():
        """Generate LocalizedSprite - Sprite/texture localization"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_all():
        """Generate all asset localization systems"""
        return {
            'LocalizedAsset.cs': AssetLocalizationGenerator.generate_localized_asset(),
            'LocalizedAudio.cs': AssetLocalizationGenerator.generate_localized_audio(),
            'LocalizedSprite.cs': AssetLocalizationGenerator.generate_localized_sprite()
        }
