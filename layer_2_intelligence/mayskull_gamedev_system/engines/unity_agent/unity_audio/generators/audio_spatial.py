"""
Unity Audio System - Spatial Audio Generator
Module #182

Generates 3D spatial audio systems.
"""


class AudioSpatialGenerator:
    """Generator for spatial audio systems"""
    
    def generate_audio_3d_controller(self) -> str:
        """
        Generate Audio 3D Controller
        
        3D spatial audio management
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Audio 3D Controller - 3D spatial audio management
/// Part of Module #182: Unity Audio System
/// </summary>
public class Audio3DController : MonoBehaviour
{
    [Header("3D Audio Settings")]
    [SerializeField] private AudioSource audioSource;
    [SerializeField] private bool enable3D = true;
    [SerializeField] private float dopplerLevel = 1f;
    [SerializeField] private float spread = 0f;
    [SerializeField] private AudioRolloffMode rolloffMode = AudioRolloffMode.Logarithmic;
    
    [Header("Distance Settings")]
    [SerializeField] private float minDistance = 1f;
    [SerializeField] private float maxDistance = 500f;
    [SerializeField] private bool useCustomCurve = false;
    [SerializeField] private AnimationCurve customRolloffCurve = AnimationCurve.Linear(0, 1, 1, 0);
    
    [Header("Occlusion")]
    [SerializeField] private bool enableOcclusion = false;
    [SerializeField] private float occlusionDamping = 0.5f;
    [SerializeField] private LayerMask occlusionLayers;
    [SerializeField] private float occlusionCheckInterval = 0.1f;
    
    [Header("Reverb")]
    [SerializeField] private bool enableReverb = false;
    [SerializeField] private AudioReverbPreset reverbPreset = AudioReverbPreset.Room;
    
    private AudioReverbFilter reverbFilter;
    private AudioLowPassFilter lowPassFilter;
    private Transform listenerTransform;
    private float occlusionCheckTimer;
    private float currentOcclusion = 0f;
    
    private void Awake()
    {
        if (audioSource == null)
        {
            audioSource = GetComponent<AudioSource>();
            if (audioSource == null)
            {
                audioSource = gameObject.AddComponent<AudioSource>();
            }
        }
        
        Initialize();
    }
    
    private void Start()
    {
        listenerTransform = Camera.main?.transform;
    }
    
    private void Initialize()
    {
        // Configure 3D audio
        audioSource.spatialBlend = enable3D ? 1f : 0f;
        audioSource.dopplerLevel = dopplerLevel;
        audioSource.spread = spread;
        audioSource.rolloffMode = useCustomCurve ? AudioRolloffMode.Custom : rolloffMode;
        audioSource.minDistance = minDistance;
        audioSource.maxDistance = maxDistance;
        
        if (useCustomCurve)
        {
            audioSource.SetCustomCurve(AudioSourceCurveType.CustomRolloff, customRolloffCurve);
        }
        
        // Setup reverb
        if (enableReverb)
        {
            reverbFilter = gameObject.GetComponent<AudioReverbFilter>();
            if (reverbFilter == null)
            {
                reverbFilter = gameObject.AddComponent<AudioReverbFilter>();
            }
            reverbFilter.reverbPreset = reverbPreset;
        }
        
        // Setup occlusion
        if (enableOcclusion)
        {
            lowPassFilter = gameObject.GetComponent<AudioLowPassFilter>();
            if (lowPassFilter == null)
            {
                lowPassFilter = gameObject.AddComponent<AudioLowPassFilter>();
            }
            lowPassFilter.cutoffFrequency = 22000f;
        }
    }
    
    private void Update()
    {
        if (enableOcclusion && listenerTransform != null)
        {
            UpdateOcclusion();
        }
    }
    
    /// <summary>
    /// Update occlusion
    /// </summary>
    private void UpdateOcclusion()
    {
        occlusionCheckTimer += Time.deltaTime;
        
        if (occlusionCheckTimer >= occlusionCheckInterval)
        {
            occlusionCheckTimer = 0f;
            
            Vector3 direction = listenerTransform.position - transform.position;
            float distance = direction.magnitude;
            
            if (Physics.Raycast(transform.position, direction.normalized, out RaycastHit hit, distance, occlusionLayers))
            {
                // Occluded
                currentOcclusion = Mathf.Lerp(currentOcclusion, 1f, Time.deltaTime * 5f);
            }
            else
            {
                // Not occluded
                currentOcclusion = Mathf.Lerp(currentOcclusion, 0f, Time.deltaTime * 5f);
            }
            
            ApplyOcclusion();
        }
    }
    
    /// <summary>
    /// Apply occlusion
    /// </summary>
    private void ApplyOcclusion()
    {
        if (lowPassFilter != null)
        {
            // Reduce high frequencies when occluded
            float targetFrequency = Mathf.Lerp(22000f, 1000f, currentOcclusion * occlusionDamping);
            lowPassFilter.cutoffFrequency = targetFrequency;
        }
        
        // Reduce volume when occluded
        float volumeMultiplier = Mathf.Lerp(1f, 0.3f, currentOcclusion * occlusionDamping);
        audioSource.volume *= volumeMultiplier;
    }
    
    /// <summary>
    /// Set 3D settings
    /// </summary>
    public void Set3DSettings(float minDist, float maxDist, AudioRolloffMode rolloff)
    {
        minDistance = minDist;
        maxDistance = maxDist;
        rolloffMode = rolloff;
        
        audioSource.minDistance = minDistance;
        audioSource.maxDistance = maxDistance;
        audioSource.rolloffMode = rolloff;
    }
    
    /// <summary>
    /// Set doppler level
    /// </summary>
    public void SetDopplerLevel(float level)
    {
        dopplerLevel = Mathf.Clamp01(level);
        audioSource.dopplerLevel = dopplerLevel;
    }
    
    /// <summary>
    /// Set spread
    /// </summary>
    public void SetSpread(float spreadValue)
    {
        spread = Mathf.Clamp(spreadValue, 0f, 360f);
        audioSource.spread = spread;
    }
    
    /// <summary>
    /// Enable/disable 3D
    /// </summary>
    public void SetEnable3D(bool enable)
    {
        enable3D = enable;
        audioSource.spatialBlend = enable ? 1f : 0f;
    }
    
    /// <summary>
    /// Set custom rolloff curve
    /// </summary>
    public void SetCustomRolloffCurve(AnimationCurve curve)
    {
        customRolloffCurve = curve;
        useCustomCurve = true;
        audioSource.rolloffMode = AudioRolloffMode.Custom;
        audioSource.SetCustomCurve(AudioSourceCurveType.CustomRolloff, curve);
    }
    
    /// <summary>
    /// Get distance to listener
    /// </summary>
    public float GetDistanceToListener()
    {
        if (listenerTransform != null)
        {
            return Vector3.Distance(transform.position, listenerTransform.position);
        }
        return 0f;
    }
    
    /// <summary>
    /// Is audible
    /// </summary>
    public bool IsAudible()
    {
        float distance = GetDistanceToListener();
        return distance <= maxDistance;
    }
}
'''
    
    def generate_audio_zone_manager(self) -> str:
        """
        Generate Audio Zone Manager
        
        Audio zone and reverb zone management
        """
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Audio Zone Manager - Audio zones and reverb management
/// Part of Module #182: Unity Audio System
/// </summary>
public class AudioZoneManager : MonoBehaviour
{
    [Header("Zone Settings")]
    [SerializeField] private List<AudioZone> audioZones = new List<AudioZone>();
    [SerializeField] private float transitionSpeed = 2f;
    [SerializeField] private bool autoDetectZones = true;
    
    [Header("Ambient")]
    [SerializeField] private bool enableAmbientSound = true;
    [SerializeField] private float ambientVolume = 0.5f;
    
    private AudioZone currentZone;
    private AudioZone previousZone;
    private float transitionProgress = 1f;
    private Transform listenerTransform;
    private Dictionary<AudioZone, AudioSource> zoneAmbientSources;
    
    [System.Serializable]
    public class AudioZone
    {
        public string zoneName;
        public Collider zoneBounds;
        public AudioReverbPreset reverbPreset = AudioReverbPreset.Off;
        public AudioClip ambientSound;
        public float ambientVolume = 0.5f;
        public bool loopAmbient = true;
        public Color gizmoColor = Color.green;
        
        [Header("Audio Effects")]
        public bool applyLowPassFilter = false;
        public float lowPassCutoff = 5000f;
        public bool applyHighPassFilter = false;
        public float highPassCutoff = 10f;
        public bool applyEcho = false;
        public float echoDelay = 500f;
        public float echoDecay = 0.5f;
    }
    
    private void Awake()
    {
        Initialize();
    }
    
    private void Start()
    {
        listenerTransform = Camera.main?.transform;
        
        if (autoDetectZones)
        {
            DetectAudioZones();
        }
    }
    
    private void Initialize()
    {
        zoneAmbientSources = new Dictionary<AudioZone, AudioSource>();
        
        // Create ambient sources for each zone
        foreach (var zone in audioZones)
        {
            if (zone.ambientSound != null)
            {
                GameObject ambientObj = new GameObject($"Ambient_{zone.zoneName}");
                ambientObj.transform.SetParent(transform);
                AudioSource source = ambientObj.AddComponent<AudioSource>();
                
                source.clip = zone.ambientSound;
                source.loop = zone.loopAmbient;
                source.volume = 0f;
                source.spatialBlend = 0f;
                source.playOnAwake = false;
                
                zoneAmbientSources[zone] = source;
            }
        }
    }
    
    private void Update()
    {
        if (listenerTransform != null)
        {
            UpdateCurrentZone();
            UpdateZoneTransition();
        }
    }
    
    /// <summary>
    /// Detect audio zones
    /// </summary>
    private void DetectAudioZones()
    {
        AudioReverbZone[] reverbZones = FindObjectsOfType<AudioReverbZone>();
        
        foreach (var reverbZone in reverbZones)
        {
            Collider collider = reverbZone.GetComponent<Collider>();
            if (collider != null)
            {
                AudioZone zone = new AudioZone
                {
                    zoneName = reverbZone.gameObject.name,
                    zoneBounds = collider,
                    reverbPreset = reverbZone.reverbPreset
                };
                
                audioZones.Add(zone);
            }
        }
    }
    
    /// <summary>
    /// Update current zone
    /// </summary>
    private void UpdateCurrentZone()
    {
        AudioZone newZone = null;
        
        foreach (var zone in audioZones)
        {
            if (zone.zoneBounds != null && zone.zoneBounds.bounds.Contains(listenerTransform.position))
            {
                newZone = zone;
                break;
            }
        }
        
        if (newZone != currentZone)
        {
            previousZone = currentZone;
            currentZone = newZone;
            transitionProgress = 0f;
            
            if (currentZone != null)
            {
                OnEnterZone(currentZone);
            }
            
            if (previousZone != null)
            {
                OnExitZone(previousZone);
            }
        }
    }
    
    /// <summary>
    /// Update zone transition
    /// </summary>
    private void UpdateZoneTransition()
    {
        if (transitionProgress < 1f)
        {
            transitionProgress += Time.deltaTime * transitionSpeed;
            transitionProgress = Mathf.Clamp01(transitionProgress);
            
            // Fade ambient sounds
            if (enableAmbientSound)
            {
                if (previousZone != null && zoneAmbientSources.ContainsKey(previousZone))
                {
                    AudioSource prevSource = zoneAmbientSources[previousZone];
                    prevSource.volume = Mathf.Lerp(previousZone.ambientVolume * ambientVolume, 0f, transitionProgress);
                    
                    if (transitionProgress >= 1f)
                    {
                        prevSource.Stop();
                    }
                }
                
                if (currentZone != null && zoneAmbientSources.ContainsKey(currentZone))
                {
                    AudioSource currentSource = zoneAmbientSources[currentZone];
                    if (!currentSource.isPlaying)
                    {
                        currentSource.Play();
                    }
                    currentSource.volume = Mathf.Lerp(0f, currentZone.ambientVolume * ambientVolume, transitionProgress);
                }
            }
        }
    }
    
    /// <summary>
    /// On enter zone
    /// </summary>
    private void OnEnterZone(AudioZone zone)
    {
        Debug.Log($"[AudioZone] Entered: {zone.zoneName}");
        
        // Apply reverb
        AudioReverbFilter reverbFilter = listenerTransform.GetComponent<AudioReverbFilter>();
        if (reverbFilter == null)
        {
            reverbFilter = listenerTransform.gameObject.AddComponent<AudioReverbFilter>();
        }
        reverbFilter.reverbPreset = zone.reverbPreset;
        
        // Apply low pass filter
        if (zone.applyLowPassFilter)
        {
            AudioLowPassFilter lowPass = listenerTransform.GetComponent<AudioLowPassFilter>();
            if (lowPass == null)
            {
                lowPass = listenerTransform.gameObject.AddComponent<AudioLowPassFilter>();
            }
            lowPass.cutoffFrequency = zone.lowPassCutoff;
        }
        
        // Apply high pass filter
        if (zone.applyHighPassFilter)
        {
            AudioHighPassFilter highPass = listenerTransform.GetComponent<AudioHighPassFilter>();
            if (highPass == null)
            {
                highPass = listenerTransform.gameObject.AddComponent<AudioHighPassFilter>();
            }
            highPass.cutoffFrequency = zone.highPassCutoff;
        }
        
        // Apply echo
        if (zone.applyEcho)
        {
            AudioEchoFilter echo = listenerTransform.GetComponent<AudioEchoFilter>();
            if (echo == null)
            {
                echo = listenerTransform.gameObject.AddComponent<AudioEchoFilter>();
            }
            echo.delay = zone.echoDelay;
            echo.decayRatio = zone.echoDecay;
        }
    }
    
    /// <summary>
    /// On exit zone
    /// </summary>
    private void OnExitZone(AudioZone zone)
    {
        Debug.Log($"[AudioZone] Exited: {zone.zoneName}");
    }
    
    /// <summary>
    /// Get current zone
    /// </summary>
    public AudioZone GetCurrentZone() => currentZone;
    
    /// <summary>
    /// Get zone at position
    /// </summary>
    public AudioZone GetZoneAtPosition(Vector3 position)
    {
        foreach (var zone in audioZones)
        {
            if (zone.zoneBounds != null && zone.zoneBounds.bounds.Contains(position))
            {
                return zone;
            }
        }
        return null;
    }
    
    /// <summary>
    /// Register zone
    /// </summary>
    public void RegisterZone(AudioZone zone)
    {
        if (!audioZones.Contains(zone))
        {
            audioZones.Add(zone);
        }
    }
    
    /// <summary>
    /// Set ambient volume
    /// </summary>
    public void SetAmbientVolume(float volume)
    {
        ambientVolume = Mathf.Clamp01(volume);
    }
    
    private void OnDrawGizmos()
    {
        if (audioZones != null)
        {
            foreach (var zone in audioZones)
            {
                if (zone.zoneBounds != null)
                {
                    Gizmos.color = zone.gizmoColor;
                    Gizmos.DrawWireCube(zone.zoneBounds.bounds.center, zone.zoneBounds.bounds.size);
                }
            }
        }
    }
}
'''
    
    def generate_all_audio_spatial_systems(self) -> dict:
        """Generate all spatial audio systems"""
        return {
            "Audio3DController.cs": self.generate_audio_3d_controller(),
            "AudioZoneManager.cs": self.generate_audio_zone_manager(),
        }
