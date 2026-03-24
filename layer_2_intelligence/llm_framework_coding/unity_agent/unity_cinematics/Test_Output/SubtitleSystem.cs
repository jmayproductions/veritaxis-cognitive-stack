using UnityEngine;
using UnityEngine.UI;
using System.Collections;

/// <summary>
/// Subtitle System for cutscenes
/// </summary>
public class SubtitleSystem : MonoBehaviour
{
    public static SubtitleSystem Instance { get; private set; }
    
    [Header("UI References")]
    public GameObject subtitlePanel;
    public Text subtitleText;
    
    [Header("Settings")]
    public bool enableSubtitles = true;
    public float fadeInTime = 0.3f;
    public float fadeOutTime = 0.3f;
    
    [Header("Styling")]
    public Color subtitleColor = Color.white;
    public int fontSize = 24;
    
    private CanvasGroup canvasGroup;
    private Coroutine displayCoroutine;
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    void Start()
    {
        if (subtitlePanel != null)
        {
            canvasGroup = subtitlePanel.GetComponent<CanvasGroup>();
            if (canvasGroup == null)
                canvasGroup = subtitlePanel.AddComponent<CanvasGroup>();
            
            subtitlePanel.SetActive(false);
        }
        
        if (subtitleText != null)
        {
            subtitleText.color = subtitleColor;
            subtitleText.fontSize = fontSize;
        }
    }
    
    public void ShowSubtitle(string text, float duration)
    {
        if (!enableSubtitles)
            return;
        
        if (displayCoroutine != null)
            StopCoroutine(displayCoroutine);
        
        displayCoroutine = StartCoroutine(DisplaySubtitle(text, duration));
    }
    
    IEnumerator DisplaySubtitle(string text, float duration)
    {
        if (subtitlePanel != null)
            subtitlePanel.SetActive(true);
        
        if (subtitleText != null)
            subtitleText.text = text;
        
        // Fade in
        yield return FadeCanvasGroup(0f, 1f, fadeInTime);
        
        // Display duration
        yield return new WaitForSeconds(duration);
        
        // Fade out
        yield return FadeCanvasGroup(1f, 0f, fadeOutTime);
        
        if (subtitlePanel != null)
            subtitlePanel.SetActive(false);
    }
    
    IEnumerator FadeCanvasGroup(float from, float to, float duration)
    {
        if (canvasGroup == null)
            yield break;
        
        float elapsed = 0f;
        
        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = Mathf.Clamp01(elapsed / duration);
            canvasGroup.alpha = Mathf.Lerp(from, to, t);
            yield return null;
        }
        
        canvasGroup.alpha = to;
    }
    
    public void HideSubtitle()
    {
        if (displayCoroutine != null)
        {
            StopCoroutine(displayCoroutine);
            displayCoroutine = null;
        }
        
        if (subtitlePanel != null)
            subtitlePanel.SetActive(false);
    }
    
    public void SetSubtitlesEnabled(bool enabled)
    {
        enableSubtitles = enabled;
        
        if (!enabled)
        {
            HideSubtitle();
        }
    }
}
