using UnityEngine;
using System;
using System.Collections.Generic;

namespace AdvancedMechanics
{
    /// <summary>
    /// Swimming
    /// </summary>
    public class Swimming : MonoBehaviour
    {
        [Header("Swimming Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize Swimming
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
