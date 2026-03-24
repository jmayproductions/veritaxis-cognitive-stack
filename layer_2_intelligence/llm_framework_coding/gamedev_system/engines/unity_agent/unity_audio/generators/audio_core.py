"""
Unity Audio System - Core Audio Generator
Module #182

Generates core audio management systems.
"""


class AudioCoreGenerator:
    """Generator for core audio systems"""
    
    def generate_audio_manager(self) -> str:
        """
        Generate Audio Manager
        
        Central audio management system
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Audio Manager - Central audio management
/// Part of Module #182: Unity Audio System
/// </summary>
public class AudioManager : MonoBehaviour
{
    private static AudioManager instance;
    public static AudioManager Instance => instance;
    
    [Header("Audio Settings")]
    [SerializeField] private int maxAudioSources = 32;
    [SerializeField] private float masterVolume = 1f;
    [SerializeField] private float sfxVolume = 1f;
    [SerializeField] private float musicVolume = 1f;
    [SerializeField] private float voiceVolume = 1f;
    
    [Header("Pooling")]
    [SerializeField] private bool usePooling = true;
    [SerializeField] private int initialPoolSize = 16;
    
    [Header("Audio Clips")]
    [SerializeField] private List<AudioClipData> audioClips = new List<AudioClipData>();
    
    private Dictionary<string, AudioClip> clipDictionary;
    private List<AudioSource> audioSourcePool;
    private List<AudioSource> activeAudioSources;
    private Dictionary<string, float> lastPlayTimes;
    
    [System.Serializable]
    public class AudioClipData
    {
        public string clipName;
        public AudioClip clip;
        public AudioCategory category = AudioCategory.SFX;
        public float volume = 1f;
        public float pitch = 1f;
        public bool loop = false;
        public float minDistance = 1f;
        public float maxDistance = 500f;
        public float spatialBlend = 0f;
    }
    
    public enum AudioCategory
    {
        SFX,
        Music,
        Voice,
        Ambient,
        UI
    }
    
    private void Awake()
    {
        if (instance == null)
        {
            instance = this;
            DontDestroyOnLoad(gameObject);
            Initialize();
        }
        else
        {
            Destroy(gameObject);
        }
    }
    
    private void Initialize()
    {
        clipDictionary = new Dictionary<string, AudioClip>();
        audioSourcePool = new List<AudioSource>();
        activeAudioSources = new List<AudioSource>();
        lastPlayTimes = new Dictionary<string, float>();
        
        // Build clip dictionary
        foreach (var clipData in audioClips)
        {
            if (clipData.clip != null)
            {
                clipDictionary[clipData.clipName] = clipData.clip;
            }
        }
        
        // Create initial pool
        if (usePooling)
        {
            for (int i = 0; i < initialPoolSize; i++)
            {
                CreateAudioSource();
            }
        }
    }
    
    private void Update()
    {
        // Clean up finished audio sources
        for (int i = activeAudioSources.Count - 1; i >= 0; i--)
        {
            AudioSource source = activeAudioSources[i];
            if (source != null && !source.isPlaying && !source.loop)
            {
                ReturnToPool(source);
                activeAudioSources.RemoveAt(i);
            }
        }
    }
    
    /// <summary>
    /// Create audio source
    /// </summary>
    private AudioSource CreateAudioSource()
    {
        GameObject sourceObj = new GameObject("AudioSource_Pooled");
        sourceObj.transform.SetParent(transform);
        AudioSource source = sourceObj.AddComponent<AudioSource>();
        source.playOnAwake = false;
        audioSourcePool.Add(source);
        return source;
    }
    
    /// <summary>
    /// Get audio source from pool
    /// </summary>
    private AudioSource GetAudioSource()
    {
        AudioSource source = null;
        
        if (usePooling && audioSourcePool.Count > 0)
        {
            source = audioSourcePool[0];
            audioSourcePool.RemoveAt(0);
        }
        else if (activeAudioSources.Count < maxAudioSources)
        {
            source = CreateAudioSource();
        }
        
        if (source != null)
        {
            activeAudioSources.Add(source);
        }
        
        return source;
    }
    
    /// <summary>
    /// Return audio source to pool
    /// </summary>
    private void ReturnToPool(AudioSource source)
    {
        if (source != null && usePooling)
        {
            source.Stop();
            source.clip = null;
            source.loop = false;
            source.transform.position = transform.position;
            audioSourcePool.Add(source);
        }
    }
    
    /// <summary>
    /// Play audio clip
    /// </summary>
    public AudioSource PlayClip(string clipName, Vector3 position = default, float volumeMultiplier = 1f)
    {
        if (!clipDictionary.ContainsKey(clipName))
        {
            Debug.LogWarning($"[Audio] Clip not found: {clipName}");
            return null;
        }
        
        AudioClip clip = clipDictionary[clipName];
        AudioClipData clipData = audioClips.FirstOrDefault(c => c.clipName == clipName);
        
        if (clipData == null)
        {
            return PlayClipDirect(clip, position, volumeMultiplier);
        }
        
        // Check for spam prevention
        if (lastPlayTimes.ContainsKey(clipName))
        {
            if (Time.time - lastPlayTimes[clipName] < 0.05f)
            {
                return null; // Prevent spam
            }
        }
        lastPlayTimes[clipName] = Time.time;
        
        AudioSource source = GetAudioSource();
        if (source == null)
        {
            Debug.LogWarning("[Audio] No available audio sources");
            return null;
        }
        
        // Configure audio source
        source.clip = clip;
        source.volume = GetCategoryVolume(clipData.category) * clipData.volume * volumeMultiplier * masterVolume;
        source.pitch = clipData.pitch;
        source.loop = clipData.loop;
        source.spatialBlend = clipData.spatialBlend;
        source.minDistance = clipData.minDistance;
        source.maxDistance = clipData.maxDistance;
        
        if (position != default)
        {
            source.transform.position = position;
        }
        
        source.Play();
        
        return source;
    }
    
    /// <summary>
    /// Play clip directly
    /// </summary>
    public AudioSource PlayClipDirect(AudioClip clip, Vector3 position = default, float volume = 1f)
    {
        if (clip == null)
        {
            return null;
        }
        
        AudioSource source = GetAudioSource();
        if (source == null)
        {
            return null;
        }
        
        source.clip = clip;
        source.volume = volume * masterVolume;
        source.spatialBlend = 0f;
        
        if (position != default)
        {
            source.transform.position = position;
        }
        
        source.Play();
        
        return source;
    }
    
    /// <summary>
    /// Play one shot
    /// </summary>
    public void PlayOneShot(string clipName, Vector3 position = default, float volumeMultiplier = 1f)
    {
        if (!clipDictionary.ContainsKey(clipName))
        {
            return;
        }
        
        AudioClip clip = clipDictionary[clipName];
        AudioClipData clipData = audioClips.FirstOrDefault(c => c.clipName == clipName);
        
        if (clipData != null)
        {
            float volume = GetCategoryVolume(clipData.category) * clipData.volume * volumeMultiplier * masterVolume;
            AudioSource.PlayClipAtPoint(clip, position == default ? Camera.main.transform.position : position, volume);
        }
        else
        {
            AudioSource.PlayClipAtPoint(clip, position == default ? Camera.main.transform.position : position, masterVolume);
        }
    }
    
    /// <summary>
    /// Stop clip
    /// </summary>
    public void StopClip(string clipName)
    {
        foreach (var source in activeAudioSources.ToList())
        {
            if (source != null && source.clip != null && source.clip.name == clipName)
            {
                source.Stop();
                ReturnToPool(source);
                activeAudioSources.Remove(source);
            }
        }
    }
    
    /// <summary>
    /// Stop all clips
    /// </summary>
    public void StopAllClips(AudioCategory? category = null)
    {
        foreach (var source in activeAudioSources.ToList())
        {
            if (source != null)
            {
                if (category.HasValue)
                {
                    AudioClipData clipData = audioClips.FirstOrDefault(c => c.clip == source.clip);
                    if (clipData != null && clipData.category == category.Value)
                    {
                        source.Stop();
                        ReturnToPool(source);
                        activeAudioSources.Remove(source);
                    }
                }
                else
                {
                    source.Stop();
                    ReturnToPool(source);
                }
            }
        }
        
        if (!category.HasValue)
        {
            activeAudioSources.Clear();
        }
    }
    
    /// <summary>
    /// Fade volume
    /// </summary>
    public void FadeVolume(AudioSource source, float targetVolume, float duration)
    {
        if (source != null)
        {
            StartCoroutine(FadeVolumeCoroutine(source, targetVolume, duration));
        }
    }
    
    private System.Collections.IEnumerator FadeVolumeCoroutine(AudioSource source, float targetVolume, float duration)
    {
        float startVolume = source.volume;
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            source.volume = Mathf.Lerp(startVolume, targetVolume, elapsed / duration);
            yield return null;
        }
        
        source.volume = targetVolume;
    }
    
    /// <summary>
    /// Get category volume
    /// </summary>
    private float GetCategoryVolume(AudioCategory category)
    {
        switch (category)
        {
            case AudioCategory.SFX:
                return sfxVolume;
            case AudioCategory.Music:
                return musicVolume;
            case AudioCategory.Voice:
                return voiceVolume;
            default:
                return 1f;
        }
    }
    
    /// <summary>
    /// Set master volume
    /// </summary>
    public void SetMasterVolume(float volume)
    {
        masterVolume = Mathf.Clamp01(volume);
        UpdateAllVolumes();
    }
    
    /// <summary>
    /// Set category volume
    /// </summary>
    public void SetCategoryVolume(AudioCategory category, float volume)
    {
        volume = Mathf.Clamp01(volume);
        
        switch (category)
        {
            case AudioCategory.SFX:
                sfxVolume = volume;
                break;
            case AudioCategory.Music:
                musicVolume = volume;
                break;
            case AudioCategory.Voice:
                voiceVolume = volume;
                break;
        }
        
        UpdateAllVolumes();
    }
    
    /// <summary>
    /// Update all volumes
    /// </summary>
    private void UpdateAllVolumes()
    {
        foreach (var source in activeAudioSources)
        {
            if (source != null && source.clip != null)
            {
                AudioClipData clipData = audioClips.FirstOrDefault(c => c.clip == source.clip);
                if (clipData != null)
                {
                    source.volume = GetCategoryVolume(clipData.category) * clipData.volume * masterVolume;
                }
            }
        }
    }
    
    /// <summary>
    /// Register clip
    /// </summary>
    public void RegisterClip(string name, AudioClip clip, AudioCategory category = AudioCategory.SFX)
    {
        if (clip != null && !clipDictionary.ContainsKey(name))
        {
            clipDictionary[name] = clip;
            
            AudioClipData clipData = new AudioClipData
            {
                clipName = name,
                clip = clip,
                category = category
            };
            
            audioClips.Add(clipData);
        }
    }
    
    /// <summary>
    /// Get active sources count
    /// </summary>
    public int GetActiveSourcesCount() => activeAudioSources.Count;
    
    /// <summary>
    /// Get pool size
    /// </summary>
    public int GetPoolSize() => audioSourcePool.Count;
}
'''
    
    def generate_sound_effect_player(self) -> str:
        """
        Generate Sound Effect Player
        
        Advanced sound effect playback system
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Sound Effect Player - Advanced SFX playback
/// Part of Module #182: Unity Audio System
/// </summary>
public class SoundEffectPlayer : MonoBehaviour
{
    [Header("Sound Effect Settings")]
    [SerializeField] private List<SoundEffect> soundEffects = new List<SoundEffect>();
    [SerializeField] private bool randomizePitch = false;
    [SerializeField] private float pitchVariation = 0.1f;
    
    [Header("Randomization")]
    [SerializeField] private bool useRandomClips = true;
    [SerializeField] private float minTimeBetweenSounds = 0.1f;
    
    [Header("Distance Settings")]
    [SerializeField] private bool useDistanceFiltering = false;
    [SerializeField] private float maxAudibleDistance = 50f;
    
    private Dictionary<string, SoundEffect> effectDictionary;
    private Dictionary<string, float> lastPlayTimes;
    private Transform listenerTransform;
    
    [System.Serializable]
    public class SoundEffect
    {
        public string effectName;
        public List<AudioClip> clips = new List<AudioClip>();
        public float volume = 1f;
        public float pitchMin = 0.9f;
        public float pitchMax = 1.1f;
        public bool spatialize = false;
        public float minDistance = 1f;
        public float maxDistance = 50f;
        public SoundEffectType type = SoundEffectType.OneShot;
        public float cooldown = 0f;
        public int maxSimultaneous = 5;
    }
    
    public enum SoundEffectType
    {
        OneShot,
        Looping,
        Sequential
    }
    
    private void Awake()
    {
        Initialize();
    }
    
    private void Start()
    {
        listenerTransform = Camera.main?.transform;
    }
    
    private void Initialize()
    {
        effectDictionary = new Dictionary<string, SoundEffect>();
        lastPlayTimes = new Dictionary<string, float>();
        
        foreach (var effect in soundEffects)
        {
            if (!string.IsNullOrEmpty(effect.effectName))
            {
                effectDictionary[effect.effectName] = effect;
            }
        }
    }
    
    /// <summary>
    /// Play sound effect
    /// </summary>
    public AudioSource PlaySoundEffect(string effectName, Vector3 position = default, float volumeMultiplier = 1f)
    {
        if (!effectDictionary.ContainsKey(effectName))
        {
            Debug.LogWarning($"[SFX] Effect not found: {effectName}");
            return null;
        }
        
        SoundEffect effect = effectDictionary[effectName];
        
        // Check cooldown
        if (effect.cooldown > 0f)
        {
            if (lastPlayTimes.ContainsKey(effectName))
            {
                if (Time.time - lastPlayTimes[effectName] < effect.cooldown)
                {
                    return null; // Still on cooldown
                }
            }
            lastPlayTimes[effectName] = Time.time;
        }
        
        // Check distance
        if (useDistanceFiltering && position != default && listenerTransform != null)
        {
            float distance = Vector3.Distance(position, listenerTransform.position);
            if (distance > maxAudibleDistance)
            {
                return null; // Too far away
            }
        }
        
        // Get clip
        AudioClip clip = GetClipFromEffect(effect);
        if (clip == null)
        {
            return null;
        }
        
        // Calculate pitch
        float pitch = 1f;
        if (randomizePitch)
        {
            pitch = Random.Range(effect.pitchMin, effect.pitchMax);
        }
        
        // Play sound
        if (AudioManager.Instance != null)
        {
            AudioSource source = AudioManager.Instance.PlayClipDirect(clip, position, effect.volume * volumeMultiplier);
            
            if (source != null)
            {
                source.pitch = pitch;
                source.spatialBlend = effect.spatialize ? 1f : 0f;
                source.minDistance = effect.minDistance;
                source.maxDistance = effect.maxDistance;
                source.loop = effect.type == SoundEffectType.Looping;
                
                return source;
            }
        }
        
        return null;
    }
    
    /// <summary>
    /// Get clip from effect
    /// </summary>
    private AudioClip GetClipFromEffect(SoundEffect effect)
    {
        if (effect.clips.Count == 0)
        {
            return null;
        }
        
        if (effect.clips.Count == 1)
        {
            return effect.clips[0];
        }
        
        if (useRandomClips)
        {
            int randomIndex = Random.Range(0, effect.clips.Count);
            return effect.clips[randomIndex];
        }
        
        return effect.clips[0];
    }
    
    /// <summary>
    /// Play footstep
    /// </summary>
    public void PlayFootstep(Vector3 position, float volumeMultiplier = 1f)
    {
        PlaySoundEffect("footstep", position, volumeMultiplier);
    }
    
    /// <summary>
    /// Play impact
    /// </summary>
    public void PlayImpact(Vector3 position, float intensity = 1f)
    {
        PlaySoundEffect("impact", position, intensity);
    }
    
    /// <summary>
    /// Play explosion
    /// </summary>
    public void PlayExplosion(Vector3 position, float radius = 10f)
    {
        float volumeMultiplier = Mathf.Clamp01(radius / 10f);
        PlaySoundEffect("explosion", position, volumeMultiplier);
    }
    
    /// <summary>
    /// Play gunshot
    /// </summary>
    public void PlayGunshot(Vector3 position, string weaponType = "pistol")
    {
        PlaySoundEffect($"gunshot_{weaponType}", position);
    }
    
    /// <summary>
    /// Play at interval
    /// </summary>
    public void PlayAtInterval(string effectName, float interval)
    {
        StartCoroutine(PlayAtIntervalCoroutine(effectName, interval));
    }
    
    private System.Collections.IEnumerator PlayAtIntervalCoroutine(string effectName, float interval)
    {
        while (true)
        {
            PlaySoundEffect(effectName, transform.position);
            yield return new WaitForSeconds(interval);
        }
    }
    
    /// <summary>
    /// Stop effect
    /// </summary>
    public void StopEffect(string effectName)
    {
        if (AudioManager.Instance != null)
        {
            AudioManager.Instance.StopClip(effectName);
        }
    }
    
    /// <summary>
    /// Register sound effect
    /// </summary>
    public void RegisterSoundEffect(string name, AudioClip clip)
    {
        if (clip != null && !effectDictionary.ContainsKey(name))
        {
            SoundEffect effect = new SoundEffect
            {
                effectName = name,
                clips = new List<AudioClip> { clip }
            };
            
            soundEffects.Add(effect);
            effectDictionary[name] = effect;
        }
    }
    
    /// <summary>
    /// Play random from category
    /// </summary>
    public AudioSource PlayRandomFromCategory(string category, Vector3 position = default)
    {
        var matchingEffects = soundEffects.FindAll(e => e.effectName.StartsWith(category));
        
        if (matchingEffects.Count > 0)
        {
            int randomIndex = Random.Range(0, matchingEffects.Count);
            return PlaySoundEffect(matchingEffects[randomIndex].effectName, position);
        }
        
        return null;
    }
}
'''
    
    def generate_all_audio_core_systems(self) -> dict:
        """Generate all core audio systems"""
        return {
            "AudioManager.cs": self.generate_audio_manager(),
            "SoundEffectPlayer.cs": self.generate_sound_effect_player(),
        }
