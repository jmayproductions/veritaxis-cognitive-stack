"""
Unity Input System - Action & Gesture Generator
Module #183

Generates action combo and gesture recognition systems.
"""


class InputActionGenerator:
    """Generator for action and gesture systems"""
    
    def generate_combo_system(self) -> str:
        """
        Generate Combo System
        
        Input combo detection
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;
using UnityEngine.Events;

/// <summary>
/// Combo System - Input combo detection
/// Part of Module #183: Unity Input System
/// </summary>
public class ComboSystem : MonoBehaviour
{
    [Header("Combo Settings")]
    [SerializeField] private List<ComboSequence> combos = new List<ComboSequence>();
    [SerializeField] private float comboTimeout = 1f;
    [SerializeField] private bool allowPartialCombos = false;
    
    [Header("Events")]
    public UnityEvent<string> onComboExecuted;
    
    private List<InputEntry> inputSequence;
    private float lastInputTime;
    
    [System.Serializable]
    public class ComboSequence
    {
        public string comboName;
        public List<KeyCode> sequence = new List<KeyCode>();
        public bool requireExactTiming = false;
        public float timingWindow = 0.5f;
        public UnityEvent onComboTriggered;
    }
    
    private class InputEntry
    {
        public KeyCode key;
        public float timestamp;
    }
    
    private void Awake()
    {
        Initialize();
    }
    
    private void Initialize()
    {
        inputSequence = new List<InputEntry>();
    }
    
    private void Update()
    {
        CheckForInput();
        CheckForTimeout();
        CheckForCombos();
    }
    
    /// <summary>
    /// Check for input
    /// </summary>
    private void CheckForInput()
    {
        // Check all keys
        foreach (KeyCode key in System.Enum.GetValues(typeof(KeyCode)))
        {
            if (Input.GetKeyDown(key))
            {
                AddInput(key);
            }
        }
    }
    
    /// <summary>
    /// Add input
    /// </summary>
    private void AddInput(KeyCode key)
    {
        inputSequence.Add(new InputEntry
        {
            key = key,
            timestamp = Time.time
        });
        
        lastInputTime = Time.time;
    }
    
    /// <summary>
    /// Check for timeout
    /// </summary>
    private void CheckForTimeout()
    {
        if (inputSequence.Count > 0 && Time.time - lastInputTime > comboTimeout)
        {
            inputSequence.Clear();
        }
    }
    
    /// <summary>
    /// Check for combos
    /// </summary>
    private void CheckForCombos()
    {
        foreach (var combo in combos)
        {
            if (IsComboMatch(combo))
            {
                ExecuteCombo(combo);
                inputSequence.Clear();
                break;
            }
        }
    }
    
    /// <summary>
    /// Is combo match
    /// </summary>
    private bool IsComboMatch(ComboSequence combo)
    {
        if (inputSequence.Count < combo.sequence.Count)
        {
            return false;
        }
        
        // Get last N inputs
        int startIndex = inputSequence.Count - combo.sequence.Count;
        List<InputEntry> recentInputs = inputSequence.GetRange(startIndex, combo.sequence.Count);
        
        // Check sequence match
        for (int i = 0; i < combo.sequence.Count; i++)
        {
            if (recentInputs[i].key != combo.sequence[i])
            {
                return false;
            }
        }
        
        // Check timing if required
        if (combo.requireExactTiming)
        {
            for (int i = 1; i < recentInputs.Count; i++)
            {
                float timeDiff = recentInputs[i].timestamp - recentInputs[i - 1].timestamp;
                if (timeDiff > combo.timingWindow)
                {
                    return false;
                }
            }
        }
        
        return true;
    }
    
    /// <summary>
    /// Execute combo
    /// </summary>
    private void ExecuteCombo(ComboSequence combo)
    {
        Debug.Log($"[Combo] Executed: {combo.comboName}");
        
        onComboExecuted?.Invoke(combo.comboName);
        combo.onComboTriggered?.Invoke();
    }
    
    /// <summary>
    /// Register combo
    /// </summary>
    public void RegisterCombo(string name, List<KeyCode> sequence, UnityAction callback)
    {
        ComboSequence combo = new ComboSequence
        {
            comboName = name,
            sequence = sequence,
            onComboTriggered = new UnityEvent()
        };
        
        combo.onComboTriggered.AddListener(callback);
        combos.Add(combo);
    }
    
    /// <summary>
    /// Clear input sequence
    /// </summary>
    public void ClearSequence()
    {
        inputSequence.Clear();
    }
}
'''
    
    def generate_gesture_detector(self) -> str:
        """
        Generate Gesture Detector
        
        Touch gesture recognition
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using UnityEngine.Events;

/// <summary>
/// Gesture Detector - Touch gesture recognition
/// Part of Module #183: Unity Input System
/// </summary>
public class GestureDetector : MonoBehaviour
{
    [Header("Gesture Settings")]
    [SerializeField] private bool enableSwipeGestures = true;
    [SerializeField] private bool enablePinchGestures = true;
    [SerializeField] private bool enableTapGestures = true;
    
    [Header("Swipe Settings")]
    [SerializeField] private float swipeThreshold = 50f;
    [SerializeField] private float maxSwipeTime = 1f;
    
    [Header("Pinch Settings")]
    [SerializeField] private float pinchThreshold = 10f;
    
    [Header("Tap Settings")]
    [SerializeField] private float doubleTapMaxTime = 0.3f;
    [SerializeField] private float tapMaxDistance = 20f;
    
    [Header("Events")]
    public UnityEvent<Vector2> onSwipe;
    public UnityEvent<SwipeDirection> onSwipeDirection;
    public UnityEvent<float> onPinch;
    public UnityEvent<Vector2> onTap;
    public UnityEvent<Vector2> onDoubleTap;
    public UnityEvent<Vector2> onLongPress;
    
    private Vector2 touchStartPos;
    private float touchStartTime;
    private float lastTapTime;
    private Vector2 lastTapPos;
    private bool isLongPress;
    
    private Vector2 touch1PrevPos;
    private Vector2 touch2PrevPos;
    
    public enum SwipeDirection
    {
        Up,
        Down,
        Left,
        Right
    }
    
    private void Update()
    {
        // Mouse input for testing
        if (Input.GetMouseButtonDown(0))
        {
            OnTouchBegan(Input.mousePosition);
        }
        else if (Input.GetMouseButton(0))
        {
            OnTouchMoved(Input.mousePosition);
        }
        else if (Input.GetMouseButtonUp(0))
        {
            OnTouchEnded(Input.mousePosition);
        }
        
        // Touch input
        if (Input.touchCount > 0)
        {
            HandleTouchInput();
        }
    }
    
    /// <summary>
    /// Handle touch input
    /// </summary>
    private void HandleTouchInput()
    {
        Touch touch = Input.GetTouch(0);
        
        switch (touch.phase)
        {
            case TouchPhase.Began:
                OnTouchBegan(touch.position);
                break;
                
            case TouchPhase.Moved:
                OnTouchMoved(touch.position);
                break;
                
            case TouchPhase.Ended:
                OnTouchEnded(touch.position);
                break;
        }
        
        // Pinch detection
        if (enablePinchGestures && Input.touchCount == 2)
        {
            DetectPinch();
        }
    }
    
    /// <summary>
    /// On touch began
    /// </summary>
    private void OnTouchBegan(Vector2 position)
    {
        touchStartPos = position;
        touchStartTime = Time.time;
        isLongPress = false;
    }
    
    /// <summary>
    /// On touch moved
    /// </summary>
    private void OnTouchMoved(Vector2 position)
    {
        float distance = Vector2.Distance(touchStartPos, position);
        
        if (distance > tapMaxDistance)
        {
            isLongPress = false;
        }
    }
    
    /// <summary>
    /// On touch ended
    /// </summary>
    private void OnTouchEnded(Vector2 position)
    {
        float duration = Time.time - touchStartTime;
        float distance = Vector2.Distance(touchStartPos, position);
        
        // Swipe detection
        if (enableSwipeGestures && distance > swipeThreshold && duration < maxSwipeTime)
        {
            DetectSwipe(position);
        }
        // Tap detection
        else if (enableTapGestures && distance < tapMaxDistance)
        {
            DetectTap(position, duration);
        }
    }
    
    /// <summary>
    /// Detect swipe
    /// </summary>
    private void DetectSwipe(Vector2 endPos)
    {
        Vector2 swipeVector = endPos - touchStartPos;
        Vector2 swipeDirection = swipeVector.normalized;
        
        onSwipe?.Invoke(swipeDirection);
        
        // Determine swipe direction
        float angle = Vector2.SignedAngle(Vector2.right, swipeDirection);
        
        if (angle > -45f && angle <= 45f)
        {
            onSwipeDirection?.Invoke(SwipeDirection.Right);
        }
        else if (angle > 45f && angle <= 135f)
        {
            onSwipeDirection?.Invoke(SwipeDirection.Up);
        }
        else if (angle > 135f || angle <= -135f)
        {
            onSwipeDirection?.Invoke(SwipeDirection.Left);
        }
        else
        {
            onSwipeDirection?.Invoke(SwipeDirection.Down);
        }
    }
    
    /// <summary>
    /// Detect tap
    /// </summary>
    private void DetectTap(Vector2 position, float duration)
    {
        // Double tap
        if (Time.time - lastTapTime < doubleTapMaxTime && 
            Vector2.Distance(position, lastTapPos) < tapMaxDistance)
        {
            onDoubleTap?.Invoke(position);
            lastTapTime = 0f; // Reset to prevent triple tap
        }
        // Long press
        else if (duration > 0.5f)
        {
            onLongPress?.Invoke(position);
        }
        // Single tap
        else
        {
            onTap?.Invoke(position);
            lastTapTime = Time.time;
            lastTapPos = position;
        }
    }
    
    /// <summary>
    /// Detect pinch
    /// </summary>
    private void DetectPinch()
    {
        Touch touch1 = Input.GetTouch(0);
        Touch touch2 = Input.GetTouch(1);
        
        if (touch1.phase == TouchPhase.Began || touch2.phase == TouchPhase.Began)
        {
            touch1PrevPos = touch1.position;
            touch2PrevPos = touch2.position;
            return;
        }
        
        if (touch1.phase == TouchPhase.Moved || touch2.phase == TouchPhase.Moved)
        {
            float prevDistance = Vector2.Distance(touch1PrevPos, touch2PrevPos);
            float currentDistance = Vector2.Distance(touch1.position, touch2.position);
            
            float delta = currentDistance - prevDistance;
            
            if (Mathf.Abs(delta) > pinchThreshold)
            {
                onPinch?.Invoke(delta);
            }
            
            touch1PrevPos = touch1.position;
            touch2PrevPos = touch2.position;
        }
    }
    
    /// <summary>
    /// Enable gesture type
    /// </summary>
    public void EnableGesture(string gestureType, bool enable)
    {
        switch (gestureType.ToLower())
        {
            case "swipe":
                enableSwipeGestures = enable;
                break;
            case "pinch":
                enablePinchGestures = enable;
                break;
            case "tap":
                enableTapGestures = enable;
                break;
        }
    }
}
'''
    
    def generate_all_input_action_systems(self) -> dict:
        """Generate all action and gesture systems"""
        return {
            "ComboSystem.cs": self.generate_combo_system(),
            "GestureDetector.cs": self.generate_gesture_detector(),
        }
