using UnityEngine;
using System;
using System.Collections.Generic;

namespace Physics
{
    /// <summary>
    /// PhysicsMaterialManager
    /// </summary>
    public class PhysicsMaterialManager : MonoBehaviour
    {
        [Header("PhysicsMaterialManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize PhysicsMaterialManager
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
