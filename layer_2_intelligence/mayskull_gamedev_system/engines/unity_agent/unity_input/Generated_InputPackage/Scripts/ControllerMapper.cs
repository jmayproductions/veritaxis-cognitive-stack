using UnityEngine;
using System;
using System.Collections.Generic;

namespace Input
{
    /// <summary>
    /// ControllerMapper
    /// </summary>
    public class ControllerMapper : MonoBehaviour
    {
        [Header("ControllerMapper Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ControllerMapper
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
