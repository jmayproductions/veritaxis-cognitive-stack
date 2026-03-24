"""
Touch Input System Generators for Unity Mobile
"""


class TouchInputGenerator:
    """Generates mobile touch input systems"""
    
    @staticmethod
    def generate_touch_manager():
        """Generate TouchManager - unified touch input system"""
        return """using UnityEngine;
using UnityEngine.Events;
using System.Collections.Generic;

/// <summary>
/// Unified touch input manager with gesture recognition
/// </summary>
public class TouchManager : MonoBehaviour
{
    public static TouchManager Instance { get; private set; }
    
    [Header("Settings")]
    public float tapTimeThreshold = 0.3f;
    public float doubleTapTimeWindow = 0.3f;
    public float swipeDistanceThreshold = 50f;
    public float pinchDistanceThreshold = 20f;
    
    [Header("Events")]
    public UnityEvent<Vector2> OnTap;
    public UnityEvent<Vector2> OnDoubleTap;
    public UnityEvent<Vector2, Vector2> OnSwipe; // start, end
    public UnityEvent<float> OnPinch; // delta distance
    public UnityEvent<Vector2> OnDragStart;
    public UnityEvent<Vector2> OnDrag;
    public UnityEvent<Vector2> OnDragEnd;
    
    private float lastTapTime;
    private Vector2 lastTapPosition;
    private Dictionary<int, TouchData> activeTouches = new Dictionary<int, TouchData>();
    
    private class TouchData
    {
        public Vector2 startPosition;
        public float startTime;
        public bool isDragging;
    }
    
    void Awake()
    {
        if (Instance == null) Instance = this;
        else Destroy(gameObject);
    }
    
    void Update()
    {
        ProcessTouches();
        ProcessPinch();
    }
    
    void ProcessTouches()
    {
        if (Input.touchCount == 0) return;
        
        foreach (Touch touch in Input.touches)
        {
            switch (touch.phase)
            {
                case TouchPhase.Began:
                    HandleTouchBegan(touch);
                    break;
                    
                case TouchPhase.Moved:
                    HandleTouchMoved(touch);
                    break;
                    
                case TouchPhase.Ended:
                    HandleTouchEnded(touch);
                    break;
                    
                case TouchPhase.Canceled:
                    if (activeTouches.ContainsKey(touch.fingerId))
                        activeTouches.Remove(touch.fingerId);
                    break;
            }
        }
    }
    
    void HandleTouchBegan(Touch touch)
    {
        TouchData data = new TouchData
        {
            startPosition = touch.position,
            startTime = Time.time,
            isDragging = false
        };
        
        activeTouches[touch.fingerId] = data;
        OnDragStart?.Invoke(touch.position);
    }
    
    void HandleTouchMoved(Touch touch)
    {
        if (!activeTouches.ContainsKey(touch.fingerId)) return;
        
        TouchData data = activeTouches[touch.fingerId];
        
        if (!data.isDragging)
        {
            float distance = Vector2.Distance(data.startPosition, touch.position);
            if (distance > swipeDistanceThreshold * 0.5f)
            {
                data.isDragging = true;
            }
        }
        
        if (data.isDragging)
        {
            OnDrag?.Invoke(touch.position);
        }
    }
    
    void HandleTouchEnded(Touch touch)
    {
        if (!activeTouches.ContainsKey(touch.fingerId)) return;
        
        TouchData data = activeTouches[touch.fingerId];
        float touchDuration = Time.time - data.startTime;
        float distance = Vector2.Distance(data.startPosition, touch.position);
        
        // Detect gesture type
        if (touchDuration < tapTimeThreshold && distance < swipeDistanceThreshold * 0.3f)
        {
            // Tap or double tap
            float timeSinceLastTap = Time.time - lastTapTime;
            
            if (timeSinceLastTap < doubleTapTimeWindow && 
                Vector2.Distance(lastTapPosition, touch.position) < 50f)
            {
                OnDoubleTap?.Invoke(touch.position);
                lastTapTime = 0; // Reset to prevent triple tap
            }
            else
            {
                OnTap?.Invoke(touch.position);
                lastTapTime = Time.time;
                lastTapPosition = touch.position;
            }
        }
        else if (distance > swipeDistanceThreshold)
        {
            // Swipe
            OnSwipe?.Invoke(data.startPosition, touch.position);
        }
        
        if (data.isDragging)
        {
            OnDragEnd?.Invoke(touch.position);
        }
        
        activeTouches.Remove(touch.fingerId);
    }
    
    void ProcessPinch()
    {
        if (Input.touchCount != 2) return;
        
        Touch touch0 = Input.GetTouch(0);
        Touch touch1 = Input.GetTouch(1);
        
        Vector2 touch0PrevPos = touch0.position - touch0.deltaPosition;
        Vector2 touch1PrevPos = touch1.position - touch1.deltaPosition;
        
        float prevDistance = Vector2.Distance(touch0PrevPos, touch1PrevPos);
        float currentDistance = Vector2.Distance(touch0.position, touch1.position);
        
        float deltaDistance = currentDistance - prevDistance;
        
        if (Mathf.Abs(deltaDistance) > 0.5f)
        {
            OnPinch?.Invoke(deltaDistance);
        }
    }
    
    public Vector2 GetSwipeDirection(Vector2 start, Vector2 end)
    {
        return (end - start).normalized;
    }
    
    public bool IsSwipeUp(Vector2 start, Vector2 end)
    {
        Vector2 dir = GetSwipeDirection(start, end);
        return dir.y > 0.7f;
    }
    
    public bool IsSwipeDown(Vector2 start, Vector2 end)
    {
        Vector2 dir = GetSwipeDirection(start, end);
        return dir.y < -0.7f;
    }
    
    public bool IsSwipeLeft(Vector2 start, Vector2 end)
    {
        Vector2 dir = GetSwipeDirection(start, end);
        return dir.x < -0.7f;
    }
    
    public bool IsSwipeRight(Vector2 start, Vector2 end)
    {
        Vector2 dir = GetSwipeDirection(start, end);
        return dir.x > 0.7f;
    }
}
"""
    
    @staticmethod
    def generate_virtual_joystick():
        """Generate VirtualJoystick - on-screen joystick control"""
        return """using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

/// <summary>
/// Virtual joystick for mobile controls
/// </summary>
public class VirtualJoystick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
{
    [Header("References")]
    public RectTransform joystickBackground;
    public RectTransform joystickHandle;
    
    [Header("Settings")]
    public float handleRange = 50f;
    public float deadZone = 0.1f;
    public bool dynamicJoystick = false;
    public bool snapBack = true;
    
    [Header("Output")]
    public Vector2 InputDirection { get; private set; }
    public float InputMagnitude { get; private set; }
    
    private Vector2 joystickCenter;
    private Canvas canvas;
    private RectTransform canvasRect;
    
    void Start()
    {
        canvas = GetComponentInParent<Canvas>();
        canvasRect = canvas.GetComponent<RectTransform>();
        
        if (!dynamicJoystick)
        {
            joystickCenter = joystickBackground.position;
        }
    }
    
    public void OnPointerDown(PointerEventData eventData)
    {
        if (dynamicJoystick)
        {
            joystickBackground.position = eventData.position;
            joystickCenter = eventData.position;
        }
        
        OnDrag(eventData);
    }
    
    public void OnDrag(PointerEventData eventData)
    {
        Vector2 direction = eventData.position - joystickCenter;
        float distance = direction.magnitude;
        
        // Clamp to handle range
        if (distance > handleRange)
        {
            direction = direction.normalized * handleRange;
        }
        
        // Update handle position
        joystickHandle.position = joystickCenter + direction;
        
        // Calculate input
        InputDirection = direction.normalized;
        InputMagnitude = Mathf.Clamp01(distance / handleRange);
        
        // Apply dead zone
        if (InputMagnitude < deadZone)
        {
            InputDirection = Vector2.zero;
            InputMagnitude = 0f;
        }
    }
    
    public void OnPointerUp(PointerEventData eventData)
    {
        if (snapBack)
        {
            joystickHandle.position = joystickCenter;
        }
        
        InputDirection = Vector2.zero;
        InputMagnitude = 0f;
        
        if (dynamicJoystick)
        {
            joystickBackground.gameObject.SetActive(false);
        }
    }
    
    public Vector3 GetInputDirection3D()
    {
        return new Vector3(InputDirection.x, 0f, InputDirection.y);
    }
}
"""
    
    @staticmethod
    def generate_mobile_button():
        """Generate MobileButton - responsive touch button"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_all():
        """Generate all touch input systems"""
        return {
            'TouchManager.cs': TouchInputGenerator.generate_touch_manager(),
            'VirtualJoystick.cs': TouchInputGenerator.generate_virtual_joystick(),
            'MobileButton.cs': TouchInputGenerator.generate_mobile_button(),
        }
