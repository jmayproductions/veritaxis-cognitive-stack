using UnityEngine;
using System;
using System.Collections.Generic;

namespace Combat
{
    /// <summary>
    /// HealthManager
    /// </summary>
    public class HealthManager : MonoBehaviour
    {
        [Header("HealthManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize HealthManager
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
