using UnityEngine;
using System;
using System.Collections.Generic;

namespace Input
{
    /// <summary>
    /// RebindingSystem
    /// </summary>
    public class RebindingSystem : MonoBehaviour
    {
        [Header("RebindingSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize RebindingSystem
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
