using UnityEngine;
using System;
using System.Collections.Generic;

namespace AssetPipeline
{
    /// <summary>
    /// ResourcePooler
    /// </summary>
    public class ResourcePooler : MonoBehaviour
    {
        [Header("ResourcePooler Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize ResourcePooler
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
