using UnityEngine;
using System;
using System.Collections.Generic;

namespace AssetPipeline
{
    /// <summary>
    /// AssetBundleManager
    /// </summary>
    public class AssetBundleManager : MonoBehaviour
    {
        [Header("AssetBundleManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize AssetBundleManager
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
