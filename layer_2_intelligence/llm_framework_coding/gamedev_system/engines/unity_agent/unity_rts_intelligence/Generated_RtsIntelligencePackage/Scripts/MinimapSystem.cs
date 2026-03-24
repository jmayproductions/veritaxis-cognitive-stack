using UnityEngine;
using System;
using System.Collections.Generic;

namespace RtsIntelligence
{
    /// <summary>
    /// MinimapSystem
    /// </summary>
    public class MinimapSystem : MonoBehaviour
    {
        [Header("MinimapSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize MinimapSystem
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
