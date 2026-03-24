using UnityEngine;
using System;
using System.Collections.Generic;

namespace Vfx
{
    /// <summary>
    /// EffectManager
    /// </summary>
    public class EffectManager : MonoBehaviour
    {
        [Header("EffectManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize EffectManager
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
