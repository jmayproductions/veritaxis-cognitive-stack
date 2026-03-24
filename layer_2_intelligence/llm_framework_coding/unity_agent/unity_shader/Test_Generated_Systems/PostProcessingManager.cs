using UnityEngine;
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
