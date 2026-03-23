"""
Post-Processing Generator - Module #184
Generates post-processing effect systems
"""

class PostProcessingGenerator:
    """Generates Unity post-processing systems"""
    
    @staticmethod
    def generate_postprocessing_manager():
        """Generate post-processing management system"""
        return '''using UnityEngine;
using UnityEngine.Rendering;
#if UNITY_POST_PROCESSING_STACK_V2
using UnityEngine.Rendering.PostProcessing;
#endif

/// <summary>
/// Post-processing effects manager
/// Supports bloom, color grading, depth of field, motion blur, and custom effects
/// </summary>
public class PostProcessingManager : MonoBehaviour
{
    public static PostProcessingManager Instance { get; private set; }

    #if UNITY_POST_PROCESSING_STACK_V2
    [Header("Post-Processing")]
    public PostProcessVolume volume;
    public PostProcessProfile profile;

    [Header("Effect Intensities")]
    [Range(0, 1)] public float bloomIntensity = 0.5f;
    [Range(0, 1)] public float chromaticAberrationIntensity = 0f;
    [Range(0, 1)] public float vignetteIntensity = 0.3f;
    [Range(0, 1)] public float motionBlurIntensity = 0f;

    private Bloom bloom;
    private ChromaticAberration chromaticAberration;
    private Vignette vignette;
    private MotionBlur motionBlur;
    private DepthOfField depthOfField;
    private ColorGrading colorGrading;

    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            InitializePostProcessing();
        }
        else
        {
            Destroy(gameObject);
        }
    }

    private void InitializePostProcessing()
    {
        // Get or create volume
        if (volume == null)
        {
            volume = gameObject.GetComponent<PostProcessVolume>();
            if (volume == null)
            {
                volume = gameObject.AddComponent<PostProcessVolume>();
            }
        }

        // Get or create profile
        if (profile == null && volume.profile != null)
        {
            profile = volume.profile;
        }

        if (profile != null)
        {
            // Get effect references
            profile.TryGetSettings(out bloom);
            profile.TryGetSettings(out chromaticAberration);
            profile.TryGetSettings(out vignette);
            profile.TryGetSettings(out motionBlur);
            profile.TryGetSettings(out depthOfField);
            profile.TryGetSettings(out colorGrading);
        }

        Debug.Log("PostProcessingManager initialized");
    }

    /// <summary>
    /// Enable bloom effect
    /// </summary>
    public void EnableBloom(float intensity, float threshold = 1f)
    {
        if (bloom != null)
        {
            bloom.enabled.value = true;
            bloom.intensity.value = intensity;
            bloom.threshold.value = threshold;
        }
    }

    /// <summary>
    /// Disable bloom effect
    /// </summary>
    public void DisableBloom()
    {
        if (bloom != null)
        {
            bloom.enabled.value = false;
        }
    }

    /// <summary>
    /// Animate bloom intensity
    /// </summary>
    public void AnimateBloom(float targetIntensity, float duration)
    {
        StartCoroutine(AnimateBloomCoroutine(targetIntensity, duration));
    }

    private System.Collections.IEnumerator AnimateBloomCoroutine(float target, float duration)
    {
        if (bloom == null) yield break;

        float start = bloom.intensity.value;
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            bloom.intensity.value = Mathf.Lerp(start, target, t);
            yield return null;
        }

        bloom.intensity.value = target;
    }

    /// <summary>
    /// Enable chromatic aberration
    /// </summary>
    public void EnableChromaticAberration(float intensity)
    {
        if (chromaticAberration != null)
        {
            chromaticAberration.enabled.value = true;
            chromaticAberration.intensity.value = intensity;
        }
    }

    /// <summary>
    /// Disable chromatic aberration
    /// </summary>
    public void DisableChromaticAberration()
    {
        if (chromaticAberration != null)
        {
            chromaticAberration.enabled.value = false;
        }
    }

    /// <summary>
    /// Enable vignette effect
    /// </summary>
    public void EnableVignette(float intensity, Color color)
    {
        if (vignette != null)
        {
            vignette.enabled.value = true;
            vignette.intensity.value = intensity;
            vignette.color.value = color;
        }
    }

    /// <summary>
    /// Disable vignette effect
    /// </summary>
    public void DisableVignette()
    {
        if (vignette != null)
        {
            vignette.enabled.value = false;
        }
    }

    /// <summary>
    /// Enable motion blur
    /// </summary>
    public void EnableMotionBlur(float shutterAngle)
    {
        if (motionBlur != null)
        {
            motionBlur.enabled.value = true;
            motionBlur.shutterAngle.value = shutterAngle;
        }
    }

    /// <summary>
    /// Disable motion blur
    /// </summary>
    public void DisableMotionBlur()
    {
        if (motionBlur != null)
        {
            motionBlur.enabled.value = false;
        }
    }

    /// <summary>
    /// Enable depth of field
    /// </summary>
    public void EnableDepthOfField(float focusDistance, float aperture, float focalLength)
    {
        if (depthOfField != null)
        {
            depthOfField.enabled.value = true;
            depthOfField.focusDistance.value = focusDistance;
            depthOfField.aperture.value = aperture;
            depthOfField.focalLength.value = focalLength;
        }
    }

    /// <summary>
    /// Disable depth of field
    /// </summary>
    public void DisableDepthOfField()
    {
        if (depthOfField != null)
        {
            depthOfField.enabled.value = false;
        }
    }

    /// <summary>
    /// Set color grading temperature
    /// </summary>
    public void SetTemperature(float temperature)
    {
        if (colorGrading != null)
        {
            colorGrading.temperature.value = temperature;
        }
    }

    /// <summary>
    /// Set color grading tint
    /// </summary>
    public void SetTint(float tint)
    {
        if (colorGrading != null)
        {
            colorGrading.tint.value = tint;
        }
    }

    /// <summary>
    /// Set color filter
    /// </summary>
    public void SetColorFilter(Color filter)
    {
        if (colorGrading != null)
        {
            colorGrading.colorFilter.value = filter;
        }
    }

    /// <summary>
    /// Fade to black/white
    /// </summary>
    public void FadeToColor(Color color, float duration)
    {
        StartCoroutine(FadeCoroutine(color, duration));
    }

    private System.Collections.IEnumerator FadeCoroutine(Color targetColor, float duration)
    {
        if (vignette == null) yield break;

        vignette.enabled.value = true;
        float elapsed = 0f;
        float startIntensity = vignette.intensity.value;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            vignette.intensity.value = Mathf.Lerp(startIntensity, 1f, t);
            vignette.color.value = Color.Lerp(vignette.color.value, targetColor, t);
            yield return null;
        }

        vignette.intensity.value = 1f;
        vignette.color.value = targetColor;
    }

    /// <summary>
    /// Apply damage screen effect (red vignette)
    /// </summary>
    public void DamageEffect(float duration = 0.3f)
    {
        StartCoroutine(DamageEffectCoroutine(duration));
    }

    private System.Collections.IEnumerator DamageEffectCoroutine(float duration)
    {
        if (vignette == null) yield break;

        vignette.enabled.value = true;
        float originalIntensity = vignette.intensity.value;
        Color originalColor = vignette.color.value;

        // Flash red
        vignette.intensity.value = 0.7f;
        vignette.color.value = Color.red;

        yield return new WaitForSeconds(duration);

        // Fade back
        float elapsed = 0f;
        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            vignette.intensity.value = Mathf.Lerp(0.7f, originalIntensity, t);
            vignette.color.value = Color.Lerp(Color.red, originalColor, t);
            yield return null;
        }

        vignette.intensity.value = originalIntensity;
        vignette.color.value = originalColor;
    }

    /// <summary>
    /// Apply healing screen effect (green glow)
    /// </summary>
    public void HealEffect(float duration = 0.5f)
    {
        StartCoroutine(HealEffectCoroutine(duration));
    }

    private System.Collections.IEnumerator HealEffectCoroutine(float duration)
    {
        if (bloom == null) yield break;

        float originalIntensity = bloom.intensity.value;
        bloom.enabled.value = true;

        // Flash green bloom
        bloom.intensity.value = 5f;

        yield return new WaitForSeconds(duration * 0.3f);

        // Fade back
        float elapsed = 0f;
        while (elapsed < duration * 0.7f)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / (duration * 0.7f);
            bloom.intensity.value = Mathf.Lerp(5f, originalIntensity, t);
            yield return null;
        }

        bloom.intensity.value = originalIntensity;
    }
    #else
    private void Awake()
    {
        Debug.LogWarning("Post Processing Stack V2 not installed. Install via Package Manager.");
    }
    #endif
}
'''

    @staticmethod
    def generate_camera_effects():
        """Generate camera effect systems"""
        return '''using UnityEngine;
using System.Collections;

/// <summary>
/// Camera effects system for cinematic camera control
/// Includes camera shake, zoom, and transition effects
/// </summary>
public class CameraEffects : MonoBehaviour
{
    [Header("Camera Settings")]
    public Camera targetCamera;
    public float defaultFOV = 60f;

    [Header("Shake Settings")]
    public float shakeDecay = 5f;
    private float shakeIntensity = 0f;
    private Vector3 originalPosition;

    private bool isShaking = false;
    private bool isZooming = false;

    private void Start()
    {
        if (targetCamera == null)
        {
            targetCamera = Camera.main;
        }

        if (targetCamera != null)
        {
            originalPosition = targetCamera.transform.localPosition;
            defaultFOV = targetCamera.fieldOfView;
        }
    }

    private void LateUpdate()
    {
        if (isShaking && targetCamera != null)
        {
            // Apply shake
            Vector3 shakeOffset = Random.insideUnitSphere * shakeIntensity;
            targetCamera.transform.localPosition = originalPosition + shakeOffset;

            // Decay shake
            shakeIntensity -= shakeDecay * Time.deltaTime;

            if (shakeIntensity <= 0f)
            {
                shakeIntensity = 0f;
                isShaking = false;
                targetCamera.transform.localPosition = originalPosition;
            }
        }
    }

    /// <summary>
    /// Shake camera with specified intensity and duration
    /// </summary>
    public void Shake(float intensity, float duration)
    {
        StartCoroutine(ShakeCoroutine(intensity, duration));
    }

    private IEnumerator ShakeCoroutine(float intensity, float duration)
    {
        shakeIntensity = intensity;
        isShaking = true;
        originalPosition = targetCamera.transform.localPosition;

        yield return new WaitForSeconds(duration);

        isShaking = false;
        shakeIntensity = 0f;
        targetCamera.transform.localPosition = originalPosition;
    }

    /// <summary>
    /// Zoom camera to target FOV
    /// </summary>
    public void ZoomTo(float targetFOV, float duration)
    {
        if (!isZooming)
        {
            StartCoroutine(ZoomCoroutine(targetFOV, duration));
        }
    }

    private IEnumerator ZoomCoroutine(float targetFOV, float duration)
    {
        isZooming = true;
        float startFOV = targetCamera.fieldOfView;
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            targetCamera.fieldOfView = Mathf.Lerp(startFOV, targetFOV, t);
            yield return null;
        }

        targetCamera.fieldOfView = targetFOV;
        isZooming = false;
    }

    /// <summary>
    /// Reset camera to default settings
    /// </summary>
    public void ResetCamera(float duration = 0.5f)
    {
        ZoomTo(defaultFOV, duration);
    }

    /// <summary>
    /// Punch zoom effect (quick zoom in/out)
    /// </summary>
    public void PunchZoom(float intensity, float duration)
    {
        StartCoroutine(PunchZoomCoroutine(intensity, duration));
    }

    private IEnumerator PunchZoomCoroutine(float intensity, float duration)
    {
        float startFOV = targetCamera.fieldOfView;
        float targetFOV = startFOV - intensity;
        float halfDuration = duration * 0.5f;

        // Zoom in
        float elapsed = 0f;
        while (elapsed < halfDuration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / halfDuration;
            targetCamera.fieldOfView = Mathf.Lerp(startFOV, targetFOV, t);
            yield return null;
        }

        // Zoom out
        elapsed = 0f;
        while (elapsed < halfDuration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / halfDuration;
            targetCamera.fieldOfView = Mathf.Lerp(targetFOV, startFOV, t);
            yield return null;
        }

        targetCamera.fieldOfView = startFOV;
    }

    /// <summary>
    /// Apply hit stop effect (freeze frame)
    /// </summary>
    public void HitStop(float duration)
    {
        StartCoroutine(HitStopCoroutine(duration));
    }

    private IEnumerator HitStopCoroutine(float duration)
    {
        float originalTimeScale = Time.timeScale;
        Time.timeScale = 0f;

        yield return new WaitForSecondsRealtime(duration);

        Time.timeScale = originalTimeScale;
    }

    /// <summary>
    /// Slow motion effect
    /// </summary>
    public void SlowMotion(float timeScale, float duration)
    {
        StartCoroutine(SlowMotionCoroutine(timeScale, duration));
    }

    private IEnumerator SlowMotionCoroutine(float timeScale, float duration)
    {
        float originalTimeScale = Time.timeScale;
        Time.timeScale = timeScale;

        yield return new WaitForSecondsRealtime(duration);

        Time.timeScale = originalTimeScale;
    }

    /// <summary>
    /// Flash white (impact effect)
    /// </summary>
    public void FlashWhite(float duration)
    {
        if (PostProcessingManager.Instance != null)
        {
            StartCoroutine(FlashCoroutine(Color.white, duration));
        }
    }

    private IEnumerator FlashCoroutine(Color flashColor, float duration)
    {
        // This would integrate with PostProcessingManager
        // For now, just a placeholder
        yield return new WaitForSeconds(duration);
    }
}
'''

    @staticmethod
    def generate_screen_effects():
        """Generate screen space effects"""
        return '''using UnityEngine;
using UnityEngine.UI;
using System.Collections;

/// <summary>
/// Screen-space visual effects (fades, overlays, distortions)
/// Works with UI Canvas for full-screen effects
/// </summary>
public class ScreenEffects : MonoBehaviour
{
    public static ScreenEffects Instance { get; private set; }

    [Header("UI References")]
    public Canvas canvas;
    public Image fadeImage;
    public Image overlayImage;

    [Header("Settings")]
    public float defaultFadeDuration = 1f;

    private bool isFading = false;

    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
            InitializeCanvas();
        }
        else
        {
            Destroy(gameObject);
        }
    }

    private void InitializeCanvas()
    {
        if (canvas == null)
        {
            GameObject canvasObj = new GameObject("ScreenEffectsCanvas");
            canvasObj.transform.SetParent(transform);
            canvas = canvasObj.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 9999; // Render on top
            
            canvasObj.AddComponent<CanvasScaler>();
            canvasObj.AddComponent<GraphicRaycaster>();
        }

        // Create fade image
        if (fadeImage == null)
        {
            GameObject fadeObj = new GameObject("FadeImage");
            fadeObj.transform.SetParent(canvas.transform, false);
            fadeImage = fadeObj.AddComponent<Image>();
            fadeImage.color = new Color(0, 0, 0, 0);
            
            RectTransform rt = fadeImage.GetComponent<RectTransform>();
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.sizeDelta = Vector2.zero;
        }

        // Create overlay image
        if (overlayImage == null)
        {
            GameObject overlayObj = new GameObject("OverlayImage");
            overlayObj.transform.SetParent(canvas.transform, false);
            overlayImage = overlayObj.AddComponent<Image>();
            overlayImage.color = new Color(1, 1, 1, 0);
            overlayImage.enabled = false;
            
            RectTransform rt = overlayImage.GetComponent<RectTransform>();
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.sizeDelta = Vector2.zero;
        }
    }

    /// <summary>
    /// Fade to black
    /// </summary>
    public void FadeToBlack(float duration = -1f)
    {
        if (duration < 0) duration = defaultFadeDuration;
        StartCoroutine(FadeCoroutine(Color.black, 0f, 1f, duration));
    }

    /// <summary>
    /// Fade from black
    /// </summary>
    public void FadeFromBlack(float duration = -1f)
    {
        if (duration < 0) duration = defaultFadeDuration;
        StartCoroutine(FadeCoroutine(Color.black, 1f, 0f, duration));
    }

    /// <summary>
    /// Fade to white
    /// </summary>
    public void FadeToWhite(float duration = -1f)
    {
        if (duration < 0) duration = defaultFadeDuration;
        StartCoroutine(FadeCoroutine(Color.white, 0f, 1f, duration));
    }

    /// <summary>
    /// Fade from white
    /// </summary>
    public void FadeFromWhite(float duration = -1f)
    {
        if (duration < 0) duration = defaultFadeDuration;
        StartCoroutine(FadeCoroutine(Color.white, 1f, 0f, duration));
    }

    /// <summary>
    /// Fade to custom color
    /// </summary>
    public void FadeToColor(Color color, float duration = -1f)
    {
        if (duration < 0) duration = defaultFadeDuration;
        StartCoroutine(FadeCoroutine(color, 0f, 1f, duration));
    }

    private IEnumerator FadeCoroutine(Color color, float startAlpha, float endAlpha, float duration)
    {
        isFading = true;
        float elapsed = 0f;

        Color startColor = color;
        startColor.a = startAlpha;
        Color endColor = color;
        endColor.a = endAlpha;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            fadeImage.color = Color.Lerp(startColor, endColor, t);
            yield return null;
        }

        fadeImage.color = endColor;
        isFading = false;
    }

    /// <summary>
    /// Flash screen with color
    /// </summary>
    public void Flash(Color color, float duration)
    {
        StartCoroutine(FlashCoroutine(color, duration));
    }

    private IEnumerator FlashCoroutine(Color color, float duration)
    {
        overlayImage.enabled = true;
        overlayImage.color = color;

        float elapsed = 0f;
        Color startColor = color;
        Color endColor = color;
        endColor.a = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            overlayImage.color = Color.Lerp(startColor, endColor, t);
            yield return null;
        }

        overlayImage.enabled = false;
    }

    /// <summary>
    /// Screen shake by moving UI
    /// </summary>
    public void ShakeScreen(float intensity, float duration)
    {
        StartCoroutine(ShakeCoroutine(intensity, duration));
    }

    private IEnumerator ShakeCoroutine(float intensity, float duration)
    {
        Vector3 originalPosition = canvas.transform.localPosition;
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float x = Random.Range(-1f, 1f) * intensity;
            float y = Random.Range(-1f, 1f) * intensity;
            canvas.transform.localPosition = originalPosition + new Vector3(x, y, 0);
            yield return null;
        }

        canvas.transform.localPosition = originalPosition;
    }

    /// <summary>
    /// Vignette effect (darken edges)
    /// </summary>
    public void ShowVignette(float intensity, float duration)
    {
        StartCoroutine(VignetteCoroutine(intensity, duration));
    }

    private IEnumerator VignetteCoroutine(float intensity, float duration)
    {
        // This would typically use a custom vignette shader
        // Placeholder implementation
        yield return new WaitForSeconds(duration);
    }
}
'''

    @staticmethod
    def generate_all():
        """Generate all post-processing systems"""
        return {
            'PostProcessingManager.cs': PostProcessingGenerator.generate_postprocessing_manager(),
            'CameraEffects.cs': PostProcessingGenerator.generate_camera_effects(),
            'ScreenEffects.cs': PostProcessingGenerator.generate_screen_effects(),
        }
