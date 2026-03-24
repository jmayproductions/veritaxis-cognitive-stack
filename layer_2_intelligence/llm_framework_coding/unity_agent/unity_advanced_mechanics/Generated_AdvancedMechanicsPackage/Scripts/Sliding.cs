using UnityEngine;
using System;
using System.Collections.Generic;

namespace AdvancedMechanics
{
    /// <summary>
    /// Sliding
    /// </summary>
    public class Sliding : MonoBehaviour
    {
        [Header("Sliding Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize Sliding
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
