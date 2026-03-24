#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using System.Collections.Generic;

namespace ARVRSystems.VRSystems
{
    /// <summary>
    /// VR 3D UI interaction system
    /// Handles canvas raycasting and pointer events
    /// Compatible with Unity UI and XR Interaction Toolkit
    /// 
    /// Usage:
    /// - Attach to XR controller
    /// - Configure UI canvas
    /// - Handles button clicks and UI interaction
    /// 
    /// Example:
    /// uiInteraction.OnUIElementHovered += HandleHover;
    /// uiInteraction.OnUIElementClicked += HandleClick;
    /// uiInteraction.SetUILayerMask(uiLayer);
    /// </summary>
    public class VRUIInteraction : MonoBehaviour
    {
        [Header("UI Settings")]
        [SerializeField] private LayerMask uiLayerMask = 1 << 5; // UI layer
        [SerializeField] private float maxUIDistance = 10f;
        [SerializeField] private bool autoSelectCanvas = true;
        
        [Header("Pointer Visual")]
        [SerializeField] private LineRenderer pointerLine;
        [SerializeField] private GameObject pointerDot;
        [SerializeField] private Color normalColor = Color.white;
        [SerializeField] private Color hoverColor = Color.cyan;
        [SerializeField] private Color pressedColor = Color.green;
        
        [Header("Input")]
        [SerializeField] private string clickButton = "Fire1";
        [SerializeField] private bool useControllerTrigger = true;
        
        [Header("Haptic Feedback")]
        [SerializeField] private bool enableHaptics = true;
        [SerializeField] private float hoverHapticIntensity = 0.1f;
        [SerializeField] private float clickHapticIntensity = 0.3f;
        [SerializeField] private float hapticDuration = 0.1f;
        
        private Canvas currentCanvas;
        private GraphicRaycaster currentRaycaster;
        private EventSystem eventSystem;
        private PointerEventData pointerEventData;
        
        private GameObject currentHoverTarget;
        private bool isPointerDown = false;
        private XRController xrController;
        
        // Events
        public System.Action<GameObject> OnUIElementHovered;
        public System.Action<GameObject> OnUIElementUnhovered;
        public System.Action<GameObject> OnUIElementClicked;
        public System.Action<GameObject> OnUIElementPressed;
        public System.Action<GameObject> OnUIElementReleased;
        
        private void Start()
        {
            InitializeUIInteraction();
        }
        
        private void InitializeUIInteraction()
        {
            // Get or create EventSystem
            eventSystem = FindObjectOfType<EventSystem>();
            if (eventSystem == null)
            {
                GameObject eventSystemObj = new GameObject("EventSystem");
                eventSystem = eventSystemObj.AddComponent<EventSystem>();
                eventSystemObj.AddComponent<StandaloneInputModule>();
            }
            
            pointerEventData = new PointerEventData(eventSystem);
            
            // Try to get XR controller component
            xrController = GetComponent<XRController>();
            
            // Initialize pointer visuals
            if (pointerLine != null)
            {
                pointerLine.startColor = normalColor;
                pointerLine.endColor = normalColor;
            }
            
            if (pointerDot != null)
            {
                pointerDot.SetActive(false);
            }
            
            // Find canvas if auto-select
            if (autoSelectCanvas)
            {
                Canvas[] canvases = FindObjectsOfType<Canvas>();
                foreach (Canvas canvas in canvases)
                {
                    if (canvas.renderMode == RenderMode.WorldSpace)
                    {
                        SetTargetCanvas(canvas);
                        break;
                    }
                }
            }
            
            Debug.Log("VR UI Interaction initialized");
        }
        
        private void Update()
        {
            UpdateUIRaycast();
            HandleInput();
            UpdatePointerVisuals();
        }
        
        private void UpdateUIRaycast()
        {
            if (currentCanvas == null || currentRaycaster == null)
                return;
            
            // Perform raycast
            Ray ray = new Ray(transform.position, transform.forward);
            RaycastHit hit;
            
            GameObject newHoverTarget = null;
            
            if (Physics.Raycast(ray, out hit, maxUIDistance, uiLayerMask))
            {
                // Check if hit a UI element
                Vector2 localPoint;
                RectTransformUtility.ScreenPointToLocalPointInRectangle(
                    currentCanvas.transform as RectTransform,
                    RectTransformUtility.WorldToScreenPoint(currentCanvas.worldCamera ?? Camera.main, hit.point),
                    currentCanvas.worldCamera ?? Camera.main,
                    out localPoint
                );
                
                pointerEventData.position = RectTransformUtility.WorldToScreenPoint(
                    currentCanvas.worldCamera ?? Camera.main,
                    hit.point
                );
                
                // Raycast UI
                List<RaycastResult> results = new List<RaycastResult>();
                currentRaycaster.Raycast(pointerEventData, results);
                
                if (results.Count > 0)
                {
                    newHoverTarget = results[0].gameObject;
                }
            }
            
            // Update hover state
            if (newHoverTarget != currentHoverTarget)
            {
                // Unhover previous
                if (currentHoverTarget != null)
                {
                    ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerExitHandler);
                    OnUIElementUnhovered?.Invoke(currentHoverTarget);
                }
                
                // Hover new
                currentHoverTarget = newHoverTarget;
                if (currentHoverTarget != null)
                {
                    ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerEnterHandler);
                    OnUIElementHovered?.Invoke(currentHoverTarget);
                    TriggerHaptic(hoverHapticIntensity);
                }
            }
        }
        
        private void HandleInput()
        {
            bool clickInput = false;
            
            if (useControllerTrigger && xrController != null)
            {
                // Use XR controller trigger
                clickInput = xrController.selectInteractionState.activatedThisFrame;
            }
            else
            {
                // Use standard input
                clickInput = Input.GetButtonDown(clickButton);
            }
            
            if (clickInput && currentHoverTarget != null)
            {
                // Pointer down
                if (!isPointerDown)
                {
                    isPointerDown = true;
                    ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerDownHandler);
                    OnUIElementPressed?.Invoke(currentHoverTarget);
                    TriggerHaptic(clickHapticIntensity);
                }
            }
            
            // Check for release
            if (useControllerTrigger && xrController != null)
            {
                if (xrController.selectInteractionState.deactivatedThisFrame && isPointerDown)
                {
                    HandlePointerRelease();
                }
            }
            else if (Input.GetButtonUp(clickButton) && isPointerDown)
            {
                HandlePointerRelease();
            }
        }
        
        private void HandlePointerRelease()
        {
            if (currentHoverTarget != null)
            {
                ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerUpHandler);
                ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerClickHandler);
                OnUIElementReleased?.Invoke(currentHoverTarget);
                OnUIElementClicked?.Invoke(currentHoverTarget);
            }
            isPointerDown = false;
        }
        
        private void UpdatePointerVisuals()
        {
            // Update pointer line
            if (pointerLine != null)
            {
                pointerLine.SetPosition(0, transform.position);
                
                Vector3 endPoint = transform.position + transform.forward * maxUIDistance;
                if (currentHoverTarget != null)
                {
                    // Point to hovered UI element
                    RaycastHit hit;
                    if (Physics.Raycast(transform.position, transform.forward, out hit, maxUIDistance, uiLayerMask))
                    {
                        endPoint = hit.point;
                    }
                }
                
                pointerLine.SetPosition(1, endPoint);
                
                // Update color based on state
                Color targetColor = normalColor;
                if (isPointerDown)
                {
                    targetColor = pressedColor;
                }
                else if (currentHoverTarget != null)
                {
                    targetColor = hoverColor;
                }
                
                pointerLine.startColor = targetColor;
                pointerLine.endColor = targetColor;
            }
            
            // Update pointer dot
            if (pointerDot != null)
            {
                if (currentHoverTarget != null)
                {
                    pointerDot.SetActive(true);
                    RaycastHit hit;
                    if (Physics.Raycast(transform.position, transform.forward, out hit, maxUIDistance, uiLayerMask))
                    {
                        pointerDot.transform.position = hit.point;
                    }
                }
                else
                {
                    pointerDot.SetActive(false);
                }
            }
        }
        
        private void TriggerHaptic(float intensity)
        {
            if (!enableHaptics || xrController == null)
                return;
            
            xrController.SendHapticImpulse(intensity, hapticDuration);
        }
        
        /// <summary>
        /// Set the target UI canvas
        /// </summary>
        public void SetTargetCanvas(Canvas canvas)
        {
            currentCanvas = canvas;
            currentRaycaster = canvas.GetComponent<GraphicRaycaster>();
            
            if (currentRaycaster == null)
            {
                currentRaycaster = canvas.gameObject.AddComponent<GraphicRaycaster>();
            }
        }
        
        /// <summary>
        /// Get currently hovered UI element
        /// </summary>
        public GameObject GetHoveredElement() => currentHoverTarget;
        
        /// <summary>
        /// Check if pointer is currently pressing
        /// </summary>
        public bool IsPointerDown() => isPointerDown;
        
        /// <summary>
        /// Set UI layer mask
        /// </summary>
        public void SetUILayerMask(LayerMask mask)
        {
            uiLayerMask = mask;
        }
        
        /// <summary>
        /// Enable or disable pointer visuals
        /// </summary>
        public void SetPointerVisualsEnabled(bool enabled)
        {
            if (pointerLine != null)
            {
                pointerLine.enabled = enabled;
            }
            if (pointerDot != null)
            {
                pointerDot.SetActive(enabled && currentHoverTarget != null);
            }
        }
    }
}
#endif
