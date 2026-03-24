using UnityEngine;
using System;
using System.Collections.Generic;

namespace AdvancedMechanics
{
    /// <summary>
    /// WallRunning
    /// </summary>
    public class WallRunning : MonoBehaviour
    {
        [Header("WallRunning Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize WallRunning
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
