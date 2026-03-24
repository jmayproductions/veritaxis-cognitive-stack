using UnityEngine;
using System;
using System.Collections.Generic;

namespace AdvancedMechanics
{
    /// <summary>
    /// Climbing
    /// </summary>
    public class Climbing : MonoBehaviour
    {
        [Header("Climbing Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize Climbing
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
