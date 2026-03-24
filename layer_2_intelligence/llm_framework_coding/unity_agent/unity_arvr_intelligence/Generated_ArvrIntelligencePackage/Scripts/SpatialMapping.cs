using UnityEngine;
using System;
using System.Collections.Generic;

namespace ArvrIntelligence
{
    /// <summary>
    /// SpatialMapping
    /// </summary>
    public class SpatialMapping : MonoBehaviour
    {
        [Header("SpatialMapping Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize SpatialMapping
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
