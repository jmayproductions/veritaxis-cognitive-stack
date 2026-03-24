using UnityEngine;

/// <summary>
/// Handles safe area for devices with notches (iPhone X, etc.)
/// </summary>
[RequireComponent(typeof(RectTransform))]
public class SafeAreaHandler : MonoBehaviour
{
    [Header("Settings")]
    public bool conformX = true;
    public bool conformY = true;
    
    [Header("Debug")]
    public bool logDebugInfo = true;
    
    private RectTransform rectTransform;
    private Rect lastSafeArea;
    
    void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        ApplySafeArea();
    }
    
    void Update()
    {
        // Check if safe area changed (orientation change, etc.)
        if (lastSafeArea != Screen.safeArea)
        {
            ApplySafeArea();
        }
    }
    
    void ApplySafeArea()
    {
        Rect safeArea = Screen.safeArea;
        lastSafeArea = safeArea;
        
        Vector2 anchorMin = safeArea.position;
        Vector2 anchorMax = safeArea.position + safeArea.size;
        
        anchorMin.x /= Screen.width;
        anchorMin.y /= Screen.height;
        anchorMax.x /= Screen.width;
        anchorMax.y /= Screen.height;
        
        if (conformX)
        {
            rectTransform.anchorMin = new Vector2(anchorMin.x, rectTransform.anchorMin.y);
            rectTransform.anchorMax = new Vector2(anchorMax.x, rectTransform.anchorMax.y);
        }
        
        if (conformY)
        {
            rectTransform.anchorMin = new Vector2(rectTransform.anchorMin.x, anchorMin.y);
            rectTransform.anchorMax = new Vector2(rectTransform.anchorMax.x, anchorMax.y);
        }
        
        if (logDebugInfo)
        {
            Debug.Log($"Safe Area Applied: {safeArea}");
        }
    }
}
