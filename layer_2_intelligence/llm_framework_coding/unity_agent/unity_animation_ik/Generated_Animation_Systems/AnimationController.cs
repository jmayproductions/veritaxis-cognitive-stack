using UnityEngine;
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
}