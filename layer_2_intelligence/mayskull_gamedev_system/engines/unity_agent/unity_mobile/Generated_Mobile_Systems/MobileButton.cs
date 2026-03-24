using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Events;
using UnityEngine.EventSystems;

/// <summary>
/// Mobile-optimized button with visual feedback
/// </summary>
public class MobileButton : MonoBehaviour, IPointerDownHandler, IPointerUpHandler
{
    [Header("References")]
    public Image buttonImage;
    
    [Header("Settings")]
    public Color normalColor = Color.white;
    public Color pressedColor = Color.gray;
    public float pressScale = 0.9f;
    public bool useHapticFeedback = true;
    
    [Header("Events")]
    public UnityEvent OnPress;
    public UnityEvent OnRelease;
    
    private Vector3 originalScale;
    private bool isPressed;
    
    void Start()
    {
        originalScale = transform.localScale;
        
        if (buttonImage == null)
            buttonImage = GetComponent<Image>();
    }
    
    public void OnPointerDown(PointerEventData eventData)
    {
        if (isPressed) return;
        
        isPressed = true;
        
        // Visual feedback
        if (buttonImage != null)
            buttonImage.color = pressedColor;
        
        transform.localScale = originalScale * pressScale;
        
        // Haptic feedback
        if (useHapticFeedback)
        {
            #if UNITY_IOS || UNITY_ANDROID
            Handheld.Vibrate();
            #endif
        }
        
        OnPress?.Invoke();
    }
    
    public void OnPointerUp(PointerEventData eventData)
    {
        if (!isPressed) return;
        
        isPressed = false;
        
        // Visual feedback
        if (buttonImage != null)
            buttonImage.color = normalColor;
        
        transform.localScale = originalScale;
        
        OnRelease?.Invoke();
    }
}
