"""
Unity Animation & IK Intelligence - Animation State Systems
Module #168

Generates Unity C# code for animation control systems:
- Animation state machines
- Blend trees
- Animation layers
- Transitions and conditions
"""


class AnimationStateGenerator:
    """Generate Unity C# code for animation state management"""
    
    def __init__(self):
        self.namespace = "Game.Animation"
    
    def generate_animation_controller(self) -> str:
        """
        Generate AnimationController for advanced control
        
        Features:
        - Multi-layer animation
        - State management
        - Blend tree control
        - Transition conditions
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.Animation
{
    /// <summary>
    /// Advanced animation controller with layers and state management
    /// </summary>
    [RequireComponent(typeof(Animator))]
    public class AnimationController : MonoBehaviour
    {
        [Header("Components")]
        private Animator animator;
        
        [Header("State")]
        private Dictionary<string, AnimationLayer> layers = new Dictionary<string, AnimationLayer>();
        private Dictionary<string, float> parameters = new Dictionary<string, float>();
        
        public Animator Animator => animator;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
        }
        
        /// <summary>
        /// Add animation layer
        /// </summary>
        public void AddLayer(string layerName, float weight = 1f)
        {
            if (!layers.ContainsKey(layerName))
            {
                var layer = new AnimationLayer(layerName, animator, weight);
                layers.Add(layerName, layer);
            }
        }
        
        /// <summary>
        /// Set layer weight
        /// </summary>
        public void SetLayerWeight(string layerName, float weight)
        {
            if (layers.TryGetValue(layerName, out var layer))
            {
                layer.SetWeight(weight);
            }
        }
        
        /// <summary>
        /// Play animation on layer
        /// </summary>
        public void Play(string stateName, string layerName = "Base", float crossfadeDuration = 0.2f)
        {
            if (layers.TryGetValue(layerName, out var layer))
            {
                layer.Play(stateName, crossfadeDuration);
            }
            else
            {
                // Play on base layer
                animator.CrossFade(stateName, crossfadeDuration);
            }
        }
        
        /// <summary>
        /// Set float parameter
        /// </summary>
        public void SetFloat(string paramName, float value, float dampTime = 0.1f, float deltaTime = 0f)
        {
            if (deltaTime > 0f)
            {
                animator.SetFloat(paramName, value, dampTime, deltaTime);
            }
            else
            {
                animator.SetFloat(paramName, value);
            }
            
            parameters[paramName] = value;
        }
        
        /// <summary>
        /// Set integer parameter
        /// </summary>
        public void SetInt(string paramName, int value)
        {
            animator.SetInteger(paramName, value);
            parameters[paramName] = value;
        }
        
        /// <summary>
        /// Set boolean parameter
        /// </summary>
        public void SetBool(string paramName, bool value)
        {
            animator.SetBool(paramName, value);
            parameters[paramName] = value ? 1f : 0f;
        }
        
        /// <summary>
        /// Trigger animation
        /// </summary>
        public void Trigger(string triggerName)
        {
            animator.SetTrigger(triggerName);
        }
        
        /// <summary>
        /// Get current state info
        /// </summary>
        public AnimatorStateInfo GetCurrentStateInfo(int layerIndex = 0)
        {
            return animator.GetCurrentAnimatorStateInfo(layerIndex);
        }
        
        /// <summary>
        /// Check if in state
        /// </summary>
        public bool IsInState(string stateName, int layerIndex = 0)
        {
            return GetCurrentStateInfo(layerIndex).IsName(stateName);
        }
        
        /// <summary>
        /// Get parameter value
        /// </summary>
        public float GetParameter(string paramName)
        {
            return parameters.TryGetValue(paramName, out var value) ? value : 0f;
        }
        
        /// <summary>
        /// Reset all parameters
        /// </summary>
        public void ResetParameters()
        {
            foreach (var param in parameters.Keys)
            {
                SetFloat(param, 0f);
            }
        }
    }
    
    /// <summary>
    /// Animation layer for multi-layer control
    /// </summary>
    public class AnimationLayer
    {
        public string Name { get; private set; }
        private Animator animator;
        private int layerIndex;
        private float weight;
        
        public AnimationLayer(string name, Animator animator, float weight = 1f)
        {
            Name = name;
            this.animator = animator;
            this.weight = weight;
            
            // Find layer index
            layerIndex = animator.GetLayerIndex(name);
            if (layerIndex >= 0)
            {
                animator.SetLayerWeight(layerIndex, weight);
            }
        }
        
        public void SetWeight(float newWeight)
        {
            weight = Mathf.Clamp01(newWeight);
            if (layerIndex >= 0)
            {
                animator.SetLayerWeight(layerIndex, weight);
            }
        }
        
        public void Play(string stateName, float crossfadeDuration = 0.2f)
        {
            if (layerIndex >= 0)
            {
                animator.CrossFade(stateName, crossfadeDuration, layerIndex);
            }
        }
        
        public AnimatorStateInfo GetStateInfo()
        {
            return animator.GetCurrentAnimatorStateInfo(layerIndex);
        }
    }
}'''
    
    def generate_blend_tree_controller(self) -> str:
        """
        Generate BlendTreeController for smooth transitions
        
        Features:
        - 1D blend trees (walk/run)
        - 2D blend trees (directional movement)
        - Parameter interpolation
        - Smooth transitions
        """
        
        return '''using UnityEngine;

namespace Game.Animation
{
    /// <summary>
    /// Controller for blend tree parameters
    /// </summary>
    [RequireComponent(typeof(AnimationController))]
    public class BlendTreeController : MonoBehaviour
    {
        [Header("Movement Blend")]
        [SerializeField] private string speedParameter = "Speed";
        [SerializeField] private string directionXParameter = "DirectionX";
        [SerializeField] private string directionYParameter = "DirectionY";
        
        [Header("Smoothing")]
        [SerializeField] private float speedSmoothTime = 0.1f;
        [SerializeField] private float directionSmoothTime = 0.05f;
        
        private AnimationController animController;
        private Vector2 currentDirection;
        private float currentSpeed;
        
        private void Awake()
        {
            animController = GetComponent<AnimationController>();
        }
        
        /// <summary>
        /// Set movement blend parameters
        /// </summary>
        public void SetMovement(Vector3 moveDirection, float speed)
        {
            // Update speed
            currentSpeed = Mathf.Lerp(currentSpeed, speed, speedSmoothTime);
            animController.SetFloat(speedParameter, currentSpeed, speedSmoothTime, Time.deltaTime);
            
            // Update direction
            if (moveDirection.magnitude > 0.01f)
            {
                Vector2 targetDirection = new Vector2(moveDirection.x, moveDirection.z).normalized;
                currentDirection = Vector2.Lerp(currentDirection, targetDirection, directionSmoothTime);
            }
            else
            {
                currentDirection = Vector2.Lerp(currentDirection, Vector2.zero, directionSmoothTime);
            }
            
            animController.SetFloat(directionXParameter, currentDirection.x, directionSmoothTime, Time.deltaTime);
            animController.SetFloat(directionYParameter, currentDirection.y, directionSmoothTime, Time.deltaTime);
        }
        
        /// <summary>
        /// Set movement blend (simple speed only)
        /// </summary>
        public void SetSpeed(float speed)
        {
            currentSpeed = Mathf.Lerp(currentSpeed, speed, speedSmoothTime);
            animController.SetFloat(speedParameter, currentSpeed, speedSmoothTime, Time.deltaTime);
        }
        
        /// <summary>
        /// Set directional blend (strafe)
        /// </summary>
        public void SetDirection(Vector2 direction)
        {
            currentDirection = Vector2.Lerp(currentDirection, direction, directionSmoothTime);
            animController.SetFloat(directionXParameter, currentDirection.x, directionSmoothTime, Time.deltaTime);
            animController.SetFloat(directionYParameter, currentDirection.y, directionSmoothTime, Time.deltaTime);
        }
        
        /// <summary>
        /// Get current blend speed
        /// </summary>
        public float GetCurrentSpeed()
        {
            return currentSpeed;
        }
        
        /// <summary>
        /// Get current blend direction
        /// </summary>
        public Vector2 GetCurrentDirection()
        {
            return currentDirection;
        }
        
        /// <summary>
        /// Reset blend parameters
        /// </summary>
        public void Reset()
        {
            currentSpeed = 0f;
            currentDirection = Vector2.zero;
            animController.SetFloat(speedParameter, 0f);
            animController.SetFloat(directionXParameter, 0f);
            animController.SetFloat(directionYParameter, 0f);
        }
    }
}'''
    
    def generate_animation_events(self) -> str:
        """
        Generate AnimationEvents system
        
        Features:
        - Event callbacks
        - Footstep events
        - Combat events
        - Custom events
        """
        
        return '''using UnityEngine;
using UnityEngine.Events;
using System.Collections.Generic;

namespace Game.Animation
{
    /// <summary>
    /// Handler for animation events
    /// </summary>
    public class AnimationEvents : MonoBehaviour
    {
        [System.Serializable]
        public class AnimationEvent
        {
            public string eventName;
            public UnityEvent onEvent;
        }
        
        [Header("Events")]
        [SerializeField] private List<AnimationEvent> events = new List<AnimationEvent>();
        
        // Common events
        public UnityEvent OnFootstepLeft;
        public UnityEvent OnFootstepRight;
        public UnityEvent OnAttackStart;
        public UnityEvent OnAttackHit;
        public UnityEvent OnAttackEnd;
        public UnityEvent OnJump;
        public UnityEvent OnLand;
        
        private Dictionary<string, UnityEvent> eventMap = new Dictionary<string, UnityEvent>();
        
        private void Awake()
        {
            // Build event map
            foreach (var evt in events)
            {
                if (!eventMap.ContainsKey(evt.eventName))
                {
                    eventMap.Add(evt.eventName, evt.onEvent);
                }
            }
            
            // Register common events
            RegisterCommonEvents();
        }
        
        private void RegisterCommonEvents()
        {
            if (OnFootstepLeft == null) OnFootstepLeft = new UnityEvent();
            if (OnFootstepRight == null) OnFootstepRight = new UnityEvent();
            if (OnAttackStart == null) OnAttackStart = new UnityEvent();
            if (OnAttackHit == null) OnAttackHit = new UnityEvent();
            if (OnAttackEnd == null) OnAttackEnd = new UnityEvent();
            if (OnJump == null) OnJump = new UnityEvent();
            if (OnLand == null) OnLand = new UnityEvent();
            
            eventMap["FootstepLeft"] = OnFootstepLeft;
            eventMap["FootstepRight"] = OnFootstepRight;
            eventMap["AttackStart"] = OnAttackStart;
            eventMap["AttackHit"] = OnAttackHit;
            eventMap["AttackEnd"] = OnAttackEnd;
            eventMap["Jump"] = OnJump;
            eventMap["Land"] = OnLand;
        }
        
        /// <summary>
        /// Called by Animation Event in animator
        /// </summary>
        public void TriggerEvent(string eventName)
        {
            if (eventMap.TryGetValue(eventName, out var unityEvent))
            {
                unityEvent?.Invoke();
            }
        }
        
        /// <summary>
        /// Footstep left (called by animation)
        /// </summary>
        public void FootstepLeft()
        {
            OnFootstepLeft?.Invoke();
        }
        
        /// <summary>
        /// Footstep right (called by animation)
        /// </summary>
        public void FootstepRight()
        {
            OnFootstepRight?.Invoke();
        }
        
        /// <summary>
        /// Attack start (called by animation)
        /// </summary>
        public void AttackStart()
        {
            OnAttackStart?.Invoke();
        }
        
        /// <summary>
        /// Attack hit (called by animation)
        /// </summary>
        public void AttackHit()
        {
            OnAttackHit?.Invoke();
        }
        
        /// <summary>
        /// Attack end (called by animation)
        /// </summary>
        public void AttackEnd()
        {
            OnAttackEnd?.Invoke();
        }
        
        /// <summary>
        /// Jump (called by animation)
        /// </summary>
        public void Jump()
        {
            OnJump?.Invoke();
        }
        
        /// <summary>
        /// Land (called by animation)
        /// </summary>
        public void Land()
        {
            OnLand?.Invoke();
        }
        
        /// <summary>
        /// Add custom event handler
        /// </summary>
        public void AddEventHandler(string eventName, UnityAction callback)
        {
            if (eventMap.TryGetValue(eventName, out var unityEvent))
            {
                unityEvent.AddListener(callback);
            }
            else
            {
                var newEvent = new UnityEvent();
                newEvent.AddListener(callback);
                eventMap.Add(eventName, newEvent);
            }
        }
        
        /// <summary>
        /// Remove event handler
        /// </summary>
        public void RemoveEventHandler(string eventName, UnityAction callback)
        {
            if (eventMap.TryGetValue(eventName, out var unityEvent))
            {
                unityEvent.RemoveListener(callback);
            }
        }
    }
}'''
    
    def generate_all_animation_state_systems(self) -> dict:
        """Generate all animation state management systems"""
        
        return {
            "AnimationController.cs": self.generate_animation_controller(),
            "BlendTreeController.cs": self.generate_blend_tree_controller(),
            "AnimationEvents.cs": self.generate_animation_events()
        }


if __name__ == "__main__":
    generator = AnimationStateGenerator()
    
    print("Unity Animation & IK Intelligence - Animation State Systems")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. AnimationController - Multi-layer animation control")
    print("  2. BlendTreeController - Smooth blend tree parameters")
    print("  3. AnimationEvents - Event callbacks for animations")
    print("\n" + "=" * 60)
