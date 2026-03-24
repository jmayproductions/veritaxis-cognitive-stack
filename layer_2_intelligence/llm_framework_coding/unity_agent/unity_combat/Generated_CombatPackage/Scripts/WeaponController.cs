using UnityEngine;
using System;
using System.Collections.Generic;

namespace Combat
{
    /// <summary>
    /// WeaponController
    /// </summary>
    public class WeaponController : MonoBehaviour
    {
        [Header("WeaponController Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize WeaponController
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
