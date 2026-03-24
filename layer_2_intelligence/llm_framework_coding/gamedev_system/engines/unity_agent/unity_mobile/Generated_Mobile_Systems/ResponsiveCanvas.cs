using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// Responsive canvas scaler for different mobile screen sizes
/// </summary>
[RequireComponent(typeof(CanvasScaler))]
public class ResponsiveCanvas : MonoBehaviour
{
    [Header("Reference Resolution")]
    public Vector2 referenceResolution = new Vector2(1080, 1920);
    
    [Header("Orientation Settings")]
    public bool autoDetectOrientation = true;
    public Vector2 landscapeResolution = new Vector2(1920, 1080);
    public Vector2 portraitResolution = new Vector2(1080, 1920);
    
    [Header("Safe Area")]
    public bool respectSafeArea = true;
    
    private CanvasScaler canvasScaler;
    private ScreenOrientation lastOrientation;
    
    void Start()
    {
        canvasScaler = GetComponent<CanvasScaler>();
        SetupCanvasScaler();
        lastOrientation = Screen.orientation;
    }
    
    void Update()
    {
        if (autoDetectOrientation && Screen.orientation != lastOrientation)
        {
            OnOrientationChanged();
            lastOrientation = Screen.orientation;
        }
    }
    
    void SetupCanvasScaler()
    {
        canvasScaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        canvasScaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight;
        
        UpdateReferenceResolution();
    }
    
    void OnOrientationChanged()
    {
        UpdateReferenceResolution();
        Debug.Log($"Orientation changed to {Screen.orientation}");
    }
    
    void UpdateReferenceResolution()
    {
        bool isLandscape = Screen.width > Screen.height;
        
        if (autoDetectOrientation)
        {
            canvasScaler.referenceResolution = isLandscape ? landscapeResolution : portraitResolution;
            
            // Adjust match mode based on orientation
            canvasScaler.matchWidthOrHeight = isLandscape ? 0f : 1f;
        }
        else
        {
            canvasScaler.referenceResolution = referenceResolution;
        }
    }
    
    public void SetOrientation(ScreenOrientation orientation)
    {
        Screen.orientation = orientation;
    }
}
