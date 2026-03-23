"""
Unity Audio System - Music & Mixing Generator
Module #182

Generates music and audio mixing systems.
"""


class AudioMusicGenerator:
    """Generator for music and mixing systems"""
    
    def generate_music_manager(self) -> str:
        """
        Generate Music Manager
        
        Music playback and transition system
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

/// <summary>
/// Music Manager - Music playback and transitions
/// Part of Module #182: Unity Audio System
/// </summary>
public class MusicManager : MonoBehaviour
{
    private static MusicManager instance;
    public static MusicManager Instance => instance;
    
    [Header("Music Settings")]
    [SerializeField] private List<MusicTrack> musicTracks = new List<MusicTrack>();
    [SerializeField] private float defaultVolume = 0.7f;
    [SerializeField] private bool playOnStart = false;
    [SerializeField] private string startTrackName;
    
    [Header("Transition Settings")]
    [SerializeField] private float defaultFadeTime = 2f;
    [SerializeField] private TransitionMode transitionMode = TransitionMode.CrossFade;
    [SerializeField] private bool seamlessLooping = true;
    
    [Header("Playlist")]
    [SerializeField] private bool usePlaylist = false;
    [SerializeField] private List<string> playlistTracks = new List<string>();
    [SerializeField] private bool shufflePlaylist = false;
    
    private AudioSource currentMusicSource;
    private AudioSource fadeMusicSource;
    private MusicTrack currentTrack;
    private Dictionary<string, MusicTrack> trackDictionary;
    private Queue<string> playlistQueue;
    private bool isTransitioning = false;
    
    [System.Serializable]
    public class MusicTrack
    {
        public string trackName;
        public AudioClip clip;
        public float volume = 1f;
        public bool loop = true;
        public float introLength = 0f;
        public AudioClip introClip;
        public MusicMood mood = MusicMood.Neutral;
        public float bpm = 120f;
    }
    
    public enum TransitionMode
    {
        CrossFade,
        FadeOut,
        Immediate,
        OnBeat
    }
    
    public enum MusicMood
    {
        Calm,
        Neutral,
        Tense,
        Combat,
        Victory,
        Defeat,
        Ambient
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
    
    private void Start()
    {
        if (playOnStart && !string.IsNullOrEmpty(startTrackName))
        {
            PlayTrack(startTrackName);
        }
    }
    
    private void Initialize()
    {
        trackDictionary = new Dictionary<string, MusicTrack>();
        playlistQueue = new Queue<string>();
        
        // Build track dictionary
        foreach (var track in musicTracks)
        {
            if (!string.IsNullOrEmpty(track.trackName))
            {
                trackDictionary[track.trackName] = track;
            }
        }
        
        // Create audio sources
        currentMusicSource = CreateMusicSource("CurrentMusic");
        fadeMusicSource = CreateMusicSource("FadeMusic");
        
        // Initialize playlist
        if (usePlaylist)
        {
            InitializePlaylist();
        }
    }
    
    /// <summary>
    /// Create music audio source
    /// </summary>
    private AudioSource CreateMusicSource(string name)
    {
        GameObject sourceObj = new GameObject(name);
        sourceObj.transform.SetParent(transform);
        AudioSource source = sourceObj.AddComponent<AudioSource>();
        source.playOnAwake = false;
        source.loop = false;
        source.spatialBlend = 0f;
        source.volume = 0f;
        return source;
    }
    
    /// <summary>
    /// Play track
    /// </summary>
    public void PlayTrack(string trackName, float fadeTime = -1f)
    {
        if (!trackDictionary.ContainsKey(trackName))
        {
            Debug.LogWarning($"[Music] Track not found: {trackName}");
            return;
        }
        
        if (fadeTime < 0f)
        {
            fadeTime = defaultFadeTime;
        }
        
        MusicTrack track = trackDictionary[trackName];
        
        if (currentTrack != null && currentTrack.trackName == trackName && currentMusicSource.isPlaying)
        {
            return; // Already playing this track
        }
        
        switch (transitionMode)
        {
            case TransitionMode.CrossFade:
                StartCoroutine(CrossFadeToTrack(track, fadeTime));
                break;
                
            case TransitionMode.FadeOut:
                StartCoroutine(FadeOutAndPlayTrack(track, fadeTime));
                break;
                
            case TransitionMode.Immediate:
                PlayTrackImmediate(track);
                break;
                
            case TransitionMode.OnBeat:
                StartCoroutine(TransitionOnBeat(track, fadeTime));
                break;
        }
    }
    
    /// <summary>
    /// Play track immediate
    /// </summary>
    private void PlayTrackImmediate(MusicTrack track)
    {
        currentMusicSource.Stop();
        
        // Play intro if available
        if (track.introClip != null)
        {
            currentMusicSource.clip = track.introClip;
            currentMusicSource.loop = false;
            currentMusicSource.volume = track.volume * defaultVolume;
            currentMusicSource.Play();
            
            Invoke(nameof(PlayMainTrack), track.introLength);
        }
        else
        {
            currentMusicSource.clip = track.clip;
            currentMusicSource.loop = track.loop;
            currentMusicSource.volume = track.volume * defaultVolume;
            currentMusicSource.Play();
        }
        
        currentTrack = track;
    }
    
    /// <summary>
    /// Play main track
    /// </summary>
    private void PlayMainTrack()
    {
        if (currentTrack != null)
        {
            currentMusicSource.clip = currentTrack.clip;
            currentMusicSource.loop = currentTrack.loop;
            currentMusicSource.Play();
        }
    }
    
    /// <summary>
    /// Cross fade to track
    /// </summary>
    private System.Collections.IEnumerator CrossFadeToTrack(MusicTrack track, float fadeTime)
    {
        isTransitioning = true;
        
        // Swap sources
        AudioSource tempSource = currentMusicSource;
        currentMusicSource = fadeMusicSource;
        fadeMusicSource = tempSource;
        
        // Setup new track
        currentMusicSource.clip = track.clip;
        currentMusicSource.loop = track.loop;
        currentMusicSource.volume = 0f;
        currentMusicSource.Play();
        
        float elapsed = 0f;
        float startVolume = fadeMusicSource.volume;
        float targetVolume = track.volume * defaultVolume;
        
        while (elapsed < fadeTime)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / fadeTime;
            
            currentMusicSource.volume = Mathf.Lerp(0f, targetVolume, t);
            fadeMusicSource.volume = Mathf.Lerp(startVolume, 0f, t);
            
            yield return null;
        }
        
        currentMusicSource.volume = targetVolume;
        fadeMusicSource.Stop();
        fadeMusicSource.volume = 0f;
        
        currentTrack = track;
        isTransitioning = false;
    }
    
    /// <summary>
    /// Fade out and play track
    /// </summary>
    private System.Collections.IEnumerator FadeOutAndPlayTrack(MusicTrack track, float fadeTime)
    {
        isTransitioning = true;
        
        // Fade out current
        float elapsed = 0f;
        float startVolume = currentMusicSource.volume;
        
        while (elapsed < fadeTime)
        {
            elapsed += Time.deltaTime;
            currentMusicSource.volume = Mathf.Lerp(startVolume, 0f, elapsed / fadeTime);
            yield return null;
        }
        
        currentMusicSource.Stop();
        
        // Play new track
        PlayTrackImmediate(track);
        
        // Fade in
        elapsed = 0f;
        float targetVolume = track.volume * defaultVolume;
        
        while (elapsed < fadeTime)
        {
            elapsed += Time.deltaTime;
            currentMusicSource.volume = Mathf.Lerp(0f, targetVolume, elapsed / fadeTime);
            yield return null;
        }
        
        currentMusicSource.volume = targetVolume;
        isTransitioning = false;
    }
    
    /// <summary>
    /// Transition on beat
    /// </summary>
    private System.Collections.IEnumerator TransitionOnBeat(MusicTrack track, float fadeTime)
    {
        if (currentTrack != null)
        {
            float beatLength = 60f / currentTrack.bpm;
            float timeToNextBeat = beatLength - (currentMusicSource.time % beatLength);
            
            yield return new WaitForSeconds(timeToNextBeat);
        }
        
        yield return StartCoroutine(CrossFadeToTrack(track, fadeTime));
    }
    
    /// <summary>
    /// Stop music
    /// </summary>
    public void StopMusic(float fadeTime = -1f)
    {
        if (fadeTime < 0f)
        {
            fadeTime = defaultFadeTime;
        }
        
        StartCoroutine(FadeOutMusic(fadeTime));
    }
    
    /// <summary>
    /// Fade out music
    /// </summary>
    private System.Collections.IEnumerator FadeOutMusic(float fadeTime)
    {
        float elapsed = 0f;
        float startVolume = currentMusicSource.volume;
        
        while (elapsed < fadeTime)
        {
            elapsed += Time.deltaTime;
            currentMusicSource.volume = Mathf.Lerp(startVolume, 0f, elapsed / fadeTime);
            yield return null;
        }
        
        currentMusicSource.Stop();
        currentMusicSource.volume = 0f;
        currentTrack = null;
    }
    
    /// <summary>
    /// Set volume
    /// </summary>
    public void SetVolume(float volume)
    {
        defaultVolume = Mathf.Clamp01(volume);
        
        if (currentTrack != null)
        {
            currentMusicSource.volume = currentTrack.volume * defaultVolume;
        }
    }
    
    /// <summary>
    /// Pause music
    /// </summary>
    public void PauseMusic()
    {
        currentMusicSource.Pause();
    }
    
    /// <summary>
    /// Resume music
    /// </summary>
    public void ResumeMusic()
    {
        currentMusicSource.UnPause();
    }
    
    /// <summary>
    /// Initialize playlist
    /// </summary>
    private void InitializePlaylist()
    {
        playlistQueue.Clear();
        
        List<string> tracks = new List<string>(playlistTracks);
        
        if (shufflePlaylist)
        {
            tracks = tracks.OrderBy(x => Random.value).ToList();
        }
        
        foreach (var trackName in tracks)
        {
            playlistQueue.Enqueue(trackName);
        }
    }
    
    /// <summary>
    /// Play next in playlist
    /// </summary>
    public void PlayNextInPlaylist()
    {
        if (playlistQueue.Count == 0)
        {
            InitializePlaylist();
        }
        
        if (playlistQueue.Count > 0)
        {
            string trackName = playlistQueue.Dequeue();
            PlayTrack(trackName);
        }
    }
    
    /// <summary>
    /// Get current track
    /// </summary>
    public MusicTrack GetCurrentTrack() => currentTrack;
    
    /// <summary>
    /// Is playing
    /// </summary>
    public bool IsPlaying() => currentMusicSource != null && currentMusicSource.isPlaying;
}
'''
    
    def generate_audio_mixer_controller(self) -> str:
        """
        Generate Audio Mixer Controller
        
        Audio mixing and processing
        """
        return '''using UnityEngine;
using UnityEngine.Audio;
using System.Collections.Generic;

/// <summary>
/// Audio Mixer Controller - Audio mixing and processing
/// Part of Module #182: Unity Audio System
/// </summary>
public class AudioMixerController : MonoBehaviour
{
    [Header("Mixer Settings")]
    [SerializeField] private AudioMixer audioMixer;
    [SerializeField] private bool useMixer = true;
    
    [Header("Mixer Groups")]
    [SerializeField] private AudioMixerGroup masterGroup;
    [SerializeField] private AudioMixerGroup sfxGroup;
    [SerializeField] private AudioMixerGroup musicGroup;
    [SerializeField] private AudioMixerGroup voiceGroup;
    [SerializeField] private AudioMixerGroup ambientGroup;
    
    [Header("Volume Settings")]
    [SerializeField] private float masterVolume = 0f;
    [SerializeField] private float sfxVolume = 0f;
    [SerializeField] private float musicVolume = 0f;
    [SerializeField] private float voiceVolume = 0f;
    [SerializeField] private float ambientVolume = 0f;
    
    [Header("Effects")]
    [SerializeField] private bool enableDynamicMixing = true;
    [SerializeField] private bool useDucking = true;
    [SerializeField] private float duckingAmount = -10f;
    [SerializeField] private float duckingSpeed = 2f;
    
    private Dictionary<string, float> volumeSnapshot;
    private bool isDucking = false;
    
    private const string MASTER_VOLUME_PARAM = "MasterVolume";
    private const string SFX_VOLUME_PARAM = "SFXVolume";
    private const string MUSIC_VOLUME_PARAM = "MusicVolume";
    private const string VOICE_VOLUME_PARAM = "VoiceVolume";
    private const string AMBIENT_VOLUME_PARAM = "AmbientVolume";
    
    private void Awake()
    {
        Initialize();
    }
    
    private void Initialize()
    {
        volumeSnapshot = new Dictionary<string, float>();
        
        if (audioMixer != null && useMixer)
        {
            // Set initial volumes
            SetMasterVolume(masterVolume);
            SetSFXVolume(sfxVolume);
            SetMusicVolume(musicVolume);
            SetVoiceVolume(voiceVolume);
            SetAmbientVolume(ambientVolume);
        }
    }
    
    /// <summary>
    /// Set master volume
    /// </summary>
    public void SetMasterVolume(float volume)
    {
        masterVolume = volume;
        if (audioMixer != null)
        {
            audioMixer.SetFloat(MASTER_VOLUME_PARAM, ConvertToDecibels(volume));
        }
    }
    
    /// <summary>
    /// Set SFX volume
    /// </summary>
    public void SetSFXVolume(float volume)
    {
        sfxVolume = volume;
        if (audioMixer != null)
        {
            audioMixer.SetFloat(SFX_VOLUME_PARAM, ConvertToDecibels(volume));
        }
    }
    
    /// <summary>
    /// Set music volume
    /// </summary>
    public void SetMusicVolume(float volume)
    {
        musicVolume = volume;
        if (audioMixer != null)
        {
            audioMixer.SetFloat(MUSIC_VOLUME_PARAM, ConvertToDecibels(volume));
        }
    }
    
    /// <summary>
    /// Set voice volume
    /// </summary>
    public void SetVoiceVolume(float volume)
    {
        voiceVolume = volume;
        if (audioMixer != null)
        {
            audioMixer.SetFloat(VOICE_VOLUME_PARAM, ConvertToDecibels(volume));
        }
    }
    
    /// <summary>
    /// Set ambient volume
    /// </summary>
    public void SetAmbientVolume(float volume)
    {
        ambientVolume = volume;
        if (audioMixer != null)
        {
            audioMixer.SetFloat(AMBIENT_VOLUME_PARAM, ConvertToDecibels(volume));
        }
    }
    
    /// <summary>
    /// Convert to decibels
    /// </summary>
    private float ConvertToDecibels(float volume)
    {
        if (volume <= 0f)
        {
            return -80f; // Mute
        }
        return Mathf.Log10(volume) * 20f;
    }
    
    /// <summary>
    /// Convert from decibels
    /// </summary>
    private float ConvertFromDecibels(float decibels)
    {
        if (decibels <= -80f)
        {
            return 0f;
        }
        return Mathf.Pow(10f, decibels / 20f);
    }
    
    /// <summary>
    /// Duck music for voice
    /// </summary>
    public void DuckMusic(bool duck)
    {
        if (!useDucking || audioMixer == null)
        {
            return;
        }
        
        if (duck && !isDucking)
        {
            StartCoroutine(DuckMusicCoroutine(true));
            isDucking = true;
        }
        else if (!duck && isDucking)
        {
            StartCoroutine(DuckMusicCoroutine(false));
            isDucking = false;
        }
    }
    
    /// <summary>
    /// Duck music coroutine
    /// </summary>
    private System.Collections.IEnumerator DuckMusicCoroutine(bool duck)
    {
        float currentVolume;
        audioMixer.GetFloat(MUSIC_VOLUME_PARAM, out currentVolume);
        
        float targetVolume = duck ? 
            ConvertToDecibels(musicVolume) + duckingAmount : 
            ConvertToDecibels(musicVolume);
        
        float elapsed = 0f;
        float duration = 1f / duckingSpeed;
        
        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float volume = Mathf.Lerp(currentVolume, targetVolume, elapsed / duration);
            audioMixer.SetFloat(MUSIC_VOLUME_PARAM, volume);
            yield return null;
        }
        
        audioMixer.SetFloat(MUSIC_VOLUME_PARAM, targetVolume);
    }
    
    /// <summary>
    /// Save snapshot
    /// </summary>
    public void SaveSnapshot(string snapshotName)
    {
        if (audioMixer != null)
        {
            volumeSnapshot[snapshotName] = musicVolume;
        }
    }
    
    /// <summary>
    /// Load snapshot
    /// </summary>
    public void LoadSnapshot(string snapshotName, float transitionTime = 0f)
    {
        if (audioMixer != null && volumeSnapshot.ContainsKey(snapshotName))
        {
            // Unity Audio Mixer Snapshots would be used here
            Debug.Log($"[Mixer] Loading snapshot: {snapshotName}");
        }
    }
    
    /// <summary>
    /// Apply low pass filter
    /// </summary>
    public void ApplyLowPassFilter(float cutoffFrequency)
    {
        if (audioMixer != null)
        {
            audioMixer.SetFloat("LowpassCutoff", cutoffFrequency);
        }
    }
    
    /// <summary>
    /// Apply high pass filter
    /// </summary>
    public void ApplyHighPassFilter(float cutoffFrequency)
    {
        if (audioMixer != null)
        {
            audioMixer.SetFloat("HighpassCutoff", cutoffFrequency);
        }
    }
    
    /// <summary>
    /// Set reverb mix
    /// </summary>
    public void SetReverbMix(float mix)
    {
        if (audioMixer != null)
        {
            audioMixer.SetFloat("ReverbMix", Mathf.Clamp(mix, 0f, 1f));
        }
    }
    
    /// <summary>
    /// Mute all
    /// </summary>
    public void MuteAll(bool mute)
    {
        if (audioMixer != null)
        {
            audioMixer.SetFloat(MASTER_VOLUME_PARAM, mute ? -80f : ConvertToDecibels(masterVolume));
        }
    }
    
    /// <summary>
    /// Get mixer group
    /// </summary>
    public AudioMixerGroup GetMixerGroup(string groupName)
    {
        switch (groupName.ToLower())
        {
            case "master":
                return masterGroup;
            case "sfx":
                return sfxGroup;
            case "music":
                return musicGroup;
            case "voice":
                return voiceGroup;
            case "ambient":
                return ambientGroup;
            default:
                return masterGroup;
        }
    }
}
'''
    
    def generate_all_audio_music_systems(self) -> dict:
        """Generate all music and mixing systems"""
        return {
            "MusicManager.cs": self.generate_music_manager(),
            "AudioMixerController.cs": self.generate_audio_mixer_controller(),
        }
