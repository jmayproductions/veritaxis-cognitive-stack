using UnityEngine;
using System;
using System.Collections.Generic;

namespace ArvrIntelligence
{
    /// <summary>
    /// GazeInteraction
    /// </summary>
    public class GazeInteraction : MonoBehaviour
    {
        [Header("GazeInteraction Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize GazeInteraction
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
