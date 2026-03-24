using UnityEngine;
using System;
using System.Collections.Generic;

namespace AdvancedMechanics
{
    /// <summary>
    /// GrapplingHook
    /// </summary>
    public class GrapplingHook : MonoBehaviour
    {
        [Header("GrapplingHook Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize GrapplingHook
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
