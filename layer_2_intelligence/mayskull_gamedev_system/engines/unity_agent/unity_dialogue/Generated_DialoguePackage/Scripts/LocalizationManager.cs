using UnityEngine;
using System;
using System.Collections.Generic;

namespace Dialogue
{
    /// <summary>
    /// LocalizationManager
    /// </summary>
    public class LocalizationManager : MonoBehaviour
    {
        [Header("LocalizationManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize LocalizationManager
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
