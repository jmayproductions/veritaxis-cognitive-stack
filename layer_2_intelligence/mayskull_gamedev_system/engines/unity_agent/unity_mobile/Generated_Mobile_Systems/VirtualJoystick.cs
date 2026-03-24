using UnityEngine;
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
