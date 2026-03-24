using UnityEngine;
using System;
using System.Collections.Generic;

namespace ArvrIntelligence
{
    /// <summary>
    /// PassthroughManager
    /// </summary>
    public class PassthroughManager : MonoBehaviour
    {
        [Header("PassthroughManager Settings")]
        [SerializeField] private bool isEnabled = true;
        
        private void Awake()
        {
            Initialize();
        }
        
        private void Initialize()
        {
            if (!isEnabled) return;
            // Initialize PassthroughManager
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
