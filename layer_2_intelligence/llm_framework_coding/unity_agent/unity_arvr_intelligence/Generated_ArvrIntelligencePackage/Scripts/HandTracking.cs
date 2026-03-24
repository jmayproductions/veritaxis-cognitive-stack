using UnityEngine;
using System;
using System.Collections.Generic;

namespace ArvrIntelligence
{
    /// <summary>
    /// HandTracking
    /// </summary>
    public class HandTracking : MonoBehaviour
    {
        [Header("HandTracking Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize HandTracking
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
