using UnityEngine;
using System;
using System.Collections.Generic;

namespace RtsIntelligence
{
    /// <summary>
    /// RTSCamera
    /// </summary>
    public class RTSCamera : MonoBehaviour
    {
        [Header("RTSCamera Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize RTSCamera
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
