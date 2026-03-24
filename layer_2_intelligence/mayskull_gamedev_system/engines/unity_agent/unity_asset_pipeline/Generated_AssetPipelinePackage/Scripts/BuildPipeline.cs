using UnityEngine;
using System;
using System.Collections.Generic;

namespace AssetPipeline
{
    /// <summary>
    /// BuildPipeline
    /// </summary>
    public class BuildPipeline : MonoBehaviour
    {
        [Header("BuildPipeline Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize BuildPipeline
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
