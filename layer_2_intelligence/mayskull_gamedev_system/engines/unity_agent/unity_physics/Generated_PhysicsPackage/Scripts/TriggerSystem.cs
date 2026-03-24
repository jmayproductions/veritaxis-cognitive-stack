using UnityEngine;
using System;
using System.Collections.Generic;

namespace Physics
{
    /// <summary>
    /// TriggerSystem
    /// </summary>
    public class TriggerSystem : MonoBehaviour
    {
        [Header("TriggerSystem Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize TriggerSystem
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
