using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

/// <summary>
/// Visual feedback for touch interactions
/// </summary>
public class TouchFeedback : MonoBehaviour
{
    [Header("References")]
    public GameObject touchIndicatorPrefab;
    public Canvas canvas;
    
    [Header("Settings")]
    public int maxIndicators = 10;
    public float indicatorLifetime = 0.5f;
    public float fadeSpeed = 2f;
    
    [Header("Visual")]
    public Color touchColor = new Color(1f, 1f, 1f, 0.5f);
    public float startScale = 0.5f;
    public float endScale = 1.5f;
    
    private Queue<GameObject> indicatorPool;
    private List<TouchIndicator> activeIndicators;
    
    private class TouchIndicator
    {
        public GameObject gameObject;
        public Image image;
        public float timeAlive;
    }
    
    void Start()
    {
        indicatorPool = new Queue<GameObject>();
        activeIndicators = new List<TouchIndicator>();
        
        if (canvas == null)
            canvas = GetComponentInParent<Canvas>();
        
        // Pre-create indicators
        for (int i = 0; i < maxIndicators; i++)
        {
            CreateIndicator();
        }
    }
    
    void Update()
    {
        // Show touch feedback
        foreach (Touch touch in Input.touches)
        {
            if (touch.phase == TouchPhase.Began)
            {
                ShowTouchFeedback(touch.position);
            }
        }
        
        // Update active indicators
        for (int i = activeIndicators.Count - 1; i >= 0; i--)
        {
            TouchIndicator indicator = activeIndicators[i];
            indicator.timeAlive += Time.deltaTime;
            
            float t = indicator.timeAlive / indicatorLifetime;
            
            // Scale up
            float scale = Mathf.Lerp(startScale, endScale, t);
            indicator.gameObject.transform.localScale = Vector3.one * scale;
            
            // Fade out
            Color color = indicator.image.color;
            color.a = Mathf.Lerp(touchColor.a, 0f, t);
            indicator.image.color = color;
            
            if (t >= 1f)
            {
                ReturnToPool(indicator);
                activeIndicators.RemoveAt(i);
            }
        }
    }
    
    void CreateIndicator()
    {
        GameObject indicator;
        
        if (touchIndicatorPrefab != null)
        {
            indicator = Instantiate(touchIndicatorPrefab, canvas.transform);
        }
        else
        {
            indicator = new GameObject("TouchIndicator");
            indicator.transform.SetParent(canvas.transform);
            Image img = indicator.AddComponent<Image>();
            img.color = touchColor;
        }
        
        indicator.SetActive(false);
        indicatorPool.Enqueue(indicator);
    }
    
    void ShowTouchFeedback(Vector2 screenPosition)
    {
        if (indicatorPool.Count == 0) return;
        
        GameObject obj = indicatorPool.Dequeue();
        obj.SetActive(true);
        
        RectTransform rectTransform = obj.GetComponent<RectTransform>();
        rectTransform.position = screenPosition;
        
        Image image = obj.GetComponent<Image>();
        image.color = touchColor;
        
        TouchIndicator indicator = new TouchIndicator
        {
            gameObject = obj,
            image = image,
            timeAlive = 0f
        };
        
        activeIndicators.Add(indicator);
    }
    
    void ReturnToPool(TouchIndicator indicator)
    {
        indicator.gameObject.SetActive(false);
        indicator.timeAlive = 0f;
        indicatorPool.Enqueue(indicator.gameObject);
    }
}
