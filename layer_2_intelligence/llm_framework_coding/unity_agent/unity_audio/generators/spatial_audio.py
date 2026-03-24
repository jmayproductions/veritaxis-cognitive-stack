"""
Unity Audio Intelligence - 3D Audio & Spatial Sound
Module #169

Generates Unity C# code for 3D audio:
- Audio occlusion
- Reverb zones
- Audio triggers
- Distance-based mixing
"""


class SpatialAudioGenerator:
    """Generate Unity C# code for 3D spatial audio systems"""
    
    def __init__(self):
        self.namespace = "Game.Audio"
    
    def generate_audio_occlusion(self) -> str:
        """
        Generate AudioOcclusion
        
        Features:
        - Raycast-based occlusion
        - Low-pass filter
        - Volume attenuation
        - Obstacle detection
        """
        
        return '''using UnityEngine;

namespace Game.Audio
{
    /// <summary>
    /// Audio occlusion using raycasts
    /// </summary>
    [RequireComponent(typeof(AudioSource))]
    public class AudioOcclusion : MonoBehaviour
    {
        [Header("Occlusion Settings")]
        [SerializeField] private LayerMask occlusionLayers;
        [SerializeField] private float updateInterval = 0.1f;
        [SerializeField] private float maxDistance = 50f;
        
        [Header("Filter Settings")]
        [SerializeField] private bool useLowPassFilter = true;
        [SerializeField] private float clearCutoff = 22000f;
        [SerializeField] private float occludedCutoff = 1000f;
        
        [Header("Volume Settings")]
        [SerializeField] private bool useVolumeAttenuation = true;
        [SerializeField] private float clearVolume = 1f;
        [SerializeField] private float occludedVolume = 0.3f;
        
        [Header("Transition")]
        [SerializeField] private float transitionSpeed = 5f;
        
        private AudioSource audioSource;
        private AudioLowPassFilter lowPassFilter;
        private Transform listenerTransform;
        
        private float targetCutoff;
        private float targetVolume;
        private float updateTimer;
        private bool isOccluded;
        
        private void Awake()
        {
            audioSource = GetComponent<AudioSource>();
            
            if (useLowPassFilter)
            {
                lowPassFilter = GetComponent<AudioLowPassFilter>();
                if (lowPassFilter == null)
                {
                    lowPassFilter = gameObject.AddComponent<AudioLowPassFilter>();
                }
                lowPassFilter.cutoffFrequency = clearCutoff;
            }
        }
        
        private void Start()
        {
            // Find audio listener
            AudioListener listener = FindObjectOfType<AudioListener>();
            if (listener != null)
            {
                listenerTransform = listener.transform;
            }
            
            targetCutoff = clearCutoff;
            targetVolume = clearVolume;
        }
        
        private void Update()
        {
            if (listenerTransform == null)
                return;
            
            // Update occlusion check
            updateTimer += Time.deltaTime;
            if (updateTimer >= updateInterval)
            {
                updateTimer = 0f;
                CheckOcclusion();
            }
            
            // Smooth transitions
            if (useLowPassFilter && lowPassFilter != null)
            {
                lowPassFilter.cutoffFrequency = Mathf.Lerp(
                    lowPassFilter.cutoffFrequency,
                    targetCutoff,
                    Time.deltaTime * transitionSpeed
                );
            }
            
            if (useVolumeAttenuation)
            {
                audioSource.volume = Mathf.Lerp(
                    audioSource.volume,
                    targetVolume,
                    Time.deltaTime * transitionSpeed
                );
            }
        }
        
        private void CheckOcclusion()
        {
            Vector3 direction = listenerTransform.position - transform.position;
            float distance = direction.magnitude;
            
            if (distance > maxDistance)
            {
                SetOccluded(true);
                return;
            }
            
            // Raycast to listener
            if (Physics.Raycast(transform.position, direction.normalized, out RaycastHit hit, distance, occlusionLayers))
            {
                // Hit something before listener
                SetOccluded(true);
            }
            else
            {
                SetOccluded(false);
            }
        }
        
        private void SetOccluded(bool occluded)
        {
            isOccluded = occluded;
            
            if (occluded)
            {
                targetCutoff = occludedCutoff;
                targetVolume = occludedVolume;
            }
            else
            {
                targetCutoff = clearCutoff;
                targetVolume = clearVolume;
            }
        }
        
        /// <summary>
        /// Check if currently occluded
        /// </summary>
        public bool IsOccluded()
        {
            return isOccluded;
        }
        
        private void OnDrawGizmosSelected()
        {
            if (listenerTransform != null)
            {
                Gizmos.color = isOccluded ? Color.red : Color.green;
                Gizmos.DrawLine(transform.position, listenerTransform.position);
            }
        }
    }
}'''
    
    def generate_audio_reverb_zone(self) -> str:
        """
        Generate AudioReverbZone
        
        Features:
        - Custom reverb zones
        - Blend between zones
        - Preset reverb types
        - Distance-based mixing
        """
        
        return '''using UnityEngine;

namespace Game.Audio
{
    /// <summary>
    /// Custom audio reverb zone
    /// </summary>
    public class AudioReverbZone : MonoBehaviour
    {
        public enum ReverbPreset
        {
            None,
            Room,
            Cave,
            Cathedral,
            Tunnel,
            Underwater,
            Forest,
            Mountains
        }
        
        [Header("Zone Settings")]
        [SerializeField] private ReverbPreset reverbType = ReverbPreset.Room;
        [SerializeField] private float zoneRadius = 10f;
        [SerializeField] private float blendDistance = 5f;
        [SerializeField] private int priority = 0;
        
        [Header("Reverb Parameters")]
        [SerializeField] private bool useCustomParameters = false;
        [SerializeField][Range(-10000, 0)] private int room = -1000;
        [SerializeField][Range(-10000, 0)] private int roomHF = -100;
        [SerializeField][Range(0.1f, 20f)] private float decayTime = 1.49f;
        [SerializeField][Range(0.1f, 2f)] private float decayHFRatio = 0.83f;
        [SerializeField][Range(-10000, 1000)] private int reflections = -2602;
        [SerializeField][Range(0f, 0.3f)] private float reflectionsDelay = 0.007f;
        [SerializeField][Range(-10000, 2000)] private int reverb = 200;
        [SerializeField][Range(0f, 0.1f)] private float reverbDelay = 0.011f;
        [SerializeField][Range(0f, 100f)] private float diffusion = 100f;
        [SerializeField][Range(0f, 100f)] private float density = 100f;
        [SerializeField][Range(1000f, 20000f)] private float hfReference = 5000f;
        
        private AudioReverbFilter reverbFilter;
        private Transform listenerTransform;
        
        private void Awake()
        {
            // Find or create reverb filter on listener
            AudioListener listener = FindObjectOfType<AudioListener>();
            if (listener != null)
            {
                listenerTransform = listener.transform;
                reverbFilter = listener.GetComponent<AudioReverbFilter>();
                if (reverbFilter == null)
                {
                    reverbFilter = listener.gameObject.AddComponent<AudioReverbFilter>();
                }
            }
        }
        
        private void Update()
        {
            if (listenerTransform == null || reverbFilter == null)
                return;
            
            float distance = Vector3.Distance(transform.position, listenerTransform.position);
            
            if (distance <= zoneRadius + blendDistance)
            {
                UpdateReverbFilter(distance);
            }
        }
        
        private void UpdateReverbFilter(float distance)
        {
            // Calculate blend factor
            float blend = 1f;
            if (distance > zoneRadius)
            {
                blend = 1f - ((distance - zoneRadius) / blendDistance);
                blend = Mathf.Clamp01(blend);
            }
            
            if (useCustomParameters)
            {
                ApplyCustomParameters(blend);
            }
            else
            {
                ApplyPreset(blend);
            }
        }
        
        private void ApplyCustomParameters(float blend)
        {
            reverbFilter.room = Mathf.RoundToInt(Mathf.Lerp(reverbFilter.room, room, blend));
            reverbFilter.roomHF = Mathf.RoundToInt(Mathf.Lerp(reverbFilter.roomHF, roomHF, blend));
            reverbFilter.decayTime = Mathf.Lerp(reverbFilter.decayTime, decayTime, blend);
            reverbFilter.decayHFRatio = Mathf.Lerp(reverbFilter.decayHFRatio, decayHFRatio, blend);
            reverbFilter.reflections = Mathf.RoundToInt(Mathf.Lerp(reverbFilter.reflections, reflections, blend));
            reverbFilter.reflectionsDelay = Mathf.Lerp(reverbFilter.reflectionsDelay, reflectionsDelay, blend);
            reverbFilter.reverb = Mathf.RoundToInt(Mathf.Lerp(reverbFilter.reverb, reverb, blend));
            reverbFilter.reverbDelay = Mathf.Lerp(reverbFilter.reverbDelay, reverbDelay, blend);
            reverbFilter.diffusion = Mathf.Lerp(reverbFilter.diffusion, diffusion, blend);
            reverbFilter.density = Mathf.Lerp(reverbFilter.density, density, blend);
            reverbFilter.hfReference = Mathf.Lerp(reverbFilter.hfReference, hfReference, blend);
        }
        
        private void ApplyPreset(float blend)
        {
            switch (reverbType)
            {
                case ReverbPreset.Room:
                    SetPresetValues(-1000, -454, 0.4f, 0.83f, -1646, 0.002f, 53, 0.003f, 100, 100, 5000f);
                    break;
                case ReverbPreset.Cave:
                    SetPresetValues(-1000, 0, 2.91f, 1.3f, -602, 0.015f, -302, 0.022f, 100, 100, 5000f);
                    break;
                case ReverbPreset.Cathedral:
                    SetPresetValues(-1000, -800, 2.92f, 0.79f, -1300, 0.03f, -200, 0.049f, 100, 100, 5000f);
                    break;
                case ReverbPreset.Tunnel:
                    SetPresetValues(-1000, 0, 0.74f, 0.83f, -300, 0.051f, -300, 0.047f, 100, 100, 5000f);
                    break;
                case ReverbPreset.Underwater:
                    SetPresetValues(-1000, -4000, 1.49f, 0.1f, -449, 0.007f, 1700, 0.011f, 100, 100, 5000f);
                    break;
                case ReverbPreset.Forest:
                    SetPresetValues(-1000, -3300, 1.49f, 0.54f, -2560, 0.162f, -613, 0.088f, 79, 100, 5000f);
                    break;
                case ReverbPreset.Mountains:
                    SetPresetValues(-1000, -2500, 1.49f, 0.21f, -2780, 0.3f, -2014, 0.1f, 27, 100, 5000f);
                    break;
            }
        }
        
        private void SetPresetValues(int room, int roomHF, float decayTime, float decayHFRatio,
            int reflections, float reflectionsDelay, int reverb, float reverbDelay,
            float diffusion, float density, float hfReference)
        {
            reverbFilter.room = room;
            reverbFilter.roomHF = roomHF;
            reverbFilter.decayTime = decayTime;
            reverbFilter.decayHFRatio = decayHFRatio;
            reverbFilter.reflections = reflections;
            reverbFilter.reflectionsDelay = reflectionsDelay;
            reverbFilter.reverb = reverb;
            reverbFilter.reverbDelay = reverbDelay;
            reverbFilter.diffusion = diffusion;
            reverbFilter.density = density;
            reverbFilter.hfReference = hfReference;
        }
        
        /// <summary>
        /// Get zone priority
        /// </summary>
        public int GetPriority()
        {
            return priority;
        }
        
        private void OnDrawGizmosSelected()
        {
            // Zone radius
            Gizmos.color = new Color(0f, 1f, 1f, 0.3f);
            Gizmos.DrawWireSphere(transform.position, zoneRadius);
            
            // Blend distance
            Gizmos.color = new Color(0f, 1f, 1f, 0.1f);
            Gizmos.DrawWireSphere(transform.position, zoneRadius + blendDistance);
        }
    }
}'''
    
    def generate_audio_trigger(self) -> str:
        """
        Generate AudioTrigger
        
        Features:
        - Enter/exit audio triggers
        - One-shot sounds
        - Looping ambient sounds
        - Random variations
        """
        
        return '''using UnityEngine;

namespace Game.Audio
{
    /// <summary>
    /// Audio trigger zone
    /// </summary>
    [RequireComponent(typeof(Collider))]
    public class AudioTrigger : MonoBehaviour
    {
        public enum TriggerType
        {
            OnEnter,
            OnExit,
            WhileInside
        }
        
        [Header("Trigger Settings")]
        [SerializeField] private TriggerType triggerType = TriggerType.OnEnter;
        [SerializeField] private string playerTag = "Player";
        
        [Header("Audio Settings")]
        [SerializeField] private AudioClip[] clips;
        [SerializeField] private bool randomizeClip = true;
        [SerializeField][Range(0f, 1f)] private float volume = 1f;
        [SerializeField] private bool randomizePitch = false;
        [SerializeField][Range(0.5f, 1.5f)] private float minPitch = 0.9f;
        [SerializeField][Range(0.5f, 1.5f)] private float maxPitch = 1.1f;
        
        [Header("Looping Settings")]
        [SerializeField] private bool loop = false;
        [SerializeField] private float fadeInDuration = 1f;
        [SerializeField] private float fadeOutDuration = 1f;
        
        [Header("3D Settings")]
        [SerializeField] private bool use3D = true;
        [SerializeField] private float minDistance = 1f;
        [SerializeField] private float maxDistance = 50f;
        
        [Header("Cooldown")]
        [SerializeField] private bool useCooldown = false;
        [SerializeField] private float cooldownDuration = 2f;
        
        private AudioSource audioSource;
        private float lastTriggerTime = -999f;
        private bool isInsideTrigger = false;
        
        private void Awake()
        {
            audioSource = gameObject.AddComponent<AudioSource>();
            audioSource.playOnAwake = false;
            audioSource.loop = loop;
            audioSource.volume = 0f;
            
            if (use3D)
            {
                audioSource.spatialBlend = 1f;
                audioSource.minDistance = minDistance;
                audioSource.maxDistance = maxDistance;
                audioSource.rolloffMode = AudioRolloffMode.Linear;
            }
            else
            {
                audioSource.spatialBlend = 0f;
            }
            
            // Ensure collider is trigger
            Collider col = GetComponent<Collider>();
            col.isTrigger = true;
        }
        
        private void OnTriggerEnter(Collider other)
        {
            if (!other.CompareTag(playerTag))
                return;
            
            isInsideTrigger = true;
            
            if (triggerType == TriggerType.OnEnter)
            {
                PlayAudio();
            }
            else if (triggerType == TriggerType.WhileInside)
            {
                if (loop)
                {
                    PlayLoopingAudio();
                }
            }
        }
        
        private void OnTriggerExit(Collider other)
        {
            if (!other.CompareTag(playerTag))
                return;
            
            isInsideTrigger = false;
            
            if (triggerType == TriggerType.OnExit)
            {
                PlayAudio();
            }
            else if (triggerType == TriggerType.WhileInside && loop)
            {
                StopLoopingAudio();
            }
        }
        
        private void PlayAudio()
        {
            if (clips.Length == 0)
                return;
            
            // Check cooldown
            if (useCooldown && Time.time - lastTriggerTime < cooldownDuration)
                return;
            
            lastTriggerTime = Time.time;
            
            // Select clip
            AudioClip clip = randomizeClip ? 
                clips[Random.Range(0, clips.Length)] : 
                clips[0];
            
            // Set pitch
            float pitch = randomizePitch ? 
                Random.Range(minPitch, maxPitch) : 
                1f;
            
            audioSource.clip = clip;
            audioSource.pitch = pitch;
            audioSource.volume = volume;
            audioSource.Play();
        }
        
        private void PlayLoopingAudio()
        {
            if (clips.Length == 0)
                return;
            
            AudioClip clip = randomizeClip ? 
                clips[Random.Range(0, clips.Length)] : 
                clips[0];
            
            float pitch = randomizePitch ? 
                Random.Range(minPitch, maxPitch) : 
                1f;
            
            audioSource.clip = clip;
            audioSource.pitch = pitch;
            audioSource.Play();
            
            StopAllCoroutines();
            StartCoroutine(FadeIn());
        }
        
        private void StopLoopingAudio()
        {
            StopAllCoroutines();
            StartCoroutine(FadeOut());
        }
        
        private System.Collections.IEnumerator FadeIn()
        {
            float elapsed = 0f;
            
            while (elapsed < fadeInDuration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / fadeInDuration;
                audioSource.volume = Mathf.Lerp(0f, volume, t);
                yield return null;
            }
            
            audioSource.volume = volume;
        }
        
        private System.Collections.IEnumerator FadeOut()
        {
            float startVolume = audioSource.volume;
            float elapsed = 0f;
            
            while (elapsed < fadeOutDuration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / fadeOutDuration;
                audioSource.volume = Mathf.Lerp(startVolume, 0f, t);
                yield return null;
            }
            
            audioSource.volume = 0f;
            audioSource.Stop();
        }
        
        private void OnDrawGizmosSelected()
        {
            Collider col = GetComponent<Collider>();
            if (col != null)
            {
                Gizmos.color = new Color(1f, 0.5f, 0f, 0.5f);
                
                if (col is BoxCollider)
                {
                    BoxCollider box = col as BoxCollider;
                    Gizmos.matrix = transform.localToWorldMatrix;
                    Gizmos.DrawCube(box.center, box.size);
                }
                else if (col is SphereCollider)
                {
                    SphereCollider sphere = col as SphereCollider;
                    Gizmos.DrawSphere(transform.position + sphere.center, sphere.radius);
                }
            }
        }
    }
}'''
    
    def generate_spatial_audio_mixer(self) -> str:
        """
        Generate SpatialAudioMixer
        
        Features:
        - Distance-based mixing
        - Priority system
        - Max simultaneous sources
        - Culling distant sounds
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.Audio
{
    /// <summary>
    /// Spatial audio mixer with culling
    /// </summary>
    public class SpatialAudioMixer : MonoBehaviour
    {
        [System.Serializable]
        public class AudioSourceInfo
        {
            public AudioSource source;
            public int priority = 0;
            public float maxDistance = 50f;
            public float lastDistance;
            public bool wasCulled;
        }
        
        [Header("Settings")]
        [SerializeField] private int maxSimultaneousSounds = 32;
        [SerializeField] private float cullDistance = 100f;
        [SerializeField] private float updateInterval = 0.5f;
        
        private List<AudioSourceInfo> audioSources = new List<AudioSourceInfo>();
        private Transform listenerTransform;
        private float updateTimer;
        
        private void Start()
        {
            AudioListener listener = FindObjectOfType<AudioListener>();
            if (listener != null)
            {
                listenerTransform = listener.transform;
            }
        }
        
        private void Update()
        {
            if (listenerTransform == null)
                return;
            
            updateTimer += Time.deltaTime;
            if (updateTimer >= updateInterval)
            {
                updateTimer = 0f;
                UpdateAudioSources();
            }
        }
        
        /// <summary>
        /// Register audio source
        /// </summary>
        public void RegisterAudioSource(AudioSource source, int priority = 0, float maxDistance = 50f)
        {
            if (source == null)
                return;
            
            AudioSourceInfo info = new AudioSourceInfo
            {
                source = source,
                priority = priority,
                maxDistance = maxDistance,
                wasCulled = false
            };
            
            audioSources.Add(info);
        }
        
        /// <summary>
        /// Unregister audio source
        /// </summary>
        public void UnregisterAudioSource(AudioSource source)
        {
            audioSources.RemoveAll(info => info.source == source);
        }
        
        private void UpdateAudioSources()
        {
            // Calculate distances
            foreach (var info in audioSources)
            {
                if (info.source == null)
                    continue;
                
                info.lastDistance = Vector3.Distance(
                    listenerTransform.position,
                    info.source.transform.position
                );
            }
            
            // Sort by priority and distance
            var sorted = audioSources
                .Where(info => info.source != null)
                .OrderBy(info => -info.priority) // Higher priority first
                .ThenBy(info => info.lastDistance) // Closer sounds first
                .ToList();
            
            // Apply culling
            int activeCount = 0;
            foreach (var info in sorted)
            {
                bool shouldBeCulled = false;
                
                // Cull by distance
                if (info.lastDistance > cullDistance)
                {
                    shouldBeCulled = true;
                }
                // Cull by max simultaneous limit
                else if (activeCount >= maxSimultaneousSounds)
                {
                    shouldBeCulled = true;
                }
                
                // Apply culling
                if (shouldBeCulled && !info.wasCulled)
                {
                    info.source.Pause();
                    info.wasCulled = true;
                }
                else if (!shouldBeCulled && info.wasCulled)
                {
                    info.source.UnPause();
                    info.wasCulled = false;
                }
                
                if (!shouldBeCulled)
                {
                    activeCount++;
                }
            }
        }
        
        /// <summary>
        /// Get active source count
        /// </summary>
        public int GetActiveSourceCount()
        {
            return audioSources.Count(info => info.source != null && info.source.isPlaying && !info.wasCulled);
        }
        
        /// <summary>
        /// Get culled source count
        /// </summary>
        public int GetCulledSourceCount()
        {
            return audioSources.Count(info => info.source != null && info.wasCulled);
        }
    }
}'''
    
    def generate_all_spatial_systems(self) -> dict:
        """Generate all spatial audio systems"""
        
        return {
            "AudioOcclusion.cs": self.generate_audio_occlusion(),
            "AudioReverbZone.cs": self.generate_audio_reverb_zone(),
            "AudioTrigger.cs": self.generate_audio_trigger(),
            "SpatialAudioMixer.cs": self.generate_spatial_audio_mixer()
        }


if __name__ == "__main__":
    generator = SpatialAudioGenerator()
    
    print("Unity Audio Intelligence - 3D Audio & Spatial Sound")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. AudioOcclusion - Raycast-based audio occlusion")
    print("  2. AudioReverbZone - Custom reverb zones")
    print("  3. AudioTrigger - Audio trigger zones")
    print("  4. SpatialAudioMixer - Distance-based mixing & culling")
    print("\n" + "=" * 60)
