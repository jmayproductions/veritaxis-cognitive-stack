"""
Unity Particle & VFX Intelligence - Screen Effects Generators
Module #171

Generates Unity C# code for screen effects and post-processing:
- Screen shake
- Camera effects
- Post-processing controller
- Fullscreen effects
"""


class ScreenEffectsGenerator:
    """Generate Unity C# code for screen effects"""
    
    def __init__(self):
        self.namespace = "Game.VFX"
    
    def generate_screen_shake(self) -> str:
        """
        Generate ScreenShake
        
        Features:
        - Camera shake effects
        - Multiple shake types
        - Trauma system
        - Smooth damping
        """
        
        return '''using UnityEngine;

namespace Game.VFX
{
    /// <summary>
    /// Camera screen shake system
    /// </summary>
    public class ScreenShake : MonoBehaviour
    {
        public enum ShakeType
        {
            Random,
            Perlin,
            Sine,
            Explosion
        }
        
        [Header("Settings")]
        [SerializeField] private Camera targetCamera;
        [SerializeField] private float traumaDecay = 1f;
        [SerializeField] private float maxOffset = 2f;
        [SerializeField] private float maxRotation = 5f;
        
        [Header("Perlin Noise")]
        [SerializeField] private float perlinSpeed = 1f;
        [SerializeField] private float perlinScale = 1f;
        
        private float trauma = 0f;
        private Vector3 originalPosition;
        private Quaternion originalRotation;
        private float perlinSeed;
        
        private void Awake()
        {
            if (targetCamera == null)
            {
                targetCamera = Camera.main;
            }
            
            perlinSeed = Random.Range(0f, 1000f);
        }
        
        private void Start()
        {
            if (targetCamera != null)
            {
                originalPosition = targetCamera.transform.localPosition;
                originalRotation = targetCamera.transform.localRotation;
            }
        }
        
        private void Update()
        {
            if (trauma > 0f)
            {
                trauma = Mathf.Max(0f, trauma - traumaDecay * Time.deltaTime);
                ApplyShake();
            }
            else
            {
                ResetCamera();
            }
        }
        
        private void ApplyShake()
        {
            if (targetCamera == null)
                return;
            
            float shake = trauma * trauma;
            
            Vector3 offset = GetShakeOffset(shake);
            Vector3 rotation = GetShakeRotation(shake);
            
            targetCamera.transform.localPosition = originalPosition + offset;
            targetCamera.transform.localRotation = originalRotation * Quaternion.Euler(rotation);
        }
        
        private Vector3 GetShakeOffset(float intensity)
        {
            return new Vector3(
                Random.Range(-1f, 1f),
                Random.Range(-1f, 1f),
                0f
            ) * maxOffset * intensity;
        }
        
        private Vector3 GetShakeRotation(float intensity)
        {
            return new Vector3(
                Random.Range(-1f, 1f),
                Random.Range(-1f, 1f),
                Random.Range(-1f, 1f)
            ) * maxRotation * intensity;
        }
        
        private void ResetCamera()
        {
            if (targetCamera == null)
                return;
            
            targetCamera.transform.localPosition = Vector3.Lerp(
                targetCamera.transform.localPosition,
                originalPosition,
                Time.deltaTime * 5f
            );
            
            targetCamera.transform.localRotation = Quaternion.Slerp(
                targetCamera.transform.localRotation,
                originalRotation,
                Time.deltaTime * 5f
            );
        }
        
        /// <summary>
        /// Add trauma (0-1)
        /// </summary>
        public void AddTrauma(float amount)
        {
            trauma = Mathf.Clamp01(trauma + amount);
        }
        
        /// <summary>
        /// Shake with specific intensity and duration
        /// </summary>
        public void Shake(float intensity, float duration)
        {
            StartCoroutine(ShakeCoroutine(intensity, duration));
        }
        
        /// <summary>
        /// Quick shake preset
        /// </summary>
        public void ShakeLight()
        {
            AddTrauma(0.3f);
        }
        
        public void ShakeMedium()
        {
            AddTrauma(0.6f);
        }
        
        public void ShakeHeavy()
        {
            AddTrauma(1f);
        }
        
        /// <summary>
        /// Directional shake (explosion)
        /// </summary>
        public void ShakeDirectional(Vector3 direction, float intensity)
        {
            StartCoroutine(DirectionalShakeCoroutine(direction, intensity));
        }
        
        private System.Collections.IEnumerator ShakeCoroutine(float intensity, float duration)
        {
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = 1f - (elapsed / duration);
                AddTrauma(intensity * t * Time.deltaTime);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
        }
        
        private System.Collections.IEnumerator DirectionalShakeCoroutine(Vector3 direction, float intensity)
        {
            float duration = 0.5f;
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = 1f - (elapsed / duration);
                
                if (targetCamera != null)
                {
                    Vector3 offset = direction.normalized * intensity * t * maxOffset;
                    targetCamera.transform.localPosition = originalPosition + offset;
                }
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            ResetCamera();
        }
        
        /// <summary>
        /// Perlin noise shake
        /// </summary>
        public void ShakePerlin(float intensity, float duration)
        {
            StartCoroutine(PerlinShakeCoroutine(intensity, duration));
        }
        
        private System.Collections.IEnumerator PerlinShakeCoroutine(float intensity, float duration)
        {
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = elapsed * perlinSpeed;
                
                float x = (Mathf.PerlinNoise(perlinSeed, t) - 0.5f) * 2f;
                float y = (Mathf.PerlinNoise(perlinSeed + 1f, t) - 0.5f) * 2f;
                float z = (Mathf.PerlinNoise(perlinSeed + 2f, t) - 0.5f) * 2f;
                
                Vector3 offset = new Vector3(x, y, 0f) * maxOffset * intensity;
                Vector3 rotation = new Vector3(y, x, z) * maxRotation * intensity;
                
                if (targetCamera != null)
                {
                    targetCamera.transform.localPosition = originalPosition + offset;
                    targetCamera.transform.localRotation = originalRotation * Quaternion.Euler(rotation);
                }
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            ResetCamera();
        }
    }
}'''
    
    def generate_camera_effects(self) -> str:
        """
        Generate CameraEffects
        
        Features:
        - FOV changes
        - Zoom effects
        - Vignette
        - Chromatic aberration
        """
        
        return '''using UnityEngine;
using UnityEngine.Rendering.PostProcessing;

namespace Game.VFX
{
    /// <summary>
    /// Camera visual effects controller
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public class CameraEffects : MonoBehaviour
    {
        [Header("Camera")]
        [SerializeField] private Camera targetCamera;
        [SerializeField] private float defaultFOV = 60f;
        
        [Header("FOV Effects")]
        [SerializeField] private float fovSpeed = 5f;
        
        [Header("Post Processing")]
        [SerializeField] private PostProcessVolume postProcessVolume;
        [SerializeField] private PostProcessProfile postProcessProfile;
        
        private float targetFOV;
        private Vignette vignette;
        private ChromaticAberration chromaticAberration;
        private LensDistortion lensDistortion;
        private DepthOfField depthOfField;
        
        private void Awake()
        {
            if (targetCamera == null)
            {
                targetCamera = GetComponent<Camera>();
            }
            
            defaultFOV = targetCamera.fieldOfView;
            targetFOV = defaultFOV;
            
            SetupPostProcessing();
        }
        
        private void SetupPostProcessing()
        {
            if (postProcessVolume == null)
            {
                postProcessVolume = GetComponent<PostProcessVolume>();
            }
            
            if (postProcessVolume != null && postProcessVolume.profile != null)
            {
                postProcessVolume.profile.TryGetSettings(out vignette);
                postProcessVolume.profile.TryGetSettings(out chromaticAberration);
                postProcessVolume.profile.TryGetSettings(out lensDistortion);
                postProcessVolume.profile.TryGetSettings(out depthOfField);
            }
        }
        
        private void Update()
        {
            UpdateFOV();
        }
        
        private void UpdateFOV()
        {
            if (targetCamera != null)
            {
                targetCamera.fieldOfView = Mathf.Lerp(
                    targetCamera.fieldOfView,
                    targetFOV,
                    Time.deltaTime * fovSpeed
                );
            }
        }
        
        /// <summary>
        /// Set FOV
        /// </summary>
        public void SetFOV(float fov)
        {
            targetFOV = fov;
        }
        
        /// <summary>
        /// Reset FOV to default
        /// </summary>
        public void ResetFOV()
        {
            targetFOV = defaultFOV;
        }
        
        /// <summary>
        /// Zoom effect
        /// </summary>
        public void Zoom(float amount, float duration)
        {
            StartCoroutine(ZoomCoroutine(amount, duration));
        }
        
        private System.Collections.IEnumerator ZoomCoroutine(float amount, float duration)
        {
            float startFOV = targetCamera.fieldOfView;
            float endFOV = defaultFOV - amount;
            float elapsed = 0f;
            
            while (elapsed < duration / 2f)
            {
                float t = elapsed / (duration / 2f);
                targetFOV = Mathf.Lerp(startFOV, endFOV, t);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            elapsed = 0f;
            
            while (elapsed < duration / 2f)
            {
                float t = elapsed / (duration / 2f);
                targetFOV = Mathf.Lerp(endFOV, defaultFOV, t);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            targetFOV = defaultFOV;
        }
        
        /// <summary>
        /// Speed lines effect (FOV pulse)
        /// </summary>
        public void SpeedLines(float intensity)
        {
            float fovChange = intensity * 20f;
            SetFOV(defaultFOV + fovChange);
        }
        
        /// <summary>
        /// Set vignette intensity
        /// </summary>
        public void SetVignette(float intensity)
        {
            if (vignette != null)
            {
                vignette.intensity.value = intensity;
            }
        }
        
        /// <summary>
        /// Vignette pulse effect
        /// </summary>
        public void VignettePulse(float intensity, float duration)
        {
            StartCoroutine(VignettePulseCoroutine(intensity, duration));
        }
        
        private System.Collections.IEnumerator VignettePulseCoroutine(float intensity, float duration)
        {
            if (vignette == null)
                yield break;
            
            float startIntensity = vignette.intensity.value;
            float elapsed = 0f;
            
            while (elapsed < duration / 2f)
            {
                float t = elapsed / (duration / 2f);
                vignette.intensity.value = Mathf.Lerp(startIntensity, intensity, t);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            elapsed = 0f;
            
            while (elapsed < duration / 2f)
            {
                float t = elapsed / (duration / 2f);
                vignette.intensity.value = Mathf.Lerp(intensity, startIntensity, t);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            vignette.intensity.value = startIntensity;
        }
        
        /// <summary>
        /// Set chromatic aberration
        /// </summary>
        public void SetChromaticAberration(float intensity)
        {
            if (chromaticAberration != null)
            {
                chromaticAberration.intensity.value = intensity;
            }
        }
        
        /// <summary>
        /// Impact effect (chromatic aberration + vignette)
        /// </summary>
        public void ImpactEffect(float intensity, float duration)
        {
            StartCoroutine(ImpactEffectCoroutine(intensity, duration));
        }
        
        private System.Collections.IEnumerator ImpactEffectCoroutine(float intensity, float duration)
        {
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = 1f - (elapsed / duration);
                
                if (chromaticAberration != null)
                {
                    chromaticAberration.intensity.value = intensity * t;
                }
                
                if (vignette != null)
                {
                    vignette.intensity.value = 0.4f + (intensity * 0.3f * t);
                }
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            if (chromaticAberration != null)
            {
                chromaticAberration.intensity.value = 0f;
            }
            
            if (vignette != null)
            {
                vignette.intensity.value = 0.4f;
            }
        }
        
        /// <summary>
        /// Set lens distortion
        /// </summary>
        public void SetLensDistortion(float intensity)
        {
            if (lensDistortion != null)
            {
                lensDistortion.intensity.value = intensity;
            }
        }
        
        /// <summary>
        /// Set depth of field focus
        /// </summary>
        public void SetDepthOfFieldFocus(float distance)
        {
            if (depthOfField != null)
            {
                depthOfField.focusDistance.value = distance;
            }
        }
        
        /// <summary>
        /// Enable/disable depth of field
        /// </summary>
        public void SetDepthOfFieldEnabled(bool enabled)
        {
            if (depthOfField != null)
            {
                depthOfField.enabled.value = enabled;
            }
        }
    }
}'''
    
    def generate_fullscreen_effects(self) -> str:
        """
        Generate FullscreenEffects
        
        Features:
        - Flash effects
        - Fade in/out
        - Color overlay
        - Distortion waves
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;

namespace Game.VFX
{
    /// <summary>
    /// Fullscreen overlay effects
    /// </summary>
    public class FullscreenEffects : MonoBehaviour
    {
        private static FullscreenEffects instance;
        public static FullscreenEffects Instance
        {
            get
            {
                if (instance == null)
                {
                    GameObject go = new GameObject("FullscreenEffects");
                    instance = go.AddComponent<FullscreenEffects>();
                }
                return instance;
            }
        }
        
        [Header("Setup")]
        [SerializeField] private Canvas overlayCanvas;
        [SerializeField] private Image overlayImage;
        
        private void Awake()
        {
            if (instance == null)
            {
                instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else if (instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            SetupCanvas();
        }
        
        private void SetupCanvas()
        {
            if (overlayCanvas == null)
            {
                GameObject canvasObj = new GameObject("OverlayCanvas");
                canvasObj.transform.SetParent(transform);
                
                overlayCanvas = canvasObj.AddComponent<Canvas>();
                overlayCanvas.renderMode = RenderMode.ScreenSpaceOverlay;
                overlayCanvas.sortingOrder = 9999;
                
                canvasObj.AddComponent<CanvasScaler>();
                canvasObj.AddComponent<GraphicRaycaster>();
            }
            
            if (overlayImage == null)
            {
                GameObject imageObj = new GameObject("OverlayImage");
                imageObj.transform.SetParent(overlayCanvas.transform);
                
                overlayImage = imageObj.AddComponent<Image>();
                
                RectTransform rect = overlayImage.GetComponent<RectTransform>();
                rect.anchorMin = Vector2.zero;
                rect.anchorMax = Vector2.one;
                rect.sizeDelta = Vector2.zero;
                rect.anchoredPosition = Vector2.zero;
                
                overlayImage.color = Color.clear;
            }
        }
        
        /// <summary>
        /// Flash screen with color
        /// </summary>
        public void Flash(Color color, float duration)
        {
            StopAllCoroutines();
            StartCoroutine(FlashCoroutine(color, duration));
        }
        
        private System.Collections.IEnumerator FlashCoroutine(Color color, float duration)
        {
            overlayImage.color = color;
            
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = elapsed / duration;
                Color currentColor = color;
                currentColor.a = Mathf.Lerp(color.a, 0f, t);
                overlayImage.color = currentColor;
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            overlayImage.color = Color.clear;
        }
        
        /// <summary>
        /// Damage flash (red)
        /// </summary>
        public void DamageFlash()
        {
            Flash(new Color(1f, 0f, 0f, 0.5f), 0.2f);
        }
        
        /// <summary>
        /// Heal flash (green)
        /// </summary>
        public void HealFlash()
        {
            Flash(new Color(0f, 1f, 0f, 0.3f), 0.3f);
        }
        
        /// <summary>
        /// White flash
        /// </summary>
        public void WhiteFlash()
        {
            Flash(Color.white, 0.15f);
        }
        
        /// <summary>
        /// Fade to black
        /// </summary>
        public void FadeOut(float duration, System.Action onComplete = null)
        {
            StopAllCoroutines();
            StartCoroutine(FadeCoroutine(Color.clear, Color.black, duration, onComplete));
        }
        
        /// <summary>
        /// Fade from black
        /// </summary>
        public void FadeIn(float duration, System.Action onComplete = null)
        {
            StopAllCoroutines();
            StartCoroutine(FadeCoroutine(Color.black, Color.clear, duration, onComplete));
        }
        
        /// <summary>
        /// Fade between colors
        /// </summary>
        public void Fade(Color from, Color to, float duration, System.Action onComplete = null)
        {
            StopAllCoroutines();
            StartCoroutine(FadeCoroutine(from, to, duration, onComplete));
        }
        
        private System.Collections.IEnumerator FadeCoroutine(Color from, Color to, float duration, System.Action onComplete)
        {
            overlayImage.color = from;
            
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = elapsed / duration;
                overlayImage.color = Color.Lerp(from, to, t);
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            overlayImage.color = to;
            onComplete?.Invoke();
        }
        
        /// <summary>
        /// Color overlay
        /// </summary>
        public void SetColorOverlay(Color color)
        {
            overlayImage.color = color;
        }
        
        /// <summary>
        /// Clear overlay
        /// </summary>
        public void ClearOverlay()
        {
            overlayImage.color = Color.clear;
        }
        
        /// <summary>
        /// Pulse effect
        /// </summary>
        public void Pulse(Color color, float frequency, float duration)
        {
            StopAllCoroutines();
            StartCoroutine(PulseCoroutine(color, frequency, duration));
        }
        
        private System.Collections.IEnumerator PulseCoroutine(Color color, float frequency, float duration)
        {
            float elapsed = 0f;
            
            while (elapsed < duration)
            {
                float t = Mathf.Sin(elapsed * frequency * Mathf.PI * 2f) * 0.5f + 0.5f;
                Color currentColor = color;
                currentColor.a *= t;
                overlayImage.color = currentColor;
                
                elapsed += Time.deltaTime;
                yield return null;
            }
            
            overlayImage.color = Color.clear;
        }
    }
}'''
    
    def generate_all_screen_effects(self) -> dict:
        """Generate all screen effects"""
        
        return {
            "ScreenShake.cs": self.generate_screen_shake(),
            "CameraEffects.cs": self.generate_camera_effects(),
            "FullscreenEffects.cs": self.generate_fullscreen_effects()
        }


if __name__ == "__main__":
    generator = ScreenEffectsGenerator()
    
    print("Unity Particle & VFX Intelligence - Screen Effects")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. ScreenShake - Camera shake with trauma system")
    print("  2. CameraEffects - FOV, zoom, post-processing")
    print("  3. FullscreenEffects - Flash, fade, color overlay")
    print("\n" + "=" * 60)
