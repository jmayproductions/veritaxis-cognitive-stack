using UnityEngine;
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
