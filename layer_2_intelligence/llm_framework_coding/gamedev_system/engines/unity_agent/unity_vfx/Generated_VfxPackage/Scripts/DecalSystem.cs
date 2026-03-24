using UnityEngine;
using System;
using System.Collections.Generic;

namespace Vfx
{
    /// <summary>
    /// DecalSystem
    /// </summary>
    public class DecalSystem : MonoBehaviour
    {
        [Header("DecalSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize DecalSystem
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
