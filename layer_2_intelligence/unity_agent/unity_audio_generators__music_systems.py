"""
Unity Audio Intelligence - Music & Playlist Systems
Module #169

Generates Unity C# code for music management:
- Music player
- Playlist system
- Crossfading
- Dynamic music layers
"""


class MusicSystemGenerator:
    """Generate Unity C# code for music systems"""
    
    def __init__(self):
        self.namespace = "Game.Audio"
    
    def generate_music_player(self) -> str:
        """
        Generate MusicPlayer
        
        Features:
        - Track playback
        - Crossfading between tracks
        - Loop points
        - Intro/loop segments
        """
        
        return '''using UnityEngine;
using System.Collections;

namespace Game.Audio
{
    /// <summary>
    /// Music player with crossfading
    /// </summary>
    public class MusicPlayer : MonoBehaviour
    {
        [System.Serializable]
        public class MusicTrack
        {
            public string name;
            public AudioClip clip;
            public AudioClip introClip;
            public bool hasIntro;
            public float loopStartTime = 0f;
            public float volume = 1f;
        }
        
        [Header("Tracks")]
        [SerializeField] private MusicTrack[] tracks;
        
        [Header("Settings")]
        [SerializeField] private float crossfadeDuration = 2f;
        [SerializeField] private float defaultVolume = 0.7f;
        
        private AudioSource currentSource;
        private AudioSource nextSource;
        private MusicTrack currentTrack;
        private bool isCrossfading;
        
        private void Awake()
        {
            // Create audio sources
            currentSource = gameObject.AddComponent<AudioSource>();
            nextSource = gameObject.AddComponent<AudioSource>();
            
            currentSource.loop = true;
            nextSource.loop = true;
            currentSource.playOnAwake = false;
            nextSource.playOnAwake = false;
        }
        
        /// <summary>
        /// Play track by name
        /// </summary>
        public void PlayTrack(string trackName, bool immediate = false)
        {
            MusicTrack track = FindTrack(trackName);
            if (track == null)
            {
                Debug.LogWarning($"Music track '{trackName}' not found");
                return;
            }
            
            if (immediate)
            {
                PlayImmediate(track);
            }
            else
            {
                StartCrossfade(track);
            }
        }
        
        /// <summary>
        /// Play track by index
        /// </summary>
        public void PlayTrackByIndex(int index, bool immediate = false)
        {
            if (index < 0 || index >= tracks.Length)
                return;
            
            MusicTrack track = tracks[index];
            
            if (immediate)
            {
                PlayImmediate(track);
            }
            else
            {
                StartCrossfade(track);
            }
        }
        
        private MusicTrack FindTrack(string trackName)
        {
            foreach (var track in tracks)
            {
                if (track.name == trackName)
                    return track;
            }
            return null;
        }
        
        private void PlayImmediate(MusicTrack track)
        {
            StopAllCoroutines();
            
            currentSource.Stop();
            currentTrack = track;
            
            // Play intro if available
            if (track.hasIntro && track.introClip != null)
            {
                currentSource.clip = track.introClip;
                currentSource.loop = false;
                currentSource.volume = track.volume * defaultVolume;
                currentSource.Play();
                
                StartCoroutine(PlayLoopAfterIntro(track));
            }
            else
            {
                currentSource.clip = track.clip;
                currentSource.loop = true;
                currentSource.volume = track.volume * defaultVolume;
                currentSource.time = track.loopStartTime;
                currentSource.Play();
            }
        }
        
        private IEnumerator PlayLoopAfterIntro(MusicTrack track)
        {
            yield return new WaitForSeconds(track.introClip.length);
            
            currentSource.clip = track.clip;
            currentSource.loop = true;
            currentSource.time = track.loopStartTime;
            currentSource.Play();
        }
        
        private void StartCrossfade(MusicTrack newTrack)
        {
            if (isCrossfading)
            {
                StopAllCoroutines();
            }
            
            StartCoroutine(CrossfadeToTrack(newTrack));
        }
        
        private IEnumerator CrossfadeToTrack(MusicTrack newTrack)
        {
            isCrossfading = true;
            
            // Setup next source
            nextSource.clip = newTrack.clip;
            nextSource.volume = 0f;
            nextSource.loop = true;
            nextSource.time = newTrack.loopStartTime;
            nextSource.Play();
            
            float elapsed = 0f;
            float startVolume = currentSource.volume;
            float targetVolume = newTrack.volume * defaultVolume;
            
            // Crossfade
            while (elapsed < crossfadeDuration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / crossfadeDuration;
                
                currentSource.volume = Mathf.Lerp(startVolume, 0f, t);
                nextSource.volume = Mathf.Lerp(0f, targetVolume, t);
                
                yield return null;
            }
            
            // Swap sources
            currentSource.Stop();
            AudioSource temp = currentSource;
            currentSource = nextSource;
            nextSource = temp;
            
            currentTrack = newTrack;
            isCrossfading = false;
        }
        
        /// <summary>
        /// Stop music
        /// </summary>
        public void Stop(bool fade = true)
        {
            if (fade)
            {
                StartCoroutine(FadeOut());
            }
            else
            {
                currentSource.Stop();
                nextSource.Stop();
            }
        }
        
        private IEnumerator FadeOut()
        {
            float startVolume = currentSource.volume;
            float elapsed = 0f;
            
            while (elapsed < crossfadeDuration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / crossfadeDuration;
                
                currentSource.volume = Mathf.Lerp(startVolume, 0f, t);
                
                yield return null;
            }
            
            currentSource.Stop();
            currentSource.volume = startVolume;
        }
        
        /// <summary>
        /// Pause music
        /// </summary>
        public void Pause()
        {
            currentSource.Pause();
        }
        
        /// <summary>
        /// Resume music
        /// </summary>
        public void Resume()
        {
            currentSource.UnPause();
        }
        
        /// <summary>
        /// Set volume
        /// </summary>
        public void SetVolume(float volume)
        {
            defaultVolume = Mathf.Clamp01(volume);
            if (currentTrack != null)
            {
                currentSource.volume = currentTrack.volume * defaultVolume;
            }
        }
        
        /// <summary>
        /// Get current track name
        /// </summary>
        public string GetCurrentTrackName()
        {
            return currentTrack?.name ?? "None";
        }
        
        /// <summary>
        /// Check if playing
        /// </summary>
        public bool IsPlaying()
        {
            return currentSource.isPlaying;
        }
    }
}'''
    
    def generate_playlist_manager(self) -> str:
        """
        Generate PlaylistManager
        
        Features:
        - Playlist creation
        - Shuffle mode
        - Next/previous track
        - Track queueing
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.Audio
{
    /// <summary>
    /// Playlist manager with shuffle and queue
    /// </summary>
    public class PlaylistManager : MonoBehaviour
    {
        [System.Serializable]
        public class Playlist
        {
            public string name;
            public List<string> trackNames = new List<string>();
            public bool shuffle = false;
            public bool repeat = true;
        }
        
        [Header("Playlists")]
        [SerializeField] private Playlist[] playlists;
        [SerializeField] private MusicPlayer musicPlayer;
        
        private Playlist currentPlaylist;
        private List<string> playOrder;
        private int currentIndex = 0;
        private Queue<string> trackQueue = new Queue<string>();
        
        private void Start()
        {
            if (musicPlayer == null)
                musicPlayer = GetComponent<MusicPlayer>();
        }
        
        /// <summary>
        /// Play playlist by name
        /// </summary>
        public void PlayPlaylist(string playlistName)
        {
            Playlist playlist = FindPlaylist(playlistName);
            if (playlist == null)
            {
                Debug.LogWarning($"Playlist '{playlistName}' not found");
                return;
            }
            
            currentPlaylist = playlist;
            BuildPlayOrder();
            currentIndex = 0;
            
            PlayCurrentTrack();
        }
        
        private Playlist FindPlaylist(string name)
        {
            foreach (var playlist in playlists)
            {
                if (playlist.name == name)
                    return playlist;
            }
            return null;
        }
        
        private void BuildPlayOrder()
        {
            playOrder = new List<string>(currentPlaylist.trackNames);
            
            if (currentPlaylist.shuffle)
            {
                ShuffleList(playOrder);
            }
        }
        
        private void ShuffleList<T>(List<T> list)
        {
            for (int i = list.Count - 1; i > 0; i--)
            {
                int j = Random.Range(0, i + 1);
                T temp = list[i];
                list[i] = list[j];
                list[j] = temp;
            }
        }
        
        private void PlayCurrentTrack()
        {
            if (playOrder == null || playOrder.Count == 0)
                return;
            
            // Check queue first
            if (trackQueue.Count > 0)
            {
                string queuedTrack = trackQueue.Dequeue();
                musicPlayer.PlayTrack(queuedTrack);
                
                // Schedule next track
                StartCoroutine(WaitForTrackEnd());
                return;
            }
            
            if (currentIndex >= playOrder.Count)
            {
                if (currentPlaylist.repeat)
                {
                    currentIndex = 0;
                    if (currentPlaylist.shuffle)
                    {
                        ShuffleList(playOrder);
                    }
                }
                else
                {
                    return; // Playlist ended
                }
            }
            
            string trackName = playOrder[currentIndex];
            musicPlayer.PlayTrack(trackName);
            
            // Schedule next track
            StartCoroutine(WaitForTrackEnd());
        }
        
        private System.Collections.IEnumerator WaitForTrackEnd()
        {
            // Wait for current track to end
            yield return new WaitForSeconds(5f); // Simplified - would need actual track duration
            
            // Auto-advance to next
            Next();
        }
        
        /// <summary>
        /// Play next track
        /// </summary>
        public void Next()
        {
            currentIndex++;
            PlayCurrentTrack();
        }
        
        /// <summary>
        /// Play previous track
        /// </summary>
        public void Previous()
        {
            currentIndex = Mathf.Max(0, currentIndex - 1);
            PlayCurrentTrack();
        }
        
        /// <summary>
        /// Queue track to play next
        /// </summary>
        public void QueueTrack(string trackName)
        {
            trackQueue.Enqueue(trackName);
        }
        
        /// <summary>
        /// Clear queue
        /// </summary>
        public void ClearQueue()
        {
            trackQueue.Clear();
        }
        
        /// <summary>
        /// Toggle shuffle
        /// </summary>
        public void SetShuffle(bool enabled)
        {
            if (currentPlaylist != null)
            {
                currentPlaylist.shuffle = enabled;
                
                if (enabled)
                {
                    BuildPlayOrder();
                }
            }
        }
        
        /// <summary>
        /// Toggle repeat
        /// </summary>
        public void SetRepeat(bool enabled)
        {
            if (currentPlaylist != null)
            {
                currentPlaylist.repeat = enabled;
            }
        }
        
        /// <summary>
        /// Get current playlist info
        /// </summary>
        public (string name, int current, int total) GetPlaylistInfo()
        {
            if (currentPlaylist == null || playOrder == null)
                return ("None", 0, 0);
            
            return (currentPlaylist.name, currentIndex + 1, playOrder.Count);
        }
    }
}'''
    
    def generate_adaptive_music(self) -> str:
        """
        Generate AdaptiveMusicSystem
        
        Features:
        - Multi-layer music
        - Dynamic intensity
        - Combat/exploration states
        - Smooth transitions
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.Audio
{
    /// <summary>
    /// Adaptive music system with layers
    /// </summary>
    public class AdaptiveMusicSystem : MonoBehaviour
    {
        public enum MusicState
        {
            Exploration,
            Combat,
            Stealth,
            Cinematic,
            Menu
        }
        
        [System.Serializable]
        public class MusicLayer
        {
            public string name;
            public AudioClip clip;
            public MusicState[] activeStates;
            public float baseVolume = 1f;
            [HideInInspector] public AudioSource source;
            [HideInInspector] public float targetVolume;
        }
        
        [Header("Music Layers")]
        [SerializeField] private MusicLayer[] layers;
        
        [Header("Settings")]
        [SerializeField] private MusicState currentState = MusicState.Exploration;
        [SerializeField] private float transitionSpeed = 2f;
        [SerializeField] private float intensity = 0.5f;
        
        private Dictionary<MusicState, List<MusicLayer>> stateLayers;
        
        private void Awake()
        {
            InitializeLayers();
            BuildStateLayerMap();
        }
        
        private void Start()
        {
            SetState(currentState);
        }
        
        private void Update()
        {
            UpdateLayerVolumes();
        }
        
        private void InitializeLayers()
        {
            foreach (var layer in layers)
            {
                AudioSource source = gameObject.AddComponent<AudioSource>();
                source.clip = layer.clip;
                source.loop = true;
                source.volume = 0f;
                source.Play();
                
                layer.source = source;
                layer.targetVolume = 0f;
            }
        }
        
        private void BuildStateLayerMap()
        {
            stateLayers = new Dictionary<MusicState, List<MusicLayer>>();
            
            foreach (MusicState state in System.Enum.GetValues(typeof(MusicState)))
            {
                stateLayers[state] = new List<MusicLayer>();
            }
            
            foreach (var layer in layers)
            {
                foreach (var state in layer.activeStates)
                {
                    stateLayers[state].Add(layer);
                }
            }
        }
        
        /// <summary>
        /// Set music state
        /// </summary>
        public void SetState(MusicState newState)
        {
            currentState = newState;
            
            // Update target volumes
            foreach (var layer in layers)
            {
                bool shouldBeActive = System.Array.IndexOf(layer.activeStates, newState) >= 0;
                layer.targetVolume = shouldBeActive ? layer.baseVolume * intensity : 0f;
            }
        }
        
        /// <summary>
        /// Set intensity (0-1)
        /// </summary>
        public void SetIntensity(float newIntensity)
        {
            intensity = Mathf.Clamp01(newIntensity);
            
            // Update active layers
            foreach (var layer in stateLayers[currentState])
            {
                layer.targetVolume = layer.baseVolume * intensity;
            }
        }
        
        private void UpdateLayerVolumes()
        {
            foreach (var layer in layers)
            {
                if (layer.source != null)
                {
                    layer.source.volume = Mathf.Lerp(
                        layer.source.volume,
                        layer.targetVolume,
                        Time.deltaTime * transitionSpeed
                    );
                }
            }
        }
        
        /// <summary>
        /// Transition to state over time
        /// </summary>
        public void TransitionToState(MusicState newState, float duration)
        {
            StopAllCoroutines();
            StartCoroutine(TransitionCoroutine(newState, duration));
        }
        
        private System.Collections.IEnumerator TransitionCoroutine(MusicState newState, float duration)
        {
            float elapsed = 0f;
            MusicState startState = currentState;
            
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / duration;
                
                // Gradually blend states
                foreach (var layer in layers)
                {
                    bool wasActive = System.Array.IndexOf(layer.activeStates, startState) >= 0;
                    bool willBeActive = System.Array.IndexOf(layer.activeStates, newState) >= 0;
                    
                    float startVol = wasActive ? layer.baseVolume : 0f;
                    float endVol = willBeActive ? layer.baseVolume : 0f;
                    
                    layer.targetVolume = Mathf.Lerp(startVol, endVol, t) * intensity;
                }
                
                yield return null;
            }
            
            currentState = newState;
        }
        
        /// <summary>
        /// Stop all music
        /// </summary>
        public void StopAll(bool fade = true)
        {
            if (fade)
            {
                foreach (var layer in layers)
                {
                    layer.targetVolume = 0f;
                }
            }
            else
            {
                foreach (var layer in layers)
                {
                    layer.source.Stop();
                    layer.source.volume = 0f;
                }
            }
        }
        
        /// <summary>
        /// Get current state
        /// </summary>
        public MusicState GetCurrentState()
        {
            return currentState;
        }
    }
}'''
    
    def generate_all_music_systems(self) -> dict:
        """Generate all music systems"""
        
        return {
            "MusicPlayer.cs": self.generate_music_player(),
            "PlaylistManager.cs": self.generate_playlist_manager(),
            "AdaptiveMusicSystem.cs": self.generate_adaptive_music()
        }


if __name__ == "__main__":
    generator = MusicSystemGenerator()
    
    print("Unity Audio Intelligence - Music & Playlist Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. MusicPlayer - Music playback with crossfading")
    print("  2. PlaylistManager - Playlist management with shuffle/queue")
    print("  3. AdaptiveMusicSystem - Dynamic multi-layer music")
    print("\n" + "=" * 60)
