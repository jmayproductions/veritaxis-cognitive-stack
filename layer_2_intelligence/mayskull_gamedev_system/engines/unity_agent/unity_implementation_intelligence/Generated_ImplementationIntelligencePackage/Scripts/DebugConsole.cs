using UnityEngine;
using System;
using System.Collections.Generic;

namespace ImplementationIntelligence
{
    /// <summary>
    /// DebugConsole
    /// </summary>
    public class DebugConsole : MonoBehaviour
    {
        [Header("DebugConsole Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize DebugConsole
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
