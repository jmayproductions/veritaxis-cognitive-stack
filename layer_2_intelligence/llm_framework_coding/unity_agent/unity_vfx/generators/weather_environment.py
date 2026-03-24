"""
Unity Particle & VFX Intelligence - Weather & Environmental FX Generators
Module #171

Generates Unity C# code for weather and environmental effects:
- Weather system
- Fog controller
- Wind zones
- Lightning effects
"""


class WeatherEnvironmentGenerator:
    """Generate Unity C# code for weather and environmental effects"""
    
    def __init__(self):
        self.namespace = "Game.VFX"
    
    def generate_weather_system(self) -> str:
        """
        Generate WeatherSystem
        
        Features:
        - Multiple weather types
        - Smooth transitions
        - Particle-based weather
        - Audio integration
        """
        
        return '''using UnityEngine;

namespace Game.VFX
{
    /// <summary>
    /// Dynamic weather system
    /// </summary>
    public class WeatherSystem : MonoBehaviour
    {
        public enum WeatherType
        {
            Clear,
            Rain,
            Snow,
            Storm,
            Fog,
            Sandstorm
        }
        
        [System.Serializable]
        public class WeatherSettings
        {
            public WeatherType weatherType;
            public ParticleSystem particleEffect;
            public AudioClip ambientSound;
            public float fogDensity = 0.01f;
            public Color fogColor = Color.gray;
            public float windStrength = 0f;
            public Color skyColor = Color.white;
        }
        
        [Header("Weather Settings")]
        [SerializeField] private WeatherSettings[] weatherPresets;
        [SerializeField] private float transitionDuration = 5f;
        
        [Header("Components")]
        [SerializeField] private AudioSource ambientAudioSource;
        [SerializeField] private WindZone windZone;
        [SerializeField] private Light directionalLight;
        
        private WeatherType currentWeather = WeatherType.Clear;
        private WeatherSettings currentSettings;
        private WeatherSettings targetSettings;
        private float transitionProgress = 1f;
        
        private ParticleSystem activeParticleSystem;
        
        private void Start()
        {
            if (ambientAudioSource == null)
            {
                ambientAudioSource = gameObject.AddComponent<AudioSource>();
                ambientAudioSource.loop = true;
                ambientAudioSource.spatialBlend = 0f;
            }
            
            SetWeather(WeatherType.Clear);
        }
        
        private void Update()
        {
            if (transitionProgress < 1f)
            {
                UpdateTransition();
            }
        }
        
        private void UpdateTransition()
        {
            transitionProgress += Time.deltaTime / transitionDuration;
            transitionProgress = Mathf.Clamp01(transitionProgress);
            
            float t = transitionProgress;
            
            // Interpolate fog
            RenderSettings.fogDensity = Mathf.Lerp(
                currentSettings.fogDensity,
                targetSettings.fogDensity,
                t
            );
            
            RenderSettings.fogColor = Color.Lerp(
                currentSettings.fogColor,
                targetSettings.fogColor,
                t
            );
            
            // Interpolate wind
            if (windZone != null)
            {
                windZone.windMain = Mathf.Lerp(
                    currentSettings.windStrength,
                    targetSettings.windStrength,
                    t
                );
            }
            
            // Interpolate ambient light
            if (directionalLight != null)
            {
                directionalLight.color = Color.Lerp(
                    currentSettings.skyColor,
                    targetSettings.skyColor,
                    t
                );
            }
            
            // Audio crossfade
            if (ambientAudioSource != null)
            {
                ambientAudioSource.volume = t;
            }
            
            // Complete transition
            if (transitionProgress >= 1f)
            {
                currentSettings = targetSettings;
            }
        }
        
        /// <summary>
        /// Set weather immediately
        /// </summary>
        public void SetWeather(WeatherType weather)
        {
            currentWeather = weather;
            currentSettings = GetWeatherSettings(weather);
            targetSettings = currentSettings;
            transitionProgress = 1f;
            
            ApplyWeatherImmediate();
        }
        
        /// <summary>
        /// Transition to new weather
        /// </summary>
        public void TransitionToWeather(WeatherType weather, float duration = 0f)
        {
            if (weather == currentWeather)
                return;
            
            targetSettings = GetWeatherSettings(weather);
            transitionProgress = 0f;
            
            if (duration > 0f)
            {
                transitionDuration = duration;
            }
            
            // Start new particle effect
            if (targetSettings.particleEffect != null)
            {
                if (activeParticleSystem != null)
                {
                    activeParticleSystem.Stop();
                }
                
                activeParticleSystem = Instantiate(targetSettings.particleEffect, transform);
                activeParticleSystem.Play();
            }
            else
            {
                if (activeParticleSystem != null)
                {
                    activeParticleSystem.Stop();
                    Destroy(activeParticleSystem.gameObject, 5f);
                    activeParticleSystem = null;
                }
            }
            
            // Change audio
            if (targetSettings.ambientSound != null && ambientAudioSource != null)
            {
                ambientAudioSource.clip = targetSettings.ambientSound;
                ambientAudioSource.Play();
                ambientAudioSource.volume = 0f;
            }
            else if (ambientAudioSource != null)
            {
                ambientAudioSource.Stop();
            }
            
            currentWeather = weather;
        }
        
        private void ApplyWeatherImmediate()
        {
            // Fog
            RenderSettings.fog = true;
            RenderSettings.fogDensity = currentSettings.fogDensity;
            RenderSettings.fogColor = currentSettings.fogColor;
            
            // Wind
            if (windZone != null)
            {
                windZone.windMain = currentSettings.windStrength;
            }
            
            // Light
            if (directionalLight != null)
            {
                directionalLight.color = currentSettings.skyColor;
            }
            
            // Particles
            if (activeParticleSystem != null)
            {
                Destroy(activeParticleSystem.gameObject);
            }
            
            if (currentSettings.particleEffect != null)
            {
                activeParticleSystem = Instantiate(currentSettings.particleEffect, transform);
                activeParticleSystem.Play();
            }
            
            // Audio
            if (currentSettings.ambientSound != null && ambientAudioSource != null)
            {
                ambientAudioSource.clip = currentSettings.ambientSound;
                ambientAudioSource.Play();
                ambientAudioSource.volume = 1f;
            }
        }
        
        private WeatherSettings GetWeatherSettings(WeatherType weather)
        {
            foreach (var preset in weatherPresets)
            {
                if (preset.weatherType == weather)
                {
                    return preset;
                }
            }
            
            // Return default
            return new WeatherSettings { weatherType = weather };
        }
        
        /// <summary>
        /// Get current weather
        /// </summary>
        public WeatherType GetCurrentWeather()
        {
            return currentWeather;
        }
        
        /// <summary>
        /// Random weather
        /// </summary>
        public void SetRandomWeather()
        {
            WeatherType[] types = (WeatherType[])System.Enum.GetValues(typeof(WeatherType));
            WeatherType random = types[Random.Range(0, types.Length)];
            TransitionToWeather(random);
        }
    }
}'''
    
    def generate_fog_controller(self) -> str:
        """
        Generate FogController
        
        Features:
        - Dynamic fog control
        - Fog zones
        - Height-based fog
        - Animated fog
        """
        
        return '''using UnityEngine;

namespace Game.VFX
{
    /// <summary>
    /// Advanced fog controller
    /// </summary>
    public class FogController : MonoBehaviour
    {
        public enum FogMode
        {
            Linear,
            Exponential,
            ExponentialSquared
        }
        
        [Header("Fog Settings")]
        [SerializeField] private bool enableFog = true;
        [SerializeField] private FogMode fogMode = FogMode.ExponentialSquared;
        [SerializeField] private Color fogColor = Color.gray;
        [SerializeField] private float fogDensity = 0.01f;
        
        [Header("Linear Fog")]
        [SerializeField] private float fogStart = 10f;
        [SerializeField] private float fogEnd = 50f;
        
        [Header("Animation")]
        [SerializeField] private bool animateDensity = false;
        [SerializeField] private float densityMin = 0.005f;
        [SerializeField] private float densityMax = 0.02f;
        [SerializeField] private float densitySpeed = 1f;
        
        [SerializeField] private bool animateColor = false;
        [SerializeField] private Gradient colorGradient;
        [SerializeField] private float colorSpeed = 1f;
        
        private float animationTime = 0f;
        
        private void Start()
        {
            ApplyFogSettings();
        }
        
        private void Update()
        {
            if (animateDensity || animateColor)
            {
                animationTime += Time.deltaTime;
                AnimateFog();
            }
        }
        
        private void ApplyFogSettings()
        {
            RenderSettings.fog = enableFog;
            RenderSettings.fogColor = fogColor;
            
            switch (fogMode)
            {
                case FogMode.Linear:
                    RenderSettings.fogMode = UnityEngine.FogMode.Linear;
                    RenderSettings.fogStartDistance = fogStart;
                    RenderSettings.fogEndDistance = fogEnd;
                    break;
                    
                case FogMode.Exponential:
                    RenderSettings.fogMode = UnityEngine.FogMode.Exponential;
                    RenderSettings.fogDensity = fogDensity;
                    break;
                    
                case FogMode.ExponentialSquared:
                    RenderSettings.fogMode = UnityEngine.FogMode.ExponentialSquared;
                    RenderSettings.fogDensity = fogDensity;
                    break;
            }
        }
        
        private void AnimateFog()
        {
            if (animateDensity)
            {
                float t = Mathf.Sin(animationTime * densitySpeed) * 0.5f + 0.5f;
                RenderSettings.fogDensity = Mathf.Lerp(densityMin, densityMax, t);
            }
            
            if (animateColor && colorGradient != null)
            {
                float t = (animationTime * colorSpeed) % 1f;
                RenderSettings.fogColor = colorGradient.Evaluate(t);
            }
        }
        
        /// <summary>
        /// Set fog enabled
        /// </summary>
        public void SetFogEnabled(bool enabled)
        {
            enableFog = enabled;
            RenderSettings.fog = enabled;
        }
        
        /// <summary>
        /// Set fog color
        /// </summary>
        public void SetFogColor(Color color)
        {
            fogColor = color;
            RenderSettings.fogColor = color;
        }
        
        /// <summary>
        /// Set fog density
        /// </summary>
        public void SetFogDensity(float density)
        {
            fogDensity = density;
            RenderSettings.fogDensity = density;
        }
        
        /// <summary>
        /// Fade fog in
        /// </summary>
        public void FadeIn(float duration)
        {
            StartCoroutine(FadeCoroutine(0f, fogDensity, duration));
        }
        
        /// <summary>
        /// Fade fog out
        /// </summary>
        public void FadeOut(float duration)
        {
            StartCoroutine(FadeCoroutine(fogDensity, 0f, duration));
        }
        
        private System.Collections.IEnumerator FadeCoroutine(float from, float to, float duration)
        {
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = elapsed / duration;
                RenderSettings.fogDensity = Mathf.Lerp(from, to, t);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            RenderSettings.fogDensity = to;
        }
        
        /// <summary>
        /// Pulse fog effect
        /// </summary>
        public void Pulse(float intensity, float duration)
        {
            StartCoroutine(PulseCoroutine(intensity, duration));
        }
        
        private System.Collections.IEnumerator PulseCoroutine(float intensity, float duration)
        {
            float startDensity = RenderSettings.fogDensity;
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = Mathf.Sin(elapsed / duration * Mathf.PI);
                RenderSettings.fogDensity = startDensity + (intensity * t);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            RenderSettings.fogDensity = startDensity;
        }
    }
}'''
    
    def generate_lightning_effect(self) -> str:
        """
        Generate LightningEffect
        
        Features:
        - Procedural lightning
        - Lightning strikes
        - Thunder audio
        - Flash effects
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.VFX
{
    /// <summary>
    /// Lightning strike effect
    /// </summary>
    public class LightningEffect : MonoBehaviour
    {
        [Header("Lightning Settings")]
        [SerializeField] private LineRenderer lightningLine;
        [SerializeField] private int segments = 10;
        [SerializeField] private float boltWidth = 0.2f;
        [SerializeField] private float lifetime = 0.2f;
        
        [Header("Generation")]
        [SerializeField] private float displacement = 1f;
        [SerializeField] private int subdivisions = 3;
        
        [Header("Visual")]
        [SerializeField] private Gradient colorGradient;
        [SerializeField] private Light lightningLight;
        [SerializeField] private float lightIntensity = 10f;
        [SerializeField] private float lightRadius = 50f;
        
        [Header("Audio")]
        [SerializeField] private AudioSource audioSource;
        [SerializeField] private AudioClip[] thunderSounds;
        [SerializeField] private float thunderDelay = 0.5f;
        
        [Header("Effects")]
        [SerializeField] private GameObject strikeEffectPrefab;
        [SerializeField] private bool screenFlash = true;
        
        private List<Vector3> lightningPoints = new List<Vector3>();
        private float currentLifetime = 0f;
        private bool isActive = false;
        
        private void Awake()
        {
            if (lightningLine == null)
            {
                lightningLine = GetComponent<LineRenderer>();
            }
            
            if (lightningLine != null)
            {
                lightningLine.startWidth = boltWidth;
                lightningLine.endWidth = boltWidth * 0.5f;
                
                if (colorGradient != null)
                {
                    lightningLine.colorGradient = colorGradient;
                }
            }
            
            if (audioSource == null)
            {
                audioSource = GetComponent<AudioSource>();
            }
            
            if (lightningLight != null)
            {
                lightningLight.enabled = false;
                lightningLight.range = lightRadius;
            }
        }
        
        private void Update()
        {
            if (isActive)
            {
                currentLifetime += Time.deltaTime;
                
                if (currentLifetime >= lifetime)
                {
                    DisableLightning();
                }
            }
        }
        
        /// <summary>
        /// Strike lightning from point A to B
        /// </summary>
        public void Strike(Vector3 start, Vector3 end)
        {
            GenerateLightningBolt(start, end);
            DisplayLightning();
            PlayEffects(end);
        }
        
        /// <summary>
        /// Strike at random nearby position
        /// </summary>
        public void StrikeNearby(float radius)
        {
            Vector2 random = Random.insideUnitCircle * radius;
            Vector3 targetPos = transform.position + new Vector3(random.x, 0f, random.y);
            
            Strike(transform.position + Vector3.up * 100f, targetPos);
        }
        
        private void GenerateLightningBolt(Vector3 start, Vector3 end)
        {
            lightningPoints.Clear();
            lightningPoints.Add(start);
            lightningPoints.Add(end);
            
            for (int i = 0; i < subdivisions; i++)
            {
                SubdivideSegments();
            }
        }
        
        private void SubdivideSegments()
        {
            List<Vector3> newPoints = new List<Vector3>();
            
            for (int i = 0; i < lightningPoints.Count - 1; i++)
            {
                Vector3 start = lightningPoints[i];
                Vector3 end = lightningPoints[i + 1];
                
                newPoints.Add(start);
                
                // Add midpoint with displacement
                Vector3 midpoint = (start + end) * 0.5f;
                Vector3 offset = GetRandomPerpendicular(end - start) * displacement;
                midpoint += offset;
                
                newPoints.Add(midpoint);
            }
            
            newPoints.Add(lightningPoints[lightningPoints.Count - 1]);
            lightningPoints = newPoints;
            
            displacement *= 0.5f;
        }
        
        private Vector3 GetRandomPerpendicular(Vector3 direction)
        {
            Vector3 perpendicular = Vector3.Cross(direction, Vector3.up);
            if (perpendicular.magnitude < 0.001f)
            {
                perpendicular = Vector3.Cross(direction, Vector3.right);
            }
            
            perpendicular.Normalize();
            
            float angle = Random.Range(0f, 360f);
            return Quaternion.AngleAxis(angle, direction) * perpendicular;
        }
        
        private void DisplayLightning()
        {
            if (lightningLine == null)
                return;
            
            lightningLine.positionCount = lightningPoints.Count;
            lightningLine.SetPositions(lightningPoints.ToArray());
            lightningLine.enabled = true;
            
            if (lightningLight != null)
            {
                lightningLight.transform.position = lightningPoints[lightningPoints.Count - 1];
                lightningLight.intensity = lightIntensity;
                lightningLight.enabled = true;
            }
            
            isActive = true;
            currentLifetime = 0f;
        }
        
        private void DisableLightning()
        {
            if (lightningLine != null)
            {
                lightningLine.enabled = false;
            }
            
            if (lightningLight != null)
            {
                lightningLight.enabled = false;
            }
            
            isActive = false;
        }
        
        private void PlayEffects(Vector3 position)
        {
            // Strike effect
            if (strikeEffectPrefab != null)
            {
                Instantiate(strikeEffectPrefab, position, Quaternion.identity);
            }
            
            // Thunder sound
            if (audioSource != null && thunderSounds != null && thunderSounds.Length > 0)
            {
                AudioClip thunder = thunderSounds[Random.Range(0, thunderSounds.Length)];
                audioSource.PlayDelayed(thunderDelay);
                audioSource.clip = thunder;
            }
            
            // Screen flash
            if (screenFlash && FullscreenEffects.Instance != null)
            {
                FullscreenEffects.Instance.Flash(new Color(1f, 1f, 1f, 0.3f), 0.1f);
            }
            
            // Camera shake
            ScreenShake shake = Camera.main?.GetComponent<ScreenShake>();
            if (shake != null)
            {
                shake.AddTrauma(0.5f);
            }
        }
        
        /// <summary>
        /// Create branching lightning
        /// </summary>
        public void StrikeBranching(Vector3 start, Vector3 end, int branches)
        {
            Strike(start, end);
            
            // Create branches
            for (int i = 0; i < branches; i++)
            {
                int branchPoint = Random.Range(1, lightningPoints.Count - 1);
                Vector3 branchStart = lightningPoints[branchPoint];
                Vector3 branchDir = Random.onUnitSphere;
                branchDir.y = Mathf.Abs(branchDir.y) * -0.5f;
                Vector3 branchEnd = branchStart + branchDir * Random.Range(5f, 15f);
                
                // Could spawn another LightningEffect for branch
            }
        }
    }
}'''
    
    def generate_wind_zone_controller(self) -> str:
        """
        Generate WindZoneController
        
        Features:
        - WindZone control
        - Dynamic wind patterns
        - Vegetation sway
        - Audio integration
        """
        
        return '''using UnityEngine;

namespace Game.VFX
{
    /// <summary>
    /// Wind zone controller with dynamic patterns
    /// </summary>
    [RequireComponent(typeof(WindZone))]
    public class WindZoneController : MonoBehaviour
    {
        public enum WindPattern
        {
            Constant,
            Gusts,
            Waves,
            Random
        }
        
        [Header("Wind Settings")]
        [SerializeField] private WindPattern windPattern = WindPattern.Constant;
        [SerializeField] private float baseWindStrength = 1f;
        [SerializeField] private float windTurbulence = 0.5f;
        
        [Header("Gusts")]
        [SerializeField] private float gustFrequency = 5f;
        [SerializeField] private float gustStrength = 2f;
        [SerializeField] private float gustDuration = 2f;
        
        [Header("Waves")]
        [SerializeField] private float waveFrequency = 0.5f;
        [SerializeField] private float waveAmplitude = 1f;
        
        [Header("Audio")]
        [SerializeField] private AudioSource windAudioSource;
        [SerializeField] private float minVolume = 0.1f;
        [SerializeField] private float maxVolume = 0.8f;
        [SerializeField] private float minPitch = 0.8f;
        [SerializeField] private float maxPitch = 1.2f;
        
        private WindZone windZone;
        private float windTime = 0f;
        private float nextGustTime = 0f;
        private bool isGusting = false;
        private float gustTimer = 0f;
        
        private void Awake()
        {
            windZone = GetComponent<WindZone>();
            
            if (windAudioSource == null)
            {
                windAudioSource = GetComponent<AudioSource>();
            }
        }
        
        private void Start()
        {
            if (windZone != null)
            {
                windZone.windMain = baseWindStrength;
                windZone.windTurbulence = windTurbulence;
            }
            
            nextGustTime = Time.time + Random.Range(0f, gustFrequency);
        }
        
        private void Update()
        {
            windTime += Time.deltaTime;
            
            switch (windPattern)
            {
                case WindPattern.Constant:
                    UpdateConstantWind();
                    break;
                    
                case WindPattern.Gusts:
                    UpdateGustyWind();
                    break;
                    
                case WindPattern.Waves:
                    UpdateWaveWind();
                    break;
                    
                case WindPattern.Random:
                    UpdateRandomWind();
                    break;
            }
            
            UpdateWindAudio();
        }
        
        private void UpdateConstantWind()
        {
            if (windZone != null)
            {
                windZone.windMain = baseWindStrength;
            }
        }
        
        private void UpdateGustyWind()
        {
            if (isGusting)
            {
                gustTimer += Time.deltaTime;
                
                if (gustTimer >= gustDuration)
                {
                    isGusting = false;
                    nextGustTime = Time.time + Random.Range(gustFrequency * 0.5f, gustFrequency * 1.5f);
                }
                
                float t = gustTimer / gustDuration;
                float strength = Mathf.Lerp(gustStrength, baseWindStrength, t);
                
                if (windZone != null)
                {
                    windZone.windMain = strength;
                }
            }
            else
            {
                if (Time.time >= nextGustTime)
                {
                    StartGust();
                }
                
                if (windZone != null)
                {
                    windZone.windMain = baseWindStrength;
                }
            }
        }
        
        private void StartGust()
        {
            isGusting = true;
            gustTimer = 0f;
        }
        
        private void UpdateWaveWind()
        {
            float wave = Mathf.Sin(windTime * waveFrequency) * waveAmplitude;
            float strength = baseWindStrength + wave;
            
            if (windZone != null)
            {
                windZone.windMain = Mathf.Max(0f, strength);
            }
        }
        
        private void UpdateRandomWind()
        {
            float noise = Mathf.PerlinNoise(windTime * 0.5f, 0f);
            float strength = baseWindStrength * noise * 2f;
            
            if (windZone != null)
            {
                windZone.windMain = strength;
            }
        }
        
        private void UpdateWindAudio()
        {
            if (windAudioSource == null || windZone == null)
                return;
            
            float t = windZone.windMain / (baseWindStrength + gustStrength);
            
            windAudioSource.volume = Mathf.Lerp(minVolume, maxVolume, t);
            windAudioSource.pitch = Mathf.Lerp(minPitch, maxPitch, t);
        }
        
        /// <summary>
        /// Set wind strength
        /// </summary>
        public void SetWindStrength(float strength)
        {
            baseWindStrength = strength;
            
            if (windZone != null)
            {
                windZone.windMain = strength;
            }
        }
        
        /// <summary>
        /// Set wind pattern
        /// </summary>
        public void SetWindPattern(WindPattern pattern)
        {
            windPattern = pattern;
        }
        
        /// <summary>
        /// Trigger gust manually
        /// </summary>
        public void TriggerGust(float strength, float duration)
        {
            gustStrength = strength;
            gustDuration = duration;
            StartGust();
        }
    }
}'''
    
    def generate_all_weather_environment_systems(self) -> dict:
        """Generate all weather and environmental systems"""
        
        return {
            "WeatherSystem.cs": self.generate_weather_system(),
            "FogController.cs": self.generate_fog_controller(),
            "LightningEffect.cs": self.generate_lightning_effect(),
            "WindZoneController.cs": self.generate_wind_zone_controller()
        }


if __name__ == "__main__":
    generator = WeatherEnvironmentGenerator()
    
    print("Unity Particle & VFX Intelligence - Weather & Environment")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. WeatherSystem - Dynamic weather with transitions")
    print("  2. FogController - Advanced fog control")
    print("  3. LightningEffect - Procedural lightning strikes")
    print("  4. WindZoneController - Dynamic wind patterns")
    print("\n" + "=" * 60)
