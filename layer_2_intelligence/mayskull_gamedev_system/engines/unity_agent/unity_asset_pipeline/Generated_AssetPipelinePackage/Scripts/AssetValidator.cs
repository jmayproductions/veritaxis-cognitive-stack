using UnityEngine;
using System;
using System.Collections.Generic;

namespace AssetPipeline
{
    /// <summary>
    /// AssetValidator
    /// </summary>
    public class AssetValidator : MonoBehaviour
    {
        [Header("AssetValidator Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize AssetValidator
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
