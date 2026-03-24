using UnityEngine;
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
}