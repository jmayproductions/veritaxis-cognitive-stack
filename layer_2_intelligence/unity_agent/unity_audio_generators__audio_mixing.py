"""
Unity Audio Intelligence - Audio Mixing & DSP
Module #169

Generates Unity C# code for audio mixing and DSP:
- Audio mixer controller
- DSP effects
- Snapshots & transitions
- Audio ducking
"""


class AudioMixingGenerator:
    """Generate Unity C# code for audio mixing and DSP systems"""
    
    def __init__(self):
        self.namespace = "Game.Audio"
    
    def generate_audio_mixer_controller(self) -> str:
        """
        Generate AudioMixerController
        
        Features:
        - Mixer parameter control
        - Snapshot transitions
        - Group volume control
        - Effects management
        """
        
        return '''using UnityEngine;
using UnityEngine.Audio;
using System.Collections;

namespace Game.Audio
{
    /// <summary>
    /// Audio mixer controller
    /// </summary>
    public class AudioMixerController : MonoBehaviour
    {
        [Header("Mixer")]
        [SerializeField] private AudioMixer audioMixer;
        
        [Header("Snapshots")]
        [SerializeField] private AudioMixerSnapshot normalSnapshot;
        [SerializeField] private AudioMixerSnapshot pausedSnapshot;
        [SerializeField] private AudioMixerSnapshot combatSnapshot;
        [SerializeField] private AudioMixerSnapshot underwaterSnapshot;
        
        [Header("Transition Settings")]
        [SerializeField] private float defaultTransitionTime = 1f;
        
        private AudioMixerSnapshot currentSnapshot;
        
        private void Start()
        {
            currentSnapshot = normalSnapshot;
            if (normalSnapshot != null)
            {
                normalSnapshot.TransitionTo(0f);
            }
        }
        
        /// <summary>
        /// Set mixer parameter
        /// </summary>
        public void SetParameter(string parameterName, float value)
        {
            if (audioMixer != null)
            {
                audioMixer.SetFloat(parameterName, value);
            }
        }
        
        /// <summary>
        /// Get mixer parameter
        /// </summary>
        public float GetParameter(string parameterName)
        {
            if (audioMixer != null)
            {
                audioMixer.GetFloat(parameterName, out float value);
                return value;
            }
            return 0f;
        }
        
        /// <summary>
        /// Set volume (0-1 converted to decibels)
        /// </summary>
        public void SetVolume(string exposedParameter, float volume)
        {
            volume = Mathf.Clamp01(volume);
            float db = volume > 0 ? 20f * Mathf.Log10(volume) : -80f;
            SetParameter(exposedParameter, db);
        }
        
        /// <summary>
        /// Transition to snapshot
        /// </summary>
        public void TransitionToSnapshot(AudioMixerSnapshot snapshot, float transitionTime = -1f)
        {
            if (snapshot == null)
                return;
            
            if (transitionTime < 0f)
                transitionTime = defaultTransitionTime;
            
            snapshot.TransitionTo(transitionTime);
            currentSnapshot = snapshot;
        }
        
        /// <summary>
        /// Transition to normal state
        /// </summary>
        public void TransitionToNormal()
        {
            TransitionToSnapshot(normalSnapshot);
        }
        
        /// <summary>
        /// Transition to paused state
        /// </summary>
        public void TransitionToPaused()
        {
            TransitionToSnapshot(pausedSnapshot);
        }
        
        /// <summary>
        /// Transition to combat state
        /// </summary>
        public void TransitionToCombat()
        {
            TransitionToSnapshot(combatSnapshot);
        }
        
        /// <summary>
        /// Transition to underwater state
        /// </summary>
        public void TransitionToUnderwater()
        {
            TransitionToSnapshot(underwaterSnapshot);
        }
        
        /// <summary>
        /// Fade parameter over time
        /// </summary>
        public void FadeParameter(string parameterName, float targetValue, float duration)
        {
            StartCoroutine(FadeParameterCoroutine(parameterName, targetValue, duration));
        }
        
        private IEnumerator FadeParameterCoroutine(string parameterName, float targetValue, float duration)
        {
            float startValue = GetParameter(parameterName);
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / duration;
                float value = Mathf.Lerp(startValue, targetValue, t);
                SetParameter(parameterName, value);
                yield return null;
            }
            
            SetParameter(parameterName, targetValue);
        }
        
        /// <summary>
        /// Get current snapshot
        /// </summary>
        public AudioMixerSnapshot GetCurrentSnapshot()
        {
            return currentSnapshot;
        }
    }
}'''
    
    def generate_audio_ducking(self) -> str:
        """
        Generate AudioDucking
        
        Features:
        - Side-chain compression
        - Volume ducking
        - Auto-ducking for dialogue
        - Configurable duck amount
        """
        
        return '''using UnityEngine;
using System.Collections;

namespace Game.Audio
{
    /// <summary>
    /// Audio ducking (side-chain compression)
    /// </summary>
    public class AudioDucking : MonoBehaviour
    {
        [Header("Target Audio Source")]
        [SerializeField] private AudioSource triggerSource;
        
        [Header("Duck Settings")]
        [SerializeField] private string duckParameter = "MusicVolume";
        [SerializeField] private float normalVolume = 0f;
        [SerializeField] private float duckedVolume = -10f;
        [SerializeField] private float duckSpeed = 5f;
        [SerializeField] private float releaseSpeed = 2f;
        
        [Header("Threshold")]
        [SerializeField] private float volumeThreshold = 0.1f;
        [SerializeField] private float checkInterval = 0.1f;
        
        private AudioMixerController mixerController;
        private bool isDucking = false;
        private float checkTimer = 0f;
        
        private void Start()
        {
            mixerController = FindObjectOfType<AudioMixerController>();
        }
        
        private void Update()
        {
            if (triggerSource == null || mixerController == null)
                return;
            
            checkTimer += Time.deltaTime;
            if (checkTimer >= checkInterval)
            {
                checkTimer = 0f;
                CheckDucking();
            }
            
            UpdateDucking();
        }
        
        private void CheckDucking()
        {
            bool shouldDuck = triggerSource.isPlaying && triggerSource.volume > volumeThreshold;
            
            if (shouldDuck != isDucking)
            {
                isDucking = shouldDuck;
            }
        }
        
        private void UpdateDucking()
        {
            float currentVolume = mixerController.GetParameter(duckParameter);
            float targetVolume = isDucking ? duckedVolume : normalVolume;
            float speed = isDucking ? duckSpeed : releaseSpeed;
            
            float newVolume = Mathf.Lerp(currentVolume, targetVolume, Time.deltaTime * speed);
            mixerController.SetParameter(duckParameter, newVolume);
        }
        
        /// <summary>
        /// Manually duck
        /// </summary>
        public void Duck()
        {
            isDucking = true;
        }
        
        /// <summary>
        /// Manually release
        /// </summary>
        public void Release()
        {
            isDucking = false;
        }
        
        /// <summary>
        /// Set ducked volume
        /// </summary>
        public void SetDuckedVolume(float volume)
        {
            duckedVolume = volume;
        }
    }
}'''
    
    def generate_audio_effects_controller(self) -> str:
        """
        Generate AudioEffectsController
        
        Features:
        - DSP effect management
        - Low/high pass filters
        - Echo and distortion
        - Effect transitions
        """
        
        return '''using UnityEngine;
using System.Collections;

namespace Game.Audio
{
    /// <summary>
    /// Audio effects controller
    /// </summary>
    public class AudioEffectsController : MonoBehaviour
    {
        [Header("Target")]
        [SerializeField] private AudioSource targetAudioSource;
        
        [Header("Low Pass Filter")]
        [SerializeField] private bool useLowPass = false;
        [SerializeField] private float lowPassCutoff = 5000f;
        [SerializeField] private float lowPassResonance = 1f;
        
        [Header("High Pass Filter")]
        [SerializeField] private bool useHighPass = false;
        [SerializeField] private float highPassCutoff = 10f;
        [SerializeField] private float highPassResonance = 1f;
        
        [Header("Echo")]
        [SerializeField] private bool useEcho = false;
        [SerializeField] private float echoDelay = 500f;
        [SerializeField] private float echoDecay = 0.5f;
        
        [Header("Distortion")]
        [SerializeField] private bool useDistortion = false;
        [SerializeField] private float distortionLevel = 0.5f;
        
        [Header("Reverb")]
        [SerializeField] private bool useReverb = false;
        [SerializeField] private AudioReverbPreset reverbPreset = AudioReverbPreset.Room;
        
        private AudioLowPassFilter lowPassFilter;
        private AudioHighPassFilter highPassFilter;
        private AudioEchoFilter echoFilter;
        private AudioDistortionFilter distortionFilter;
        private AudioReverbFilter reverbFilter;
        
        private void Awake()
        {
            if (targetAudioSource == null)
                targetAudioSource = GetComponent<AudioSource>();
            
            SetupFilters();
        }
        
        private void SetupFilters()
        {
            if (useLowPass)
            {
                lowPassFilter = GetOrAddComponent<AudioLowPassFilter>();
                lowPassFilter.cutoffFrequency = lowPassCutoff;
                lowPassFilter.lowpassResonanceQ = lowPassResonance;
            }
            
            if (useHighPass)
            {
                highPassFilter = GetOrAddComponent<AudioHighPassFilter>();
                highPassFilter.cutoffFrequency = highPassCutoff;
                highPassFilter.highpassResonanceQ = highPassResonance;
            }
            
            if (useEcho)
            {
                echoFilter = GetOrAddComponent<AudioEchoFilter>();
                echoFilter.delay = echoDelay;
                echoFilter.decayRatio = echoDecay;
            }
            
            if (useDistortion)
            {
                distortionFilter = GetOrAddComponent<AudioDistortionFilter>();
                distortionFilter.distortionLevel = distortionLevel;
            }
            
            if (useReverb)
            {
                reverbFilter = GetOrAddComponent<AudioReverbFilter>();
                reverbFilter.reverbPreset = reverbPreset;
            }
        }
        
        private T GetOrAddComponent<T>() where T : Component
        {
            T component = targetAudioSource.GetComponent<T>();
            if (component == null)
            {
                component = targetAudioSource.gameObject.AddComponent<T>();
            }
            return component;
        }
        
        /// <summary>
        /// Enable/disable low pass filter
        /// </summary>
        public void SetLowPassEnabled(bool enabled)
        {
            if (lowPassFilter != null)
            {
                lowPassFilter.enabled = enabled;
            }
        }
        
        /// <summary>
        /// Set low pass cutoff frequency
        /// </summary>
        public void SetLowPassCutoff(float frequency)
        {
            lowPassCutoff = Mathf.Clamp(frequency, 10f, 22000f);
            if (lowPassFilter != null)
            {
                lowPassFilter.cutoffFrequency = lowPassCutoff;
            }
        }
        
        /// <summary>
        /// Animate low pass cutoff
        /// </summary>
        public void AnimateLowPassCutoff(float targetFrequency, float duration)
        {
            StartCoroutine(AnimateLowPassCutoffCoroutine(targetFrequency, duration));
        }
        
        private IEnumerator AnimateLowPassCutoffCoroutine(float targetFrequency, float duration)
        {
            if (lowPassFilter == null)
                yield break;
            
            float startFrequency = lowPassFilter.cutoffFrequency;
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                elapsed += Time.deltaTime;
                float t = elapsed / duration;
                float frequency = Mathf.Lerp(startFrequency, targetFrequency, t);
                lowPassFilter.cutoffFrequency = frequency;
                yield return null;
            }
            
            lowPassFilter.cutoffFrequency = targetFrequency;
        }
        
        /// <summary>
        /// Enable/disable high pass filter
        /// </summary>
        public void SetHighPassEnabled(bool enabled)
        {
            if (highPassFilter != null)
            {
                highPassFilter.enabled = enabled;
            }
        }
        
        /// <summary>
        /// Set high pass cutoff frequency
        /// </summary>
        public void SetHighPassCutoff(float frequency)
        {
            highPassCutoff = Mathf.Clamp(frequency, 10f, 22000f);
            if (highPassFilter != null)
            {
                highPassFilter.cutoffFrequency = highPassCutoff;
            }
        }
        
        /// <summary>
        /// Enable/disable echo
        /// </summary>
        public void SetEchoEnabled(bool enabled)
        {
            if (echoFilter != null)
            {
                echoFilter.enabled = enabled;
            }
        }
        
        /// <summary>
        /// Set echo parameters
        /// </summary>
        public void SetEchoParameters(float delay, float decay)
        {
            echoDelay = Mathf.Clamp(delay, 10f, 5000f);
            echoDecay = Mathf.Clamp01(decay);
            
            if (echoFilter != null)
            {
                echoFilter.delay = echoDelay;
                echoFilter.decayRatio = echoDecay;
            }
        }
        
        /// <summary>
        /// Enable/disable distortion
        /// </summary>
        public void SetDistortionEnabled(bool enabled)
        {
            if (distortionFilter != null)
            {
                distortionFilter.enabled = enabled;
            }
        }
        
        /// <summary>
        /// Set distortion level
        /// </summary>
        public void SetDistortionLevel(float level)
        {
            distortionLevel = Mathf.Clamp01(level);
            if (distortionFilter != null)
            {
                distortionFilter.distortionLevel = distortionLevel;
            }
        }
        
        /// <summary>
        /// Enable/disable reverb
        /// </summary>
        public void SetReverbEnabled(bool enabled)
        {
            if (reverbFilter != null)
            {
                reverbFilter.enabled = enabled;
            }
        }
        
        /// <summary>
        /// Set reverb preset
        /// </summary>
        public void SetReverbPreset(AudioReverbPreset preset)
        {
            reverbPreset = preset;
            if (reverbFilter != null)
            {
                reverbFilter.reverbPreset = preset;
            }
        }
    }
}'''
    
    def generate_all_mixing_systems(self) -> dict:
        """Generate all audio mixing and DSP systems"""
        
        return {
            "AudioMixerController.cs": self.generate_audio_mixer_controller(),
            "AudioDucking.cs": self.generate_audio_ducking(),
            "AudioEffectsController.cs": self.generate_audio_effects_controller()
        }


if __name__ == "__main__":
    generator = AudioMixingGenerator()
    
    print("Unity Audio Intelligence - Audio Mixing & DSP")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. AudioMixerController - Mixer parameter & snapshot control")
    print("  2. AudioDucking - Side-chain compression & auto-ducking")
    print("  3. AudioEffectsController - DSP effects management")
    print("\n" + "=" * 60)
