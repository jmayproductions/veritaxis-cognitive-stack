using UnityEngine;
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
