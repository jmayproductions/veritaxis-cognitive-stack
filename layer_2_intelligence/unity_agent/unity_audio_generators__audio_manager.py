"""
Unity Audio Intelligence - Audio Manager & Sound Effects
Module #169

Generates Unity C# code for audio management:
- Central audio manager
- Sound effect player
- Audio pooling
- Volume control
"""


class AudioManagerGenerator:
    """Generate Unity C# code for audio management"""
    
    def __init__(self):
        self.namespace = "Game.Audio"
    
    def generate_audio_manager(self) -> str:
        """
        Generate AudioManager for centralized control
        
        Features:
        - Master volume control
        - Channel mixing (music, sfx, voice, ambient)
        - Audio pooling
        - Global settings
        """
        
        return '''using UnityEngine;
using UnityEngine.Audio;
using System.Collections.Generic;

namespace Game.Audio
{
    /// <summary>
    /// Central audio manager
    /// </summary>
    public class AudioManager : MonoBehaviour
    {
        private static AudioManager instance;
        public static AudioManager Instance
        {
            get
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<AudioManager>();
                    if (instance == null)
                    {
                        GameObject go = new GameObject("AudioManager");
                        instance = go.AddComponent<AudioManager>();
                    }
                }
                return instance;
            }
        }
        
        [Header("Audio Mixer")]
        [SerializeField] private AudioMixerGroup masterGroup;
        [SerializeField] private AudioMixerGroup musicGroup;
        [SerializeField] private AudioMixerGroup sfxGroup;
        [SerializeField] private AudioMixerGroup voiceGroup;
        [SerializeField] private AudioMixerGroup ambientGroup;
        
        [Header("Volume Settings")]
        [SerializeField] private float masterVolume = 1f;
        [SerializeField] private float musicVolume = 0.7f;
        [SerializeField] private float sfxVolume = 1f;
        [SerializeField] private float voiceVolume = 1f;
        [SerializeField] private float ambientVolume = 0.5f;
        
        [Header("Audio Source Pool")]
        [SerializeField] private int poolSize = 10;
        
        private List<AudioSource> audioSourcePool;
        private List<AudioSource> activeAudioSources;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
            DontDestroyOnLoad(gameObject);
            
            InitializePool();
            LoadVolumeSettings();
        }
        
        private void InitializePool()
        {
            audioSourcePool = new List<AudioSource>();
            activeAudioSources = new List<AudioSource>();
            
            for (int i = 0; i < poolSize; i++)
            {
                CreateAudioSource();
            }
        }
        
        private AudioSource CreateAudioSource()
        {
            GameObject go = new GameObject($"AudioSource_{audioSourcePool.Count}");
            go.transform.SetParent(transform);
            
            AudioSource source = go.AddComponent<AudioSource>();
            source.playOnAwake = false;
            
            audioSourcePool.Add(source);
            return source;
        }
        
        /// <summary>
        /// Get audio source from pool
        /// </summary>
        public AudioSource GetAudioSource()
        {
            AudioSource source = null;
            
            // Find available source
            foreach (var s in audioSourcePool)
            {
                if (!s.isPlaying && !activeAudioSources.Contains(s))
                {
                    source = s;
                    break;
                }
            }
            
            // Create new if needed
            if (source == null)
            {
                source = CreateAudioSource();
            }
            
            activeAudioSources.Add(source);
            return source;
        }
        
        /// <summary>
        /// Return audio source to pool
        /// </summary>
        public void ReturnAudioSource(AudioSource source)
        {
            if (source != null)
            {
                source.Stop();
                source.clip = null;
                activeAudioSources.Remove(source);
            }
        }
        
        /// <summary>
        /// Play sound effect
        /// </summary>
        public AudioSource PlaySFX(AudioClip clip, float volume = 1f, float pitch = 1f)
        {
            if (clip == null)
                return null;
            
            AudioSource source = GetAudioSource();
            source.outputAudioMixerGroup = sfxGroup;
            source.clip = clip;
            source.volume = volume * sfxVolume;
            source.pitch = pitch;
            source.Play();
            
            StartCoroutine(ReturnAfterPlay(source));
            return source;
        }
        
        /// <summary>
        /// Play sound at position
        /// </summary>
        public AudioSource PlaySFXAtPosition(AudioClip clip, Vector3 position, float volume = 1f)
        {
            if (clip == null)
                return null;
            
            AudioSource source = GetAudioSource();
            source.transform.position = position;
            source.outputAudioMixerGroup = sfxGroup;
            source.clip = clip;
            source.volume = volume * sfxVolume;
            source.spatialBlend = 1f; // 3D sound
            source.Play();
            
            StartCoroutine(ReturnAfterPlay(source));
            return source;
        }
        
        private System.Collections.IEnumerator ReturnAfterPlay(AudioSource source)
        {
            yield return new WaitWhile(() => source.isPlaying);
            ReturnAudioSource(source);
        }
        
        /// <summary>
        /// Set master volume
        /// </summary>
        public void SetMasterVolume(float volume)
        {
            masterVolume = Mathf.Clamp01(volume);
            if (masterGroup != null)
            {
                masterGroup.audioMixer.SetFloat("MasterVolume", VolumeToDecibels(masterVolume));
            }
            SaveVolumeSettings();
        }
        
        /// <summary>
        /// Set music volume
        /// </summary>
        public void SetMusicVolume(float volume)
        {
            musicVolume = Mathf.Clamp01(volume);
            if (musicGroup != null)
            {
                musicGroup.audioMixer.SetFloat("MusicVolume", VolumeToDecibels(musicVolume));
            }
            SaveVolumeSettings();
        }
        
        /// <summary>
        /// Set SFX volume
        /// </summary>
        public void SetSFXVolume(float volume)
        {
            sfxVolume = Mathf.Clamp01(volume);
            if (sfxGroup != null)
            {
                sfxGroup.audioMixer.SetFloat("SFXVolume", VolumeToDecibels(sfxVolume));
            }
            SaveVolumeSettings();
        }
        
        /// <summary>
        /// Set voice volume
        /// </summary>
        public void SetVoiceVolume(float volume)
        {
            voiceVolume = Mathf.Clamp01(volume);
            if (voiceGroup != null)
            {
                voiceGroup.audioMixer.SetFloat("VoiceVolume", VolumeToDecibels(voiceVolume));
            }
            SaveVolumeSettings();
        }
        
        /// <summary>
        /// Set ambient volume
        /// </summary>
        public void SetAmbientVolume(float volume)
        {
            ambientVolume = Mathf.Clamp01(volume);
            if (ambientGroup != null)
            {
                ambientGroup.audioMixer.SetFloat("AmbientVolume", VolumeToDecibels(ambientVolume));
            }
            SaveVolumeSettings();
        }
        
        /// <summary>
        /// Convert volume (0-1) to decibels (-80 to 0)
        /// </summary>
        private float VolumeToDecibels(float volume)
        {
            return volume > 0 ? Mathf.Log10(volume) * 20f : -80f;
        }
        
        /// <summary>
        /// Stop all audio
        /// </summary>
        public void StopAll()
        {
            foreach (var source in activeAudioSources)
            {
                if (source != null)
                    source.Stop();
            }
            activeAudioSources.Clear();
        }
        
        /// <summary>
        /// Pause all audio
        /// </summary>
        public void PauseAll()
        {
            foreach (var source in activeAudioSources)
            {
                if (source != null && source.isPlaying)
                    source.Pause();
            }
        }
        
        /// <summary>
        /// Resume all audio
        /// </summary>
        public void ResumeAll()
        {
            foreach (var source in activeAudioSources)
            {
                if (source != null)
                    source.UnPause();
            }
        }
        
        private void SaveVolumeSettings()
        {
            PlayerPrefs.SetFloat("MasterVolume", masterVolume);
            PlayerPrefs.SetFloat("MusicVolume", musicVolume);
            PlayerPrefs.SetFloat("SFXVolume", sfxVolume);
            PlayerPrefs.SetFloat("VoiceVolume", voiceVolume);
            PlayerPrefs.SetFloat("AmbientVolume", ambientVolume);
            PlayerPrefs.Save();
        }
        
        private void LoadVolumeSettings()
        {
            masterVolume = PlayerPrefs.GetFloat("MasterVolume", 1f);
            musicVolume = PlayerPrefs.GetFloat("MusicVolume", 0.7f);
            sfxVolume = PlayerPrefs.GetFloat("SFXVolume", 1f);
            voiceVolume = PlayerPrefs.GetFloat("VoiceVolume", 1f);
            ambientVolume = PlayerPrefs.GetFloat("AmbientVolume", 0.5f);
            
            SetMasterVolume(masterVolume);
            SetMusicVolume(musicVolume);
            SetSFXVolume(sfxVolume);
            SetVoiceVolume(voiceVolume);
            SetAmbientVolume(ambientVolume);
        }
        
        /// <summary>
        /// Get volume settings
        /// </summary>
        public (float master, float music, float sfx, float voice, float ambient) GetVolumes()
        {
            return (masterVolume, musicVolume, sfxVolume, voiceVolume, ambientVolume);
        }
    }
}'''
    
    def generate_sound_effect_player(self) -> str:
        """
        Generate SoundEffectPlayer
        
        Features:
        - Random pitch variation
        - Random clip selection
        - Cooldown system
        - Distance attenuation
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.Audio
{
    /// <summary>
    /// Sound effect player with variations
    /// </summary>
    public class SoundEffectPlayer : MonoBehaviour
    {
        [System.Serializable]
        public class SoundEffect
        {
            public string name;
            public AudioClip[] clips;
            [Range(0f, 1f)] public float volume = 1f;
            [Range(-3f, 3f)] public float minPitch = 0.9f;
            [Range(-3f, 3f)] public float maxPitch = 1.1f;
            public float cooldown = 0f;
            public bool use3D = false;
            public float minDistance = 1f;
            public float maxDistance = 50f;
            
            [HideInInspector] public float lastPlayTime;
        }
        
        [Header("Sound Effects")]
        [SerializeField] private SoundEffect[] soundEffects;
        
        private Dictionary<string, SoundEffect> effectMap;
        
        private void Awake()
        {
            BuildEffectMap();
        }
        
        private void BuildEffectMap()
        {
            effectMap = new Dictionary<string, SoundEffect>();
            
            foreach (var effect in soundEffects)
            {
                if (!effectMap.ContainsKey(effect.name))
                {
                    effectMap.Add(effect.name, effect);
                }
            }
        }
        
        /// <summary>
        /// Play sound effect by name
        /// </summary>
        public void Play(string effectName)
        {
            if (!effectMap.TryGetValue(effectName, out var effect))
            {
                Debug.LogWarning($"Sound effect '{effectName}' not found");
                return;
            }
            
            // Check cooldown
            if (Time.time - effect.lastPlayTime < effect.cooldown)
                return;
            
            effect.lastPlayTime = Time.time;
            
            // Get random clip
            if (effect.clips == null || effect.clips.Length == 0)
                return;
            
            AudioClip clip = effect.clips[Random.Range(0, effect.clips.Length)];
            if (clip == null)
                return;
            
            // Random pitch
            float pitch = Random.Range(effect.minPitch, effect.maxPitch);
            
            // Play based on 3D setting
            if (effect.use3D)
            {
                PlayAt3DPosition(clip, transform.position, effect.volume, pitch, effect.minDistance, effect.maxDistance);
            }
            else
            {
                AudioManager.Instance.PlaySFX(clip, effect.volume, pitch);
            }
        }
        
        /// <summary>
        /// Play at specific position
        /// </summary>
        public void PlayAtPosition(string effectName, Vector3 position)
        {
            if (!effectMap.TryGetValue(effectName, out var effect))
                return;
            
            if (Time.time - effect.lastPlayTime < effect.cooldown)
                return;
            
            effect.lastPlayTime = Time.time;
            
            AudioClip clip = effect.clips[Random.Range(0, effect.clips.Length)];
            if (clip == null)
                return;
            
            float pitch = Random.Range(effect.minPitch, effect.maxPitch);
            PlayAt3DPosition(clip, position, effect.volume, pitch, effect.minDistance, effect.maxDistance);
        }
        
        private void PlayAt3DPosition(AudioClip clip, Vector3 position, float volume, float pitch, float minDist, float maxDist)
        {
            AudioSource source = AudioManager.Instance.GetAudioSource();
            source.transform.position = position;
            source.clip = clip;
            source.volume = volume;
            source.pitch = pitch;
            source.spatialBlend = 1f;
            source.minDistance = minDist;
            source.maxDistance = maxDist;
            source.rolloffMode = AudioRolloffMode.Linear;
            source.Play();
        }
        
        /// <summary>
        /// Play one-shot clip
        /// </summary>
        public void PlayClip(AudioClip clip, float volume = 1f, float pitch = 1f)
        {
            AudioManager.Instance.PlaySFX(clip, volume, pitch);
        }
        
        /// <summary>
        /// Play clip at position
        /// </summary>
        public void PlayClipAtPosition(AudioClip clip, Vector3 position, float volume = 1f)
        {
            AudioManager.Instance.PlaySFXAtPosition(clip, position, volume);
        }
        
        /// <summary>
        /// Check if effect exists
        /// </summary>
        public bool HasEffect(string effectName)
        {
            return effectMap.ContainsKey(effectName);
        }
    }
}'''
    
    def generate_audio_emitter(self) -> str:
        """
        Generate AudioEmitter for 3D sounds
        
        Features:
        - Looping sounds
        - Occlusion
        - Doppler effect
        - Distance curves
        """
        
        return '''using UnityEngine;

namespace Game.Audio
{
    /// <summary>
    /// 3D audio emitter
    /// </summary>
    [RequireComponent(typeof(AudioSource))]
    public class AudioEmitter : MonoBehaviour
    {
        [Header("Audio")]
        [SerializeField] private AudioClip[] clips;
        [SerializeField] private bool playOnStart = true;
        [SerializeField] private bool loop = true;
        
        [Header("Volume")]
        [SerializeField] private float volume = 1f;
        [SerializeField] private float minVolume = 0f;
        [SerializeField] private float maxVolume = 1f;
        
        [Header("Pitch")]
        [SerializeField] private float pitch = 1f;
        [SerializeField] private bool randomizePitch = false;
        [SerializeField] private float minPitch = 0.9f;
        [SerializeField] private float maxPitch = 1.1f;
        
        [Header("3D Settings")]
        [SerializeField] private float minDistance = 1f;
        [SerializeField] private float maxDistance = 50f;
        [SerializeField] private AnimationCurve volumeCurve = AnimationCurve.Linear(0f, 1f, 1f, 0f);
        
        [Header("Doppler")]
        [SerializeField] private float dopplerLevel = 1f;
        
        private AudioSource audioSource;
        private float distanceToListener;
        
        private void Awake()
        {
            audioSource = GetComponent<AudioSource>();
            SetupAudioSource();
        }
        
        private void Start()
        {
            if (playOnStart)
            {
                Play();
            }
        }
        
        private void Update()
        {
            UpdateVolumeByDistance();
        }
        
        private void SetupAudioSource()
        {
            audioSource.playOnAwake = false;
            audioSource.loop = loop;
            audioSource.volume = volume;
            audioSource.pitch = pitch;
            audioSource.spatialBlend = 1f; // 3D
            audioSource.minDistance = minDistance;
            audioSource.maxDistance = maxDistance;
            audioSource.rolloffMode = AudioRolloffMode.Custom;
            audioSource.dopplerLevel = dopplerLevel;
        }
        
        private void UpdateVolumeByDistance()
        {
            if (Camera.main == null)
                return;
            
            distanceToListener = Vector3.Distance(transform.position, Camera.main.transform.position);
            float normalizedDistance = Mathf.Clamp01((distanceToListener - minDistance) / (maxDistance - minDistance));
            float curveVolume = volumeCurve.Evaluate(normalizedDistance);
            
            audioSource.volume = Mathf.Lerp(minVolume, maxVolume, curveVolume) * volume;
        }
        
        /// <summary>
        /// Play audio
        /// </summary>
        public void Play()
        {
            if (clips == null || clips.Length == 0)
                return;
            
            AudioClip clip = clips[Random.Range(0, clips.Length)];
            if (clip == null)
                return;
            
            audioSource.clip = clip;
            
            if (randomizePitch)
            {
                audioSource.pitch = Random.Range(minPitch, maxPitch);
            }
            
            audioSource.Play();
        }
        
        /// <summary>
        /// Stop audio
        /// </summary>
        public void Stop()
        {
            audioSource.Stop();
        }
        
        /// <summary>
        /// Pause audio
        /// </summary>
        public void Pause()
        {
            audioSource.Pause();
        }
        
        /// <summary>
        /// Resume audio
        /// </summary>
        public void Resume()
        {
            audioSource.UnPause();
        }
        
        /// <summary>
        /// Set volume
        /// </summary>
        public void SetVolume(float newVolume)
        {
            volume = Mathf.Clamp01(newVolume);
        }
        
        /// <summary>
        /// Fade in
        /// </summary>
        public void FadeIn(float duration)
        {
            StopAllCoroutines();
            StartCoroutine(FadeVolume(0f, volume, duration));
        }
        
        /// <summary>
        /// Fade out
        /// </summary>
        public void FadeOut(float duration)
        {
            StartCoroutine(FadeVolume(audioSource.volume, 0f, duration));
        }
        
        private System.Collections.IEnumerator FadeVolume(float from, float to, float duration)
        {
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / duration;
                audioSource.volume = Mathf.Lerp(from, to, t);
                yield return null;
            }
            
            audioSource.volume = to;
            
            if (to == 0f)
            {
                Stop();
            }
        }
        
        private void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.yellow;
            Gizmos.DrawWireSphere(transform.position, minDistance);
            
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position, maxDistance);
        }
    }
}'''
    
    def generate_all_audio_manager_systems(self) -> dict:
        """Generate all audio manager systems"""
        
        return {
            "AudioManager.cs": self.generate_audio_manager(),
            "SoundEffectPlayer.cs": self.generate_sound_effect_player(),
            "AudioEmitter.cs": self.generate_audio_emitter()
        }


if __name__ == "__main__":
    generator = AudioManagerGenerator()
    
    print("Unity Audio Intelligence - Audio Manager & Sound Effects")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. AudioManager - Central audio control and pooling")
    print("  2. SoundEffectPlayer - Sound effects with variations")
    print("  3. AudioEmitter - 3D audio emitter with distance control")
    print("\n" + "=" * 60)
