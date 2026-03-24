using UnityEngine;
using System;
using System.Collections.Generic;

namespace Procedural
{
    /// <summary>
    /// NoiseGenerator
    /// </summary>
    public class NoiseGenerator : MonoBehaviour
    {
        [Header("NoiseGenerator Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize NoiseGenerator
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
