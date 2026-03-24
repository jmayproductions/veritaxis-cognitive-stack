using UnityEngine;
using System;
using System.Collections.Generic;

namespace Vfx
{
    /// <summary>
    /// TrailRenderer
    /// </summary>
    public class TrailRenderer : MonoBehaviour
    {
        [Header("TrailRenderer Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize TrailRenderer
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
