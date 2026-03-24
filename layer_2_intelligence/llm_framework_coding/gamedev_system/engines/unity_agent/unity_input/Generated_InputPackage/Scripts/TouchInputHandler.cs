using UnityEngine;
using System;
using System.Collections.Generic;

namespace Input
{
    /// <summary>
    /// TouchInputHandler
    /// </summary>
    public class TouchInputHandler : MonoBehaviour
    {
        [Header("TouchInputHandler Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize TouchInputHandler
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
