using UnityEngine;
using System;
using System.Collections.Generic;

namespace Procedural
{
    /// <summary>
    /// BiomeSystem
    /// </summary>
    public class BiomeSystem : MonoBehaviour
    {
        [Header("BiomeSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize BiomeSystem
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
