using UnityEngine;
using System;
using System.Collections.Generic;

namespace Quest
{
    /// <summary>
    /// ProgressTracker
    /// </summary>
    public class ProgressTracker : MonoBehaviour
    {
        [Header("ProgressTracker Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ProgressTracker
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
