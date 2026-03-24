using UnityEngine;
using System;
using System.Collections.Generic;

namespace Save
{
    /// <summary>
    /// CloudSaveHandler
    /// </summary>
    public class CloudSaveHandler : MonoBehaviour
    {
        [Header("CloudSaveHandler Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize CloudSaveHandler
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
