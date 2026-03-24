using UnityEngine;
using System;
using System.Collections.Generic;

namespace Combat
{
    /// <summary>
    /// TargetingSystem
    /// </summary>
    public class TargetingSystem : MonoBehaviour
    {
        [Header("TargetingSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize TargetingSystem
        }
        
        private void Update()
        {
            if (!isEnabled) return;
            // Update logic
        }
        
        public void Enable()
        {
            isEnabled = true;
        }
        
        public void Disable()
        {
            isEnabled = false;
        }
    }
}
