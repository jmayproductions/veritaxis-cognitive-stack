using UnityEngine;
using System;
using System.Collections.Generic;

namespace AssetPipeline
{
    /// <summary>
    /// AssetDatabase
    /// </summary>
    public class AssetDatabase : MonoBehaviour
    {
        [Header("AssetDatabase Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize AssetDatabase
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
