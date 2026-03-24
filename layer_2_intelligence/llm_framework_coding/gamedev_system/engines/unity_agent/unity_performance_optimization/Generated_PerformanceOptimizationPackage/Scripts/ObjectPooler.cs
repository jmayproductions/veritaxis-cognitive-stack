using UnityEngine;
using System;
using System.Collections.Generic;

namespace PerformanceOptimization
{
    /// <summary>
    /// ObjectPooler
    /// </summary>
    public class ObjectPooler : MonoBehaviour
    {
        [Header("ObjectPooler Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ObjectPooler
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
