"""
Unity Dialogue System Intelligence - Audio & Localization Generator
Module #175

Generates dialogue audio and localization systems.
"""


class DialogueAudioLocalizationGenerator:
    """Generator for dialogue audio and localization systems"""
    
    def generate_audio_manager(self) -> str:
        """Generate DialogueAudioManager for managing voice and sound effects"""
        return '''using UnityEngine;
using System.Collections;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Manages dialogue audio playback
    /// </summary>
    public class DialogueAudioManager : MonoBehaviour
    {
        public static DialogueAudioManager Instance { get; private set; }
        
        [Header("Audio Sources")]
        [SerializeField] private AudioSource voiceAudioSource;
        [SerializeField] private AudioSource sfxAudioSource;
        [SerializeField] private AudioSource musicAudioSource;
        
        [Header("Voice Settings")]
        [SerializeField] private float voiceVolume = 1f;
        [SerializeField] private bool enableVoiceActing = true;
        [SerializeField] private bool autoPlayVoiceLines = true;
        
        [Header("SFX Settings")]
        [SerializeField] private AudioClip dialogueOpenSound;
        [SerializeField] private AudioClip dialogueCloseSound;
        [SerializeField] private AudioClip choiceSelectSound;
        [SerializeField] private AudioClip typewriterSound;
        [SerializeField] private float sfxVolume = 0.8f;
        
        [Header("Music Settings")]
        [SerializeField] private bool lowerMusicDuringDialogue = true;
        [SerializeField] private float dialogueMusicVolume = 0.3f;
        [SerializeField] private float volumeFadeDuration = 1f;
        
        private float originalMusicVolume;
        private Coroutine musicFadeCoroutine;
        
        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
                InitializeAudioSources();
            }
            else
            {
                Destroy(gameObject);
            }
        }
        
        private void Start()
        {
            // Subscribe to conversation events
            if (ConversationManager.Instance != null)
            {
                ConversationManager.Instance.OnConversationStarted += OnConversationStarted;
                ConversationManager.Instance.OnConversationEnded += OnConversationEnded;
                ConversationManager.Instance.OnNodeEntered += OnNodeEntered;
                ConversationManager.Instance.OnChoiceSelected += OnChoiceSelected;
            }
        }
        
        private void OnDestroy()
        {
            if (ConversationManager.Instance != null)
            {
                ConversationManager.Instance.OnConversationStarted -= OnConversationStarted;
                ConversationManager.Instance.OnConversationEnded -= OnConversationEnded;
                ConversationManager.Instance.OnNodeEntered -= OnNodeEntered;
                ConversationManager.Instance.OnChoiceSelected -= OnChoiceSelected;
            }
        }
        
        /// <summary>
        /// Initialize audio sources if not assigned
        /// </summary>
        private void InitializeAudioSources()
        {
            if (voiceAudioSource == null)
            {
                GameObject voiceObj = new GameObject("VoiceAudioSource");
                voiceObj.transform.SetParent(transform);
                voiceAudioSource = voiceObj.AddComponent<AudioSource>();
                voiceAudioSource.playOnAwake = false;
            }
            
            if (sfxAudioSource == null)
            {
                GameObject sfxObj = new GameObject("SFXAudioSource");
                sfxObj.transform.SetParent(transform);
                sfxAudioSource = sfxObj.AddComponent<AudioSource>();
                sfxAudioSource.playOnAwake = false;
            }
            
            voiceAudioSource.volume = voiceVolume;
            sfxAudioSource.volume = sfxVolume;
        }
        
        private void OnConversationStarted(DialogueData dialogue)
        {
            // Play dialogue open sound
            PlaySFX(dialogueOpenSound);
            
            // Lower music if enabled
            if (lowerMusicDuringDialogue && musicAudioSource != null)
            {
                originalMusicVolume = musicAudioSource.volume;
                FadeMusicVolume(dialogueMusicVolume);
            }
        }
        
        private void OnConversationEnded(DialogueData dialogue)
        {
            // Play dialogue close sound
            PlaySFX(dialogueCloseSound);
            
            // Stop voice if playing
            StopVoice();
            
            // Restore music volume
            if (lowerMusicDuringDialogue && musicAudioSource != null)
            {
                FadeMusicVolume(originalMusicVolume);
            }
        }
        
        private void OnNodeEntered(DialogueNode node)
        {
            // Auto-play voice line if enabled
            if (autoPlayVoiceLines && node.voiceClip != null)
            {
                PlayVoiceLine(node.voiceClip);
            }
        }
        
        private void OnChoiceSelected(DialogueChoice choice)
        {
            // Play choice select sound
            PlaySFX(choiceSelectSound);
        }
        
        /// <summary>
        /// Play a voice line
        /// </summary>
        public void PlayVoiceLine(AudioClip clip)
        {
            if (!enableVoiceActing || clip == null || voiceAudioSource == null)
            {
                return;
            }
            
            voiceAudioSource.clip = clip;
            voiceAudioSource.Play();
        }
        
        /// <summary>
        /// Stop voice playback
        /// </summary>
        public void StopVoice()
        {
            if (voiceAudioSource != null && voiceAudioSource.isPlaying)
            {
                voiceAudioSource.Stop();
            }
        }
        
        /// <summary>
        /// Play a sound effect
        /// </summary>
        public void PlaySFX(AudioClip clip)
        {
            if (clip == null || sfxAudioSource == null)
            {
                return;
            }
            
            sfxAudioSource.PlayOneShot(clip);
        }
        
        /// <summary>
        /// Play typewriter sound
        /// </summary>
        public void PlayTypewriterSound()
        {
            PlaySFX(typewriterSound);
        }
        
        /// <summary>
        /// Fade music volume
        /// </summary>
        private void FadeMusicVolume(float targetVolume)
        {
            if (musicFadeCoroutine != null)
            {
                StopCoroutine(musicFadeCoroutine);
            }
            
            musicFadeCoroutine = StartCoroutine(FadeMusicVolumeCoroutine(targetVolume));
        }
        
        /// <summary>
        /// Fade music volume coroutine
        /// </summary>
        private IEnumerator FadeMusicVolumeCoroutine(float targetVolume)
        {
            if (musicAudioSource == null) yield break;
            
            float startVolume = musicAudioSource.volume;
            float elapsed = 0f;
            
            while (elapsed < volumeFadeDuration)
            {
                elapsed += Time.unscaledDeltaTime; // Use unscaled time for paused games
                musicAudioSource.volume = Mathf.Lerp(startVolume, targetVolume, elapsed / volumeFadeDuration);
                yield return null;
            }
            
            musicAudioSource.volume = targetVolume;
            musicFadeCoroutine = null;
        }
        
        /// <summary>
        /// Set voice volume
        /// </summary>
        public void SetVoiceVolume(float volume)
        {
            voiceVolume = Mathf.Clamp01(volume);
            if (voiceAudioSource != null)
            {
                voiceAudioSource.volume = voiceVolume;
            }
        }
        
        /// <summary>
        /// Set SFX volume
        /// </summary>
        public void SetSFXVolume(float volume)
        {
            sfxVolume = Mathf.Clamp01(volume);
            if (sfxAudioSource != null)
            {
                sfxAudioSource.volume = sfxVolume;
            }
        }
        
        /// <summary>
        /// Enable or disable voice acting
        /// </summary>
        public void SetVoiceActingEnabled(bool enabled)
        {
            enableVoiceActing = enabled;
            
            if (!enabled)
            {
                StopVoice();
            }
        }
        
        /// <summary>
        /// Check if voice is currently playing
        /// </summary>
        public bool IsVoicePlaying()
        {
            return voiceAudioSource != null && voiceAudioSource.isPlaying;
        }
    }
}
'''
    
    def generate_localization_manager(self) -> str:
        """Generate LocalizationManager for multi-language support"""
        return '''using UnityEngine;
using System;
using System.Collections.Generic;

namespace Game.DialogueSystem
{
    /// <summary>
    /// Localized dialogue text
    /// </summary>
    [Serializable]
    public class LocalizedDialogue
    {
        public string dialogueId;
        public string languageCode; // "en", "es", "fr", "de", "ja", etc.
        public string speakerName;
        public string dialogueText;
        public AudioClip voiceClip;
    }
    
    /// <summary>
    /// Localized choice text
    /// </summary>
    [Serializable]
    public class LocalizedChoice
    {
        public string choiceId;
        public string languageCode;
        public string choiceText;
    }
    
    /// <summary>
    /// Language data
    /// </summary>
    [Serializable]
    public class LanguageData
    {
        public string languageCode;
        public string languageName;
        public bool isRightToLeft = false; // For languages like Arabic, Hebrew
        public Font customFont; // Optional custom font for this language
    }
    
    /// <summary>
    /// Manages dialogue localization for multiple languages
    /// </summary>
    public class LocalizationManager : MonoBehaviour
    {
        public static LocalizationManager Instance { get; private set; }
        
        [Header("Languages")]
        [SerializeField] private List<LanguageData> supportedLanguages = new List<LanguageData>();
        [SerializeField] private string defaultLanguage = "en";
        
        [Header("Localization Data")]
        [SerializeField] private List<LocalizedDialogue> localizedDialogues = new List<LocalizedDialogue>();
        [SerializeField] private List<LocalizedChoice> localizedChoices = new List<LocalizedChoice>();
        
        [Header("Settings")]
        [SerializeField] private bool autoDetectSystemLanguage = true;
        [SerializeField] private string saveKey = "SelectedLanguage";
        
        // Current language
        private string currentLanguage;
        
        // Lookup dictionaries for fast access
        private Dictionary<string, Dictionary<string, LocalizedDialogue>> dialogueLookup;
        private Dictionary<string, Dictionary<string, LocalizedChoice>> choiceLookup;
        
        // Events
        public event Action<string> OnLanguageChanged;
        
        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
                Initialize();
            }
            else
            {
                Destroy(gameObject);
            }
        }
        
        /// <summary>
        /// Initialize localization system
        /// </summary>
        private void Initialize()
        {
            // Build lookup dictionaries
            BuildLookupDictionaries();
            
            // Load saved language or detect system language
            if (PlayerPrefs.HasKey(saveKey))
            {
                string savedLanguage = PlayerPrefs.GetString(saveKey);
                SetLanguage(savedLanguage);
            }
            else if (autoDetectSystemLanguage)
            {
                string systemLanguage = DetectSystemLanguage();
                SetLanguage(systemLanguage);
            }
            else
            {
                SetLanguage(defaultLanguage);
            }
        }
        
        /// <summary>
        /// Build lookup dictionaries for fast access
        /// </summary>
        private void BuildLookupDictionaries()
        {
            // Build dialogue lookup: [dialogueId][languageCode] = LocalizedDialogue
            dialogueLookup = new Dictionary<string, Dictionary<string, LocalizedDialogue>>();
            foreach (var dialogue in localizedDialogues)
            {
                if (!dialogueLookup.ContainsKey(dialogue.dialogueId))
                {
                    dialogueLookup[dialogue.dialogueId] = new Dictionary<string, LocalizedDialogue>();
                }
                
                dialogueLookup[dialogue.dialogueId][dialogue.languageCode] = dialogue;
            }
            
            // Build choice lookup: [choiceId][languageCode] = LocalizedChoice
            choiceLookup = new Dictionary<string, Dictionary<string, LocalizedChoice>>();
            foreach (var choice in localizedChoices)
            {
                if (!choiceLookup.ContainsKey(choice.choiceId))
                {
                    choiceLookup[choice.choiceId] = new Dictionary<string, LocalizedChoice>();
                }
                
                choiceLookup[choice.choiceId][choice.languageCode] = choice;
            }
        }
        
        /// <summary>
        /// Detect system language
        /// </summary>
        private string DetectSystemLanguage()
        {
            SystemLanguage systemLanguage = Application.systemLanguage;
            
            // Map system language to language code
            string languageCode = systemLanguage switch
            {
                SystemLanguage.English => "en",
                SystemLanguage.Spanish => "es",
                SystemLanguage.French => "fr",
                SystemLanguage.German => "de",
                SystemLanguage.Italian => "it",
                SystemLanguage.Japanese => "ja",
                SystemLanguage.Korean => "ko",
                SystemLanguage.Chinese => "zh",
                SystemLanguage.ChineseSimplified => "zh-CN",
                SystemLanguage.ChineseTraditional => "zh-TW",
                SystemLanguage.Russian => "ru",
                SystemLanguage.Portuguese => "pt",
                SystemLanguage.Arabic => "ar",
                _ => defaultLanguage
            };
            
            // Check if language is supported
            if (!IsLanguageSupported(languageCode))
            {
                languageCode = defaultLanguage;
            }
            
            return languageCode;
        }
        
        /// <summary>
        /// Set current language
        /// </summary>
        public void SetLanguage(string languageCode)
        {
            if (!IsLanguageSupported(languageCode))
            {
                Debug.LogWarning($"Language not supported: {languageCode}. Using default: {defaultLanguage}");
                languageCode = defaultLanguage;
            }
            
            currentLanguage = languageCode;
            
            // Save language preference
            PlayerPrefs.SetString(saveKey, languageCode);
            PlayerPrefs.Save();
            
            OnLanguageChanged?.Invoke(languageCode);
            
            Debug.Log($"Language set to: {languageCode}");
        }
        
        /// <summary>
        /// Get current language
        /// </summary>
        public string GetCurrentLanguage()
        {
            return currentLanguage;
        }
        
        /// <summary>
        /// Get localized dialogue
        /// </summary>
        public LocalizedDialogue GetLocalizedDialogue(string dialogueId, string languageCode = null)
        {
            string lang = languageCode ?? currentLanguage;
            
            if (dialogueLookup.ContainsKey(dialogueId) && dialogueLookup[dialogueId].ContainsKey(lang))
            {
                return dialogueLookup[dialogueId][lang];
            }
            
            // Fallback to default language
            if (lang != defaultLanguage && dialogueLookup.ContainsKey(dialogueId) && dialogueLookup[dialogueId].ContainsKey(defaultLanguage))
            {
                Debug.LogWarning($"Dialogue '{dialogueId}' not found for language '{lang}'. Using default language.");
                return dialogueLookup[dialogueId][defaultLanguage];
            }
            
            return null;
        }
        
        /// <summary>
        /// Get localized choice
        /// </summary>
        public LocalizedChoice GetLocalizedChoice(string choiceId, string languageCode = null)
        {
            string lang = languageCode ?? currentLanguage;
            
            if (choiceLookup.ContainsKey(choiceId) && choiceLookup[choiceId].ContainsKey(lang))
            {
                return choiceLookup[choiceId][lang];
            }
            
            // Fallback to default language
            if (lang != defaultLanguage && choiceLookup.ContainsKey(choiceId) && choiceLookup[choiceId].ContainsKey(defaultLanguage))
            {
                Debug.LogWarning($"Choice '{choiceId}' not found for language '{lang}'. Using default language.");
                return choiceLookup[choiceId][defaultLanguage];
            }
            
            return null;
        }
        
        /// <summary>
        /// Get localized dialogue text
        /// </summary>
        public string GetDialogueText(string dialogueId, string fallbackText = "")
        {
            LocalizedDialogue localized = GetLocalizedDialogue(dialogueId);
            return localized != null ? localized.dialogueText : fallbackText;
        }
        
        /// <summary>
        /// Get localized choice text
        /// </summary>
        public string GetChoiceText(string choiceId, string fallbackText = "")
        {
            LocalizedChoice localized = GetLocalizedChoice(choiceId);
            return localized != null ? localized.choiceText : fallbackText;
        }
        
        /// <summary>
        /// Check if language is supported
        /// </summary>
        public bool IsLanguageSupported(string languageCode)
        {
            return supportedLanguages.Exists(lang => lang.languageCode == languageCode);
        }
        
        /// <summary>
        /// Get supported languages
        /// </summary>
        public List<LanguageData> GetSupportedLanguages()
        {
            return new List<LanguageData>(supportedLanguages);
        }
        
        /// <summary>
        /// Get language data
        /// </summary>
        public LanguageData GetLanguageData(string languageCode)
        {
            return supportedLanguages.Find(lang => lang.languageCode == languageCode);
        }
        
        /// <summary>
        /// Check if current language is right-to-left
        /// </summary>
        public bool IsCurrentLanguageRTL()
        {
            LanguageData lang = GetLanguageData(currentLanguage);
            return lang != null && lang.isRightToLeft;
        }
        
        /// <summary>
        /// Add localized dialogue
        /// </summary>
        public void AddLocalizedDialogue(LocalizedDialogue dialogue)
        {
            localizedDialogues.Add(dialogue);
            
            if (!dialogueLookup.ContainsKey(dialogue.dialogueId))
            {
                dialogueLookup[dialogue.dialogueId] = new Dictionary<string, LocalizedDialogue>();
            }
            
            dialogueLookup[dialogue.dialogueId][dialogue.languageCode] = dialogue;
        }
        
        /// <summary>
        /// Add localized choice
        /// </summary>
        public void AddLocalizedChoice(LocalizedChoice choice)
        {
            localizedChoices.Add(choice);
            
            if (!choiceLookup.ContainsKey(choice.choiceId))
            {
                choiceLookup[choice.choiceId] = new Dictionary<string, LocalizedChoice>();
            }
            
            choiceLookup[choice.choiceId][choice.languageCode] = choice;
        }
        
        /// <summary>
        /// Load localization data from JSON
        /// </summary>
        public void LoadLocalizationData(string jsonData)
        {
            // TODO: Implement JSON loading
            // Example: Load from Resources or external file
            Debug.Log("Loading localization data from JSON");
        }
    }
}
'''
    
    def generate_all_audio_localization_systems(self) -> dict:
        """Generate all audio and localization systems"""
        return {
            "DialogueAudioManager.cs": self.generate_audio_manager(),
            "LocalizationManager.cs": self.generate_localization_manager(),
        }
