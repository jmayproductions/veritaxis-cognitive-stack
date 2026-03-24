using UnityEngine;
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
