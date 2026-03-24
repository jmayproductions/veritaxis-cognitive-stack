using UnityEngine;
using UnityEngine.UI;
using System.Collections;

/// <summary>
/// Cinematic Letterbox Effect
/// </summary>
public class CinematicLetterbox : MonoBehaviour
{
    public static CinematicLetterbox Instance { get; private set; }
    
    [Header("References")]
    public RectTransform topBar;
    public RectTransform bottomBar;
    
    [Header("Settings")]
    public float barSize = 100f;
    public float animationTime = 1f;
    public AnimationCurve animationCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    
    [Header("Color")]
    public Color barColor = Color.black;
    
    private bool isShowing = false;
    private Coroutine animationCoroutine;
    
    void Awake()
    {
        if (Instance == null)
            Instance = this;
        else
            Destroy(gameObject);
    }
    
    void Start()
    {
        SetupBars();
        Hide(true); // Hide instantly at start
    }
    
    void SetupBars()
    {
        if (topBar != null)
        {
            Image topImage = topBar.GetComponent<Image>();
            if (topImage != null)
                topImage.color = barColor;
        }
        
        if (bottomBar != null)
        {
            Image bottomImage = bottomBar.GetComponent<Image>();
            if (bottomImage != null)
                bottomImage.color = barColor;
        }
    }
    
    public void Show()
    {
        if (animationCoroutine != null)
            StopCoroutine(animationCoroutine);
        
        animationCoroutine = StartCoroutine(AnimateBars(true));
    }
    
    public void Hide(bool instant = false)
    {
        if (instant)
        {
            SetBarsSize(0f);
            isShowing = false;
        }
        else
        {
            if (animationCoroutine != null)
                StopCoroutine(animationCoroutine);
            
            animationCoroutine = StartCoroutine(AnimateBars(false));
        }
    }
    
    IEnumerator AnimateBars(bool show)
    {
        float elapsed = 0f;
        float startSize = show ? 0f : barSize;
        float targetSize = show ? barSize : 0f;
        
        while (elapsed < animationTime)
        {
            elapsed += Time.deltaTime;
            float t = Mathf.Clamp01(elapsed / animationTime);
            float curveValue = animationCurve.Evaluate(t);
            
            float currentSize = Mathf.Lerp(startSize, targetSize, curveValue);
            SetBarsSize(currentSize);
            
            yield return null;
        }
        
        SetBarsSize(targetSize);
        isShowing = show;
    }
    
    void SetBarsSize(float size)
    {
        if (topBar != null)
        {
            topBar.sizeDelta = new Vector2(topBar.sizeDelta.x, size);
        }
        
        if (bottomBar != null)
        {
            bottomBar.sizeDelta = new Vector2(bottomBar.sizeDelta.x, size);
        }
    }
    
    public void Toggle()
    {
        if (isShowing)
            Hide();
        else
            Show();
    }
    
    public bool IsShowing => isShowing;
}
